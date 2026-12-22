#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import unittest
from pathlib import Path

from validate_capability_registry import validate_registry

ROOT = Path.cwd()


class CapabilityRegistryTests(unittest.TestCase):
    def test_committed_registry_has_unique_ids_and_resolvable_references(self):
        data = json.loads((ROOT / "docs/architecture/CAPABILITY_REGISTRY.json").read_text(encoding="utf-8"))
        result = validate_registry(data, ROOT)
        self.assertEqual(result["structural_status"], "PASS", result["errors"])
        self.assertEqual(result["capability_count"], 11)
        self.assertEqual(result["unique_ids"], 11)
        self.assertIn("CAP-CORE-001", {item["id"] for item in data["capabilities"]})
        self.assertEqual(result["scope_status"], "PARTIAL")

    def test_duplicate_capability_ids_fail(self):
        data = {
            "schema": "genesis.capability-registry", "schema_version": "0.1.0",
            "capabilities": [
                {"id": "CAP-X", "name": "x", "domain": "x", "target": [],
                 "source_candidates": [], "implementation_status": "PARTIAL",
                 "runtime_use": "UNKNOWN", "tests": [], "provenance": "missing.md",
                 "limitations": []},
                {"id": "CAP-X", "name": "y", "domain": "y", "target": [],
                 "source_candidates": [], "implementation_status": "PARTIAL",
                 "runtime_use": "UNKNOWN", "tests": [], "provenance": "missing.md",
                 "limitations": []},
            ],
        }
        result = validate_registry(data, ROOT)
        self.assertEqual(result["structural_status"], "FAIL")
        self.assertIn("capability IDs must be unique", result["errors"])

    def test_pass_without_tests_or_runtime_use_fails(self):
        data = {
            "schema": "genesis.capability-registry", "schema_version": "0.1.0",
            "capabilities": [{
                "id": "CAP-X", "name": "x", "domain": "x", "target": [],
                "source_candidates": [], "implementation_status": "PASS",
                "runtime_use": "NOT_ESTABLISHED", "tests": [], "provenance": "docs/provenance/index.md",
                "limitations": [],
            }],
        }
        result = validate_registry(data, ROOT)
        self.assertEqual(result["structural_status"], "FAIL")
        self.assertTrue(any("PASS requires tests" in item for item in result["errors"]))


if __name__ == "__main__":
    unittest.main()
