#!/usr/bin/env python3
"""Read-only diagnostic: print exact SHA-256 Git-blob digests for review-package refs."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "docs/assurance/REVIEW_PACKAGE.json"

def git_blob_sha256(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha256(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def main() -> int:
    package = json.loads(PACKAGE.read_text(encoding="utf-8"))
    seen = set()
    rows = []
    for group in ("artifacts", "registers", "evidence"):
        for ref in package.get(group, []):
            uri = ref.get("uri", "")
            if not uri.startswith("repo-file:"):
                continue
            spec = uri[len("repo-file:"):]
            path_text, sep, commit = spec.partition("@")
            if not sep:
                rows.append({"path": path_text, "error": "invalid_uri"})
                continue
            if path_text in seen:
                rows.append({"path": path_text, "duplicate": True})
                continue
            seen.add(path_text)
            path = (ROOT / path_text).resolve()
            try:
                path.relative_to(ROOT)
            except ValueError:
                rows.append({"path": path_text, "error": "path_escape"})
                continue
            if not path.is_file():
                rows.append({"path": path_text, "error": "missing"})
                continue
            actual = git_blob_sha256(path)
            rows.append({
                "path": path_text,
                "expected": ref.get("sha256"),
                "actual": actual,
                "match": actual == ref.get("sha256"),
            })
    print(json.dumps({"schema": "genesis.review-package-digest-diagnostic.v1", "files": rows}, ensure_ascii=False, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
