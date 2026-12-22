#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a path-signal-only capability discovery map from the source audit ledger.

This is a discovery index, not a functional assessment or donor-selection tool.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re


CODE_EXTENSIONS = {
    ".py", ".rs", ".js", ".jsx", ".ts", ".tsx", ".go", ".java", ".cs",
    ".lean", ".sh", ".ps1", ".rb", ".php", ".ex", ".exs",
}
SCHEMA_EXTENSIONS = {".json", ".yaml", ".yml", ".toml"}
DOMAINS = {
    "authority": r"(?:decree|authority|consent|policy|approval|permission)",
    "intent": r"(?:intent|goal|objective|request|prompt)",
    "runtime": r"(?:runtime|executor|scheduler|orchestrat|state.?machine|execution)",
    "events_memory": r"(?:journal|resume|replay|event|ledger|memory|snapshot|checkpoint)",
    "graph_workers": r"(?:task.?graph|dag|graph|worker|swarm|agent)",
    "witness_evidence": r"(?:witness|evidence|proof|verify|verifier|audit|attest|provenance)",
    "supervisor_sandbox": r"(?:supervisor|sandbox|isolation|budget|resource|process)",
    "production_media": r"(?:production|video|audio|voice|media|render|edit|film|scene|timeline)",
    "epistemics_semantics": r"(?:epistem|semantic|meaning|truth|claim|contradiction|knowledge|reason)",
    "evolution": r"(?:evolution|capability|generator|builder|mutation|evolve)",
    "integrity_recovery": r"(?:integrity|invariant|hash|merkle|rollback|recovery|restore)",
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


def build_discovery(records: list[dict]) -> dict:
    repositories = []
    domain_hits = {name: [] for name in DOMAINS}
    blob_repositories = {}
    for record in records:
        repository_name = record["repository"].get("full_name", "UNKNOWN")
        for entry in (record.get("tree") or {}).get("entries", []):
            path = entry.get("path", "")
            if entry.get("type") == "blob" and entry.get("sha") and (
                Path(path).suffix.lower() in CODE_EXTENSIONS | SCHEMA_EXTENSIONS
            ):
                blob_repositories.setdefault(entry["sha"], set()).add(repository_name)
    for record in records:
        meta = record["repository"]
        full_name = meta.get("full_name", "UNKNOWN")
        tree = record.get("tree") or {}
        entries = tree.get("entries") or []
        paths = [item.get("path", "") for item in entries if isinstance(item, dict)]
        code_paths = [
            path for path in paths
            if Path(path).suffix.lower() in CODE_EXTENSIONS
        ]
        schema_paths = [
            path for path in paths
            if Path(path).suffix.lower() in SCHEMA_EXTENSIONS
        ]
        root_readme = any(Path(path).parent == Path(".") and Path(path).name.lower().startswith("readme") for path in paths)
        root_agents = "AGENTS.md" in paths
        repository_record = {
            "repository": full_name,
            "default_branch": meta.get("default_branch"),
            "head_sha": (record.get("default_branch_head") or {}).get("sha"),
            "tree_sha": tree.get("tree_sha"),
            "tree_entries": tree.get("entry_count", 0),
            "tree_truncated": tree.get("truncated", False),
            "code_file_count": len(code_paths),
            "schema_file_count": len(schema_paths),
            "root_readme_present": root_readme,
            "root_agents_present": root_agents,
            "dependency_manifests": tree.get("dependency_manifests", []),
            "submodules": tree.get("submodules", []),
            "license_spdx": meta.get("license_spdx"),
            "capture_status": record.get("capture_status", "UNKNOWN"),
            "path_signals": {},
        }
        for domain, pattern in DOMAINS.items():
            rx = re.compile(pattern, re.IGNORECASE)
            matches = [
                path for path in code_paths + schema_paths
                if rx.search(Path(path).stem)
            ]
            if matches:
                path_to_sha = {
                    item.get("path"): item.get("sha")
                    for item in entries if isinstance(item, dict)
                }
                unique_matches = [
                    path for path in matches
                    if len(blob_repositories.get(path_to_sha.get(path), set())) == 1
                ]
                shared_matches = [
                    path for path in matches
                    if len(blob_repositories.get(path_to_sha.get(path), set())) > 1
                ]
                repository_record["path_signals"][domain] = {
                    "count": len(matches),
                    "unique_blob_count": len({path_to_sha.get(path) for path in unique_matches}),
                    "shared_blob_count": len({path_to_sha.get(path) for path in shared_matches}),
                    "unique_examples": unique_matches[:5],
                    "shared_examples": shared_matches[:5],
                }
                domain_hits[domain].append({
                    "repository": full_name,
                    "head_sha": repository_record["head_sha"],
                    "match_count": len(matches),
                    "unique_blob_count": len({path_to_sha.get(path) for path in unique_matches}),
                    "shared_blob_count": len({path_to_sha.get(path) for path in shared_matches}),
                    "examples": (unique_matches[:4] + shared_matches[:4])[:8],
                })
        repositories.append(repository_record)

    ranked = {
        domain: sorted(items, key=lambda x: (-x["unique_blob_count"], -x["match_count"], x["repository"]))
        for domain, items in domain_hits.items()
    }
    return {
        "schema": "genesis.source-capability-discovery",
        "schema_version": "0.1.0",
        "method": "path and filename signal scan over captured current default-branch trees",
        "source_repository_count": len(repositories),
        "status": "PARTIAL",
        "repositories": sorted(repositories, key=lambda x: x["repository"]),
        "domain_candidates": ranked,
        "not_proven": [
            "path matches do not prove code behavior or executable entry points",
            "imports, call graphs, runtime traces and data flows are not established",
            "tests and CI outcomes are not functionally assessed by this index",
            "source licenses and dependency obligations are not fully audited",
            "candidate rankings do not select or admit a donor implementation",
            "shared blobs may be copied templates and require provenance/lineage resolution",
        ],
    }


def write_discovery(discovery: dict, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "source_capability_candidates.json").write_text(
        json.dumps(discovery, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Source capability discovery — path signals only",
        "",
        f"- Repositories inspected: {discovery['source_repository_count']}",
        "- Status: **PARTIAL**",
        "- Method: filenames/paths in the captured current default-branch trees.",
        "- This index is a discovery aid only; it does not prove behavior or select donors.",
        "",
    ]
    for domain, candidates in discovery["domain_candidates"].items():
        lines += [f"## {domain}", ""]
        if not candidates:
            lines += ["No path signals found.", ""]
            continue
        lines += ["| Repository | Matching paths | HEAD SHA | Examples |",
                  "|---|---:|---|---|"]
        for item in candidates[:20]:
            examples = "<br>".join(f"`{path}`" for path in item["examples"][:4])
            lines.append(
                f"| `{item['repository']}` | {item['match_count']} | "
                f"`{item['head_sha'] or 'UNKNOWN'}` | {examples} |"
            )
        lines.append("")
    lines += ["## Limits", "", *[f"- {item}" for item in discovery["not_proven"]], ""]
    (output_dir / "source_capability_discovery.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=Path("source-audit-output/source_repository_ledger.jsonl"))
    parser.add_argument("--output-dir", type=Path, default=Path("source-audit-output"))
    args = parser.parse_args()
    discovery = build_discovery(load_ledger(args.ledger))
    write_discovery(discovery, args.output_dir)
    print(json.dumps({
        "repository_count": discovery["source_repository_count"],
        "domain_count": len(discovery["domain_candidates"]),
        "status": discovery["status"],
    }))
    return 0 if discovery["source_repository_count"] == 92 else 1


if __name__ == "__main__":
    raise SystemExit(main())
