"""Regression tests for Core -> Planner initial artifact handoff."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from genesis_core_v09 import execute_genesis
from planner_v06 import ProcessCatalog
from runtime_v06 import WorkerRegistry
from test_genesis_core_v09 import (
    AUTHORITY, AUTHORITY_POLICY, DECREE, DECREE_POLICY, INTENT, NOW,
)


class SeededArtifactPlannerTests(unittest.TestCase):
    def execute_with_plan_probe(self, root, *, intent=INTENT, initial_artifacts=None):
        captured = {}

        def inspect_plan(planner, spec, capabilities):
            captured["initial_artifacts"] = tuple(spec.initial_artifacts)
            return {"status": "BLOCKED", "reason": "test_probe"}

        with patch("genesis_core_v09.DAGPlanner.plan_intent", new=inspect_plan):
            result = execute_genesis(
                intent, ProcessCatalog(), WorkerRegistry(),
                decree=DECREE, decree_policy=DECREE_POLICY,
                decree_signature_verifier=lambda record: record["signature"]["value"] == "signed",
                authority_decision=AUTHORITY, authority_policy=AUTHORITY_POLICY,
                authority_signature_verifier=lambda record: record["signature"]["value"] == "signed",
                journal_path=Path(root) / "events.jsonl",
                artifact_store_path=Path(root) / "artifacts",
                initial_artifacts=initial_artifacts,
                now=NOW,
            )
        return result, captured

    def test_seeded_artifact_names_are_visible_to_planner(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, captured = self.execute_with_plan_probe(
                tmp, initial_artifacts={"source": {"kind": "fixture"}}
            )
        self.assertEqual(captured["initial_artifacts"], ("source",))
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("planning_blocked", result["reason"])

    def test_declared_and_seeded_artifacts_are_merged_without_duplicates(self):
        intent = dict(INTENT, constraints={"initial_artifacts": ["declared", "shared"]})
        with tempfile.TemporaryDirectory() as tmp:
            _, captured = self.execute_with_plan_probe(
                tmp, intent=intent,
                initial_artifacts={"seeded": {"kind": "fixture"}, "shared": {"kind": "fixture"}},
            )
        self.assertEqual(captured["initial_artifacts"], ("declared", "shared", "seeded"))

    def test_non_mapping_seeded_artifacts_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, captured = self.execute_with_plan_probe(tmp, initial_artifacts=["source"])
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("initial_artifacts must be an object", result["reason"])
        self.assertEqual(captured, {})

    def test_empty_seeded_artifact_name_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, captured = self.execute_with_plan_probe(tmp, initial_artifacts={" ": {"kind": "fixture"}})
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("keys must be non-empty strings", result["reason"])
        self.assertEqual(captured, {})


if __name__ == "__main__":
    unittest.main()
