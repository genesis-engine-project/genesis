"""Пломбы и линт реестра голосов."""
import json
from pathlib import Path

from tools.voices import seal as seal_mod
import importlib.util
from pathlib import Path as P

ROOT = P("tools/voices")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_seal_selftest():
    seal_mod.selftest()


def test_lint_pass():
    lint = _load("voices_lint", ROOT / "lint.py")
    assert lint.main() == 0


def test_manifest_has_identity_seals():
    reg = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    for sid, cfg in reg["speakers"].items():
        tone = cfg["identity_tone"]
        path = ROOT / tone["file"]
        assert path.is_file()
        assert len(tone["sha256"]) == 64
