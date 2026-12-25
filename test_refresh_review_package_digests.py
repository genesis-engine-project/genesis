#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import tempfile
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

    def test_refresh_repairs_a_stale_copy_and_leaves_the_repository_alone(self):
        pkg = ROOT / "docs/assurance/REVIEW_PACKAGE.json"
        if not pkg.is_file():
            self.skipTest("no review package")
        original = pkg.read_bytes()
        data = json.loads(original)
        ref = next(r for r in data["artifacts"] if r["uri"].startswith("repo-file:"))
        ref["sha256"] = "0" * 64
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "REVIEW_PACKAGE.json"
            copy.write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(refresh(copy, check_only=True)["status"], "STALE")
            refresh(copy, check_only=False)
            second = refresh(copy, check_only=True)
        self.assertEqual(second["status"], "PASS")
        self.assertEqual(second["changed"], [])
        self.assertEqual(pkg.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
