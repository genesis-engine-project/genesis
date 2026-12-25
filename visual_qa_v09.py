#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.9 — independent visual QA witness (pixel-statistical).

Structural QA (ffprobe) proves the container is well-formed. It cannot see
whether the picture is alive. This module adds a separate, independent
visual verdict that re-reads the final artifact bytes and computes evidence
from actual pixels:

- frames are extracted with ffmpeg into PPM (P6) files and parsed with the
  Python standard library only — no image libraries are required;
- per-frame luminance and contrast reject black or flat/blank masters;
- inter-frame difference rejects frozen pictures with no motion;
- the report is bound to the artifact by recomputing its SHA-256 from the
  very bytes that were analysed.

The verdict is pixel-statistical evidence, not an aesthetic or editorial
acceptance: a technically alive picture can still be artistically wrong.
Verdicts: PASS / FAIL. stdlib only (ffmpeg/ffprobe are external commands).
"""
from __future__ import annotations

import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from media_adapters_v07 import (
    BINARY_SCHEMA,
    BinaryArtifactStore,
    sha256_file,
    verify_media,
)

VISUAL_QA_SCHEMA = "GENESIS-VISUAL-QA-1"

# Minimal liveliness thresholds in 8-bit luminance units.
BLACK_FRAME_MEAN = 2.0        # mean luminance below this = black frame
FLAT_FRAME_STDDEV = 1.0       # contrast below this = flat/blank frame
MOTION_MIN_MAX_DIFF = 1.0     # max inter-frame diff below this = frozen picture
MOTION_MIN_MEAN_DIFF = 0.05   # mean inter-frame diff below this = frozen picture
MAX_PPM_BYTES = 128 * 1024 * 1024
MAX_PPM_PIXELS = 16_777_216


def parse_ppm(path: str | Path) -> tuple[int, int, bytes]:
    """Parse a binary PPM (P6) file; returns (width, height, rgb_bytes)."""
    source = Path(path)
    if source.stat().st_size > MAX_PPM_BYTES:
        raise ValueError("PPM exceeds the configured byte limit")
    data = source.read_bytes()
    if not data.startswith(b"P6"):
        raise ValueError("unsupported PPM: magic header must be P6")
    pos = 2
    fields: list[int] = []
    while len(fields) < 3:
        # skip whitespace and '#' comments between header tokens
        while pos < len(data) and data[pos:pos + 1].isspace():
            pos += 1
        if pos < len(data) and data[pos:pos + 1] == b"#":
            while pos < len(data) and data[pos:pos + 1] != b"\n":
                pos += 1
            continue
        start = pos
        while pos < len(data) and not data[pos:pos + 1].isspace():
            pos += 1
        token = data[start:pos]
        if not token:
            raise ValueError("truncated PPM header")
        fields.append(int(token))
    width, height, maxval = fields
    if width <= 0 or height <= 0 or not (0 < maxval < 256):
        raise ValueError("unsupported PPM geometry or maxval")
    if width * height > MAX_PPM_PIXELS:
        raise ValueError("PPM exceeds the configured pixel limit")
    # Consume the mandatory separator, treating CRLF as one line ending.
    if pos >= len(data) or not data[pos:pos + 1].isspace():
        raise ValueError("PPM maxval must be followed by whitespace")
    separator = data[pos:pos + 2]
    pos += 2 if separator == b"\r\n" else 1
    expected = width * height * 3
    pixels = data[pos:]
    if len(pixels) != expected:
        raise ValueError("PPM pixel payload length does not match its geometry")
    return width, height, pixels


def frame_metrics(pixels: bytes) -> dict:
    """Luminance statistics of one RGB frame (8-bit scale)."""
    n = len(pixels) // 3
    if n == 0 or len(pixels) % 3:
        raise ValueError("empty or malformed RGB frame")
    # Streaming moments avoid allocating one Python float per pixel; 4K
    # frames remain bounded by the raw RGB buffer rather than list overhead.
    total = total_sq = 0.0
    minimum, maximum = float("inf"), float("-inf")
    for i in range(0, len(pixels), 3):
        r, g, b = pixels[i], pixels[i + 1], pixels[i + 2]
        value = 0.2126 * r + 0.7152 * g + 0.0722 * b
        total += value
        total_sq += value * value
        minimum, maximum = min(minimum, value), max(maximum, value)
    mean = total / n
    variance = max(0.0, total_sq / n - mean * mean)
    return {
        "mean_luma": round(mean, 3),
        "stddev_luma": round(math.sqrt(variance), 3),
        "min_luma": round(minimum, 3),
        "max_luma": round(maximum, 3),
    }


def extract_frames(path: str | Path, out_dir: str | Path, *,
                   ffmpeg: str = "ffmpeg", sample_fps: float = 4.0,
                   max_frames: int = 64) -> tuple[list[Path], str]:
    """Decode sampled frames into PPM files; return (frames, stderr tail)."""
    if (not isinstance(sample_fps, (int, float)) or isinstance(sample_fps, bool)
            or not math.isfinite(sample_fps) or sample_fps <= 0):
        raise ValueError("sample_fps must be finite and positive")
    if not isinstance(max_frames, int) or isinstance(max_frames, bool) or max_frames <= 0:
        raise ValueError("max_frames must be a positive integer")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pattern = out_dir / "f%05d.ppm"
    proc = subprocess.run(
        [ffmpeg, "-y", "-v", "error", "-i", str(path),
         "-vf", f"fps={sample_fps}", "-frames:v", str(max_frames),
         "-pix_fmt", "rgb24", str(pattern)],
        capture_output=True, text=True, timeout=120, check=False,
    )
    stderr_tail = proc.stderr[-1000:]
    frames = sorted(out_dir.glob("f*.ppm"))
    if proc.returncode != 0 or not frames:
        raise RuntimeError(f"ffmpeg frame extraction failed: {stderr_tail}")
    return frames, stderr_tail


def verify_visual(path: str | Path, *, ffprobe: str = "ffprobe",
                  ffmpeg: str = "ffmpeg", sample_fps: float = 4.0,
                  max_frames: int = 64, min_duration: float = 0.1) -> dict:
    """Independent pixel-statistical verdict on a rendered media file."""
    if (not isinstance(min_duration, (int, float)) or isinstance(min_duration, bool)
            or not math.isfinite(min_duration) or min_duration < 0):
        raise ValueError("min_duration must be finite and non-negative")
    if (not isinstance(sample_fps, (int, float)) or isinstance(sample_fps, bool)
            or not math.isfinite(sample_fps) or sample_fps <= 0):
        raise ValueError("sample_fps must be finite and positive")
    if not isinstance(max_frames, int) or isinstance(max_frames, bool) or max_frames <= 0:
        raise ValueError("max_frames must be a positive integer")
    media = Path(path)
    if not media.is_file() or media.stat().st_size == 0:
        raise ValueError("media file is missing or empty")
    # Hash and inspect the same private snapshot. This closes the TOCTOU gap
    # where a mutable source path could change between hashing and decoding.
    with tempfile.TemporaryDirectory(prefix="genesis-visual-snapshot-") as snapshot_dir:
        snapshot = Path(snapshot_dir) / "artifact.media"
        shutil.copyfile(media, snapshot)
        artifact_sha256 = sha256_file(snapshot)
        failures: list[str] = []
    
        try:
            structural = verify_media(snapshot, ffprobe=ffprobe, require_video=True,
                                      require_audio=False, min_duration=min_duration)
        except Exception as exc:  # noqa: BLE001 - structural errors are verdicts too
            structural = {
                "status": "FAIL", "duration_seconds": 0.0,
                "failures": [f"ffprobe error: {exc}"],
            }
        if structural["status"] != "PASS":
            failures.extend(f"structural: {item}" for item in structural["failures"])
    
        metrics: list[dict] = []
        extraction_error = None
        verdict_metrics: dict = {
            "frames_sampled": 0,
            "first": None,
            "last": None,
        }
        try:
            with tempfile.TemporaryDirectory(prefix="genesis-visual-qa-") as tmp:
                frames, _ = extract_frames(
                    snapshot, tmp, ffmpeg=ffmpeg, sample_fps=sample_fps,
                    max_frames=max_frames,
                )
                sizes = set()
                previous_pixels = None
                pixel_diffs = []
                for frame in frames:
                    width, height, pixels = parse_ppm(frame)
                    sizes.add((width, height))
                    entry = frame_metrics(pixels)
                    entry["width"], entry["height"] = width, height
                    metrics.append(entry)
                    if previous_pixels is not None and len(pixels) == len(previous_pixels):
                        delta = sum(
                            abs(pixels[i] - previous_pixels[i])
                            for i in range(0, len(pixels))
                        ) / (len(pixels) // 3)
                        pixel_diffs.append(delta)
                    previous_pixels = pixels
                if len(sizes) > 1:
                    failures.append(f"frame_size_changed: {sorted(sizes)}")
                if pixel_diffs:
                    max_diff = max(pixel_diffs)
                    mean_diff = sum(pixel_diffs) / len(pixel_diffs)
                    verdict_metrics["motion_max_pixel_diff"] = round(max_diff, 3)
                    verdict_metrics["motion_mean_pixel_diff"] = round(mean_diff, 4)
                    if (max_diff < MOTION_MIN_MAX_DIFF
                            and mean_diff < MOTION_MIN_MEAN_DIFF):
                        failures.append("no_motion_detected")
                else:
                    failures.append("insufficient_frames_for_motion_check")
        except Exception as exc:  # noqa: BLE001 - verdict must record any cause
            extraction_error = f"{type(exc).__name__}: {exc}"
            failures.append(f"frame_extraction_failed: {extraction_error}")
    
        verdict_metrics.update({
            "frames_sampled": len(metrics),
            "first": metrics[0] if metrics else None,
            "last": metrics[-1] if metrics else None,
        })
        if metrics:
            means = [m["mean_luma"] for m in metrics]
            stddevs = [m["stddev_luma"] for m in metrics]
            verdict_metrics["mean_luma_min"] = min(means)
            verdict_metrics["mean_luma_max"] = max(means)
            verdict_metrics["contrast_min"] = min(stddevs)
            verdict_metrics["contrast_max"] = max(stddevs)
            if all(mean < BLACK_FRAME_MEAN for mean in means):
                failures.append("all_black_frames")
            if all(std < FLAT_FRAME_STDDEV for std in stddevs):
                failures.append("all_flat_blank_frames")
            if len(metrics) >= 2:
                verdict_metrics["motion_evidence"] = "pixel_diff_between_consecutive_frames"
            else:
                verdict_metrics["motion_evidence"] = "single_frame_extracted"
    
        return {
            "schema": VISUAL_QA_SCHEMA,
            "status": "PASS" if not failures else "FAIL",
            "artifact_sha256": artifact_sha256,
            "size_bytes": snapshot.stat().st_size,
            "duration_seconds": structural["duration_seconds"],
            "failures": failures,
            "metrics": verdict_metrics,
            "evidence": "ffprobe+ffmpeg-ppm-pixels",
            "extraction_error": extraction_error,
        }


class VisualMediaQAWorker:
    """Separate runtime capability: independent visual verdict on stored media."""

    def __init__(self, store: BinaryArtifactStore, *, ffprobe: str = "ffprobe",
                 ffmpeg: str = "ffmpeg", sample_fps: float = 4.0,
                 max_frames: int = 64, min_duration: float = 0.1):
        self.store = store
        self.ffprobe = ffprobe
        self.ffmpeg = ffmpeg
        self.sample_fps = sample_fps
        self.max_frames = max_frames
        self.min_duration = min_duration

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("visual QA input must be an object")
        candidates = [
            (name, value) for name, value in inputs.items()
            if isinstance(value, dict) and value.get("schema") == BINARY_SCHEMA
        ]
        if len(candidates) != 1:
            raise ValueError("visual QA requires exactly one binary artifact descriptor")
        name, descriptor = candidates[0]
        path = self.store.resolve(descriptor)
        report = verify_visual(
            path, ffprobe=self.ffprobe, ffmpeg=self.ffmpeg,
            sample_fps=self.sample_fps, max_frames=self.max_frames,
            min_duration=self.min_duration,
        )
        if report["artifact_sha256"] != descriptor.get("sha256"):
            report["status"] = "FAIL"
            report["failures"].append("artifact_sha256_mismatch")
        report["artifact_id"] = descriptor["artifact_id"]
        report["artifact_type"] = descriptor.get("artifact_type")
        return {"visual_qa": report}


#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.9 — independent visual QA witness (pixel-statistical).

Structural QA (ffprobe) proves the container is well-formed. It cannot see
whether the picture is alive. This module adds a separate, independent
visual verdict that re-reads the final artifact bytes and computes evidence
from actual pixels:

- frames are extracted with ffmpeg into PPM (P6) files and parsed with the
  Python standard library only — no image libraries are required;
- per-frame luminance and contrast reject black or flat/blank masters;
- inter-frame difference rejects frozen pictures with no motion;
- the report is bound to the artifact by recomputing its SHA-256 from the
  very bytes that were analysed.

The verdict is pixel-statistical evidence, not an aesthetic or editorial
acceptance: a technically alive picture can still be artistically wrong.
Verdicts: PASS / FAIL. stdlib only (ffmpeg/ffprobe are external commands).
"""
from __future__ import annotations

