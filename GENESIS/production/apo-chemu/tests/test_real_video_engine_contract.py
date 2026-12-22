"""Regression tests for fail-fast episode contract validation."""
import importlib.util
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "real_video_engine.py"
SPEC = importlib.util.spec_from_file_location("real_video_engine_contract_test", SCRIPT)
ENGINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ENGINE)
CONTRACT = SCRIPT.parent / "episodes" / "apo-chemu-002.json"


class EpisodeContractPreflightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.valid = json.loads(CONTRACT.read_text(encoding="utf-8"))

    def test_repository_episode_contract_is_valid(self):
        report = ENGINE.validate_contract(self.valid)
        self.assertEqual(report["status"], "READY")
        self.assertGreater(report["shot_count"], 0)

    def test_episode_directory_traversal_is_rejected(self):
        payload = dict(self.valid, episode_dir="../outside")
        with self.assertRaisesRegex(ValueError, "episode_dir"):
            ENGINE.validate_contract(payload)

    def test_unknown_shot_art_is_rejected(self):
        payload = json.loads(json.dumps(self.valid))
        payload["scenes"][0]["shots"][0]["img"] = "../../outside"
        with self.assertRaisesRegex(ValueError, "unknown art"):
            ENGINE.validate_contract(payload)

    def test_shot_outside_episode_is_rejected(self):
        payload = json.loads(json.dumps(self.valid))
        payload["scenes"][0]["shots"][0]["to_s"] = payload["duration_s"] + 10
        with self.assertRaisesRegex(ValueError, "timeline"):
            ENGINE.validate_contract(payload)

    def test_audio_path_traversal_is_rejected(self):
        payload = json.loads(json.dumps(self.valid))
        payload["dubs"][0]["file"] = "../../outside.wav"
        with self.assertRaisesRegex(ValueError, "inside production root"):
            ENGINE.validate_contract(payload)


    def test_audio_symlink_cannot_escape_production_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "production"
            outside = Path(tmp) / "outside.wav"
            (root / "assets" / "audio").mkdir(parents=True)
            outside.write_bytes(b"outside")
            link = root / "assets" / "audio" / "linked.wav"
            try:
                link.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks are unavailable on this platform")
            payload = json.loads(json.dumps(self.valid))
            payload["dubs"][0]["file"] = "assets/audio/linked.wav"
            with patch.object(ENGINE, "APO", root):
                with self.assertRaisesRegex(ValueError, "resolves outside production root"):
                    ENGINE.validate_contract(payload)


if __name__ == "__main__":
    unittest.main()
