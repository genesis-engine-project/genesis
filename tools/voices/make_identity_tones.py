#!/usr/bin/env python3
"""Детерминированные identity-тона спикеров (якорь реестра, не клон)."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "manifest.json"
AUDIO = ROOT / "audio"
SR = 24000
DUR = 0.35


def tone_for(speaker_id: str) -> tuple[list[int], int]:
    seed = int(hashlib.sha256(speaker_id.encode()).hexdigest()[:8], 16)
    base = 180 + (seed % 220)
    n = int(SR * DUR)
    samples = []
    for i in range(n):
        t = i / SR
        env = min(1.0, i / (SR * 0.02)) * min(1.0, (n - i) / (SR * 0.04))
        val = 0.35 * env * math.sin(2 * math.pi * base * t)
        val += 0.12 * env * math.sin(2 * math.pi * (base * 2) * t)
        samples.append(int(val * 32767))
    return samples, base


def write_wav(path: Path, samples: list[int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(struct.pack("<" + "h" * len(samples), *samples))


def main() -> None:
    spec = importlib.util.spec_from_file_location("seal", ROOT / "seal.py")
    seal_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(seal_mod)

    reg = json.loads(MANIFEST.read_text(encoding="utf-8"))
    seals = {}
    for sid in reg["speakers"]:
        path = AUDIO / f"{sid}_identity.wav"
        samples, hz = tone_for(sid)
        write_wav(path, samples)
        meta = seal_mod.seal(path)
        reg["speakers"][sid]["identity_tone"] = {
            "file": f"audio/{sid}_identity.wav",
            "hz": hz,
            "sha256": meta["sha256"],
            "bytes": meta["bytes"],
        }
        seals[sid] = meta["sha256"]
    MANIFEST.write_text(json.dumps(reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"sealed": seals}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
