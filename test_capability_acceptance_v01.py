#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import copy
import unittest

from capability_acceptance_v01 import (
    evaluate_capability_passport, SCHEMA, VERSION,
)

DIGEST = "a" * 64
PASSPORT = {
    "schema": SCHEMA, "schema_version": VERSION,
    "capability_id": "CAP-TEST-001", "capability_name": "test capability",
    "source_repository": "rtynbirf/example", "source_commit_sha": "b" * 40,
    "source_path": "src/worker.py", "source_file_hashes": [
        {"path": "src/worker.py", "git_blob_sha": "c" * 40}],
    "license": {"spdx": "MIT", "review_status": "PASS",
                "evidence_refs": ["license://review/1"]},
    "original_contract_id": "source.worker.v1",
    "original_contract": {"version": "1.0.0", "sha256": "d" * 64,
                          "compatibility_status": "PASS",
                          "evidence_refs": ["contract://source/1"]},
    "target_contract_id": "genesis.worker.v1",
    "target_contract": {"version": "1.0.0", "sha256": "e" * 64,
                        "compatibility_status": "PASS",
                        "evidence_refs": ["contract://target/1"]},
    "target_path": "workers/test_worker.py", "target_commit_sha": "f" * 40,
    "target_file_hashes": [{"path": "workers/test_worker.py", "sha256": DIGEST}],
    "implementation_version": "1.0.0", "producer_id": "builder-1",
    "test_suite": {"status": "PASS", "suite_ref": "ci://suite/1",
                   "run_sha": "1" * 40, "positive_cases": 1,
                   "negative_cases": 1, "boundary_cases": 1,
                   "mutation_cases": 1, "failure_injection_cases": 1,
                   "evidence_refs": ["ci://evidence/1"]},
    "recovery_test": {"status": "PASS", "scenario": "process-kill-and-replay",
                      "evidence_refs": ["recovery://evidence/1"]},
    "runtime_use": {"status": "PASS", "run_ref": "run://1",
                    "subject_sha256": DIGEST, "evidence_refs": ["run://trace/1"]},
    "independent_verifier": {"verifier_id": "witness-1", "status": "PASS",
                             "subject_sha256": DIGEST,
                             "evidence_refs": ["witness://1"]},
    "threat_model": {"status": "PASS", "review_ref": "threat://review/1"},
    "rollback": {"status": "PASS", "test_ref": "rollback://test/1"},
    "known_limitations": ["fixture only"], "observed_result": "PASS",
    "admission_status": "NOT_ADMITTED",
}


class CapabilityPassportGateTests(unittest.TestCase):
    def test_complete_passport_is_ready_but_never_admitted(self):
        result = evaluate_capability_passport(PASSPORT)
        self.assertEqual(result["status"], "READY_FOR_INDEPENDENT_ACCEPTANCE")
        self.assertFalse(result["admission_granted"])
        self.assertEqual(result["error_count"], 0)
        self.assertEqual(len(result["passport_sha256"]), 64)

    def test_missing_recovery_evidence_blocks(self):
        passport = copy.deepcopy(PASSPORT)
        passport["recovery_test"]["status"] = "NOT_RUN"
        result = evaluate_capability_passport(passport)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("recovery_test.status" in e for e in result["errors"]))

    def test_self_verification_blocks(self):
        passport = copy.deepcopy(PASSPORT)
        passport["independent_verifier"]["verifier_id"] = passport["producer_id"]
        result = evaluate_capability_passport(passport)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("differ from producer" in e for e in result["errors"]))

    def test_verifier_must_bind_exact_target_digest(self):
        passport = copy.deepcopy(PASSPORT)
        passport["independent_verifier"]["subject_sha256"] = "9" * 64
        result = evaluate_capability_passport(passport)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("must bind to a listed target" in e for e in result["errors"]))

    def test_license_and_rollback_are_mandatory(self):
        passport = copy.deepcopy(PASSPORT)
        passport["license"]["review_status"] = "UNKNOWN"
        passport["rollback"]["status"] = "NOT_RUN"
        result = evaluate_capability_passport(passport)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("license.review_status" in e for e in result["errors"]))
        self.assertTrue(any("rollback.status" in e for e in result["errors"]))

    def test_admission_cannot_be_smuggled_through_pre_gate(self):
        passport = copy.deepcopy(PASSPORT)
        passport["admission_status"] = "ADMITTED"
        result = evaluate_capability_passport(passport)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["admission_granted"])

    def test_duplicate_source_paths_and_invalid_git_sha_block(self):
        passport = copy.deepcopy(PASSPORT)
        passport["source_file_hashes"].append(copy.deepcopy(passport["source_file_hashes"][0]))
        passport["source_commit_sha"] = "main"
        result = evaluate_capability_passport(passport)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("duplicate path" in e for e in result["errors"]))
        self.assertTrue(any("source_commit_sha" in e for e in result["errors"]))

    def test_input_is_not_mutated(self):
        passport = copy.deepcopy(PASSPORT)
        before = copy.deepcopy(passport)
        evaluate_capability_passport(passport)
        self.assertEqual(passport, before)


if __name__ == "__main__":
    unittest.main()
