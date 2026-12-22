#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Adversarial unit tests for exact artifact-to-Witness release binding."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

from independent_witness_v01 import (SCHEMA_VERSION, VERIFIER_ID, _digest,\n                                     _evidence_binds_artifact, verify_event_chain, verify_final_release)


class EventChainSchemaBoundaryTests(unittest.TestCase):
    def make_event(self):
        body = {
            "schema": "genesis.event", "schema_version": SCHEMA_VERSION,
            "event_id": "run-1:0", "run_id": "run-1", "sequence": 0,
            "kind": "RUN_STARTED", "actor": "runtime",
            "occurred_at": "2026-12-22T12:00:00Z", "payload": {},
            "previous_event_hash": None,
        }
        return {**body, "event_hash": _digest(body)}

    def test_event_with_unhashed_extension_field_is_rejected(self):
        event = self.make_event()
        event["admin_override"] = True
        result = verify_event_chain([event])
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "event_field_set_mismatch")

    def test_event_timestamp_without_timezone_is_rejected(self):
        event = self.make_event()
        event["occurred_at"] = "2026-12-22T12:00:00"
        body = {key: value for key, value in event.items() if key != "event_hash"}
        event["event_hash"] = _digest(body)
        result = verify_event_chain([event])
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "event_timestamp_invalid")

    def test_event_timestamp_regression_is_rejected_even_with_valid_hashes(self):
        first = self.make_event()
        second_body = {
            "schema": "genesis.event", "schema_version": SCHEMA_VERSION,
            "event_id": "run-1:1", "run_id": "run-1", "sequence": 1,
            "kind": "ARTIFACT_CREATED", "actor": "worker",
            "occurred_at": "2026-12-22T11:59:59Z", "payload": {},
            "previous_event_hash": first["event_hash"],
        }
        second = {**second_body, "event_hash": _digest(second_body)}
        result = verify_event_chain([first, second])
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "event_timestamp_regression")

    def test_event_with_empty_actor_is_rejected(self):
        event = self.make_event()
        event["actor"] = ""
        body = {key: value for key, value in event.items() if key != "event_hash"}
        event["event_hash"] = _digest(body)
        result = verify_event_chain([event])
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "event_required_field_invalid")


class ExternalCheckpointFailClosedTests(unittest.TestCase):
    def make_release_envelope(self):
        event = {
            "schema": "genesis.event", "schema_version": SCHEMA_VERSION,
            "event_id": "run-1:0", "run_id": "run-1", "sequence": 0,
            "kind": "RUN_STARTED", "actor": "runtime",
            "occurred_at": "2026-12-22T12:00:00Z", "payload": {},
            "previous_event_hash": None,
        }
        events = [{**event, "event_hash": _digest(event)}]
        chain = verify_event_chain(events)
        manifest = {"event_head_sha256": chain["event_head_sha256"]}
        release = {
            "manifest_sha256": _digest(manifest),
            "decision": "RELEASE", "status": "PASS",
        }
        return events, manifest, release

    def test_missing_external_checkpoint_never_passes_release(self):
        events, manifest, release = self.make_release_envelope()
        result = verify_final_release(
            events, {}, [], manifest, release, None, None,
        )
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(result["reason"], "external_checkpoint_unavailable")

    def test_invalid_external_checkpoint_blocks_release(self):
        events, manifest, release = self.make_release_envelope()
        result = verify_final_release(
            events, {}, [], manifest, release, {"receipt": "untrusted"},
            lambda receipt, payload: False,
        )
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "external_checkpoint_invalid")


class ExactArtifactWitnessBindingTests(unittest.TestCase):
    def setUp(self):
        self.record = {
            "schema": "genesis.evidence",
            "schema_version": "0.1.0",
            "evidence_id": "evidence-1",
            "artifact_id": "artifact-video",
            "claim_id": "artifact-integrity:artifact-video",
            "subject_sha256": "a" * 64,
            "producer_id": "worker-render",
            "verifier_id": VERIFIER_ID,
            "status": "PASS",
        }

    def test_exact_artifact_binding_is_accepted(self):
        self.assertTrue(_evidence_binds_artifact(
            self.record, "artifact-video", "a" * 64,
        ))

    def test_same_hash_cannot_substitute_another_artifact_identity(self):
        self.assertFalse(_evidence_binds_artifact(
            self.record, "artifact-audio", "a" * 64,
        ))

    def test_wrong_digest_or_claim_is_rejected(self):
        self.assertFalse(_evidence_binds_artifact(
            self.record, "artifact-video", "b" * 64,
        ))
        changed = dict(self.record, claim_id="artifact-integrity:artifact-audio")
        self.assertFalse(_evidence_binds_artifact(
            changed, "artifact-video", "a" * 64,
        ))

    def test_self_verification_and_non_pass_are_rejected(self):
        self.assertFalse(_evidence_binds_artifact(
            dict(self.record, producer_id=VERIFIER_ID),
            "artifact-video", "a" * 64,
        ))
        self.assertFalse(_evidence_binds_artifact(
            dict(self.record, status="PARTIAL"),
            "artifact-video", "a" * 64,
        ))

    def test_missing_identity_fields_are_rejected(self):
        for field in ("artifact_id", "claim_id", "evidence_id", "producer_id"):
            changed = dict(self.record)
            changed.pop(field)
            self.assertFalse(_evidence_binds_artifact(
                changed, "artifact-video", "a" * 64,
            ))



class MediaWitnessNumericBoundaryTests(unittest.TestCase):
    def verify(self, *, duration="1.0", min_duration=0.1, require_audio=True):
        from independent_witness_v01 import verify_media_file
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            media = root / "master.mp4"
            media.write_bytes(b"synthetic-media-bytes")
            probe = {"streams": [{"codec_type": "video"}, {"codec_type": "audio"}],
                     "format": {"duration": duration}}
            completed = CompletedProcess(args=["ffprobe"], returncode=0,
                                         stdout=json.dumps(probe), stderr="")
            with patch("independent_witness_v01.subprocess.run", return_value=completed):
                return verify_media_file(
                    media, hashlib.sha256(media.read_bytes()).hexdigest(),
                    min_duration=min_duration, require_audio=require_audio,
                )

    def test_valid_finite_duration_passes(self):
        self.assertEqual(self.verify(duration="1.25")["status"], "PASS")

    def test_nan_and_infinite_media_durations_fail(self):
        for duration in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(duration=duration):
                result = self.verify(duration=duration)
                self.assertEqual(result["status"], "FAIL")
                self.assertEqual(result["reason"], "final_master_duration_invalid")

    def test_nan_infinite_and_negative_minimum_duration_fail_closed(self):
        for minimum in (float("nan"), float("inf"), float("-inf"), -0.1, True):
            with self.subTest(minimum=minimum):
                result = self.verify(min_duration=minimum)
                self.assertEqual(result["status"], "FAIL")
                self.assertEqual(result["reason"], "media_verification_policy_invalid")

    def test_non_boolean_audio_requirement_fails_closed(self):
        result = self.verify(require_audio=1)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "media_verification_policy_invalid")


if __name__ == "__main__":
    unittest.main()
