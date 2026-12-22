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
REQUIRED = {
    "id", "name", "domain", "target", "source_candidates",
    "implementation_status", "runtime_use", "tests", "provenance", "limitations",
}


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
    for index, item in enumerate(capabilities):
        if not isinstance(item, dict):
            errors.append(f"capabilities[{index}] must be an object")
            continue
        missing = REQUIRED - set(item)
        if missing:
            errors.append(f"capabilities[{index}] missing fields: {sorted(missing)}")
            continue
        ids.append(item["id"])
        if item["implementation_status"] not in STATUSES:
            errors.append(f"{item['id']}: invalid implementation_status")
        if not isinstance(item["target"], list) or not isinstance(item["tests"], list):
            errors.append(f"{item['id']}: target and tests must be lists")
            continue
        for rel in item["target"] + item["tests"] + [item["provenance"]]:
            if not isinstance(rel, str) or not rel.strip():
                errors.append(f"{item['id']}: invalid path reference")
                continue
            path = root / rel
            exists = path.is_file()
            checked_paths.append({"capability_id": item["id"], "path": rel, "exists": exists})
            if not exists:
                errors.append(f"{item['id']}: referenced target/test/provenance path absent: {rel}")
        if item["implementation_status"] == "PASS" and (
            not item["tests"] or item["runtime_use"] in {"NOT_ESTABLISHED", "UNKNOWN", "NOT_RUN"}
        ):
            errors.append(f"{item['id']}: PASS requires tests and observed runtime use")
        if not isinstance(item["source_candidates"], list) or not isinstance(item["limitations"], list):
            errors.append(f"{item['id']}: source_candidates and limitations must be lists")
    if len(set(ids)) != len(ids):
        errors.append("capability IDs must be unique")
    return {
        "schema": "genesis.capability-registry-validation",
        "schema_version": "0.1.0",
        "structural_status": "PASS" if not errors else "FAIL",
        "capability_count": len(capabilities),
        "unique_ids": len(set(ids)),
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
