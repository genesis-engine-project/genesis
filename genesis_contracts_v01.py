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

from copy import deepcopy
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
PLAN_SCHEMA = "genesis.plan"
EXECUTION_SCHEMA = "genesis.execution"
STATE_SCHEMA = "genesis.state"
CAPABILITY_SCHEMA = "genesis.capability"
RUN_MANIFEST_SCHEMA = "genesis.run-manifest"
RELEASE_SCHEMA = "genesis.release"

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
    detached = deepcopy(dict(record))
    canonical_json(detached)  # Reject non-JSON and non-finite authority fields.
    return detached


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
    authority_digest = sha256_value(auth)
    try:
        verifier_input = deepcopy(auth)
        verified = signature_verifier(verifier_input)
    except Exception as exc:  # verifier failure is an epistemic outcome, not approval
        return {"status": Status.UNKNOWN.value, "reason": f"signature_verification_error: {type(exc).__name__}"}
    try:
        unchanged = sha256_value(verifier_input) == authority_digest
    except (TypeError, ValueError):
        unchanged = False
    if not unchanged:
        return {"status": Status.FAIL.value, "reason": "signature_verifier_mutated_authority"}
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




def _string_list(value: Any, field: str, *, non_empty: bool = False) -> list[str]:
    if not isinstance(value, list) or (non_empty and not value):
        raise ValueError(f"{field} must be a {'non-empty ' if non_empty else ''}list")
    if any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"{field} must contain non-empty strings")
    return list(value)


def validate_plan(record: Mapping[str, Any]) -> dict:
    """Validate an execution DAG; creative discovery/revision is not constrained to a DAG."""
    if not isinstance(record, Mapping) or record.get("schema") != PLAN_SCHEMA or record.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported plan schema/version")
    for field in ("plan_id", "intent_id"):
        require_text(record.get(field), field)
    require_timestamp(record.get("created_at"), "created_at")
    status = validate_status(record.get("status"))
    nodes = record.get("nodes")
    edges = record.get("edges", [])
    if not isinstance(nodes, list) or not nodes:
        raise ValueError("plan.nodes must be a non-empty list")
    if not isinstance(edges, list):
        raise ValueError("plan.edges must be a list")
    ids = []
    for index, node in enumerate(nodes):
        if not isinstance(node, Mapping):
            raise ValueError(f"plan.nodes[{index}] must be an object")
        for field in ("process_id", "capability", "worker_version"):
            require_text(node.get(field), f"plan.nodes[{index}].{field}")
        _string_list(node.get("requires", []), f"plan.nodes[{index}].requires")
        _string_list(node.get("produces", []), f"plan.nodes[{index}].produces")
        ids.append(node["process_id"])
    if len(set(ids)) != len(ids):
        raise ValueError("plan process IDs must be unique")
    known = set(ids)
    adjacency = {node_id: [] for node_id in ids}
    indegree = {node_id: 0 for node_id in ids}
    seen = set()
    for index, edge in enumerate(edges):
        if not isinstance(edge, Mapping):
            raise ValueError(f"plan.edges[{index}] must be an object")
        source = require_text(edge.get("from"), f"plan.edges[{index}].from")
        target = require_text(edge.get("to"), f"plan.edges[{index}].to")
        if source not in known or target not in known or source == target:
            raise ValueError(f"plan.edges[{index}] has invalid endpoints")
        if (source, target) in seen:
            raise ValueError(f"plan.edges[{index}] is duplicated")
        seen.add((source, target))
        adjacency[source].append(target)
        indegree[target] += 1
    ready = [node_id for node_id, degree in indegree.items() if degree == 0]
    visited = 0
    while ready:
        current = ready.pop()
        visited += 1
        for target in adjacency[current]:
            indegree[target] -= 1
            if indegree[target] == 0:
                ready.append(target)
    if visited != len(ids):
        raise ValueError("execution plan contains a dependency cycle")
    if status == Status.PASS.value and not record.get("selected_capabilities", ids):
        raise ValueError("PASS plan requires selected capabilities")
    _string_list(record.get("selected_capabilities", ids), "selected_capabilities", non_empty=True)
    return dict(record)


