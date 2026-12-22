#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only GitHub source-account audit for GENESIS migration Gate A.

The script only performs GET requests. It never writes to the source account.
It captures repository metadata, default-branch commit/tree, branches, tags,
releases, workflow definitions and a bounded recent Actions history.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


API = "https://api.github.com"
PER_PAGE = 100
RECENT_RUNS = 10
DEPENDENCY_FILES = {
    "package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock",
    "pyproject.toml", "requirements.txt", "Pipfile", "Pipfile.lock",
    "Cargo.toml", "Cargo.lock", "go.mod", "go.sum", "Gemfile",
    "Gemfile.lock", "pom.xml", "build.gradle", "build.gradle.kts",
    "composer.json", "composer.lock", "mix.exs", "pubspec.yaml",
}


class AuditError(RuntimeError):
    pass


def api_get(path: str, token: str, *, opener=urlopen, timeout: int = 30):
    request = Request(
        API + path,
        headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Authorization": "Bearer " + token,
            "User-Agent": "GENESIS-read-only-source-audit/0.1",
        },
        method="GET",
    )
    try:
        with opener(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        raise AuditError(f"GitHub API HTTP {exc.code}: {body}") from exc
    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise AuditError(f"GitHub API unavailable: {type(exc).__name__}") from exc


def pages(path: str, token: str, *, key: str | None = None, get=api_get) -> list:
    collected = []
    page = 1
    while True:
        separator = "&" if "?" in path else "?"
        payload = get(f"{path}{separator}{urlencode({'per_page': PER_PAGE, 'page': page})}", token)
        if key is None:
            if not isinstance(payload, list):
                raise AuditError(f"expected list response at {path}")
            batch = payload
        else:
            if not isinstance(payload, dict) or not isinstance(payload.get(key), list):
                raise AuditError(f"expected {key} list response at {path}")
            batch = payload[key]
        collected.extend(batch)
        if len(batch) < PER_PAGE:
            return collected
        page += 1


def classify_error(exc: Exception) -> str:
    message = str(exc)
    if "HTTP 404" in message:
        return "ABSENT"
    if "HTTP 403" in message or "HTTP 429" in message:
        return "UNAVAILABLE"
    return "UNKNOWN"


def collect_optional(path: str, token: str, *, key: str | None = None, get=api_get) -> dict:
    try:
        return {"status": "PASS", "items": pages(path, token, key=key, get=get)}
    except AuditError as exc:
        return {"status": classify_error(exc), "items": [], "error": str(exc)}


def summarize_tree(tree_payload: dict) -> dict:
    entries = tree_payload.get("tree")
    if not isinstance(entries, list):
        raise AuditError("Git tree response has no tree list")
    paths = [item.get("path", "") for item in entries if isinstance(item, dict)]
    dependencies = sorted({
        path for path in paths
        if Path(path).name in DEPENDENCY_FILES
    })
    dependency_files = [
        {"path": item.get("path"), "git_blob_sha": item.get("sha"), "size": item.get("size")}
        for item in entries
        if isinstance(item, dict) and Path(item.get("path", "")).name in DEPENDENCY_FILES
        and item.get("type") == "blob"
    ]
    license_files = [
        {"path": item.get("path"), "git_blob_sha": item.get("sha"), "size": item.get("size")}
        for item in entries
        if isinstance(item, dict) and item.get("type") == "blob"
        and (
            Path(item.get("path", "")).name.lower() in {"license", "copying", "notice", "patents"}
            or Path(item.get("path", "")).name.lower().startswith(("license.", "copying.", "notice."))
        )
    ]
    submodules = [
        {"path": item.get("path"), "sha": item.get("sha")}
        for item in entries
        if isinstance(item, dict) and item.get("mode") == "160000"
    ]
    return {
        "tree_sha": tree_payload.get("sha"),
        "entry_count": len(entries),
        "truncated": bool(tree_payload.get("truncated")),
        "entries": [
            {
                "path": item.get("path"),
                "mode": item.get("mode"),
                "type": item.get("type"),
                "sha": item.get("sha"),
                "size": item.get("size"),
            }
            for item in entries if isinstance(item, dict)
        ],
        "dependency_manifests": dependencies,
        "dependency_manifest_files": dependency_files,
        "license_files": license_files,
        "submodules": submodules,
        "gitmodules_present": ".gitmodules" in paths,
        "gitattributes_present": ".gitattributes" in paths,
    }


def collect_optional_object(path: str, token: str, *, get=api_get) -> dict:
    try:
        payload = get(path, token)
        if not isinstance(payload, dict):
            raise AuditError(f"expected object response at {path}")
        return {"status": "PASS", "item": payload}
    except AuditError as exc:
        return {"status": classify_error(exc), "item": None, "error": str(exc)}


def summarize_secret_alerts(result: dict) -> dict:
    if result.get("status") != "PASS":
        return result
    safe_fields = (
        "number", "state", "secret_type", "secret_type_display_name",
        "validity", "resolution", "created_at", "resolved_at", "html_url",
    )
    return {
        "status": "PASS",
        "count": len(result.get("items", [])),
        "items": [
            {key: item.get(key) for key in safe_fields if key in item}
            for item in result.get("items", []) if isinstance(item, dict)
        ],
        "secret_values_included": False,
    }


def audit_repository(metadata: dict, token: str, *, get=api_get) -> dict:
    full_name = metadata["full_name"]
    prefix = f"/repos/{full_name}"
    record = {
        "repository": {
            "id": metadata.get("id"),
            "full_name": full_name,
            "visibility": metadata.get("visibility"),
            "private": metadata.get("private"),
            "archived": metadata.get("archived"),
            "fork": metadata.get("fork"),
            "default_branch": metadata.get("default_branch"),
            "created_at": metadata.get("created_at"),
            "updated_at": metadata.get("updated_at"),
            "pushed_at": metadata.get("pushed_at"),
            "size_kb": metadata.get("size"),
            "language": metadata.get("language"),
            "license_spdx": (metadata.get("license") or {}).get("spdx_id"),
            "html_url": metadata.get("html_url"),
            "topics": metadata.get("topics", []),
        },
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "read_only": True,
    }

    try:
        commit = get(
            f"{prefix}/commits/{metadata['default_branch']}", token
        )
        record["default_branch_head"] = {
            "status": "PASS",
            "sha": commit.get("sha"),
            "committed_at": ((commit.get("commit") or {}).get("committer") or {}).get("date"),
            "tree_sha": (commit.get("commit") or {}).get("tree", {}).get("sha"),
            "message_subject": ((commit.get("commit") or {}).get("message") or "").split("\n")[0],
            "signature_verified": (commit.get("commit") or {}).get("verification", {}).get("verified"),
        }
    except AuditError as exc:
        record["default_branch_head"] = {"status": classify_error(exc), "error": str(exc)}

    record["branches"] = collect_optional(f"{prefix}/branches", token, get=get)
    record["tags"] = collect_optional(f"{prefix}/tags", token, get=get)
    record["releases"] = collect_optional(f"{prefix}/releases", token, get=get)
    record["workflows"] = collect_optional(f"{prefix}/actions/workflows", token, key="workflows", get=get)
    issue_result = collect_optional(f"{prefix}/issues?state=all", token, get=get)
    if issue_result["status"] == "PASS":
        issue_items = [
            {
                "number": item.get("number"),
                "title": item.get("title"),
                "state": item.get("state"),
                "created_at": item.get("created_at"),
                "updated_at": item.get("updated_at"),
                "closed_at": item.get("closed_at"),
                "html_url": item.get("html_url"),
                "labels": [label.get("name") for label in item.get("labels", []) if isinstance(label, dict)],
            }
            for item in issue_result["items"]
            if isinstance(item, dict) and "pull_request" not in item
        ]
        record["issues"] = {
            "status": "PASS", "count": len(issue_items), "items": issue_items,
            "discussion_bodies_and_comments": "NOT_EXPORTED",
        }
    else:
        record["issues"] = issue_result

    pull_result = collect_optional(f"{prefix}/pulls?state=all", token, get=get)
    if pull_result["status"] == "PASS":
        pull_items = [
            {
                "number": item.get("number"),
                "title": item.get("title"),
                "state": item.get("state"),
                "created_at": item.get("created_at"),
                "updated_at": item.get("updated_at"),
                "closed_at": item.get("closed_at"),
                "merged_at": item.get("merged_at"),
                "html_url": item.get("html_url"),
                "head_sha": (item.get("head") or {}).get("sha"),
                "base_sha": (item.get("base") or {}).get("sha"),
            }
            for item in pull_result["items"] if isinstance(item, dict)
        ]
        record["pull_requests"] = {
            "status": "PASS", "count": len(pull_items), "items": pull_items,
            "reviews_and_discussion_comments": "NOT_EXPORTED",
        }
    else:
        record["pull_requests"] = pull_result

    runs_path = f"{prefix}/actions/runs?{urlencode({'per_page': RECENT_RUNS})}"
    try:
        runs = get(runs_path, token)
        record["recent_actions_runs"] = {
            "status": "PASS",
            "total_count": runs.get("total_count"),
            "items": [
                {
                    "id": item.get("id"),
                    "name": item.get("name"),
                    "event": item.get("event"),
                    "status": item.get("status"),
                    "conclusion": item.get("conclusion"),
                    "head_sha": item.get("head_sha"),
                    "created_at": item.get("created_at"),
                    "html_url": item.get("html_url"),
                }
                for item in runs.get("workflow_runs", [])
            ],
        }
    except AuditError as exc:
        record["recent_actions_runs"] = {"status": classify_error(exc), "items": [], "error": str(exc)}

    tree_sha = (record.get("default_branch_head") or {}).get("tree_sha")
    if tree_sha:
        try:
            tree = get(f"{prefix}/git/trees/{tree_sha}?recursive=1", token)
            tree_summary = summarize_tree(tree)
            record["tree"] = {
                "status": "PARTIAL" if tree_summary["truncated"] else "PASS",
                **tree_summary,
            }
        except AuditError as exc:
            record["tree"] = {"status": classify_error(exc), "error": str(exc)}
    else:
        record["tree"] = {"status": "UNAVAILABLE", "error": "default branch tree SHA unavailable"}

    tree_data = record.get("tree") or {}
    license_files = tree_data.get("license_files", [])
    dependency_files = tree_data.get("dependency_manifest_files", [])
    record["license_file_audit"] = {
        "status": "PASS" if license_files else ("ABSENT" if record["tree"]["status"] == "PASS" else "UNKNOWN"),
        "files": license_files,
        "content_review": "NOT_RUN",
        "dependency_license_review": "NOT_RUN",
    }
    record["dependency_manifest_inventory"] = {
        "status": "PASS" if dependency_files else ("ABSENT" if record["tree"]["status"] == "PASS" else "UNKNOWN"),
        "files": dependency_files,
        "resolution": "NOT_RUN",
    }
    record["lfs_inventory"] = {
        "status": "PARTIAL" if tree_data.get("gitattributes_present") else ("ABSENT" if record["tree"]["status"] == "PASS" else "UNKNOWN"),
        "gitattributes_present": bool(tree_data.get("gitattributes_present")),
        "pointer_objects_verified": False,
        "object_verification": "NOT_RUN",
    }

    sbom = collect_optional_object(f"{prefix}/dependency-graph/sbom", token, get=get)
    if sbom["status"] == "PASS":
        raw_sbom = sbom.get("item") or {}
        packages = raw_sbom.get("sbom", {}).get("packages", []) if isinstance(raw_sbom.get("sbom"), dict) else []
        record["dependency_graph_api"] = {
            "status": "PASS",
            "spdx_version": raw_sbom.get("sbom", {}).get("spdxVersion") if isinstance(raw_sbom.get("sbom"), dict) else None,
            "package_count": len(packages),
            "packages": [
                {
                    "name": item.get("name"),
                    "version": item.get("versionInfo"),
                    "license": item.get("licenseConcluded") or item.get("licenseDeclared"),
                    "purls": [
                        ref.get("referenceLocator") for ref in item.get("externalRefs", [])
                        if isinstance(ref, dict) and ref.get("referenceType") == "purl"
                    ],
                }
                for item in packages if isinstance(item, dict)
            ],
        }
    else:
        record["dependency_graph_api"] = {"status": sbom["status"], "error": sbom.get("error")}

    alerts = collect_optional(f"{prefix}/secret-scanning/alerts?state=open", token, get=get)
    record["secret_scanning"] = summarize_secret_alerts(alerts)

    protection = collect_optional_object(
        f"{prefix}/branches/{metadata.get('default_branch')}/protection", token, get=get
    )
    record["branch_protection"] = {
        "status": protection["status"],
        "protected": protection["status"] == "PASS",
        "details": protection.get("item") if protection["status"] == "PASS" else None,
        "error": protection.get("error"),
    }
    rulesets = collect_optional(f"{prefix}/rulesets?includes_parents=true", token, get=get)
    record["rulesets"] = rulesets

    dimensions = [
        record["default_branch_head"]["status"],
        record["branches"]["status"],
        record["tags"]["status"],
        record["releases"]["status"],
        record["workflows"]["status"],
        record["recent_actions_runs"]["status"],
        record["issues"]["status"],
        record["pull_requests"]["status"],
        record["tree"]["status"],
        record["license_file_audit"]["status"],
        record["dependency_manifest_inventory"]["status"],
        record["dependency_graph_api"]["status"],
        record["secret_scanning"]["status"],
        record["branch_protection"]["status"],
        record["rulesets"]["status"],
    ]
    record["capture_status"] = "PASS" if all(x in {"PASS", "ABSENT"} for x in dimensions) else "PARTIAL"
    return record


def write_outputs(records: list[dict], output_dir: Path, owner: str) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "source_repository_ledger.jsonl").write_text(
        "".join(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n" for item in records),
        encoding="utf-8",
    )
    (output_dir / "source_tree_manifest.jsonl").write_text(
        "".join(
            json.dumps({
                "repository": item["repository"]["full_name"],
                "tree": item.get("tree"),
            }, ensure_ascii=False, sort_keys=True) + "\n"
            for item in records
        ),
        encoding="utf-8",
    )
    summary = {
        "schema": "genesis.source-account-manifest",
        "schema_version": "0.1.0",
        "owner": owner,
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "repository_count": len(records),
        "read_only": True,
        "capture_status": "PARTIAL",  # dependency graph, secret scanning and license-file audit remain open
        "repositories": [
            {
                "full_name": item["repository"]["full_name"],
                "default_branch": item["repository"]["default_branch"],
                "head_sha": (item.get("default_branch_head") or {}).get("sha"),
                "tree_sha": (item.get("tree") or {}).get("tree_sha"),
                "capture_status": item["capture_status"],
                "branches": len(item["branches"]["items"]),
                "tags": len(item["tags"]["items"]),
                "releases": len(item["releases"]["items"]),
                "workflows": len(item["workflows"]["items"]),
                "recent_runs": len(item["recent_actions_runs"]["items"]),
                "issues": (item.get("issues") or {}).get("count", 0),
                "pull_requests": (item.get("pull_requests") or {}).get("count", 0),
                "tree_entries": (item.get("tree") or {}).get("entry_count", 0),
                "tree_truncated": (item.get("tree") or {}).get("truncated"),
                "license_spdx": item["repository"]["license_spdx"],
                "license_files": len((item.get("license_file_audit") or {}).get("files", [])),
                "dependency_manifests": len((item.get("dependency_manifest_inventory") or {}).get("files", [])),
                "dependency_graph_status": (item.get("dependency_graph_api") or {}).get("status", "NOT_RUN"),
                "secret_scanning_status": (item.get("secret_scanning") or {}).get("status", "NOT_RUN"),
                "branch_protection_status": (item.get("branch_protection") or {}).get("status", "NOT_RUN"),
                "rulesets_status": (item.get("rulesets") or {}).get("status", "NOT_RUN"),
                "lfs_status": (item.get("lfs_inventory") or {}).get("status", "NOT_RUN"),
            }
            for item in records
        ],
        "not_proven": [
            "dependency graph completeness beyond the GitHub-generated SBOM",
            "license text and dependency license obligations (paths and blob pins are inventoried only)",
            "secret scanning when GitHub permissions or feature availability return UNAVAILABLE/ABSENT",
            "full commit history and historical trees across all commits",
            "issue/PR bodies, comments, reviews, review threads and attachments (metadata references only)",
            "Git LFS object inventory and object verification",
            "full Actions history beyond the bounded recent window",
        ],
    }
    (output_dir / "source_account_manifest.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Source account audit summary",
        "",
        f"- Owner: `{owner}`",
        f"- Repositories: {len(records)}",
        f"- Capture status: **{summary['capture_status']}**",
        "- Access: read-only GET requests; no source repository mutations.",
        "",
        "| Repository | Default branch | HEAD | Branches | Tags | Releases | Workflows | Tree entries | Status |",
        "|---|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for item in summary["repositories"]:
        lines.append(
            f"| `{item['full_name']}` | `{item['default_branch']}` | "
            f"`{item['head_sha'] or 'UNAVAILABLE'}` | {item['branches']} | {item['tags']} | "
            f"{item['releases']} | {item['workflows']} | {item['tree_entries']} | {item['capture_status']} |"
        )
    lines += ["", "## Not proven", *[f"- {item}" for item in summary["not_proven"]], ""]
    (output_dir / "source_audit_summary.md").write_text("\n".join(lines), encoding="utf-8")
    return summary


def run_audit(owner: str, token: str, output_dir: Path, *, get=api_get, workers: int = 6) -> dict:
    if not token:
        raise ValueError("GITHUB_TOKEN is required for a complete read-only inventory")
    if not isinstance(workers, int) or isinstance(workers, bool) or not 1 <= workers <= 16:
        raise ValueError("workers must be an integer between 1 and 16")
    repositories = pages(f"/users/{owner}/repos?type=owner&sort=full_name", token, get=get)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        records = list(pool.map(lambda item: audit_repository(item, token, get=get), repositories))
    return write_outputs(records, output_dir, owner)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", default="rtynbirf")
    parser.add_argument("--output-dir", type=Path, default=Path("source-audit-output"))
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_SOURCE_READ_TOKEN")
    try:
        summary = run_audit(args.owner, token or "", args.output_dir, workers=args.workers)
    except (AuditError, OSError, ValueError) as exc:
        print(f"SOURCE AUDIT FAILED: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "repository_count": summary["repository_count"],
        "capture_status": summary["capture_status"],
        "output_dir": str(args.output_dir),
    }, ensure_ascii=False))
    return 0 if summary["repository_count"] > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
