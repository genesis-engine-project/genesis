#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS CORE v0.9 — authority-gated execution, causal journal and release.

This module connects the existing canonical contracts, Decree, Authority,
planner/runtime, artifact registry, state reconstruction and independent
Witness. It is an additive integration layer; legacy v0.2/v0.5 mechanisms are
not modified. A release requires an externally held checkpoint adapter.
stdlib only.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
from typing import Any, Callable, Mapping
from uuid import uuid4

from decree_verification_v01 import verify_decree
from genesis_contracts_v01 import (
    RELEASE_SCHEMA, RUN_MANIFEST_SCHEMA, SCHEMA_VERSION, Status,
    authorize_intent, build_event, sha256_value, validate_evidence,
    validate_intent, validate_release, validate_run_manifest,
)
from independent_witness_v01 import (
    VERIFIER_ID, inspect_run, verify_final_release,
)
from planner_v06 import DAGPlanner, IntentSpec, ProcessCatalog
from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry
from state_reconstruction_v01 import reconstruct_state


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


class HashChainedJournal:
    """Exclusive-create, append-only canonical event journal."""

    def __init__(self, path: str | Path, run_id: str):
        self.path = Path(path)
        self.run_id = run_id
        self.events: list[dict] = []
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            raise FileExistsError(f"refusing to overwrite an existing run journal: {self.path}")

    @property
    def head_sha256(self) -> str:
        return self.events[-1]["event_hash"] if self.events else ""

    def append(self, kind: str, payload: Mapping[str, Any], actor: str) -> dict:
        event = build_event(
            run_id=self.run_id,
            sequence=len(self.events),
            kind=kind,
            actor=actor,
            occurred_at=_utc_now(),
            payload=payload,
            previous_event_hash=self.head_sha256 or None,
        )
        mode = "x" if not self.path.exists() else "a"
        with self.path.open(mode, encoding="utf-8") as stream:
            stream.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        self.events.append(event)
        return event


class _JournaledExecutionEngine(ExecutionEngine):
    """ExecutionEngine adapter that emits canonical hash-chained events."""

    def __init__(
        self, catalog: ProcessCatalog, workers: WorkerRegistry,
        artifacts: ArtifactRegistry, journal_path: str | Path,
        *, intent_id: str, decree_status: str, authority_status: str,
    ):
        super().__init__(catalog, workers, artifacts, journal_path=None)
        self._canonical_journal_path = Path(journal_path)
        self._intent_id = intent_id
        self._decree_status = decree_status
        self._authority_status = authority_status
        self.canonical_journal: HashChainedJournal | None = None

    def _event(self, run_id: str, event: str, **fields) -> None:
        if event == "RUN_STARTED":
            self.canonical_journal = HashChainedJournal(self._canonical_journal_path, run_id)
            self.canonical_journal.append(
                "RUN_STARTED",
                {"intent_id": self._intent_id, "goal_id": fields.get("goal_id")},
                "runtime",
            )
            self.canonical_journal.append(
                "DECREE_STATUS_CHANGED", {"status": self._decree_status}, "decree-gate"
            )
            self.canonical_journal.append(
                "AUTHORITY_STATUS_CHANGED", {"status": self._authority_status}, "authority-gate"
            )
            return

        journal = self.canonical_journal
        if journal is None:
            raise RuntimeError("runtime emitted an event before RUN_STARTED")

        if event == "TASK_QUEUED" or event.startswith("TASK_"):
            task_id = str(fields.get("task_id", "unknown"))
            status_token = event.removeprefix("TASK_")
            status_map = {
                "QUEUED": "NOT_RUN",
                "ACCEPTED": "PASS",
                "REUSED": "PASS",
                "FAILED": "FAIL",
                "BLOCKED": "BLOCKED",
                "CANCELLED": "BLOCKED",
            }
            status = status_map.get(status_token, "UNKNOWN")
            attempts = fields.get("attempts", 1)
            if not isinstance(attempts, int) or isinstance(attempts, bool) or attempts < 1:
                attempts = 1
            journal.append(
                "WORKER_STATUS_CHANGED",
                {
                    "worker_id": task_id, "execution_id": run_id,
                    "attempt": attempts, "status": status,
                },
                "runtime",
            )
            if status == "PASS":
                snapshot = self.artifacts.snapshot()
                by_id = {item["artifact_id"]: item for item in snapshot["artifacts"]}
                outputs = fields.get("outputs", {})
                if isinstance(outputs, Mapping):
                    for name, artifact_id in sorted(outputs.items()):
                        record = by_id.get(artifact_id) if isinstance(artifact_id, str) else None
                        if record is None:
                            continue
                        journal.append(
                            "ARTIFACT_REGISTERED",
                            {
                                "artifact_id": artifact_id,
                                "sha256": record["content_sha256"],
                                "name": name,
                            },
                            task_id,
                        )
            return

        if event == "RUN_FINISHED":
            status_map = {"ACCEPTED": "PASS", "FAILED": "FAIL", "PARTIAL": "PARTIAL"}
            journal.append(
                "RUN_STATUS_CHANGED",
                {"status": status_map.get(fields.get("status"), "UNKNOWN"),
                 "runtime_status": fields.get("status")},
                "runtime",
            )
            return

        # Preserve unexpected runtime signals as explicit UNKNOWN events.
        journal.append(
            "RUNTIME_OBSERVATION",
            {"source_event": event, "fields": fields, "status": "UNKNOWN"},
            "runtime",
        )


