#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Adversarial tests for the GENESIS Research Case contract."""
import unittest

from research_case_v01 import (
    append_decision, sha256_value, validate_protocol, validate_research_case,
    verify_decision_journal,
)

PROTOCOL = {
    "schema": "genesis.research-protocol", "schema_version": "0.1.0",
    "protocol_id": "proto-v1", "version": "1.0",
    "research_question": "Which explanation best accounts for the observed conflict?",
    "scope": "bounded case study", "unit_of_analysis": "documented conflict",
    "registered_at": "2026-12-27T10:00:00Z", "frozen": True,
    "inclusion_criteria": ["public primary record exists"],
    "exclusion_criteria": ["insufficient source provenance"],
}
FROZEN = validate_protocol(PROTOCOL)
SOURCE = {
    "source_id": "src-1", "uri": "https://example.org/record",
    "retrieved_at": "2026-12-27T10:01:00Z", "sha256": "a" * 64,
    "publisher": "Example Archive",
}
CASE = {
    "schema": "genesis.research-case", "schema_version": "0.1.0",
    "case_id": "case-001", "protocol_id": "proto-v1",
    "protocol_sha256": FROZEN["protocol_sha256"],
    "scope": "bounded case study", "conflict": "competing claims over action",
    "selection": "INCLUDED", "selection_rule": "public primary record exists",
    "selection_reason": "record and date verified",
    "selection_proposed_by": "selector-A", "screened_by": "screening-agent",
    "screened_at": "2026-12-27T10:01:30Z",
    "actors": [
        {"actor_id": "party-a", "role": "decision proposer", "affected_subjects": ["participants"]},
        {"actor_id": "party-b", "role": "challenger", "affected_subjects": ["participants"]},
    ],
    "reversibility": {
        "consequences": "decision may be revised", "assessment": "partially reversible",
        "uncertainty": "long-term effects not fully observable",
    },
    "cost_bearer": "participants affected by the decision",
    "provenance": {
        "theory_version": "1.2", "protocol_version": "1.0",
        "analyst_id": "analyst-1", "created_at": "2026-12-27T10:02:00Z",
    },
    "source_refs": [SOURCE],
    "hypotheses": [
        {"hypothesis_id": "h1", "statement": "Explanation A", "proponent": "analyst-a",
         "status": "HYPOTHESIS", "discriminators": ["observation X"]},
        {"hypothesis_id": "h2", "statement": "Explanation B", "proponent": "analyst-b",
         "status": "HYPOTHESIS", "discriminators": ["observation Y"]},
    ],
    "blind_spots": ["unobserved third-party account"],
    "dissent": ["the case may not instantiate the target construct"],
    "disconfirmers": ["independent record contradicts both accounts"],
    "source_independence": {"assessment": "UNKNOWN", "dependency_notes": ["shared archive lineage not checked"]},
    "analyst_id": "analyst-1", "reviewer_id": "reviewer-2",
    "created_at": "2026-12-27T10:02:00Z", "epistemic_status": "HYPOTHESIS",
}

