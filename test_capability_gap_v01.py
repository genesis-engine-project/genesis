"""Adversarial tests for intent-driven capability gap discovery."""
import copy
import unittest

from capability_gap_v01 import discover_capability_gaps


INTENT = {
    "intent_id": "intent-1",
    "required_capabilities": ["media.render", "media.qa"],
}


def passed_assessment(subject_sha256="a" * 64, commit_sha="d" * 40):
    return {
        "implementation": "PASS",
        "runtime_use": "OBSERVED",
        "integration": "PASS",
        "reliability": "PASS",
        "security_authority": "PASS",
        "observability": "PASS",
        "acceptance_evidence": "PASS",
        "completion_state": "PASS",
        "owner": "INTEGRATOR",
        "blocker": "none",
        "next_step": "none",
        "acceptance_record": {
            "status": "PASS",
            "producer_id": "worker-1",
            "verifier_id": "witness-1",
            "commit_sha": commit_sha,
            "run_ref": "https://ci.example.invalid/acceptance/1",
            "artifact_sha256": subject_sha256,
        },
    }


REGISTRY = {
    "capabilities": [
        {
            "id": "media.render",
            "implementation_status": "PASS",
            "runtime_use": "OBSERVED",
            "tests": ["test:render-001"],
            "test_evidence": [{
                "test_id":"test:render-001","status":"PASS",
                "run_ref":"https://ci.example.invalid/runs/101",
                "subject_sha256":"a"*64,"commit_sha":"d"*40
            }],
            "target": ["runtime_v06"],
            "limitations": [],
            "source_evidence_ids": ["source:genesis-v05"],
            "completion_assessment": passed_assessment("a"*64,"d"*40),
        },
        {
            "id": "media.qa",
            "implementation_status": "PASS",
            "runtime_use": "OBSERVED",
            "tests": ["test:qa-001"],
            "test_evidence": [{
                "test_id":"test:qa-001","status":"PASS",
                "run_ref":"https://ci.example.invalid/runs/102",
                "subject_sha256":"b"*64,"commit_sha":"d"*40
            }],
            "target": ["visual_qa_v09"],
            "limitations": [],
            "source_evidence_ids": ["source:visual-qa"],
            "completion_assessment": passed_assessment("b"*64,"d"*40),
        },
    ]
}


