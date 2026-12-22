#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.8 — one-call Intent -> verified artifact execution.

This is an integration boundary over the existing v0.6 planner/runtime.
It does not invent media providers: callers register real workers explicitly.
A run is successful only when the runtime accepts and every requested output
has a content-addressed artifact record in the registry.
"""
from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from planner_v06 import DAGPlanner, IntentSpec, ProcessCatalog
from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry


def execute_intent(
    intent: IntentSpec | dict,
    catalog: ProcessCatalog,
    workers: WorkerRegistry,
    *,
    artifacts: ArtifactRegistry | None = None,
    journal_path: str | Path | None = None,
    initial_artifacts: dict[str, Any] | None = None,
    approval_evidence: set[str] | None = None,
    max_retries: int = 1,
) -> dict:
    """Compile and execute an intent; return a reproducible evidence envelope.

    BLOCKED plans and missing approvals are returned as explicit outcomes.
    No output is promoted as final unless ExecutionEngine accepts the complete
    plan and every intent.required_outputs entry resolves in the artifact store.
    """
    spec = IntentSpec.from_mapping(intent) if isinstance(intent, dict) else intent
    spec.validate()
    registry = artifacts or ArtifactRegistry()
    planner = DAGPlanner(catalog)
    plan = planner.plan_intent(spec, workers.capabilities)

    if plan.get("status") != "READY":
        return {
            "schema": "GENESIS-INTENT-RUN-0.8",
            "status": "BLOCKED",
            "intent_id": spec.intent_id,
            "plan": plan,
            "run": None,
            "final_artifacts": {},
            "blockers": plan.get("capability_gaps", []),
        }

    if initial_artifacts is not None and not isinstance(initial_artifacts, dict):
        return {
            "schema": "GENESIS-INTENT-RUN-0.8",
            "status": "BLOCKED",
            "intent_id": spec.intent_id,
            "plan": plan,
            "run": None,
            "final_artifacts": {},
            "blockers": [{"kind": "invalid_initial_artifacts"}],
        }
    execution_initial_artifacts = dict(initial_artifacts or {})
    if spec.project_brief is not None:
        brief_value = {
            "schema": "GENESIS-PROJECT-BRIEF-0.1",
            "intent_id": spec.intent_id,
            "fields": asdict(spec.project_brief),
        }
        existing_brief = execution_initial_artifacts.get("project_brief")
        if existing_brief is not None and existing_brief != brief_value:
            return {
                "schema": "GENESIS-INTENT-RUN-0.8",
                "status": "BLOCKED",
                "intent_id": spec.intent_id,
                "plan": plan,
                "run": None,
                "final_artifacts": {},
                "blockers": [{"kind": "project_brief_conflict"}],
            }
        execution_initial_artifacts["project_brief"] = brief_value

    engine = ExecutionEngine(catalog, workers, registry, journal_path)
    run = engine.execute(
        plan,
        initial_artifacts=execution_initial_artifacts,
        max_retries=max_retries,
        approval_evidence=approval_evidence,
    )
    # Use the immutable end-of-run snapshot captured by ExecutionEngine.
    # A second live registry read could observe artifacts published by a
    # concurrent run and accidentally attribute them to this intent.
    snapshot = run.get("artifacts")
    if (not isinstance(snapshot, dict)
            or not isinstance(snapshot.get("artifacts"), list)
            or not isinstance(snapshot.get("latest"), dict)):
        return {
            "schema": "GENESIS-INTENT-RUN-0.8",
            "status": "BLOCKED",
            "intent_id": spec.intent_id,
            "objective": spec.objective,
            "plan": plan,
            "run": run,
            "final_artifacts": {},
            "blockers": [{"kind": "runtime", "reason": "run_artifact_snapshot_unavailable"}],
            "evidence": {
                "catalog_version": plan.get("catalog_version"),
                "runtime_schema": run.get("schema"),
                "run_id": run.get("run_id"),
                "requested_outputs": list(spec.required_outputs),
            },
        }
    by_id = {
        item["artifact_id"]: item for item in snapshot["artifacts"]
        if isinstance(item, dict) and isinstance(item.get("artifact_id"), str)
    }
    final_artifacts = {}
    missing = []
    for name in spec.required_outputs:
        artifact_id = snapshot["latest"].get(name)
        if artifact_id is None or artifact_id not in by_id:
            missing.append(name)
        else:
            final_artifacts[name] = by_id[artifact_id]

    project_brief_artifact_id = snapshot["latest"].get("project_brief") if spec.project_brief is not None else None
    project_brief_record = by_id.get(project_brief_artifact_id) if project_brief_artifact_id else None
    project_brief_missing = spec.project_brief is not None and project_brief_record is None
    accepted = run.get("status") == "ACCEPTED" and not missing and not project_brief_missing
    status = "ACCEPTED" if accepted else run.get("status", "UNKNOWN")
    blockers = []
    if missing:
        blockers.append({"kind": "missing_final_artifacts", "outputs": missing})
    if project_brief_missing:
        blockers.append({"kind": "missing_project_brief_artifact"})
    if run.get("missing_approvals"):
        blockers.append({
            "kind": "missing_approvals",
            "approvals": run["missing_approvals"],
        })
    if run.get("reason"):
        blockers.append({"kind": "runtime", "reason": run["reason"]})

    return {
        "schema": "GENESIS-INTENT-RUN-0.8",
        "status": status,
        "intent_id": spec.intent_id,
        "objective": spec.objective,
        "plan": plan,
        "run": run,
        "final_artifacts": final_artifacts if accepted else {},
        "blockers": blockers,
        "evidence": {
            "catalog_version": plan.get("catalog_version"),
            "runtime_schema": run.get("schema"),
            "run_id": run.get("run_id"),
            "artifact_count": snapshot["artifact_count"],
            "requested_outputs": list(spec.required_outputs),
            "project_brief_artifact_id": project_brief_artifact_id,
            "project_brief_sha256": project_brief_record.get("content_sha256") if project_brief_record else None,
        },
    }
