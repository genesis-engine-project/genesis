"""Сингулярный image-ref кадр из эталонов — без сети и вендоров."""
from pathlib import Path

import pytest

pytest.importorskip("PIL")
from PIL import Image

from tools import singular_offline_art as soa

SHEETS = Path("GENESIS/production/apo-chemu/assets/model-sheets")


def test_compose_writes_rgb_frame(tmp_path):
    tim = SHEETS / "MS_TIM_v1.png"
    mira = SHEETS / "MS_MIRA_v1.png"
    if not tim.is_file() or not mira.is_file():
        pytest.skip("model sheets missing")
    out = tmp_path / "scene.png"
    soa.compose("дети и длинная тень во дворе, солнце низко", [tim, mira], out)
    assert out.is_file() and out.stat().st_size > 10_000
    im = Image.open(out)
    assert im.size == (1344, 768)
    assert im.mode == "RGB"
    side = out.with_suffix(".image_ref.json")
    assert side.is_file()
    text = side.read_text(encoding="utf-8")
    assert "singular.image_ref.v1" in text
    assert "sha256" in text


def test_compose_deterministic(tmp_path):
    tim = SHEETS / "MS_TIM_v1.png"
    if not tim.is_file():
        pytest.skip("model sheet missing")
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    prompt = "один герой у забора"
    soa.compose(prompt, [tim], a, ref_strength=0.85)
    soa.compose(prompt, [tim], b, ref_strength=0.85)
    assert a.read_bytes() == b.read_bytes()


def test_ref_strength_changes_pixels(tmp_path):
    tim = SHEETS / "MS_TIM_v1.png"
    if not tim.is_file():
        pytest.skip("model sheet missing")
    hi, lo = tmp_path / "hi.png", tmp_path / "lo.png"
    soa.compose("герой", [tim], hi, ref_strength=1.0)
    soa.compose("герой", [tim], lo, ref_strength=0.4)
    assert hi.read_bytes() != lo.read_bytes()


def test_missing_ref_fails(tmp_path):
    with pytest.raises(SystemExit):
        soa.compose("x", [tmp_path / "nope.png"], tmp_path / "o.png")
