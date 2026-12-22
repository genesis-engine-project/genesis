#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Structural validator for the 92-repository GENESIS source baseline.

A structurally valid default-branch inventory is still PARTIAL until branches,
tags, releases, workflows, licenses, dependencies and file-level provenance
have been inventoried. This tool never upgrades that scope status to PASS.
"""
from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys


ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*`([^\`]+)`\s*\|\s*([^|]+)\|\s*`?([0-9a-fA-F]{40})`?\s*\|\s*([^|]+)\|\s*(\d+)\s*\|\s*([^|]+)\|\s*$")


def validate_source_baseline(text: str, *, expected_count: int = 92) -> dict:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("baseline text is empty")
    if expected_count <= 0:
        raise ValueError("expected_count must be positive")
    if "`rtynbirf`" not in text or "`genesis-engine-project/genesis`" not in text:
        raise ValueError("source owner or sole target repository is missing")

    records = []
    errors = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.startswith("|"):
            continue
        match = ROW.match(line)
        if match:
            number, name, branch, sha, last_push, size_kb, language = match.groups()
            try:
                date.fromisoformat(last_push.strip())
            except ValueError:
                errors.append(f"line {line_number}: invalid last-push date")
            records.append({
                "number": int(number), "repository": name.strip(),
                "branch": branch.strip(), "head_sha": sha.lower(),
                "last_push": last_push.strip(), "size_kb": int(size_kb),
                "language": language.strip(),
            })
        elif re.match(r"^\|\s*\d+\s*\|", line):
            errors.append(f"line {line_number}: malformed repository row")

    numbers = [item["number"] for item in records]
    names = [item["repository"] for item in records]
    if len(records) != expected_count:
        errors.append(f"expected {expected_count} rows, found {len(records)}")
    if numbers != list(range(1, len(records) + 1)):
        errors.append("row numbers must be contiguous and start at 1")
    if len(set(names)) != len(names):
        errors.append("repository names must be unique")
    if any(not item["branch"] or not item["language"] for item in records):
        errors.append("branch and language must be present")

    # The source document explicitly states that broader source dimensions
    # remain unenumerated; structural validation must preserve PARTIAL.
    completeness_note = "Уточнение полноты baseline"
    broader_inventory_complete = (
        completeness_note in text
        and "non-default branches" not in text
    )
    scope_status = "PASS" if broader_inventory_complete else "PARTIAL"
    return {
        "schema": "genesis.source-baseline-validation",
        "schema_version": "0.1.0",
        "structural_status": "PASS" if not errors else "FAIL",
        "scope_status": scope_status,
        "expected_count": expected_count,
        "observed_count": len(records),
        "unique_repositories": len(set(names)),
        "records": records,
        "errors": errors,
        "not_proven": [
            "non-default branches",
            "tags and releases",
            "workflow files and CI histories for all sources",
            "licenses and dependency inventories",
            "file-level source fingerprints",
            "complete runtime/call dependency graph",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", nargs="?", type=Path,
                        default=Path("docs/migration/SOURCE_BASELINE.md"))
    parser.add_argument("--expected-count", type=int, default=92)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = validate_source_baseline(
            args.baseline.read_text(encoding="utf-8"),
            expected_count=args.expected_count,
        )
    except (OSError, ValueError) as exc:
        print(json.dumps({"structural_status": "FAIL", "error": str(exc)}), file=sys.stderr)
        return 2
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0 if result["structural_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
