#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Runtime execution, provenance, retries, cache and recovery tests."""
import json
import tempfile
import threading
import unittest
from unittest.mock import patch
from pathlib import Path

from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry


class TestRuntimeV06(unittest.TestCase):
    def setUp(self):
        self.catalog = ProcessCatalog()
        self.catalog.upsert(
            ProcessSpec("research", (), ("science_card",), "research", 1),
            "register research",
        )
        self.catalog.upsert(
            ProcessSpec("write", ("science_card",), ("screenplay",), "writing", 1),
            "register writer",
        )
        self.catalog.upsert(
            ProcessSpec("storyboard", ("screenplay",), ("storyboard",), "visual", 1),
            "register storyboard",
        )
        self.catalog.upsert(
            ProcessSpec("voice", ("screenplay",), ("voice_track",), "audio", 1),
            "register voice",
        )
        self.catalog.upsert(
            ProcessSpec("animate", ("storyboard", "voice_track"), ("animatic",), "animation", 2),
            "register animation",
        )
        self.catalog.upsert(
            ProcessSpec("render", ("animatic",), ("master_video",), "render", 2),
            "register renderer",
        )
        self.workers = WorkerRegistry()
        self.workers.register("research", lambda _: {"science_card": {"facts": ["verified"]}})
        self.workers.register("writing", lambda x: {"screenplay": {"based_on": x["science_card"]}})
        self.workers.register("visual", lambda x: {"storyboard": {"script": x["screenplay"]}})
        self.workers.register("audio", lambda x: {"voice_track": {"script": x["screenplay"]}})
        self.workers.register("animation", lambda x: {"animatic": {"shots": [x["storyboard"], x["voice_track"]]}})
        self.workers.register("render", lambda x: {"master_video": {"container": "mp4", "animatic": x["animatic"]}})
        self.planner = DAGPlanner(self.catalog)
        self.goal = GoalSpec("cartoon-master", ("master_video",))
        self.plan = self.planner.plan(self.goal, self.workers.capabilities)

    def test_executes_pipeline_and_records_provenance(self):
        engine = ExecutionEngine(self.catalog, self.workers)
        run = engine.execute(self.plan)
        self.assertEqual(run["status"], "ACCEPTED")
        self.assertEqual(len(run["tasks"]), 6)
        master = engine.artifacts.get("master_video")
        self.assertIsNotNone(master)
        self.assertEqual(master["producer"], "render")
        self.assertIn("animatic", master["parent_artifacts"])

    def test_retry_recovers_transient_worker_failure(self):
        attempts = {"n": 0}
        def flaky(_):
            attempts["n"] += 1
            if attempts["n"] == 1:
                raise RuntimeError("temporary renderer outage")
            return {"master_video": {"ok": True}}

        flaky.retry_safe = True  # Explicitly declares replay-safe worker semantics.
        catalog = ProcessCatalog()
        catalog.upsert(ProcessSpec("render", (), ("master_video",), "render"), "test")
        workers = WorkerRegistry()
        workers.register("render", flaky)
        planner = DAGPlanner(catalog)
        plan = planner.plan(GoalSpec("master", ("master_video",)), workers.capabilities)
        run = ExecutionEngine(catalog, workers).execute(plan, max_retries=1)
        self.assertEqual(run["status"], "ACCEPTED")
        self.assertEqual(run["tasks"]["render"]["attempts"], 2)
        self.assertEqual(run["tasks"]["render"]["retry_policy"], "EXPLICIT_RETRY_SAFE")

    def test_generic_worker_is_not_retried_without_explicit_retry_safe_contract(self):
        calls = {"n": 0}
        def side_effecting_worker(_):
            calls["n"] += 1
            raise RuntimeError("outcome may be ambiguous after external effect")

        catalog = ProcessCatalog()
        catalog.upsert(ProcessSpec("render", (), ("master_video",), "render"), "test")
        workers = WorkerRegistry()
        workers.register("render", side_effecting_worker)
        planner = DAGPlanner(catalog)
        plan = planner.plan(GoalSpec("master", ("master_video",)), workers.capabilities)
        run = ExecutionEngine(catalog, workers).execute(plan, max_retries=3)
        task = run["tasks"]["render"]
        self.assertEqual(run["status"], "FAILED")
        self.assertEqual(calls["n"], 1)
        self.assertEqual(task["attempts"], 1)
        self.assertEqual(task["retry_policy"], "DENY_UNDECLARED_RETRY_SAFETY")

    def test_idempotent_cache_reuses_accepted_outputs(self):
        calls = {"n": 0}
        def worker(_):
            calls["n"] += 1
            return {"master_video": {"ok": True}}

        catalog = ProcessCatalog()
        catalog.upsert(ProcessSpec("render", (), ("master_video",), "render"), "test")
        workers = WorkerRegistry()
        workers.register("render", worker)
        planner = DAGPlanner(catalog)
        plan = planner.plan(GoalSpec("master", ("master_video",)), workers.capabilities)
        registry = ArtifactRegistry()
        engine = ExecutionEngine(catalog, workers, registry)
        first = engine.execute(plan)
        second = engine.execute(plan)
        self.assertEqual(first["status"], "ACCEPTED")
        self.assertEqual(second["tasks"]["render"]["status"], "REUSED")
        self.assertEqual(calls["n"], 1)

    def test_cache_key_binds_acceptance_criteria(self):
        # CD-09: a result accepted under weak rules cannot be reused under
        # stricter rules for the same process, worker version and inputs.
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render", (), ("master_video",), "render"),
            "cache acceptance criteria regression",
        )
        calls = {"n": 0}
        workers = WorkerRegistry()

        def render(_):
            calls["n"] += 1
            return {"master_video": {"codec": "h264"}}

        workers.register("render", render, version="render-cache-contract-1")
        planner = DAGPlanner(catalog)
        plan = planner.plan(GoalSpec("cache-contract", ("master_video",)), workers.capabilities)
        registry = ArtifactRegistry()
        engine = ExecutionEngine(catalog, workers, registry)

        weak = dict(plan, acceptance_criteria={"master_video": {}})
        first = engine.execute(weak)
        self.assertEqual(first["tasks"]["render"]["status"], "ACCEPTED")

        strict = dict(plan, acceptance_criteria={
            "master_video": {"type": "object", "field_equals": {"codec": "prores"}}
        })
        second = engine.execute(strict)
        task = second["tasks"]["render"]
        self.assertEqual(second["status"], "FAILED")
        self.assertEqual(task["status"], "FAILED")
        self.assertFalse(task.get("cache_hit", False))
        self.assertEqual(calls["n"], 2)
        self.assertTrue(any("field verdict mismatch" in error for error in task["errors"]))

    def test_cancelled_task_blocks_downstream(self):
        engine = ExecutionEngine(self.catalog, self.workers)
        run = engine.execute(self.plan, cancelled_tasks={"voice"})
        self.assertEqual(run["tasks"]["voice"]["status"], "CANCELLED")
        self.assertEqual(run["tasks"]["animate"]["status"], "BLOCKED")
        self.assertEqual(run["status"], "PARTIAL")

    def test_failed_renderer_does_not_replan_without_not_executed_proof(self):
        self.catalog.upsert(
            ProcessSpec("render-fallback", ("animatic",), ("master_video",), "render_fallback", 3),
            "register fallback renderer",
        )
        self.workers.register("render", lambda _: (_ for _ in ()).throw(RuntimeError("renderer failed")))
        self.workers.register("render_fallback", lambda x: {"master_video": {"fallback": x["animatic"]}})
        result = ExecutionEngine(self.catalog, self.workers).execute_with_recovery(
            self.planner, self.goal, max_replans=1, max_retries=0
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(len(result["attempts"]), 1)
        self.assertFalse(result["retry_executed"])
        self.assertIn("NOT_EXECUTED", result["reason"])

    def test_failed_renderer_replans_only_with_exact_supervisor_authorization(self):
        from unittest.mock import patch
        self.catalog.upsert(
            ProcessSpec("render-fallback", ("animatic",), ("master_video",), "render_fallback", 3),
            "register fallback renderer",
        )
        self.workers.register("render", lambda _: (_ for _ in ()).throw(RuntimeError("renderer failed")))
        self.workers.register("render_fallback", lambda x: {"master_video": {"fallback": x["animatic"]}})
        authorization = {
            "status": "PASS", "decision": "RETRY_ALLOWED",
            "execution_id": "run-safe-001", "previous_worker_id": "render",
            "previous_attempt": 1, "next_attempt": 2,
        }
        with patch("runtime_v06.uuid4", return_value="run-safe-001"):
            result = ExecutionEngine(self.catalog, self.workers).execute_with_recovery(
                self.planner, self.goal, max_replans=1, max_retries=0,
                failover_authorizations=[authorization],
            )
        self.assertEqual(result["status"], "ACCEPTED")
        self.assertEqual(len(result["attempts"]), 2)
        final_run = result["attempts"][-1]["run"]
        self.assertEqual(final_run["tasks"]["render-fallback"]["status"], "ACCEPTED")

    def test_non_finite_worker_outputs_are_rejected_before_publication(self):
        # CD-07: NaN/Infinity are not valid JSON values. The worker must fail
        # closed as a structured FAILED task, without publishing any sibling.
        for invalid_value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=repr(invalid_value)):
                catalog = ProcessCatalog()
                catalog.upsert(
                    ProcessSpec("render", (), ("master_video", "render_log"), "render"),
                    "non-finite output regression",
                )
                workers = WorkerRegistry()
                workers.register(
                    "render",
                    lambda _, bad=invalid_value: {
                        "master_video": {"payload": "valid sibling"},
                        "render_log": {"measurement": bad},
                    },
                )
                planner = DAGPlanner(catalog)
                plan = planner.plan(
                    GoalSpec("reject-non-finite", ("master_video", "render_log")),
                    workers.capabilities,
                )
                registry = ArtifactRegistry()
                engine = ExecutionEngine(catalog, workers, registry)
                run = engine.execute(plan, max_retries=0)
                task = run["tasks"]["render"]
                self.assertEqual(run["status"], "FAILED")
                self.assertEqual(task["status"], "FAILED")
                self.assertEqual(task["attempts"], 1)
                self.assertEqual(task["outputs"], {})
                self.assertTrue(
                    any("ValueError" in error and "Out of range float values" in error
                        for error in task["errors"]),
                    task["errors"],
                )
                self.assertIsNone(registry.get("master_video"))
                self.assertIsNone(registry.get("render_log"))
                self.assertEqual(registry.snapshot()["artifacts"], [])

    def test_multi_output_publish_is_atomic(self):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("bundle", (), ("left", "right"), "bundle"), "test"
        )
        workers = WorkerRegistry()
        workers.register("bundle", lambda _: {"left": {"ok": True}, "right": object()})
        planner = DAGPlanner(catalog)
        plan = planner.plan(GoalSpec("bundle", ("left", "right")), workers.capabilities)
        registry = ArtifactRegistry()
        run = ExecutionEngine(catalog, workers, registry).execute(plan, max_retries=0)
        self.assertEqual(run["status"], "FAILED")
        self.assertEqual(registry.snapshot()["artifact_count"], 0)
        self.assertEqual(registry.snapshot()["latest"], {})

    def test_publish_persistence_failure_rolls_back_all_live_state(self):
        registry = ArtifactRegistry()
        with patch.object(registry, "_persist_locked", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                registry.publish_many({"left": 1, "right": 2}, "worker")
        snapshot = registry.snapshot()
        self.assertEqual(snapshot["artifact_count"], 0)
        self.assertEqual(snapshot["latest"], {})

    def test_publish_rejects_unknown_parent_artifact(self):
        registry = ArtifactRegistry()
        with self.assertRaisesRegex(ValueError, "unknown parents"):
            registry.publish("derived", {"value": 1}, "worker",
                             parent_artifacts={"input": "missing-artifact"})
        self.assertEqual(registry.snapshot()["artifact_count"], 0)

    def test_publish_rejects_parent_id_bound_to_the_wrong_artifact_name(self):
        registry = ArtifactRegistry()
        other_id = registry.publish("other", {"value": 1}, "worker")
        with self.assertRaisesRegex(ValueError, "mismatched parents"):
            registry.publish(
                "derived", {"value": 2}, "worker",
                parent_artifacts={"input": other_id},
            )
        self.assertIsNone(registry.get("derived"))

    def test_durable_registry_rejects_mislabeled_parent_lineage_on_reload(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "registry"
            registry = ArtifactRegistry(root)
            other_id = registry.publish("other", {"value": 1}, "worker")
            derived_id = registry.publish(
                "derived", {"value": 2}, "worker",
                parent_artifacts={"other": other_id},
            )
            state_path = root / "registry.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state["artifacts"][derived_id]["parent_artifacts"] = {"input": other_id}
            from engine_v0_2 import digest
            record = state["artifacts"][derived_id]
            record["record_sha256"] = digest({
                key: value for key, value in record.items()
                if key != "record_sha256"
            })
            state_path.write_text(json.dumps(state), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "mismatched parent"):
                ArtifactRegistry(root)

    def test_durable_registry_rejects_artifact_id_field_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "registry"
            registry = ArtifactRegistry(root)
            artifact_id = registry.publish("master", {"ok": True}, "worker")
            state_path = root / "registry.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state["artifacts"][artifact_id]["artifact_id"] = "different-id"
            from engine_v0_2 import digest
            record = state["artifacts"][artifact_id]
            record["record_sha256"] = digest({
                key: value for key, value in record.items()
                if key != "record_sha256"
            })
            state_path.write_text(json.dumps(state), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "identity field mismatch"):
                ArtifactRegistry(root)


    def test_cache_and_cached_activation_roll_back_on_persistence_failure(self):
        # Exercise the durable-registry path: an in-memory registry deliberately
        # has no persistence side effect, so patching its persistence hook would
        # not model a disk failure.
        with tempfile.TemporaryDirectory() as tmp:
            registry = ArtifactRegistry(storage_dir=Path(tmp) / "registry")
            artifact_id = registry.publish("master", {"ok": True}, "worker")
            with patch.object(registry, "_persist_locked",
                              side_effect=OSError("disk full")):
                with self.assertRaisesRegex(OSError, "disk full"):
                    registry.cache_put("fingerprint", {"master": artifact_id})
                self.assertIsNone(registry.cache_get("fingerprint"))
                with self.assertRaisesRegex(OSError, "disk full"):
                    registry.activate_cached({"master": artifact_id})
            self.assertEqual(registry.snapshot()["latest"]["master"], artifact_id)

    def test_cache_rejects_unknown_and_mismatched_artifacts(self):
        registry = ArtifactRegistry()
        with self.assertRaisesRegex(ValueError, "unknown artifacts"):
            registry.cache_put("bad", {"master": "missing"})
        other = registry.publish("other", {"ok": True}, "worker")
        with self.assertRaisesRegex(ValueError, "mismatched"):
            registry.activate_cached({"master": other})

    def test_worker_version_invalidates_idempotency_cache(self):
        calls = {"n": 0}
        def worker(_):
            calls["n"] += 1
            return {"master_video": {"version": calls["n"]}}

        catalog = ProcessCatalog()
        catalog.upsert(ProcessSpec("render", (), ("master_video",), "render"), "test")
        workers = WorkerRegistry()
        workers.register("render", worker, version="1")
        planner = DAGPlanner(catalog)
        plan = planner.plan(GoalSpec("master", ("master_video",)), workers.capabilities)
        engine = ExecutionEngine(catalog, workers, ArtifactRegistry())
        engine.execute(plan)
        workers.register("render", worker, version="2")
        second = engine.execute(plan)
        self.assertEqual(second["tasks"]["render"]["status"], "ACCEPTED")
        self.assertEqual(calls["n"], 2)

    def test_malformed_schedule_is_rejected_before_any_worker_runs(self):
        calls = []
        self.workers.register("research", lambda _: (calls.append("research") or {"science_card": {"ok": True}}))
        self.workers.register("writing", lambda _: (calls.append("writing") or {"screenplay": {"ok": True}}))
        plan = self.planner.plan(GoalSpec("write", ("screenplay",)), self.workers.capabilities)
        malformed = dict(plan)
        malformed["batches"] = [list(plan["batches"][0]), list(plan["batches"][0])]
        engine = ExecutionEngine(self.catalog, self.workers)
        result = engine.execute(malformed)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("scheduled more than once", result["reason"])
        self.assertEqual(calls, [])

    def test_schedule_rejects_dependency_in_same_batch(self):
        plan = self.planner.plan(GoalSpec("write", ("screenplay",)), self.workers.capabilities)
        malformed = dict(plan)
        flattened = [pid for batch in plan["batches"] for pid in batch]
        malformed["batches"] = [flattened]
        engine = ExecutionEngine(self.catalog, self.workers)
        result = engine.execute(malformed)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("dependency is not scheduled earlier", result["reason"])

    def test_schedule_rejects_resource_contention_inside_batch(self):
        plan = self.planner.plan(GoalSpec("write", ("screenplay",)), self.workers.capabilities)
        nodes = [dict(node) for node in plan["nodes"]]
        for node in nodes:
            node["resources"] = ["shared-gpu"]
        malformed = dict(plan, nodes=nodes, batches=[[node["process_id"] for node in nodes]])
        for node in malformed["nodes"]:
            node["depends_on"] = []
        engine = ExecutionEngine(self.catalog, self.workers)
        result = engine.execute(malformed)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("resource conflict", result["reason"])

    def test_parallel_frontier_executes_concurrently(self):
        barrier = threading.Barrier(2)
        self.catalog.upsert(
            ProcessSpec("storyboard", ("screenplay",), ("storyboard",), "visual", 1),
            "replace visual worker operation",
        )
        self.catalog.upsert(
            ProcessSpec("voice", ("screenplay",), ("voice_track",), "audio", 1),
            "replace audio worker operation",
        )
        def visual(x):
            barrier.wait(timeout=3)
            return {"storyboard": {"script": x["screenplay"]}}
        def audio(x):
            barrier.wait(timeout=3)
            return {"voice_track": {"script": x["screenplay"]}}
        self.workers.register("visual", visual)
        self.workers.register("audio", audio)
        planner = DAGPlanner(self.catalog)
        plan = planner.plan(self.goal, self.workers.capabilities, max_parallel=4)
        run = ExecutionEngine(self.catalog, self.workers).execute(plan)
        self.assertEqual(run["status"], "ACCEPTED")


    def test_durable_registry_resumes_after_engine_restart(self):
        calls = {"n": 0}
        def render(_):
            calls["n"] += 1
            return {"master_video": {"rendered": True}}

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog = ProcessCatalog()
            catalog.upsert(
                ProcessSpec("render", (), ("master_video",), "render"),
                "durable resume test",
            )
            workers = WorkerRegistry()
            workers.register("render", render, version="stable-1")
            planner = DAGPlanner(catalog)
            plan = planner.plan(
                GoalSpec("durable-master", ("master_video",)),
                workers.capabilities,
            )
            journal = root / "events.jsonl"

            first_registry = ArtifactRegistry(root / "registry")
            first = ExecutionEngine(
                catalog, workers, first_registry, journal
            ).execute(plan)
            self.assertEqual(first["status"], "ACCEPTED")

            # A fresh registry and engine simulate a process restart.
            second_registry = ArtifactRegistry(root / "registry")
            second = ExecutionEngine(
                catalog, workers, second_registry, journal
            ).execute(plan)
            self.assertEqual(second["status"], "ACCEPTED")
            self.assertEqual(second["tasks"]["render"]["status"], "REUSED")
            self.assertEqual(calls["n"], 1)
            self.assertEqual(
                second_registry.get("master_video")["producer"], "render"
            )
            events = [
                json.loads(line)
                for line in journal.read_text(encoding="utf-8").splitlines()
            ]
            self.assertEqual(
                [event["event"] for event in events].count("RUN_STARTED"), 2
            )
            self.assertEqual(
                [event["event"] for event in events].count("RUN_FINISHED"), 2
            )

    def test_durable_registry_rejects_tampered_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry = ArtifactRegistry(root)
            registry.publish("science_card", {"fact": "verified"}, "research")
            state_path = root / "registry.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            artifact = next(iter(state["artifacts"].values()))
            artifact["value"]["fact"] = "tampered"
            state_path.write_text(
                json.dumps(state, ensure_ascii=False), encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "integrity failure"):
                ArtifactRegistry(root)


    def test_durable_registry_rejects_provenance_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry = ArtifactRegistry(root)
            registry.publish("science_card", {"fact": "verified"}, "research")
            state_path = root / "registry.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            artifact = next(iter(state["artifacts"].values()))
            artifact["producer"] = "forged-producer"
            state_path.write_text(
                json.dumps(state, ensure_ascii=False), encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "provenance integrity"):
                ArtifactRegistry(root)


    def test_execution_blocks_until_required_human_approval_evidence(self):
        plan = dict(self.plan)
        plan["required_approvals"] = ["creative_signoff", "rights_clearance"]
        engine = ExecutionEngine(self.catalog, self.workers)
        blocked = engine.execute(plan)
        self.assertEqual(blocked["status"], "BLOCKED")
        self.assertEqual(
            blocked["missing_approvals"],
            ["creative_signoff", "rights_clearance"],
        )
        accepted = engine.execute(
            plan,
            approval_evidence={"creative_signoff", "rights_clearance"},
        )
        self.assertEqual(accepted["status"], "ACCEPTED")


    def test_intent_acceptance_criteria_block_invalid_artifact(self):
        plan = dict(self.plan)
        plan["acceptance_criteria"] = {
            "master_video": {"type": "object", "required_keys": ["codec"]}
        }
        engine = ExecutionEngine(self.catalog, self.workers)
        run = engine.execute(plan, max_retries=0)
        self.assertEqual(run["status"], "FAILED")
        self.assertIsNone(engine.artifacts.get("master_video"))

    def test_failed_independent_qa_blocks_final_artifact(self):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render", (), ("master_video",), "render"),
            "render master",
        )
        catalog.upsert(
            ProcessSpec("independent-qa", ("master_video",), ("qa_report",), "qa"),
            "independent QA",
        )
        catalog.upsert(
            ProcessSpec("package", ("master_video", "qa_report"), ("final_artifact",), "package"),
            "release only after QA",
        )
        workers = WorkerRegistry()
        workers.register("render", lambda _: {"master_video": {"sha256": "abc"}})
        workers.register(
            "qa",
            lambda x: {"qa_report": {"status": "FAIL", "subject": x["master_video"]["sha256"]}},
        )
        workers.register(
            "package",
            lambda x: {"final_artifact": {"master": x["master_video"], "qa": x["qa_report"]}},
        )
        planner = DAGPlanner(catalog)
        plan = planner.plan(
            GoalSpec("release", ("final_artifact",)), workers.capabilities
        )
        plan["acceptance_criteria"] = {
            "qa_report": {
                "type": "object",
                "required_keys": ["status", "subject"],
                "field_equals": {"status": "PASS"},
            }
        }
        engine = ExecutionEngine(catalog, workers)
        run = engine.execute(plan, max_retries=0)
        self.assertEqual(run["tasks"]["render"]["status"], "ACCEPTED")
        self.assertEqual(run["tasks"]["independent-qa"]["status"], "FAILED")
        self.assertEqual(run["tasks"]["package"]["status"], "BLOCKED")
        self.assertEqual(run["status"], "FAILED")
        self.assertIsNone(engine.artifacts.get("final_artifact"))
        self.assertIsNone(engine.artifacts.get("qa_report"))

    def test_unknown_independent_qa_verdict_blocks_final_artifact(self):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render", (), ("master_video",), "render"),
            "render master",
        )
        catalog.upsert(
            ProcessSpec("independent-qa", ("master_video",), ("qa_report",), "qa"),
            "independent QA",
        )
        workers = WorkerRegistry()
        workers.register("render", lambda _: {"master_video": {"sha256": "abc"}})
        workers.register("qa", lambda _: {"qa_report": {"status": "UNKNOWN"}})
        planner = DAGPlanner(catalog)
        plan = planner.plan(
            GoalSpec("qa-only", ("qa_report",)), workers.capabilities
        )
        plan["acceptance_criteria"] = {
            "qa_report": {"type": "object", "field_equals": {"status": "PASS"}}
        }
        engine = ExecutionEngine(catalog, workers)
        run = engine.execute(plan, max_retries=0)
        self.assertEqual(run["tasks"]["independent-qa"]["status"], "FAILED")
        self.assertIsNone(engine.artifacts.get("qa_report"))

    def test_independent_qa_pass_allows_final_artifact(self):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render", (), ("master_video",), "render"),
            "render master",
        )
        catalog.upsert(
            ProcessSpec("independent-qa", ("master_video",), ("qa_report",), "qa"),
            "independent QA",
        )
        catalog.upsert(
            ProcessSpec("package", ("master_video", "qa_report"), ("final_artifact",), "package"),
            "release after QA",
        )
        workers = WorkerRegistry()
        workers.register("render", lambda _: {"master_video": {"sha256": "abc"}})
        workers.register(
            "qa", lambda x: {"qa_report": {"status": "PASS", "subject": x["master_video"]["sha256"]}}
        )
        workers.register(
            "package", lambda x: {"final_artifact": {"master": x["master_video"], "qa": x["qa_report"]}}
        )
        planner = DAGPlanner(catalog)
        plan = planner.plan(
            GoalSpec("release", ("final_artifact",)), workers.capabilities
        )
        plan["acceptance_criteria"] = {
            "qa_report": {
                "type": "object",
                "required_keys": ["status", "subject"],
                "field_equals": {"status": "PASS"},
            }
        }
        engine = ExecutionEngine(catalog, workers)
        run = engine.execute(plan, max_retries=0)
        self.assertEqual(run["status"], "ACCEPTED")
        self.assertEqual(run["tasks"]["independent-qa"]["status"], "ACCEPTED")
        self.assertIsNotNone(engine.artifacts.get("final_artifact"))

    def test_intent_acceptance_criteria_allow_valid_artifact(self):
        plan = dict(self.plan)
        plan["acceptance_criteria"] = {
            "master_video": {"type": "object", "required_keys": ["codec"], "non_empty": True}
        }
        workers = WorkerRegistry()
        for capability in self.workers.capabilities:
            workers.register(capability, self.workers.get(capability), self.workers.version(capability))
        workers.register(
            "render",
            lambda x: {"master_video": {"codec": "h264", "animatic": x["animatic"]}},
            version="render-acceptance-1",
        )
        run = ExecutionEngine(self.catalog, workers).execute(plan)
        self.assertEqual(run["status"], "ACCEPTED")
        self.assertEqual(run["artifacts"]["latest"]["master_video"],
                         run["tasks"]["render"]["outputs"]["master_video"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
