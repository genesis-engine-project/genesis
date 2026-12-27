#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Adversarial tests for the two-model / successor-handoff exercise contract."""
import unittest
from protohuman_distributed_exercise_v01 import validate_exercise, digest, handoff_source_payload

BASE = {
    "schema": "genesis.protohuman-distributed-exercise", "schema_version": "0.1.0",
    "exercise_id": "synthetic-001", "task": "classify a disputed reversible decision",
    "created_at": "2026-12-27T12:00:00Z",
    "protocol_sha256": "b" * 64, "case_sha256": "c" * 64,
    "agents": [
        {"agent_id": "model-A", "model_statement": "Rule A applies", "prediction": "outcome X",
         "evidence_basis": "record set A"},
        {"agent_id": "model-B", "model_statement": "Rule B applies", "prediction": "outcome Y",
         "evidence_basis": "record set B"},
    ],
    "conflict": {"incompatibility": "A and B imply incompatible actions",
                 "shared_observation": "same event record", "unresolved_question": "which condition governs?"},
    "distinction": {"distinction_id": "d-1", "axis": "reversibility under delayed harm",
                    "author_id": "model-C", "scope": "bounded synthetic cases",
                    "prediction": "reversible cases separate from irreversible cases",
                    "disconfirming_result": "both classes produce same outcome",
                    "tests": [{"procedure": "apply preregistered case matrix",
                               "expected_observation": "class separation",
                               "failure_condition": "no separation"}]},
    "validation_result": {"status": "INCONCLUSIVE", "evidence_ref": "fixture://synthetic",
                          "limitations": ["synthetic fixture only", "no external validity claim"]},
    "handoff": {"from_id": "model-C", "to_id": "successor-D",
                "source_exercise_sha256": "a" * 64, "decision": "REJECT",
                "rationale": "successor disputes scope and retains right to re-evaluate",
                "decided_at": "2026-12-27T12:05:00Z", "rejection_preserves_source": True},
}

BASE["handoff"]["source_exercise_sha256"] = digest(handoff_source_payload(BASE))

class ExerciseContractTests(unittest.TestCase):
    def test_valid_synthetic_exercise(self):
        result = validate_exercise(BASE)
        self.assertEqual(len(result["exercise_sha256"]), 64)

    def test_same_agent_cannot_supply_both_models(self):
        record = {**BASE, "agents": [BASE["agents"][0], BASE["agents"][0]]}
        with self.assertRaisesRegex(ValueError, "distinct"):
            validate_exercise(record)

    def test_missing_conflict_is_rejected(self):
        record = {k: v for k, v in BASE.items() if k != "conflict"}
        with self.assertRaisesRegex(ValueError, "conflict"):
            validate_exercise(record)

    def test_distinction_must_be_authored_outside_initial_pair(self):
        distinction = {**BASE["distinction"], "author_id": "model-A"}
        with self.assertRaisesRegex(ValueError, "distinct from the two"):
            validate_exercise({**BASE, "distinction": distinction})

    def test_distinction_requires_falsifiable_test(self):
        distinction = {**BASE["distinction"], "tests": []}
        with self.assertRaisesRegex(ValueError, "at least one test"):
            validate_exercise({**BASE, "distinction": distinction})

    def test_successor_can_reject_and_preserve_inherited_source(self):
        result = validate_exercise(BASE)
        self.assertEqual(result["handoff"]["decision"], "REJECT")
        self.assertTrue(result["handoff"]["rejection_preserves_source"])

    def test_rejection_without_source_preservation_is_rejected(self):
        handoff = {**BASE["handoff"], "rejection_preserves_source": False}
        with self.assertRaisesRegex(ValueError, "preserve"):
            validate_exercise({**BASE, "handoff": handoff})

    def test_handoff_predecessor_must_be_distinction_author(self):
        handoff = {**BASE["handoff"], "from_id": "unrelated-actor"}
        with self.assertRaisesRegex(ValueError, "from_id must match"):
            validate_exercise({**BASE, "handoff": handoff})

    def test_successor_must_be_outside_proposing_group(self):
        handoff = {**BASE["handoff"], "to_id": "model-B"}
        with self.assertRaisesRegex(ValueError, "outside the proposing group"):
            validate_exercise({**BASE, "handoff": handoff})

    def test_unknown_or_unrun_validation_is_not_promoted(self):
        result = {**BASE["validation_result"], "status": "NOT_RUN"}
        validated = validate_exercise({**BASE, "validation_result": result})
        self.assertEqual(validated["validation_result"]["status"], "NOT_RUN")

    def test_handoff_source_hash_must_match_exact_pre_handoff_payload(self):
        handoff = {**BASE["handoff"], "source_exercise_sha256": "f" * 64}
        with self.assertRaisesRegex(ValueError, "does not match the pre-handoff"):
            validate_exercise({**BASE, "handoff": handoff})

    def test_handoff_timestamp_must_be_after_creation(self):
        handoff = {**BASE["handoff"], "decided_at": "2026-12-26T12:05:00Z"}
        with self.assertRaisesRegex(ValueError, "cannot precede"):
            validate_exercise({**BASE, "handoff": handoff})

    def test_tampering_with_declared_hash_is_rejected(self):
        record = {**BASE, "exercise_sha256": "0" * 64}
        with self.assertRaisesRegex(ValueError, "does not match"):
            validate_exercise(record)

if __name__ == "__main__":
    unittest.main()
