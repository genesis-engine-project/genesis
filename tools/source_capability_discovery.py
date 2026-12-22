#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a path-signal-only capability discovery map from the source audit ledger.

This is a discovery index, not a functional assessment or donor-selection tool.
"""
from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import json
import os
from pathlib import Path
import re

if __package__:
    from .source_account_audit import api_get, AuditError
else:  # direct script execution from tools/ by the read-only workflow
    from source_account_audit import api_get, AuditError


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




def _source_candidates(record: dict, max_files: int) -> list[dict]:
    entries = (record.get("tree") or {}).get("entries", [])
    candidates = []
    ignored = {".git", ".venv", "venv", "node_modules", "vendor", "dist", "build",
               "__pycache__", "generated", "coverage", "site-packages"}
    for item in entries:
        if not isinstance(item, dict) or item.get("type") != "blob" or not item.get("sha"):
            continue
        path = item.get("path", "")
        parts = {part.lower() for part in Path(path).parts}
        if parts & ignored or Path(path).suffix.lower() not in CODE_EXTENSIONS:
            continue
        filename = Path(path).name.lower()
        if (
            any(part.lower() in {"tests", "test", "fixtures", "examples", "docs"} for part in Path(path).parts)
            or filename.startswith(("test_", "tests_"))
            or ".spec." in filename
            or filename.endswith(("_test.py", ".test.js", ".test.ts"))
        ):
            continue
        candidates.append(item)
    candidates.sort(key=lambda item: (
        0 if re.search(r"(^|/)(src|core|runtime|engine|lib|app)/", item.get("path", ""), re.I) else 1,
        1 if re.search(r"(test|spec|fixture)", item.get("path", ""), re.I) else 0,
        item.get("path", ""),
    ))
    return candidates[:max_files]


def _python_static_signals(source: str) -> dict:
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return {"parse_status": "FAIL", "parse_error": f"SyntaxError:{exc.lineno}", "imports": [], "functions": [], "call_edges": []}
    imports = []
    function_nodes = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imports.append("." * node.level + (node.module or ""))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            function_nodes.append(node)
    function_names = {node.name for node in function_nodes}
    call_edges = []
    for node in function_nodes:
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                if isinstance(child.func, ast.Name):
                    target = child.func.id
                elif isinstance(child.func, ast.Attribute):
                    target = child.func.attr
                else:
                    continue
                if target in function_names and target != node.name:
                    call_edges.append({"from": node.name, "to": target, "kind": "intra_file_call"})
    return {
        "parse_status": "PASS",
        "imports": sorted(set(imports)),
        "functions": sorted(function_names),
        "call_edges": sorted(call_edges, key=lambda x: (x["from"], x["to"])),
    }


def _static_signals(path: str, raw: bytes) -> dict:
    suffix = Path(path).suffix.lower()
    if suffix == ".py":
        try:
            return _python_static_signals(raw.decode("utf-8"))
        except UnicodeDecodeError:
            return {"parse_status": "UNKNOWN", "parse_error": "non_utf8_source", "imports": [], "functions": [], "call_edges": []}
    try:
        source = raw.decode("utf-8")
    except UnicodeDecodeError:
        return {"parse_status": "UNKNOWN", "parse_error": "non_utf8_source", "imports": [], "functions": [], "call_edges": []}
    if suffix in {".js", ".jsx", ".ts", ".tsx"}:
        imports = re.findall(r"(?:import\s+(?:[^;]*?\s+from\s+)?|require\s*\()\s*['\"]([^'\"]+)", source)
    elif suffix == ".rs":
        imports = re.findall(r"^\s*use\s+([^;]+);", source, re.M)
    else:
        imports = []
    return {"parse_status": "PARTIAL", "imports": sorted(set(imports)), "functions": [], "call_edges": []}


def build_code_graph(records: list[dict], token: str, *, get=api_get, max_files_per_repo: int = 20) -> dict:
    if not isinstance(max_files_per_repo, int) or isinstance(max_files_per_repo, bool) or not 1 <= max_files_per_repo <= 100:
        raise ValueError("max_files_per_repo must be between 1 and 100")
    repositories = []
    total_analyzed = 0
    for record in records:
        meta = record.get("repository") or {}
        full_name = meta.get("full_name", "UNKNOWN")
        head_sha = (record.get("default_branch_head") or {}).get("sha")
        candidates = _source_candidates(record, max_files_per_repo)
        total_code = sum(
            1 for item in (record.get("tree") or {}).get("entries", [])
            if isinstance(item, dict) and item.get("type") == "blob"
            and Path(item.get("path", "")).suffix.lower() in CODE_EXTENSIONS
        )
        files = []
        errors = []
        for item in candidates:
            try:
                blob = get(f"/repos/{full_name}/git/blobs/{item['sha']}", token)
                if blob.get("encoding") != "base64" or not isinstance(blob.get("content"), str):
                    raise AuditError("Git blob did not return base64 content")
                raw = base64.b64decode(blob["content"], validate=False)
                signals = _static_signals(item["path"], raw)
                files.append({
                    "path": item["path"],
                    "git_blob_sha": item["sha"],
                    "sha256": hashlib.sha256(raw).hexdigest(),
                    "size_bytes": len(raw),
                    "language_extension": Path(item["path"]).suffix.lower(),
                    **signals,
                })
            except (AuditError, ValueError, KeyError) as exc:
                errors.append({"path": item.get("path"), "status": "UNAVAILABLE", "reason": type(exc).__name__})
        total_analyzed += len(files)
        status = "PASS" if total_code <= max_files_per_repo and len(files) == len(candidates) and not errors else "PARTIAL"
        repositories.append({
            "repository": full_name,
            "head_sha": head_sha,
            "total_code_files": total_code,
            "selected_file_count": len(candidates),
            "analyzed_file_count": len(files),
            "coverage_limit_per_repository": max_files_per_repo,
            "status": status,
            "files": files,
            "errors": errors,
        })
    return {
        "schema": "genesis.source-static-code-graph",
        "schema_version": "0.1.0",
        "method": "bounded Git-blob retrieval; Python AST imports/functions/intra-file calls; regex imports for selected other languages",
        "repository_count": len(repositories),
        "analyzed_file_count": total_analyzed,
        "status": "PARTIAL",
        "repositories": repositories,
        "not_proven": [
            "this is a bounded static sample, not a complete source-code audit",
            "static imports and intra-file calls do not prove runtime participation or execution order",
            "dynamic imports, reflection, generated code and cross-language calls may be missed",
            "no test or CI result is inferred from source parsing",
            "no capability is admitted or selected by this graph",
        ],
    }


def write_code_graph(graph: dict, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "source_code_graph.json").write_text(
        json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Bounded source-code import/call graph",
        "",
        f"- Repositories: {graph['repository_count']}",
        f"- Analyzed files: {graph['analyzed_file_count']}",
        "- Status: PARTIAL",
        "- Python imports/functions/intra-file calls are AST-derived; other language imports are regex-derived.",
        "",
        "| Repository | HEAD | Code files | Analyzed | Status |",
        "|---|---|---:|---:|---|",
    ]
    for item in graph["repositories"]:
        lines.append(
            f"| {item['repository']} | {item['head_sha'] or 'UNKNOWN'} | "
            f"{item['total_code_files']} | {item['analyzed_file_count']} | {item['status']} |"
        )
    lines += ["", "## Limits", "", *[f"- {x}" for x in graph["not_proven"]], ""]
    (output_dir / "source_code_graph_report.md").write_text("\n".join(lines), encoding="utf-8")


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
    parser.add_argument("--fetch-code", action="store_true", help="Fetch a bounded sample of source blobs for static import/call analysis")
    parser.add_argument("--max-files-per-repo", type=int, default=20)
    args = parser.parse_args()
    records = load_ledger(args.ledger)
    discovery = build_discovery(records)
    write_discovery(discovery, args.output_dir)
    code_graph = None
    if args.fetch_code:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_SOURCE_READ_TOKEN")
        if not token:
            raise SystemExit("--fetch-code requires GITHUB_TOKEN or GH_SOURCE_READ_TOKEN")
        code_graph = build_code_graph(records, token, max_files_per_repo=args.max_files_per_repo)
        write_code_graph(code_graph, args.output_dir)
    print(json.dumps({
        "repository_count": discovery["source_repository_count"],
        "domain_count": len(discovery["domain_candidates"]),
        "static_code_graph_status": code_graph["status"] if code_graph else "NOT_RUN",
        "static_files_analyzed": code_graph["analyzed_file_count"] if code_graph else 0,
        "status": discovery["status"],
    }))
    return 0 if discovery["source_repository_count"] == 92 else 1


if __name__ == "__main__":
    raise SystemExit(main())
