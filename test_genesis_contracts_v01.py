#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from datetime import datetime, timezone

from genesis_contracts_v01 import (
    Status, authorize_intent, build_event, canonical_json, evidence_is_current,
    sha256_value, validate_artifact, validate_evidence, validate_intent,
    verify_event_chain,
)

NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
INTENT = {
    "schema": "genesis.intent", "schema_version": "0.1.0",
    "intent_id": "intent-001", "objective": "Create a verified artifact",
    "required_outputs": ["master"], "constraints": {},
    "acceptance_criteria": {}, "preferences": {},
}
AUTHORITY = {
    "schema": "genesis.authority-decision", "schema_version": "0.1.0",
    "decision_id": "decision-001", "intent_id": "intent-001",
    "authority": {"principal_id": "owner-1", "role": "owner"},
    "decision": "APPROVED", "scope": ["execute", "intent:intent-001"],
    "issued_at": "2026-12-22T11:00:00Z", "expires_at": "2026-12-22T13:00:00Z",
    "signature": {"algorithm": "test-only", "key_id": "key-1", "value": "signed-payload"},
}
POLICY = {
    "version": "test-policy-1",
    "principals": {"owner-1": {"roles": ["owner"], "actions": ["execute"]}},
}
EVIDENCE = {
    "schema": "genesis.evidence", "schema_version": "0.1.0",
    "evidence_id": "e-1", "claim_id": "claim-1", "subject_ref": "artifact:master",
    "subject_sha256": "a" * 64, "producer_id": "renderer", "verifier_id": "witness",
    "method": "independent-byte-and-media-check", "observed_at": "2026-12-22T12:00:00Z",
    "status": "PASS", "raw_evidence_refs": ["evidence://run/1/report.json"],
}
ARTIFACT = {
    "schema": "genesis.artifact", "schema_version": "0.1.0",
    "artifact_id": "artifact-1", "artifact_type": "video/mp4",
    "producer_id": "renderer", "sha256": "b" * 64,
    "input_refs": ["intent:intent-001"], "provenance_refs": ["run:run-1"],
    "created_at": "2026-12-22T12:00:00Z",
}


