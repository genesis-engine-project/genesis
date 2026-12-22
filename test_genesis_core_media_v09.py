#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sandbox-only integration: canonical GENESIS Core through a real H.264/AAC master."""
import hashlib
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from genesis_core_v09 import execute_genesis_media
from independent_witness_v01 import verify_event_chain


FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")
NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
INTENT_ID = "media-core-test-001"
DECREE = {
    "schema": "genesis.decree", "schema_version": "0.1.0",
    "decree_id": "decree-media-001", "intent_id": INTENT_ID,
    "action": "execute", "decision": "ALLOW", "issuer_id": "policy-engine",
    "policy_version": "policy-v1",
    "scope": ["intent:" + INTENT_ID, "action:execute", "action:release", "artifact:final_master"],
    "issued_at": "2026-12-22T11:00:00Z", "expires_at": "2026-12-22T13:00:00Z",
    "signature": {"algorithm": "test-only", "key_id": "key-1", "value": "signed"},
}
DECREE_POLICY = {
    "version": "policy-v1",
    "issuers": {"policy-engine": {"actions": ["execute"]}},
}
AUTHORITY = {
    "schema": "genesis.authority-decision", "schema_version": "0.1.0",
    "decision_id": "authority-media-001", "intent_id": INTENT_ID,
    "authority": {"principal_id": "owner-1", "role": "owner"},
    "decision": "APPROVED",
    "scope": ["execute", "release", "intent:" + INTENT_ID],
    "issued_at": "2026-12-22T11:00:00Z", "expires_at": "2026-12-22T13:00:00Z",
    "signature": {"algorithm": "test-only", "key_id": "key-1", "value": "signed"},
}
AUTHORITY_POLICY = {
    "version": "authority-v1",
    "principals": {"owner-1": {"roles": ["owner"], "actions": ["execute", "release"]}},
}


@unittest.skipUnless(FFMPEG and FFPROBE, "real ffmpeg/ffprobe are required")
class GenesisCoreMediaV09Tests(unittest.TestCase):
    def manifest(self, root: Path, *, audio=True) -> dict:
        video_command = [
            FFMPEG, "-nostdin", "-v", "error", "-y",
            "-loop", "1", "-i", "{input_image}",
        ]
        if audio:
            video_command += ["-f", "lavfi", "-i", "sine=frequency=440:duration=2"]
        video_command += [
            "-t", "2", "-r", "25", "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
        ]
        if audio:
            video_command += ["-c:a", "aac", "-shortest"]
        video_command += ["-f", "mp4", "{output}"]
        return {
            "intent": {
                "intent_id": INTENT_ID,
                "objective": "Create a real synthetic H.264/AAC sandbox master",
                "required_outputs": ["video", "media_qa"],
                "constraints": {"initial_artifacts": ["prompt"], "max_parallel": 2},
                "acceptance_criteria": {
                    "media_qa": {
                        "type": "object",
                        "required_keys": ["status", "artifact_id"],
                        "field_equals": {"status": "PASS"},
                    }
                },
            },
            "processes": [
                {"process_id": "image", "requires": ["prompt"],
                 "produces": ["image"], "capability": "media.image.generate"},
                {"process_id": "render", "requires": ["image"],
                 "produces": ["video"], "capability": "media.video.render"},
                {"process_id": "qa", "requires": ["video"],
                 "produces": ["media_qa"], "capability": "media.qa.structural"},
            ],
            "initial_artifacts": {
                "prompt": {"prompt": "solid color slate", "filename": "frame.png",
                           "size": "320x180"}
            },
            "providers": {
                "image_command": [
                    FFMPEG, "-nostdin", "-v", "error", "-y",
                    "-f", "lavfi", "-i", "color=c=steelblue:s=320x180:d=1",
                    "-frames:v", "1", "-c:v", "png", "-f", "image2", "{output}",
                ],
                "video_command": video_command,
                "ffprobe": FFPROBE,
                "require_video": True,
                "require_audio": True,
                "min_duration": 1.0,
            },
            "paths": {
                "binary_store": str(root / "pipeline-binary"),
                "runtime_state": str(root / "pipeline-runtime"),
                "journal": str(root / "pipeline-events.jsonl"),
                "release_dir": str(root / "pipeline-release"),
            },
        }

    def run_media(self, root: Path, *, audio=True, mode="sandbox", config=None):
        manifest = config or self.manifest(root, audio=audio)
        return execute_genesis_media(
            manifest,
            decree=DECREE, decree_policy=DECREE_POLICY,
            decree_signature_verifier=lambda record: record["signature"]["value"] == "signed",
            authority_decision=AUTHORITY, authority_policy=AUTHORITY_POLICY,
            authority_signature_verifier=lambda record: record["signature"]["value"] == "signed",
            sandbox_root=root,
            journal_path=root / "core-events.jsonl",
            artifact_store_path=root / "core-artifacts",
            ffprobe=FFPROBE, mode=mode, now=NOW,
        )

    def test_core_produces_and_independently_verifies_real_sandbox_master(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self.run_media(root)
            self.assertEqual(result["status"], "PARTIAL", msg=str(result.get("blockers")))
            self.assertEqual(result["run"]["status"], "ACCEPTED")
            self.assertEqual(result["witness"]["status"], "PASS")
            self.assertEqual(result["release"]["decision"], "HOLD")
            self.assertEqual(result["production_pause"], "ACTIVE")
            self.assertEqual(result["production_release"], "HOLD")
            master = result["final_master"]
            video = Path(master["video_path"])
            self.assertTrue(video.is_file())
            actual = hashlib.sha256(video.read_bytes()).hexdigest()
            self.assertEqual(master["sha256"], actual)
            self.assertEqual(result["evidence"][0]["subject_sha256"], actual)
            self.assertEqual(result["manifest"]["artifact_refs"][0]["sha256"], actual)
            self.assertEqual(verify_event_chain(result["events"])["status"], "PASS")
            bundle = Path(result["evidence_bundle_path"])
            self.assertTrue((bundle / "run_manifest.json").is_file())
            self.assertTrue((bundle / "evidence_bundle.json").is_file())
            self.assertTrue((root / "pipeline-release" / "release.json").is_file())

    def test_missing_audio_is_rejected_by_pipeline_and_never_released(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self.run_media(root, audio=False)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertEqual(result["run"]["status"], "FAILED")
            self.assertEqual(result["release"]["decision"], "HOLD")
            self.assertEqual(result["evidence"], [])
            self.assertFalse((root / "pipeline-release" / "release.json").exists())

    def test_production_mode_is_blocked_by_pause(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self.run_media(root, mode="production")
            self.assertEqual(result["status"], "BLOCKED")
            self.assertIn("production_pause_active", result["reason"])
            self.assertFalse((root / "pipeline-release").exists())

    def test_pipeline_paths_cannot_escape_sandbox_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = self.manifest(root)
            config["paths"]["release_dir"] = str(root.parent / "outside-release")
            result = self.run_media(root, config=config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertIn("escapes sandbox_root", result["reason"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
