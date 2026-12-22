#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Adversarial unit tests for exact artifact-to-Witness release binding."""
import unittest

from independent_witness_v01 import VERIFIER_ID, _evidence_binds_artifact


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


if __name__ == "__main__":
    unittest.main()
