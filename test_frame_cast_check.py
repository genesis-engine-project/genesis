"""Состав кадра: заявленные герои ровно по разу; лист целиком и чужие отклоняются."""
from pathlib import Path

import pytest

pytest.importorskip("numpy")
pytest.importorskip("PIL")
from PIL import Image

from tools import frame_cast_check as fcc
from tools import singular_offline_art as soa

SHEETS = {h: Path(f"GENESIS/production/apo-chemu/assets/model-sheets/MS_{h.upper()}_v1.png")
          for h in ("tim", "mira", "beep")}


@pytest.fixture(scope="module")
def frame(tmp_path_factory):
    out = tmp_path_factory.mktemp("cast") / "f.png"
    soa.compose("дети во дворе", [SHEETS["tim"], SHEETS["mira"]], out, zoom="in")
    return out


def test_declared_heroes_pass(frame):
    result = fcc.check_cast(frame, SHEETS, ["tim", "mira"])
    assert result["ok"], result["problems"]


@pytest.mark.parametrize("cast", [["tim"], ["tim", "mira", "beep"]])
def test_extra_or_missing_hero_fails(frame, cast):
    assert not fcc.check_cast(frame, SHEETS, cast)["ok"]


def test_whole_model_sheet_in_frame_fails(tmp_path):
    out = tmp_path / "sheet.png"
    canvas = Image.new("RGB", (1344, 768), (120, 170, 120))
    with Image.open(SHEETS["mira"]) as sheet:
        canvas.paste(sheet.convert("RGB").resize((1008, 576)), (60, 150))
    canvas.save(out)
    result = fcc.check_cast(out, SHEETS, ["mira"])
    assert not result["ok"] and result["counts"]["mira"] > 1
