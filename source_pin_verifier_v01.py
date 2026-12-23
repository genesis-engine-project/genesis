#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify source-capability evidence pins against immutable GitHub Git objects.

This checks that each cited commit exists and that every cited path resolves to
the recorded Git blob SHA in that commit's recursive tree. It does NOT prove
that the code behaves as described, that tests are sound, or that a donor is
admitted. Network/API uncertainty is UNKNOWN; contradictory object evidence is
FAIL. Read-only: only GitHub GET requests are issued.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable, Mapping

_SHA = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
_API = "https://api.github.com"


class SourcePinError(RuntimeError):
    pass


def _valid_sha(value: object) -> bool:
    return isinstance(value, str) and bool(_SHA.fullmatch(value))


def github_get_json(url: str, token: str | None = None) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "GENESIS-source-pin-verifier/0.1",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers, method="GET")
    payload = None
    last_error = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                payload = json.loads(response.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            last_error = exc
            retryable = exc.code in {403, 429, 500, 502, 503, 504}
            if not retryable or attempt == 3:
                raise SourcePinError(f"source_api_http_{exc.code}:{exc.reason}") from exc
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            reset_at = exc.headers.get("X-RateLimit-Reset") if exc.headers else None
            try:
                delay = float(retry_after) if retry_after else (
                    max(1.0, float(reset_at) - time.time()) if reset_at else 5.0 * (2 ** attempt)
                )
            except (TypeError, ValueError):
                delay = 5.0 * (2 ** attempt)
            time.sleep(min(max(delay, 1.0), 120.0))
        except (urllib.error.URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            last_error = exc
            if attempt == 3:
                raise SourcePinError(f"source_api_unavailable:{type(exc).__name__}:{exc}") from exc
            time.sleep(2.0 * (2 ** attempt))
    if payload is None:
        raise SourcePinError(f"source_api_unavailable:{type(last_error).__name__}:{last_error}")
    if not isinstance(payload, dict):
        raise SourcePinError("source_api_invalid_json_object")
    return payload


def _api_status(exc: Exception) -> str:
    message = str(exc).lower()
    if "404" in message or "not found" in message or "409" in message:
        # A 404 can mean absent OR inaccessible (e.g. private source repository).
        # Without a separately trusted access proof it must not become FAIL.
        return "UNKNOWN"
    if "source_api_unavailable" in message or "403" in message or "429" in message:
        return "UNKNOWN"
    return "UNKNOWN"


def verify_source_pins(
    evidence: Mapping,
    *,
    fetch_json: Callable[[str], dict] = github_get_json,
) -> dict:
    """Verify commit existence and all referenced Git blob pins.

    fetch_json is injectable for deterministic/offline tests. Each repository
    tree is fetched once even when several evidence records refer to it.
    """
    if not isinstance(evidence, Mapping) or not isinstance(evidence.get("records"), list):
        return {"status": "FAIL", "record_count": 0, "verified_pins": 0,
                "failed_pins": 0, "unknown_pins": 0,
                "errors": ["evidence.records must be a list"], "records": []}

    tree_cache: dict[tuple[str, str], tuple[str, dict[str, dict] | None, str | None]] = {}
    results = []
    errors = []
    counts = {"PASS": 0, "FAIL": 0, "UNKNOWN": 0}

    for record in evidence["records"]:
        rid = record.get("id") if isinstance(record, Mapping) else None
        repo = record.get("source_repository") if isinstance(record, Mapping) else None
        commit = record.get("source_commit") if isinstance(record, Mapping) else None
        if not isinstance(repo, str) or repo.count("/") != 1 or any(not x for x in repo.split("/")):
            result = {"id": rid, "status": "FAIL", "reason": "invalid_source_repository"}
            results.append(result); counts["FAIL"] += 1
            continue
        if not _valid_sha(commit):
            result = {"id": rid, "status": "FAIL", "reason": "invalid_source_commit"}
            results.append(result); counts["FAIL"] += 1
            continue

        key = (repo, commit)
        if key not in tree_cache:
            try:
                commit_doc = fetch_json(f"{_API}/repos/{repo}/git/commits/{commit}")
                tree_sha = (commit_doc.get("tree") or {}).get("sha")
                if not _valid_sha(tree_sha):
                    raise SourcePinError("commit_tree_sha_missing_or_invalid")
                tree_doc = fetch_json(f"{_API}/repos/{repo}/git/trees/{tree_sha}?recursive=1")
                if tree_doc.get("truncated") is True:
                    tree_cache[key] = ("UNKNOWN", None, "recursive_tree_truncated")
                else:
                    entries = tree_doc.get("tree")
                    if not isinstance(entries, list):
                        raise SourcePinError("recursive_tree_missing")
                    by_path = {}
                    for entry in entries:
                        if isinstance(entry, dict) and isinstance(entry.get("path"), str):
                            by_path[entry["path"]] = entry
                    tree_cache[key] = ("PASS", by_path, None)
            except Exception as exc:
                tree_cache[key] = (_api_status(exc), None, f"{type(exc).__name__}:{exc}")

        tree_status, tree, tree_error = tree_cache[key]
        if tree_status != "PASS" or tree is None:
            result = {"id": rid, "repository": repo, "commit": commit,
                      "status": "UNKNOWN", "reason": tree_error or "source_tree_unavailable"}
            results.append(result); counts["UNKNOWN"] += 1
            continue

        refs = []
        license_record = record.get("license")
        if isinstance(license_record, Mapping):
            refs.append(("license", license_record.get("path"), license_record.get("blob_sha")))
        evidence_refs = record.get("evidence")
        if isinstance(evidence_refs, list):
            for index, item in enumerate(evidence_refs):
                if isinstance(item, Mapping):
                    refs.append((f"evidence[{index}]", item.get("path"), item.get("blob_sha")))
        else:
            evidence_refs = []
        if not refs:
            result = {"id": rid, "repository": repo, "commit": commit,
                      "status": "FAIL", "reason": "no_pinned_paths"}
            results.append(result); counts["FAIL"] += 1
            continue

        pin_results = []
        for label, path, expected in refs:
            if not isinstance(path, str) or not path or not _valid_sha(expected):
                pin_results.append({"reference": label, "status": "FAIL",
                                    "reason": "path_or_blob_sha_missing"})
                continue
            actual_entry = tree.get(path)
            if actual_entry is None:
                pin_results.append({"reference": label, "path": path, "status": "FAIL",
                                    "reason": "path_absent_from_pinned_commit"})
                continue
            if actual_entry.get("type") != "blob":
                pin_results.append({"reference": label, "path": path, "status": "FAIL",
                                    "reason": "path_is_not_blob"})
                continue
            actual = actual_entry.get("sha")
            if actual != expected:
                pin_results.append({"reference": label, "path": path, "status": "FAIL",
                                    "expected_blob_sha": expected, "actual_blob_sha": actual,
                                    "reason": "blob_sha_mismatch"})
            else:
                pin_results.append({"reference": label, "path": path, "status": "PASS",
                                    "blob_sha": actual})

        statuses = {item["status"] for item in pin_results}
        status = "FAIL" if "FAIL" in statuses else ("UNKNOWN" if "UNKNOWN" in statuses else "PASS")
        counts[status] += 1
        result = {"id": rid, "repository": repo, "commit": commit,
                  "status": status, "pin_count": len(pin_results), "pins": pin_results}
        results.append(result)
        if status != "PASS":
            errors.append({"id": rid, "status": status,
                           "reasons": [p.get("reason") for p in pin_results if p["status"] != "PASS"]})

    overall = "FAIL" if counts["FAIL"] else ("UNKNOWN" if counts["UNKNOWN"] else "PASS")
    return {
        "schema": "genesis.source-pin-verification",
        "schema_version": "0.1.0",
        "status": overall,
        "scope": "immutable Git commit and blob identity only; not source behavior or donor admission",
        "record_count": len(results),
        "verified_records": counts["PASS"],
        "failed_records": counts["FAIL"],
        "unknown_records": counts["UNKNOWN"],
        "verified_pins": sum(p.get("status") == "PASS" for r in results for p in r.get("pins", [])),
        "failed_pins": sum(p.get("status") == "FAIL" for r in results for p in r.get("pins", [])),
        "unknown_pins": sum(p.get("status") == "UNKNOWN" for r in results for p in r.get("pins", [])),
        "errors": errors,
        "records": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path,
                        default=Path("docs/migration/SOURCE_CAPABILITY_EVIDENCE.json"))
    parser.add_argument("--output", type=Path, default=Path("source-pin-verification.json"))
    args = parser.parse_args()
    try:
        evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
        result = verify_source_pins(evidence)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                               encoding="utf-8")
    except (OSError, json.JSONDecodeError, SourcePinError) as exc:
        print(f"SOURCE PIN VERIFICATION UNAVAILABLE: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({k: result[k] for k in (
        "status", "record_count", "verified_records", "failed_records",
        "unknown_records", "verified_pins", "failed_pins", "unknown_pins",
        "errors")}, ensure_ascii=False))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
