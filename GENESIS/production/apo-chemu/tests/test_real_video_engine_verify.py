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
