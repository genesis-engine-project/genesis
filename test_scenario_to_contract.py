"""Тесты переводчика сценария в контракт эпизода."""
from pathlib import Path
import shutil
import wave

import pytest

pytest.importorskip("numpy")
pytest.importorskip("PIL")

import importlib.util

SCRIPTS = Path(__file__).parent / "GENESIS/production/apo-chemu/scripts"
_spec = importlib.util.spec_from_file_location("scenario_to_contract", SCRIPTS / "scenario_to_contract.py")
s2c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s2c)

HEAD = "ЭПИЗОД: 999\nСЦЕНА: a\n"


def test_example_passes_engine_validation(tmp_path):
    cfg, missing = s2c.build((SCRIPTS / "examples/tech_30s.txt").read_text(encoding="utf-8"), tmp_path)
    assert [s["n"] for s in cfg["scenes"]] == [1, 2]
    assert len(cfg["art"]) == 3 and len(missing) == 4
    assert cfg["duration_s"] == cfg["brand_start_s"] + s2c.BRAND_S
    for a, b in zip(cfg["dubs"], cfg["dubs"][1:]):
        assert a["at_s"] + a["dur_s"] <= b["at_s"]


def test_real_wav_length_is_used(tmp_path):
    path = tmp_path / "assets/audio/ep999/v01_s1_tim.wav"
    path.parent.mkdir(parents=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(1000)
        w.writeframes(b"\0\0" * 4500)
    cfg, missing = s2c.build(HEAD + "КАДР: x\nТИМ: да\n", tmp_path)
    assert cfg["dubs"][0]["dur_s"] == 4.5 and not missing
    assert cfg["brand_start_s"] == pytest.approx(s2c.LEAD + 4.5 + s2c.TAIL)


@pytest.mark.parametrize("text", [
    "СЦЕНА: a\nКАДР: x\n",
    "ЭПИЗОД: 999\nКАДР: x\n",
    HEAD,
    HEAD + "КАДР: x | герои: Шрек\n",
    HEAD + "КАДР: x\nКТОТО: привет\n",
    HEAD + "КАДР: x | сек: abc\n",
    HEAD + "КАДР: x | сек: 1\nТИМ: очень длинная реплика, которая не поместится\n",
    HEAD + "КАДР: x | сек: -3\n",
])
def test_bad_scenario_is_rejected(text, tmp_path):
    with pytest.raises(ValueError):
        s2c.build(text, tmp_path)


def test_planned_silence_is_skipped_and_unplanned_is_reported():
    check = s2c.engine.unplanned_silence
    assert check([[0, 12]], [[0, 12]], 5) == []
    assert check([[0, 12]], [], 5) == [[0, 12]]
    assert check([[0, 20]], [[8, 12]], 5) == [[0, 8], [12, 20]]
    assert check([[0, 4]], [], 5) == []


def test_quiet_directive_and_brand_card_are_planned(tmp_path):
    cfg, _ = s2c.build(HEAD + "КАДР: x | сек: 8\nТИШИНА: да\n", tmp_path)
    assert cfg["silence_check"]["planned"] == [[0.0, 8.0], [8.0, 13.0]]


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="нужен ffmpeg")
def test_detect_silences_on_real_file(tmp_path):
    path = tmp_path / "a.wav"
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(8000)
        w.writeframes(b"\xff\x3f\x01\xc0" * 4000 + b"\0\0" * 48000)
    found = s2c.engine.detect_silences(path, 7.0, 5.0)
    assert len(found) == 1 and found[0][0] == pytest.approx(1.0, abs=0.1)


def test_model_sheets_injected(tmp_path):
    cfg, missing = s2c.build(HEAD + "КАДР: двор | герои: Тим, Мира\nТИМ: привет\n", tmp_path)
    sheets = cfg["art"][0]["spec"]["model_sheets"]
    assert sheets["tim"].endswith("MS_TIM_v1.png")
    assert sheets["mira"].endswith("MS_MIRA_v1.png")
    assert set(sheets) == {"tim", "mira"}
