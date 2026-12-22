#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Guard source-defined MCR counterexample identities and epistemic status."""
import json
import unittest
from pathlib import Path


REGISTER = Path(__file__).parent / "docs/assurance/CE_MCR_REGISTER.json"


class MCRCounterexampleRegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REGISTER.read_text(encoding="utf-8"))

    def test_first_five_source_counterexamples_keep_exact_identity(self):
        self.assertEqual(
            [record["id"] for record in self.data["records"]],
            [f"CE-MCR-{number:03d}" for number in range(1, 6)],
        )
        self.assertEqual(
            [record["title"] for record in self.data["records"]],
            [
                "Authority Deadlock",
                "Verification Deadlock",
                "Emergency Stop Capture",
                "Recovery Trust Loop",
                "Semantic Compliance Failure",
            ],
        )

    def test_open_designs_are_not_misreported_as_executed_or_failed(self):
        self.assertEqual(self.data["lifecycle"]["designed_status"], "TEST_DESIGNED_IN_DISCUSSION")
        self.assertEqual(self.data["lifecycle"]["execution_status"], "NOT_EXECUTED")
        self.assertEqual(self.data["lifecycle"]["default_verdict"], "OPEN")
        for record in self.data["records"]:
            self.assertEqual(record["status"], "OPEN")
            self.assertEqual(record["actual_test_result"], "NOT_EXECUTED")
            self.assertEqual(record["specified_behavior"], "NOT_ESTABLISHED")
            self.assertEqual(record["evidence"], [])

    def test_later_historical_identifier_conflicts_are_not_silently_resolved(self):
        groups = self.data["historical_id_groups"]
        self.assertEqual(groups["CE-MCR-006..010"]["status"], "HISTORICAL_HYPOTHESES")
        self.assertEqual(groups["CE-MCR-011..013"]["status"], "HISTORICAL_IDENTITIES_PRESERVED")
        self.assertEqual(groups["CE-MCR-014..018"]["status"], "CONFLICTED_ALLOCATION_NOT_CANONICAL")
        self.assertEqual(self.data["audit"]["source_model_section_mapping"], "BLOCKED_UNTIL_22_SECTION_MODEL_BASELINE")
        self.assertEqual(self.data["audit"]["independent_challenge"], "PENDING")


if __name__ == "__main__":
    unittest.main()
