import copy
import unittest

from AAPS.integrations.genesis.k2_reconstruction import ReconstructionError, validate_k2_reconstruction


def packet():
    return {
        "schema": "protohuman.k2-reconstruction", "schema_version": "0.1.0",
        "unit_ref": "immutable://observer-a/unit-001", "analyst_id": "observer-B",
        "screening_snapshot_sha256": "a" * 64,
        "full_material_refs": ["immutable://unit/full"], "archive_refs": ["immutable://archive/closure"],
        "observer_b_prior_exposure": ["training exposure incompletely traceable"],
        "actors": [
            {"id": "non-holder", "role": "objector", "authority_category": "NONE"},
            {"id": "holder", "role": "closing participant", "authority_category": "A"},
        ],
        "objections": [
            {"id": "o1", "content": "first distinct objection", "author_id": "non-holder", "disposition": "rejected"},
            {"id": "o2", "content": "second distinct objection", "author_id": "non-holder", "disposition": "accepted"},
        ],
        "decisions": [
            {"id": "d1", "decision": "initial closure", "decision_maker_id": "holder", "position_before": "reject"},
            {"id": "d2", "decision": "revised closure", "decision_maker_id": "holder", "position_before": "reject"},
        ],
        "links": [
            {"objection_id": "o1", "decision_id": "d1", "relationship": "considered", "evidence_refs": ["src:1"]},
            {"objection_id": "o2", "decision_id": "d1", "relationship": "considered", "evidence_refs": ["src:2"]},
            {"objection_id": "o2", "decision_id": "d2", "relationship": "cited in closing", "evidence_refs": ["src:3"]},
        ],
        "influence_assessments": [
            {"id": "ia1", "objection_id": "o2", "level": "T1", "prior_approval": "NO",
             "outcome_diverges": "YES", "rationale": "closing statement cites the objection and changes outcome",
             "evidence_refs": ["src:3"]},
        ],
        "checks": {
            "influential_position": {"status": "PRESENT", "evidence_ref": "src:4", "rationale": "initial holder position recorded"},
            "second_order_review": {"status": "PRESENT", "evidence_ref": "src:5", "rationale": "closure review route exists"},
            "negative_trace": {"status": "PRESENT", "evidence_ref": "src:6", "rationale": "rejected alternatives remain visible"},
        },
        "causal_attribution": "NOT_ESTABLISHED",
    }


def intake():
    return {"intake_status": "SCREENED-PASS", "unit_ref": "immutable://observer-a/unit-001",
            "screening_snapshot_sha256": "a" * 64, "observer_b_id": "observer-B"}


class K2ReconstructionTests(unittest.TestCase):
    def validate(self, data=None, handoff=None):
        return validate_k2_reconstruction(handoff or intake(), data or packet(), observer_b_id="observer-B")

    def test_t1_positive_witness_does_not_require_causal_attribution(self):
        result = self.validate()
        self.assertEqual(result["k2_assessment"], "POSITIVE_WITNESS")
        self.assertEqual(result["causal_attribution"], "NOT_ESTABLISHED")
        self.assertFalse(result["causal_attribution_required_for_k2"])

    def test_t3_never_counts_as_positive(self):
        data = packet()
        data["influence_assessments"][0].update(level="T3", evidence_refs=["src:3"])
        self.assertEqual(self.validate(data)["k2_assessment"], "INFLUENCE_NOT_ESTABLISHED")

    def test_authorised_objector_cannot_be_counted_as_k2_plus(self):
        data = packet()
        data["actors"][0]["authority_category"] = "B"
        self.assertEqual(self.validate(data)["k2_assessment"], "NO_T1_T2_WITNESS_IN_THIS_UNIT")

    def test_missing_false_positive_check_blocks_positive_status(self):
        data = packet()
        data["checks"]["negative_trace"]["status"] = "UNAVAILABLE"
        self.assertEqual(self.validate(data)["k2_assessment"], "INDETERMINATE")

    def test_prior_approval_blocks_positive_k2(self):
        data = packet()
        data["influence_assessments"][0]["prior_approval"] = "YES"
        self.assertEqual(self.validate(data)["k2_assessment"], "NO_T1_T2_WITNESS_IN_THIS_UNIT")

    def test_unknown_prior_approval_is_indeterminate(self):
        data = packet()
        data["influence_assessments"][0]["prior_approval"] = "UNKNOWN"
        self.assertEqual(self.validate(data)["k2_assessment"], "INDETERMINATE")

    def test_many_to_many_links_are_preserved(self):
        result = self.validate()
        self.assertEqual(len(result["links"]), 3)
        self.assertTrue(result["authority"]["many_to_many_links_preserved"])

    def test_unknown_link_target_is_rejected(self):
        data = packet()
        data["links"][0]["decision_id"] = "missing"
        with self.assertRaisesRegex(ReconstructionError, "unknown objection or decision"):
            self.validate(data)

    def test_non_pass_intake_cannot_be_analysed(self):
        with self.assertRaisesRegex(ReconstructionError, "SCREENED-PASS"):
            self.validate(handoff={"intake_status": "SCREENED-FAIL"})

    def test_unit_and_screening_snapshot_must_match(self):
        data = packet()
        data["screening_snapshot_sha256"] = "b" * 64
        with self.assertRaisesRegex(ReconstructionError, "digest must carry through"):
            self.validate(data)

    def test_t1_requires_evidence(self):
        data = packet()
        data["influence_assessments"][0]["evidence_refs"] = []
        with self.assertRaisesRegex(ReconstructionError, "T1/T2 requires"):
            self.validate(data)

    def test_causal_claim_requires_separate_evidence(self):
        data = packet()
        data["causal_attribution"] = "ESTABLISHED"
        with self.assertRaisesRegex(ReconstructionError, "separate evidence"):
            self.validate(data)

    def test_inputs_are_not_mutated(self):
        data = packet()
        before = copy.deepcopy(data)
        self.validate(data)
        self.assertEqual(data, before)

    def test_reconstruction_must_be_by_preregistered_observer_b(self):
        data = packet()
        data["analyst_id"] = "someone-else"
        with self.assertRaisesRegex(ReconstructionError, "Observer B"):
            self.validate(data)


if __name__ == "__main__":
    unittest.main()
