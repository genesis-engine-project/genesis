#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import copy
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
        self.assertEqual(result["completion_assessment_count"], 11)
        self.assertIn("CAP-CORE-001", {item["id"] for item in data["capabilities"]})
        for item in data["capabilities"]:
            assessment = item["completion_assessment"]
            self.assertEqual(assessment["completion_state"], "PARTIAL")
            self.assertTrue(assessment["owner"])
            self.assertTrue(assessment["blocker"])
            self.assertTrue(assessment["next_step"])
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

    def test_completion_pass_requires_all_six_dimensions(self):
        data = json.loads((ROOT / "docs/architecture/CAPABILITY_REGISTRY.json").read_text(encoding="utf-8"))
        item = copy.deepcopy(data["capabilities"][0])
        item["implementation_status"] = "PASS"
        item["runtime_use"] = "OBSERVED"
        item["completion_assessment"].update({
            "implementation": "PASS", "runtime_use": "OBSERVED",
            "integration": "PASS", "reliability": "PASS",
            "security_authority": "UNKNOWN", "observability": "PASS",
            "acceptance_evidence": "PASS", "completion_state": "PASS",
        })
        data["capabilities"] = [item]
        result = validate_registry(data, ROOT)
        self.assertEqual(result["structural_status"], "FAIL")
        self.assertTrue(any("completion_state PASS requires all six dimensions" in item for item in result["errors"]))

    def test_completion_assessment_requires_owner_blocker_and_next_step(self):
        data = json.loads((ROOT / "docs/architecture/CAPABILITY_REGISTRY.json").read_text(encoding="utf-8"))
        data["capabilities"][0]["completion_assessment"]["owner"] = ""
        result = validate_registry(data, ROOT)
        self.assertEqual(result["structural_status"], "FAIL")
        self.assertTrue(any("owner must be non-empty" in item for item in result["errors"]))

    def test_acceptance_evidence_requires_a_distinct_verifier_and_pins(self):
        data = json.loads((ROOT / "docs/architecture/CAPABILITY_REGISTRY.json").read_text(encoding="utf-8"))
        item = data["capabilities"][0]
        assessment = item["completion_assessment"]
        assessment["acceptance_evidence"] = "PASS"
        assessment["acceptance_record"] = {
            "status": "PASS", "producer_id": "worker-1", "verifier_id": "worker-1",
            "commit_sha": "a" * 40, "run_ref": "https://ci.example.invalid/run/1",
            "artifact_sha256": "b" * 64,
        }
        result = validate_registry(data, ROOT)
        self.assertEqual(result["structural_status"], "FAIL")
        self.assertTrue(any("distinct producer and verifier" in item for item in result["errors"]))


    def test_registry_includes_existing_assurance_tests_for_runtime_production_and_witness(self):
        data = json.loads((ROOT / "docs/architecture/CAPABILITY_REGISTRY.json").read_text(encoding="utf-8"))
        by_id = {item["id"]: set(item["tests"]) for item in data["capabilities"]}
        expected = {
            "CAP-RUNTIME-001": {"test_state_reconstruction_v01.py"},
            "CAP-PROD-001": {
                "test_media_adapters_v07.py",
                "test_genesis_pipeline_v07.py",
                "test_media_runtime_bridge_v07.py",
            },
            "CAP-WITNESS-001": {
                "test_visual_qa_v09.py",
                "test_independent_witness_v01.py",
            },
        }
        for capability_id, paths in expected.items():
            self.assertTrue(paths.issubset(by_id[capability_id]), capability_id)
            for path in paths:
                self.assertTrue((ROOT / path).is_file(), path)


if __name__ == "__main__":
    unittest.main()
