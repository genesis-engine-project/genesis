"""Append-only, versioned registry for pre-declared GENESIS integrity criteria.

The registry stores declarative criteria, not executable callbacks. A criteria
revision is immutable once appended; changing a criterion requires a new
version and preserves the prior digest in the hash-chained ledger.
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Mapping
import hashlib
import json
import re

SCHEMA = "genesis.integrity-criteria"
SCHEMA_VERSION = "1.0.0"
KINDS = {"mandatory", "change_within_limits", "optional", "continuity_only"}
GENESIS = "0" * 64


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def validate_criteria(document: Mapping[str, Any]) -> dict:
    if not isinstance(document, Mapping):
        raise ValueError("criteria document must be an object")
    if document.get("schema") != SCHEMA or document.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported integrity criteria schema/version")
    for field in ("criteria_id", "version", "boundary", "identity_rule",
                  "continuity_rule", "model_scope", "allowed_environment",
                  "falsification_conditions"):
        if not isinstance(document.get(field), str) or not document[field].strip():
            raise ValueError(f"{field} must be a non-empty string")
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", document["version"]):
        raise ValueError("version must be semantic MAJOR.MINOR.PATCH")
    conditions = document.get("conditions")
    if not isinstance(conditions, list) or not conditions:
        raise ValueError("conditions must be a non-empty list")
    ids, mandatory = set(), 0
    normalized = []
    for item in conditions:
        if not isinstance(item, Mapping):
            raise ValueError("each condition must be an object")
        cid, kind, description, rule = (item.get("condition_id"), item.get("kind"),
                                         item.get("description"), item.get("rule"))
        if not all(isinstance(x, str) and x.strip() for x in (cid, kind, description, rule)):
            raise ValueError("condition id, kind, description and rule are required")
        if cid in ids:
            raise ValueError("condition ids must be unique")
        if kind not in KINDS:
            raise ValueError(f"unsupported condition kind: {kind}")
        ids.add(cid)
        mandatory += kind == "mandatory"
        normalized.append({"condition_id": cid, "kind": kind,
                           "description": description, "rule": rule})
    if not mandatory:
        raise ValueError("at least one mandatory condition is required")
    result = {
        "schema": SCHEMA, "schema_version": SCHEMA_VERSION,
        "criteria_id": document["criteria_id"], "version": document["version"],
        "boundary": document["boundary"], "identity_rule": document["identity_rule"],
        "continuity_rule": document["continuity_rule"], "model_scope": document["model_scope"],
        "allowed_environment": document["allowed_environment"],
        "falsification_conditions": document["falsification_conditions"],
        "conditions": normalized,
    }
    return result


class CriteriaRegistry:
    """Append-only hash-chained registry; persisted ledger is verified on load."""
    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path is not None else None
        self._entries: list[dict] = []
        if self.path is not None and self.path.exists():
            self._load()

    @property
    def entries(self) -> tuple[dict, ...]:
        return tuple(deepcopy(self._entries))

    def append(self, document: Mapping[str, Any]) -> dict:
        criteria = validate_criteria(document)
        same_id = [e for e in self._entries if e["criteria_id"] == criteria["criteria_id"]]
        if same_id:
            previous = same_id[-1]
            if criteria["version"] == previous["version"]:
                if criteria != previous["criteria"]:
                    raise ValueError("criteria revision is immutable; increment version")
                raise ValueError("criteria revision already registered")
            old = tuple(int(x) for x in previous["version"].split("."))
            new = tuple(int(x) for x in criteria["version"].split("."))
            if new <= old:
                raise ValueError("criteria version must increase monotonically")
        sequence = len(self._entries)
        previous_hash = self._entries[-1]["entry_hash"] if self._entries else GENESIS
        body = {
            "sequence": sequence, "previous_entry_hash": previous_hash,
            "criteria_id": criteria["criteria_id"], "version": criteria["version"],
            "criteria_sha256": digest(criteria), "criteria": criteria,
        }
        entry = {**body, "entry_hash": digest(body)}
        self._entries.append(entry)
        try:
            self._persist()
        except Exception:
            # A failed durable write must not leave the live registry ahead
            # of its persisted ledger.
            self._entries.pop()
            raise
        return deepcopy(entry)

    def verify(self, *, expected_head_sha256: str | None = None) -> dict:
        """Verify hash integrity, schema, per-criteria version history and trust anchor."""
        if expected_head_sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}", expected_head_sha256):
            return {"status": "FAIL", "reason": "external_checkpoint_format_invalid"}
        previous = GENESIS
        latest_versions: dict[str, tuple[int, int, int]] = {}
        seen_revisions: set[tuple[str, str]] = set()
        for index, entry in enumerate(self._entries):
            if not isinstance(entry, Mapping):
                return {"status": "FAIL", "index": index, "reason": "ledger_entry_invalid"}
            body = {k: v for k, v in entry.items() if k != "entry_hash"}
            sequence = entry.get("sequence")
            if (isinstance(sequence, bool) or sequence != index
                    or entry.get("previous_entry_hash") != previous):
                return {"status": "FAIL", "index": index, "reason": "ledger_chain_discontinuity"}
            criteria = entry.get("criteria")
            if not isinstance(criteria, Mapping):
                return {"status": "FAIL", "index": index, "reason": "criteria_schema_invalid"}
            if digest(criteria) != entry.get("criteria_sha256"):
                return {"status": "FAIL", "index": index, "reason": "criteria_digest_mismatch"}
            if digest(body) != entry.get("entry_hash"):
                return {"status": "FAIL", "index": index, "reason": "ledger_entry_hash_mismatch"}
            try:
                normalized = validate_criteria(criteria)
                if normalized != criteria:
                    raise ValueError("noncanonical criteria")
            except (KeyError, TypeError, ValueError):
                return {"status": "FAIL", "index": index, "reason": "criteria_schema_invalid"}
            criteria_id, version = criteria["criteria_id"], criteria["version"]
            if entry.get("criteria_id") != criteria_id or entry.get("version") != version:
                return {"status": "FAIL", "index": index, "reason": "ledger_criteria_metadata_mismatch"}
            revision = (criteria_id, version)
            current = tuple(int(part) for part in version.split("."))
            # Monotonicity is the stronger history invariant: a repeated or
            # downgraded version is rejected as a non-increasing revision
            # before the more specific duplicate diagnostic is considered.
            if criteria_id in latest_versions and current <= latest_versions[criteria_id]:
                return {"status": "FAIL", "index": index, "reason": "criteria_version_not_monotonic"}
            if revision in seen_revisions:
                return {"status": "FAIL", "index": index, "reason": "criteria_revision_duplicate"}
            seen_revisions.add(revision)
            latest_versions[criteria_id] = current
            previous = entry["entry_hash"]
        if expected_head_sha256 is not None and previous != expected_head_sha256:
            return {"status": "FAIL", "reason": "external_checkpoint_mismatch",
                    "expected_head_sha256": expected_head_sha256, "actual_head_sha256": previous}
        return {"status": "PASS", "entry_count": len(self._entries),
                "head_sha256": previous, "criteria_revisions": len(self._entries),
                "external_checkpoint": "PASS" if expected_head_sha256 is not None else "ABSENT"}

    def _persist(self) -> None:
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"schema": "genesis.integrity-criteria-ledger",
                   "schema_version": "1.0.0", "entries": self._entries}
        data = canonical(payload) + b"\n"
        temp = self.path.with_name(self.path.name + ".tmp")
        temp.write_bytes(data)
        temp.replace(self.path)

    def _load(self) -> None:
        payload = json.loads(self.path.read_text(encoding="utf-8"))
        if (not isinstance(payload, Mapping)
                or payload.get("schema") != "genesis.integrity-criteria-ledger"
                or payload.get("schema_version") != "1.0.0"):
            raise ValueError("unsupported criteria ledger schema/version")
        if not isinstance(payload.get("entries"), list):
            raise ValueError("criteria ledger entries must be a list")
        self._entries = payload["entries"]
        result = self.verify()
        if result["status"] != "PASS":
            raise ValueError(f"criteria ledger verification failed: {result}")