class CapabilityGapTests(unittest.TestCase):
    def test_missing_intent_id_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "intent_id"):
            discover_capability_gaps({"required_capabilities": ["a"]}, {"capabilities": []})

    def test_satisfied_capabilities_are_dependency_ordered_and_non_executable(self):
        result = discover_capability_gaps(
            INTENT, REGISTRY, dependency_graph={"media.qa": ["media.render"]}
        )
        self.assertEqual(result["summary"]["status"], "PASS")
        self.assertEqual(result["dependency_order"], ["media.render", "media.qa"])
        self.assertFalse(result["execution_authorized"])

    def test_pass_label_without_observed_runtime_and_test_evidence_is_partial(self):
        registry = {"capabilities": [{
            "id": "media.render", "implementation_status": "PASS",
            "runtime_use": "UNKNOWN", "tests": [],
        }]}
        result = discover_capability_gaps(
            {"intent_id": "intent-2", "required_capabilities": ["media.render"]}, registry
        )
        self.assertEqual(result["findings"][0]["status"], "PARTIAL")
        self.assertEqual(result["summary"]["status"], "PARTIAL")
        self.assertEqual(result["summary"]["satisfied"], 0)

    def test_missing_capability_is_absent_and_blocks_readiness(self):
        result = discover_capability_gaps(
            {"intent_id": "intent-3", "required_capabilities": ["media.audio"]},
            {"capabilities": []},
        )
        self.assertEqual(result["findings"][0]["status"], "ABSENT")
        self.assertEqual(result["summary"]["status"], "PARTIAL")

    def test_dependency_closure_includes_transitive_dependencies(self):
        result = discover_capability_gaps(
            {"intent_id": "intent-4", "required_capabilities": ["media.release"]},
            {"capabilities": []},
            dependency_graph={"media.release": ["media.qa"], "media.qa": ["media.render"]},
        )
        self.assertEqual(result["dependency_order"], ["media.render", "media.qa", "media.release"])
        self.assertEqual(result["summary"]["gaps"], 3)

    def test_dependency_cycle_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "dependency cycle"):
            discover_capability_gaps(
                {"intent_id": "intent-5", "required_capabilities": ["a"]},
                {"capabilities": []}, dependency_graph={"a": ["b"], "b": ["a"]},
            )

    def test_non_list_dependency_edges_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "must be a list"):
            discover_capability_gaps(
                {"intent_id": "intent-6", "required_capabilities": ["a"]},
                {"capabilities": []}, dependency_graph={"a": "not-a-list"},
            )

    def test_duplicate_registry_capability_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            discover_capability_gaps(
                {"intent_id": "intent-7", "required_capabilities": ["a"]},
                {"capabilities": [{"id": "a"}, {"id": "a"}]},
            )

    def test_noncanonical_intent_capability_id_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "canonical"):
            discover_capability_gaps(
                {"intent_id": "intent-8", "required_capabilities": [" a "]},
                {"capabilities": []},
            )

    def test_malformed_test_evidence_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "tests"):
            discover_capability_gaps(
                {"intent_id": "intent-9", "required_capabilities": ["a"]},
                {"capabilities": [{
                    "id": "a", "implementation_status": "PASS",
                    "runtime_use": "OBSERVED", "tests": ["", "test-1"],
                }]},
            )

    def test_pass_requires_exact_test_run_commit_and_subject_evidence(self):
        registry = {"capabilities": [{
            "id": "a", "implementation_status": "PASS",
            "runtime_use": "OBSERVED", "tests": ["test-a"],
            "test_evidence": [{
                "test_id": "test-a", "status": "PASS",
                "run_ref": "https://ci.example.invalid/run/1",
                "subject_sha256": "c" * 64, "commit_sha": "c" * 40,
            }],
            "completion_assessment": passed_assessment("c" * 64, "c" * 40),
        }]}
        result = discover_capability_gaps(
            {"intent_id": "intent-10", "required_capabilities": ["a"]}, registry
        )
        self.assertEqual(result["summary"]["status"], "PASS")

    def test_pass_without_one_evidence_record_per_test_is_partial(self):
        registry = {"capabilities": [{
            "id": "a", "implementation_status": "PASS",
            "runtime_use": "OBSERVED", "tests": ["test-a", "test-b"],
            "test_evidence": [{
                "test_id": "test-a", "status": "PASS",
                "run_ref": "https://ci.example.invalid/run/1",
                "subject_sha256": "c" * 64, "commit_sha": "c" * 40,
            }],
            "completion_assessment": passed_assessment("c" * 64, "c" * 40),
        }]}
        result = discover_capability_gaps(
            {"intent_id": "intent-11", "required_capabilities": ["a"]}, registry
        )
        self.assertEqual(result["findings"][0]["status"], "PARTIAL")

    def test_pass_test_evidence_requires_run_and_exact_subject(self):
        registry = {"capabilities": [{
            "id": "a", "implementation_status": "PASS",
            "runtime_use": "OBSERVED", "tests": ["test-a"],
            "test_evidence": [{
                "test_id": "test-a", "status": "PASS",
                "run_ref": "", "subject_sha256": "c" * 64,
                "commit_sha": "c" * 40,
            }],
            "completion_assessment": passed_assessment("c" * 64, "c" * 40),
        }]}
        with self.assertRaisesRegex(ValueError, "requires run_ref"):
            discover_capability_gaps(
                {"intent_id": "intent-12", "required_capabilities": ["a"]}, registry
            )

    def test_pass_test_evidence_requires_commit_sha(self):
        registry = {"capabilities": [{
            "id": "a", "implementation_status": "PASS",
            "runtime_use": "OBSERVED", "tests": ["test-a"],
            "test_evidence": [{
                "test_id": "test-a", "status": "PASS",
                "run_ref": "https://ci.example.invalid/run/1",
                "subject_sha256": "c" * 64,
            }],
            "completion_assessment": passed_assessment("c" * 64, "c" * 40),
        }]}
        with self.assertRaisesRegex(ValueError, "requires a full lowercase commit_sha"):
            discover_capability_gaps(
                {"intent_id": "intent-13", "required_capabilities": ["a"]}, registry
            )

    def test_acceptance_record_must_have_a_distinct_verifier(self):
        registry = copy.deepcopy(REGISTRY)
        record = registry["capabilities"][0]["completion_assessment"]["acceptance_record"]
        record["verifier_id"] = record["producer_id"]
        with self.assertRaisesRegex(ValueError, "distinct producer and verifier"):
            discover_capability_gaps(
                {"intent_id": "intent-14", "required_capabilities": ["media.render"]}, registry
            )

    def test_acceptance_record_must_bind_to_test_commit_and_artifact(self):
        registry = copy.deepcopy(REGISTRY)
        registry["capabilities"][0]["completion_assessment"]["acceptance_record"]["commit_sha"] = "e" * 40
        with self.assertRaisesRegex(ValueError, "does not match test evidence"):
            discover_capability_gaps(
                {"intent_id": "intent-15", "required_capabilities": ["media.render"]}, registry
            )

    def test_registry_assessment_is_required_for_satisfaction(self):
        registry = copy.deepcopy(REGISTRY)
        registry["capabilities"][0].pop("completion_assessment")
        result = discover_capability_gaps(
            {"intent_id": "intent-16", "required_capabilities": ["media.render"]}, registry
        )
        self.assertEqual(result["findings"][0]["status"], "PARTIAL")
        self.assertEqual(result["findings"][0]["blocker"], "completion_assessment_missing")
        self.assertEqual(result["findings"][0]["owner"], "UNASSIGNED")

    def test_any_incomplete_dimension_blocks_even_when_code_and_tests_pass(self):
        registry = copy.deepcopy(REGISTRY)
        registry["capabilities"][0]["completion_assessment"]["integration"] = "UNKNOWN"
        registry["capabilities"][0]["completion_assessment"]["completion_state"] = "PARTIAL"
        result = discover_capability_gaps(
            {"intent_id": "intent-17", "required_capabilities": ["media.render"]}, registry
        )
        self.assertEqual(result["findings"][0]["status"], "PARTIAL")
        self.assertEqual(result["findings"][0]["owner"], "INTEGRATOR")
        self.assertTrue(result["findings"][0]["next_step"])

    def test_pass_summary_with_non_pass_dimension_is_rejected(self):
        registry = copy.deepcopy(REGISTRY)
        registry["capabilities"][0]["completion_assessment"]["integration"] = "UNKNOWN"
        with self.assertRaisesRegex(ValueError, "all six dimensions"):
            discover_capability_gaps(
                {"intent_id": "intent-18", "required_capabilities": ["media.render"]}, registry
            )

    def test_missing_owner_or_next_step_is_rejected(self):
        registry = copy.deepcopy(REGISTRY)
        registry["capabilities"][0]["completion_assessment"]["owner"] = ""
        with self.assertRaisesRegex(ValueError, "owner"):
            discover_capability_gaps(
                {"intent_id": "intent-19", "required_capabilities": ["media.render"]}, registry
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
