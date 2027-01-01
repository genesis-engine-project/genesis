#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed contract for a synthetic two-model / successor-handoff exercise.

This validates recorded structure and lineage only. It does not establish that
agents are genuinely independent, that a distinction is true, or that a human
successor actually exercised free judgment.
"""
from __future__ import annotations
from copy import deepcopy
import hashlib
import json
from datetime import datetime
from typing import Any, Mapping

SCHEMA = "genesis.protohuman-distributed-exercise"
VERSION = "0.1.0"


def digest(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _required_text(obj: Mapping[str, Any], key: str, prefix: str = "") -> str:
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{prefix}{key} must be a non-empty string")
    return value


def handoff_source_payload(record: Mapping[str, Any]) -> dict:
    """Canonical immutable package transferred to a successor.

    Validation outcomes and the handoff decision are append-only events, not
    part of the source package whose digest the handoff references.
    """
    fields = ("schema", "schema_version", "exercise_id", "task", "created_at",
              "protocol_sha256", "case_sha256", "agents", "conflict", "distinction")
    return {key: record[key] for key in fields}


def validate_exercise(record: Mapping[str, Any]) -> dict:
    """Validate a recorded adversarial exercise; never issues a truth verdict."""
    if not isinstance(record, Mapping):
        raise ValueError("exercise must be an object")
    if record.get("schema") != SCHEMA or record.get("schema_version") != VERSION:
        raise ValueError("unsupported exercise schema/version")
    for key in ("exercise_id", "task", "created_at", "protocol_sha256", "case_sha256"):
        _required_text(record, key)
    try:
        created_at = datetime.fromisoformat(record["created_at"].replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("created_at must be ISO-8601") from exc
    if created_at.tzinfo is None or created_at.utcoffset() is None:
        raise ValueError("created_at must include timezone")
    for key in ("protocol_sha256", "case_sha256"):
        value = record[key]
        if len(value) != 64:
            raise ValueError(f"{key} must be a SHA-256 digest")
        try:
            int(value, 16)
        except ValueError as exc:
            raise ValueError(f"{key} must be hexadecimal SHA-256") from exc
    agents = record.get("agents")
    if not isinstance(agents, list) or len(agents) != 2:
        raise ValueError("exactly two model records are required")
    ids = []
    for i, agent in enumerate(agents):
        if not isinstance(agent, Mapping):
            raise ValueError(f"agents[{i}] must be an object")
        for key in ("agent_id", "model_statement", "prediction", "evidence_basis"):
            _required_text(agent, key, f"agents[{i}].")
        ids.append(agent["agent_id"])
    if ids[0] == ids[1]:
        raise ValueError("agent identities must be distinct")
    conflict = record.get("conflict")
    if not isinstance(conflict, Mapping):
        raise ValueError("conflict must be an object")
    for key in ("incompatibility", "shared_observation", "unresolved_question"):
        _required_text(conflict, key, "conflict.")
    distinction = record.get("distinction")
    if not isinstance(distinction, Mapping):
        raise ValueError("distinction must be an object")
    for key in ("distinction_id", "axis", "author_id", "scope", "prediction", "disconfirming_result"):
        _required_text(distinction, key, "distinction.")
    if distinction["author_id"] in ids:
        raise ValueError("distinction author must be distinct from the two initial model authors")
    tests = distinction.get("tests")
    if not isinstance(tests, list) or not tests:
        raise ValueError("distinction.tests must contain at least one test")
    for i, test in enumerate(tests):
        if not isinstance(test, Mapping):
            raise ValueError(f"distinction.tests[{i}] must be an object")
        for key in ("procedure", "expected_observation", "failure_condition"):
            _required_text(test, key, f"distinction.tests[{i}].")
    result = record.get("validation_result")
    if not isinstance(result, Mapping):
        raise ValueError("validation_result must be explicit")
    for key in ("status", "evidence_ref", "limitations"):
        if key == "limitations":
            value = result.get(key)
            if not isinstance(value, list) or not value or any(not isinstance(x, str) or not x.strip() for x in value):
                raise ValueError("validation_result.limitations must be a non-empty list")
        else:
            _required_text(result, key, "validation_result.")
    if result["status"] not in {"SUPPORTED_IN_SCOPE", "NOT_SUPPORTED_IN_SCOPE", "INCONCLUSIVE", "NOT_RUN"}:
        raise ValueError("validation_result.status is not recognized")
    handoff = record.get("handoff")
    if not isinstance(handoff, Mapping):
        raise ValueError("handoff must be an explicit object")
    for key in ("from_id", "to_id", "source_exercise_sha256", "decision", "rationale", "decided_at"):
        _required_text(handoff, key, "handoff.")
    if handoff["from_id"] == handoff["to_id"]:
        raise ValueError("successor must differ from predecessor")
    if handoff["from_id"] != distinction["author_id"]:
        raise ValueError("handoff from_id must match the distinction author")
    if handoff["to_id"] in ids or handoff["to_id"] == distinction["author_id"]:
        raise ValueError("successor must be outside the proposing group")
    if handoff["decision"] not in {"ACCEPT", "REJECT", "REVISE"}:
        raise ValueError("handoff decision must be ACCEPT, REJECT or REVISE")
    try:
        decided_at = datetime.fromisoformat(handoff["decided_at"].replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("handoff.decided_at must be ISO-8601") from exc
    if decided_at.tzinfo is None or decided_at.utcoffset() is None:
        raise ValueError("handoff.decided_at must include timezone")
    if decided_at < created_at:
        raise ValueError("handoff decision cannot precede exercise creation")
    source_hash = handoff["source_exercise_sha256"]
    expected_source_hash = digest(handoff_source_payload(record))
    if source_hash.lower() != expected_source_hash:
        raise ValueError("handoff source_exercise_sha256 does not match the pre-handoff exercise content")
    if len(source_hash) != 64:
        raise ValueError("handoff source hash must be SHA-256")
    try:
        int(source_hash, 16)
    except ValueError as exc:
        raise ValueError("handoff source hash must be hexadecimal") from exc
    if handoff["decision"] == "REJECT" and not handoff.get("rejection_preserves_source"):
        raise ValueError("REJECT must explicitly preserve the inherited source unchanged")
    detached = deepcopy(dict(record))
    detached["exercise_sha256"] = digest({k: v for k, v in detached.items() if k != "exercise_sha256"})
    supplied = record.get("exercise_sha256")
    if supplied is not None and supplied != detached["exercise_sha256"]:
        raise ValueError("exercise_sha256 does not match exercise content")
    return detached
