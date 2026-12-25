#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate the evidence-labelled GENESIS capability registry."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

STATUSES = {
    "PASS", "FAIL", "UNKNOWN", "ABSENT", "UNAVAILABLE", "NOT_RUN",
    "INCONCLUSIVE", "BLOCKED", "PARTIAL",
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
REQUIRED = {
    "id", "name", "domain", "target", "source_candidates",
    "implementation_status", "runtime_use", "tests", "provenance", "limitations",
}


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _is_sha(value, lengths):
    return isinstance(value, str) and len(value) in lengths and all(
        char in "0123456789abcdef" for char in value
    )


def validate_registry(data: dict, root: Path) -> dict:
    errors = []
    if not isinstance(data, dict):
        raise ValueError("registry root must be an object")
    if data.get("schema") != "genesis.capability-registry" or data.get("schema_version") != "0.1.0":
        errors.append("unsupported registry schema/version")
    capabilities = data.get("capabilities")
    if not isinstance(capabilities, list) or not capabilities:
        errors.append("capabilities must be a non-empty list")
        capabilities = []
    ids = []
    checked_paths = []
    assessment_count = 0
    for index, item in enumerate(capabilities):
        if not isinstance(item, dict):
            errors.append(f"capabilities[{index}] must be an object")
            continue
        missing = REQUIRED - set(item)
        if missing:
            errors.append(f"capabilities[{index}] missing fields: {sorted(missing)}")
            continue
        cid = item["id"]
        ids.append(cid)
        if item["implementation_status"] not in STATUSES:
            errors.append(f"{cid}: invalid implementation_status")
        if item["runtime_use"] not in RUNTIME_USES:
            errors.append(f"{cid}: invalid runtime_use")
        if not isinstance(item["target"], list) or not isinstance(item["tests"], list):
            errors.append(f"{cid}: target and tests must be lists")
            continue
        for rel in item["target"] + item["tests"] + [item["provenance"]]:
            if not isinstance(rel, str) or not rel.strip():
                errors.append(f"{cid}: invalid path reference")
                continue
            path = root / rel
            exists = path.is_file()
            checked_paths.append({"capability_id": cid, "path": rel, "exists": exists})
            if not exists:
                errors.append(f"{cid}: referenced target/test/provenance path absent: {rel}")
        if item["implementation_status"] == "PASS" and (
            not item["tests"] or item["runtime_use"] != "OBSERVED"
        ):
            errors.append(f"{cid}: PASS requires tests and observed runtime use")
        if not isinstance(item["source_candidates"], list) or not isinstance(item["limitations"], list):
            errors.append(f"{cid}: source_candidates and limitations must be lists")

        assessment = item.get("completion_assessment")
        if assessment is not None:
            assessment_count += 1
            if not isinstance(assessment, dict):
                errors.append(f"{cid}: completion_assessment must be an object")
                continue
            required_assessment = set(COMPLETION_DIMENSIONS) | {
                "runtime_use", "completion_state", "owner", "blocker", "next_step"
            }
            missing_assessment = required_assessment - set(assessment)
            if missing_assessment:
                errors.append(f"{cid}: completion_assessment missing fields: {sorted(missing_assessment)}")
                continue
            for dimension in COMPLETION_DIMENSIONS:
                if assessment[dimension] not in STATUSES:
                    errors.append(f"{cid}: invalid completion dimension {dimension}")
            if assessment["completion_state"] not in STATUSES:
                errors.append(f"{cid}: invalid completion_state")
            if assessment["implementation"] != item["implementation_status"]:
                errors.append(f"{cid}: completion implementation disagrees with registry")
            if assessment["runtime_use"] != item["runtime_use"]:
                errors.append(f"{cid}: completion runtime_use disagrees with registry")
            for field in ("owner", "blocker", "next_step"):
                if not _nonempty(assessment.get(field)):
                    errors.append(f"{cid}: completion_assessment {field} must be non-empty")
            if assessment["acceptance_evidence"] == "PASS":
                record = assessment.get("acceptance_record")
                required_record = {"status", "producer_id", "verifier_id", "commit_sha", "run_ref", "artifact_sha256"}
                if not isinstance(record, dict):
                    errors.append(f"{cid}: PASS acceptance_evidence requires acceptance_record")
                else:
                    missing_record = required_record - set(record)
                    if missing_record:
                        errors.append(f"{cid}: acceptance_record missing fields: {sorted(missing_record)}")
                    else:
                        if record["status"] != "PASS":
                            errors.append(f"{cid}: acceptance_record status must be PASS")
                        if not _nonempty(record["producer_id"]) or not _nonempty(record["verifier_id"]):
                            errors.append(f"{cid}: acceptance_record producer_id and verifier_id must be non-empty")
                        elif record["producer_id"] == record["verifier_id"]:
                            errors.append(f"{cid}: acceptance_record must have distinct producer and verifier identities")
                        if not _is_sha(record["commit_sha"], {40, 64}):
                            errors.append(f"{cid}: acceptance_record commit_sha must be a full lowercase object ID")
                        if not _nonempty(record["run_ref"]):
                            errors.append(f"{cid}: acceptance_record run_ref must be non-empty")
                        if not _is_sha(record["artifact_sha256"], {64}):
                            errors.append(f"{cid}: acceptance_record artifact_sha256 must be lowercase SHA-256")
            if assessment["completion_state"] == "PASS" and (
                any(assessment[dimension] != "PASS" for dimension in COMPLETION_DIMENSIONS)
                or item["implementation_status"] != "PASS"
                or item["runtime_use"] != "OBSERVED"
                or not item["tests"]
            ):
                errors.append(
                    f"{cid}: completion_state PASS requires all six dimensions, implementation, runtime and tests to PASS"
                )
    if len(set(ids)) != len(ids):
        errors.append("capability IDs must be unique")
    return {
        "schema": "genesis.capability-registry-validation",
        "schema_version": "0.2.0",
        "structural_status": "PASS" if not errors else "FAIL",
        "capability_count": len(capabilities),
        "unique_ids": len(set(ids)),
        "completion_assessment_count": assessment_count,
        "paths_checked": len(checked_paths),
        "errors": errors,
        "scope_status": "PARTIAL",
        "scope_note": "Registry validation proves references and structure, not capability truth or admission.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=Path("docs/architecture/CAPABILITY_REGISTRY.json"))
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        data = json.loads(args.registry.read_text(encoding="utf-8"))
        result = validate_registry(data, args.root)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"structural_status": "FAIL", "error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["structural_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