def validate_execution(record: Mapping[str, Any]) -> dict:
    if not isinstance(record, Mapping) or record.get("schema") != EXECUTION_SCHEMA or record.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported execution schema/version")
    for field in ("execution_id", "run_id", "intent_id", "plan_id"):
        require_text(record.get(field), field)
    validate_status(record.get("status"))
    started = require_timestamp(record.get("started_at"), "started_at")
    finished_value = record.get("finished_at")
    if finished_value is not None:
        finished = require_timestamp(finished_value, "finished_at")
        if finished < started:
            raise ValueError("finished_at cannot precede started_at")
    attempt = record.get("attempt", 1)
    if not isinstance(attempt, int) or isinstance(attempt, bool) or attempt < 1:
        raise ValueError("attempt must be a positive integer")
    _string_list(record.get("event_ids", []), "event_ids")
    invocations = record.get("worker_invocations", [])
    if not isinstance(invocations, list) or any(not isinstance(x, Mapping) for x in invocations):
        raise ValueError("worker_invocations must be a list of objects")
    return dict(record)


def validate_state(record: Mapping[str, Any]) -> dict:
    if not isinstance(record, Mapping) or record.get("schema") != STATE_SCHEMA or record.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported state schema/version")
    for field in ("state_id", "run_id", "snapshot_ref"):
        require_text(record.get(field), field)
    validate_status(record.get("status"))
    sequence = record.get("sequence")
    if not isinstance(sequence, int) or isinstance(sequence, bool) or sequence < 0:
        raise ValueError("state.sequence must be a non-negative integer")
    require_sha256(record.get("state_sha256"), "state_sha256")
    require_sha256(record.get("event_head_sha256"), "event_head_sha256")
    require_timestamp(record.get("created_at"), "created_at")
    return dict(record)


def validate_capability(record: Mapping[str, Any]) -> dict:
    if not isinstance(record, Mapping) or record.get("schema") != CAPABILITY_SCHEMA or record.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported capability schema/version")
    for field in ("capability_id", "version", "producer_id", "contract_ref", "source_ref"):
        require_text(record.get(field), field)
    status = validate_status(record.get("admission_status"))
    tests = _string_list(record.get("test_evidence_refs", []), "test_evidence_refs")
    verifier = record.get("independent_verifier_id")
    if verifier is not None:
        require_text(verifier, "independent_verifier_id")
    if status == Status.PASS.value:
        if not tests or not verifier or verifier == record["producer_id"]:
            raise ValueError("PASS capability admission requires tests and a distinct independent verifier")
        require_text(record.get("admission_decision_ref"), "admission_decision_ref")
    return dict(record)


def validate_run_manifest(record: Mapping[str, Any]) -> dict:
    if not isinstance(record, Mapping) or record.get("schema") != RUN_MANIFEST_SCHEMA or record.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported run manifest schema/version")
    for field in ("run_id", "intent_id", "plan_id", "execution_id"):
        require_text(record.get(field), field)
    status = validate_status(record.get("status"))
    require_sha256(record.get("event_head_sha256"), "event_head_sha256")
    require_timestamp(record.get("created_at"), "created_at")
    artifacts = record.get("artifact_refs")
    evidence = record.get("evidence_refs")
    authorities = _string_list(record.get("authority_decision_refs", []), "authority_decision_refs")
    if not isinstance(artifacts, list) or not isinstance(evidence, list):
        raise ValueError("artifact_refs and evidence_refs must be lists")
    for item in artifacts:
        if not isinstance(item, Mapping):
            raise ValueError("artifact_refs entries must be objects")
        require_text(item.get("artifact_id"), "artifact_refs.artifact_id")
        require_sha256(item.get("sha256"), "artifact_refs.sha256")
    for item in evidence:
        if not isinstance(item, Mapping):
            raise ValueError("evidence_refs entries must be objects")
        require_text(item.get("evidence_id"), "evidence_refs.evidence_id")
        require_sha256(item.get("subject_sha256"), "evidence_refs.subject_sha256")
        validate_status(item.get("status"))
    if status == Status.PASS.value:
        if not artifacts or not evidence or not authorities:
            raise ValueError("PASS run manifest requires artifacts, evidence and authority references")
        artifact_hashes = {item["sha256"] for item in artifacts}
        evidence_hashes = {item["subject_sha256"] for item in evidence if item["status"] == Status.PASS.value}
        if evidence_hashes != artifact_hashes:
            raise ValueError("PASS run manifest requires current PASS evidence for every artifact")
    return dict(record)


