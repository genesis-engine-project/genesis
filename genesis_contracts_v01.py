#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS canonical contract primitives v0.1.

This module defines structural contracts and fail-closed decision semantics.
It deliberately does NOT implement a cryptographic signature algorithm:
execution authorization requires an explicitly supplied signature verifier
and authority policy. A structurally valid record is not proof of truth.
stdlib only.
"""
from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
from typing import Any, Callable, Mapping


SCHEMA_VERSION = "0.1.0"
INTENT_SCHEMA = "genesis.intent"
AUTHORITY_SCHEMA = "genesis.authority-decision"
EVIDENCE_SCHEMA = "genesis.evidence"
ARTIFACT_SCHEMA = "genesis.artifact"
EVENT_SCHEMA = "genesis.event"

class Status(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"
    ABSENT = "ABSENT"
    UNAVAILABLE = "UNAVAILABLE"
    NOT_RUN = "NOT_RUN"
    INCONCLUSIVE = "INCONCLUSIVE"
    BLOCKED = "BLOCKED"
    PARTIAL = "PARTIAL"


def canonical_json(value: Any) -> bytes:
    """Canonical UTF-8 JSON; NaN/Infinity and non-JSON values are rejected."""
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def sha256_value(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def require_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def require_sha256(value: Any, field: str) -> str:
    if not isinstance(value, str) or len(value) != 64:
        raise ValueError(f"{field} must be a 64-character SHA-256 hex digest")
    try:
        int(value, 16)
    except ValueError as exc:
        raise ValueError(f"{field} must be hexadecimal") from exc
    return value.lower()


def require_timestamp(value: Any, field: str) -> datetime:
    require_text(value, field)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc)


def validate_status(value: Any) -> str:
    if not isinstance(value, str) or value not in {s.value for s in Status}:
        raise ValueError("status must be one of the explicit GENESIS states")
    return value


def validate_intent(record: Mapping[str, Any]) -> dict:
    if not isinstance(record, Mapping):
        raise ValueError("intent must be an object")
    if record.get("schema") != INTENT_SCHEMA or record.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported intent schema/version")
    intent_id = require_text(record.get("intent_id"), "intent_id")
    objective = require_text(record.get("objective"), "objective")
    outputs = record.get("required_outputs")
    if not isinstance(outputs, list) or not outputs:
        raise ValueError("required_outputs must be a non-empty list")
    if any(not isinstance(item, str) or not item.strip() for item in outputs):
        raise ValueError("required_outputs must contain non-empty strings")
    if len(set(outputs)) != len(outputs):
        raise ValueError("required_outputs must be unique")
    for field in ("constraints", "acceptance_criteria", "preferences"):
        if not isinstance(record.get(field, {}), Mapping):
            raise ValueError(f"{field} must be an object")
    return {
        "schema": INTENT_SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "intent_id": intent_id,
        "objective": objective,
        "required_outputs": list(outputs),
        "constraints": dict(record.get("constraints", {})),
        "acceptance_criteria": dict(record.get("acceptance_criteria", {})),
        "preferences": dict(record.get("preferences", {})),
    }


def validate_authority_decision(record: Mapping[str, Any]) -> dict:
    """Validate shape only; this function never authenticates a signature."""
    if not isinstance(record, Mapping):
        raise ValueError("authority decision must be an object")
    if record.get("schema") != AUTHORITY_SCHEMA or record.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported authority decision schema/version")
    authority = record.get("authority")
    signature = record.get("signature")
    scope = record.get("scope")
    if not isinstance(authority, Mapping) or not isinstance(signature, Mapping):
        raise ValueError("authority and signature must be objects")
    if not isinstance(scope, list) or not scope:
        raise ValueError("scope must be a non-empty list")
    if any(not isinstance(item, str) or not item.strip() for item in scope):
        raise ValueError("scope entries must be non-empty strings")
    decision = record.get("decision")
    if decision not in {"APPROVED", "DENIED", "PENDING"}:
        raise ValueError("decision must be APPROVED, DENIED or PENDING")
    require_text(record.get("decision_id"), "decision_id")
    require_text(record.get("intent_id"), "intent_id")
    require_text(authority.get("principal_id"), "authority.principal_id")
    require_text(authority.get("role"), "authority.role")
    require_text(signature.get("algorithm"), "signature.algorithm")
    require_text(signature.get("key_id"), "signature.key_id")
    require_text(signature.get("value"), "signature.value")
    issued = require_timestamp(record.get("issued_at"), "issued_at")
    expires = require_timestamp(record.get("expires_at"), "expires_at")
    if expires <= issued:
        raise ValueError("expires_at must be later than issued_at")
    return dict(record)


def authorize_intent(
    intent: Mapping[str, Any],
    decision: Mapping[str, Any] | None,
    *,
    policy: Mapping[str, Any] | None,
    signature_verifier: Callable[[Mapping[str, Any]], bool] | None,
    now: datetime | None = None,
) -> dict:
    """Fail-closed authorization; no policy or verifier means no execution."""
    try:
        spec = validate_intent(intent)
    except (TypeError, ValueError) as exc:
        return {"status": Status.FAIL.value, "reason": f"invalid_intent: {exc}"}
    if decision is None:
        return {"status": Status.BLOCKED.value, "reason": "authority_decision_absent"}
    try:
        auth = validate_authority_decision(decision)
    except (TypeError, ValueError) as exc:
        return {"status": Status.FAIL.value, "reason": f"invalid_authority_decision: {exc}"}
    if auth["intent_id"] != spec["intent_id"]:
        return {"status": Status.BLOCKED.value, "reason": "intent_scope_mismatch"}
    if auth["decision"] != "APPROVED":
        return {"status": Status.BLOCKED.value, "reason": "decision_not_approved"}
    if "execute" not in auth["scope"] or f"intent:{spec['intent_id']}" not in auth["scope"]:
        return {"status": Status.BLOCKED.value, "reason": "execution_scope_missing"}
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        return {"status": Status.FAIL.value, "reason": "authorization_clock_must_be_timezone_aware"}
    current = current.astimezone(timezone.utc)
    issued = require_timestamp(auth["issued_at"], "issued_at")
    expires = require_timestamp(auth["expires_at"], "expires_at")
    if current < issued or current >= expires:
        return {"status": Status.BLOCKED.value, "reason": "decision_not_current"}
    if not isinstance(policy, Mapping):
        return {"status": Status.BLOCKED.value, "reason": "authority_policy_unavailable"}
    try:
        require_text(policy.get("version"), "policy.version")
    except ValueError:
        return {"status": Status.FAIL.value, "reason": "authority_policy_invalid"}
    principals = policy.get("principals")
    principal = principals.get(auth["authority"]["principal_id"]) if isinstance(principals, Mapping) else None
    if not isinstance(principal, Mapping):
        return {"status": Status.BLOCKED.value, "reason": "principal_not_trusted"}
    roles = principal.get("roles")
    allowed = principal.get("actions")
    if (not isinstance(roles, list) or not all(isinstance(x, str) for x in roles)
            or not isinstance(allowed, list) or not all(isinstance(x, str) for x in allowed)):
        return {"status": Status.FAIL.value, "reason": "principal_policy_invalid"}
    if auth["authority"]["role"] not in roles:
        return {"status": Status.BLOCKED.value, "reason": "role_not_authorized"}
    if "execute" not in allowed:
        return {"status": Status.BLOCKED.value, "reason": "action_not_authorized"}
    if not callable(signature_verifier):
        return {"status": Status.UNAVAILABLE.value, "reason": "signature_verifier_unavailable"}
    try:
        verified = signature_verifier(auth)
    except Exception as exc:  # verifier failure is an epistemic outcome, not approval
        return {"status": Status.UNKNOWN.value, "reason": f"signature_verification_error: {type(exc).__name__}"}
    if verified is not True:
        return {"status": Status.FAIL.value, "reason": "signature_invalid"}
    return {
        "status": Status.PASS.value,
        "intent_id": spec["intent_id"],
        "decision_id": auth["decision_id"],
        "authority_id": auth["authority"]["principal_id"],
        "policy_version": policy.get("version"),
        "signature_verified": True,
    }


def validate_evidence(record: Mapping[str, Any]) -> dict:
    if not isinstance(record, Mapping):
        raise ValueError("evidence must be an object")
    if record.get("schema") != EVIDENCE_SCHEMA or record.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported evidence schema/version")
    for field in ("evidence_id", "claim_id", "subject_ref", "method", "verifier_id"):
        require_text(record.get(field), field)
    require_sha256(record.get("subject_sha256"), "subject_sha256")
    require_timestamp(record.get("observed_at"), "observed_at")
    status = validate_status(record.get("status"))
    refs = record.get("raw_evidence_refs")
    if not isinstance(refs, list) or any(not isinstance(x, str) or not x.strip() for x in refs):
        raise ValueError("raw_evidence_refs must be a list of non-empty strings")
    producer = record.get("producer_id")
    if status == Status.PASS.value:
        require_text(producer, "producer_id")
        if producer == record["verifier_id"]:
            raise ValueError("PASS evidence requires a verifier distinct from the producer")
    elif producer is not None:
        require_text(producer, "producer_id")
    if status == Status.PASS.value and not refs:
        raise ValueError("PASS evidence requires raw evidence references")
    return dict(record)


def evidence_is_current(record: Mapping[str, Any], subject_sha256: str) -> bool:
    evidence = validate_evidence(record)
    return evidence["subject_sha256"] == require_sha256(subject_sha256, "subject_sha256")


def validate_artifact(record: Mapping[str, Any]) -> dict:
    if not isinstance(record, Mapping):
        raise ValueError("artifact must be an object")
    if record.get("schema") != ARTIFACT_SCHEMA or record.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported artifact schema/version")
    for field in ("artifact_id", "artifact_type", "producer_id"):
        require_text(record.get(field), field)
    require_sha256(record.get("sha256"), "sha256")
    inputs = record.get("input_refs", [])
    provenance = record.get("provenance_refs", [])
    if not isinstance(inputs, list) or not isinstance(provenance, list):
        raise ValueError("input_refs and provenance_refs must be lists")
    if any(not isinstance(x, str) or not x.strip() for x in inputs + provenance):
        raise ValueError("artifact references must be non-empty strings")
    require_timestamp(record.get("created_at"), "created_at")
    return dict(record)


def build_event(*, run_id: str, sequence: int, kind: str, actor: str,
                occurred_at: str, payload: Mapping[str, Any],
                previous_event_hash: str | None = None) -> dict:
    require_text(run_id, "run_id")
    require_text(kind, "kind")
    require_text(actor, "actor")
    require_timestamp(occurred_at, "occurred_at")
    if not isinstance(sequence, int) or isinstance(sequence, bool) or sequence < 0:
        raise ValueError("sequence must be a non-negative integer")
    if not isinstance(payload, Mapping):
        raise ValueError("payload must be an object")
    if previous_event_hash is not None:
        require_sha256(previous_event_hash, "previous_event_hash")
    body = {
        "schema": EVENT_SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "sequence": sequence,
        "kind": kind,
        "actor": actor,
        "occurred_at": occurred_at,
        "payload": dict(payload),
        "previous_event_hash": previous_event_hash,
    }
    return {**body, "event_hash": sha256_value(body)}


def verify_event_chain(events: list[Mapping[str, Any]]) -> dict:
    """Verify order and hashes; a hash chain alone is not an external trust anchor."""
    if not events:
        return {"status": Status.ABSENT.value, "events": 0, "reason": "event_chain_empty"}
    previous = None
    run_id = None
    for index, event in enumerate(events):
        if not isinstance(event, Mapping):
            return {"status": Status.FAIL.value, "index": index, "reason": "event_not_object"}
        body = {key: event.get(key) for key in (
            "schema", "schema_version", "run_id", "sequence", "kind", "actor",
            "occurred_at", "payload", "previous_event_hash",
        )}
        if event.get("schema") != EVENT_SCHEMA or event.get("schema_version") != SCHEMA_VERSION:
            return {"status": Status.FAIL.value, "index": index, "reason": "schema_mismatch"}
        if event.get("sequence") != index:
            return {"status": Status.FAIL.value, "index": index, "reason": "sequence_gap"}
        if not isinstance(event.get("run_id"), str) or not event.get("run_id").strip():
            return {"status": Status.FAIL.value, "index": index, "reason": "run_id_missing"}
        if run_id is None:
            run_id = event["run_id"]
        elif event["run_id"] != run_id:
            return {"status": Status.FAIL.value, "index": index, "reason": "run_id_mismatch"}
        if event.get("previous_event_hash") != previous:
            return {"status": Status.FAIL.value, "index": index, "reason": "chain_link_mismatch"}
        if event.get("event_hash") != sha256_value(body):
            return {"status": Status.FAIL.value, "index": index, "reason": "event_hash_mismatch"}
        previous = event["event_hash"]
    return {
        "status": Status.PASS.value,
        "events": len(events),
        "head_hash": previous,
        "external_checkpoint": Status.ABSENT.value,
        "limitation": "hash-chain integrity is not protection against full-history rewrite",
    }
