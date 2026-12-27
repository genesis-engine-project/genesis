#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GE-001d.3a-R: non-destructive Core Run recovery probes.

These tests characterize the current boundary; they do not implement recovery.
A replayed projection is not treated as permission to resume execution.
"""
import json
import tempfile
import unittest
from pathlib import Path

from genesis_core_v09 import HashChainedJournal
from state_reconstruction_v01 import reconstruct_state
from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec
from runtime_v06 import ExecutionEngine, NonRetryableWorkerError, WorkerRegistry


class CoreRunRecoveryCharacterizationTests(unittest.TestCase):
    def _single_worker_plan(self, capability="external-effect"):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("effect", (), ("result",), capability, 1),
            "synthetic recovery characterization",
        )
        workers = WorkerRegistry()
        planner = DAGPlanner(catalog)
        plan = planner.plan(
            GoalSpec("ge001d-recovery-probe", ("result",)),
            available_capabilities={capability},
        )
        return catalog, workers, plan

    def test_cr01_disk_journal_reconstructs_original_run_identity(self):
        """A fresh process can replay persisted events and recover the same ID."""
        with tempfile.TemporaryDirectory() as tmp:
            journal_path = Path(tmp) / "run.jsonl"
            original_run_id = "ge001d-cr01-original-run"

            journal = HashChainedJournal(journal_path, original_run_id)
            journal.append(
                "RUN_STARTED",
                {"intent_id": "ge001d-cr01-intent", "required_outputs": ["master"]},
                "genesis-core",
            )
            # Simulate process loss: discard the in-memory journal object.
            del journal

            persisted_events = [
                json.loads(line)
                for line in journal_path.read_text(encoding="utf-8").splitlines()
            ]
            recovered = reconstruct_state(persisted_events)

            self.assertEqual(recovered["status"], "PASS")
            self.assertEqual(recovered["state"]["run_id"], original_run_id)
            self.assertEqual(recovered["state"]["run_status"], "RUNNING")
            self.assertEqual(recovered["external_checkpoint"], "ABSENT")

    def test_existing_journal_is_not_reopenable_for_continuation(self):
        """Current exclusive-create behavior prevents appending after restart."""
        with tempfile.TemporaryDirectory() as tmp:
            journal_path = Path(tmp) / "run.jsonl"
            run_id = "ge001d-cr01-existing-run"

            first_process = HashChainedJournal(journal_path, run_id)
            first_process.append("RUN_STARTED", {"intent_id": "intent"}, "genesis-core")
            del first_process

            with self.assertRaisesRegex(FileExistsError, "refusing to overwrite"):
                HashChainedJournal(journal_path, run_id)

    def test_cr02_worker_crash_after_durable_start_leaves_unconfirmed_effect(self):
        """A crash after the external effect leaves STARTED without task completion."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            journal_path = root / "runtime.jsonl"
            external_state = root / "external-effect.json"
            calls = {"count": 0}
            catalog, workers, plan = self._single_worker_plan()

            def crash_after_effect(_):
                calls["count"] += 1
                external_state.write_text(
                    json.dumps({"effect_id": "effect-001", "state": "EXECUTED"}),
                    encoding="utf-8",
                )
                with external_state.open("rb") as stream:
                    import os
                    os.fsync(stream.fileno())
                # BaseException escapes Runtime's ordinary worker-exception handler,
                # approximating abrupt process loss before TASK_ACCEPTED is appended.
                raise SystemExit("simulated abrupt worker/process termination")

            workers.register("external-effect", crash_after_effect)
            engine = ExecutionEngine(catalog, workers, journal_path=journal_path)

            with self.assertRaises(SystemExit):
                engine.execute(plan, max_retries=0, run_id="ge001d-cr02-run")

            events = [
                json.loads(line)
                for line in journal_path.read_text(encoding="utf-8").splitlines()
            ]
            names = [event["event"] for event in events]
            self.assertEqual(names[:3], ["RUN_STARTED", "TASK_QUEUED", "TASK_STARTED"])
            self.assertNotIn("TASK_ACCEPTED", names)
            self.assertNotIn("TASK_FAILED", names)
            self.assertEqual(calls["count"], 1)
            self.assertEqual(json.loads(external_state.read_text())["state"], "EXECUTED")

            # Constructing a fresh Runtime does not itself replay the worker.
            fresh_workers = WorkerRegistry()
            fresh_engine = ExecutionEngine(catalog, fresh_workers, journal_path=journal_path)
            self.assertIsNotNone(fresh_engine)
            self.assertEqual(calls["count"], 1)
            self.assertEqual(
                [json.loads(line)["event"] for line in journal_path.read_text().splitlines()],
                names,
            )

    def test_cr03_external_effect_knowledge_is_not_encoded_by_runtime_failure(self):
        """Independent external truth can differ while Runtime records only FAILED."""
        cases = (
            ("confirmed-executed", {"state": "EXECUTED"}, "EXECUTED"),
            ("confirmed-not-executed", {"state": "NOT_EXECUTED"}, "NOT_EXECUTED"),
            ("unavailable", None, "UNKNOWN"),
        )
        for label, external_record, expected_knowledge in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                journal_path = root / "runtime.jsonl"
                external_state = root / "external-state.json"
                calls = {"count": 0}
                catalog, workers, plan = self._single_worker_plan()

                def ambiguous_worker(_, record=external_record):
                    calls["count"] += 1
                    if record is not None:
                        external_state.write_text(json.dumps(record), encoding="utf-8")
                    # The worker cannot safely retry; this exception alone does not
                    # establish whether the external action happened.
                    raise NonRetryableWorkerError("external outcome requires independent reconciliation")

                workers.register("external-effect", ambiguous_worker)
                run = ExecutionEngine(
                    catalog, workers, journal_path=journal_path
                ).execute(plan, max_retries=3, run_id=f"ge001d-cr03-{label}")

                if external_record is None:
                    observed_knowledge = "UNKNOWN"
                    self.assertFalse(external_state.exists())
                else:
                    observed_knowledge = json.loads(
                        external_state.read_text(encoding="utf-8")
                    )["state"]

                self.assertEqual(observed_knowledge, expected_knowledge)
                self.assertEqual(calls["count"], 1)
                self.assertEqual(run["tasks"]["effect"]["status"], "FAILED")
                self.assertEqual(run["status"], "FAILED")
                events = [
                    json.loads(line)
                    for line in journal_path.read_text(encoding="utf-8").splitlines()
                ]
                terminal = [event for event in events if event["event"].startswith("TASK_")
                            and event["event"] not in {"TASK_QUEUED", "TASK_STARTED"}]
                self.assertEqual([event["event"] for event in terminal], ["TASK_FAILED"])

                # Characterization verdict: Runtime's FAILED label collapses
                # three distinct external-world knowledge states into one value.
                self.assertEqual(terminal[0]["status"], "FAILED")


if __name__ == "__main__":
    unittest.main()