import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from media_adapters_v07 import (
    BINARY_SCHEMA,
    BinaryArtifactStore,
    sha256_file,
    verify_media,
)

VISUAL_QA_SCHEMA = "GENESIS-VISUAL-QA-1"

# Minimal liveliness thresholds in 8-bit luminance units.
BLACK_FRAME_MEAN = 2.0        # mean luminance below this = black frame
FLAT_FRAME_STDDEV = 1.0       # contrast below this = flat/blank frame
MOTION_MIN_MAX_DIFF = 1.0     # max inter-frame diff below this = frozen picture
MOTION_MIN_MEAN_DIFF = 0.05   # mean inter-frame diff below this = frozen picture
MAX_PPM_BYTES = 128 * 1024 * 1024
MAX_PPM_PIXELS = 16_777_216


def parse_ppm(path: str | Path) -> tuple[int, int, bytes]:
    """Parse a binary PPM (P6) file; returns (width, height, rgb_bytes)."""
    source = Path(path)
    if source.stat().st_size > MAX_PPM_BYTES:
        raise ValueError("PPM exceeds the configured byte limit")
    data = source.read_bytes()
    if not data.startswith(b"P6"):
        raise ValueError("unsupported PPM: magic header must be P6")
    pos = 2
    fields: list[int] = []
    while len(fields) < 3:
        # skip whitespace and '#' comments between header tokens
        while pos < len(data) and data[pos:pos + 1].isspace():
            pos += 1
        if pos < len(data) and data[pos:pos + 1] == b"#":
            while pos < len(data) and data[pos:pos + 1] != b"\n":
                pos += 1
            continue
        start = pos
        while pos < len(data) and not data[pos:pos + 1].isspace():
            pos += 1
        token = data[start:pos]
        if not token:
            raise ValueError("truncated PPM header")
        fields.append(int(token))
    width, height, maxval = fields
    if width <= 0 or height <= 0 or not (0 < maxval < 256):
        raise ValueError("unsupported PPM geometry or maxval")
    if width * height > MAX_PPM_PIXELS:
        raise ValueError("PPM exceeds the configured pixel limit")
    # Consume the mandatory separator, treating CRLF as one line ending.
    if pos >= len(data) or not data[pos:pos + 1].isspace():
        raise ValueError("PPM maxval must be followed by whitespace")
    separator = data[pos:pos + 2]
    pos += 2 if separator == b"\r\n" else 1
    expected = width * height * 3
    pixels = data[pos:]
    if len(pixels) != expected:
        raise ValueError("PPM pixel payload length does not match its geometry")
    return width, height, pixels