class GenesisContractTests(unittest.TestCase):
    def test_statuses_are_distinct_and_not_boolean(self):
        self.assertEqual(len({s.value for s in Status}), 9)
        with self.assertRaises(ValueError):
            from genesis_contracts_v01 import validate_status
            validate_status(True)

    def test_canonical_json_is_stable_and_rejects_nan(self):
        self.assertEqual(sha256_value({"b": 2, "a": 1}), sha256_value({"a": 1, "b": 2}))
        with self.assertRaises(ValueError):
            canonical_json({"bad": float("nan")})

    def test_intent_requires_unique_outputs(self):
        self.assertEqual(validate_intent(INTENT)["intent_id"], "intent-001")
        duplicate = dict(INTENT, required_outputs=["master", "master"])
        with self.assertRaisesRegex(ValueError, "unique"):
            validate_intent(duplicate)

    def test_authority_fails_closed_without_decision_policy_or_verifier(self):
        self.assertEqual(authorize_intent(INTENT, None, policy=POLICY,
            signature_verifier=lambda _: True, now=NOW)["status"], "BLOCKED")
        self.assertEqual(authorize_intent(INTENT, AUTHORITY, policy=None,
            signature_verifier=lambda _: True, now=NOW)["status"], "BLOCKED")
        self.assertEqual(authorize_intent(INTENT, AUTHORITY, policy=POLICY,
            signature_verifier=None, now=NOW)["status"], "UNAVAILABLE")

    def test_authority_requires_scope_policy_and_verified_signature(self):
        accepted = authorize_intent(INTENT, AUTHORITY, policy=POLICY,
            signature_verifier=lambda record: record["signature"]["value"] == "signed-payload",
            now=NOW)
        self.assertEqual(accepted["status"], "PASS")
        self.assertEqual(authorize_intent(INTENT, AUTHORITY, policy=POLICY,
            signature_verifier=lambda _: False, now=NOW)["status"], "FAIL")
        wrong_scope = dict(AUTHORITY, scope=["read"])
        self.assertEqual(authorize_intent(INTENT, wrong_scope, policy=POLICY,
            signature_verifier=lambda _: True, now=NOW)["status"], "BLOCKED")

    def test_authority_expiry_and_intent_binding(self):
        expired = dict(AUTHORITY, expires_at="2026-12-22T11:59:59Z")
        self.assertEqual(authorize_intent(INTENT, expired, policy=POLICY,
            signature_verifier=lambda _: True, now=NOW)["status"], "BLOCKED")
        wrong_intent = dict(AUTHORITY, intent_id="other")
        self.assertEqual(authorize_intent(INTENT, wrong_intent, policy=POLICY,
            signature_verifier=lambda _: True, now=NOW)["status"], "BLOCKED")

    def test_evidence_pass_requires_raw_evidence_and_independent_verifier(self):
        self.assertEqual(validate_evidence(EVIDENCE)["status"], "PASS")
        same_actor = dict(EVIDENCE, verifier_id="renderer")
        with self.assertRaisesRegex(ValueError, "distinct"):
            validate_evidence(same_actor)
        no_raw = dict(EVIDENCE, raw_evidence_refs=[])
        with self.assertRaisesRegex(ValueError, "raw evidence"):
            validate_evidence(no_raw)

    def test_evidence_is_invalidated_when_subject_hash_changes(self):
        self.assertTrue(evidence_is_current(EVIDENCE, "a" * 64))
        self.assertFalse(evidence_is_current(EVIDENCE, "c" * 64))

    def test_artifact_requires_hash_and_provenance_fields(self):
        self.assertEqual(validate_artifact(ARTIFACT)["artifact_id"], "artifact-1")
        broken = dict(ARTIFACT, sha256="not-a-hash")
        with self.assertRaises(ValueError):
            validate_artifact(broken)

    def test_event_chain_detects_mutation_and_sequence_gaps(self):
        first = build_event(run_id="run-1", sequence=0, kind="START",
            actor="runtime", occurred_at="2026-12-22T12:00:00Z", payload={"intent_id": "intent-001"})
        second = build_event(run_id="run-1", sequence=1, kind="ARTIFACT",
            actor="worker", occurred_at="2026-12-22T12:00:01Z", payload={"artifact_id": "artifact-1"},
            previous_event_hash=first["event_hash"])
        verified = verify_event_chain([first, second])
        self.assertEqual(verified["status"], "PASS")
        self.assertEqual(verified["external_checkpoint"], "ABSENT")
        tampered = dict(second, payload={"artifact_id": "replaced"})
        self.assertEqual(verify_event_chain([first, tampered])["status"], "FAIL")
        self.assertEqual(verify_event_chain([second])["reason"], "sequence_gap")

    def test_invalid_authority_policy_and_naive_clock_fail_closed(self):
        malformed = {"version": "p1", "principals": {
            "owner-1": {"roles": "owner", "actions": ["execute"]}}}
        self.assertEqual(authorize_intent(INTENT, AUTHORITY, policy=malformed,
            signature_verifier=lambda _: True, now=NOW)["status"], "FAIL")
        self.assertEqual(authorize_intent(INTENT, AUTHORITY, policy=POLICY,
            signature_verifier=lambda _: True,
            now=datetime(2026, 12, 22, 12, 0))["status"], "FAIL")

    def test_pass_evidence_requires_explicit_producer(self):
        missing_producer = dict(EVIDENCE)
        missing_producer.pop("producer_id")
        with self.assertRaisesRegex(ValueError, "producer_id"):
            validate_evidence(missing_producer)

    def test_empty_event_chain_is_absent_and_mixed_runs_fail(self):
        self.assertEqual(verify_event_chain([])["status"], "ABSENT")
        first = build_event(run_id="run-1", sequence=0, kind="START",
            actor="runtime", occurred_at="2026-12-22T12:00:00Z", payload={})
        second = build_event(run_id="run-2", sequence=1, kind="END",
            actor="runtime", occurred_at="2026-12-22T12:00:01Z", payload={},
            previous_event_hash=first["event_hash"])
        self.assertEqual(verify_event_chain([first, second])["reason"], "run_id_mismatch")

    def test_hash_chain_does_not_claim_external_trust(self):
        event = build_event(run_id="run-1", sequence=0, kind="START",
            actor="runtime", occurred_at="2026-12-22T12:00:00Z", payload={})
        result = verify_event_chain([event])
        self.assertIn("not protection against full-history rewrite", result["limitation"])


if __name__ == "__main__":
    unittest.main()
