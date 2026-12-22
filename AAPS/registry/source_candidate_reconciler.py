#!/usr/bin/env python3
"""Compare source-backed cycle candidates with the reconstruction; never mutate it."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
ALLOWED_FIELDS = {"name", "version", "status", "responsibility", "inputs", "outputs"}


def git_blob_sha(content: bytes) -> str:
    """Return Git's SHA-1 object ID for a blob, including its canonical header."""
    header = f"blob {len(content)}\\0".encode("ascii")
    return hashlib.sha1(header + content).hexdigest()


def reconcile(
    registry: dict[str, Any],
    candidate: dict[str, Any],
    source_content: bytes | None = None,
) -> dict[str, Any]:
    if not isinstance(registry, dict) or not isinstance(candidate, dict):
        raise ValueError("registry and candidate must be JSON objects")
    if registry.get("authority") != "non_canonical_reconstruction":
        raise ValueError("baseline must be a non-canonical reconstruction")
    source = candidate.get("source")
    if not isinstance(source, dict):
        raise ValueError("candidate.source is required")
    for key in ("repository", "ref", "path"):
        if not isinstance(source.get(key), str) or not source[key].strip():
            raise ValueError(f"candidate.source.{key} is required")
    if not isinstance(source.get("blob_sha"), str) or not SHA_RE.fullmatch(source["blob_sha"]):
        raise ValueError("candidate.source.blob_sha must be a 40-character Git SHA")
    if source_content is None:
        source_verification = {
            "status": "NOT_PROVIDED",
            "expected_blob_sha": source["blob_sha"],
            "observed_blob_sha": None,
            "verified": False,
        }
    else:
        observed_blob_sha = git_blob_sha(source_content)
        verified = observed_blob_sha == source["blob_sha"]
        source_verification = {
            "status": "VERIFIED" if verified else "MISMATCH",
            "expected_blob_sha": source["blob_sha"],
            "observed_blob_sha": observed_blob_sha,
            "verified": verified,
        }
        if not verified:
            raise ValueError(
                "source content does not match candidate.source.blob_sha "
                f"(expected {source['blob_sha']}, observed {observed_blob_sha})"
            )

    cycle_id = candidate.get("cycle_id")
    if not isinstance(cycle_id, str) or not re.fullmatch(r"[A-Z][0-9]{2}", cycle_id):
        raise ValueError("candidate.cycle_id is invalid")
    fields = candidate.get("fields")
    if not isinstance(fields, dict) or not fields:
        raise ValueError("candidate.fields must be a non-empty object")
    unknown = sorted(set(fields) - ALLOWED_FIELDS)
    if unknown:
        raise ValueError("unsupported candidate fields: " + ", ".join(unknown))

    baseline = next((c for c in registry.get("cycles", []) if c.get("id") == cycle_id), None)
    comparisons = []
    for field, candidate_value in sorted(fields.items()):
        baseline_value = baseline.get(field) if baseline else None
        if not baseline or field not in baseline or baseline_value is None:
            result = "NEW_EVIDENCE"
        elif baseline_value == candidate_value:
            result = "MATCH"
        else:
            result = "CONFLICT"
        comparisons.append({
            "field": field,
            "baseline_value": baseline_value,
            "candidate_value": candidate_value,
            "result": result,
        })
    return {
        "schema": "aaps.cycle-source-candidate-reconciliation",
        "schema_version": "0.1.0",
        "cycle_id": cycle_id,
        "baseline_registry_id": registry.get("registry_id"),
        "baseline_authority": "non_canonical_reconstruction",
        "candidate_source": dict(source),
        "source_content_verification": source_verification,
        "comparisons": comparisons,
        "summary": {
            "match": sum(x["result"] == "MATCH" for x in comparisons),
            "conflict": sum(x["result"] == "CONFLICT" for x in comparisons),
            "new_evidence": sum(x["result"] == "NEW_EVIDENCE" for x in comparisons),
        },
        "promotion": {
            "automatic": False,
            "canonical": False,
            "status_changed": False,
            "baseline_mutated": False,
            "requires_human_reconciliation": True,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--source-file", type=Path,
        help="optional checkout of candidate.source.path; its Git blob SHA is verified before reconciliation",
    )
    args = parser.parse_args()
    try:
        registry = json.loads(args.registry.read_text(encoding="utf-8"))
        candidate = json.loads(args.candidate.read_text(encoding="utf-8"))
        source_content = args.source_file.read_bytes() if args.source_file else None
        result = reconcile(registry, candidate, source_content=source_content)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
