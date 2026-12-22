#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed worker admission contract v0.1.

This evaluates evidence supplied for a worker candidate. It does not build or
execute the sandbox, manage cryptographic keys, or grant production authority.
A real signature verifier and a trusted admission policy are mandatory.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, Callable, Mapping

from genesis_contracts_v01 import (
    Status, require_sha256, require_text, require_timestamp, sha256_value,
)


SCHEMA = "genesis.worker-candidate"
VERSION = "0.1.0"


def _git_sha(value: Any, field: str) -> str:
    if not isinstance(value, str) or len(value) not in {40, 64}:
        raise ValueError(f"{field} must be a 40- or 64-character Git object ID")
    try:
        int(value, 16)
    except ValueError as exc:
        raise ValueError(f"{field} must be hexadecimal") from exc
    return value.lower()


def validate_candidate(candidate: Mapping[str, Any]) -> dict:
    if not isinstance(candidate, Mapping):
        raise ValueError("candidate must be an object")
    if candidate.get("schema") != SCHEMA or candidate.get("schema_version") != VERSION:
        raise ValueError("unsupported worker candidate schema/version")
    for field in ("candidate_id", "capability", "worker_version", "producer_id"):
        require_text(candidate.get(field), field)

    source = candidate.get("source")
    contract = candidate.get("contract")
    tests = candidate.get("test_evidence")
    sandbox = candidate.get("sandbox")
    independent = candidate.get("independent_verification")
    authority = candidate.get("authority")
    if not all(isinstance(x, Mapping) for x in (source, contract, tests, sandbox, independent, authority)):
        raise ValueError("source, contract, test_evidence, sandbox, independent_verification and authority must be objects")

    require_text(source.get("repository"), "source.repository")
    _git_sha(source.get("commit_sha"), "source.commit_sha")
    require_text(source.get("path"), "source.path")
    require_sha256(source.get("sha256"), "source.sha256")
    require_text(source.get("license"), "source.license")

    require_text(contract.get("schema"), "contract.schema")
    require_text(contract.get("version"), "contract.version")
    require_sha256(contract.get("sha256"), "contract.sha256")

    if tests.get("status") != Status.PASS.value:
        raise ValueError("test_evidence.status must be PASS")
    require_text(tests.get("suite_ref"), "test_evidence.suite_ref")
    _git_sha(tests.get("run_sha"), "test_evidence.run_sha")
    for field in ("positive_cases", "negative_cases", "failure_injection_cases"):
        value = tests.get(field)
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError(f"test_evidence.{field} must be a positive integer")
    raw_refs = tests.get("raw_evidence_refs")
    if not isinstance(raw_refs, list) or not raw_refs or any(not isinstance(x, str) or not x.strip() for x in raw_refs):
        raise ValueError("test_evidence.raw_evidence_refs must be non-empty")

    require_text(sandbox.get("profile_id"), "sandbox.profile_id")
    fs_scope = sandbox.get("filesystem_scope")
    if not isinstance(fs_scope, list) or not fs_scope or any(not isinstance(x, str) or not x.strip() for x in fs_scope):
        raise ValueError("sandbox.filesystem_scope must be a non-empty allowlist")
    network_access = sandbox.get("network_access")
    if not isinstance(network_access, str) or network_access not in {"DENY", "ALLOWLIST"}:
        raise ValueError("sandbox.network_access must be DENY or ALLOWLIST")
    if sandbox.get("network_access") == "ALLOWLIST":
        hosts = sandbox.get("network_allowlist")
        if not isinstance(hosts, list) or not hosts or any(not isinstance(x, str) or not x.strip() for x in hosts):
            raise ValueError("network ALLOWLIST requires explicit network_allowlist")
    limits = sandbox.get("resource_limits")
    if not isinstance(limits, Mapping):
        raise ValueError("sandbox.resource_limits must be an object")
    for field in ("cpu_seconds", "memory_mb", "process_count", "timeout_seconds"):
        value = limits.get(field)
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError(f"sandbox.resource_limits.{field} must be a positive integer")

    require_text(independent.get("verifier_id"), "independent_verification.verifier_id")
    if independent.get("status") != Status.PASS.value:
        raise ValueError("independent_verification.status must be PASS")
    if independent.get("subject_sha256") != source.get("sha256"):
        raise ValueError("independent verification must bind to the exact worker SHA-256")
    evidence_refs = independent.get("evidence_refs")
    if not isinstance(evidence_refs, list) or not evidence_refs or any(not isinstance(x, str) or not x.strip() for x in evidence_refs):
        raise ValueError("independent_verification.evidence_refs must be non-empty")
    if independent.get("verifier_id") == candidate.get("producer_id"):
        raise ValueError("independent verifier must differ from worker producer")

    require_text(authority.get("decision_id"), "authority.decision_id")
    require_text(authority.get("principal_id"), "authority.principal_id")
    require_text(authority.get("role"), "authority.role")
    if authority.get("decision") != "APPROVED":
        raise ValueError("worker admission authority must be APPROVED")
    scope = authority.get("scope")
    if (not isinstance(scope, list) or not all(isinstance(x, str) and x.strip() for x in scope)
            or f"admit-worker:{candidate['candidate_id']}" not in scope):
        raise ValueError("authority scope must include this exact worker candidate")
    signature = authority.get("signature")
    if not isinstance(signature, Mapping):
        raise ValueError("authority.signature must be an object")
    for field in ("algorithm", "key_id", "value"):
        require_text(signature.get(field), f"authority.signature.{field}")
    require_timestamp(authority.get("issued_at"), "authority.issued_at")
    require_timestamp(authority.get("expires_at"), "authority.expires_at")
    if require_timestamp(authority["expires_at"], "authority.expires_at") <= require_timestamp(authority["issued_at"], "authority.issued_at"):
        raise ValueError("authority expiry must follow issuance")

    dependencies = candidate.get("dependencies")
    limitations = candidate.get("limitations")
    if not isinstance(dependencies, list) or not isinstance(limitations, list):
        raise ValueError("dependencies and limitations must be lists")
    dependency_keys = []
    for item in dependencies:
        if not isinstance(item, Mapping):
            raise ValueError("each dependency must be an object")
        require_text(item.get("name"), "dependencies[].name")
        require_text(item.get("version"), "dependencies[].version")
        dependency_keys.append((item["name"], item["version"]))
    if len(set(dependency_keys)) != len(dependency_keys):
        raise ValueError("dependencies must not contain duplicate name/version pairs")
    if any(not isinstance(item, str) or not item.strip() for item in limitations):
        raise ValueError("limitations must contain non-empty strings")
    # Detach nested structures from caller-owned mutable objects. Admission
    # hashes and signature checks must observe one immutable logical snapshot.
    record = deepcopy(dict(candidate))
    sha256_value(record)  # Reject values that cannot be canonically represented.
    return record


