"""Слот генератора: запрос несёт всё нужное, негодный результат отклоняется."""
import json

import pytest

pytest.importorskip("PIL")
from PIL import Image

from tools import image_slot as slot


def _png(path, size, color=(10, 20, 30)):
    Image.new("RGB", size, color).save(path)
    return path


def test_request_carries_composition_and_ref_hashes(tmp_path):
    ref = _png(tmp_path / "ref.png", (64, 64))
    req = slot.write_request(tmp_path / "a.png", prompt="p", composition="c",
                             refs={"tim": ref}, zoom="in")
    data = json.loads(req.read_text(encoding="utf-8"))
    assert data["schema"] == slot.PROTOCOL and data["composition"] == "c"
    assert data["refs"][0]["hero"] == "tim" and len(data["refs"][0]["sha256"]) == 64


def test_valid_frame_passes(tmp_path):
    slot.validate_output(_png(tmp_path / "ok.png", (1344, 768)), {})


@pytest.mark.parametrize("size", [(640, 360), (1344, 1344)])
def test_wrong_size_fails(tmp_path, size):
    with pytest.raises(slot.SlotError):
        slot.validate_output(_png(tmp_path / "bad.png", size), {})


def test_garbage_and_echoed_reference_fail(tmp_path):
    junk = tmp_path / "junk.png"
    junk.write_bytes(b"not an image")
    with pytest.raises(slot.SlotError):
        slot.validate_output(junk, {})
    ref = _png(tmp_path / "ref.png", (1344, 768))
    with pytest.raises(slot.SlotError):
        slot.validate_output(ref, {"tim": ref})
