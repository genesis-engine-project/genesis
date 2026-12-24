#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest

from multihost_recovery_gate_v01 import allow_recovery_under_fence


class MultihostRecoveryGateTests(unittest.TestCase):
    def test_absent_blocks(self):
        r = allow_recovery_under_fence(None)
        self.assertEqual(r["status"], "BLOCKED")
        self.assertFalse(r["resume_allowed"])

    def test_held_pass(self):
        r = allow_recovery_under_fence({"status": "HELD", "epoch": 3, "holder_id": "host-a"}, required_epoch=3, holder_id="host-a")
        self.assertEqual(r["status"], "PASS")
        self.assertTrue(r["resume_allowed"])

    def test_epoch_mismatch(self):
        r = allow_recovery_under_fence({"status": "HELD", "epoch": 2}, required_epoch=3)
        self.assertEqual(r["status"], "BLOCKED")
        self.assertEqual(r["reason"], "fence_epoch_mismatch")

    def test_wrong_status(self):
        r = allow_recovery_under_fence({"status": "RELEASED", "epoch": 1})
        self.assertEqual(r["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
