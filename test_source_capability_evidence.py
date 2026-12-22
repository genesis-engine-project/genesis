#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import copy
import json
import unittest
from pathlib import Path

from validate_source_capability_evidence import validate_source_evidence

ROOT = Path.cwd()


class SourceCapabilityEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = json.loads((ROOT / "docs/migration/SOURCE_CAPABILITY_EVIDENCE.json").read_text(encoding="utf-8"))
        cls.registry = json.loads((ROOT / "docs/architecture/CAPABILITY_REGISTRY.json").read_text(encoding="utf-8"))

    def test_committed_source_evidence_is_pinned_and_cross_referenced(self):
        result = validate_source_evidence(self.evidence, self.registry, ROOT)
        self.assertEqual(result["structural_status"], "PASS", result["errors"])
        self.assertEqual(result["record_count"], 19)
        self.assertEqual(result["unique_ids"], 19)
        self.assertGreaterEqual(result["source_blob_pin_count"], 60)\n        self.assertGreaterEqual(result["source_commit_pin_count"], 19)
        self.assertGreaterEqual(result["registry_referenced_ids"], 19)
        self.assertEqual(result["scope_status"], "PARTIAL")

    def test_duplicate_source_ids_fail(self):
        evidence = copy.deepcopy(self.evidence)
        evidence["records"].append(copy.deepcopy(evidence["records"][0]))
        result = validate_source_evidence(evidence, self.registry, ROOT)
        self.assertEqual(result["structural_status"], "FAIL")
        self.assertIn("source evidence IDs must be unique", result["errors"])

    def test_missing_blob_sha_fails(self):
        evidence = copy.deepcopy(self.evidence)
        evidence["records"][0]["evidence"][0].pop("blob_sha")
        result = validate_source_evidence(evidence, self.registry, ROOT)
        self.assertEqual(result["structural_status"], "FAIL")
        self.assertTrue(any("full Git blob SHA" in item for item in result["errors"]))

    def test_invalid_source_commit_fails(self):
        evidence = copy.deepcopy(self.evidence)
        evidence["records"][0]["source_commit"] = "main"
        result = validate_source_evidence(evidence, self.registry, ROOT)
        self.assertEqual(result["structural_status"], "FAIL")
        self.assertTrue(any("source_commit" in item for item in result["errors"]))

    def test_unknown_registry_reference_fails(self):
        registry = copy.deepcopy(self.registry)
        registry["capabilities"][0]["source_evidence_ids"].append("SRC-NOT-FOUND")
        result = validate_source_evidence(self.evidence, registry, ROOT)
        self.assertEqual(result["structural_status"], "FAIL")
        self.assertTrue(any("unknown source evidence id" in item for item in result["errors"]))

    def test_scope_never_claims_full_audit(self):
        result = validate_source_evidence(self.evidence, self.registry, ROOT)
        self.assertEqual(result["scope_status"], "PARTIAL")
        self.assertIn("does not prove source behavior", result["scope_note"])\n        self.assertIn("does not retrieve remote Git objects", result["scope_note"])


if __name__ == "__main__":
    unittest.main()
