#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import unittest
from pathlib import Path

from tools.refresh_review_package_digests import refresh

ROOT = Path(__file__).resolve().parent


class RefreshReviewPackageDigestsTests(unittest.TestCase):
    def test_check_only_on_current_tree_is_clean_or_stale_without_missing(self):
        pkg = ROOT / "docs/assurance/REVIEW_PACKAGE.json"
        if not pkg.is_file():
            self.skipTest("no review package")
        result = refresh(pkg, check_only=True)
        self.assertEqual(result["missing"], [])
        self.assertIn(result["status"], {"PASS", "STALE"})

    def test_refresh_is_idempotent_when_already_synced(self):
        pkg = ROOT / "docs/assurance/REVIEW_PACKAGE.json"
        if not pkg.is_file():
            self.skipTest("no review package")
        first = refresh(pkg, check_only=False)
        second = refresh(pkg, check_only=True)
        self.assertEqual(second["status"], "PASS")
        self.assertEqual(second["changed"], [])
        json.dumps(first)


if __name__ == "__main__":
    unittest.main()
