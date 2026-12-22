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
        first = [record for record in self.data["records"] if record["id"] <= "CE-MCR-005"]
        self.assertEqual([r["id"] for r in first], [f"CE-MCR-{n:03d}" for n in range(1, 6)])
        self.assertEqual([r["title"] for r in first], [
            "Authority Deadlock", "Verification Deadlock", "Emergency Stop Capture",
            "Recovery Trust Loop", "Semantic Compliance Failure",
        ])

    def test_historical_scenarios_006_to_013_are_recorded_not_adjudicated(self):
        ids = {r["id"] for r in self.data["records"]}
        self.assertTrue({f"CE-MCR-{n:03d}" for n in range(1, 14)}.issubset(ids))
        for record in self.data["records"]:
            self.assertEqual(record["status"], "OPEN")
            if record["id"] == "CE-MCR-005":
                self.assertEqual(
                    record["actual_test_result"],
                    "EXPECTED_BEHAVIOR_CONFIRMED_IN_CI; INDEPENDENT_CHALLENGE_PENDING",
                )
                self.assertEqual(len(record["execution_records"]), 1)
                execution = record["execution_records"][0]
                self.assertEqual(execution["commit_sha"], "3c82c9aeb8fa6f49a37e53ddd6a53b960222472b0199e074248ab2eba9f2e176")
                self.assertEqual(execution["observed"]["technical_runtime"], "ACCEPTED")
                self.assertEqual(execution["observed"]["release_decision"], "HOLD")
                self.assertIn("not an independent", execution["execution_scope"])
            else:
                self.assertEqual(record["actual_test_result"], "NOT_EXECUTED")
                self.assertEqual(record["evidence"], [])
        self.assertEqual(self.data["historical_id_groups"]["CE-MCR-011..013"]["status"],
                         "HISTORICAL_IDENTITIES_PRESERVED_WITH_LATER_COLLISION_PROPOSALS")

    def test_014_to_018_remain_proposals_until_historical_reconciliation(self):
        proposals = self.data["proposed_unassigned_scenarios"]
        self.assertEqual([x["id"] for x in proposals], [f"CE-MCR-{n:03d}" for n in range(14, 19)])
        self.assertTrue(all(x["status"] == "RESERVED_PENDING_RECONCILIATION" for x in proposals))
        self.assertEqual(self.data["audit"]["historical_identifier_reconciliation"], "BLOCKED")
        self.assertEqual(self.data["audit"]["independent_challenge"], "PENDING")


if __name__ == "__main__":
    unittest.main()
