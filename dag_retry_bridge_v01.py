#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DAG-aware handoff from failed Runtime tasks to supervised continuation.

The bridge never promotes a worker return value to an artifact. It dispatches
only a supervisor-authorized, idempotency-contract-bound continuation; after
independent APPLIED reconciliation it resolves provider outputs afresh and
publishes them through the Runtime's normal immutable artifact registry.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
from typing import Any, Callable, Mapping

from engine_v0_2 import digest


class DAGRetryBridge:
    """Connect RetryContinuation to ExecutionEngine without weakening DAG gates."""

    def __init__(self, engine, continuation):
        self.engine = engine
        self.continuation = continuation

    def continue_failed_task(
        self,
        plan: Mapping[str, Any],
        prior_run: Mapping[str, Any],
        task_id: str,
        invocation: Mapping[str, Any],
        observation: Mapping[str, Any],
        *,
        policy: Mapping[str, Any],
        evidence_verifier: Callable[[Mapping[str, Any]], bool],
        effect_name: str,
        worker_contract_sha256: str,
        now=None,
    ) -> dict:
        """Dispatch one failed DAG task; downstream tasks remain un-runnable."""
        if plan.get("status") != "READY":
            return {"status": "BLOCKED", "reason": "plan_not_ready"}
        if not isinstance(prior_run, Mapping) or prior_run.get("status") not in {"FAILED", "PARTIAL"}:
            return {"status": "BLOCKED", "reason": "prior_run_not_recoverable"}
        run_id = prior_run.get("run_id")
        task = prior_run.get("tasks", {}).get(task_id)
        if not isinstance(run_id, str) or not isinstance(task, Mapping):
            return {"status": "BLOCKED", "reason": "prior_task_missing"}
        if task.get("status") != "FAILED" or task.get("attempts") != 1:
            return {"status": "BLOCKED", "reason": "task_not_single_failed_attempt"}
        if invocation.get("execution_id") != run_id or invocation.get("worker_id") != task_id:
            return {"status": "BLOCKED", "reason": "invocation_not_bound_to_failed_dag_task"}
        if invocation.get("attempt") != 1:
            return {"status": "BLOCKED", "reason": "only_first_attempt_can_be_continued"}
        if observation.get("execution_id") != run_id or observation.get("worker_id") != task_id:
            return {"status": "BLOCKED", "reason": "observation_not_bound_to_failed_dag_task"}
        if observation.get("attempt") != 1:
            return {"status": "BLOCKED", "reason": "observation_attempt_mismatch"}

        node = next((item for item in plan.get("nodes", []) if item.get("process_id") == task_id), None)
        process = self.engine.catalog.processes.get(task_id)
        if node is None or process is None:
            return {"status": "BLOCKED", "reason": "planned_process_missing"}
        if (tuple(node.get("requires", ())) != process.requires
                or tuple(node.get("produces", ())) != process.produces
                or node.get("capability") != process.capability):
            return {"status": "BLOCKED", "reason": "stale_process_contract"}
        worker = self.engine.workers.get(process.capability)
        if worker is None:
            return {"status": "BLOCKED", "reason": "worker_missing"}
        if getattr(worker, "supports_idempotency", False) is not True:
            return {"status": "BLOCKED", "reason": "worker_idempotency_contract_not_declared"}
        if getattr(worker, "idempotency_contract_sha256", None) != worker_contract_sha256:
            return {"status": "BLOCKED", "reason": "worker_idempotency_contract_digest_mismatch"}

        try:
            inputs, input_ids = self.engine.artifacts.values_for(process.requires)
        except KeyError as exc:
            return {"status": "BLOCKED", "reason": f"required_input_missing:{exc}"}
        payload = {
            "task_id": task_id,
            "process_contract_sha256": digest(asdict(process)),
            "worker_version": self.engine.workers.version(process.capability),
            "input_artifact_ids": input_ids,
            "inputs": inputs,
        }

        def token_worker(_payload, idempotency_token):
            # The token is passed as a dedicated argument, never hidden in mutable inputs.
            return worker(dict(inputs), idempotency_token)

        token_worker.supports_idempotency = True
        token_worker.idempotency_contract_sha256 = worker_contract_sha256
        result = self.continuation.continue_once(
            invocation, observation, policy=policy,
            evidence_verifier=evidence_verifier, effect_name=effect_name,
            payload=payload, worker=token_worker,
            worker_contract_sha256=worker_contract_sha256, now=now,
        )
        result.update({
            "task_id": task_id,
            "dag_run_id": run_id,
            "downstream_release_permitted": False,
            "next_required_step": "independent_effect_reconciliation",
        })
        return result

    def reconcile_and_publish(
        self,
        effect_id: str,
        observation: Mapping[str, Any],
        *,
        evidence_verifier: Callable[[Mapping[str, Any]], bool],
        output_resolver: Callable[[Mapping[str, Any]], Mapping[str, Any]],
        output_verifier: Callable[[Mapping[str, Any], Mapping[str, Any], Mapping[str, Any]], bool],
        plan: Mapping[str, Any],
        task_id: str,
    ) -> dict:
        """Publish outputs only after an independent APPLIED witness and read-back."""
        if not callable(output_resolver) or not callable(output_verifier):
            return {"status": "BLOCKED", "reason": "independent_output_resolver_and_verifier_required"}
        reconciled = self.continuation.effects.reconcile(
            effect_id, observation, evidence_verifier=evidence_verifier,
        )
        if reconciled.get("status") != "PASS" or reconciled.get("state") != "APPLIED":
            return {
                "status": "BLOCKED",
                "reason": "effect_not_independently_reconciled_as_applied",
                "reconciliation": reconciled,
            }
        record = self.continuation.effects.get(effect_id)
        if not isinstance(record, dict):
            return {"status": "BLOCKED", "reason": "effect_record_missing"}
        payload = record.get("payload", {})
        inner = payload.get("payload", {}) if isinstance(payload, dict) else {}
        if inner.get("task_id") != task_id:
            return {"status": "BLOCKED", "reason": "effect_task_binding_mismatch"}
        node = next((item for item in plan.get("nodes", []) if item.get("process_id") == task_id), None)
        process = self.engine.catalog.processes.get(task_id)
        if node is None or process is None:
            return {"status": "BLOCKED", "reason": "planned_process_missing"}
        if (tuple(node.get("requires", ())) != process.requires
                or tuple(node.get("produces", ())) != process.produces
                or node.get("capability") != process.capability):
            return {"status": "BLOCKED", "reason": "stale_process_contract"}
        worker = self.engine.workers.get(process.capability)
        contract_sha = payload.get("worker_contract_sha256") if isinstance(payload, dict) else None
        if (worker is None
                or getattr(worker, "supports_idempotency", False) is not True
                or getattr(worker, "idempotency_contract_sha256", None) != contract_sha):
            return {"status": "BLOCKED", "reason": "worker_idempotency_contract_changed"}
        if inner.get("process_contract_sha256") != digest(asdict(process)):
            return {"status": "BLOCKED", "reason": "process_contract_changed"}
        if inner.get("worker_version") != self.engine.workers.version(process.capability):
            return {"status": "BLOCKED", "reason": "worker_version_changed"}
        try:
            _, current_input_ids = self.engine.artifacts.values_for(process.requires)
        except KeyError as exc:
            return {"status": "BLOCKED", "reason": f"required_input_missing:{exc}"}
        if inner.get("input_artifact_ids") != current_input_ids:
            return {"status": "BLOCKED", "reason": "input_artifact_lineage_changed"}
        try:
            resolver_record = deepcopy(record)
            resolver_record_digest = digest(resolver_record)
            outputs = output_resolver(resolver_record)
            if digest(resolver_record) != resolver_record_digest:
                raise ValueError("provider output resolver mutated its effect record")
            if not isinstance(outputs, Mapping):
                raise ValueError("provider read-back must return an output object")
            outputs = dict(outputs)
            if set(outputs) != set(process.produces):
                raise ValueError("provider read-back output contract mismatch")
            verifier_outputs = deepcopy(outputs)
            verifier_record = deepcopy(record)
            verifier_observation = deepcopy(dict(observation))
            verifier_digest = digest({
                "outputs": verifier_outputs,
                "record": verifier_record,
                "observation": verifier_observation,
            })
            verified = output_verifier(
                verifier_outputs, verifier_record, verifier_observation,
            )
            if digest({
                "outputs": verifier_outputs,
                "record": verifier_record,
                "observation": verifier_observation,
            }) != verifier_digest:
                raise ValueError("independent output verifier mutated its inputs")
            if verified is not True:
                raise ValueError("independent provider output verification failed")
            acceptance = plan.get("acceptance_criteria", {})
            rules = {name: acceptance.get(name, {}) for name in process.produces}
            self.engine._verify_output_contract(outputs, rules)
            fingerprint = digest({
                "process": asdict(process),
                "worker_version": self.engine.workers.version(process.capability),
                "inputs": current_input_ids,
            })
            published = self.engine.artifacts.publish_many_cached(
                outputs, producer=task_id, fingerprint=fingerprint,
                task_id=task_id, parent_artifacts=current_input_ids,
            )
        except Exception as exc:
            return {"status": "BLOCKED", "reason": f"witnessed_output_readback_failed:{type(exc).__name__}:{exc}"}
        return {
            "status": "ACCEPTED",
            "task_id": task_id,
            "effect_id": effect_id,
            "outputs": published,
            "independent_effect_state": "APPLIED",
            "worker_return_used_as_evidence": False,
            "downstream_release_permitted": False,
            "next_required_step": "resume_dag_from_durable_artifacts",
        }
