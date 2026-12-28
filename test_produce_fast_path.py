"""test_only path: no real 4K upscale ffmpeg scale (native copy)."""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path
from unittest import mock

import pytest

pytest.importorskip("numpy")
pytest.importorskip("PIL")
pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="нужен ffmpeg")

ROOT = Path(__file__).parent
_spec = importlib.util.spec_from_file_location(
    "produce_episode", ROOT / "tools/produce_episode.py"
)
pe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pe)
SCENARIO = ROOT / "GENESIS/production/apo-chemu/scripts/examples/tech_30s.txt"


def _config(tmp_path, heroes=("tim", "mira", "beep"), test_only=True):
    for hero in heroes:
        (tmp_path / f"{hero}.png").write_bytes(hero.encode())
    stub = str(ROOT / "tools/stub_providers.py")
    path = tmp_path / "providers.json"
    path.write_text(
        json.dumps(
            {
                "test_only": test_only,
                "heroes": {h: f"{h}.png" for h in heroes},
                "image_cmd": [sys.executable, stub, "image", "{out}"],
                "voice_cmd": [sys.executable, stub, "voice", "{out}"],
            }
        ),
        encoding="utf-8",
    )
    return path


def test_test_only_skips_ffmpeg_upscale_scale(tmp_path):
    """When test_only, produce must not invoke scale=3840 upscale."""
    calls = []
    real_run_ok = pe.engine.run_ok

    def tracking_run_ok(cmd, label=""):
        calls.append((label, list(cmd) if not isinstance(cmd, str) else cmd))
        return real_run_ok(cmd, label)

    with mock.patch.object(pe.engine, "run_ok", side_effect=tracking_run_ok):
        record = pe.produce(SCENARIO, _config(tmp_path, test_only=True), tmp_path / "work")
    assert record["status"] == "TEST_ONLY"
    upscale_calls = [c for c in calls if c[0] == "upscale"]
    assert upscale_calls == [], f"expected no upscale, got {upscale_calls}"
    # native copy still present as _3840 name for engine contract
    pngs = list((tmp_path / "work").rglob("*_3840.png"))
    assert pngs, "engine contract expects _3840 assets even on fast path"
