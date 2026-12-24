#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest

from fixed_point_reconcile_v01 import fixed_point_step, history_prefix_preserved


class FixedPointReconcileTests(unittest.TestCase):
    def test_prefix_ok(self):
        r = history_prefix_preserved(["a", "b"], ["a", "b", "c"])
        self.assertTrue(r["ok"])
        self.assertEqual(r["appended"], 1)

    def test_prefix_mutated_blocks(self):
        r = history_prefix_preserved(["a", "b"], ["a", "x", "c"])
        self.assertFalse(r["ok"])
        self.assertEqual(r["reason"], "history_prefix_mutated")

    def test_shrunk_blocks(self):
        r = history_prefix_preserved(["a", "b"], ["a"])
        self.assertFalse(r["ok"])

    def test_fixed_point_step_pass(self):
        state = {"history": [1, 2]}
        transform = {"ok": True, "before_history": [1, 2], "after_history": [1, 2, 3]}
        r = fixed_point_step(state, transform)
        self.assertEqual(r["status"], "PASS")
        self.assertFalse(r["fixed_point_candidate"])

    def test_fixed_point_identity(self):
        transform = {"ok": True, "before_history": [1], "after_history": [1]}
        r = fixed_point_step({}, transform)
        self.assertTrue(r["fixed_point_candidate"])

    def test_transform_reject(self):
        r = fixed_point_step({}, {"ok": False, "reason": "identity mismatch"})
        self.assertEqual(r["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
