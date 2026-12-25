#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS capability gap discovery v0.1.

Compares an Intent's required capabilities with an evidence-labelled registry.
This is discovery only: it never grants authority or schedules execution.
"""
from __future__ import annotations

from typing import Any, Mapping

STATUSES = {
    "PASS", "FAIL", "UNKNOWN", "ABSENT", "UNAVAILABLE",
    "NOT_RUN", "INCONCLUSIVE", "BLOCKED", "PARTIAL",
}
SATISFIED = {"PASS"}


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
        if runtime not in {"OBSERVED", "NOT_OBSERVED", "ABSENT", "UNAVAILABLE", "UNKNOWN", "PARTIAL"}:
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
            evidence_by_test[test_id] = evidence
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
        if status == "PASS" and runtime == "OBSERVED" and tests_have_pass_evidence:
            finding_status = "PASS"
        elif status == "PASS":
            finding_status = "PARTIAL"
        elif status == "ABSENT":
            finding_status = "ABSENT"
        elif status == "BLOCKED":
            finding_status = "BLOCKED"
        elif status == "UNAVAILABLE":
            finding_status = "UNAVAILABLE"
        elif status == "FAIL":
            finding_status = "FAIL"
        else:
            finding_status = "PARTIAL" if status == "PARTIAL" else status
        findings.append({
            "capability_id": cid, "status": finding_status,
            "implementation_status": status, "runtime_use": runtime,
            "tests": list(tests), "test_evidence": list(test_evidence),
            "target": list(item.get("target", [])),
            "limitations": list(item.get("limitations", [])),
            "source_evidence_ids": list(item.get("source_evidence_ids", [])),
        })

    blockers = [x for x in findings if x["status"] != "PASS"]
    return {
        "schema": "genesis.capability-gap-report",
        "schema_version": "0.1.0",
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