def _planner_intent(canonical_intent: Mapping[str, Any]) -> dict:
    return {
        "intent_id": canonical_intent["intent_id"],
        "objective": canonical_intent["objective"],
        "required_outputs": list(canonical_intent["required_outputs"]),
        "constraints": dict(canonical_intent.get("constraints", {})),
        "acceptance_criteria": dict(canonical_intent.get("acceptance_criteria", {})),
        "preferences": dict(canonical_intent.get("preferences", {})),
    }


def _manifest(
    *, run_id: str, intent_id: str, plan_id: str, status: str,
    event_head: str, artifacts: list[dict], evidence: list[dict],
    authority_refs: list[str],
) -> dict:
    return validate_run_manifest({
        "schema": RUN_MANIFEST_SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "intent_id": intent_id,
        "plan_id": plan_id,
        "execution_id": run_id,
        "status": status,
        "event_head_sha256": event_head,
        "created_at": _utc_now(),
        "artifact_refs": artifacts,
        "evidence_refs": evidence,
        "authority_decision_refs": authority_refs,
    })


def _release(
    *, run_id: str, intent_id: str, decision: str, status: str,
    manifest: Mapping[str, Any], artifacts: list[dict],
    evidence: list[dict], authority_refs: list[str],
) -> dict:
    return validate_release({
        "schema": RELEASE_SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "release_id": f"release:{run_id}",
        "run_id": run_id,
        "intent_id": intent_id,
        "status": status,
        "decision": decision,
        "manifest_sha256": sha256_value(manifest),
        "created_at": _utc_now(),
        "artifact_refs": artifacts,
        "evidence_refs": evidence,
        "authority_decision_refs": authority_refs,
    })


