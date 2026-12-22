#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Refresh git-blob digests in docs/assurance/REVIEW_PACKAGE.json against the worktree.

Fail-closed: never deletes refs; only updates sha256 for existing repo-file entries.
Does not claim review PASS by itself — run validate_review_package / unittest after.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PKG = ROOT / "docs/assurance/REVIEW_PACKAGE.json"


def git_blob_oid(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha256(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def refresh(pkg_path: Path, *, check_only: bool = False) -> dict:
    pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
    changed: list[str] = []
    missing: list[str] = []
    for section in ("artifacts", "registers", "evidence"):
        for ref in pkg.get(section, []):
            uri = ref.get("uri", "")
            if not isinstance(uri, str) or not uri.startswith("repo-file:"):
                continue
            rel = uri[len("repo-file:"):].split("@", 1)[0]
            path = (ROOT / rel).resolve()
            try:
                path.relative_to(ROOT.resolve())
            except ValueError:
                missing.append(rel)
                continue
            if not path.is_file():
                missing.append(rel)
                continue
            actual = git_blob_oid(path)
            if ref.get("sha256") != actual:
                changed.append(rel)
                if not check_only:
                    ref["sha256"] = actual
    if not check_only and changed:
        pkg_path.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "schema": "genesis.review-package-digest-refresh.v1",
        "status": "FAIL" if missing else ("STALE" if changed and check_only else "PASS"),
        "changed": changed,
        "missing": missing,
        "wrote": bool(changed) and not check_only,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkg", type=Path, default=DEFAULT_PKG)
    ap.add_argument("--check", action="store_true", help="report STALE without writing")
    args = ap.parse_args()
    result = refresh(args.pkg, check_only=args.check)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["missing"]:
        return 2
    if args.check and result["changed"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
