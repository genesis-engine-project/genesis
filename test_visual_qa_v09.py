#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import hashlib
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from visual_qa_v09 import parse_ppm, extract_frames


class VisualQAHardeningTests(unittest.TestCase):
    def _ppm(self, header):
        return header + bytes((255, 0, 0))

    def test_parse_binary_ppm_with_lf_and_crlf_separator(self):
        with tempfile.TemporaryDirectory() as tmp:
            for index, separator in enumerate((b"\n", b"\r\n")):
                path = Path(tmp) / f"frame-{index}.ppm"
                path.write_bytes(self._ppm(b"P6\n1 1\n255" + separator))
                width, height, pixels = parse_ppm(path)
                self.assertEqual((width, height), (1, 1))
                self.assertEqual(pixels, bytes((255, 0, 0)))

    def test_rejects_truncated_and_trailing_pixel_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            for index, payload in enumerate((b"\x00\x01", b"\x00\x01\x02\x03")):
                path = Path(tmp) / f"bad-{index}.ppm"
                path.write_bytes(b"P6\n1 1\n255\n" + payload)
                with self.assertRaises(ValueError):
                    parse_ppm(path)

    def test_rejects_unbounded_frame_geometry_before_pixel_processing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "huge.ppm"
            path.write_bytes(b"P6\n5000 5000\n255\n")
            with self.assertRaisesRegex(ValueError, "pixel limit"):
                parse_ppm(path)


    def test_hash_and_decode_share_one_snapshot_if_source_changes_mid_qa(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "master.mp4"
            original = b"original-master-bytes"
            source.write_bytes(original)

            def mutate_source(snapshot, **kwargs):
                self.assertNotEqual(Path(snapshot), source)
                self.assertEqual(Path(snapshot).read_bytes(), original)
                source.write_bytes(b"replaced-after-snapshot")
                return {"status": "PASS", "duration_seconds": 1.0, "failures": []}

            def inspect_frames(snapshot, out_dir, **kwargs):
                self.assertEqual(Path(snapshot).read_bytes(), original)
                return [], ""

            with patch("visual_qa_v09.verify_media", side_effect=mutate_source), \
                 patch("visual_qa_v09.extract_frames", side_effect=inspect_frames):
                from visual_qa_v09 import verify_visual
                report = verify_visual(source)

            self.assertEqual(report["artifact_sha256"], hashlib.sha256(original).hexdigest())
            self.assertEqual(source.read_bytes(), b"replaced-after-snapshot")

    def test_rejects_invalid_sampling_parameters_before_spawning_ffmpeg(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for fps in (0, -1, float("nan"), float("inf"), True):
                with self.subTest(fps=fps):
                    with self.assertRaises(ValueError):
                        extract_frames(root / "unused.mp4", root / "frames",
                                       sample_fps=fps)
            for count in (0, -1, True, 1.5):
                with self.subTest(count=count):
                    with self.assertRaises(ValueError):
                        extract_frames(root / "unused.mp4", root / "frames",
                                       max_frames=count)




!/usr/bin/env python3
# -*- coding: utf-8 -*-
import hashlib
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from visual_qa_v09 import parse_ppm, extract_frames


class VisualQAHardeningTests(unittest.TestCase):
    def _ppm(self, header):
        return header + bytes((255, 0, 0))

    def test_parse_binary_ppm_with_lf_and_crlf_separator(self):
        with tempfile.TemporaryDirectory() as tmp:
            for index, separator in enumerate((b"\n", b"\r\n")):
                path = Path(tmp) / f"frame-{index}.ppm"
                path.write_bytes(self._ppm(b"P6\n1 1\n255" + separator))
                width, height, pixels = parse_ppm(path)
                self.assertEqual((width, height), (1, 1))
                self.assertEqual(pixels, bytes((255, 0, 0)))

    def test_rejects_truncated_and_trailing_pixel_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            for index, payload in enumerate((b"\x00\x01", b"\x00\x01\x02\x03")):
                path = Path(tmp) / f"bad-{index}.ppm"
                path.write_bytes(b"P6\n1 1\n255\n" + payload)
                with self.assertRaises(ValueError):
                    parse_ppm(path)

    def test_rejects_unbounded_frame_geometry_before_pixel_processing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "huge.ppm"
            path.write_bytes(b"P6\n5000 5000\n255\n")
            with self.assertRaisesRegex(ValueError, "pixel limit"):
                parse_ppm(path)


    def test_hash_and_decode_share_one_snapshot_if_source_changes_mid_qa(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "master.mp4"
            original = b"original-master-bytes"
            source.write_bytes(original)

            def mutate_source(snapshot, **kwargs):
                self.assertNotEqual(Path(snapshot), source)
                self.assertEqual(Path(snapshot).read_bytes(), original)
                source.write_bytes(b"replaced-after-snapshot")
                return {"status": "PASS", "duration_seconds": 1.0, "failures": []}

            def inspect_frames(snapshot, out_dir, **kwargs):
                self.assertEqual(Path(snapshot).read_bytes(), original)
                return [], ""

            with patch("visual_qa_v09.verify_media", side_effect=mutate_source), \
                 patch("visual_qa_v09.extract_frames", side_effect=inspect_frames):
                from visual_qa_v09 import verify_visual
                report = verify_visual(source)

            self.assertEqual(report["artifact_sha256"], hashlib.sha256(original).hexdigest())
            self.assertEqual(source.read_bytes(), b"replaced-after-snapshot")

    def test_rejects_invalid_sampling_parameters_before_spawning_ffmpeg(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for fps in (0, -1, float("nan"), float("inf"), True):
                with self.subTest(fps=fps):
                    with self.assertRaises(ValueError):
                        extract_frames(root / "unused.mp4", root / "frames",
                                       sample_fps=fps)
            for count in (0, -1, True, 1.5):
                with self.subTest(count=count):
                    with self.assertRaises(ValueError):
                        extract_frames(root / "unused.mp4", root / "frames",
                                       max_frames=count)


if __name__ == "__main__":
    unittest.main()


class VisualQaCliExitContractTests(unittest.TestCase):
    def test_pass_verdict_returns_zero(self):
        from visual_qa_v09 import main
        with patch("visual_qa_v09.verify_visual", return_value={"status": "PASS"}):
            with patch("builtins.print"):
                self.assertEqual(main(["input.mp4"]), 0)

    def test_fail_verdict_returns_nonzero(self):
        from visual_qa_v09 import main
        with patch("visual_qa_v09.verify_visual", return_value={"status": "FAIL"}):
            with patch("builtins.print"):
                self.assertEqual(main(["input.mp4"]), 1)

    def test_unknown_verdict_returns_nonzero(self):
        from visual_qa_v09 import main
        with patch("visual_qa_v09.verify_visual", return_value={"status": "UNKNOWN"}):
            with patch("builtins.print"):
                self.assertEqual(main(["input.mp4"]), 1)

    def test_bad_arguments_return_usage_error(self):
        from visual_qa_v09 import main
        with patch("sys.stderr"), patch("builtins.print"):
            self.assertEqual(main([]), 2)