class ResearchProtocolTests(unittest.TestCase):
    def test_frozen_protocol_is_bound_to_content(self):
        self.assertEqual(validate_protocol(PROTOCOL)["protocol_sha256"], FROZEN["protocol_sha256"])

    def test_unfrozen_protocol_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "frozen"):
            validate_protocol(dict(PROTOCOL, frozen=False))

    def test_protocol_hash_tampering_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            validate_protocol(dict(PROTOCOL, protocol_sha256="0" * 64))

    def test_timezone_is_mandatory(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            validate_protocol(dict(PROTOCOL, registered_at="2026-12-27T10:00:00"))

class ResearchCaseTests(unittest.TestCase):
    def validate(self, case=None, protocol=None):
        return validate_research_case(case or CASE, protocol or FROZEN)

    def test_valid_case_is_bound_to_frozen_protocol(self):
        result = self.validate()
        self.assertEqual(result["case_id"], "case-001")
        self.assertEqual(len(result["case_sha256"]), 64)

    def test_protocol_drift_is_rejected(self):
        changed = validate_protocol(dict(PROTOCOL, version="1.1"))
        with self.assertRaisesRegex(ValueError, "exact frozen protocol"):
            self.validate(protocol=changed)

    def test_missing_actors_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "actors"):
            self.validate(dict(CASE, actors=[]))

    def test_missing_reversibility_is_rejected(self):
        case = dict(CASE)
        case.pop("reversibility")
        with self.assertRaisesRegex(ValueError, "reversibility"):
            self.validate(case)

    def test_provenance_must_match_case_analyst(self):
        case = dict(CASE, provenance=dict(CASE["provenance"], analyst_id="other"))
        with self.assertRaisesRegex(ValueError, "must match"):
            self.validate(case)

    def test_single_hypothesis_is_rejected(self):
        case = dict(CASE, hypotheses=CASE["hypotheses"][:1])
        with self.assertRaisesRegex(ValueError, "two competing"):
            self.validate(case)

    def test_missing_dissent_is_rejected(self):
        case = dict(CASE, dissent=[])
        with self.assertRaisesRegex(ValueError, "dissent"):
            self.validate(case)

    def test_missing_blind_spots_is_rejected(self):
        case = dict(CASE, blind_spots=[])
        with self.assertRaisesRegex(ValueError, "blind_spots"):
            self.validate(case)

    def test_analyst_cannot_review_self(self):
        case = dict(CASE, reviewer_id="analyst-1")
        with self.assertRaisesRegex(ValueError, "cannot independently"):
            self.validate(case)

    def test_unknown_source_independence_is_valid_but_explicit(self):
        self.assertEqual(self.validate()["source_independence"]["assessment"], "UNKNOWN")

    def test_invalid_source_independence_is_rejected(self):
        case = dict(CASE, source_independence={"assessment": "INDEPENDENT", "dependency_notes": []})
        with self.assertRaisesRegex(ValueError, "must be ASSESSED"):
            self.validate(case)

    def test_missing_source_digest_is_rejected(self):
        source = dict(SOURCE)
        source.pop("sha256")
        case = dict(CASE, source_refs=[source])
        with self.assertRaisesRegex(ValueError, "sha256"):
            self.validate(case)

    def test_excluded_case_does_not_accept_substantive_hypotheses(self):
        case = dict(CASE, selection="EXCLUDED", hypotheses=[])
        case["selection_reason"] = "fails preregistered inclusion rule"
        case.pop("blind_spots")
        case.pop("dissent")
        case.pop("disconfirmers")
        self.assertEqual(self.validate(case)["selection"], "EXCLUDED")

    def test_indeterminate_case_requires_reason(self):
        case = dict(CASE, selection="INDETERMINATE", hypotheses=[])
        case.pop("blind_spots")
        case.pop("dissent")
        case.pop("disconfirmers")
        with self.assertRaisesRegex(ValueError, "uncertainty_reason"):
            self.validate(case)

    def test_empirical_status_requires_data_and_method(self):
        case = dict(CASE, epistemic_status="EMPIRICALLY-TESTED")
        with self.assertRaisesRegex(ValueError, "data_refs"):
            self.validate(case)

    def test_unknown_source_independence_blocks_empirical_promotion(self):
        case = dict(CASE, epistemic_status="EMPIRICALLY-TESTED",
                    data_refs=["data://raw-observations"], method_ref="method://protocol")
        with self.assertRaisesRegex(ValueError, "UNKNOWN cannot be promoted"):
            self.validate(case)

    def test_assessed_source_independence_allows_structural_empirical_status(self):
        case = dict(CASE, epistemic_status="EMPIRICALLY-TESTED",
                    data_refs=["data://raw-observations"], method_ref="method://protocol",
                    source_independence={"assessment": "ASSESSED", "dependency_notes": ["lineage reviewed"]})
        result = self.validate(case)
        self.assertEqual(result["epistemic_status"], "EMPIRICALLY-TESTED")

    def test_empirical_status_requires_included_case(self):
        case = dict(CASE, selection="EXCLUDED", hypotheses=[], epistemic_status="EMPIRICALLY-TESTED",
                    data_refs=["data://1"], method_ref="method://1")
        case.pop("blind_spots")
        case.pop("dissent")
        case.pop("disconfirmers")
        with self.assertRaisesRegex(ValueError, "included case"):
            self.validate(case)

    def test_case_hash_tampering_is_rejected(self):
        case = dict(CASE, case_sha256="0" * 64)
        with self.assertRaisesRegex(ValueError, "case_sha256"):
            self.validate(case)

