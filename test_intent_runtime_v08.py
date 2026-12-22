#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""End-to-end tests for GENESIS v0.8 Intent -> accepted artifact boundary."""
import tempfile
import unittest
from pathlib import Path

from intent_runtime_v08 import execute_intent
from planner_v06 import ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, WorkerRegistry


class RacingArtifactRegistry(ArtifactRegistry):
    """Simulate another run publishing after this run has returned."""
    def __init__(self):
        super().__init__()
        self.snapshot_calls = 0

    def snapshot(self):
        result = super().snapshot()
        self.snapshot_calls += 1
        if self.snapshot_calls == 2:
            foreign = {
                "artifact_id": "foreign-run-artifact",
                "name": "final_movie",
                "content_sha256": "foreign",
                "value": {"sha256": "foreign"},
            }
            result["artifacts"].append(foreign)
            result["latest"]["final_movie"] = "foreign-run-artifact"
        return result


class IntentRuntimeV08Tests(unittest.TestCase):
    def _system(self, qa_status="PASS"):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render", (), ("master_video",), "render"),
            "fixture render",
        )
        catalog.upsert(
            ProcessSpec("independent-qa", ("master_video",), ("qa_report",), "qa"),
            "separate QA worker",
        )
        catalog.upsert(
            ProcessSpec(
                "package", ("master_video", "qa_report"),
                ("final_movie",), "package",
            ),
            "package only after QA",
        )
        workers = WorkerRegistry()
        workers.register(
            "render", lambda _: {"master_video": {"sha256": "video-sha", "uri": "movie.mp4"}},
            version="fixture-render-1",
        )
        workers.register(
            "qa",
            lambda values: {"qa_report": {
                "status": qa_status,
                "subject": values["master_video"]["sha256"],
                "evidence": "independent-fixture",
            }},
            version="fixture-qa-1",
        )
        workers.register(
            "package",
            lambda values: {"final_movie": {
                "master": values["master_video"],
                "qa": values["qa_report"],
            }},
            version="fixture-package-1",
        )
        return catalog, workers


    def test_project_brief_is_an_initial_artifact_consumed_by_workers(self):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("brief-consumer", ("project_brief",), ("final_movie",), "brief-reader"),
            "consume the project brief",
        )
        workers = WorkerRegistry()
        workers.register(
            "brief-reader",
            lambda values: {"final_movie": {
                "work_type": values["project_brief"]["fields"]["work_type"],
                "intent_id": values["project_brief"]["intent_id"],
            }},
            version="brief-reader-1",
        )
        intent = {
            "intent_id": "brief-runtime-001",
            "objective": "Create a short educational film",
            "required_outputs": ["final_movie"],
            "project_brief": {
                "work_type": "educational animation",
                "duration_seconds": 260,
                "technical_specs": {"resolution": "1280x720", "fps": 24},
            },
        }
        with tempfile.TemporaryDirectory() as tmp:
            registry = ArtifactRegistry(Path(tmp) / "registry")
            result = execute_intent(
                intent, catalog, workers, artifacts=registry,
                journal_path=Path(tmp) / "events.jsonl",
            )
        self.assertEqual(result["status"], "ACCEPTED")
        self.assertEqual(result["final_artifacts"]["final_movie"]["value"]["work_type"], "educational animation")
        brief_id = result["evidence"]["project_brief_artifact_id"]
        self.assertTrue(brief_id)
        brief_record = next(x for x in result["run"]["artifacts"]["artifacts"] if x["artifact_id"] == brief_id)
        self.assertEqual(brief_record["value"]["schema"], "GENESIS-PROJECT-BRIEF-0.1")
        self.assertTrue(result["evidence"]["project_brief_sha256"])

    def test_conflicting_project_brief_initial_artifact_is_blocked(self):
        catalog, workers = self._system()
        intent = {
            "intent_id": "brief-conflict-001",
            "objective": "Produce a film",
            "required_outputs": ["final_movie"],
            "project_brief": {"work_type": "animation"},
        }
        result = execute_intent(
            intent, catalog, workers,
            initial_artifacts={"project_brief": {"schema": "untrusted", "fields": {}}},
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["blockers"][0]["kind"], "project_brief_conflict")

    def test_one_call_intent_to_verified_final_artifact(self):
        catalog, workers = self._system()
        intent = {
            "intent_id": "movie-001",
            "objective": "Produce a structurally verified animated film",
            "required_outputs": ["final_movie"],
            "acceptance_criteria": {
                "qa_report": {
                    "type": "object",
                    "required_keys": ["status", "subject", "evidence"],
                    "field_equals": {"status": "PASS"},
                }
            },
        }
        with tempfile.TemporaryDirectory() as tmp:
            registry = ArtifactRegistry(Path(tmp) / "registry")
            result = execute_intent(
                intent, catalog, workers, artifacts=registry,
                journal_path=Path(tmp) / "events.jsonl",
            )
        self.assertEqual(result["status"], "ACCEPTED")
        self.assertIn("final_movie", result["final_artifacts"])
        self.assertEqual(
            [x["status"] for x in result["run"]["tasks"].values()],
            ["ACCEPTED", "ACCEPTED", "ACCEPTED"],
        )
        self.assertTrue(result["evidence"]["run_id"])

    def test_independent_qa_failure_never_promotes_final_artifact(self):
        catalog, workers = self._system(qa_status="FAIL")
        intent = {
            "intent_id": "movie-002",
            "objective": "Reject a defective movie",
            "required_outputs": ["final_movie"],
            "acceptance_criteria": {
                "qa_report": {"type": "object", "field_equals": {"status": "PASS"}}
            },
        }
        result = execute_intent(intent, catalog, workers)
        self.assertNotEqual(result["status"], "ACCEPTED")
        self.assertEqual(result["final_artifacts"], {})
        self.assertIsNone(result["run"]["artifacts"]["latest"].get("final_movie"))


    def test_final_outputs_use_the_runtime_snapshot_not_a_later_registry_read(self):
        catalog, workers = self._system()
        registry = RacingArtifactRegistry()
        result = execute_intent(
            {
                "intent_id": "movie-race",
                "objective": "Bind final outputs to this execution only",
                "required_outputs": ["final_movie"],
                "acceptance_criteria": {
                    "qa_report": {"type": "object", "field_equals": {"status": "PASS"}}
                },
            },
            catalog, workers, artifacts=registry,
        )
        self.assertEqual(result["status"], "ACCEPTED")
        self.assertNotEqual(
            result["final_artifacts"]["final_movie"]["artifact_id"],
            "foreign-run-artifact",
        )
        self.assertEqual(registry.snapshot_calls, 1)

    def test_missing_capability_is_blocked_before_execution(self):
        catalog, workers = self._system()
        workers = WorkerRegistry()
        result = execute_intent(
            {
                "intent_id": "movie-003",
                "objective": "Cannot run without renderer",
                "required_outputs": ["final_movie"],
            },
            catalog, workers,
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIsNone(result["run"])


if __name__ == "__main__":
    unittest.main()
