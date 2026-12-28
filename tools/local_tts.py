#!/usr/bin/env python3
"""Локальный TTS без внешних сервисов.

Принципы дома (voice-atlas):
  · реестр голосов (manifest) — что заявлено, то используется
  · sidecar-пломба sha256 рядом с WAV
  · тембр = pitch/speed + детерминированный FX-профиль спикера
  · не ElevenLabs и не облако

    python tools/local_tts.py --speaker ТИМ --text "Привет" --out a.wav
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST_PATH = ROOT / "voices" / "manifest.json"

SPEAKER_ALIASES = {
    "тим": "tim", "tim": "tim",
    "мира": "mira", "mira": "mira",
    "бип": "beep", "beep": "beep",
    "пиксель": "pixel", "pixel": "pixel",
    "бублик": "bublik", "bublik": "bublik",
    "adult": "adult",
}


def _load_registry() -> dict:
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if data.get("schema") != "genesis.voice_registry.v1":
        raise SystemExit(f"неверный schema реестра: {MANIFEST_PATH}")
    return data


def _sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _sha_file(path: Path) -> str:
    return _sha_bytes(path.read_bytes())


def _split_phrases(text: str) -> list[str]:
    """Фразы по пунктуации — паузы как у осмысленной речи."""
    parts = re.split(r"([.!?…]+|\n+)", text.strip())
    out: list[str] = []
    buf = ""
    for p in parts:
        if not p:
            continue
        if re.fullmatch(r"[.!?…]+|\n+", p):
            buf = (buf + p).strip()
            if buf:
                out.append(buf)
            buf = ""
        else:
            buf += p
    if buf.strip():
        out.append(buf.strip())
    return out or [text.strip()]


def _read_wav_mono_s16(path: Path) -> tuple[int, list[int]]:
    with wave.open(str(path), "rb") as w:
        assert w.getsampwidth() == 2
        sr = w.getframerate()
        n = w.getnchannels()
        frames = w.readframes(w.getnframes())
    samples = list(struct.unpack("<" + "h" * (len(frames) // 2), frames))
    if n == 2:
        samples = samples[0::2]
    return sr, samples


def _write_wav_mono_s16(path: Path, sr: int, samples: list[int]) -> None:
    clipped = [max(-32767, min(32767, int(s))) for s in samples]
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(struct.pack("<" + "h" * len(clipped), *clipped))


def _apply_fx(samples: list[int], fx: dict) -> list[int]:
    """Простой детерминированный тембр: gain + one-pole bright/warm."""
    gain = 10 ** (float(fx.get("gain_db", 0.0)) / 20.0)
    bright = float(fx.get("bright", 0.0))
    warm = float(fx.get("warm", 0.0))
    out: list[float] = []
    prev = 0.0
    low = 0.0
    for s in samples:
        x = float(s) * gain
        # high-emphasis (bright): x + bright*(x-prev)
        hi = x + bright * (x - prev)
        prev = x
        # low accumulation (warm)
        low = low * (0.97 - 0.05 * warm) + hi * (0.03 + 0.05 * warm)
        y = hi * (1.0 - warm * 0.35) + low * (warm * 0.55)
        out.append(y)
    # soft peak normalize to ~0.9
    peak = max((abs(v) for v in out), default=1.0) or 1.0
    scale = (30000.0 / peak) if peak > 30000 else 1.0
    return [int(v * scale) for v in out]


def synthesize(text: str, speaker: str, out: Path) -> dict:
    bin = shutil.which("espeak-ng") or shutil.which("espeak")
    if not bin:
        raise SystemExit("espeak-ng/espeak не найден")
    reg = _load_registry()
    key = SPEAKER_ALIASES.get(speaker.lower().strip(), "adult")
    cfg = reg["speakers"].get(key) or reg["speakers"]["adult"]
    sr_target = int(reg.get("sample_rate") or 24000)
    fx = cfg.get("fx") or {}
    pause_ms = int(fx.get("pause_ms") or 100)
    phrases = _split_phrases(text)

    chunks: list[int] = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_p = Path(tmp)
        for i, phrase in enumerate(phrases):
            raw = tmp_p / f"p{i}.wav"
            cmd = [
                bin,
                "-v", str(cfg["voice"]),
                "-p", str(cfg["pitch"]),
                "-s", str(cfg["speed"]),
                "-w", str(raw),
                phrase,
            ]
            done = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if done.returncode != 0 or not raw.is_file() or raw.stat().st_size == 0:
                raise SystemExit(f"espeak FAIL: {done.stderr[-400:]}")
            # resample to target via ffmpeg
            norm = tmp_p / f"n{i}.wav"
            conv = subprocess.run(
                ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(raw),
                 "-ac", "1", "-ar", str(sr_target), "-sample_fmt", "s16", str(norm)],
                capture_output=True, text=True, timeout=60,
            )
            if conv.returncode != 0 or not norm.is_file():
                raise SystemExit(f"ffmpeg FAIL: {conv.stderr[-400:]}")
            _, samples = _read_wav_mono_s16(norm)
            chunks.extend(samples)
            if i < len(phrases) - 1:
                chunks.extend([0] * int(sr_target * pause_ms / 1000))

    shaped = _apply_fx(chunks, fx)
    out = out.resolve()
    _write_wav_mono_s16(out, sr_target, shaped)

    meta = {
        "kind": "singular.voice.v1",
        "speaker_input": speaker,
        "speaker_id": key,
        "registry": str(MANIFEST_PATH.relative_to(ROOT.parent)) if False else "tools/voices/manifest.json",
        "engine": cfg.get("engine"),
        "voice": cfg.get("voice"),
        "pitch": cfg.get("pitch"),
        "speed": cfg.get("speed"),
        "fx": fx,
        "phrases": len(phrases),
        "text_sha256": _sha_bytes(text.encode("utf-8")),
        "wav_sha256": _sha_file(out),
        "sample_rate": sr_target,
        "samples": len(shaped),
    }
    side = out.with_suffix(".voice.json")
    side.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--speaker", required=True)
    ap.add_argument("--text", required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    meta = synthesize(a.text, a.speaker, a.out)
    print(
        f"[local_tts] {a.out} speaker={meta['speaker_id']} "
        f"bytes={a.out.stat().st_size} phrases={meta['phrases']}"
    )


if __name__ == "__main__":
    main()
