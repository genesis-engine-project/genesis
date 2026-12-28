#!/usr/bin/env python3
"""Линт реестра голосов: схема, identity-тона, пломбы сходятся."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "manifest.json"


def main() -> int:
    errors = []
    reg = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if reg.get("schema") != "genesis.voice_registry.v1":
        errors.append("schema")
    for sid, cfg in (reg.get("speakers") or {}).items():
        tone = cfg.get("identity_tone")
        if not tone:
            errors.append(f"{sid}: no identity_tone")
            continue
        path = ROOT / tone["file"]
        if not path.is_file():
            errors.append(f"{sid}: missing {tone['file']}")
            continue
        import hashlib
        h = hashlib.sha256(path.read_bytes()).hexdigest()
        if h != tone.get("sha256"):
            errors.append(f"{sid}: seal mismatch")
        side = path.with_suffix(path.suffix + ".seal.json")
        if side.is_file():
            meta = json.loads(side.read_text(encoding="utf-8"))
            if meta.get("sha256") != h:
                errors.append(f"{sid}: seal.json mismatch")
    if errors:
        print("VOICES_LINT=FAIL")
        for e in errors:
            print(" ", e)
        return 1
    print("VOICES_LINT=PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
