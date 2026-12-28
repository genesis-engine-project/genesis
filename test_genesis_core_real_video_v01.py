#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sandbox-only integration: real-video producer as a GENESIS Core worker.

The producer is reused unchanged. Stub providers and a temporary work root keep
this characterization strictly TEST_ONLY; absence of production checkpoint
custody must leave the canonical Core release on HOLD.
"""
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from genesis_core_v09 import execute_genesis
from planner_v06 import ProcessCatalog, ProcessSpec
from runtime_v06 import WorkerRegistry
from test_genesis_core_v09 import (
    AUTHORITY, AUTHORITY_POLICY, DECREE, DECREE_POLICY, INTENT, NOW,
)

ROOT = Path(__file__).resolve().parent
SCENARIO = ROOT / "GENESIS/production/apo-chemu/scripts/examples/tech_30s.txt"
PRODUCER_PATH = ROOT / "tools/produce_episode.py"
STUB_PATH = ROOT / "tools/stub_providers.py"

pytest.importorskip("numpy")
pytest.importorskip("PIL")
pytestmark = pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
    reason="real ffmpeg/ffprobe are required for sandbox integration",
)

_spec = importlib.util.spec_from_file_location("produce_episode_core_probe", PRODUCER_PATH)
producer = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(producer)


def _provider_config(root: Path) -> Path:
    from PIL import Image

    heroes = ("tim", "mira", "beep")
    refs = {}
    for index, hero in enumerate(heroes):
        path = root / f"{hero}.png"
        Image.new("RGB", (96, 96), (40 + index * 50, 90, 150)).save(path)
        refs[hero] = path.name
    config = {
        "test_only": True,
        "heroes": refs,
        "image_cmd": [sys.executable, str(STUB_PATH), "image", "{out}"],
        "voice_cmd": [sys.executable, str(STUB_PATH), "voice", "{out}"],
    }
    path = root / "providers.json"
    path.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
    return path


def _independent_master_check(value, sandbox_root: Path) -> dict:
    if not isinstance(value, dict):
        return {"status": "FAIL", "reason": "master_descriptor_not_object"}
    path_value = value.get("video_path")
    expected = value.get("sha256")
    if not isinstance(path_value, str) or not isinstance(expected, str):
        return {"status": "FAIL", "reason": "master_path_or_digest_missing"}
    path = Path(path_value).resolve()
    root = sandbox_root.resolve()
    if not path.is_relative_to(root) or not path.is_file():
        return {"status": "FAIL", "reason": "master_outside_sandbox_or_missing"}
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        return {"status": "FAIL", "reason": "master_sha256_mismatch"}
    probe = subprocess.run(
        [
            shutil.which("ffprobe"), "-v", "error",
            "-show_entries", "stream=codec_type",
            "-show_entries", "format=duration",
            "-of", "json", str(path),
        ],
        capture_output=True, text=True, timeout=30,
    )
    if probe.returncode != 0:
        return {"status": "FAIL", "reason": "ffprobe_failed"}
    try:
        metadata = json.loads(probe.stdout)
        stream_types = {
            item.get("codec_type") for item in metadata.get("streams", [])
        }
        duration = float(metadata.get("format", {}).get("duration", 0))
    except (TypeError, ValueError, json.JSONDecodeError):
        return {"status": "FAIL", "reason": "ffprobe_metadata_invalid"}
    if not {"video", "audio"}.issubset(stream_types) or duration <= 0:
        return {"status": "FAIL", "reason": "master_missing_video_audio_or_duration"}
    return {
        "status": "PASS",
        "sha256": actual,
        "duration_seconds": duration,
        "streams": sorted(stream_types),
    }


def test_real_video_producer_runs_as_core_worker_without_production_release(tmp_path):
    providers = _provider_config(tmp_path)
    work = tmp_path / "producer-work"
    intent_id = "intent-ge002-real-video-core-sandbox"
    intent = dict(
        INTENT,
        intent_id=intent_id,
        objective="Produce a TEST_ONLY episode master through the existing media producer",
        required_outputs=["master"],
        acceptance_criteria={
            "master": {
                "type": "object",
                "required_keys": ["video_path", "sha256", "test_only"],
                "field_equals": {"test_only": True},
            }
        },
    )
    decree = dict(
        DECREE,
        intent_id=intent_id,
        scope=[
            item for item in DECREE["scope"]
            if not item.startswith("intent:")
        ] + [f"intent:{intent_id}"],
    )
    authority = dict(
        AUTHORITY,
        intent_id=intent_id,
        scope=[
            item for item in AUTHORITY["scope"]
            if not item.startswith("intent:")
        ] + [f"intent:{intent_id}"],
    )

    catalog = ProcessCatalog()
    catalog.upsert(
        ProcessSpec(
            "produce-real-video-episode",
            ("scenario_path", "providers_path", "work_path"),
            ("master",),
            "media.real_video.produce",
            cost=1.0,
            risk=0.0,
        ),
        reason="GE-002 sandbox integration characterization",
    )
    workers = WorkerRegistry()

    def produce_worker(inputs):
        result = producer.produce(
            Path(inputs["scenario_path"]),
            Path(inputs["providers_path"]),
            Path(inputs["work_path"]),
        )
        if result.get("status") != "TEST_ONLY":
            raise RuntimeError(
                f"producer did not preserve TEST_ONLY status: {result.get('status')}"
            )
        return {
            "master": {
                "video_path": result["master"],
                "sha256": result["master_sha256"],
                "test_only": True,
                "producer_status": result["status"],
                "provenance_path": str(Path(inputs["work_path"]) / "provenance.json"),
            }
        }

    workers.register(
        "media.real_video.produce",
        produce_worker,
        version="produce-episode-stub-providers-sandbox-v1",
    )

    result = execute_genesis(
        intent,
        catalog,
        workers,
        decree=decree,
        decree_policy=DECREE_POLICY,
        decree_signature_verifier=lambda record: record["signature"]["value"] == "signed",
        authority_decision=authority,
        authority_policy=AUTHORITY_POLICY,
        authority_signature_verifier=lambda record: record["signature"]["value"] == "signed",
        journal_path=tmp_path / "core-events.jsonl",
        artifact_store_path=tmp_path / "core-artifacts",
        initial_artifacts={
            "scenario_path": str(SCENARIO),
            "providers_path": str(providers),
            "work_path": str(work),
        },
        artifact_verifier=lambda value: _independent_master_check(value, tmp_path),
        max_retries=0,
        # No production checkpoint adapter is supplied: canonical release must HOLD.
        checkpoint_writer=None,
        checkpoint_verifier=None,
        now=NOW,
    )

    assert result.get("run") is not None, result
    assert result["run"]["status"] == "ACCEPTED", result.get("blockers")
    assert result["status"] == "PARTIAL"
    assert result["release"]["decision"] == "HOLD"
    assert result["witness"]["status"] == "PASS", result["witness"]
    master = result["run"]["artifacts"]["artifacts"]
    master_record = next(item for item in master if item["name"] == "master")
    descriptor = master_record["value"]
    assert descriptor["test_only"] is True
    assert descriptor["producer_status"] == "TEST_ONLY"
    check = _independent_master_check(descriptor, tmp_path)
    assert check["status"] == "PASS", check
    assert result["evidence"]
    assert result["evidence"][0]["subject_sha256"] == descriptor["sha256"]
    assert result["manifest"]["run_id"] == result["run_id"]
    assert result["release"]["run_id"] == result["run_id"]
    assert {event["run_id"] for event in result["events"]} == {result["run_id"]}
    provenance = json.loads(
        (work / "provenance.json").read_text(encoding="utf-8")
    )
    assert provenance["status"] == "TEST_ONLY"
    assert provenance["master_sha256"] == descriptor["sha256"]
    assert Path(descriptor["video_path"]).is_relative_to(tmp_path)
