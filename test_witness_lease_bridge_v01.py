#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from datetime import datetime, timezone

from witness_lease_bridge_v01 import lease_from_witness
from verification_lease_v01 import check_lease


class WitnessLeaseBridgeTests(unittest.TestCase):
    def test_pass_issues_live_lease(self):
        now = datetime(2026, 12, 24, 21, 0, tzinfo=timezone.utc)
        out = lease_from_witness(
            {"status": "PASS", "run_id": "r1", "sha256": "c" * 64, "verifier_id": "iw"},
            subject_kind="capability",
            subject_id="cap:x",
            now=now,
        )
        self.assertEqual(out["status"], "PASS")
        live = check_lease(out["lease"], now=now, expected_subject_id="cap:x")
        self.assertEqual(live["status"], "PASS")

    def test_partial_blocks(self):
        out = lease_from_witness(
            {"status": "PARTIAL", "run_id": "r1", "sha256": "c" * 64},
            subject_kind="capability",
            subject_id="cap:x",
        )
        self.assertEqual(out["status"], "BLOCKED")
        self.assertIsNone(out["lease"])


if __name__ == "__main__":
    unittest.main()