def evaluate_worker_admission(
    candidate: Mapping[str, Any],
    *,
    policy: Mapping[str, Any] | None,
    signature_verifier: Callable[[Mapping[str, Any]], bool] | None,
    now: datetime | None = None,
) -> dict:
    """Return ACCEPTED only after evidence, authority and policy all verify."""
    try:
        record = validate_candidate(candidate)
    except (TypeError, ValueError) as exc:
        return {"status": Status.BLOCKED.value, "reason": f"candidate_invalid: {exc}"}

    authority = record["authority"]
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        return {"status": Status.FAIL.value, "reason": "admission_clock_must_be_timezone_aware"}
    current = current.astimezone(timezone.utc)
    issued = require_timestamp(authority["issued_at"], "authority.issued_at")
    expires = require_timestamp(authority["expires_at"], "authority.expires_at")
    if current < issued or current >= expires:
        return {"status": Status.BLOCKED.value, "reason": "admission_authority_not_current"}

    if not isinstance(policy, Mapping):
        return {"status": Status.BLOCKED.value, "reason": "admission_policy_unavailable"}
    principals = policy.get("principals")
    principal = principals.get(authority["principal_id"]) if isinstance(principals, Mapping) else None
    if not isinstance(principal, Mapping):
        return {"status": Status.BLOCKED.value, "reason": "admission_principal_not_trusted"}
    roles, actions = principal.get("roles"), principal.get("actions")
    if not isinstance(roles, list) or not isinstance(actions, list):
        return {"status": Status.FAIL.value, "reason": "admission_policy_malformed"}
    if authority["role"] not in roles or "admit_worker" not in actions:
        return {"status": Status.BLOCKED.value, "reason": "admission_action_not_authorized"}
    if not callable(signature_verifier):
        return {"status": Status.UNAVAILABLE.value, "reason": "admission_signature_verifier_unavailable"}
    candidate_digest = sha256_value(record)
    try:
        verifier_input = deepcopy(record)
        verified = signature_verifier(verifier_input)
    except Exception as exc:
        return {"status": Status.UNKNOWN.value, "reason": f"admission_signature_error: {type(exc).__name__}"}
    try:
        unchanged = sha256_value(verifier_input) == candidate_digest
    except (TypeError, ValueError):
        unchanged = False
    if not unchanged:
        return {"status": Status.FAIL.value, "reason": "admission_signature_verifier_mutated_candidate"}
    if verified is not True:
        return {"status": Status.FAIL.value, "reason": "admission_signature_invalid"}

    return {
        "status": Status.PASS.value,
        "decision": "ADMISSION_ACCEPTED",
        "candidate_id": record["candidate_id"],
        "capability": record["capability"],
        "candidate_sha256": candidate_digest,
        "authority_decision_id": authority["decision_id"],
        "verifier_id": record["independent_verification"]["verifier_id"],
        "limitations": list(record["limitations"]),
        "scope_note": "Admission record accepted; sandbox execution and production authority are separate controls.",
    }
