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

def test_image_ref_sidecar_is_verified_fail_closed(tmp_path):
    ref = tmp_path / "model-sheet.png"
    out = tmp_path / "frame.png"
    ref.write_bytes(b"canonical-reference")
    out.write_bytes(b"rendered-frame")
    sidecar = out.with_suffix(".image_ref.json")
    sidecar.write_text(json.dumps({
        "kind": "singular.image_ref.v1",
        "ref_strength": 0.85,
        "refs": [{"path": str(ref), "sha256": pe.engine.sha256(ref)}],
        "placements": [{"ref": str(ref), "xy": [10, 20], "size": [30, 40]}],
        "canvas": [100, 100],
        "out_sha256": pe.engine.sha256(out),
    }), encoding="utf-8")

    verified = pe._validate_image_ref_sidecar(out, [ref])
    assert verified["kind"] == "singular.image_ref.v1"
    assert verified["references"] == {str(ref): pe.engine.sha256(ref)}

    out.write_bytes(b"tampered-frame")
    with pytest.raises(pe.ProductionError, match="байтам кадра"):
        pe._validate_image_ref_sidecar(out, [ref])


def test_image_ref_sidecar_rejects_reference_substitution(tmp_path):
    ref = tmp_path / "model-sheet.png"
    substituted = tmp_path / "substituted.png"
    out = tmp_path / "frame.png"
    ref.write_bytes(b"canonical-reference")
    substituted.write_bytes(b"substituted-reference")
    out.write_bytes(b"rendered-frame")
    out.with_suffix(".image_ref.json").write_text(json.dumps({
        "kind": "singular.image_ref.v1",
        "ref_strength": 0.85,
        "refs": [{"path": str(substituted), "sha256": pe.engine.sha256(substituted)}],
        "placements": [{"ref": str(substituted), "xy": [10, 20], "size": [30, 40]}],
        "canvas": [100, 100],
        "out_sha256": pe.engine.sha256(out),
    }), encoding="utf-8")

    with pytest.raises(pe.ProductionError, match="набор эталонов"):
        pe._validate_image_ref_sidecar(out, [ref])

def test_singular_offline_providers_create_test_master_with_image_ref_provenance(tmp_path):
    """Exercise the actual in-house image renderer + local TTS on tech_30s only."""
    if not shutil.which("espeak-ng"):
        pytest.skip("espeak-ng not installed")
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
    provenance = json.loads((tmp_path / "singular-work/provenance.json").read_text(encoding="utf-8"))
    frames = [item for item in provenance["files"] if item.get("image_ref")]
    sidecars = [item for item in provenance["files"] if item.get("kind") == "image_ref_provenance"]
    assert frames and len(frames) == len(sidecars)
    for frame in frames:
        assert frame["image_ref"]["kind"] == "singular.image_ref.v1"
        assert frame["image_ref"]["sha256"]
        assert frame["image_ref"]["references"]

