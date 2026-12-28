#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Crash/reopen, conflict and fail-closed outcome tests for EffectLedger."""
import tempfile
import unittest
from pathlib import Path

from retry_effect_ledger_v01 import EffectLedger


class EffectLedgerV01Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "effects.sqlite3"
        self.ledger = EffectLedger(self.db)
        self.prepared = self.ledger.prepare(
            retry_token="retry-token-001", effect_name="publish-artifact",
            payload={"artifact_sha256": "a" * 64, "destination": "release/staging"},
        )
        self.effect_id = self.prepared["effect_id"]

    def tearDown(self):
        self.tmp.cleanup()

    def observation(self, outcome="APPLIED", evidence="b" * 64):
        return {"effect_id": self.effect_id, "outcome": outcome,
                "observer_id": "independent-reconciler", "evidence_sha256": evidence}

    def verify(self, _):
        return True

    def test_prepare_is_durable_and_idempotent_after_reopen(self):
        reopened = EffectLedger(self.db)
        again = reopened.prepare(
            retry_token="retry-token-001", effect_name="publish-artifact",
            payload={"destination": "release/staging", "artifact_sha256": "a" * 64},
        )
        self.assertEqual(self.prepared["decision"], "PREPARED")
        self.assertEqual(again["decision"], "ALREADY_PREPARED")
        self.assertEqual(self.effect_id, reopened.get(self.effect_id)["effect_id"])
        self.assertEqual(reopened.get(self.effect_id)["state"], "PREPARED")

    def test_same_retry_token_cannot_bind_different_payload(self):
        conflict = self.ledger.prepare(
            retry_token="retry-token-001", effect_name="publish-artifact",
            payload={"artifact_sha256": "c" * 64},
        )
        self.assertEqual(conflict["decision"], "CONFLICT")
        self.assertEqual(self.ledger.get(self.effect_id)["state"], "PREPARED")

    def test_unverified_or_mismatched_observation_is_rejected(self):
        rejected = self.ledger.reconcile(
            self.effect_id, self.observation(), evidence_verifier=lambda _: False)
        mismatch = self.ledger.reconcile(
            "f" * 64, self.observation(), evidence_verifier=self.verify)
        self.assertEqual(rejected["reason"], "independent_evidence_not_verified")
        self.assertEqual(mismatch["reason"], "effect_id_mismatch")
        self.assertEqual(self.ledger.get(self.effect_id)["state"], "PREPARED")

    def test_unknown_does_not_authorize_replay_and_can_be_reconciled(self):
        unknown = self.ledger.reconcile(
            self.effect_id, self.observation("UNKNOWN"), evidence_verifier=self.verify)
        self.assertEqual(unknown["state"], "UNKNOWN")
        self.assertFalse(unknown["replay_permitted"])
        applied = self.ledger.reconcile(
            self.effect_id, self.observation("APPLIED", "c" * 64),
            evidence_verifier=self.verify)
        self.assertEqual(applied["state"], "APPLIED")
        self.assertFalse(applied["replay_permitted"])

    def test_verifier_receives_detached_snapshot_and_cannot_mutate_saved_evidence(self):
        original = self.observation()
        original["details"] = {"provider": {"receipt": "receipt-1"}}

        def mutating_verifier(snapshot):
            snapshot["details"]["provider"]["receipt"] = "forged-by-verifier"
            return True

        result = self.ledger.reconcile(
            self.effect_id, original, evidence_verifier=mutating_verifier
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["reason"], "evidence_verifier_mutated_observation")
        self.assertEqual(original["details"]["provider"]["receipt"], "receipt-1")
        self.assertEqual(self.ledger.get(self.effect_id)["state"], "PREPARED")
        self.assertIsNone(self.ledger.get(self.effect_id)["evidence_sha256"])

    def test_verifier_exception_preserves_unknown_and_does_not_reconcile(self):
        self.ledger.begin_dispatch(self.effect_id)

        def unavailable(_):
            raise TimeoutError("witness unavailable")

        result = self.ledger.reconcile(
            self.effect_id, self.observation("APPLIED"),
            evidence_verifier=unavailable,
        )
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertIn("TimeoutError", result["reason"])
        self.assertEqual(self.ledger.get(self.effect_id)["state"], "UNKNOWN")
        self.assertIsNone(self.ledger.get(self.effect_id)["evidence_sha256"])

    def test_non_json_observation_is_rejected_before_verifier(self):
        observation = self.observation()
        observation["unserializable"] = object()
        called = []

        def verifier(_):
            called.append(True)
            return True

        result = self.ledger.reconcile(
            self.effect_id, observation, evidence_verifier=verifier
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("observation_snapshot_invalid", result["reason"])
        self.assertEqual(called, [])
        self.assertEqual(self.ledger.get(self.effect_id)["state"], "PREPARED")
        self.assertIsNone(self.ledger.get(self.effect_id)["evidence_sha256"])

    def test_verifier_success_persists_exact_verified_snapshot(self):
        original = self.observation()
        seen = []

        def verifier(snapshot):
            seen.append(snapshot)
            return True

        result = self.ledger.reconcile(
            self.effect_id, original, evidence_verifier=verifier
        )
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["state"], "APPLIED")
        self.assertIsNot(seen[0], original)
        self.assertEqual(self.ledger.get(self.effect_id)["evidence_sha256"],
                         __import__("retry_effect_ledger_v01")._sha(original))

    def test_terminal_outcome_is_immutable(self):
        self.ledger.reconcile(
            self.effect_id, self.observation("APPLIED"), evidence_verifier=self.verify)
        conflict = self.ledger.reconcile(
            self.effect_id, self.observation("NOT_APPLIED", "c" * 64),
            evidence_verifier=self.verify)
        self.assertEqual(conflict["decision"], "CONFLICT")
        self.assertEqual(self.ledger.get(self.effect_id)["state"], "APPLIED")

    def test_same_terminal_evidence_is_idempotent(self):
        first = self.ledger.reconcile(
            self.effect_id, self.observation("APPLIED"), evidence_verifier=self.verify)
        second = self.ledger.reconcile(
            self.effect_id, self.observation("APPLIED"), evidence_verifier=self.verify)
        self.assertEqual(first["decision"], "RECONCILED")
        self.assertEqual(second["decision"], "ALREADY_RECONCILED")


if __name__ == "__main__":
    unittest.main()
