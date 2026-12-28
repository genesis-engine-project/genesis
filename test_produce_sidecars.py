"""Sidecar пломбы voice/image_ref в helpers produce_episode."""
import json
from pathlib import Path

from tools import produce_episode as pe


def test_voice_sidecar_roundtrip(tmp_path):
    wav = tmp_path / "a.wav"
    wav.write_bytes(b"x" * 100)
    side = wav.with_suffix(".voice.json")
    side.write_text(json.dumps({
        "kind": "singular.voice.v1",
        "speaker_id": "tim",
        "wav_sha256": "abc",
        "text_sha256": "def",
        "phrases": 2,
        "engine": "espeak",
    }), encoding="utf-8")
    meta = pe._voice_sidecar(wav)
    assert meta["speaker_id"] == "tim"
    assert pe._voice_sidecar(tmp_path / "no.wav") is None


def test_image_ref_sidecar_roundtrip(tmp_path):
    png = tmp_path / "s.png"
    png.write_bytes(b"y" * 50)
    side = png.with_suffix(".image_ref.json")
    side.write_text(json.dumps({
        "kind": "singular.image_ref.v1",
        "layout": {"schema": "singular.layout.v1"},
        "out_sha256": "zzz",
    }), encoding="utf-8")
    meta = pe._image_ref_sidecar(png)
    assert meta["kind"] == "singular.image_ref.v1"
