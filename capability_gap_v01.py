#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS capability gap discovery v0.2.

Compares an Intent's required capabilities with the evidence-labelled registry.
A capability is not satisfied by a module/test label alone: the six completion
dimensions, observed runtime use and exact test evidence must all support PASS.
This is discovery only; it never grants authority or schedules execution.
"""
from __future__ import annotations

from typing import Any, Mapping

STATUSES = {
    "PASS", "FAIL", "UNKNOWN", "ABSENT", "UNAVAILABLE",
    "NOT_RUN", "INCONCLUSIVE", "BLOCKED", "PARTIAL",
}
RUNTIME_USES = {
    "OBSERVED", "NOT_OBSERVED", "ABSENT", "UNAVAILABLE", "UNKNOWN",
    "PARTIAL", "OBSERVED_FOR_SUBPROPERTIES",
    "TESTED_WITH_SYNTHETIC_MEDIA_ONLY_IN_CI", "TESTED_IN_SANDBOX_CI",
    "NOT_ESTABLISHED", "NOT_RUN",
}
COMPLETION_DIMENSIONS = (
    "implementation", "integration", "reliability",
    "security_authority", "observability", "acceptance_evidence",
)
SATISFIED = {"PASS"}
TERMINAL_BLOCKERS = {"FAIL", "BLOCKED", "UNAVAILABLE", "ABSENT"}


def _validate_completion_assessment(item: Mapping[str, Any], capability_id: str, evidence_by_test: Mapping[str, Any]):
    assessment = item.get("completion_assessment")
    if assessment is None:
        return None
    if not isinstance(assessment, Mapping):
        raise ValueError(f"completion_assessment for {capability_id} must be an object")
    missing = (set(COMPLETION_DIMENSIONS) | {
        "runtime_use", "completion_state", "owner", "blocker", "next_step"
    }) - set(assessment)
    if missing:
        raise ValueError(
            f"completion_assessment for {capability_id} missing fields: {sorted(missing)}"
        )
    for dimension in COMPLETION_DIMENSIONS:
        if assessment.get(dimension) not in STATUSES:
            raise ValueError(
                f"completion_assessment {dimension} for {capability_id} has an invalid status"
            )
    if assessment.get("completion_state") not in STATUSES:
        raise ValueError(f"completion_state for {capability_id} has an invalid status")
    if assessment.get("implementation") != item.get("implementation_status"):
        raise ValueError(
            f"completion_assessment implementation disagrees with registry for {capability_id}"
        )
    if assessment.get("runtime_use") != item.get("runtime_use"):
        raise ValueError(
            f"completion_assessment runtime_use disagrees with registry for {capability_id}"
        )
    for field in ("owner", "blocker", "next_step"):
        value = assessment.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"completion_assessment {field} for {capability_id} must be non-empty")
    if assessment.get("acceptance_evidence") == "PASS":
        record = assessment.get("acceptance_record")
        required_record = {"status", "producer_id", "verifier_id", "commit_sha", "run_ref", "artifact_sha256"}
        if not isinstance(record, Mapping):
            raise ValueError(f"PASS acceptance_evidence for {capability_id} requires acceptance_record")
        missing_record = required_record - set(record)
        if missing_record:
            raise ValueError(f"acceptance_record for {capability_id} missing fields: {sorted(missing_record)}")
        if record.get("status") != "PASS":
            raise ValueError(f"acceptance_record for {capability_id} must have PASS status")
        producer_id, verifier_id = record.get("producer_id"), record.get("verifier_id")
        if not isinstance(producer_id, str) or not producer_id.strip() or not isinstance(verifier_id, str) or not verifier_id.strip():
            raise ValueError(f"acceptance_record for {capability_id} requires producer_id and verifier_id")
        if producer_id == verifier_id:
            raise ValueError(f"acceptance_record for {capability_id} requires distinct producer and verifier identities")
        commit_sha = record.get("commit_sha")
        if not isinstance(commit_sha, str) or len(commit_sha) not in {40, 64} or any(c not in "0123456789abcdef" for c in commit_sha):
            raise ValueError(f"acceptance_record for {capability_id} requires a full lowercase commit_sha")
        if not isinstance(record.get("run_ref"), str) or not record["run_ref"].strip():
            raise ValueError(f"acceptance_record for {capability_id} requires run_ref")
        artifact_sha256 = record.get("artifact_sha256")
        if not isinstance(artifact_sha256, str) or len(artifact_sha256) != 64 or any(c not in "0123456789abcdef" for c in artifact_sha256):
            raise ValueError(f"acceptance_record for {capability_id} requires a lowercase artifact SHA-256")
        passing_evidence = [e for e in evidence_by_test.values() if e.get("status") == "PASS"]
        if not passing_evidence:
            raise ValueError(f"acceptance_record for {capability_id} requires passing exact-SHA test evidence")
        if {e.get("commit_sha") for e in passing_evidence} != {commit_sha}:
            raise ValueError(f"acceptance_record commit_sha for {capability_id} does not match test evidence")
        if artifact_sha256 not in {e.get("subject_sha256") for e in passing_evidence}:
            raise ValueError(f"acceptance_record artifact_sha256 for {capability_id} does not match test evidence")
    if assessment.get("completion_state") == "PASS":
        if any(assessment.get(dimension) != "PASS" for dimension in COMPLETION_DIMENSIONS):
            raise ValueError(
                f"completion_state PASS for {capability_id} requires all six dimensions to PASS"
            )
        if item.get("implementation_status") != "PASS" or item.get("runtime_use") != "OBSERVED":
            raise ValueError(
                f"completion_state PASS for {capability_id} requires PASS implementation and OBSERVED runtime"
            )
        if not item.get("tests"):
            raise ValueError(f"completion_state PASS for {capability_id} requires declared tests")
    return assessment


def discover_capability_gaps(
    intent: Mapping[str, Any],
    registry: Mapping[str, Any],
    *,
    dependency_graph: Mapping[str, list[str]] | None = None,
) -> dict:
    if not isinstance(intent, Mapping) or not isinstance(registry, Mapping):
        raise ValueError("intent and registry must be objects")
    intent_id = intent.get("intent_id")
    if not isinstance(intent_id, str) or not intent_id.strip():
        raise ValueError("intent.intent_id must be a non-empty string")
    required = intent.get("required_capabilities")
    if not isinstance(required, list) or not required:
        raise ValueError("intent.required_capabilities must be a non-empty list")
    if any(not isinstance(x, str) or not x.strip() or x != x.strip() for x in required):
        raise ValueError("required capabilities must be canonical non-empty strings")
    if len(set(required)) != len(required):
        raise ValueError("required capabilities must be unique")
    entries = registry.get("capabilities")
    if not isinstance(entries, list):
        raise ValueError("registry.capabilities must be a list")
    by_id = {}
    for item in entries:
        if not isinstance(item, Mapping):
            raise ValueError("capability registry entries must be objects")
        cid = item.get("id")
        if not isinstance(cid, str) or not cid.strip() or cid in by_id:
            raise ValueError("capability IDs must be unique non-empty strings")
        status = item.get("implementation_status", "UNKNOWN")
        if status not in STATUSES:
            raise ValueError(f"invalid implementation status for {cid}: {status}")
        runtime = item.get("runtime_use", "UNKNOWN")
        if runtime not in RUNTIME_USES:
            raise ValueError(f"invalid runtime_use for {cid}: {runtime}")
        for field in ("tests", "target", "limitations", "source_evidence_ids"):
            values = item.get(field, [])
            if not isinstance(values, list) or any(not isinstance(x, str) or not x.strip() for x in values):
                raise ValueError(f"{field} for {cid} must be a list of non-empty strings")
            if len(values) != len(set(values)):
                raise ValueError(f"{field} for {cid} must not contain duplicates")
        test_evidence = item.get("test_evidence", [])
        if not isinstance(test_evidence, list):
            raise ValueError(f"test_evidence for {cid} must be a list")
        evidence_by_test = {}
        for evidence in test_evidence:
            if not isinstance(evidence, Mapping):
                raise ValueError(f"test_evidence for {cid} must contain objects")
            test_id = evidence.get("test_id")
            evidence_status = evidence.get("status")
            run_ref = evidence.get("run_ref")
            subject_sha256 = evidence.get("subject_sha256")
            commit_sha = evidence.get("commit_sha")
            if test_id not in item.get("tests", []):
                raise ValueError(f"test_evidence for {cid} references an undeclared test")
            if test_id in evidence_by_test:
                raise ValueError(f"test_evidence for {cid} contains duplicate test IDs")
            if evidence_status not in STATUSES:
                raise ValueError(f"test_evidence for {cid} has an invalid status")
            if evidence_status == "PASS":
                if not isinstance(run_ref, str) or not run_ref.strip():
                    raise ValueError(f"PASS test_evidence for {cid} requires run_ref")
                if not isinstance(subject_sha256, str) or len(subject_sha256) != 64 or any(c not in "0123456789abcdef" for c in subject_sha256):
                    raise ValueError(f"PASS test_evidence for {cid} requires a lowercase SHA-256 subject")
                if not isinstance(commit_sha, str) or len(commit_sha) not in {40, 64} or any(c not in "0123456789abcdef" for c in commit_sha):
                    raise ValueError(f"PASS test_evidence for {cid} requires a full lowercase commit_sha")
            evidence_by_test[test_id] = evidence
        _validate_completion_assessment(item, cid, evidence_by_test)
        by_id[cid] = item

    graph = dependency_graph or {}
    if not isinstance(graph, Mapping):
        raise ValueError("dependency_graph must be an object")
    closure: list[str] = []
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(cid: str) -> None:
        if cid in visiting:
            raise ValueError(f"dependency cycle detected at {cid}")
        if cid in visited:
            return
        visiting.add(cid)
        dependencies = graph.get(cid, [])
        if not isinstance(dependencies, list):
            raise ValueError(f"dependencies for {cid} must be a list")
        if any(not isinstance(dependency, str) or not dependency.strip() for dependency in dependencies):
            raise ValueError(f"invalid dependency for {cid}")
        if len(dependencies) != len(set(dependencies)):
            raise ValueError(f"dependencies for {cid} must not contain duplicates")
        for dependency in dependencies:
            visit(dependency)
        visiting.remove(cid)
        visited.add(cid)
        closure.append(cid)

    for cid in required:
        visit(cid)

    findings = []
    for cid in closure:
        item = by_id.get(cid)
        if item is None:
            findings.append({
                "capability_id": cid, "status": "ABSENT",
                "runtime_use": "ABSENT", "tests": [],
                "reason": "capability_not_present_in_registry",
                "owner": "UNASSIGNED",
                "blocker": "capability_not_present_in_registry",
                "next_step": "Define the capability in the canonical registry with evidence and an accountable owner.",
            })
            continue
        status = item.get("implementation_status", "UNKNOWN")
        runtime = item.get("runtime_use", "UNKNOWN")
        tests = item.get("tests", [])
        test_evidence = item.get("test_evidence", [])
        evidence_by_test = {x["test_id"]: x for x in test_evidence}
        tests_have_pass_evidence = bool(tests) and set(evidence_by_test) == set(tests) and all(
            evidence_by_test[test_id]["status"] == "PASS" for test_id in tests
        )
        assessment = item.get("completion_assessment")
        if assessment is None:
            finding_status = status if status in TERMINAL_BLOCKERS else "PARTIAL"
            owner = "UNASSIGNED"
            blocker = "completion_assessment_missing"
            next_step = "Add the six-dimension completion assessment, accountable owner, blocker and next executable step."
        else:
            dimensions = [assessment[field] for field in COMPLETION_DIMENSIONS]
            blockers = [value for value in [status, assessment["completion_state"], *dimensions]
                        if value in TERMINAL_BLOCKERS]
            if blockers:
                finding_status = next((value for value in ("FAIL", "BLOCKED", "UNAVAILABLE", "ABSENT")
                                       if value in blockers), "PARTIAL")
            elif (assessment["completion_state"] == "PASS" and status == "PASS"
                  and runtime == "OBSERVED" and tests_have_pass_evidence
                  and all(value == "PASS" for value in dimensions)):
                finding_status = "PASS"
            else:
                finding_status = assessment["completion_state"]
                if finding_status == "PASS":
                    finding_status = "PARTIAL"
            owner = assessment["owner"]
            blocker = assessment["blocker"]
            next_step = assessment["next_step"]
        findings.append({
            "capability_id": cid, "status": finding_status,
            "implementation_status": status, "runtime_use": runtime,
            "tests": list(tests), "test_evidence": list(test_evidence),
            "target": list(item.get("target", [])),
            "limitations": list(item.get("limitations", [])),
            "source_evidence_ids": list(item.get("source_evidence_ids", [])),
            "completion_assessment": dict(assessment) if isinstance(assessment, Mapping) else None,
            "owner": owner, "blocker": blocker, "next_step": next_step,
        })

    blockers = [x for x in findings if x["status"] != "PASS"]
    return {
        "schema": "genesis.capability-gap-report",
        "schema_version": "0.2.0",
        "intent_id": intent_id,
        "required_capabilities": list(required),
        "dependency_order": closure,
        "findings": findings,
        "summary": {
            "required": len(closure),
            "satisfied": len(findings) - len(blockers),
            "gaps": len(blockers),
            "status": "PASS" if not blockers else "PARTIAL",
        },
        "execution_authorized": False,
        "note": "Gap discovery is advisory; authority and execution require separate contracts.",
    }
