"""Сквозной тест: сценарий -> мастер на заглушках."""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

pytest.importorskip("numpy")
pytest.importorskip("PIL")
pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="нужен ffmpeg")

ROOT = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("produce_episode", ROOT / "tools/produce_episode.py")
pe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pe)
SCENARIO = ROOT / "GENESIS/production/apo-chemu/scripts/examples/tech_30s.txt"


def _config(tmp_path, heroes=("tim", "mira", "beep")):
    for hero in heroes:
        (tmp_path / f"{hero}.png").write_bytes(hero.encode())
    stub = str(ROOT / "tools/stub_providers.py")
    path = tmp_path / "providers.json"
    path.write_text(json.dumps({
        "heroes": {h: f"{h}.png" for h in heroes},
        "image_cmd": [sys.executable, stub, "image", "{out}"],
        "voice_cmd": [sys.executable, stub, "voice", "{out}"]}), encoding="utf-8")
    return path


def test_missing_reference_stops_before_generation(tmp_path):
    with pytest.raises(pe.ProductionError, match="beep"):
        pe.produce(SCENARIO, _config(tmp_path, ("tim", "mira")), tmp_path / "work")
    assert not list((tmp_path / "work").rglob("*.wav"))


def test_scenario_to_master_with_provenance(tmp_path):
    before = pe.engine.APO
    record = pe.produce(SCENARIO, _config(tmp_path), tmp_path / "work")
    assert record["status"] == "TEST_ONLY", record["checks"]
    assert Path(record["master"]).is_relative_to(tmp_path)
    assert len(record["files"]) == 7 and set(record["references"]) == {"tim", "mira", "beep"}
    assert pe.engine.APO == before

def test_singular_providers_builds_test_master_with_verified_image_refs(tmp_path):
    """Real local image-ref + local TTS path on the non-release tech fixture only."""
    if not shutil.which("espeak-ng"):
        pytest.skip("espeak-ng not installed")
    if not (ROOT / "GENESIS/production/apo-chemu/assets/model-sheets/MS_TIM_v1.png").is_file():
        pytest.skip("canonical model sheets missing")

    source = ROOT / "tools/examples/providers_singular.json"
    providers = json.loads(source.read_text(encoding="utf-8"))
    providers["test_only"] = True
    providers["heroes"] = {
        hero: str((source.parent / path).resolve())
        for hero, path in providers["heroes"].items()
    }
    config = tmp_path / "providers_singular_test.json"
    config.write_text(json.dumps(providers), encoding="utf-8")

    record = pe.produce(SCENARIO, config, tmp_path / "singular-work")
    assert record["status"] == "TEST_ONLY", record.get("checks")
    assert Path(record["master"]).is_file()
    assert record["master_sha256"]
    provenance = json.loads((tmp_path / "singular-work/provenance.json").read_text(encoding="utf-8"))
    image_records = [x for x in provenance["files"] if x.get("image_ref")]
    assert image_records, "no image output carries verified image-ref provenance"
    sidecars = [x for x in provenance["files"] if x.get("kind") == "image_ref_provenance"]
    assert len(sidecars) == len(image_records)
    for item in image_records:
        assert item["image_ref"]["kind"] == "singular.image_ref.v1"
        assert item["image_ref"]["sha256"]
        assert item["image_ref"]["references"]

