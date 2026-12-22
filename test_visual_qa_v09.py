#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import tempfile
import unittest
from pathlib import Path

from visual_qa_v09 import parse_ppm, extract_frames


class VisualQAHardeningTests(unittest.TestCase):
    def _ppm(self, header):
        return header + bytes((255, 0, 0))

    def test_parse_binary_ppm_with_lf_and_crlf_separator(self):
        with tempfile.TemporaryDirectory() as tmp:
            for index, separator in enumerate((b"\\n", b"\\r\\n")):
                path = Path(tmp) / f"frame-{index}.ppm"
                path.write_bytes(self._ppm(b"P6\\n1 1\\n255" + separator))
                width, height, pixels = parse_ppm(path)
                self.assertEqual((width, height), (1, 1))
                self.assertEqual(pixels, bytes((255, 0, 0)))

    def test_rejects_truncated_and_trailing_pixel_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            for index, payload in enumerate((b"\\x00\\x01", b"\\x00\\x01\\x02\\x03")):
                path = Path(tmp) / f"bad-{index}.ppm"
                path.write_bytes(b"P6\\n1 1\\n255\\n" + payload)
                with self.assertRaises(ValueError):
                    parse_ppm(path)

    def test_rejects_unbounded_frame_geometry_before_pixel_processing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "huge.ppm"
            path.write_bytes(b"P6\\n5000 5000\\n255\\n")
            with self.assertRaisesRegex(ValueError, "pixel limit"):
                parse_ppm(path)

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
