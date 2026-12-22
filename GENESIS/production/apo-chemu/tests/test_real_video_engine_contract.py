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


class ReleaseManifestSerializationTests(unittest.TestCase):
    def test_serialized_manifest_is_strict_json_with_real_newline(self):
        payload = {"schema": "GENESIS-RELEASE-MANIFEST-1.0", "status": "PACKAGED"}
        encoded = ENGINE.serialize_json_document(payload)
        self.assertTrue(encoded.endswith("\n"))
        self.assertFalse(encoded.endswith("\\n"))
        self.assertEqual(json.loads(encoded), payload)


class DialogueDurationContractTests(unittest.TestCase):
    def test_exact_source_duration_is_accepted(self):
        ENGINE._validate_declared_audio_duration("dialogue[0]", 12.0, 12.0)

    def test_small_codec_rounding_difference_is_accepted(self):
        ENGINE._validate_declared_audio_duration("dialogue[0]", 12.0, 12.015)

    def test_long_source_cannot_spill_past_declared_cue(self):
        with self.assertRaisesRegex(ValueError, "duration mismatch exceeds"):
            ENGINE._validate_declared_audio_duration("dialogue[0]", 12.0, 12.10)

    def test_non_finite_source_duration_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "must be finite"):
            ENGINE._validate_declared_audio_duration("dialogue[0]", 12.0, float("nan"))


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

    def test_shot_gap_is_rejected_before_rendering(self):
        payload = json.loads(json.dumps(self.valid))
        payload["scenes"][0]["shots"][1]["from_s"] += 0.5
        with self.assertRaisesRegex(ValueError, "shot timeline"):
            ENGINE.validate_contract(payload)

    def test_shot_overlap_is_rejected_before_rendering(self):
        payload = json.loads(json.dumps(self.valid))
        payload["scenes"][0]["shots"][1]["from_s"] -= 0.5
        with self.assertRaisesRegex(ValueError, "shot timeline"):
            ENGINE.validate_contract(payload)

    def test_shot_timeline_must_end_at_brand_start(self):
        payload = json.loads(json.dumps(self.valid))
        payload["brand_start_s"] -= 1.0
        with self.assertRaisesRegex(ValueError, "brand_start_s"):
            ENGINE.validate_contract(payload)

    def test_scene_bounds_must_match_its_shots(self):
        payload = json.loads(json.dumps(self.valid))
        payload["scenes"][0]["to_s"] -= 1.0
        with self.assertRaisesRegex(ValueError, "bounds do not match"):
            ENGINE.validate_contract(payload)

    def test_art_cache_regenerates_when_prompt_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = json.loads(json.dumps(self.valid))
            cfg["art"] = cfg["art"][:1]
            art_dir = root / "assets" / "video" / cfg["episode_dir"] / "art"
            art_dir.mkdir(parents=True)
            out = art_dir / "s1_a.png"
            big = art_dir / "s1_a_3840.png"
            out.write_bytes(b"old-image")
            big.write_bytes(b"old-upscale")
            cast = " ".join(ENGINE.CHAR_PROMPTS[x] for x in cfg["art"][0]["spec"].get("cast", []))
            old_prompt = "old prompt"
            manifest = {
                "schema": "genesis-art-cache",
                "images": [{"file": out.name, "prompt": old_prompt,
                            "sha256": ENGINE.sha256(out), "upscaled": big.name,
                            "upscaled_sha256": ENGINE.sha256(big)}],
            }
            (art_dir / "art_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            def generate(prompt, destination, *args, **kwargs):
                destination.write_bytes(b"new-image")
            with patch.object(ENGINE, "APO", root), \
                 patch.object(ENGINE, "z_ai_image", side_effect=generate) as generator, \
                 patch.object(ENGINE, "ff"), patch.object(ENGINE, "run_ok"):
                ENGINE.stage_art(cfg)
            generator.assert_called_once()
            updated = json.loads((art_dir / "art_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(updated["images"][0]["status"], "generated")
            self.assertEqual(updated["images"][0]["sha256"], ENGINE.sha256(out))

    def test_art_cache_rebuilds_tampered_upscale_without_regenerating_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = json.loads(json.dumps(self.valid))
            cfg["art"] = cfg["art"][:1]
            art_dir = root / "assets" / "video" / cfg["episode_dir"] / "art"
            art_dir.mkdir(parents=True)
            out = art_dir / "s1_a.png"
            big = art_dir / "s1_a_3840.png"
            out.write_bytes(b"source-image")
            big.write_bytes(b"tampered-upscale")
            cast = " ".join(ENGINE.CHAR_PROMPTS[x] for x in cfg["art"][0]["spec"].get("cast", []))
            prompt = f"{ENGINE.STYLE_PREFIX} {cfg['art'][0]['spec']['composition']} {cast}.{ENGINE.SAFETY_SUFFIX}"
            manifest = {
                "schema": "genesis-art-cache",
                "images": [{"file": out.name, "prompt": prompt,
                            "sha256": ENGINE.sha256(out), "upscaled": big.name,
                            "upscaled_sha256": "0" * 64}],
            }
            (art_dir / "art_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            def fake_ff(*args, **kwargs):
                return Path(args[-1])
            def fake_run_ok(output_path, what):
                output_path.write_bytes(b"rebuilt-upscale")
            with patch.object(ENGINE, "APO", root), \
                 patch.object(ENGINE, "z_ai_image", side_effect=AssertionError("source image is still valid")), \
                 patch.object(ENGINE, "ff", side_effect=fake_ff), \
                 patch.object(ENGINE, "run_ok", side_effect=fake_run_ok):
                ENGINE.stage_art(cfg)
            updated = json.loads((art_dir / "art_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(updated["images"][0]["status"], "cache")
            self.assertEqual(updated["images"][0]["upscaled_sha256"], ENGINE.sha256(big))
            self.assertNotEqual(updated["images"][0]["upscaled_sha256"], "0" * 64)

    def test_art_cache_hit_requires_matching_prompt_and_both_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = json.loads(json.dumps(self.valid))
            cfg["art"] = cfg["art"][:1]
            art_dir = root / "assets" / "video" / cfg["episode_dir"] / "art"
            art_dir.mkdir(parents=True)
            out = art_dir / "s1_a.png"
            big = art_dir / "s1_a_3840.png"
            out.write_bytes(b"cached-image")
            big.write_bytes(b"cached-upscale")
            cast = " ".join(ENGINE.CHAR_PROMPTS[x] for x in cfg["art"][0]["spec"].get("cast", []))
            prompt = f"{ENGINE.STYLE_PREFIX} {cfg['art'][0]['spec']['composition']} {cast}.{ENGINE.SAFETY_SUFFIX}"
            manifest = {
                "schema": "genesis-art-cache",
                "images": [{"file": out.name, "prompt": prompt,
                            "sha256": ENGINE.sha256(out), "upscaled": big.name,
                            "upscaled_sha256": ENGINE.sha256(big)}],
            }
            (art_dir / "art_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            with patch.object(ENGINE, "APO", root), \
                 patch.object(ENGINE, "z_ai_image", side_effect=AssertionError("cache should be reused")), \
                 patch.object(ENGINE, "ff", side_effect=AssertionError("upscale cache should be reused")):
                ENGINE.stage_art(cfg)
            updated = json.loads((art_dir / "art_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(updated["images"][0]["status"], "cache")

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
