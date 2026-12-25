#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deterministic, fail-closed GENESIS event replay and state reconstruction v0.1."""
from __future__ import annotations

from typing import Any, Mapping

from genesis_contracts_v01 import (
    SCHEMA_VERSION, STATE_SCHEMA, Status, require_sha256, require_text,
    sha256_value, validate_status, verify_event_chain,
)

SUPPORTED_EVENTS = {
    "RUN_STARTED", "RUN_STATUS_CHANGED", "DECREE_STATUS_CHANGED",
    "AUTHORITY_STATUS_CHANGED", "WORKER_STATUS_CHANGED",
    "ARTIFACT_REGISTERED", "EVIDENCE_REGISTERED",
    "SEMANTIC_ASSESSMENT_REGISTERED", "RELEASE_DECIDED",
    "SOURCE_EVENT_IMPORTED",
}


def _mapping(value: Any, field: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{field} must be an object")
    return value


def _require_git_object_id(value: Any, field: str) -> str:
    if not isinstance(value, str) or len(value) not in {40, 64}:
        raise ValueError(f"{field} must be a 40- or 64-character Git object ID")
    try:
        int(value, 16)
    except ValueError as exc:
        raise ValueError(f"{field} must be hexadecimal") from exc
    return value.lower()


class UnsupportedEventKindError(Exception):
    """Raised by StateProjector for an event kind outside SUPPORTED_EVENTS."""

    def __init__(self, index: int, kind: str) -> None:
        super().__init__(kind)
        self.index = index
        self.kind = kind


def _initial_state(run_id: str) -> dict[str, Any]:
    return {
        "run_id": run_id,
        "started": False,
        "run_status": Status.NOT_RUN.value,
        "decree_status": Status.UNKNOWN.value,
        "authority_status": Status.UNKNOWN.value,
        "workers": {},
        "artifacts": {},
        "evidence": {},
        "required_outputs": None,
        "latest_by_name": {},
        "release_decision": "HOLD",
        "semantic_required": False,
        "intent_sha256": None,
        "semantic_assessment": None,
        "source_events": {},
    }


class StateProjector:
    """Incremental projection of the canonical event chain.

    Applies one event at a time with exactly the validation semantics of the
    batch replay in ``reconstruct_state``. The first invalid or unsupported
    event makes the outcome sticky: later events are not applied and
    ``extend`` keeps returning the same outcome. This mirrors a fresh full
    replay of the same event prefix, which deterministically reports the
    first offending event.

    ``state`` is the same dict ``reconstruct_state`` hashes, so
    ``sha256_value(state)`` equals the batch projection hash for the same
    event prefix (canonical JSON is key-sorted, insertion order is
    irrelevant).
    """

    def __init__(self, run_id: str) -> None:
        self.state: dict[str, Any] = _initial_state(run_id)
        self._applied = 0
        self._outcome: dict[str, Any] | None = None

    @property
    def applied(self) -> int:
        return self._applied

    @property
    def outcome(self) -> dict[str, Any] | None:
        return self._outcome

    def extend(self, events: list[Mapping[str, Any]]) -> dict[str, Any] | None:
        """Apply events in order; return the terminal outcome on failure.

        Returns ``None`` when every event applied cleanly and the projection
        remains valid (status PASS). The returned outcome dictionaries are
        identical to those ``reconstruct_state`` returns for the same event
        prefix.
        """
        if self._outcome is not None:
            return dict(self._outcome)
        for event in events:
            index = self._applied
            try:
                self._apply(index, event)
            except UnsupportedEventKindError as exc:
                self._outcome = {
                    "status": Status.UNKNOWN.value,
                    "reason": "unsupported_event_kind",
                    "event_index": exc.index,
                    "event_kind": exc.kind,
                }
                return dict(self._outcome)
            except (KeyError, TypeError, ValueError) as exc:
                self._outcome = {
                    "status": Status.FAIL.value,
                    "reason": f"state_replay_invalid: {exc}",
                }
                return dict(self._outcome)
            self._applied += 1
        return None

    def _apply(self, index: int, event: Mapping[str, Any]) -> None:
        kind = event["kind"]
        payload = _mapping(event["payload"], f"events[{index}].payload")
        if kind not in SUPPORTED_EVENTS:
            raise UnsupportedEventKindError(index, kind)
        state = self.state
        if kind == "RUN_STARTED":
            if state["started"] or index != 0:
                raise ValueError("RUN_STARTED must be the first and only start event")
            state["started"] = True
            state["run_status"] = "RUNNING"
            semantic_required = payload.get("semantic_required", False)
            if not isinstance(semantic_required, bool):
                raise ValueError("semantic_required must be boolean")
            state["semantic_required"] = semantic_required
            if payload.get("intent_sha256") is not None:
                state["intent_sha256"] = require_sha256(payload.get("intent_sha256"), "intent_sha256")
            required_outputs = payload.get("required_outputs")
            if required_outputs is not None:
                if (not isinstance(required_outputs, list) or not required_outputs
                        or any(not isinstance(name, str) or not name for name in required_outputs)
                        or len(set(required_outputs)) != len(required_outputs)):
                    raise ValueError(
                        "required_outputs must be a non-empty list of unique non-empty output names"
                    )
                state["required_outputs"] = list(required_outputs)
        elif kind == "RUN_STATUS_CHANGED":
            if not state["started"]:
                raise ValueError("run status cannot change before RUN_STARTED")
            state["run_status"] = validate_status(payload.get("status"))
        elif kind == "DECREE_STATUS_CHANGED":
            state["decree_status"] = validate_status(payload.get("status"))
        elif kind == "AUTHORITY_STATUS_CHANGED":
            state["authority_status"] = validate_status(payload.get("status"))
        elif kind == "WORKER_STATUS_CHANGED":
            worker_id = require_text(payload.get("worker_id"), "worker_id")
            execution_id = require_text(payload.get("execution_id"), "execution_id")
            attempt = payload.get("attempt")
            if not isinstance(attempt, int) or isinstance(attempt, bool) or attempt < 1:
                raise ValueError("worker attempt must be a positive integer")
            worker_status = validate_status(payload.get("status"))
            state["workers"][worker_id] = {
                "execution_id": execution_id, "attempt": attempt, "status": worker_status,
                "phase": payload.get("phase", "UNKNOWN"),
            }
        elif kind == "ARTIFACT_REGISTERED":
            artifact_id = require_text(payload.get("artifact_id"), "artifact_id")
            digest = require_sha256(payload.get("sha256"), "artifact.sha256")
            state["artifacts"][artifact_id] = digest
            output_name = payload.get("name")
            if output_name is not None:
                state["latest_by_name"][require_text(output_name, "artifact.name")] = digest
        elif kind == "EVIDENCE_REGISTERED":
            evidence_id = require_text(payload.get("evidence_id"), "evidence_id")
            subject_hash = require_sha256(payload.get("subject_sha256"), "evidence.subject_sha256")
            evidence_status = validate_status(payload.get("status"))
            verifier_id = require_text(payload.get("verifier_id"), "verifier_id")
            producer_id = require_text(payload.get("producer_id"), "producer_id")
            if evidence_status == Status.PASS.value and verifier_id == producer_id:
                raise ValueError("PASS evidence requires a verifier distinct from producer")
            state["evidence"][evidence_id] = {
                "subject_sha256": subject_hash, "status": evidence_status,
                "verifier_id": verifier_id, "producer_id": producer_id,
            }
        elif kind == "SEMANTIC_ASSESSMENT_REGISTERED":
            if not state["semantic_required"]:
                raise ValueError("semantic assessment event supplied when semantic review is not required")
            if payload.get("required") is not True:
                raise ValueError("semantic assessment event must declare required=true")
            semantic_status = payload.get("status")
            if semantic_status not in {"PASS", "FAIL", "UNKNOWN", "INCONCLUSIVE", "BLOCKED"}:
                raise ValueError("invalid semantic assessment status")
            record = {
                "status": semantic_status,
                "assessment_id": payload.get("assessment_id"),
                "assessment_sha256": payload.get("assessment_sha256"),
                "reviewer_id": payload.get("reviewer_id"),
                "intent_sha256": payload.get("intent_sha256"),
                "artifact_refs": payload.get("artifact_refs", []),
                "evidence_ids": payload.get("evidence_ids", []),
            }
            if semantic_status == "PASS":
                require_text(record["assessment_id"], "semantic.assessment_id")
                require_sha256(record["assessment_sha256"], "semantic.assessment_sha256")
                reviewer_id = require_text(record["reviewer_id"], "semantic.reviewer_id")
                intent_hash = require_sha256(record["intent_sha256"], "semantic.intent_sha256")
                if state["intent_sha256"] is not None and intent_hash != state["intent_sha256"]:
                    raise ValueError("semantic assessment intent digest mismatch")
                refs = record["artifact_refs"]
                evidence_ids = record["evidence_ids"]
                if not isinstance(refs, list) or not refs or not isinstance(evidence_ids, list) or not evidence_ids:
                    raise ValueError("PASS semantic assessment requires artifact and evidence references")
                artifact_hashes = set()
                for ref in refs:
                    ref = _mapping(ref, "semantic.artifact_ref")
                    artifact_id = require_text(ref.get("artifact_id"), "semantic.artifact_id")
                    digest = require_sha256(ref.get("sha256"), "semantic.artifact.sha256")
                    if state["artifacts"].get(artifact_id) != digest:
                        raise ValueError("semantic assessment artifact binding mismatch")
                    artifact_hashes.add(digest)
                seen_evidence_hashes = set()
                for evidence_id in evidence_ids:
                    evidence = state["evidence"].get(require_text(evidence_id, "semantic.evidence_id"))
                    if evidence is None or evidence["status"] != Status.PASS.value:
                        raise ValueError("semantic assessment requires registered PASS evidence")
                    if evidence["verifier_id"] != reviewer_id or evidence["producer_id"] == reviewer_id:
                        raise ValueError("semantic evidence reviewer is not independent")
                    if evidence["subject_sha256"] not in artifact_hashes:
                        raise ValueError("semantic evidence is not bound to a reviewed artifact")
                    seen_evidence_hashes.add(evidence["subject_sha256"])
                if seen_evidence_hashes != artifact_hashes:
                    raise ValueError("semantic evidence does not cover every required artifact")
            state["semantic_assessment"] = record
        elif kind == "SOURCE_EVENT_IMPORTED":
            source_repository = require_text(payload.get("source_repository"), "source_repository")
            if source_repository.count("/") != 1 or any(not part for part in source_repository.split("/")):
                raise ValueError("source_repository must be owner/repository")
            source_commit_sha = _require_git_object_id(payload.get("source_commit_sha"), "source_commit_sha")
            source_path = require_text(payload.get("source_path"), "source_path")
            if source_path.startswith("/") or "\\" in source_path or ".." in source_path.split("/"):
                raise ValueError("source_path must be a normalized relative repository path")
            source_blob_sha = _require_git_object_id(payload.get("source_blob_sha"), "source_blob_sha")
            source_event_id = require_text(payload.get("source_event_id"), "source_event_id")
            source_event_type = require_text(payload.get("source_event_type"), "source_event_type")
            source_envelope = _mapping(payload.get("source_envelope"), "source_envelope")
            source_envelope_sha256 = require_sha256(payload.get("source_envelope_sha256"), "source_envelope_sha256")
            if sha256_value(dict(source_envelope)) != source_envelope_sha256:
                raise ValueError("source envelope digest mismatch")
            if source_envelope.get("id") != source_event_id:
                raise ValueError("source event ID does not match preserved envelope")
            if source_envelope.get("event_type") != source_event_type:
                raise ValueError("source event type does not match preserved envelope")
            source_key = f"{source_repository}:{source_event_id}"
            if source_key in state["source_events"]:
                raise ValueError("duplicate imported source event identity")
            state["source_events"][source_key] = {
                "source_repository": source_repository,
                "source_commit_sha": source_commit_sha,
                "source_path": source_path,
                "source_blob_sha": source_blob_sha,
                "source_event_id": source_event_id,
                "source_event_type": source_event_type,
                "source_envelope_sha256": source_envelope_sha256,
            }
        elif kind == "RELEASE_DECIDED":
            decision = payload.get("decision")
            if decision not in {"RELEASE", "REJECT", "HOLD"}:
                raise ValueError("release decision must be RELEASE, REJECT or HOLD")
            if decision == "RELEASE":
                if state["semantic_required"] and (
                    not isinstance(state.get("semantic_assessment"), Mapping)
                    or state["semantic_assessment"].get("status") != "PASS"
                ):
                    raise ValueError("release requires a PASS semantic assessment")
                if state["decree_status"] != Status.PASS.value:
                    raise ValueError("release requires PASS Decree")
                if state["authority_status"] != Status.PASS.value:
                    raise ValueError("release requires PASS authority")
                artifact_hashes = set(state["artifacts"].values())
                evidence_hashes = {
                    item["subject_sha256"] for item in state["evidence"].values()
                    if item["status"] == Status.PASS.value
                }
                required_outputs = state["required_outputs"]
                if required_outputs is None:
                    # Legacy journals that do not declare intent outputs:
                    # fail closed by requiring PASS evidence for every artifact.
                    if not artifact_hashes or evidence_hashes != artifact_hashes:
                        raise ValueError("release requires current PASS evidence for every artifact")
                else:
                    # Declared intent: PASS evidence must cover the latest
                    # registered artifact of every declared output name
                    # (mirrors the independent witness contract); supporting
                    # artifacts that are not intent outputs do not block.
                    uncovered = [
                        name for name in required_outputs
                        if state["latest_by_name"].get(name) is None
                        or state["latest_by_name"][name] not in evidence_hashes
                    ]
                    if uncovered:
                        raise ValueError(
                            "release requires current PASS evidence for declared intent outputs: "
                            + ", ".join(sorted(uncovered))
                        )
                if state["run_status"] != Status.PASS.value:
                    raise ValueError("release requires run status PASS")
            state["release_decision"] = decision


def reconstruct_state(
    events: list[Mapping[str, Any]],
    *,
    trusted_checkpoint: Mapping[str, Any] | None = None,
) -> dict:
    """Replay a complete event chain into a deterministic state projection.

    Unknown event kinds are not ignored: reconstruction returns UNKNOWN.
    An optional independently-held checkpoint can anchor the reconstructed
    state. Without it, the result explicitly reports external_checkpoint=ABSENT.
    """
    chain = verify_event_chain(events)
    if chain["status"] != Status.PASS.value:
        return {
            "status": chain["status"],
            "reason": chain.get("reason", "event_chain_not_valid"),
            "event_count": chain.get("events", 0),
        }

    projector = StateProjector(events[0]["run_id"])
    outcome = projector.extend(list(events))
    if outcome is not None:
        return outcome
    state = projector.state
    run_id = state["run_id"]

    projection_hash = sha256_value(state)
    checkpoint_status = Status.ABSENT.value
    if trusted_checkpoint is not None:
        try:
            checkpoint = _mapping(trusted_checkpoint, "trusted_checkpoint")
            expected_sequence = len(events) - 1
            if checkpoint.get("sequence") != expected_sequence:
                raise ValueError("checkpoint sequence mismatch")
            if checkpoint.get("event_head_sha256") != chain["head_hash"]:
                raise ValueError("checkpoint event head mismatch")
            if require_sha256(checkpoint.get("state_sha256"), "checkpoint.state_sha256") != projection_hash:
                raise ValueError("checkpoint state hash mismatch")
            checkpoint_status = Status.PASS.value
        except (TypeError, ValueError) as exc:
            return {"status": Status.FAIL.value, "reason": f"trusted_checkpoint_invalid: {exc}"}

    return {
        "status": Status.PASS.value,
        "state": state,
        "state_sha256": projection_hash,
        "sequence": len(events) - 1,
        "event_head_sha256": chain["head_hash"],
        "external_checkpoint": checkpoint_status,
        "limitation": (
            "replay proves deterministic reconstruction from supplied events; "
            "without an independently-held checkpoint it does not prove history was not rewritten"
        ),
        "snapshot": {
            "schema": STATE_SCHEMA,
            "schema_version": SCHEMA_VERSION,
            "state_id": f"{run_id}:state:{len(events) - 1}",
            "run_id": run_id,
            "snapshot_ref": f"event-replay://{run_id}/{len(events) - 1}",
            "status": Status.PASS.value,
            "sequence": len(events) - 1,
            "state_sha256": projection_hash,
            "event_head_sha256": chain["head_hash"],
        },
    }


def build_trusted_checkpoint(reconstruction: Mapping[str, Any]) -> dict:
    """Build checkpoint payload; trust requires storing/signing it independently."""
    if not isinstance(reconstruction, Mapping) or reconstruction.get("status") != Status.PASS.value:
        raise ValueError("a PASS reconstruction is required")
    return {
        "sequence": reconstruction["sequence"],
        "event_head_sha256": require_sha256(reconstruction["event_head_sha256"], "event_head_sha256"),
        "state_sha256": require_sha256(reconstruction["state_sha256"], "state_sha256"),
    }
