#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from tools.validate_review_package import validate_package
class ReviewPackageTests(unittest.TestCase):
    def test_manifest_and_all_repo_file_digests_are_valid(self):
        result=validate_package()
        self.assertEqual(result["status"],"PASS",result["errors"])
        self.assertGreaterEqual(result["repository_refs_checked"],15)
        self.assertEqual(result["source_baseline_status"],"NOT_ESTABLISHED")
        self.assertGreaterEqual(result["tests_recorded"],5)
if __name__=="__main__": unittest.main()
