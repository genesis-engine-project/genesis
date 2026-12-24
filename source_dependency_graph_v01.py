#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only, full-archive Python import and same-file static-call discovery.

Captures an immutable default-branch commit per repository, scans tracked Python
files from that exact commit tarball, and emits an evidence-bounded graph.
It deliberately does not claim a complete runtime call graph: reflection,
dynamic imports, dependency injection, generated code and cross-language calls
remain unresolved. Source repositories are never modified.
"""
from __future__ import annotations

import argparse
import ast
import concurrent.futures
import hashlib
import json
import os
import re
import sys
import subprocess
import tarfile
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import PurePosixPath
from pathlib import Path
from typing import Mapping

API = "https://api.github.com"
MAX_ARCHIVE_BYTES = 2 * 1024 * 1024 * 1024
MAX_PYTHON_BYTES_PER_REPO = 64 * 1024 * 1024
MAX_SINGLE_FILE_BYTES = 2 * 1024 * 1024
SHA = re.compile(r"^[0-9a-f]{40,64}$")


class DiscoveryError(RuntimeError):
    pass


def _request(url: str, token: str | None, *, max_bytes: int) -> bytes:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "GENESIS-source-dependency-discovery/0.1",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            declared = response.headers.get("Content-Length")
            if declared and int(declared) > max_bytes:
                raise DiscoveryError("response_exceeds_configured_limit")
            chunks, total = [], 0
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    raise DiscoveryError("response_exceeds_configured_limit")
                chunks.append(chunk)
            return b"".join(chunks)
    except DiscoveryError:
        raise
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise DiscoveryError(f"source_fetch_unavailable:{type(exc).__name__}:{exc}") from exc


def _download_archive(url: str, destination, *, max_bytes: int) -> int:
    """Stream a public source archive to disk without buffering it in memory."""
    request = urllib.request.Request(
        url, headers={"User-Agent": "GENESIS-source-dependency-discovery/0.1"},
        method="GET",
    )
    total = 0
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            declared = response.headers.get("Content-Length")
            if declared and int(declared) > max_bytes:
                raise DiscoveryError("archive_exceeds_configured_limit")
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    raise DiscoveryError("archive_exceeds_configured_limit")
                destination.write(chunk)
        destination.flush()
        destination.seek(0)
        return total
    except DiscoveryError:
        raise
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise DiscoveryError(f"source_archive_unavailable:{type(exc).__name__}:{exc}") from exc


def _json(url: str, token: str | None) -> dict:
    try:
        value = json.loads(_request(url, token, max_bytes=8 * 1024 * 1024))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise DiscoveryError("github_api_invalid_json") from exc
    if not isinstance(value, dict) and not isinstance(value, list):
        raise DiscoveryError("github_api_unexpected_payload")
    return value


def _module_name(path: str) -> str:
    parts = list(PurePosixPath(path).with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _relative_target(path: str, level: int, module: str | None) -> str:
    current = _module_name(path).split(".")
    if PurePosixPath(path).name == "__init__.py":
        package = current
    else:
        package = current[:-1]
    remove = max(0, level - 1)
    if remove:
        package = package[:max(0, len(package) - remove)]
    if module:
        package.extend(module.split("."))
    return ".".join(x for x in package if x)


def analyze_python_sources(files: Mapping[str, bytes]) -> dict:
    """Analyze a complete in-memory set of Python source blobs."""
    modules: dict[str, list[str]] = {}
    parsed: dict[str, ast.AST] = {}
    parse_errors = []
    total_bytes = 0

    for path, raw in sorted(files.items()):
        total_bytes += len(raw)
        if len(raw) > MAX_SINGLE_FILE_BYTES:
            parse_errors.append({"path": path, "reason": "file_size_limit"})
            continue
        try:
            tree = ast.parse(raw.decode("utf-8-sig"), filename=path)
        except (UnicodeDecodeError, SyntaxError, ValueError) as exc:
            parse_errors.append({"path": path, "reason": f"parse_error:{type(exc).__name__}"})
            continue
        parsed[path] = tree
        modules.setdefault(_module_name(path), []).append(path)

    import_edges = []
    external_imports = []
    function_defs = []
    same_file_call_edges = []
    for path, tree in sorted(parsed.items()):
        module = _module_name(path)
        definitions: set[str] = set()
        class_methods: dict[str, set[str]] = {}

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                definitions.add(node.name)
                function_defs.append({"module": module, "path": path,
                                      "name": node.name, "line": node.lineno})
            elif isinstance(node, ast.ClassDef):
                methods = {n.name for n in node.body
                           if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
                class_methods[node.name] = methods
                for name in methods:
                    function_defs.append({"module": module, "path": path,
                                          "name": f"{node.name}.{name}",
                                          "line": next(n.lineno for n in node.body
                                                       if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                                                       and n.name == name)})

        for node in ast.walk(tree):
            target = None
            if isinstance(node, ast.Import):
                for alias in node.names:
                    target = alias.name
                    matched = modules.get(target)
                    if matched:
                        import_edges.append({"source": path, "target_module": target,
                                             "target_paths": sorted(matched), "kind": "absolute"})
                    else:
                        external_imports.append({"source": path, "module": target})
            elif isinstance(node, ast.ImportFrom):
                target = (_relative_target(path, node.level, node.module)
                          if node.level else (node.module or ""))
                kind = "relative" if node.level else "absolute"

                # Resolve the imported module itself and any explicitly imported
                # submodule aliases. In Python, "from package import name" may
                # refer either to a symbol or to package.name; only emit the
                # latter when the tracked source inventory proves that module.
                resolved = {}
                if target:
                    exact = modules.get(target, [])
                    namespace = sorted({
                        source_path
                        for module_name, source_paths in modules.items()
                        if module_name.startswith(target + ".")
                        for source_path in source_paths
                    })
                    if exact or namespace:
                        resolved[target] = sorted(exact or namespace)

                for alias in node.names:
                    if alias.name == "*":
                        continue
                    submodule = ".".join(part for part in (target, alias.name) if part)
                    if not submodule:
                        continue
                    exact = modules.get(submodule, [])
                    namespace = sorted({
                        source_path
                        for module_name, source_paths in modules.items()
                        if module_name.startswith(submodule + ".")
                        for source_path in source_paths
                    })
                    if exact or namespace:
                        resolved[submodule] = sorted(exact or namespace)

                for resolved_module, target_paths in sorted(resolved.items()):
                    import_edges.append({
                        "source": path, "target_module": resolved_module,
                        "target_paths": target_paths, "kind": kind,
                    })

                if target and not resolved:
                    external_imports.append({"source": path, "module": target})

        class Visitor(ast.NodeVisitor):
            def __init__(self):
                self.scope = "<module>"
            def visit_FunctionDef(self, node):
                previous = self.scope
                self.scope = node.name
                self.generic_visit(node)
                self.scope = previous
            visit_AsyncFunctionDef = visit_FunctionDef
            def visit_Call(self, node):
                name = None
                if isinstance(node.func, ast.Name):
                    name = node.func.id
                elif (isinstance(node.func, ast.Attribute)
                      and isinstance(node.func.value, ast.Name)
                      and node.func.value.id in {"self", "cls"}):
                    name = node.func.attr
                if name and name in definitions:
                    same_file_call_edges.append({
                        "source_path": path, "caller": self.scope,
                        "callee": name, "line": node.lineno,
                        "resolution": "same_file_symbol_match",
                    })
                self.generic_visit(node)
        Visitor().visit(tree)

    return {
        "python_file_count": len(files),
        "parsed_python_file_count": len(parsed),
        "parse_errors": parse_errors,
        "module_count": len(modules),
        "function_definition_count": len(function_defs),
        "internal_import_edge_count": len(import_edges),
        "external_or_unresolved_import_count": len(external_imports),
        "same_file_call_edge_count": len(same_file_call_edges),
        "internal_import_edges": import_edges,
        "external_or_unresolved_imports": external_imports,
        "function_definitions": function_defs,
        "same_file_call_edges": same_file_call_edges,
        "python_source_bytes": total_bytes,
        "analysis_scope": "complete scanned Python file set; imports resolved by module-path signals; calls resolved only by same-file symbol matches",
    }


def load_repository_manifest(path: Path, owner: str) -> tuple[list[dict], str, str]:
    """Load a pinned, reviewed inventory; do not enumerate via rate-limited user API."""
    raw = path.read_bytes()
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise DiscoveryError("repository_manifest_invalid_json") from exc
    if not isinstance(manifest, dict) or manifest.get("schema") != "genesis.source-repository-list":
        raise DiscoveryError("repository_manifest_schema_invalid")
    if manifest.get("owner") != owner or not isinstance(manifest.get("repositories"), list):
        raise DiscoveryError("repository_manifest_owner_or_records_invalid")
    repositories = manifest["repositories"]
    if manifest.get("repository_count") != len(repositories):
        raise DiscoveryError("repository_manifest_count_mismatch")
    seen = set()
    for item in repositories:
        if not isinstance(item, dict):
            raise DiscoveryError("repository_manifest_entry_invalid")
        name, branch, visibility = item.get("repository"), item.get("default_branch"), item.get("visibility")
        if (not isinstance(name, str) or not name.startswith(owner + "/")
                or name.count("/") != 1 or not isinstance(branch, str) or not branch
                or visibility != "public"):
            raise DiscoveryError("repository_manifest_entry_out_of_scope_or_invalid")
        if name in seen:
            raise DiscoveryError("repository_manifest_duplicate")
        seen.add(name)
    return repositories, hashlib.sha256(raw).hexdigest(), str(manifest.get("captured_at", "UNKNOWN"))


def _scan_repository(repo: dict, token: str | None) -> dict:
    full_name = repo.get("repository")
    branch = repo.get("default_branch")
    if not isinstance(full_name, str) or not isinstance(branch, str) or not branch:
        return {"repository": full_name, "status": "UNKNOWN", "reason": "repository_identity_or_default_branch_missing"}
    try:
        # Resolve the exact default-branch head through Git's read-only smart
        # HTTP protocol. This avoids authenticated REST user endpoints and API
        # rate limits while preserving an immutable commit pin for the archive.
        remote = subprocess.run(
            ["git", "-c", "http.https://github.com/.extraheader=", "ls-remote",
             f"https://github.com/{full_name}.git", f"refs/heads/{branch}"],
            capture_output=True, text=True, timeout=45, check=False,
        )
        if remote.returncode != 0:
            raise DiscoveryError(f"default_branch_ref_unavailable:{remote.stderr[-300:]}")
        refs = [line.split() for line in remote.stdout.splitlines() if line.split()]
        sha = refs[0][0] if refs and len(refs[0]) >= 2 else None
        if not isinstance(sha, str) or not SHA.fullmatch(sha):
            raise DiscoveryError("default_branch_commit_sha_missing")
        archive_url = f"https://codeload.github.com/{full_name}/tar.gz/{sha}"
        with tempfile.TemporaryFile() as archive:
            archive_size = _download_archive(archive_url, archive, max_bytes=MAX_ARCHIVE_BYTES)
            files = {}
            total = 0
            truncated = False
            with tarfile.open(fileobj=archive, mode="r:gz") as tar:
                for member in tar:
                    if not member.isfile() or not member.name.endswith(".py"):
                        continue
                    if member.size > MAX_SINGLE_FILE_BYTES:
                        truncated = True
                        continue
                    total += member.size
                    if total > MAX_PYTHON_BYTES_PER_REPO:
                        truncated = True
                        break
                    stream = tar.extractfile(member)
                    if stream is None:
                        truncated = True
                        continue
                    rel = "/".join(PurePosixPath(member.name).parts[1:])
                    files[rel] = stream.read(MAX_SINGLE_FILE_BYTES + 1)
            graph = analyze_python_sources(files)
            complete = not truncated and not graph["parse_errors"]
            return {
                "repository": full_name, "default_branch": branch,
                "head_sha": sha, "status": "PASS" if complete else "PARTIAL",
                "archive_file_count": len(files), "archive_bytes": archive_size,
                "truncated": truncated,
                **graph,
                "limitation": "Static Python-only analysis. It is not a complete runtime call graph and does not resolve other languages, reflection, dynamic imports, plugin loading, dependency injection or generated code.",
            }
    except (DiscoveryError, tarfile.TarError, OSError, ValueError, subprocess.SubprocessError) as exc:
        return {"repository": full_name, "default_branch": branch,
                "status": "UNKNOWN", "reason": f"{type(exc).__name__}:{exc}"}


def run_discovery(owner: str, repository_manifest: Path, workers: int = 2) -> dict:
    if not isinstance(workers, int) or isinstance(workers, bool) or not 1 <= workers <= 12:
        raise ValueError("workers must be an integer between 1 and 12")
    repos, manifest_sha256, manifest_captured_at = load_repository_manifest(repository_manifest, owner)
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda repo: _scan_repository(repo, None), repos))
    counts = {status: sum(x.get("status") == status for x in results)
              for status in ("PASS", "PARTIAL", "UNKNOWN", "FAIL")}
    return {
        "schema": "genesis.source-python-dependency-graph",
        "schema_version": "0.1.0",
        "owner": owner,
        "repository_manifest_sha256": manifest_sha256,
        "repository_manifest_captured_at": manifest_captured_at,
        "repository_count": len(results),
        "status": "PASS" if counts["UNKNOWN"] == 0 and counts["FAIL"] == 0 and counts["PARTIAL"] == 0 else "PARTIAL",
        "repository_status_counts": counts,
        "python_file_count": sum(x.get("python_file_count", 0) for x in results),
        "internal_import_edge_count": sum(x.get("internal_import_edge_count", 0) for x in results),
        "same_file_call_edge_count": sum(x.get("same_file_call_edge_count", 0) for x in results),
        "external_or_unresolved_import_count": sum(x.get("external_or_unresolved_import_count", 0) for x in results),
        "repos": results,
        "scope_note": "The inventory attempts a full tracked-Python scan of each captured default-branch commit. Results are static signals, not proof of runtime dependency or behavior; non-Python languages and dynamic call edges remain outside this graph.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", default="rtynbirf")
    parser.add_argument("--output", type=Path, default=Path("source-python-dependency-graph.json"))
    parser.add_argument("--manifest", type=Path, default=Path("docs/migration/SOURCE_REPOSITORY_LIST.json"))
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    # The source repository list is a pinned, read-only snapshot.
    try:
        result = run_discovery(args.owner, args.manifest, args.workers)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (DiscoveryError, OSError, ValueError) as exc:
        print(f"SOURCE DEPENDENCY DISCOVERY FAILED: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({k: result[k] for k in (
        "status", "repository_count", "repository_status_counts",
        "python_file_count", "internal_import_edge_count",
        "same_file_call_edge_count", "external_or_unresolved_import_count")}))
    # A partial inventory is not a successful audit: every expected repository
    # must be scanned completely before the CLI can report success.
    return 0 if result.get("status") == "PASS" and result.get("repository_count", 0) > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
