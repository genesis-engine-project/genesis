import copy
import hashlib
import unittest

from AAPS.integrations.genesis.k2_preregistration import (
    PreregistrationError,
    validate_k2_preregistration,
)


PROTOCOL_TEXT = '# Frozen K2+ protocol fixture\nExact bytes used by this test.\n'


def registration():
    return {
        "schema": "protohuman.k2-preregistration",
        "schema_version": "0.1.0",
        "registration_id": "k2-cycle-001",
        "protocol_ref": "corpus/Проточеловек/Пакет документов испытательного цикла.md",
        "protocol_sha256": hashlib.sha256(PROTOCOL_TEXT.encode("utf-8")).hexdigest(),
        "frozen": True,
        "frozen_at": "2026-12-27T09:00:00Z",
        "observer_a_id": "observer-A",
        "observer_b_id": "observer-B",
        "selection_criteria_ref": "K2+ frozen protocol §4",
        "unit_of_analysis": "one closed RfC discussion",
        "window_start": "2012-01-01T00:00:00Z",
        "window_end": "2015-01-01T00:00:00Z",
        "search_boundaries": {
            "domains": ["domain-a", "domain-b", "domain-c"],
            "namespaces": ["RfC", "Archive"],
            "tools": ["tool-a"],
            "access_channels": ["public-web", "archive-export", "public-api"],
            "selection_methods": ["query-set-a", "query-set-b", "query-set-c"],
        },
        "exhaustion_rule": "Stop at the frozen end date after all listed domains and namespaces are queried once.",
        "search_tooling_description": "Tool versions and query syntax are recorded in the search log.",
        "observer_b_prior_exposure": {
            "known_materials": ["previously disclosed RfC material"],
            "known_searches": ["prior independent web search"],
            "known_outcomes": ["one known closing date"],
            "limitations": ["training-corpus exposure is incompletely traceable"],
        },
        "observer_b_preselection_actions": [],
        "screening_before_analysis": True,
        "attempts": [
            {"attempt_id": "A1", "domain": "domain-a", "namespace": "RfC", "tool": "tool-a", "access_channel": "public-web",
             "selection_method": "query-set-a", "replacement_allowed": False},
            {"attempt_id": "A2", "domain": "domain-b", "namespace": "Archive", "tool": "tool-a", "access_channel": "archive-export",
             "selection_method": "query-set-b", "replacement_allowed": False},
            {"attempt_id": "A3", "domain": "domain-c", "namespace": "RfC", "tool": "tool-a", "access_channel": "public-api",
             "selection_method": "query-set-c", "replacement_allowed": False},
        ],
    }


class K2PreregistrationTests(unittest.TestCase):
    def test_valid_preregistration_is_accepted(self):
        result = validate_k2_preregistration(registration(), protocol_text=PROTOCOL_TEXT)
        self.assertTrue(result["frozen"])
        self.assertEqual(len(result["attempts"]), 3)
        self.assertTrue(result["authority"]["no_post_hoc_boundary_changes"])

    def test_observer_a_and_b_must_be_distinct(self):
        data = registration()
        data["observer_b_id"] = data["observer_a_id"]
        with self.assertRaisesRegex(PreregistrationError, "must be distinct roles"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)

    def test_protocol_hash_must_match_exact_frozen_text(self):
        data = registration()
        with self.assertRaisesRegex(PreregistrationError, "does not match"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT + "tampered")

    def test_requires_freeze_before_search(self):
        data = registration()
        data["frozen"] = False
        with self.assertRaisesRegex(PreregistrationError, "frozen"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)

    def test_freeze_timestamp_is_mandatory(self):
        data = registration()
        data.pop("frozen_at")
        with self.assertRaisesRegex(PreregistrationError, "frozen_at"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)

    def test_observer_b_must_not_search_before_a_registration(self):
        data = registration()
        data["observer_b_preselection_actions"] = ["search candidates"]
        with self.assertRaisesRegex(PreregistrationError, "observer B must not search"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)

    def test_exactly_three_distinct_attempt_conditions(self):
        data = registration()
        data["attempts"][2] = dict(data["attempts"][1], attempt_id="A3")
        with self.assertRaisesRegex(PreregistrationError, "must differ"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)

    def test_namespace_only_difference_does_not_count_as_independent_attempt(self):
        data = registration()
        data["attempts"][2] = dict(data["attempts"][0], attempt_id="A3", namespace="Archive")
        with self.assertRaisesRegex(PreregistrationError, "must differ"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)

    def test_attempt_cannot_escape_preregistered_search_boundaries(self):
        data = registration()
        data["attempts"][0]["domain"] = "unregistered-domain"
        with self.assertRaisesRegex(PreregistrationError, "outside frozen search boundaries"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)

    def test_selection_method_must_be_preregistered(self):
        data = registration()
        data["attempts"][1]["selection_method"] = "unregistered-method"
        with self.assertRaisesRegex(PreregistrationError, "outside frozen search boundaries"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)

    def test_failed_attempt_cannot_be_replaced(self):
        data = registration()
        data["attempts"][0]["replacement_allowed"] = True
        with self.assertRaisesRegex(PreregistrationError, "must not be replaced"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)

    def test_search_window_must_be_ordered_and_timezone_aware(self):
        data = registration()
        data["window_end"] = "2011-01-01T00:00:00Z"
        with self.assertRaisesRegex(PreregistrationError, "after start"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)

    def test_screening_must_precede_analysis(self):
        data = registration()
        data["screening_before_analysis"] = False
        with self.assertRaisesRegex(PreregistrationError, "before substantive analysis"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)

    def test_observer_b_exposure_is_explicit(self):
        data = registration()
        data["observer_b_prior_exposure"]["limitations"] = []
        with self.assertRaisesRegex(PreregistrationError, "limitations must be explicit"):
            validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)

    def test_input_is_not_mutated(self):
        data = registration()
        before = copy.deepcopy(data)
        validate_k2_preregistration(data, protocol_text=PROTOCOL_TEXT)
        self.assertEqual(data, before)


if __name__ == "__main__":
    unittest.main()
