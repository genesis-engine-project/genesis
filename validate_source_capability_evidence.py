#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate source-pinned capability evidence and its registry cross-references."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
import sys

HEX_SHA = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
ALLOWED_STATUSES = {"OBSERVED", "INFERRED", "UNKNOWN", "PARTIAL", "BLOCKED", "NOT_RUN"}


def validate_source_evidence(data: dict, registry: dict, root: Path) -> dict:
    errors: list[str] = []
    if not isinstance(data, dict):
        raise ValueError("evidence root must be an object")
    if data.get("schema") != "genesis.source-capability-evidence" or data.get("schema_version") != "0.1.0":
        errors.append("unsupported source evidence schema/version")
    if data.get("target_repository") != "genesis-engine-project/genesis":
        errors.append("unexpected target repository")
    if not HEX_SHA.fullmatch(str(data.get("target_review_head", ""))):
        errors.append("target_review_head must be a full Git SHA")
    records = data.get("records")
    if not isinstance(records, list) or not records:
        errors.append("records must be a non-empty list")
        records = []
    ids: list[str] = []
    checked_sources = 0
    checked_blobs = 0
    for index, record in enumerate(records):
        prefix = f"records[{index}]"
        if not isinstance(record, dict):
            errors.append(f"{prefix} must be an object")
            continue
        required = {"id", "capability", "source_repository", "source_ref", "source_commit",
                    "license", "evidence", "admission", "next_tests"}
        missing = required - set(record)
        if missing:
            errors.append(f"{prefix} missing fields: {sorted(missing)}")
            continue
        ids.append(record["id"])
        if not isinstance(record["source_repository"], str) or not re.fullmatch(r"[^/]+/[^/]+", record["source_repository"]):
            errors.append(f"{record['id']}: invalid source_repository")
        if not HEX_SHA.fullmatch(str(record["source_commit"])):
            errors.append(f"{record['id']}: source_commit must be a full Git SHA")
        else:
            checked_sources += 1
        license_record = record["license"]
        if not isinstance(license_record, dict) or not license_record.get("spdx"):
            errors.append(f"{record['id']}: license.spdx is required")
        elif not HEX_SHA.fullmatch(str(license_record.get("blob_sha", ""))):
            errors.append(f"{record['id']}: license.blob_sha must be a full Git blob SHA")
        else:
            checked_blobs += 1
        evidence = record["evidence"]
        if not isinstance(evidence, list) or not evidence:
            errors.append(f"{record['id']}: evidence must be a non-empty list")
            evidence = []
        for item_index, item in enumerate(evidence):
            if not isinstance(item, dict) or not item.get("path"):
                errors.append(f"{record['id']}: evidence[{item_index}] requires a path")
                continue
            if not HEX_SHA.fullmatch(str(item.get("blob_sha", ""))):
                errors.append(f"{record['id']}: evidence[{item_index}] requires a full Git blob SHA")
            else:
                checked_blobs += 1
        for field in ("observed_properties", "limitations", "next_tests"):
            if field in record and (not isinstance(record[field], list) or not record[field]):
                errors.append(f"{record['id']}: {field} must be a non-empty list")
        if not isinstance(record["admission"], str) or not record["admission"].strip():
            errors.append(f"{record['id']}: admission decision is required")
    if len(set(ids)) != len(ids):
        errors.append("source evidence IDs must be unique")

    registry_ids: set[str] = set()
    if not isinstance(registry, dict) or registry.get("schema") != "genesis.capability-registry":
        errors.append("capability registry is missing or has an unsupported schema")
    else:
        expected_path = registry.get("source_evidence_register")
        if expected_path:
            actual = Path(expected_path)
            if not (root / actual).is_file():
                errors.append(f"capability registry source_evidence_register is missing: {expected_path}")
            elif actual.as_posix() != "docs/migration/SOURCE_CAPABILITY_EVIDENCE.json":
                errors.append("capability registry points to an unexpected source evidence register")
        known = set(ids)
        for capability in registry.get("capabilities", []):
            if not isinstance(capability, dict):
                continue
            refs = capability.get("source_evidence_ids", [])
            if not isinstance(refs, list):
                errors.append(f"{capability.get('id', '<unknown>')}: source_evidence_ids must be a list")
                continue
            for ref in refs:
                if ref not in known:
                    errors.append(f"{capability.get('id', '<unknown>')}: unknown source evidence id {ref}")
                else:
                    registry_ids.add(ref)

    return {
        "schema": "genesis.source-capability-evidence-validation",
        "schema_version": "0.1.0",
        "structural_status": "PASS" if not errors else "FAIL",
        "record_count": len(records),
        "unique_ids": len(set(ids)),
        "source_commit_pin_count": checked_sources,
        "source_blob_pin_count": checked_blobs,
        "registry_referenced_ids": len(registry_ids),
        "errors": errors,
        "scope_status": "PARTIAL",
        "scope_note": "Validation checks syntactic SHA shape, required fields, unique IDs, expected target paths and registry references only. It does not prove source behavior, licensing completeness, trust or donor admission. It does not retrieve remote Git objects or prove that recorded hashes resolve to source content; independent review remains required.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, default=Path("docs/migration/SOURCE_CAPABILITY_EVIDENCE.json"))
    parser.add_argument("--registry", type=Path, default=Path("docs/architecture/CAPABILITY_REGISTRY.json"))
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
        registry = json.loads(args.registry.read_text(encoding="utf-8"))
        result = validate_source_evidence(evidence, registry, args.root)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"structural_status": "FAIL", "error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["structural_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
