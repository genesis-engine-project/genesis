"""Проверка сходства кадра с эталонным модельным листом."""
from pathlib import Path

import pytest

pytest.importorskip("PIL")
pytest.importorskip("numpy")

from PIL import Image, ImageDraw

import importlib.util

ROOT = Path(__file__).resolve().parent
SPEC = ROOT / "GENESIS/production/apo-chemu/scripts/hero_similarity.py"
_spec = importlib.util.spec_from_file_location("hero_similarity", SPEC)
hs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hs)

SHEETS = ROOT / "GENESIS/production/apo-chemu/assets/model-sheets"


def _solid(path: Path, color: tuple[int, int, int], size=(256, 256)) -> None:
    Image.new("RGB", size, color).save(path)


def test_identical_sheet_scores_high(tmp_path):
    sheet = SHEETS / "MS_TIM_v1.png"
    if not sheet.is_file():
        pytest.skip("model sheet missing")
    art = tmp_path / "copy.png"
    art.write_bytes(sheet.read_bytes())
    r = hs.compare_to_sheet(art, sheet)
    assert r["score"] >= 0.85


def test_unrelated_color_scores_lower_than_self(tmp_path):
    sheet = SHEETS / "MS_TIM_v1.png"
    if not sheet.is_file():
        pytest.skip("model sheet missing")
    alien = tmp_path / "alien.png"
    _solid(alien, (255, 0, 0))
    self_r = hs.compare_to_sheet(sheet, sheet)
    alien_r = hs.compare_to_sheet(alien, sheet)
    assert self_r["score"] > alien_r["score"]


def test_check_art_heroes_flags_drift(tmp_path):
    sheet = SHEETS / "MS_MIRA_v1.png"
    if not sheet.is_file():
        pytest.skip("model sheet missing")
    bad = tmp_path / "bad.png"
    _solid(bad, (0, 0, 0))
    result = hs.check_art_heroes(bad, {"mira": sheet}, min_score=0.5)
    assert result["ok"] is False
    assert result["worst"] < 0.5