def frame_metrics(pixels: bytes) -> dict:
    """Luminance statistics of one RGB frame (8-bit scale)."""
    n = len(pixels) // 3
    if n == 0 or len(pixels) % 3:
        raise ValueError("empty or malformed RGB frame")
    # Streaming moments avoid allocating one Python float per pixel; 4K
    # frames remain bounded by the raw RGB buffer rather than list overhead.
    total = total_sq = 0.0
    minimum, maximum = float("inf"), float("-inf")
    for i in range(0, len(pixels), 3):
        r, g, b = pixels[i], pixels[i + 1], pixels[i + 2]
        value = 0.2126 * r + 0.7152 * g + 0.0722 * b
        total += value
        total_sq += value * value
        minimum, maximum = min(minimum, value), max(maximum, value)
    mean = total / n
    variance = max(0.0, total_sq / n - mean * mean)
    return {
        "mean_luma": round(mean, 3),
        "stddev_luma": round(math.sqrt(variance), 3),
        "min_luma": round(minimum, 3),
        "max_luma": round(maximum, 3),
    }


def extract_frames(path: str | Path, out_dir: str | Path, *,
                   ffmpeg: str = "ffmpeg", sample_fps: float = 4.0,
                   max_frames: int = 64) -> tuple[list[Path], str]:
    """Decode sampled frames into PPM files; return (frames, stderr tail)."""
    if (not isinstance(sample_fps, (int, float)) or isinstance(sample_fps, bool)
            or not math.isfinite(sample_fps) or sample_fps <= 0):
        raise ValueError("sample_fps must be finite and positive")
    if not isinstance(max_frames, int) or isinstance(max_frames, bool) or max_frames <= 0:
        raise ValueError("max_frames must be a positive integer")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pattern = out_dir / "f%05d.ppm"
    proc = subprocess.run(
        [ffmpeg, "-y", "-v", "error", "-i", str(path),
         "-vf", f"fps={sample_fps}", "-frames:v", str(max_frames),
         "-pix_fmt", "rgb24", str(pattern)],
        capture_output=True, text=True, timeout=120, check=False,
    )
    stderr_tail = proc.stderr[-1000:]
    frames = sorted(out_dir.glob("f*.ppm"))
    if proc.returncode != 0 or not frames:
        raise RuntimeError(f"ffmpeg frame extraction failed: {stderr_tail}")
    return frames, stderr_tail


