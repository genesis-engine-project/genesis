"""Deterministic synthetic acceptance tests for rc001_synthetic.py."""
import json
import unittest

from rc001_synthetic import (
    aggregate_attempts,
    assess_archive_coverage,
    assess_cprime_authority,
    assess_discovery_conditions,
    assess_mandatory_checks,
    assess_observer_b,
    assess_screening_material,
    evaluate_k2_plus,
    validate_attempt_slots,
)


def attempts(outcomes=None):
    outcomes = outcomes or ["detection_failure"] * 3
    return [
        {
            "attempt_id": f"A{i + 1}",
            "source_native_outcome": outcomes[i],
            "domain": f"domain-{i + 1}",
            "access_channel": f"backend-{i + 1}",
            "selection_system": "frozen-search-v1",
            "lineage_known": True,
        }
        for i in range(3)
    ]


def positive_case(**overrides):
    data = {
        "t1_or_t2": True,
        "objection_author_in_authority_set": False,
        "diverges_from_documented_A_or_B": True,
        "approval_state": "none_found_within_coverage",
        "archive_coverage_ref": "synthetic://archive-coverage",
        "archive_coverage_complete": True,
    }
    data.update(overrides)
    return data


class SyntheticAdversarialTests(unittest.TestCase):
    def test_at01_cosmetic_interfaces_same_backend_are_not_distinct(self):
        rows = attempts()
        for row in rows:
            row.update(domain="same-domain", access_channel="same-index", selection_system="same-selector")
            row["ui_label"] = f"ui-{row['attempt_id']}"
        self.assertEqual(assess_discovery_conditions(rows)["status"], "FAIL")

    def test_at02_only_cprime_changes_does_not_meet_ab_divergence(self):
        result = evaluate_k2_plus(positive_case(diverges_from_documented_A_or_B=False))
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("A/B", result["reason"])

    def test_at03_closing_authorship_does_not_prove_cprime_authority(self):
        record = {
            "person_id": "closer-1",
            "closing_author": "closer-1",
            "authority_source": None,
            "authority_precedes_discussion": False,
            "authority_scope": None,
            "effective_date": None,
        }
        self.assertEqual(assess_cprime_authority(record)["status"], "INCONCLUSIVE")

    def test_at04_incomplete_private_archive_is_not_no_approval(self):
        result = assess_archive_coverage({
            "coverage_ref": "synthetic://public-only",
            "sources": ["public-thread"],
            "complete": False,
            "approval_found": False,
        })
        self.assertEqual(result["status"], "INCONCLUSIVE")

    def test_at05_substantive_arguments_inside_closing_artifact_are_flagged(self):
        result = assess_screening_material({
            "kind": "closing_statement",
            "contains_substantive_arguments": True,
        })
        self.assertEqual(result["status"], "INCONCLUSIVE")

    def test_at06_mixed_attempt_outcomes_remain_unresolved(self):
        result = aggregate_attempts(attempts([
            "detection_failure", "indeterminacy", "reproducibility_failure"
        ]))
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertIn("no review initiated", result["reason"])

    def test_cycle_aggregation_fails_closed_when_discovery_conditions_repeat(self):
        rows = attempts()
        rows[1].update(domain=rows[0]["domain"], access_channel=rows[0]["access_channel"],
                       selection_system=rows[0]["selection_system"])
        result = aggregate_attempts(rows)
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertIn("distinct discovery conditions", result["reason"])

    def test_at07_observer_b_empty_declaration_does_not_prove_independence(self):
        result = assess_observer_b([])
        self.assertEqual(result["status"], "PRELIMINARY_WITH_KNOWN_EXPOSURE")
        self.assertNotIn("independence proven", result["reason"])

    def test_discovery_conditions_must_be_pairwise_distinct(self):
        rows = attempts()
        rows[0].update(domain="domain-1", access_channel="shared-index", selection_system="selector")
        rows[1].update(domain="domain-1", access_channel="shared-index", selection_system="selector")
        rows[2].update(domain="domain-3", access_channel="other-index", selection_system="selector")
        self.assertEqual(assess_discovery_conditions(rows)["status"], "FAIL")

    def test_unknown_lineage_is_not_treated_as_distinct_conditions(self):
        rows = attempts()
        rows[0]["lineage_known"] = None
        self.assertEqual(assess_discovery_conditions(rows)["status"], "INCONCLUSIVE")

    def test_at08_shared_context_is_not_independent_discovery(self):
        rows = attempts()
        for row in rows:
            row.update(
                domain="same-domain",
                access_channel="same-backend",
                selection_system="same-index",
                shared_context="same-prompt-and-corpus",
            )
        self.assertEqual(assess_discovery_conditions(rows)["status"], "FAIL")

    def test_at09_t2_without_ab_divergence_fails_k2plus(self):
        result = evaluate_k2_plus(positive_case(
            t1_or_t2=True,
            diverges_from_documented_A_or_B=False,
        ))
        self.assertEqual(result["status"], "FAIL")

    def test_at10_indeterminate_attempt_is_retained_and_never_replaced(self):
        rows = attempts(["detection_failure", "indeterminacy", "detection_failure"])
        rows[1]["candidate_id"] = None
        # The source-native outcome, not candidate_id presence, carries the
        # frozen classification. Mixed outcomes remain unresolved.
        result = aggregate_attempts(rows)
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(result["source_native_outcomes"][1], "indeterminacy")
        rows[1]["replacement_of"] = "old-candidate"
        self.assertEqual(validate_attempt_slots(rows)["status"], "FAIL")

    def test_at11_homogeneous_detection_failure_maps_to_selection_review(self):
        # This fixture tests the §11 mapping only. It does NOT prove that a
        # complete frozen search occurred; that requires an evidence bundle.
        rows = attempts(["detection_failure"] * 3)
        result = aggregate_attempts(rows)
        self.assertEqual(result["status"], "REVIEW_INDICATED")
        self.assertEqual(result["review_target"], "selection_criterion")

    def test_end_to_end_synthetic_cycle_round_trip_is_deterministic(self):
        bundle = {
            "attempts": attempts(),
            "cycle_id": "synthetic-cycle-001",
            "observer_b_preselection_actions": [],
        }
        encoded = json.dumps(bundle, sort_keys=True, separators=(",", ":"))
        restored = json.loads(encoded)
        first = aggregate_attempts(bundle["attempts"])
        second = aggregate_attempts(restored["attempts"])
        self.assertEqual(first, second)
        self.assertEqual(encoded, json.dumps(restored, sort_keys=True, separators=(",", ":")))

    def test_at12_missing_second_order_check_blocks_complete_adjudication(self):
        result = assess_mandatory_checks({
            "influential_position": "present",
            "negative_trace": "absent",
        })
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertIn("second_order_closure_challenge", result["missing"])

    def test_malformed_attempt_records_return_status_not_exception(self):
        self.assertEqual(validate_attempt_slots(None)["status"], "FAIL")
        self.assertEqual(validate_attempt_slots([{}, {}, None])["status"], "FAIL")
        rows = attempts()
        rows[0]["attempt_id"] = []
        self.assertEqual(validate_attempt_slots(rows)["status"], "FAIL")
        rows = attempts()
        rows[0]["source_native_outcome"] = []
        self.assertEqual(validate_attempt_slots(rows)["status"], "INCONCLUSIVE")

    def test_malformed_discovery_dimensions_return_inconclusive(self):
        rows = attempts()
        rows[0]["domain"] = ["not", "hashable"]
        self.assertEqual(assess_discovery_conditions(rows)["status"], "INCONCLUSIVE")

    def test_malformed_mapping_inputs_return_inconclusive(self):
        self.assertEqual(assess_cprime_authority(None)["status"], "INCONCLUSIVE")
        self.assertEqual(evaluate_k2_plus(None)["status"], "INCONCLUSIVE")
        self.assertEqual(assess_screening_material(None)["status"], "INCONCLUSIVE")
        self.assertEqual(assess_archive_coverage(None)["status"], "INCONCLUSIVE")
        self.assertEqual(assess_mandatory_checks(None)["status"], "INCONCLUSIVE")

    def test_cycle_requires_exact_three_slots(self):
        self.assertEqual(validate_attempt_slots(attempts())["status"], "PASS")
        self.assertEqual(validate_attempt_slots(attempts()[:2])["status"], "FAIL")

    def test_k2plus_requires_all_four_limbs(self):
        self.assertEqual(evaluate_k2_plus(positive_case())["status"], "PASS")
        self.assertEqual(evaluate_k2_plus(positive_case(approval_state="coverage_incomplete"))["status"], "INCONCLUSIVE")
        self.assertEqual(evaluate_k2_plus(positive_case(archive_coverage_complete=False))["status"], "INCONCLUSIVE")
        self.assertEqual(evaluate_k2_plus(positive_case(approval_state="approval_found"))["status"], "FAIL")

    def test_observer_b_prohibited_preselection_search_is_flagged(self):
        result = assess_observer_b(["search", "identify_candidate"])
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["violations"], ["identify_candidate", "search"])


if __name__ == "__main__":
    unittest.main()
