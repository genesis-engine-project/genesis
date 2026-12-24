#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import math
import unittest

from engine_v0_2 import canonical


class CanonicalNanFailClosedTests(unittest.TestCase):
    def test_nan_rejected(self):
        with self.assertRaises(ValueError):
            canonical({"x": float("nan")})

    def test_infinity_rejected(self):
        with self.assertRaises(ValueError):
            canonical({"x": float("inf")})

    def test_finite_ok(self):
        self.assertIn("1.5", canonical({"x": 1.5}))


if __name__ == "__main__":
    unittest.main()
