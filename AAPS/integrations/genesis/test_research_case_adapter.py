import copy
import unittest

from AAPS.integrations.genesis.research_case_adapter import (
    ResearchAdapterError,
    build_research_observation,
    build_distributed_exercise_observation,
)
from test_research_case_v01 import CASE, FROZEN, PROTOCOL
from research_case_v01 import validate_research_case
from test_protohuman_distributed_exercise_v01 import BASE as EXERCISE
from protohuman_distributed_exercise_v01 import digest, handoff_source_payload


class ResearchCaseAdapterTests(unittest.TestCase):
    def test_projects_valid_case_without_promoting_status(self):
        protocol = copy.deepcopy(PROTOCOL)
        case = copy.deepcopy(CASE)
        result = build_research_observation(protocol, case, source_ref="git:abc123")
        self.assertEqual(result["schema"], "aaps.genesis-research-observation")
        self.assertEqual(result["mode"], "read_only")
        self.assertEqual(result["epistemic_status"], "HYPOTHESIS")
        self.assertEqual(result["source"]["protocol_sha256"], FROZEN["protocol_sha256"])
        self.assertEqual(result["source"]["case_id"], CASE["case_id"])
        self.assertEqual(len(result["hypotheses"]), 2)
        self.assertEqual(result["source_independence"]["assessment"], "UNKNOWN")
        self.assertEqual(result["actors"], CASE["actors"])
        self.assertEqual(result["reversibility"], CASE["reversibility"])
        self.assertEqual(result["cost_bearer"], CASE["cost_bearer"])
        self.assertEqual(result["provenance"], CASE["provenance"])
        self.assertTrue(result["authority"]["no_epistemic_status_promotion"])
        self.assertTrue(result["authority"]["no_source_mutation"])

    def test_distinct_reviewer_id_does_not_claim_independence(self):
        case = copy.deepcopy(CASE)
        case["reviewer_id"] = "reviewer-B"
        result = build_research_observation(PROTOCOL, case, source_ref="git:abc123")
        self.assertTrue(result["review"]["reviewer_distinct_from_analyst"])
        self.assertEqual(
            result["review"]["independence_status"],
            "NOT_ESTABLISHED_BY_ID_DIFFERENCE",
        )
        self.assertNotIn("independent_reviewed", result["review"])

    def test_inputs_are_not_mutated(self):
        protocol = copy.deepcopy(PROTOCOL)
        case = copy.deepcopy(CASE)
        protocol_before = copy.deepcopy(protocol)
        case_before = copy.deepcopy(case)
        build_research_observation(protocol, case, source_ref="git:abc123")
        self.assertEqual(protocol, protocol_before)
        self.assertEqual(case, case_before)

    def test_rejects_protocol_drift(self):
        protocol = dict(PROTOCOL, version="unfrozen-drift")
        with self.assertRaises(ResearchAdapterError):
            build_research_observation(protocol, CASE, source_ref="git:abc123")

    def test_rejects_empty_source_locator(self):
        with self.assertRaisesRegex(ResearchAdapterError, "source_ref"):
            build_research_observation(PROTOCOL, CASE, source_ref=" ")

    def test_rejects_invalid_case_before_projection(self):
        case = dict(CASE, hypotheses=CASE["hypotheses"][:1])
        with self.assertRaisesRegex(ResearchAdapterError, "two competing"):
            build_research_observation(PROTOCOL, case, source_ref="git:abc123")

    def test_preserves_excluded_case_without_inventing_hypotheses(self):
        case = dict(CASE, selection="EXCLUDED", hypotheses=[])
        case.pop("blind_spots")
        case.pop("dissent")
        case.pop("disconfirmers")
        case["selection_reason"] = "fails frozen inclusion rule"
        result = build_research_observation(PROTOCOL, case, source_ref="git:abc123")
        self.assertEqual(result["selection"], "EXCLUDED")
        self.assertEqual(result["hypotheses"], [])

    def test_empirical_status_cannot_bypass_contract(self):
        case = dict(CASE, epistemic_status="EMPIRICALLY-TESTED",
                    data_refs=["data://observations"], method_ref="method://protocol")
        with self.assertRaisesRegex(ResearchAdapterError, "UNKNOWN cannot be promoted"):
            build_research_observation(PROTOCOL, case, source_ref="git:abc123")


    def test_projects_distributed_exercise_bound_to_exact_case_and_protocol(self):
        exercise = copy.deepcopy(EXERCISE)
        validated_case = validate_research_case(CASE, FROZEN)
        exercise["protocol_sha256"] = FROZEN["protocol_sha256"]
        exercise["case_sha256"] = validated_case["case_sha256"]
        # The source package hash covers protocol/case bindings too; recompute
        # it after binding this fixture to the validated Research Case.
        exercise["handoff"]["source_exercise_sha256"] = digest(handoff_source_payload(exercise))
        result = build_distributed_exercise_observation(
            PROTOCOL, CASE, exercise, source_ref="git:abc123"
        )
        self.assertEqual(result["mode"], "read_only")
        self.assertEqual(result["distributed_exercise"]["exercise_id"], EXERCISE["exercise_id"])
        self.assertEqual(
            result["distributed_exercise"]["authority"],
            "SUPPLEMENTAL_EVIDENCE_ONLY_NO_STATUS_PROMOTION",
        )
        self.assertEqual(result["epistemic_status"], CASE["epistemic_status"])

    def test_distributed_exercise_cannot_be_replayed_against_another_case(self):
        exercise = copy.deepcopy(EXERCISE)
        validated_case = validate_research_case(CASE, FROZEN)
        exercise["protocol_sha256"] = FROZEN["protocol_sha256"]
        exercise["case_sha256"] = validated_case["case_sha256"]
        exercise["case_sha256"] = "d" * 64
        with self.assertRaisesRegex(ResearchAdapterError, "case_sha256"):
            build_distributed_exercise_observation(
                PROTOCOL, CASE, exercise, source_ref="git:abc123"
            )

    def test_distributed_exercise_cannot_be_replayed_against_another_protocol(self):
        exercise = copy.deepcopy(EXERCISE)
        validated_case = validate_research_case(CASE, FROZEN)
        exercise["protocol_sha256"] = "e" * 64
        exercise["case_sha256"] = validated_case["case_sha256"]
        with self.assertRaisesRegex(ResearchAdapterError, "protocol_sha256"):
            build_distributed_exercise_observation(
                PROTOCOL, CASE, exercise, source_ref="git:abc123"
            )


if __name__ == "__main__":
    unittest.main()