def validate_release(record: Mapping[str, Any]) -> dict:
    if not isinstance(record, Mapping) or record.get("schema") != RELEASE_SCHEMA or record.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported release schema/version")
    for field in ("release_id", "run_id", "intent_id"):
        require_text(record.get(field), field)
    status = validate_status(record.get("status"))
    decision = record.get("decision")
    if not isinstance(decision, str) or decision not in {"RELEASE", "REJECT", "HOLD"}:
        raise ValueError("release decision must be RELEASE, REJECT or HOLD")
    require_sha256(record.get("manifest_sha256"), "manifest_sha256")
    require_timestamp(record.get("created_at"), "created_at")
    artifacts = record.get("artifact_refs")
    evidence = record.get("evidence_refs")
    authorities = _string_list(record.get("authority_decision_refs", []), "authority_decision_refs")
    if not isinstance(artifacts, list) or not isinstance(evidence, list):
        raise ValueError("release artifact_refs and evidence_refs must be lists")
    for item in artifacts:
        if not isinstance(item, Mapping):
            raise ValueError("release artifact refs must be objects")
        require_text(item.get("artifact_id"), "release artifact_id")
        require_sha256(item.get("sha256"), "release artifact sha256")
    for item in evidence:
        if not isinstance(item, Mapping):
            raise ValueError("release evidence refs must be objects")
        require_text(item.get("evidence_id"), "release evidence_id")
        require_sha256(item.get("subject_sha256"), "release evidence subject_sha256")
        validate_status(item.get("status"))
    if status == Status.PASS.value and decision == "RELEASE":
        if not artifacts or not authorities or not evidence:
            raise ValueError("PASS release requires artifacts, authority and evidence")
        hashes = {item["sha256"] for item in artifacts}
        evidence_hashes = {item["subject_sha256"] for item in evidence if item["status"] == Status.PASS.value}
        if evidence_hashes != hashes:
            raise ValueError("PASS release requires current independent PASS evidence for every artifact")
    return dict(record)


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
        "event_id": f"{run_id}:{sequence}",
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
        if event.get("sequence") != index or isinstance(event.get("sequence"), bool):
            return {"status": Status.FAIL.value, "index": index, "reason": "sequence_gap"}
        if not isinstance(event.get("run_id"), str) or not event.get("run_id").strip():
            return {"status": Status.FAIL.value, "index": index, "reason": "run_id_missing"}
        if run_id is None:
            run_id = event["run_id"]
        elif event["run_id"] != run_id:
            return {"status": Status.FAIL.value, "index": index, "reason": "run_id_mismatch"}
        if event.get("previous_event_hash") != previous:
            return {"status": Status.FAIL.value, "index": index, "reason": "chain_link_mismatch"}
        try:
            expected = build_event(
                run_id=event["run_id"],
                sequence=event["sequence"],
                kind=event["kind"],
                actor=event["actor"],
                occurred_at=event["occurred_at"],
                payload=event["payload"],
                previous_event_hash=event.get("previous_event_hash"),
            )
        except (KeyError, TypeError, ValueError):
            return {"status": Status.FAIL.value, "index": index, "reason": "event_invalid"}
        if event.get("event_id") != expected["event_id"]:
            return {"status": Status.FAIL.value, "index": index, "reason": "event_id_mismatch"}
        if event.get("schema") != EVENT_SCHEMA or event.get("schema_version") != SCHEMA_VERSION:
            return {"status": Status.FAIL.value, "index": index, "reason": "schema_mismatch"}
        if event.get("event_hash") != expected["event_hash"]:
            return {"status": Status.FAIL.value, "index": index, "reason": "event_hash_mismatch"}
        previous = event["event_hash"]
    return {
        "status": Status.PASS.value,
        "events": len(events),
        "head_hash": previous,
        "external_checkpoint": Status.ABSENT.value,
        "limitation": "hash-chain integrity is not protection against full-history rewrite",
    }
