#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Guard stable constitutional-review identifiers and non-ratification status."""
import json
import unittest
from pathlib import Path


class ConstitutionalReviewRegisterTests(unittest.TestCase):
    def test_mcr_identifiers_are_preserved_without_inventing_009_to_011(self):
        data = json.loads((Path(__file__).parent / "docs/assurance/MCR_REGISTER.json").read_text(encoding="utf-8"))
        self.assertEqual([x["id"] for x in data["records"]], [
            "MCR-001", "MCR-002", "MCR-003", "MCR-004", "MCR-005", "MCR-006",
            "MCR-007", "MCR-008", "MCR-012", "MCR-013", "MCR-014", "MCR-015",
            "MCR-016", "MCR-017", "MCR-018",
        ])
        self.assertEqual(data["reserved_ids"], ["MCR-009", "MCR-010", "MCR-011"])
        self.assertEqual(data["ci_invariants"]["ids"], [
            "CI-001", "CI-002", "CI-003", "CI-004", "CI-005", "CI-006", "CI-007", "CI-008",
        ])
        self.assertEqual(data["ci_invariants"]["status"], "CANDIDATE_NOT_RATIFIED")

    def test_review_is_not_misreported_as_complete_or_authorized(self):
        data = json.loads((Path(__file__).parent / "docs/assurance/MCR_REGISTER.json").read_text(encoding="utf-8"))
        self.assertEqual(data["review"]["source_baseline"], "NOT_ESTABLISHED")
        self.assertEqual(data["review"]["ratification"], "NOT_REQUESTED")
        self.assertEqual(data["review"]["implementation_authorization"], "NOT_GRANTED")
        self.assertEqual(data["audit_status"], "AUDIT_INCOMPLETE")
        self.assertEqual({x["id"] for x in data["reserved_records"]}, {"MCR-009", "MCR-010", "MCR-011"})
        self.assertEqual(data["subclause_history"]["MCR-012.11"]["status"], "CONFLICTED_NOT_CANONICAL")
        self.assertEqual(data["subclause_history"]["MCR-012.12"]["status"], "CONFLICTED_NOT_CANONICAL")
        self.assertEqual(data["subclause_history"]["MCR-012.13"]["status"], "CONFLICTED_NOT_CANONICAL")


if __name__ == "__main__":
    unittest.main()
