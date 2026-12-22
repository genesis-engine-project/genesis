#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Find exact shared source-code blobs across the 92-repository baseline.

A shared Git blob proves byte-identical file content, not repository equivalence,
license compatibility, common ownership or permission to delete/merge anything.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import itertools
import json
from pathlib import Path


CODE_EXTENSIONS = {
    ".py", ".rs", ".js", ".jsx", ".ts", ".tsx", ".go", ".java", ".cs",
    ".lean", ".sh", ".ps1", ".rb", ".php", ".ex", ".exs",
}
IGNORED_PARTS = {
    ".git", ".venv", "venv", "node_modules", "vendor", "dist", "build",
    "__pycache__", ".pytest_cache", "coverage",
}


def load_ledger(path: Path) -> list[dict]:
    records = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSONL at line {line_no}") from exc
        if not isinstance(item, dict) or not isinstance(item.get("repository"), dict):
            raise ValueError(f"invalid repository record at line {line_no}")
        records.append(item)
    return records


def is_audited_code_path(path: str) -> bool:
    parts = {part.lower() for part in Path(path).parts}
    return (
        Path(path).suffix.lower() in CODE_EXTENSIONS
        and not (parts & IGNORED_PARTS)
    )


def build_overlap_report(records: list[dict], *, min_shared: int = 10, min_jaccard: float = 0.15) -> dict:
    repo_blobs = {}
    repo_paths = {}
    heads = {}
    for record in records:
        name = record["repository"].get("full_name", "UNKNOWN")
        heads[name] = (record.get("default_branch_head") or {}).get("sha")
        paths_by_blob = defaultdict(set)
        for entry in (record.get("tree") or {}).get("entries", []):
            path = entry.get("path", "")
            sha = entry.get("sha")
            if entry.get("type") == "blob" and sha and is_audited_code_path(path):
                paths_by_blob[sha].add(path)
        repo_paths[name] = dict(paths_by_blob)
        repo_blobs[name] = set(paths_by_blob)

    pairs = []
    names = sorted(repo_blobs)
    for left, right in itertools.combinations(names, 2):
        shared = repo_blobs[left] & repo_blobs[right]
        if len(shared) < min_shared:
            continue
        union = repo_blobs[left] | repo_blobs[right]
        jaccard = len(shared) / len(union) if union else 0.0
        if jaccard < min_jaccard and len(shared) < 30:
            continue
        same_paths = []
        different_paths = []
        for sha in sorted(shared):
            left_paths = sorted(repo_paths[left][sha])
            right_paths = sorted(repo_paths[right][sha])
            for left_path in left_paths:
                if left_path in right_paths:
                    same_paths.append({"sha": sha, "path": left_path})
                elif len(different_paths) < 10:
                    different_paths.append({
                        "sha": sha, "left_path": left_path,
                        "right_path": right_paths[0],
                    })
        if jaccard >= 0.5 and len(shared) >= 20:
            classification = "HIGH_OVERLAP_CANDIDATE"
        elif jaccard >= 0.2 and len(shared) >= 10:
            classification = "SUBSTANTIAL_OVERLAP_CANDIDATE"
        else:
            classification = "SHARED_MODULES_CANDIDATE"
        pairs.append({
            "left_repository": left,
            "right_repository": right,
            "left_head_sha": heads[left],
            "right_head_sha": heads[right],
            "left_code_blob_count": len(repo_blobs[left]),
            "right_code_blob_count": len(repo_blobs[right]),
            "shared_code_blob_count": len(shared),
            "union_code_blob_count": len(union),
            "jaccard": round(jaccard, 6),
            "same_path_count": len(same_paths),
            "same_path_examples": same_paths[:10],
            "different_path_examples": different_paths,
            "classification": classification,
        })
    pairs.sort(key=lambda x: (
        -x["jaccard"], -x["shared_code_blob_count"],
        x["left_repository"], x["right_repository"],
    ))
    return {
        "schema": "genesis.source-code-overlap-report",
        "schema_version": "0.1.0",
        "method": "exact Git blob SHA overlap among source-code file extensions",
        "repository_count": len(repo_blobs),
        "status": "PARTIAL",
        "thresholds": {"min_shared_code_blobs": min_shared, "min_jaccard": min_jaccard,
                       "or_min_shared_blobs": 30},
        "candidate_pair_count": len(pairs),
        "pairs": pairs[:200],
        "not_proven": [
            "shared blobs do not prove that repositories are duplicates or mirrors",
            "different code with equivalent behavior is not detected",
            "license and provenance compatibility are not inferred",
            "no files are deleted, merged, rewritten or automatically selected",
            "human/functional comparison is required before any consolidation",
        ],
    }


def write_report(report: dict, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "source_overlap_pairs.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Exact source-code overlap report",
        "",
        f"- Repositories inspected: {report['repository_count']}",
        f"- Candidate pairs: {report['candidate_pair_count']}",
        f"- Status: **{report['status']}**",
        "- Method: exact Git blob SHA equality across source-code extensions only.",
        "- No repository was modified; no merge/delete decision is made.",
        "",
        "| Classification | Left repository | Right repository | Shared blobs | Jaccard | Same paths |",
        "|---|---|---|---:|---:|---:|",
    ]
    for item in report["pairs"][:100]:
        lines.append(
            f"| {item['classification']} | `{item['left_repository']}` | "
            f"`{item['right_repository']}` | {item['shared_code_blob_count']} | "
            f"{item['jaccard']:.3f} | {item['same_path_count']} |"
        )
    lines += ["", "## Limits", "", *[f"- {item}" for item in report["not_proven"]], ""]
    (output_dir / "source_overlap_report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=Path("source-audit-output/source_repository_ledger.jsonl"))
    parser.add_argument("--output-dir", type=Path, default=Path("source-audit-output"))
    args = parser.parse_args()
    report = build_overlap_report(load_ledger(args.ledger))
    write_report(report, args.output_dir)
    print(json.dumps({
        "repository_count": report["repository_count"],
        "candidate_pair_count": report["candidate_pair_count"],
        "status": report["status"],
    }))
    return 0 if report["repository_count"] == 92 else 1


if __name__ == "__main__":
    raise SystemExit(main())
