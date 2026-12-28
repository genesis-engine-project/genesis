"""Локальный TTS: реестр + пломба + FX (без вендоров)."""
import json
import shutil
from pathlib import Path

import pytest

from tools import local_tts as tts

pytestmark = pytest.mark.skipif(
    not (shutil.which("espeak-ng") or shutil.which("espeak")),
    reason="espeak not installed",
)


def test_registry_loads():
    reg = tts._load_registry()
    assert reg["schema"] == "genesis.voice_registry.v1"
    assert "tim" in reg["speakers"]
    assert "mira" in reg["speakers"]


def test_synthesize_writes_wav_and_seal(tmp_path):
    out = tmp_path / "tim.wav"
    meta = tts.synthesize("Смотри, тень длиннее. Проверим!", "ТИМ", out)
    assert out.is_file() and out.stat().st_size > 1000
    side = out.with_suffix(".voice.json")
    assert side.is_file()
    data = json.loads(side.read_text(encoding="utf-8"))
    assert data["kind"] == "singular.voice.v1"
    assert data["speaker_id"] == "tim"
    assert data["wav_sha256"] == meta["wav_sha256"]
    assert data["phrases"] >= 2


def test_speakers_differ(tmp_path):
    a = tmp_path / "a.wav"
    b = tmp_path / "b.wav"
    tts.synthesize("Одна и та же фраза для сравнения тембра", "ТИМ", a)
    tts.synthesize("Одна и та же фраза для сравнения тембра", "МИРА", b)
    assert a.read_bytes() != b.read_bytes()
