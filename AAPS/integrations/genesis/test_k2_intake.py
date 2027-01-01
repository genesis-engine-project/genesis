import hashlib
import unittest

from AAPS.integrations.genesis.k2_preregistration import validate_k2_preregistration
from AAPS.integrations.genesis.test_k2_preregistration import PROTOCOL_TEXT, registration
from AAPS.integrations.genesis.k2_intake import IntakeError, validate_k2_intake


def intake():
    return {
        "schema": "protohuman.k2-intake",
        "schema_version": "0.1.0",
        "intake_id": "intake-001",
        "attempt_id": "A1",
        "unit_ref": "immutable://observer-a/unit-001",
        "selected_by": "observer-A",
        "selected_at": "2026-12-27T10:00:00Z",
        "screened_by": "observer-A",
        "screened_at": "2026-12-27T10:05:00Z",
        "screening_outcome": "PASS",
        "screening_reason": "All frozen screening-only fields present.",
        "screening_snapshot_sha256": hashlib.sha256(b"screening snapshot").hexdigest(),
        "analysis_started_at": "2026-12-27T10:06:00Z",
        "analysis_material_refs": ["immutable://observer-a/full-discussion"],
    }


class K2IntakeTests(unittest.TestCase):
    def validate(self, data):
        return validate_k2_intake(registration(), data, protocol_text=PROTOCOL_TEXT, screening_snapshot_text="screening snapshot")

    def test_valid_a_fixed_screened_unit_is_accepted(self):
        result = self.validate(intake())
        self.assertEqual(result["intake_status"], "SCREENED-PASS")
        self.assertTrue(result["validated_constraints"]["selected_by_matches_registered_observer_a_id"])
        self.assertTrue(result["validated_constraints"]["screening_snapshot_matches_exact_bytes"])
        self.assertEqual(len(result["assurance_limitations"]), 4)
        self.assertTrue(any("cannot prove" in item for item in result["assurance_limitations"]))
        self.assertNotIn("authority", result)

    def test_only_observer_a_may_select(self):
        data = intake()
        data["selected_by"] = "observer-B"
        with self.assertRaisesRegex(IntakeError, "only Observer A"):
            self.validate(data)

    def test_selection_cannot_precede_frozen_registration(self):
        data = intake()
        data["selected_at"] = "2026-12-27T08:59:00Z"
        data["screened_at"] = "2026-12-27T09:05:00Z"
        data["analysis_started_at"] = "2026-12-27T09:06:00Z"
        with self.assertRaisesRegex(IntakeError, "before the preregistration is frozen"):
            self.validate(data)

    def test_screening_must_follow_selection(self):
        data = intake()
        data["screened_at"] = "2026-12-27T09:59:00Z"
        with self.assertRaisesRegex(IntakeError, "cannot precede"):
            self.validate(data)

    def test_analysis_must_follow_screening(self):
        data = intake()
        data["analysis_started_at"] = "2026-12-27T10:04:00Z"
        with self.assertRaisesRegex(IntakeError, "cannot begin before"):
            self.validate(data)

    def test_failed_screen_cannot_enter_analysis(self):
        data = intake()
        data["screening_outcome"] = "FAIL"
        data["analysis_started_at"] = None
        data["analysis_material_refs"] = []
        self.assertEqual(self.validate(data)["intake_status"], "SCREENED-FAIL")
        data["analysis_started_at"] = "2026-12-27T10:06:00Z"
        with self.assertRaisesRegex(IntakeError, "must not enter"):
            self.validate(data)

    def test_indeterminate_screen_is_preserved_not_relabelled(self):
        data = intake()
        data["screening_outcome"] = "INDETERMINATE"
        data["analysis_started_at"] = None
        data["analysis_material_refs"] = []
        self.assertEqual(self.validate(data)["intake_status"], "SCREENED-INDETERMINATE")

    def test_attempt_must_be_preregistered(self):
        data = intake()
        data["attempt_id"] = "A4"
        with self.assertRaisesRegex(IntakeError, "not part"):
            self.validate(data)

    def test_snapshot_digest_must_match_exact_screening_bytes(self):
        data = intake()
        data["screening_snapshot_sha256"] = hashlib.sha256(b"different bytes").hexdigest()
        with self.assertRaisesRegex(IntakeError, "does not match exact"):
            self.validate(data)

    def test_snapshot_digest_must_be_sha256(self):
        data = intake()
        data["screening_snapshot_sha256"] = "not-a-digest"
        with self.assertRaisesRegex(IntakeError, "64 hexadecimal"):
            self.validate(data)


if __name__ == "__main__":
    unittest.main()
