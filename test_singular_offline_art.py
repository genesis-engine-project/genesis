"""Сингулярный image-ref + layout-зоны — без сети и вендоров."""
import json
from pathlib import Path

import pytest

pytest.importorskip("PIL")
from PIL import Image

from tools import singular_offline_art as soa

SHEETS = Path("GENESIS/production/apo-chemu/assets/model-sheets")


def test_compose_writes_rgb_and_layout(tmp_path):
    tim = SHEETS / "MS_TIM_v1.png"
    mira = SHEETS / "MS_MIRA_v1.png"
    if not tim.is_file() or not mira.is_file():
        pytest.skip("model sheets missing")
    out = tmp_path / "scene.png"
    soa.compose("дети и длинная тень во дворе, солнце низко", [tim, mira], out)
    assert out.is_file() and out.stat().st_size > 10_000
    im = Image.open(out)
    assert im.size == (1344, 768)
    meta = json.loads(out.with_suffix(".image_ref.json").read_text(encoding="utf-8"))
    assert meta["kind"] == "singular.image_ref.v1"
    assert meta["layout"]["schema"] == "singular.layout.v1"
    assert meta["layout"]["shadow"] is not None
    assert meta["layout"]["sun"] is not None
    assert len(meta["layout"]["heroes"]) == 2


def test_layout_zoom_out_smaller_scale():
    a = soa.build_layout("дети во дворе", 2, seed=1, zoom="out")
    b = soa.build_layout("дети во дворе", 2, seed=1, zoom="in")
    assert a["heroes"][0]["scale"] < b["heroes"][0]["scale"]


def test_compose_deterministic(tmp_path):
    tim = SHEETS / "MS_TIM_v1.png"
    if not tim.is_file():
        pytest.skip("model sheet missing")
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    soa.compose("один герой у забора", [tim], a, ref_strength=0.85)
    soa.compose("один герой у забора", [tim], b, ref_strength=0.85)
    assert a.read_bytes() == b.read_bytes()


def test_missing_ref_fails(tmp_path):
    with pytest.raises(SystemExit):
        soa.compose("x", [tmp_path / "nope.png"], tmp_path / "o.png")


@pytest.mark.parametrize("hero", ["TIM", "MIRA", "BEEP", "PIXEL", "BUBLIK"])
def test_only_one_full_body_pose_enters_the_frame(hero):
    """Регрессия: в кадр попадал весь лист — ракурсы, головы и палитра."""
    with Image.open(SHEETS / f"MS_{hero}_v1.png") as sheet:
        pose, (x0, y0, x1, y1) = soa.isolate_pose(sheet)
        assert x1 <= sheet.width * 0.4          # левая фигура, не весь лист
        assert y1 - y0 > sheet.height * 0.75    # в рост
    assert 0.3 < pose.width / pose.height < 0.8
    # заливка фона не выгрызла фигуру
    alpha = pose.getchannel("A").point(lambda v: 255 if v > 0 else 0)
    assert alpha.histogram()[255] / (pose.width * pose.height) > 0.45


def test_shadow_grows_from_feet_and_is_longer_under_low_sun():
    hero = Image.new("RGBA", (100, 300), (0, 0, 0, 255))
    low = soa.cast_shadow(hero, 800, 300, soa.shadow_ratio("солнце низко"), -1).getbbox()
    noon = soa.cast_shadow(hero, 800, 300, soa.shadow_ratio("полдень"), -1).getbbox()
    feet = 600
    for left, top, right, bottom in (low, noon):
        assert abs(bottom - feet) <= 2 and abs(right - 900) <= 8   # от ног (скос даёт несколько px)
        assert top > 500                                          # лежит на земле
    assert low[0] < noon[0] - 200                                 # тень влево, длиннее


def test_keywords_match_whole_words_only():
    assert soa.build_layout("дети смело идут", 2, seed=1)["chalk"] is False
    assert soa.build_layout("обводят тень мелом", 2, seed=1)["chalk"] is True
    assert soa.shadow_ratio("yellow flowers") == soa.shadow_ratio("")