def _write_json_exclusive(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\\n")
        stream.flush()
        os.fsync(stream.fileno())


def _persist_evidence_bundle(
    journal_path: str | Path, *, run_id: str, events: list[dict],
    evidence: list[dict], manifest: Mapping[str, Any], release: Mapping[str, Any],
    state: Mapping[str, Any], witness: Mapping[str, Any], status: str,
    blockers: list[dict],
) -> str:
    journal = Path(journal_path)
    bundle_dir = journal.with_name(journal.stem + ".bundle")
    evidence_dir = bundle_dir / "evidence"
    evidence_dir.mkdir(parents=True, exist_ok=False)
    for item in evidence:
        _write_json_exclusive(evidence_dir / (item["evidence_id"] + ".json"), item)
    bundle = {
        "schema": "genesis.evidence-bundle",
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "evidence_refs": [
            {"evidence_id": item["evidence_id"],
             "subject_sha256": item["subject_sha256"],
             "status": item["status"]}
            for item in evidence
        ],
    }
    _write_json_exclusive(bundle_dir / "evidence_bundle.json", bundle)
    _write_json_exclusive(bundle_dir / "run_manifest.json", manifest)
    _write_json_exclusive(bundle_dir / "release.json", release)
    _write_json_exclusive(bundle_dir / "state.json", state)
    _write_json_exclusive(bundle_dir / "witness.json", witness)
    _write_json_exclusive(bundle_dir / "run_summary.json", {
        "schema": "genesis.run-summary", "schema_version": SCHEMA_VERSION,
        "run_id": run_id, "status": status, "event_count": len(events),
        "event_head_sha256": events[-1]["event_hash"] if events else None,
        "journal_path": str(journal), "evidence_bundle_path": str(bundle_dir / "evidence_bundle.json"),
        "blockers": blockers,
    })
    return str(bundle_dir)


def _blocked_run(
    *, intent_id: str, journal_path: str | Path, decree_status: str,
    authority_status: str, reason: str, authority_refs: list[str],
    plan_id: str = "not-planned",
) -> dict:
    run_id = str(uuid4())
    journal = HashChainedJournal(journal_path, run_id)
    journal.append("RUN_STARTED", {"intent_id": intent_id}, "genesis-core")
    journal.append("DECREE_STATUS_CHANGED", {"status": decree_status}, "decree-gate")
    journal.append("AUTHORITY_STATUS_CHANGED", {"status": authority_status}, "authority-gate")
    journal.append("RUN_STATUS_CHANGED", {"status": "BLOCKED", "reason": reason}, "genesis-core")
    journal.append("RELEASE_DECIDED", {"decision": "HOLD", "reason": reason}, "release-gate")
    manifest = _manifest(
        run_id=run_id, intent_id=intent_id, plan_id=plan_id, status="BLOCKED",
        event_head=journal.head_sha256, artifacts=[], evidence=[], authority_refs=authority_refs,
    )
    release = _release(
        run_id=run_id, intent_id=intent_id, decision="HOLD", status="BLOCKED",
        manifest=manifest, artifacts=[], evidence=[], authority_refs=authority_refs,
    )
    state = reconstruct_state(journal.events)
    witness = {"status": "BLOCKED", "reason": reason}
    blockers = [{"kind": "preflight", "reason": reason}]
    bundle_path = _persist_evidence_bundle(
        journal_path, run_id=run_id, events=journal.events, evidence=[],
        manifest=manifest, release=release, state=state, witness=witness,
        status="BLOCKED", blockers=blockers,
    )
    return {
        "schema": "genesis.core-run.v0.9", "status": "BLOCKED",
        "run_id": run_id, "reason": reason, "run": None,
        "events": journal.events, "manifest": manifest, "release": release,
        "evidence": [], "state": state,
        "witness": witness, "blockers": blockers,
        "evidence_bundle_path": bundle_path,
    }


def execute_genesis(
    intent: Mapping[str, Any],
    catalog: ProcessCatalog,
    workers: WorkerRegistry,
    *,
    decree: Mapping[str, Any] | None,
    decree_policy: Mapping[str, Any] | None,
    decree_signature_verifier: Callable[[Mapping[str, Any]], bool] | None,
    authority_decision: Mapping[str, Any] | None,
    authority_policy: Mapping[str, Any] | None,
    authority_signature_verifier: Callable[[Mapping[str, Any]], bool] | None,
    journal_path: str | Path,
    artifact_store_path: str | Path | None = None,
    initial_artifacts: dict[str, Any] | None = None,
    approval_evidence: set[str] | None = None,
    max_retries: int = 0,
    checkpoint_writer: Callable[[Mapping[str, Any]], Mapping[str, Any]] | None = None,
    checkpoint_verifier: Callable[[Mapping[str, Any], Mapping[str, Any]], bool] | None = None,
    now: datetime | None = None,
) -> dict:
    """Run one intent through Decree, Authority, Runtime, Witness and Release.

    Signature verification and trusted checkpoint custody are injected
    interfaces. No permissive default exists. If either is unavailable, the
    system blocks or holds release rather than manufacturing a PASS.
    """
    try:
        canonical_intent = validate_intent(intent)
        spec = IntentSpec.from_mapping(_planner_intent(canonical_intent))
    except (TypeError, ValueError) as exc:
        return {"schema": "genesis.core-run.v0.9", "status": "FAIL",
                "reason": f"intent_invalid: {exc}", "run": None}

    decree_result = verify_decree(
        decree,
        intent_id=canonical_intent["intent_id"],
        action="execute",
        required_scope=["action:release"] + [
            f"artifact:{name}" for name in canonical_intent["required_outputs"]
        ],
        policy=decree_policy,
        signature_verifier=decree_signature_verifier,
        now=now,
    )
    authority_result = authorize_intent(
        canonical_intent, authority_decision,
        policy=authority_policy,
        signature_verifier=authority_signature_verifier,
        now=now,
    )
    authority_refs = []
    if isinstance(decree, Mapping) and isinstance(decree.get("decree_id"), str):
        authority_refs.append(decree["decree_id"])
    if isinstance(authority_decision, Mapping) and isinstance(authority_decision.get("decision_id"), str):
        authority_refs.append(authority_decision["decision_id"])

    if decree_result["status"] != Status.PASS.value or authority_result["status"] != Status.PASS.value:
        blocked = _blocked_run(
            intent_id=canonical_intent["intent_id"], journal_path=journal_path,
            decree_status=decree_result["status"], authority_status=authority_result["status"],
            reason=f"preflight_denied: decree={decree_result['status']}; authority={authority_result['status']}",
            authority_refs=authority_refs,
        )
        blocked["decree"] = decree_result
        blocked["authority"] = authority_result
        return blocked

    if max_retries != 0:
        return _blocked_run(
            intent_id=canonical_intent["intent_id"], journal_path=journal_path,
            decree_status="PASS", authority_status="PASS",
            reason="automatic_retry_disabled_until_NOT_EXECUTED_supervisor_evidence_is_integrated",
            authority_refs=authority_refs,
        )

    planner = DAGPlanner(catalog)
    plan = planner.plan_intent(spec, workers.capabilities)
    if plan.get("status") != "READY":
        return _blocked_run(
            intent_id=canonical_intent["intent_id"], journal_path=journal_path,
            decree_status="PASS", authority_status="PASS",
            reason=f"planning_blocked: {plan.get('reason', 'capability_or_dependency_gap')}",
            authority_refs=authority_refs,
            plan_id=str(plan.get("goal_id") or "blocked-plan"),
        )

    missing_approvals = set(plan.get("required_approvals", ())) - set(approval_evidence or ())
    if missing_approvals:
        return _blocked_run(
            intent_id=canonical_intent["intent_id"], journal_path=journal_path,
            decree_status="PASS", authority_status="PASS",
            reason="required_approval_evidence_missing: " + ", ".join(sorted(missing_approvals)),
            authority_refs=authority_refs, plan_id=str(plan.get("goal_id") or "plan"),
        )

    if artifact_store_path is None:
        return _blocked_run(
            intent_id=canonical_intent["intent_id"], journal_path=journal_path,
            decree_status="PASS", authority_status="PASS",
            reason="durable_artifact_store_path_required",
            authority_refs=authority_refs, plan_id=str(plan.get("goal_id") or "plan"),
        )

    artifacts = ArtifactRegistry(artifact_store_path)
    engine = _JournaledExecutionEngine(
        catalog, workers, artifacts, journal_path,
        intent_id=canonical_intent["intent_id"],
        decree_status="PASS", authority_status="PASS",
    )
    run = engine.execute(
        plan,
        initial_artifacts=initial_artifacts or {},
        max_retries=max_retries,
        approval_evidence=approval_evidence or set(),
    )
    journal = engine.canonical_journal
    if journal is None:
        return {"schema": "genesis.core-run.v0.9", "status": "FAIL",
                "reason": "runtime_did_not_emit_run_start", "run": run}

    snapshot = artifacts.snapshot()
    preliminary = inspect_run(
        journal.events, snapshot, list(canonical_intent["required_outputs"])
    )
    evidence = preliminary.get("evidence", []) if preliminary.get("status") == "PASS" else []
    for item in evidence:
        validate_evidence(item)
        journal.append(
            "EVIDENCE_REGISTERED",
            {
                "evidence_id": item["evidence_id"],
                "subject_sha256": item["subject_sha256"],
                "status": item["status"],
                "verifier_id": item["verifier_id"],
                "producer_id": item["producer_id"],
            },
            VERIFIER_ID,
        )

    has_checkpoint = callable(checkpoint_writer) and callable(checkpoint_verifier)
    authority_scopes = authority_decision.get("scope", []) if isinstance(authority_decision, Mapping) else []
    authority_record = authority_decision.get("authority", {}) if isinstance(authority_decision, Mapping) else {}
    principals = authority_policy.get("principals", {}) if isinstance(authority_policy, Mapping) else {}
    principal_policy = principals.get(authority_record.get("principal_id"), {}) if isinstance(principals, Mapping) else {}
    principal_actions = principal_policy.get("actions", []) if isinstance(principal_policy, Mapping) else []
    release_authorized = "release" in authority_scopes and "release" in principal_actions
    can_attempt_release = (
        preliminary.get("status") == "PASS" and has_checkpoint and release_authorized
    )
    decision = "RELEASE" if can_attempt_release else "HOLD"
    journal.append(
        "RELEASE_DECIDED",
        {
            "decision": decision,
            "reason": "independent_checks_passed" if can_attempt_release else (
                preliminary.get("reason") or (
                "external_checkpoint_unavailable" if not has_checkpoint
                else "release_authority_scope_missing" if not release_authorized
                else "release_gate_blocked"
            )
            ),
        },
        "release-gate",
    )

    artifact_by_id = {item["artifact_id"]: item for item in snapshot["artifacts"]}
    artifact_refs = []
    for name in canonical_intent["required_outputs"]:
        artifact_id = snapshot["latest"].get(name)
        record = artifact_by_id.get(artifact_id)
        if record:
            artifact_refs.append({
                "artifact_id": artifact_id, "sha256": record["content_sha256"],
            })
    evidence_refs = [{
        "evidence_id": item["evidence_id"],
        "subject_sha256": item["subject_sha256"],
        "status": item["status"],
    } for item in evidence]
    plan_id = str(plan.get("goal_id") or plan.get("plan_id") or "plan")
    manifest_status = "PASS" if can_attempt_release else (
        "PARTIAL" if run.get("status") == "ACCEPTED" else "BLOCKED"
    )
    manifest = _manifest(
        run_id=run["run_id"], intent_id=canonical_intent["intent_id"],
        plan_id=plan_id, status=manifest_status,
        event_head=journal.head_sha256, artifacts=artifact_refs,
        evidence=evidence_refs, authority_refs=authority_refs,
    )

    checkpoint_receipt = None
    checkpoint_payload = None
    checkpoint_status = "ABSENT" if not has_checkpoint else "NOT_RUN"
    state_without_anchor = reconstruct_state(journal.events)
    if can_attempt_release and state_without_anchor.get("status") == "PASS":
        state_checkpoint = {
            "sequence": state_without_anchor["sequence"],
            "event_head_sha256": state_without_anchor["event_head_sha256"],
            "state_sha256": state_without_anchor["state_sha256"],
        }
        checkpoint_payload = {
            "run_id": run["run_id"],
            **state_checkpoint,
            "manifest_sha256": sha256_value(manifest),
        }
        try:
            checkpoint_receipt = checkpoint_writer(checkpoint_payload)
            anchored = checkpoint_verifier(checkpoint_receipt, checkpoint_payload)
        except Exception:
            anchored = False
        if anchored is not True:
            checkpoint_status = "FAIL"
            journal.append(
                "RELEASE_DECIDED",
                {"decision": "HOLD", "reason": "external_checkpoint_failed"},
                "release-gate",
            )
            manifest_status = "BLOCKED"
            manifest = _manifest(
                run_id=run["run_id"], intent_id=canonical_intent["intent_id"],
                plan_id=plan_id, status=manifest_status,
                event_head=journal.head_sha256, artifacts=artifact_refs,
                evidence=evidence_refs, authority_refs=authority_refs,
            )
            decision = "HOLD"
            checkpoint_receipt = None
            checkpoint_payload = None
            state = reconstruct_state(journal.events)
        else:
            checkpoint_status = "PASS"
            state = reconstruct_state(journal.events, trusted_checkpoint=state_checkpoint)
    else:
        state = state_without_anchor
        if decision == "RELEASE":
            journal.append(
                "RELEASE_DECIDED",
                {"decision": "HOLD", "reason": "state_reconstruction_failed"},
                "release-gate",
            )
            decision = "HOLD"
            manifest = _manifest(
                run_id=run["run_id"], intent_id=canonical_intent["intent_id"],
                plan_id=plan_id, status="BLOCKED",
                event_head=journal.head_sha256, artifacts=artifact_refs,
                evidence=evidence_refs, authority_refs=authority_refs,
            )
            state = reconstruct_state(journal.events)

    if decision == "RELEASE" and checkpoint_receipt is not None:
        release = _release(
            run_id=run["run_id"], intent_id=canonical_intent["intent_id"],
            decision="RELEASE", status="PASS", manifest=manifest,
            artifacts=artifact_refs, evidence=evidence_refs,
            authority_refs=authority_refs,
        )
        witness = verify_final_release(
            journal.events, snapshot, evidence, manifest, release,
            checkpoint_receipt, checkpoint_verifier,
            state_sha256=state["state_sha256"],
        )
        if witness.get("status") != "PASS":
            journal.append(
                "RELEASE_DECIDED",
                {"decision": "HOLD", "reason": "final_witness_failed"},
                "release-gate",
            )
            manifest = _manifest(
                run_id=run["run_id"], intent_id=canonical_intent["intent_id"],
                plan_id=plan_id, status="BLOCKED",
                event_head=journal.head_sha256, artifacts=artifact_refs,
                evidence=evidence_refs, authority_refs=authority_refs,
            )
            release = _release(
                run_id=run["run_id"], intent_id=canonical_intent["intent_id"],
                decision="HOLD", status="BLOCKED", manifest=manifest,
                artifacts=artifact_refs, evidence=evidence_refs,
                authority_refs=authority_refs,
            )
            state = reconstruct_state(journal.events)
            decision = "HOLD"
    else:
        status = manifest.get("status", "BLOCKED")
        release = _release(
            run_id=run["run_id"], intent_id=canonical_intent["intent_id"],
            decision="HOLD", status=status, manifest=manifest,
            artifacts=artifact_refs, evidence=evidence_refs,
            authority_refs=authority_refs,
        )
        witness = {
            "status": preliminary.get("status", "UNKNOWN"),
            "reason": preliminary.get("reason", "external_checkpoint_unavailable"),
            "external_checkpoint": checkpoint_status,
        }

    final_status = "PASS" if decision == "RELEASE" and witness.get("status") == "PASS" else (
        "PARTIAL" if run.get("status") == "ACCEPTED" else "BLOCKED"
    )
    blockers = [] if final_status == "PASS" else [{
        "kind": "release_gate",
        "reason": witness.get("reason", "release_not_authorized"),
    }]
    bundle_path = _persist_evidence_bundle(
        journal_path, run_id=run["run_id"], events=journal.events,
        evidence=evidence, manifest=manifest, release=release,
        state=state, witness=witness, status=final_status, blockers=blockers,
    )
    return {
        "schema": "genesis.core-run.v0.9",
        "status": final_status,
        "run_id": run["run_id"],
        "run": run,
        "plan": plan,
        "events": journal.events,
        "manifest": manifest,
        "release": release,
        "evidence": evidence,
        "state": state,
        "witness": witness,
        "blockers": blockers,
        "decree": decree_result,
        "authority": authority_result,
        "evidence_bundle_path": bundle_path,
    }
