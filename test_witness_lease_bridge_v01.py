#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from datetime import datetime, timezone

from witness_lease_bridge_v01 import lease_from_witness
from verification_lease_v01 import check_lease


class WitnessLeaseBridgeTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 24, 21, 0, tzinfo=timezone.utc)
        self.witness = {
            "status": "PASS", "run_id": "r1", "sha256": "c" * 64,
            "verifier_id": "iw",
        }

    def issue(self, witness=None, **kwargs):
        return lease_from_witness(
            witness or self.witness,
            subject_kind="capability",
            subject_id="cap:x",
            witness_verifier=lambda _: True,
            now=self.now,
            **kwargs,
        )

    def test_pass_issues_live_lease_only_after_verifier(self):
        out = self.issue()
        self.assertEqual(out["status"], "PASS")
        live = check_lease(out["lease"], now=self.now, expected_subject_id="cap:x")
        self.assertEqual(live["status"], "PASS")

    def test_missing_verifier_blocks_even_claimed_pass(self):
        out = lease_from_witness(
            self.witness, subject_kind="capability", subject_id="cap:x", now=self.now,
        )
        self.assertEqual(out["status"], "BLOCKED")
        self.assertEqual(out["reason"], "independent_witness_verifier_missing")
        self.assertIsNone(out["lease"])

    def test_verifier_false_or_exception_blocks(self):
        for verifier in (lambda _: False, lambda _: (_ for _ in ()).throw(RuntimeError("bad proof"))):
            out = lease_from_witness(
                self.witness, subject_kind="capability", subject_id="cap:x",
                witness_verifier=verifier, now=self.now,
            )
            self.assertEqual(out["status"], "BLOCKED")
            self.assertIsNone(out["lease"])

    def test_non_pass_blocks(self):
        out = self.issue(dict(self.witness, status="PARTIAL"))
        self.assertEqual(out["status"], "BLOCKED")
        self.assertIsNone(out["lease"])

    def test_malformed_digest_or_missing_witness_identity_blocks(self):
        for witness in (dict(self.witness, sha256="c" * 32), dict(self.witness, verifier_id="")):
            out = self.issue(witness)
            self.assertEqual(out["status"], "BLOCKED")
            self.assertIsNone(out["lease"])

    def test_invalid_ttl_blocks(self):
        for ttl in (0, -1, True, 1.5):
            out = self.issue(ttl_seconds=ttl)
            self.assertEqual(out["status"], "BLOCKED")
            self.assertIsNone(out["lease"])


if __name__ == "__main__":
    unittest.main()
