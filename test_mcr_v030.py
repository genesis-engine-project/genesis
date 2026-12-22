#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import unittest
from pathlib import Path

ROOT=Path(__file__).parent

class MCRv030Tests(unittest.TestCase):
    def test_thirteen_domains_are_present(self):
        text=(ROOT/"docs/assurance/GENESIS_MODEL_CONSISTENCY_REVIEW_v0.3.0.md").read_text(encoding="utf-8")
        self.assertIn("## 3. Thirteen review domains",text)
        self.assertEqual(text.count("| Constitutional Integrity |"),1)
        self.assertIn("| 13 | Source / Configuration / Identifier Integrity |",text)

    def test_review_does_not_claim_source_specific_completion_or_ratification(self):
        text=(ROOT/"docs/assurance/GENESIS_MODEL_CONSISTENCY_REVIEW_v0.3.0.md").read_text(encoding="utf-8")
        self.assertIn("SOURCE-SPECIFIC REVIEW BLOCKED",text)
        self.assertIn("source-specific clause coverage is BLOCKED",text)
        self.assertIn("Constitutional ratification | NOT REQUESTED",text)
        self.assertIn("Implementation authorization by ratification | NOT_GRANTED",text)

    def test_package_schema_is_machine_readable_and_fail_closed(self):
        schema=json.loads((ROOT/"docs/assurance/REVIEW_PACKAGE_MANIFEST.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"],"https://json-schema.org/draft/2020-12/schema")
        self.assertTrue(schema["additionalProperties"] is False)
        self.assertIn("source_baseline_status",schema["required"])
        self.assertIn("BLOCKED",schema["properties"]["tests"]["items"]["properties"]["status"]["enum"])

if __name__=="__main__":
    unittest.main()
