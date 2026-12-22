#!/usr/bin/env python3
"""Fail-closed structural validator for the GENESIS capability registry."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REGISTRY = ROOT / "CAPABILITY_REGISTRY.json"
SHA256 = re.compile(r"^[0-9a-f]{64}$")
ALLOWED = {
    "DISCOVERED", "MAPPED", "ADAPTED", "TESTED", "INTEGRATED",
    "INDEPENDENTLY_ACCEPTED", "REJECTED", "BLOCKED", "UNKNOWN",
}


def validate(data: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["registry root must be an object"]
    if data.get("schema") != "genesis.capability-registry":
        errors.append("schema identifier mismatch")
    if data.get("version") != "0.1.0":
        errors.append("unsupported registry version")
    caps = data.get("capabilities")
    if not isinstance(caps, list) or not caps:
        return errors + ["capabilities must be a non-empty array"]
    seen: set[str] = set()
    for i, cap in enumerate(caps):
        prefix = f"capabilities[{i}]"
        if not isinstance(cap, dict):
            errors.append(f"{prefix} must be an object")
            continue
        cid = cap.get("id")
        if not isinstance(cid, str) or not cid.strip() or cid in seen:
            errors.append(f"{prefix}.id missing or duplicated")
        else:
            seen.add(cid)
        if cap.get("status") not in ALLOWED and cap.get("status") not in {
            "SOURCE_PRESENT_NOT_ACCEPTED", "IMPLEMENTED_IN_REPOSITORY_UNVERIFIED_HERE"
        }:
            errors.append(f"{prefix}.status is not a recognized evidence state")
        source = cap.get("source")
        if not isinstance(source, dict):
            errors.append(f"{prefix}.source missing")
            continue
        if not isinstance(source.get("repository"), str) or not source["repository"]:
            errors.append(f"{prefix}.source.repository missing")
        if not isinstance(source.get("revision"), str) or not re.search(r"@[0-9a-f]{40}$", source["revision"]):
            errors.append(f"{prefix}.source.revision must pin a 40-hex commit")
        paths = source.get("paths")
        if not isinstance(paths, list) or not paths or any(not isinstance(p, str) or not p for p in paths):
            errors.append(f"{prefix}.source.paths must be non-empty")
        digest = source.get("sha256")
        if digest is not None and (not isinstance(digest, str) or not SHA256.fullmatch(digest)):
            errors.append(f"{prefix}.source.sha256 must be null or 64 lowercase hex")
        if cap.get("status") == "INDEPENDENTLY_ACCEPTED":
            if digest is None:
                errors.append(f"{prefix}: accepted capability requires source SHA-256")
            if not cap.get("tests") or not cap.get("independent_acceptance"):
                errors.append(f"{prefix}: accepted capability requires tests and independent acceptance evidence")
    return errors


def main() -> int:
    try:
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"REGISTRY INVALID: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    errors = validate(data)
    if errors:
        print("\n".join(f"FAIL: {e}" for e in errors), file=sys.stderr)
        return 1
    print(f"PASS: {len(data['capabilities'])} capability records; fail-closed provenance schema valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
