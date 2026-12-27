#!/usr/bin/env python3
"""Локальный синтез речи без внешнего сервиса (espeak-ng).

Выход: моно WAV PCM16 24 кГц — формат, который ждёт produce_episode / real_video_engine.

    python tools/local_tts.py --speaker tim --text "Привет" --out out.wav

Голоса (грубое различие по pitch/speed, ru):
  tim, mira, beep, pixel, bublik, adult
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# espeak-ng: -v ru, pitch 0..99, speed wpm
SPEAKER_ALIASES = {
    "тим": "tim", "tim": "tim",
    "мира": "mira", "mira": "mira",
    "бип": "beep", "beep": "beep",
    "пиксель": "pixel", "pixel": "pixel",
    "бублик": "bublik", "bublik": "bublik",
    "adult": "adult",
}

VOICES = {
    "tim": {"voice": "ru", "pitch": 55, "speed": 150},
    "mira": {"voice": "ru+f2", "pitch": 70, "speed": 145},
    "beep": {"voice": "ru", "pitch": 35, "speed": 160},
    "pixel": {"voice": "ru", "pitch": 45, "speed": 155},
    "bublik": {"voice": "ru", "pitch": 60, "speed": 140},
    "adult": {"voice": "ru", "pitch": 40, "speed": 135},
}


def synthesize(text: str, speaker: str, out: Path) -> None:
    bin = shutil.which("espeak-ng") or shutil.which("espeak")
    if not bin:
        raise SystemExit("espeak-ng/espeak не найден")
    key = SPEAKER_ALIASES.get(speaker.lower().strip(), "adult")
    cfg = VOICES.get(key) or VOICES["adult"]
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.wav"
        cmd = [
            bin,
            "-v", cfg["voice"],
            "-p", str(cfg["pitch"]),
            "-s", str(cfg["speed"]),
            "-w", str(raw),
            text,
        ]
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if done.returncode != 0 or not raw.is_file() or raw.stat().st_size == 0:
            raise SystemExit(f"espeak-ng FAIL: {done.stderr[-400:]}")
        # Нормализация в моно PCM16 24 кГц
        conv = subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(raw),
             "-ac", "1", "-ar", "24000", "-sample_fmt", "s16", str(out)],
            capture_output=True, text=True, timeout=60,
        )
        if conv.returncode != 0 or not out.is_file() or out.stat().st_size == 0:
            raise SystemExit(f"ffmpeg FAIL: {conv.stderr[-400:]}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--speaker", required=True)
    ap.add_argument("--text", required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    synthesize(a.text, a.speaker, a.out)
    print(f"[local_tts] {a.out} speaker={a.speaker} bytes={a.out.stat().st_size}")


if __name__ == "__main__":
    main()
