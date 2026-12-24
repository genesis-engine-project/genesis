"""Event-time integrity assessment with immutable criteria history.

This is an engineering assessment primitive, not constitutional ratification.
Criteria are selected by event time; later revisions never rewrite earlier results.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence
import hashlib
import json
import os
import re

GENESIS = "0" * 64


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def _sha(value: Any) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


def _time(value: str) -> datetime:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ValueError("timestamps must be UTC ISO-8601 strings ending in Z")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise ValueError("invalid UTC timestamp") from exc
    if parsed.tzinfo != timezone.utc:
        raise ValueError("timestamp must be UTC")
    return parsed


@dataclass(frozen=True)
class CriteriaRevision:
    criteria_id: str
    version: str
    effective_from: str
    mandatory: Mapping[str, Callable[[Mapping[str, Any], Mapping[str, Any]], bool]]

    def __post_init__(self) -> None:
        if not self.criteria_id or not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", self.version):
            raise ValueError("criteria identity and semantic version are required")
        _time(self.effective_from)
        if not self.mandatory or any(not k or not callable(v) for k, v in self.mandatory.items()):
            raise ValueError("at least one named executable mandatory criterion is required")

    def descriptor(self) -> dict:
        return {"criteria_id": self.criteria_id, "version": self.version,
                "effective_from": self.effective_from,
                "mandatory_ids": sorted(self.mandatory)}


class TemporalCriteriaTimeline:
    """Append-only event-time timeline; no backdating or version reuse."""
    def __init__(self) -> None:
        self._revisions: list[CriteriaRevision] = []

    @property
    def revisions(self) -> tuple[CriteriaRevision, ...]:
        return tuple(self._revisions)

    def append(self, revision: CriteriaRevision) -> str:
        if not isinstance(revision, CriteriaRevision):
            raise TypeError("revision must be CriteriaRevision")
        prior = [r for r in self._revisions if r.criteria_id == revision.criteria_id]
        if prior:
            last = prior[-1]
            if _time(revision.effective_from) <= _time(last.effective_from):
                raise ValueError("criteria effective time must increase; retroactive changes are forbidden")
            old = tuple(map(int, last.version.split(".")))
            new = tuple(map(int, revision.version.split(".")))
            if new <= old:
                raise ValueError("criteria version must increase monotonically")
        if any(r.criteria_id == revision.criteria_id and r.version == revision.version
               for r in self._revisions):
            raise ValueError("criteria revision is immutable and cannot be reused")
        self._revisions.append(revision)
        return _sha([r.descriptor() for r in self._revisions])

    def at(self, criteria_id: str, event_time: str) -> CriteriaRevision | None:
        instant = _time(event_time)
        eligible = [r for r in self._revisions if r.criteria_id == criteria_id
                    and _time(r.effective_from) <= instant]
        return eligible[-1] if eligible else None

    def digest(self) -> str:
        return _sha([r.descriptor() for r in self._revisions])


class AssessmentLedger:
    """Append-only, hash-chained assessment receipts with no update API."""
    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path is not None else None
        self._entries: list[dict] = []
        if self.path and self.path.exists():
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            if payload.get("schema") != "genesis.temporal-integrity-assessment-ledger.v1":
                raise ValueError("unsupported assessment ledger schema")
            self._entries = payload.get("entries", [])
            if self.verify()["status"] != "PASS":
                raise ValueError("assessment ledger integrity failure")

    @property
    def entries(self) -> tuple[dict, ...]:
        return tuple(deepcopy(self._entries))

    def append(self, receipt: Mapping[str, Any]) -> dict:
        if not isinstance(receipt, Mapping) or not receipt.get("assessment_id"):
            raise ValueError("assessment_id is required")
        if any(e["receipt"]["assessment_id"] == receipt["assessment_id"] for e in self._entries):
            raise ValueError("assessment IDs are immutable and cannot be reused")
        body = {"sequence": len(self._entries),
                "previous_hash": self._entries[-1]["entry_hash"] if self._entries else GENESIS,
                "receipt": deepcopy(dict(receipt))}
        entry = {**body, "entry_hash": _sha(body)}
        self._entries.append(entry)
        try:
            self._persist()
        except Exception:
            self._entries.pop()
            raise
        return deepcopy(entry)

    def verify(self) -> dict:
        previous = GENESIS
        ids = set()
        for index, entry in enumerate(self._entries):
            body = {k: v for k, v in entry.items() if k != "entry_hash"}
            receipt = entry.get("receipt", {})
            if (entry.get("sequence") != index or entry.get("previous_hash") != previous
                    or _sha(body) != entry.get("entry_hash")):
                return {"status": "FAIL", "index": index, "reason": "chain_invalid"}
            receipt_body = {k: v for k, v in receipt.items() if k != "receipt_sha256"}
            if receipt.get("receipt_sha256") != _sha(receipt_body):
                return {"status": "FAIL", "index": index, "reason": "receipt_digest_mismatch"}
            aid = receipt.get("assessment_id")
            if not aid or aid in ids:
                return {"status": "FAIL", "index": index, "reason": "assessment_identity_invalid"}
            ids.add(aid)
            previous = entry["entry_hash"]
        return {"status": "PASS", "entry_count": len(self._entries), "head_sha256": previous}

    def _persist(self) -> None:
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"schema": "genesis.temporal-integrity-assessment-ledger.v1",
                   "entries": self._entries}
        temp = self.path.with_name(self.path.name + ".tmp")
        with temp.open("wb") as stream:
            stream.write(_canonical(payload) + b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        temp.replace(self.path)
        try:
            directory_fd = os.open(self.path.parent, os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        except OSError:
            # Directory fsync is not available on every supported filesystem.
            pass


def assess_interval(*, assessment_id: str, criteria_id: str,
                    timeline: TemporalCriteriaTimeline,
                    transitions: Sequence[Mapping[str, Any]],
                    initial_state: Mapping[str, Any], final_state: Mapping[str, Any],
                    identity_rule: Callable[[Sequence[Mapping[str, Any]]], bool],
                    continuity_rule: Callable[[Mapping[str, Any], Mapping[str, Any]], bool],
                    ledger: AssessmentLedger | None = None) -> dict:
    """Evaluate every observed edge under the criteria effective at its event time."""
    if not assessment_id:
        raise ValueError("assessment_id is required")
    if not transitions:
        raise ValueError("at least one transition is required")
    states = [deepcopy(dict(initial_state))]
    violations, unknown, applied = [], [], []
    previous_time = None
    for index, edge in enumerate(transitions):
        event_time = edge.get("event_time")
        instant = _time(event_time)
        if previous_time is not None and instant < previous_time:
            raise ValueError("transition event times must be monotonic")
        previous_time = instant
        source, target = edge.get("source"), edge.get("target")
        if not isinstance(source, Mapping) or not isinstance(target, Mapping):
            raise ValueError("each transition requires source and target objects")
        source, target = deepcopy(dict(source)), deepcopy(dict(target))
        if source != states[-1]:
            violations.append(f"{index}:transition_chain_discontinuity")
        revision = timeline.at(criteria_id, event_time)
        if revision is None:
            unknown.append(f"{index}:criteria_not_yet_effective")
        else:
            applied.append({"transition_index": index, "event_time": event_time,
                            "criteria_version": revision.version,
                            "criteria_sha256": _sha(revision.descriptor())})
            for condition_id, predicate in revision.mandatory.items():
                try:
                    outcome = predicate(source, target)
                    if outcome is False:
                        violations.append(f"{index}:{condition_id}")
                    elif outcome is not True:
                        unknown.append(f"{index}:{condition_id}:non_boolean")
                except Exception:
                    unknown.append(f"{index}:{condition_id}:evaluation_error")
        if edge.get("observation_complete") is not True:
            unknown.append(f"{index}:observation_incomplete")
        states.append(target)
    if dict(final_state) != states[-1]:
        violations.append("final_state_does_not_match_trace")
    integrity = "VIOLATED" if violations else "UNKNOWN" if unknown else "PRESERVED_WITHIN_OBSERVED_BOUNDS"
    try:
        identity_outcome = identity_rule(states)
        identity = "PRESERVED" if identity_outcome is True else "LOST" if identity_outcome is False else "UNKNOWN"
    except Exception:
        identity = "UNKNOWN"
    try:
        continuity_outcome = continuity_rule(dict(initial_state), dict(final_state))
        continuity = "ESTABLISHED" if continuity_outcome is True else "NOT_ESTABLISHED" if continuity_outcome is False else "UNKNOWN"
    except Exception:
        continuity = "UNKNOWN"
    receipt = {
        "schema": "genesis.temporal-integrity-assessment.v1",
        "assessment_id": assessment_id, "criteria_id": criteria_id,
        "timeline_sha256": timeline.digest(),
        "interval": {"start": transitions[0]["event_time"], "end": transitions[-1]["event_time"]},
        "applied_criteria": applied, "integrity": integrity,
        "identity": identity, "continuity": continuity,
        "violations": violations, "unknowns": unknown,
        "coverage": {"transitions_supplied": len(transitions),
                     "complete_observations": sum(e.get("observation_complete") is True for e in transitions)},
        "rule": "event-time criteria are prospective; this receipt is immutable and does not rewrite prior assessments"
    }
    receipt["receipt_sha256"] = _sha(receipt)
    if ledger is not None:
        ledger.append(receipt)
    return receipt