def verify_visual(path: str | Path, *, ffprobe: str = "ffprobe",
                  ffmpeg: str = "ffmpeg", sample_fps: float = 4.0,
                  max_frames: int = 64, min_duration: float = 0.1) -> dict:
    """Independent pixel-statistical verdict on a rendered media file."""
    if (not isinstance(min_duration, (int, float)) or isinstance(min_duration, bool)
            or not math.isfinite(min_duration) or min_duration < 0):
        raise ValueError("min_duration must be finite and non-negative")
    if (not isinstance(sample_fps, (int, float)) or isinstance(sample_fps, bool)
            or not math.isfinite(sample_fps) or sample_fps <= 0):
        raise ValueError("sample_fps must be finite and positive")
    if not isinstance(max_frames, int) or isinstance(max_frames, bool) or max_frames <= 0:
        raise ValueError("max_frames must be a positive integer")
    media = Path(path)
    if not media.is_file() or media.stat().st_size == 0:
        raise ValueError("media file is missing or empty")
    # Hash and inspect the same private snapshot. This closes the TOCTOU gap
    # where a mutable source path could change between hashing and decoding.
    with tempfile.TemporaryDirectory(prefix="genesis-visual-snapshot-") as snapshot_dir:
        snapshot = Path(snapshot_dir) / "artifact.media"
        shutil.copyfile(media, snapshot)
        artifact_sha256 = sha256_file(snapshot)
        failures: list[str] = []
    
        try:
            structural = verify_media(snapshot, ffprobe=ffprobe, require_video=True,
                                      require_audio=False, min_duration=min_duration)
        except Exception as exc:  # noqa: BLE001 - structural errors are verdicts too
            structural = {
                "status": "FAIL", "duration_seconds": 0.0,
                "failures": [f"ffprobe error: {exc}"],
            }
        if structural["status"] != "PASS":
            failures.extend(f"structural: {item}" for item in structural["failures"])
    
        metrics: list[dict] = []
        extraction_error = None
        verdict_metrics: dict = {
            "frames_sampled": 0,
            "first": None,
            "last": None,
        }
        try:
            with tempfile.TemporaryDirectory(prefix="genesis-visual-qa-") as tmp:
                frames, _ = extract_frames(
                    snapshot, tmp, ffmpeg=ffmpeg, sample_fps=sample_fps,
                    max_frames=max_frames,
                )
                sizes = set()
                previous_pixels = None
                pixel_diffs = []
                for frame in frames:
                    width, height, pixels = parse_ppm(frame)
                    sizes.add((width, height))
                    entry = frame_metrics(pixels)
                    entry["width"], entry["height"] = width, height
                    metrics.append(entry)
                    if previous_pixels is not None and len(pixels) == len(previous_pixels):
                        delta = sum(
                            abs(pixels[i] - previous_pixels[i])
                            for i in range(0, len(pixels))
                        ) / (len(pixels) // 3)
                        pixel_diffs.append(delta)
                    previous_pixels = pixels
                if len(sizes) > 1:
                    failures.append(f"frame_size_changed: {sorted(sizes)}")
                if pixel_diffs:
                    max_diff = max(pixel_diffs)
                    mean_diff = sum(pixel_diffs) / len(pixel_diffs)
                    verdict_metrics["motion_max_pixel_diff"] = round(max_diff, 3)
                    verdict_metrics["motion_mean_pixel_diff"] = round(mean_diff, 4)
                    if (max_diff < MOTION_MIN_MAX_DIFF
                            and mean_diff < MOTION_MIN_MEAN_DIFF):
                        failures.append("no_motion_detected")
                else:
                    failures.append("insufficient_frames_for_motion_check")
        except Exception as exc:  # noqa: BLE001 - verdict must record any cause
            extraction_error = f"{type(exc).__name__}: {exc}"
            failures.append(f"frame_extraction_failed: {extraction_error}")
    
        verdict_metrics.update({
            "frames_sampled": len(metrics),
            "first": metrics[0] if metrics else None,
            "last": metrics[-1] if metrics else None,
        })
        if metrics:
            means = [m["mean_luma"] for m in metrics]
            stddevs = [m["stddev_luma"] for m in metrics]
            verdict_metrics["mean_luma_min"] = min(means)
            verdict_metrics["mean_luma_max"] = max(means)
            verdict_metrics["contrast_min"] = min(stddevs)
            verdict_metrics["contrast_max"] = max(stddevs)
            if all(mean < BLACK_FRAME_MEAN for mean in means):
                failures.append("all_black_frames")
            if all(std < FLAT_FRAME_STDDEV for std in stddevs):
                failures.append("all_flat_blank_frames")
            if len(metrics) >= 2:
                verdict_metrics["motion_evidence"] = "pixel_diff_between_consecutive_frames"
            else:
                verdict_metrics["motion_evidence"] = "single_frame_extracted"
    
        return {
            "schema": VISUAL_QA_SCHEMA,
            "status": "PASS" if not failures else "FAIL",
            "artifact_sha256": artifact_sha256,
            "size_bytes": snapshot.stat().st_size,
            "duration_seconds": structural["duration_seconds"],
            "failures": failures,
            "metrics": verdict_metrics,
            "evidence": "ffprobe+ffmpeg-ppm-pixels",
            "extraction_error": extraction_error,
        }


class VisualMediaQAWorker:
    """Separate runtime capability: independent visual verdict on stored media."""

    def __init__(self, store: BinaryArtifactStore, *, ffprobe: str = "ffprobe",
                 ffmpeg: str = "ffmpeg", sample_fps: float = 4.0,
                 max_frames: int = 64, min_duration: float = 0.1):
        self.store = store
        self.ffprobe = ffprobe
        self.ffmpeg = ffmpeg
        self.sample_fps = sample_fps
        self.max_frames = max_frames
        self.min_duration = min_duration

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("visual QA input must be an object")
        candidates = [
            (name, value) for name, value in inputs.items()
            if isinstance(value, dict) and value.get("schema") == BINARY_SCHEMA
        ]
        if len(candidates) != 1:
            raise ValueError("visual QA requires exactly one binary artifact descriptor")
        name, descriptor = candidates[0]
        path = self.store.resolve(descriptor)
        report = verify_visual(
            path, ffprobe=self.ffprobe, ffmpeg=self.ffmpeg,
            sample_fps=self.sample_fps, max_frames=self.max_frames,
            min_duration=self.min_duration,
        )
        if report["artifact_sha256"] != descriptor.get("sha256"):
            report["status"] = "FAIL"
            report["failures"].append("artifact_sha256_mismatch")
        report["artifact_id"] = descriptor["artifact_id"]
        report["artifact_type"] = descriptor.get("artifact_type")
        return {"visual_qa": report}


def main(argv=None) -> int:
    import json
    import sys
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: python3 visual_qa_v09.py <media-file>", file=sys.stderr)
        return 2
    report = verify_visual(args[0])
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report.get("status") == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
