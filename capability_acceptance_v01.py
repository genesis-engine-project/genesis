#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed completeness gate for per-capability migration passports.

This module decides only whether an evidence passport is complete enough for
independent acceptance. It never admits a capability, grants execution rights,
or establishes that supplied evidence is truthful.
"""
from __future__ import annotations

import hashlib
import json
import re
from copy import deepcopy
from typing import Any, Mapping

SCHEMA = "genesis.capability-passport"
VERSION = "0.1.0"
HEX_OBJECT_ID = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _text(value: Any, field: str, errors: list[str]) -> None:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{field} must be a non-empty string")


def _object_id(value: Any, field: str, errors: list[str]) -> None:
    if not isinstance(value, str) or not HEX_OBJECT_ID.fullmatch(value):
        errors.append(f"{field} must be a full 40- or 64-character Git object ID")


def _sha256(value: Any, field: str, errors: list[str]) -> None:
    if not isinstance(value, str) or not SHA256.fullmatch(value):
        errors.append(f"{field} must be a full SHA-256 digest")


def _evidence_refs(value: Any, field: str, errors: list[str]) -> None:
    if (not isinstance(value, list) or not value
            or any(not isinstance(item, str) or not item.strip() for item in value)):
        errors.append(f"{field} must be a non-empty list of evidence references")


def evaluate_capability_passport(passport: Mapping[str, Any]) -> dict:
    """Return READY_FOR_INDEPENDENT_ACCEPTANCE only for a complete passport.

    A READY result is deliberately not PASS or ADMITTED. Independent acceptance
    and a separate authorized admission decision remain mandatory.
    """
    if not isinstance(passport, Mapping):
        return {"status": "BLOCKED", "errors": ["passport must be an object"]}
    data = deepcopy(dict(passport))
    errors: list[str] = []

    if data.get("schema") != SCHEMA or data.get("schema_version") != VERSION:
        errors.append("unsupported passport schema/version")
    for field in ("capability_id", "capability_name", "source_repository",
                  "source_path", "target_path", "implementation_version",
                  "producer_id", "original_contract_id", "target_contract_id"):
        _text(data.get(field), field, errors)

    _object_id(data.get("source_commit_sha"), "source_commit_sha", errors)
    _object_id(data.get("target_commit_sha"), "target_commit_sha", errors)

    for field in ("source_file_hashes", "target_file_hashes"):
        files = data.get(field)
        if not isinstance(files, list) or not files:
            errors.append(f"{field} must be a non-empty list")
            continue
        seen: set[str] = set()
        for index, item in enumerate(files):
            prefix = f"{field}[{index}]"
            if not isinstance(item, Mapping):
                errors.append(f"{prefix} must be an object")
                continue
            _text(item.get("path"), f"{prefix}.path", errors)
            digest_field = "git_blob_sha" if field == "source_file_hashes" else "sha256"
            if digest_field == "git_blob_sha":
                _object_id(item.get(digest_field), f"{prefix}.{digest_field}", errors)
            else:
                _sha256(item.get(digest_field), f"{prefix}.{digest_field}", errors)
            path = item.get("path")
            if isinstance(path, str):
                if path in seen:
                    errors.append(f"{field} contains duplicate path: {path}")
                seen.add(path)

    license_record = data.get("license")
    if not isinstance(license_record, Mapping):
        errors.append("license must be an object")
    else:
        _text(license_record.get("spdx"), "license.spdx", errors)
        if license_record.get("review_status") != "PASS":
            errors.append("license.review_status must be PASS")
        _evidence_refs(license_record.get("evidence_refs"), "license.evidence_refs", errors)

    for field in ("original_contract", "target_contract"):
        contract = data.get(field)
        if not isinstance(contract, Mapping):
            errors.append(f"{field} must be an object")
            continue
        _text(contract.get("version"), f"{field}.version", errors)
        _sha256(contract.get("sha256"), f"{field}.sha256", errors)
        if contract.get("compatibility_status") != "PASS":
            errors.append(f"{field}.compatibility_status must be PASS")
        _evidence_refs(contract.get("evidence_refs"), f"{field}.evidence_refs", errors)

    tests = data.get("test_suite")
    if not isinstance(tests, Mapping):
        errors.append("test_suite must be an object")
    else:
        if tests.get("status") != "PASS":
            errors.append("test_suite.status must be PASS")
        _text(tests.get("suite_ref"), "test_suite.suite_ref", errors)
        _object_id(tests.get("run_sha"), "test_suite.run_sha", errors)
        for field in ("positive_cases", "negative_cases", "boundary_cases",
                      "mutation_cases", "failure_injection_cases"):
            value = tests.get(field)
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                errors.append(f"test_suite.{field} must be a positive integer")
        _evidence_refs(tests.get("evidence_refs"), "test_suite.evidence_refs", errors)

    recovery = data.get("recovery_test")
    if not isinstance(recovery, Mapping):
        errors.append("recovery_test must be an object")
    else:
        if recovery.get("status") != "PASS":
            errors.append("recovery_test.status must be PASS")
        _text(recovery.get("scenario"), "recovery_test.scenario", errors)
        _evidence_refs(recovery.get("evidence_refs"), "recovery_test.evidence_refs", errors)

    runtime = data.get("runtime_use")
    if not isinstance(runtime, Mapping):
        errors.append("runtime_use must be an object")
    else:
        if runtime.get("status") != "PASS":
            errors.append("runtime_use.status must be PASS")
        _text(runtime.get("run_ref"), "runtime_use.run_ref", errors)
        _sha256(runtime.get("subject_sha256"), "runtime_use.subject_sha256", errors)
        _evidence_refs(runtime.get("evidence_refs"), "runtime_use.evidence_refs", errors)

    verifier = data.get("independent_verifier")
    if not isinstance(verifier, Mapping):
        errors.append("independent_verifier must be an object")
    else:
        _text(verifier.get("verifier_id"), "independent_verifier.verifier_id", errors)
        if verifier.get("verifier_id") == data.get("producer_id"):
            errors.append("independent verifier must differ from producer")
        if verifier.get("status") != "PASS":
            errors.append("independent_verifier.status must be PASS")
        _sha256(verifier.get("subject_sha256"), "independent_verifier.subject_sha256", errors)
        _evidence_refs(verifier.get("evidence_refs"), "independent_verifier.evidence_refs", errors)

    threat = data.get("threat_model")
    if not isinstance(threat, Mapping):
        errors.append("threat_model must be an object")
    else:
        if threat.get("status") != "PASS":
            errors.append("threat_model.status must be PASS")
        _text(threat.get("review_ref"), "threat_model.review_ref", errors)

    rollback = data.get("rollback")
    if not isinstance(rollback, Mapping):
        errors.append("rollback must be an object")
    else:
        if rollback.get("status") != "PASS":
            errors.append("rollback.status must be PASS")
        _text(rollback.get("test_ref"), "rollback.test_ref", errors)

    limitations = data.get("known_limitations")
    if not isinstance(limitations, list) or any(
        not isinstance(item, str) or not item.strip() for item in limitations
    ):
        errors.append("known_limitations must be a list of non-empty strings")

    if data.get("observed_result") != "PASS":
        errors.append("observed_result must be PASS")
    if data.get("admission_status") not in {"NOT_ADMITTED", "PENDING"}:
        errors.append("admission_status must remain NOT_ADMITTED or PENDING")

    # Bind independent/runtime observations to the exact target artifact set.
    target_digests = {
        item.get("sha256") for item in data.get("target_file_hashes", [])
        if isinstance(item, Mapping)
    }
    for field, record in (("runtime_use", runtime), ("independent_verifier", verifier)):
        if isinstance(record, Mapping) and record.get("subject_sha256") not in target_digests:
            errors.append(f"{field}.subject_sha256 must bind to a listed target file digest")

    canonical = json.dumps(data, ensure_ascii=False, sort_keys=True,
                           separators=(",", ":"), allow_nan=False).encode("utf-8")
    return {
        "schema": "genesis.capability-passport-assessment",
        "schema_version": VERSION,
        "status": "BLOCKED" if errors else "READY_FOR_INDEPENDENT_ACCEPTANCE",
        "capability_id": data.get("capability_id"),
        "passport_sha256": hashlib.sha256(canonical).hexdigest(),
        "error_count": len(errors),
        "errors": errors,
        "admission_granted": False,
        "scope_note": (
            "This is an evidence-completeness pre-gate only. It does not retrieve or "
            "authenticate source objects, verify signatures, establish truth, grant "
            "execution authority, or admit the capability. Independent acceptance "
            "and a separate authorized admission decision remain mandatory."
        ),
    }
