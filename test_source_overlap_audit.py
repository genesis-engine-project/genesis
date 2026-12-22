#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest

from tools.source_overlap_audit import build_overlap_report, is_audited_code_path


class SourceOverlapAuditTests(unittest.TestCase):
    def test_exact_code_overlap_is_reported_without_declaring_duplicate(self):
        records = [
            {
                "repository": {"full_name": "rtynbirf/a"},
                "default_branch_head": {"sha": "a" * 40},
                "tree": {"entries": [
                    {"path": "src/runtime.py", "type": "blob", "sha": "1" * 40},
                    {"path": "src/worker.py", "type": "blob", "sha": "2" * 40},
                    {"path": "src/authority.py", "type": "blob", "sha": "3" * 40},
                    {"path": "README.md", "type": "blob", "sha": "4" * 40},
                ]},
            },
            {
                "repository": {"full_name": "rtynbirf/b"},
                "default_branch_head": {"sha": "b" * 40},
                "tree": {"entries": [
                    {"path": "src/runtime.py", "type": "blob", "sha": "1" * 40},
                    {"path": "lib/worker.py", "type": "blob", "sha": "2" * 40},
                    {"path": "src/authority.py", "type": "blob", "sha": "3" * 40},
                    {"path": "docs/README.md", "type": "blob", "sha": "4" * 40},
                    {"path": "src/unique.py", "type": "blob", "sha": "5" * 40},
                ]},
            },
        ]
        report = build_overlap_report(records, min_shared=3, min_jaccard=0.1)
        self.assertEqual(report["repository_count"], 2)
        self.assertEqual(report["candidate_pair_count"], 1)
        pair = report["pairs"][0]
        self.assertEqual(pair["shared_code_blob_count"], 3)
        self.assertEqual(pair["same_path_count"], 2)
        self.assertIn("CANDIDATE", pair["classification"])
        self.assertIn("shared blobs do not prove that repositories are duplicates or mirrors", report["not_proven"])

    def test_markdown_and_vendor_paths_are_excluded(self):
        self.assertFalse(is_audited_code_path("README.md"))
        self.assertFalse(is_audited_code_path("vendor/lib/runtime.py"))
        self.assertTrue(is_audited_code_path("src/runtime.py"))

    def test_no_shared_code_produces_no_pairs(self):
        records = [
            {"repository": {"full_name": "a"}, "tree": {"entries": [
                {"path": "a.py", "type": "blob", "sha": "a" * 40}]}},
            {"repository": {"full_name": "b"}, "tree": {"entries": [
                {"path": "b.py", "type": "blob", "sha": "b" * 40}]}},
        ]
        report = build_overlap_report(records)
        self.assertEqual(report["candidate_pair_count"], 0)


if __name__ == "__main__":
    unittest.main()