class DecisionJournalTests(unittest.TestCase):
    def test_append_and_verify_chain(self):
        first = append_decision([], decision_id="d1", actor_id="selector",
            action="INCLUDE", subject_sha256="a" * 64, rationale="rule satisfied",
            occurred_at="2026-12-27T10:00:00Z")
        second = append_decision([first], decision_id="d2", actor_id="reviewer",
            action="CHALLENGE", subject_sha256="b" * 64, rationale="source lineage uncertain",
            occurred_at="2026-12-27T10:01:00Z")
        self.assertEqual(verify_decision_journal([first, second])["status"], "PASS")

    def test_subject_reference_must_be_sha256_on_append(self):
        with self.assertRaisesRegex(ValueError, "64-character SHA-256"):
            append_decision([], decision_id="d1", actor_id="selector",
                action="INCLUDE", subject_sha256="not-a-digest", rationale="rule satisfied",
                occurred_at="2026-12-27T10:00:00Z")

    def test_rehashed_entry_with_invalid_subject_digest_is_rejected(self):
        first = append_decision([], decision_id="d1", actor_id="selector",
            action="INCLUDE", subject_sha256="a" * 64, rationale="rule satisfied",
            occurred_at="2026-12-27T10:00:00Z")
        malformed = dict(first, subject_sha256="not-a-digest")
        malformed["entry_sha256"] = sha256_value({
            key: value for key, value in malformed.items() if key != "entry_sha256"
        })
        self.assertEqual(verify_decision_journal([malformed])["status"], "FAIL")

    def test_modified_entry_is_detected(self):
        first = append_decision([], decision_id="d1", actor_id="selector",
            action="INCLUDE", subject_sha256="a" * 64, rationale="rule satisfied",
            occurred_at="2026-12-27T10:00:00Z")
        changed = dict(first, rationale="rewritten rationale")
        self.assertEqual(verify_decision_journal([changed])["status"], "FAIL")

    def test_reordered_or_missing_entry_is_detected(self):
        first = append_decision([], decision_id="d1", actor_id="selector",
            action="INCLUDE", subject_sha256="a" * 64, rationale="rule satisfied",
            occurred_at="2026-12-27T10:00:00Z")
        second = append_decision([first], decision_id="d2", actor_id="reviewer",
            action="CHALLENGE", subject_sha256="b" * 64, rationale="lineage uncertain",
            occurred_at="2026-12-27T10:01:00Z")
        self.assertEqual(verify_decision_journal([second])["status"], "FAIL")

    def test_append_refuses_existing_invalid_journal(self):
        malformed = [{"schema": "wrong", "sequence": 0}]
        with self.assertRaisesRegex(ValueError, "cannot append to invalid journal"):
            append_decision(malformed, decision_id="d2", actor_id="selector",
                action="EXCLUDE", subject_sha256="b" * 64, rationale="second",
                occurred_at="2026-12-27T10:01:00Z")

    def test_verifier_rejects_duplicate_ids_even_when_chain_is_rehashed(self):
        first = append_decision([], decision_id="d1", actor_id="selector",
            action="INCLUDE", subject_sha256="a" * 64, rationale="first",
            occurred_at="2026-12-27T10:00:00Z")
        second = append_decision([first], decision_id="d2", actor_id="selector",
            action="EXCLUDE", subject_sha256="b" * 64, rationale="second",
            occurred_at="2026-12-27T10:01:00Z")
        duplicate = dict(second, decision_id="d1")
        body = {key: value for key, value in duplicate.items() if key != "entry_sha256"}
        duplicate["entry_sha256"] = sha256_value(body)
        self.assertEqual(
            verify_decision_journal([first, duplicate])["status"],
            "FAIL",
        )

    def test_duplicate_decision_id_is_rejected(self):
        first = append_decision([], decision_id="d1", actor_id="selector",
            action="INCLUDE", subject_sha256="a" * 64, rationale="rule satisfied",
            occurred_at="2026-12-27T10:00:00Z")
        with self.assertRaisesRegex(ValueError, "already exists"):
            append_decision([first], decision_id="d1", actor_id="reviewer",
                action="CHALLENGE", subject_sha256="b" * 64, rationale="duplicate",
                occurred_at="2026-12-27T10:01:00Z")

if __name__ == "__main__":
    unittest.main()
