#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DAG binding, witness-gated artifact publication and replay tests."""
import tempfile
import unittest
from unittest.mock import patch
from datetime import datetime, timezone
from pathlib import Path

from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry
from retry_fence_v01 import RetryFence
from retry_effect_ledger_v01 import EffectLedger
from retry_continuation_v01 import RetryContinuation
from dag_retry_bridge_v01 import DAGRetryBridge

NOW = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)
CONTRACT = "c" * 64
POLICY = {"allow_retry": True, "max_attempts": 2}


class DAGRetryBridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.catalog = ProcessCatalog()
        self.catalog.upsert(ProcessSpec("upload", ("source",), ("receipt",), "provider"), "test")
        self.calls = []

        def provider(inputs, token):
            self.calls.append((dict(inputs), token))
            return {"untrusted": "worker return"}

        provider.supports_idempotency = True
        provider.idempotency_contract_sha256 = CONTRACT
        self.workers = WorkerRegistry()
        self.workers.register("provider", provider, version="provider-v1")
        self.artifacts = ArtifactRegistry()
        self.artifacts.seed({"source": {"artifact_sha256": "a" * 64}})
        self.engine = ExecutionEngine(self.catalog, self.workers, self.artifacts)
        self.planner = DAGPlanner(self.catalog)
        self.plan = self.planner.plan(GoalSpec("upload", ("receipt",)), self.workers.capabilities, initial_artifacts={"source"})
        self.fence = RetryFence(root / "retry.sqlite3")
        self.effects = EffectLedger(root / "effects.sqlite3")
        self.continuation = RetryContinuation(self.fence, self.effects)
        self.bridge = DAGRetryBridge(self.engine, self.continuation)
        self.run = {
            "status": "FAILED", "run_id": "dag-run-1",
            "tasks": {"upload": {"status": "FAILED", "attempts": 1}},
        }
        self.invocation = {
            "execution_id": "dag-run-1", "worker_id": "upload", "attempt": 1,
            "lease_expires_at": "2026-12-23T11:59:00Z",
        }
        self.observation = {
            "execution_id": "dag-run-1", "worker_id": "upload", "attempt": 1,
            "outcome": "NOT_EXECUTED", "observer_id": "independent-witness",
            "observed_at": "2026-12-23T12:00:00Z", "evidence_sha256": "b" * 64,
        }

    def tearDown(self):
        self.tmp.cleanup()

    def continue_once(self):
        return self.bridge.continue_failed_task(
            self.plan, self.run, "upload", self.invocation, self.observation,
            policy=POLICY, evidence_verifier=lambda _: True,
            effect_name="upload-provider", worker_contract_sha256=CONTRACT, now=NOW,
        )

    def test_continuation_binds_to_failed_dag_task_and_keeps_downstream_blocked(self):
        result = self.continue_once()
        self.assertEqual(result["status"], "PENDING_WITNESS")
        self.assertEqual(result["task_id"], "upload")
        self.assertFalse(result["downstream_release_permitted"])
        self.assertEqual(len(self.calls), 1)
        self.assertTrue(self.calls[0][1])

    def test_wrong_run_or_task_binding_never_dispatches(self):
        invocation = dict(self.invocation, execution_id="other-run")
        result = self.bridge.continue_failed_task(
            self.plan, self.run, "upload", invocation, self.observation,
            policy=POLICY, evidence_verifier=lambda _: True,
            effect_name="upload-provider", worker_contract_sha256=CONTRACT, now=NOW,
        )
        self.assertEqual(result["reason"], "invocation_not_bound_to_failed_dag_task")
        self.assertEqual(self.calls, [])

    def test_worker_return_is_not_published_before_independent_witness(self):
        pending = self.continue_once()
        self.assertEqual(self.artifacts.get("receipt"), None)
        effect = self.effects.get(pending["effect_id"])
        self.assertEqual(effect["state"], "UNKNOWN")

    def test_only_applied_witness_and_provider_readback_publish_artifact(self):
        pending = self.continue_once()
        observation = {
            "effect_id": pending["effect_id"], "outcome": "APPLIED",
            "observer_id": "independent-provider-witness",
            "evidence_sha256": "d" * 64, "provider_receipt": "read-back-42",
        }
        blocked = self.bridge.reconcile_and_publish(
            pending["effect_id"], observation, evidence_verifier=lambda _: True,
            output_verifier=lambda outputs, record, observation: True,
            output_resolver=lambda _: {"receipt": {"provider_receipt": "read-back-42"}},
            plan=self.plan, task_id="upload",
        )
        self.assertEqual(blocked["status"], "ACCEPTED")
        self.assertEqual(self.artifacts.get("receipt")["value"]["provider_receipt"], "read-back-42")
        self.assertFalse(blocked["worker_return_used_as_evidence"])

    def test_output_verifier_rejection_keeps_artifact_unpublished(self):
        pending = self.continue_once()
        observation = {
            "effect_id": pending["effect_id"], "outcome": "APPLIED",
            "observer_id": "independent-provider-witness", "evidence_sha256": "7" * 64,
        }
        result = self.bridge.reconcile_and_publish(
            pending["effect_id"], observation, evidence_verifier=lambda _: True,
            output_verifier=lambda outputs, record, observed: False,
            output_resolver=lambda _: {"receipt": {"forged": True}},
            plan=self.plan, task_id="upload",
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("independent provider output verification failed", result["reason"])
        self.assertIsNone(self.artifacts.get("receipt"))

    def test_not_applied_and_unknown_do_not_publish(self):
        pending = self.continue_once()
        observation = {
            "effect_id": pending["effect_id"], "outcome": "UNKNOWN",
            "observer_id": "independent-provider-witness", "evidence_sha256": "e" * 64,
        }
        result = self.bridge.reconcile_and_publish(
            pending["effect_id"], observation, evidence_verifier=lambda _: True,
            output_verifier=lambda outputs, record, observation: True,
            output_resolver=lambda _: {"receipt": {"should": "not publish"}},
            plan=self.plan, task_id="upload",
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIsNone(self.artifacts.get("receipt"))

    def test_worker_contract_change_blocks_publication_after_reconciliation(self):
        pending = self.continue_once()
        self.workers.get("provider").idempotency_contract_sha256 = "9" * 64
        observation = {
            "effect_id": pending["effect_id"], "outcome": "APPLIED",
            "observer_id": "independent-provider-witness", "evidence_sha256": "8" * 64,
        }
        result = self.bridge.reconcile_and_publish(
            pending["effect_id"], observation, evidence_verifier=lambda _: True,
            output_verifier=lambda outputs, record, observation: True,
            output_resolver=lambda _: {"receipt": {"ok": True}},
            plan=self.plan, task_id="upload",
        )
        self.assertEqual(result["reason"], "worker_idempotency_contract_changed")
        self.assertIsNone(self.artifacts.get("receipt"))

    def test_output_resolver_cannot_mutate_effect_record(self):
        pending = self.continue_once()
        observation = {
            "effect_id": pending["effect_id"], "outcome": "APPLIED",
            "observer_id": "independent-provider-witness", "evidence_sha256": "5" * 64,
        }
        def mutating_resolver(record):
            record["payload"]["payload"]["task_id"] = "other-task"
            return {"receipt": {"ok": True}}
        result = self.bridge.reconcile_and_publish(
            pending["effect_id"], observation, evidence_verifier=lambda _: True,
            output_verifier=lambda outputs, record, observed: True,
            output_resolver=mutating_resolver, plan=self.plan, task_id="upload",
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("mutated its effect record", result["reason"])
        self.assertIsNone(self.artifacts.get("receipt"))

    def test_artifact_and_cache_persist_as_one_atomic_transition(self):
        pending = self.continue_once()
        observation = {
            "effect_id": pending["effect_id"], "outcome": "APPLIED",
            "observer_id": "independent-provider-witness", "evidence_sha256": "6" * 64,
        }
        with patch.object(self.artifacts, "_persist_locked", side_effect=OSError("disk full")):
            result = self.bridge.reconcile_and_publish(
                pending["effect_id"], observation, evidence_verifier=lambda _: True,
                output_verifier=lambda outputs, record, observed: True,
                output_resolver=lambda _: {"receipt": {"ok": True}},
                plan=self.plan, task_id="upload",
            )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIsNone(self.artifacts.get("receipt"))
        self.assertEqual(self.artifacts.task_cache, {})

    def test_runtime_resumes_downstream_dag_only_after_witnessed_publication(self):
        catalog = ProcessCatalog()
        catalog.upsert(ProcessSpec("upload", ("source",), ("receipt",), "provider"), "test")
        catalog.upsert(ProcessSpec("verify", ("receipt",), ("final",), "consumer"), "test")
        provider_calls = []
        consumer_calls = []

        def provider(inputs, token):
            provider_calls.append((dict(inputs), token))
            return {"worker_return_is_untrusted": True}
        provider.supports_idempotency = True
        provider.idempotency_contract_sha256 = CONTRACT

        def consumer(inputs):
            consumer_calls.append(dict(inputs))
            return {"final": {"verified_receipt": inputs["receipt"]}}

        workers = WorkerRegistry()
        workers.register("provider", provider, version="provider-v1")
        workers.register("consumer", consumer, version="consumer-v1")
        artifacts = ArtifactRegistry()
        artifacts.seed({"source": {"artifact_sha256": "a" * 64}})
        engine = ExecutionEngine(catalog, workers, artifacts)
        plan = DAGPlanner(catalog).plan(
            GoalSpec("goal", ("final",)), workers.capabilities,
            initial_artifacts={"source"},
        )
        root = Path(self.tmp.name)
        continuation = RetryContinuation(
            RetryFence(root / "integrated-retry.sqlite3"),
            EffectLedger(root / "integrated-effects.sqlite3"),
        )
        bridge = DAGRetryBridge(engine, continuation)
        prior_run = {
            "status": "PARTIAL", "run_id": "integrated-dag-run",
            "tasks": {
                "upload": {"status": "FAILED", "attempts": 1},
                "verify": {"status": "BLOCKED", "attempts": 0},
            },
        }
        invocation = {
            "execution_id": "integrated-dag-run", "worker_id": "upload",
            "attempt": 1, "lease_expires_at": "2026-12-23T11:59:00Z",
        }
        not_executed = {
            "execution_id": "integrated-dag-run", "worker_id": "upload",
            "attempt": 1, "outcome": "NOT_EXECUTED",
            "observer_id": "independent-witness",
            "observed_at": "2026-12-23T12:00:00Z", "evidence_sha256": "b" * 64,
        }
        pending = bridge.continue_failed_task(
            plan, prior_run, "upload", invocation, not_executed,
            policy=POLICY, evidence_verifier=lambda _: True,
            effect_name="upload-provider", worker_contract_sha256=CONTRACT, now=NOW,
        )
        self.assertEqual(pending["status"], "PENDING_WITNESS")

        applied = {
            "effect_id": pending["effect_id"], "outcome": "APPLIED",
            "observer_id": "independent-provider-witness", "evidence_sha256": "d" * 64,
        }
        resumed = engine.resume_after_supervised_continuation(
            plan, "upload", pending["effect_id"], applied,
            continuation=continuation, evidence_verifier=lambda _: True,
            output_resolver=lambda _: {"receipt": {"provider_receipt": "read-back"}},
            output_verifier=lambda outputs, record, observation: True,
        )
        self.assertEqual(resumed["status"], "ACCEPTED")
        self.assertEqual(resumed["resumed_run"]["tasks"]["upload"]["status"], "REUSED")
        self.assertEqual(resumed["resumed_run"]["tasks"]["verify"]["status"], "ACCEPTED")
        self.assertEqual(len(provider_calls), 1)
        self.assertEqual(len(consumer_calls), 1)
        self.assertEqual(artifacts.get("final")["value"]["verified_receipt"]["provider_receipt"], "read-back")

    def test_lineage_change_blocks_publication(self):
        pending = self.continue_once()
        self.artifacts.seed({"source": {"artifact_sha256": "f" * 64}})
        observation = {
            "effect_id": pending["effect_id"], "outcome": "APPLIED",
            "observer_id": "independent-provider-witness", "evidence_sha256": "1" * 64,
        }
        result = self.bridge.reconcile_and_publish(
            pending["effect_id"], observation, evidence_verifier=lambda _: True,
            output_verifier=lambda outputs, record, observation: True,
            output_resolver=lambda _: {"receipt": {"ok": True}},
            plan=self.plan, task_id="upload",
        )
        self.assertEqual(result["reason"], "input_artifact_lineage_changed")
        self.assertIsNone(self.artifacts.get("receipt"))


if __name__ == "__main__":
    unittest.main()
