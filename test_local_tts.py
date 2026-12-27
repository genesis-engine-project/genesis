"""Локальный TTS без внешнего сервиса."""
import wave
from pathlib import Path

import pytest

pytest.importorskip("numpy")

import tools.local_tts as local_tts


@pytest.mark.parametrize("speaker", ["tim", "mira", "beep"])
def test_local_tts_writes_mono_24k_pcm16(tmp_path, speaker):
    if not __import__("shutil").which("espeak-ng"):
        pytest.skip("espeak-ng not installed")
    out = tmp_path / f"{speaker}.wav"
    local_tts.synthesize("Проверка голоса.", speaker, out)
    assert out.is_file() and out.stat().st_size > 1000
    with wave.open(str(out), "rb") as w:
        assert w.getnchannels() == 1
        assert w.getframerate() == 24000
        assert w.getsampwidth() == 2
        assert w.getnframes() > 1000
