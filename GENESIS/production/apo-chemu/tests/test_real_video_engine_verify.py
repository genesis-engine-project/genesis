#!/usr/bin/env python3
"""Regression tests for fail-closed real-video verification."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

MODULE = Path(__file__).resolve().parents[1] / "scripts" / "real_video_engine.py"
SPEC = importlib.util.spec_from_file_location("real_video_engine_under_test", MODULE)
ENGINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ENGINE)


class ArtifactStabilityEvidenceTests(unittest.TestCase):
    def test_unchanged_master_bytes_can_be_bound_to_qc(self):
        digest = "a" * 64
        result = ENGINE._artifact_stability_check(digest, digest)
        self.assertTrue(result["ok"])

    def test_master_changed_during_qc_fails_closed(self):
        result = ENGINE._artifact_stability_check("a" * 64, "b" * 64)
        self.assertFalse(result["ok"])


class StreamDurationEvidenceTests(unittest.TestCase):
    def test_audio_duration_matching_master_is_pass(self):
        result = ENGINE._stream_duration_check({"duration": "260.04"}, 260.0)
        self.assertEqual(result["status"], "KNOWN")
        self.assertTrue(result["ok"])

    def test_short_audio_track_is_not_accepted(self):
        result = ENGINE._stream_duration_check({"duration": "225.0"}, 260.0)
        self.assertEqual(result["status"], "KNOWN")
        self.assertFalse(result["ok"])

    def test_missing_audio_duration_is_unknown_and_fails_closed(self):
        result = ENGINE._stream_duration_check({"codec_type": "audio"}, 260.0)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertFalse(result["ok"])

    def test_non_finite_audio_duration_is_unknown(self):
        result = ENGINE._stream_duration_check({"duration": "NaN"}, 260.0)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertFalse(result["ok"])


class VerifyFailClosedTests(unittest.TestCase):
    def test_missing_master_is_rejected_before_probe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(ENGINE, "APO", root), patch.object(
                ENGINE, "ffprobe_json", side_effect=AssertionError("must not probe missing input")
            ):
                with self.assertRaisesRegex(RuntimeError, "missing or empty"):
                    ENGINE.stage_verify({"episode_dir": "ep-test", "duration_s": 30,
                                         "master_filename": "master.mp4"}, "master")

    def test_empty_master_is_rejected_before_probe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "assets" / "release" / "ep-test" / "master.mp4"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"")
            with patch.object(ENGINE, "APO", root), patch.object(
                ENGINE, "ffprobe_json", side_effect=AssertionError("must not probe empty input")
            ):
                with self.assertRaisesRegex(RuntimeError, "missing or empty"):
                    ENGINE.stage_verify({"episode_dir": "ep-test", "duration_s": 30,
                                         "master_filename": "master.mp4"}, "master")

    def test_video_stream_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "assets" / "release" / "ep-test" / "master.mp4"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"not empty")
            with patch.object(ENGINE, "APO", root), patch.object(
                ENGINE, "ffprobe_json", return_value={"streams": [{"codec_type": "audio"}],
                                                      "format": {"duration": "30"}}
            ):
                with self.assertRaisesRegex(RuntimeError, "no decodable video stream"):
                    ENGINE.stage_verify({"episode_dir": "ep-test", "duration_s": 30,
                                         "master_filename": "master.mp4"}, "master")


if __name__ == "__main__":
    unittest.main()
