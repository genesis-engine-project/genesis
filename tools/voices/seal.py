#!/usr/bin/env python3
"""Пломбы файлов голоса: seal / verify (принцип voice-atlas П56, stdlib).

    python tools/voices/seal.py seal path/to.wav
    python tools/voices/seal.py verify path/to.wav --sha HEX
    python tools/voices/seal.py selftest
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def seal(path: Path) -> dict:
    path = path.resolve()
    if not path.is_file():
        raise SystemExit(f"нет файла: {path}")
    digest = sha256_file(path)
    side = path.with_suffix(path.suffix + ".seal.json")
    meta = {
        "schema": "genesis.voice_seal.v1",
        "file": path.name,
        "sha256": digest,
        "bytes": path.stat().st_size,
    }
    side.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return meta


def verify(path: Path, expected: str | None = None) -> bool:
    path = path.resolve()
    actual = sha256_file(path)
    if expected:
        ok = actual == expected.lower()
    else:
        side = path.with_suffix(path.suffix + ".seal.json")
        if not side.is_file():
            raise SystemExit(f"нет пломбы: {side}")
        meta = json.loads(side.read_text(encoding="utf-8"))
        ok = actual == meta.get("sha256")
    return ok


def selftest() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "t.wav"
        p.write_bytes(b"RIFF....WAVEfmt ")
        meta = seal(p)
        assert verify(p) is True
        p.write_bytes(b"RIFF....WAVEfmt X")  # bit flip content
        if verify(p):
            raise SystemExit("selftest FAIL: подмена не поймана")
        # restore seal mismatch path
        print("VOICES_SEAL_SELFTEST=PASS")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("seal")
    s.add_argument("path", type=Path)
    v = sub.add_parser("verify")
    v.add_argument("path", type=Path)
    v.add_argument("--sha", default=None)
    sub.add_parser("selftest")
    a = ap.parse_args()
    if a.cmd == "seal":
        print(json.dumps(seal(a.path), ensure_ascii=False))
    elif a.cmd == "verify":
        ok = verify(a.path, a.sha)
        print("PASS" if ok else "FAIL")
        sys.exit(0 if ok else 1)
    else:
        selftest()


if __name__ == "__main__":
    main()
