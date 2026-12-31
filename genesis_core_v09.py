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
import hashlib
import json
import os
import sys
from pathlib import Path
from threading import Lock
from typing import Any, Callable, Mapping
from uuid import uuid4

from decree_verification_v01 import verify_decree
from genesis_contracts_v01 import (
    RELEASE_SCHEMA, RUN_MANIFEST_SCHEMA, SCHEMA_VERSION, Status,
    authorize_intent, build_event, sha256_value, validate_evidence,
    validate_intent, validate_release, validate_run_manifest,
)
from independent_witness_v01 import (
    VERIFIER_ID, inspect_run, verify_final_release, verify_media_file,
)
from planner_v06 import DAGPlanner, IntentSpec, ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, ExecutionEngine, WorkerRegistry
from state_reconstruction_v01 import StateProjector, reconstruct_state
from semantic_core_v01 import validate_semantic_assessment

# CD-12: a full event replay is re-verified against the incremental
# projection every time the journal reaches this many events. This bounds
# the cost of checkpointing at O(N) per 32 appends instead of O(N) per
# append (O(N^2) per run) while keeping an independent cross-check alive.
CHECKPOINT_RESYNC_INTERVAL = 32


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


class HashChainedJournal:
    """Exclusive-create, append-only canonical event journal."""

    def __init__(
        self, path: str | Path, run_id: str,
        checkpoint_writer: Callable[[Mapping[str, Any]], Mapping[str, Any]] | None = None,
        checkpoint_verifier: Callable[[Mapping[str, Any], Mapping[str, Any]], bool] | None = None,
    ):
        self.path = Path(path)
        self.run_id = run_id
        self.events: list[dict] = []
        self._lock = Lock()
        self.checkpoint_writer = checkpoint_writer
        self.checkpoint_verifier = checkpoint_verifier
        self.latest_checkpoint_payload = None
        self.latest_checkpoint_receipt = None
        self.checkpoint_status = "ABSENT" if not callable(checkpoint_writer) else "NOT_RUN"
        # CD-12: surfaced checkpoint failure state. The status vocabulary is
        # unchanged; checkpoint_error records the actual failure reason so a
        # swallowed exception can no longer degrade into a silent UNKNOWN.
        self.checkpoint_error: str | None = None
        self.checkpoint_failures: int = 0
        self._projection: StateProjector | None = None
        self._projection_broken = False
        self._resync_interval = CHECKPOINT_RESYNC_INTERVAL
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            raise FileExistsError(f"refusing to overwrite an existing run journal: {self.path}")

    @property
    def head_sha256(self) -> str:
        return self.events[-1]["event_hash"] if self.events else ""

    def append(self, kind: str, payload: Mapping[str, Any], actor: str) -> dict:
        with self._lock:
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
            if callable(self.checkpoint_writer) and callable(self.checkpoint_verifier):
                self._update_checkpoint()
            return event


    def _update_checkpoint(self) -> None:
        """Advance the incremental projection and anchor one checkpoint.

        CD-12 fix, two parts:
        1. The projection advances incrementally (O(1) amortized per append
           instead of a full O(N) replay per append, which made runs O(N^2)).
           A periodic full-replay resync cross-checks the incremental state;
           divergence is a hard FAIL, not a silent UNKNOWN.
        2. Checkpoint failures are surfaced in ``checkpoint_error`` and
           ``checkpoint_failures`` instead of being swallowed; a failed
           state projection records its reason, and a transient checkpoint
           adapter exception no longer vanishes.
        """
        if self._projection_broken:
            # Fail closed for the rest of the run: once the incremental
            # projection diverged from the full replay, its hashes must not
            # be trusted again without a fresh external anchor.
            self.checkpoint_status = "FAIL"
            return
        try:
            if self._projection is None:
                self._projection = StateProjector(self.run_id)
            outcome = self._projection.extend([self.events[-1]])
            if outcome is not None:
                self.checkpoint_status = "UNKNOWN"
                self.checkpoint_error = "state_projection:" + str(outcome.get("reason"))
                return
            checkpoint_payload = {
                "run_id": self.run_id,
                "sequence": len(self.events) - 1,
                "event_head_sha256": self.head_sha256,
                "state_sha256": sha256_value(self._projection.state),
            }
            if self._resync_due():
                full = reconstruct_state(self.events)
                if (full.get("status") != "PASS"
                        or full.get("state_sha256") != checkpoint_payload["state_sha256"]):
                    self._projection_broken = True
                    self.checkpoint_status = "FAIL"
                    self.checkpoint_failures += 1
                    self.checkpoint_error = (
                        "projection_divergence: incremental state does not match full replay"
                    )
                    return
            receipt = self.checkpoint_writer(checkpoint_payload)
            if self.checkpoint_verifier(receipt, checkpoint_payload) is True:
                self.latest_checkpoint_payload = checkpoint_payload
                self.latest_checkpoint_receipt = receipt
                self.checkpoint_status = "PASS"
                self.checkpoint_error = None
            else:
                self.checkpoint_status = "FAIL"
        except Exception as exc:
            self.checkpoint_status = "UNKNOWN"
            self.checkpoint_failures += 1
            self.checkpoint_error = f"{type(exc).__name__}: {exc}"

    def _resync_due(self) -> bool:
        return (
            self._resync_interval > 0
            and len(self.events) % self._resync_interval == 0
        )


class _JournaledExecutionEngine(ExecutionEngine):
    """ExecutionEngine adapter that emits canonical hash-chained events."""

    def __init__(
        self, catalog: ProcessCatalog, workers: WorkerRegistry,
        artifacts: ArtifactRegistry, journal_path: str | Path,
        *, intent_id: str, decree_status: str, authority_status: str,
        intent_sha256: str, semantic_required: bool = False,
        required_outputs: list[str] | None = None,
        checkpoint_writer=None, checkpoint_verifier=None,
    ):
        super().__init__(catalog, workers, artifacts, journal_path=None)
        self._canonical_journal_path = Path(journal_path)
        self._intent_id = intent_id
        self._decree_status = decree_status
        self._authority_status = authority_status
        self._intent_sha256 = intent_sha256
        self._semantic_required = semantic_required
        self._required_outputs = list(required_outputs or [])
        self._checkpoint_writer = checkpoint_writer
        self._checkpoint_verifier = checkpoint_verifier
        self.canonical_journal: HashChainedJournal | None = None

    def _event(self, run_id: str, event: str, **fields) -> None:
        if event == "RUN_STARTED":
            self.canonical_journal = HashChainedJournal(
                self._canonical_journal_path, run_id,
                checkpoint_writer=self._checkpoint_writer,
                checkpoint_verifier=self._checkpoint_verifier,
            )
            self.canonical_journal.append(
                "RUN_STARTED",
                {"intent_id": self._intent_id, "goal_id": fields.get("goal_id"),
                 "intent_sha256": self._intent_sha256,
                 "semantic_required": self._semantic_required,
                 "required_outputs": self._required_outputs},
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
            attempts = fields.get("attempts", fields.get("attempt", 1))
            if not isinstance(attempts, int) or isinstance(attempts, bool) or attempts < 1:
                attempts = 1
            artifacts_to_register = []
            registration_error = None
            if status == "PASS":
                snapshot = self.artifacts.snapshot()
                by_id = {item["artifact_id"]: item for item in snapshot["artifacts"]}
                outputs = fields.get("outputs", {})
                if not isinstance(outputs, Mapping):
                    registration_error = "worker outputs must be an object"
                else:
                    for name, artifact_id in sorted(outputs.items(), key=lambda item: str(item[0])):
                        record = by_id.get(artifact_id) if isinstance(artifact_id, str) else None
                        if not isinstance(name, str) or not name or record is None:
                            registration_error = (
                                "worker output references an unknown artifact or invalid name: "
                                + repr(name)
                            )
                            break
                        artifacts_to_register.append((name, artifact_id, record))
                if registration_error is not None:
                    # Never journal PASS when the worker's claimed outputs
                    # cannot be resolved to registered, content-addressed artifacts.
                    status = "FAIL"
                    status_token = "ARTIFACT_REGISTRATION_REJECTED"
            worker_event = {
                "worker_id": task_id, "execution_id": run_id,
                "attempt": attempts, "status": status, "phase": status_token,
            }
            if registration_error is not None:
                worker_event["error"] = registration_error
            journal.append("WORKER_STATUS_CHANGED", worker_event, "runtime")
            if status == "PASS":
                for name, artifact_id, record in artifacts_to_register:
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
        stream.write(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def _persist_evidence_bundle(
    journal_path: str | Path, *, run_id: str, events: list[dict],
    evidence: list[dict], manifest: Mapping[str, Any], release: Mapping[str, Any],
    state: Mapping[str, Any], witness: Mapping[str, Any], status: str,
    blockers: list[dict], checkpoint_receipt: Mapping[str, Any] | None = None,
    checkpoint_payload: Mapping[str, Any] | None = None,
    checkpoint_status: str = "ABSENT",
    checkpoint_error: str | None = None,
    checkpoint_failures: int = 0,
    semantic_assessment: Mapping[str, Any] | None = None,
    semantic_verification: Mapping[str, Any] | None = None,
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
    if semantic_assessment is not None:
        _write_json_exclusive(bundle_dir / "semantic_assessment.json", semantic_assessment)
    if semantic_verification is not None:
        _write_json_exclusive(bundle_dir / "semantic_verification.json", semantic_verification)
    if checkpoint_payload is not None or checkpoint_receipt is not None:
        _write_json_exclusive(bundle_dir / "checkpoint.json", {
            "schema": "genesis.external-checkpoint-record",
            "schema_version": SCHEMA_VERSION,
            "status": checkpoint_status,
            "payload": checkpoint_payload,
            "receipt": checkpoint_receipt,
            "checkpoint_error": checkpoint_error,
            "checkpoint_failures": checkpoint_failures,
        })
    _write_json_exclusive(bundle_dir / "run_summary.json", {
        "schema": "genesis.run-summary", "schema_version": SCHEMA_VERSION,
        "run_id": run_id, "status": status, "event_count": len(events),
        "event_head_sha256": events[-1]["event_hash"] if events else None,
        "journal_path": str(journal), "evidence_bundle_path": str(bundle_dir / "evidence_bundle.json"),
        "checkpoint_status": checkpoint_status,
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
        "checkpoint_receipt": None,
        "checkpoint_payload": None,
        "checkpoint_status": "ABSENT",
        "journal_checkpoint_status": journal.checkpoint_status,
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
    artifact_verifier: Callable[[Mapping[str, Any]], Mapping[str, Any] | bool] | None = None,
    semantic_assessor: Callable[[Mapping[str, Any], Mapping[str, Any]], Mapping[str, Any]] | None = None,
    now: datetime | None = None,
) -> dict:
    """Run one intent through Decree, Authority, Runtime, Witness and Release.

    Signature verification and trusted checkpoint custody are injected
    interfaces. No permissive default exists. If either is unavailable, the
    system blocks or holds release rather than manufacturing a PASS.
    """
    if Path(journal_path).exists():
        # A journal belongs to one run: never overwrite or extend it.
        return {"schema": "genesis.core-run.v0.9", "status": "BLOCKED",
                "reason": "journal_path_exists", "run": None}
    try:
        canonical_intent = validate_intent(intent)
        if not isinstance(initial_artifacts, (dict, type(None))):
            raise ValueError("initial_artifacts must be an object mapping names to values")
        seeded_names = list(initial_artifacts or {})
        if any(not isinstance(name, str) or not name.strip() for name in seeded_names):
            raise ValueError("initial_artifacts keys must be non-empty strings")
        planner_intent = _planner_intent(canonical_intent)
        constraints = dict(planner_intent.get("constraints", {}))
        declared_names = constraints.get("initial_artifacts", [])
        if not isinstance(declared_names, list) or any(
            not isinstance(name, str) or not name.strip() for name in declared_names
        ):
            raise ValueError("constraints.initial_artifacts must be a list of non-empty strings")
        constraints["initial_artifacts"] = list(dict.fromkeys([*declared_names, *seeded_names]))
        planner_intent["constraints"] = constraints
        spec = IntentSpec.from_mapping(planner_intent)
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

    semantic_required = bool(
        (canonical_intent.get("acceptance_criteria") or {}).get("semantic_review_required", False)
    )
    artifacts = ArtifactRegistry(artifact_store_path)
    engine = _JournaledExecutionEngine(
        catalog, workers, artifacts, journal_path,
        intent_id=canonical_intent["intent_id"],
        decree_status="PASS", authority_status="PASS",
        intent_sha256=sha256_value(canonical_intent),
        semantic_required=semantic_required,
        required_outputs=list(canonical_intent["required_outputs"]),
        checkpoint_writer=checkpoint_writer,
        checkpoint_verifier=checkpoint_verifier,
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
        journal.events, snapshot, list(canonical_intent["required_outputs"]),
        artifact_verifier=artifact_verifier,
    )
    evidence = preliminary.get("evidence", []) if preliminary.get("status") == "PASS" else []
    # Keep artifact-integrity attestations separate from semantic claim evidence.
    # The independent release Witness accepts only its own exact-artifact attestation;
    # semantic evidence is verified by Semantic Core and bound through its journal event.
    release_evidence = list(evidence)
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

    semantic_assessment_record = None
    semantic_result = {"status": "NOT_REQUIRED"}
    expected_semantic_artifacts = {}
    if semantic_required:
        artifact_by_id_for_semantic = {item["artifact_id"]: item for item in snapshot["artifacts"]}
        for output_name in canonical_intent["required_outputs"]:
            artifact_id = snapshot["latest"].get(output_name)
            record = artifact_by_id_for_semantic.get(artifact_id)
            if record is not None:
                expected_semantic_artifacts[output_name] = {
                    "artifact_id": artifact_id,
                    "content_sha256": record["content_sha256"],
                    "producer_id": record.get("producer"),
                }
        if not callable(semantic_assessor):
            semantic_result = {"status": "BLOCKED", "reason": "independent_semantic_assessor_unavailable"}
        else:
            try:
                assessor_response = semantic_assessor(canonical_intent, expected_semantic_artifacts)
            except Exception as exc:
                assessor_response = None
                semantic_result = {"status": "UNKNOWN", "reason": f"semantic_assessor_error:{type(exc).__name__}"}
            if isinstance(assessor_response, Mapping):
                assessment = assessor_response.get("assessment")
                raw_semantic_evidence = assessor_response.get("evidence", [])
                valid_semantic_evidence = []
                if isinstance(raw_semantic_evidence, list):
                    for item in raw_semantic_evidence:
                        try:
                            valid_semantic_evidence.append(validate_evidence(item))
                        except (TypeError, ValueError):
                            semantic_result = {"status": "FAIL", "reason": "semantic_evidence_contract_invalid"}
                            valid_semantic_evidence = []
                            break
                else:
                    semantic_result = {"status": "FAIL", "reason": "semantic_evidence_must_be_a_list"}
                if semantic_result.get("status") not in {"FAIL"}:
                    semantic_result = validate_semantic_assessment(
                        canonical_intent, assessment,
                        expected_artifacts=expected_semantic_artifacts,
                        evidence_records=valid_semantic_evidence,
                    )
                semantic_assessment_record = {
                    "assessment": dict(assessment) if isinstance(assessment, Mapping) else None,
                    "evidence": valid_semantic_evidence,
                }
                if semantic_result.get("status") == "PASS":
                    for item in valid_semantic_evidence:
                        evidence.append(item)
                        journal.append(
                            "EVIDENCE_REGISTERED",
                            {
                                "evidence_id": item["evidence_id"],
                                "subject_sha256": item["subject_sha256"],
                                "status": item["status"],
                                "verifier_id": item["verifier_id"],
                                "producer_id": item["producer_id"],
                            },
                            item["verifier_id"],
                        )
            elif semantic_result.get("status") not in {"UNKNOWN"}:
                semantic_result = {"status": "BLOCKED", "reason": "semantic_assessor_returned_no_assessment"}

        assessment_obj = semantic_assessment_record.get("assessment") if semantic_assessment_record else None
        try:
            semantic_digest = sha256_value(semantic_assessment_record) if semantic_assessment_record else None
        except (TypeError, ValueError):
            semantic_digest = None
        semantic_artifact_refs = [
            {"output_name": name, "artifact_id": item["artifact_id"], "sha256": item["content_sha256"]}
            for name, item in expected_semantic_artifacts.items()
        ]
        journal.append(
            "SEMANTIC_ASSESSMENT_REGISTERED",
            {
                "required": True,
                "status": semantic_result.get("status", "UNKNOWN"),
                "assessment_id": assessment_obj.get("assessment_id") if isinstance(assessment_obj, Mapping) else None,
                "assessment_sha256": semantic_digest,
                "reviewer_id": assessment_obj.get("reviewer_id") if isinstance(assessment_obj, Mapping) else None,
                "intent_sha256": sha256_value(canonical_intent),
                "artifact_refs": semantic_artifact_refs,
                "evidence_ids": [
                    item["evidence_id"] for item in (semantic_assessment_record or {}).get("evidence", [])
                ],
            },
            "semantic-gate",
        )

    has_checkpoint = callable(checkpoint_writer) and callable(checkpoint_verifier)
    authority_scopes = authority_decision.get("scope", []) if isinstance(authority_decision, Mapping) else []
    authority_record = authority_decision.get("authority", {}) if isinstance(authority_decision, Mapping) else {}
    principals = authority_policy.get("principals", {}) if isinstance(authority_policy, Mapping) else {}
    principal_policy = principals.get(authority_record.get("principal_id"), {}) if isinstance(principals, Mapping) else {}
    principal_actions = principal_policy.get("actions", []) if isinstance(principal_policy, Mapping) else []
    release_authorized = "release" in authority_scopes and "release" in principal_actions
    semantic_pass = not semantic_required or semantic_result.get("status") == "PASS"
    can_attempt_release = (
        preliminary.get("status") == "PASS" and has_checkpoint and release_authorized and semantic_pass
    )
    decision = "RELEASE" if can_attempt_release else "HOLD"
    journal.append(
        "RELEASE_DECIDED",
        {
            "decision": decision,
            "reason": "independent_checks_passed" if can_attempt_release else (
                preliminary.get("reason") or (
                f"semantic_gate_{semantic_result.get('status')}" if not semantic_pass
                else "external_checkpoint_unavailable" if not has_checkpoint
                else "release_authority_scope_missing" if not release_authorized
                else "release_gate_blocked"
            )
            ),
        },
        "release-gate",
    )

    artifact_by_id = {item["artifact_id"]: item for item in snapshot["artifacts"]}
    evidence_hash_by_artifact = {
        item.get("artifact_id"): item.get("subject_sha256")
        for item in release_evidence if isinstance(item, Mapping)
    }
    artifact_refs = []
    for name in canonical_intent["required_outputs"]:
        artifact_id = snapshot["latest"].get(name)
        record = artifact_by_id.get(artifact_id)
        if record:
            artifact_refs.append({
                "artifact_id": artifact_id,
                "sha256": evidence_hash_by_artifact.get(artifact_id, record["content_sha256"]),
            })
    evidence_refs = [{
        "evidence_id": item["evidence_id"],
        "subject_sha256": item["subject_sha256"],
        "status": item["status"],
    } for item in release_evidence]
    plan_id = str(plan.get("goal_id") or plan.get("plan_id") or "plan")
    manifest_status = "PASS" if can_attempt_release else (
        "BLOCKED" if semantic_required and not semantic_pass
        else "PARTIAL" if run.get("status") == "ACCEPTED" else "BLOCKED"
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
            journal.events, snapshot, release_evidence, manifest, release,
            checkpoint_receipt, checkpoint_verifier,
            state_sha256=state["state_sha256"],
            artifact_verifier=artifact_verifier,
        )
        witness["semantic_verification"] = semantic_result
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
            "status": "BLOCKED" if semantic_required and not semantic_pass else preliminary.get("status", "UNKNOWN"),
            "reason": (
                semantic_result.get("reason") or f"semantic_gate_{semantic_result.get('status')}"
                if semantic_required and not semantic_pass
                else preliminary.get("reason", "external_checkpoint_unavailable")
            ),
            "external_checkpoint": checkpoint_status,
            "semantic_verification": semantic_result,
        }

    final_status = "PASS" if decision == "RELEASE" and witness.get("status") == "PASS" else (
        "BLOCKED" if semantic_required and not semantic_pass
        else "PARTIAL" if run.get("status") == "ACCEPTED" else "BLOCKED"
    )
    blockers = [] if final_status == "PASS" else [{
        "kind": "release_gate",
        "reason": witness.get("reason", "release_not_authorized"),
    }]
    bundle_path = _persist_evidence_bundle(
        journal_path, run_id=run["run_id"], events=journal.events,
        evidence=evidence, manifest=manifest, release=release,
        state=state, witness=witness, status=final_status, blockers=blockers,
        checkpoint_receipt=checkpoint_receipt, checkpoint_payload=checkpoint_payload,
        checkpoint_status=checkpoint_status,
        checkpoint_error=journal.checkpoint_error,
        checkpoint_failures=journal.checkpoint_failures,
        semantic_assessment=semantic_assessment_record,
        semantic_verification=semantic_result,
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
        "checkpoint_receipt": checkpoint_receipt,
        "checkpoint_payload": checkpoint_payload,
        "checkpoint_status": checkpoint_status,
        "journal_checkpoint_status": journal.checkpoint_status,
        "journal_checkpoint_error": journal.checkpoint_error,
        "journal_checkpoint_failures": journal.checkpoint_failures,
        "semantic_assessment": semantic_assessment_record,
        "semantic_verification": semantic_result,
        "decree": decree_result,
        "authority": authority_result,
        "evidence_bundle_path": bundle_path,
    }



def execute_genesis_media(
    pipeline_manifest: Mapping[str, Any],
    *,
    decree: Mapping[str, Any] | None,
    decree_policy: Mapping[str, Any] | None,
    decree_signature_verifier: Callable[[Mapping[str, Any]], bool] | None,
    authority_decision: Mapping[str, Any] | None,
    authority_policy: Mapping[str, Any] | None,
    authority_signature_verifier: Callable[[Mapping[str, Any]], bool] | None,
    sandbox_root: str | Path,
    journal_path: str | Path,
    artifact_store_path: str | Path,
    ffprobe: str = "ffprobe",
    mode: str = "sandbox",
    now: datetime | None = None,
    production_engine: Mapping[str, Any] | None = None,
) -> dict:
    """Connect the real media pipeline to CORE while keeping production paused.

    Only sandbox mode is executable. All persistent media/runtime/release paths
    must remain under sandbox_root. By default this uses the generic media
    pipeline workers. When production_engine is supplied, the existing
    real_video_runtime_v08 workers are registered into that same pipeline;
    no second Runtime or release manifest is created. Engine, project and
    episode-config paths must all be inside sandbox_root. The media pipeline's
    RELEASE_CANDIDATE is independently re-hashed and ffprobed by this module's
    Witness; canonical GENESIS release remains HOLD.
    """
    raw_intent = pipeline_manifest.get("intent") if isinstance(pipeline_manifest, Mapping) else None
    if not isinstance(raw_intent, Mapping):
        return {"schema": "genesis.core-media-run.v0.9", "status": "FAIL",
                "reason": "pipeline_intent_missing"}
    intent_id = raw_intent.get("intent_id")
    if not isinstance(intent_id, str) or not intent_id.strip():
        return {"schema": "genesis.core-media-run.v0.9", "status": "FAIL",
                "reason": "pipeline_intent_id_missing"}

    if mode != "sandbox":
        return _blocked_run(
            intent_id=intent_id, journal_path=journal_path,
            decree_status="NOT_RUN", authority_status="NOT_RUN",
            reason="production_pause_active; only sandbox media execution is enabled",
            authority_refs=[],
        )

    try:
        root = Path(sandbox_root).resolve()
        root.mkdir(parents=True, exist_ok=True)
        paths = pipeline_manifest.get("paths")
        required_paths = ("binary_store", "runtime_state", "journal", "release_dir")
        if not isinstance(paths, Mapping) or any(key not in paths for key in required_paths):
            raise ValueError("pipeline paths are incomplete")
        for key in required_paths:
            candidate = Path(paths[key]).resolve()
            if not candidate.is_relative_to(root):
                raise ValueError(f"pipeline path escapes sandbox_root: {key}")
        if Path(paths["journal"]).resolve() == Path(journal_path).resolve():
            raise ValueError("media pipeline journal and canonical GENESIS journal must be separate")
        providers = pipeline_manifest.get("providers", {})
        if not isinstance(providers, Mapping):
            raise ValueError("pipeline providers must be an object")
        if production_engine is None:
            if not providers.get("video_command"):
                raise ValueError("sandbox media run requires an explicit video_command")
        else:
            if not isinstance(production_engine, Mapping):
                raise ValueError("production_engine must be an object")
            for key in ("project_root", "script_path", "config_path"):
                if not isinstance(production_engine.get(key), (str, Path)):
                    raise ValueError(f"production_engine.{key} is required")
            project_root = Path(production_engine["project_root"]).resolve()
            script_path = Path(production_engine["script_path"]).resolve()
            config_path = Path(production_engine["config_path"]).resolve()
            if not project_root.is_relative_to(root):
                raise ValueError("production_engine.project_root escapes sandbox_root")
            if not script_path.is_file() or not script_path.is_relative_to(project_root):
                raise ValueError("production_engine.script_path must be an existing file inside project_root")
            if not config_path.is_file() or not config_path.is_relative_to(project_root):
                raise ValueError("production_engine.config_path must be an existing file inside project_root")
    except (OSError, TypeError, ValueError) as exc:
        return _blocked_run(
            intent_id=intent_id, journal_path=journal_path,
            decree_status="NOT_RUN", authority_status="NOT_RUN",
            reason=f"sandbox_boundary_rejected: {exc}",
            authority_refs=[],
        )

    from genesis_pipeline_v07 import run_pipeline

    worker_overrides = None
    worker_fingerprint = "generic"
    if production_engine is not None:
        from media_adapters_v07 import BinaryArtifactStore
        from real_video_runtime_v08 import production_worker_overrides

        production_store = BinaryArtifactStore(paths["binary_store"])
        worker_overrides = production_worker_overrides(
            script_path, project_root, config_path, production_store,
            python=str(production_engine.get("python") or sys.executable),
            ffprobe=ffprobe,
            timeout_seconds=int(production_engine.get("timeout_seconds", 14400)),
        )
        worker_fingerprint = sha256_value({
            "engine_sha256": hashlib.sha256(script_path.read_bytes()).hexdigest(),
            "episode_config_sha256": hashlib.sha256(config_path.read_bytes()).hexdigest(),
            "workers": {key: value[1] for key, value in sorted(worker_overrides.items())},
        })[:16]

    canonical_intent = {
        "schema": "genesis.intent",
        "schema_version": SCHEMA_VERSION,
        "intent_id": intent_id,
        "objective": str(raw_intent.get("objective", "Create a verified media master")),
        "required_outputs": ["final_master"],
        "constraints": {"initial_artifacts": ["pipeline_manifest"]},
        "acceptance_criteria": {
            "final_master": {
                "type": "object",
                "required_keys": ["video_path", "sha256", "pipeline_status"],
                "field_equals": {"pipeline_status": "RELEASE_CANDIDATE"},
            }
        },
        "preferences": {"execution_mode": "sandbox", "production_release": "HOLD"},
    }

    catalog = ProcessCatalog()
    catalog.upsert(
        ProcessSpec(
            "media-production-pipeline", ("pipeline_manifest",), ("final_master",),
            "media.pipeline", cost=1.0, risk=0.1,
        ),
        reason="GENESIS media pipeline adapter v0.9",
    )
    workers = WorkerRegistry()

    def media_pipeline_worker(inputs: dict) -> dict:
        manifest = inputs.get("pipeline_manifest")
        if not isinstance(manifest, Mapping):
            raise ValueError("pipeline_manifest artifact is unavailable")
        result = run_pipeline(dict(manifest), worker_overrides=worker_overrides)
        if result.get("status") != "RELEASE_CANDIDATE":
            raise RuntimeError(
                f"media pipeline did not produce a release candidate: "
                f"{result.get('status')} at {result.get('stage')}"
            )
        release = result.get("release", {})
        video = release.get("video", {}) if isinstance(release, Mapping) else {}
        video_path = result.get("video_path")
        digest = video.get("sha256") if isinstance(video, Mapping) else None
        if not isinstance(video_path, str) or not isinstance(digest, str):
            raise ValueError("media pipeline omitted final master path or SHA-256")
        return {
            "final_master": {
                "video_path": str(Path(video_path).resolve()),
                "sha256": digest,
                "pipeline_status": result["status"],
                "pipeline_run_manifest_path": result.get("run_manifest_path"),
                "pipeline_release_path": result.get("release_path"),
                "duration_seconds": video.get("duration_seconds", video.get("duration")),
            }
        }

    workers.register(
        "media.pipeline", media_pipeline_worker,
        version=f"genesis-pipeline-v07-core-adapter-0.2:{worker_fingerprint}",
    )

    def independent_media_check(value: Mapping[str, Any]) -> Mapping[str, Any]:
        if not isinstance(value, Mapping):
            return {"status": "FAIL", "reason": "final_master_descriptor_invalid"}
        return verify_media_file(
            value.get("video_path", ""),
            value.get("sha256", ""),
            ffprobe=ffprobe,
            require_audio=bool(providers.get("require_audio", False) or production_engine is not None),
            min_duration=float(
                production_engine.get("min_duration_seconds", 1.0)
                if production_engine is not None
                else providers.get("min_duration", 0.1)
            ),
            allowed_root=root,
        )

    result = execute_genesis(
        canonical_intent, catalog, workers,
        decree=decree, decree_policy=decree_policy,
        decree_signature_verifier=decree_signature_verifier,
        authority_decision=authority_decision, authority_policy=authority_policy,
        authority_signature_verifier=authority_signature_verifier,
        journal_path=journal_path, artifact_store_path=artifact_store_path,
        initial_artifacts={"pipeline_manifest": dict(pipeline_manifest)},
        artifact_verifier=independent_media_check,
        now=now,
    )
    result["schema"] = "genesis.core-media-run.v0.9"
    result["mode"] = "sandbox"
    result["production_pause"] = "ACTIVE"
    result["production_release"] = "HOLD"
    result["sandbox_root"] = str(root)
    result["media_verification"] = result.get("evidence", [])
    run = result.get("run")
    if isinstance(run, Mapping) and isinstance(run.get("artifacts"), Mapping):
        latest = run["artifacts"].get("latest", {})
        records = run["artifacts"].get("artifacts", [])
        artifact_id = latest.get("final_master") if isinstance(latest, Mapping) else None
        record = next(
            (item for item in records if isinstance(item, Mapping)
             and item.get("artifact_id") == artifact_id),
            None,
        )
        if record:
            result["final_master"] = record.get("value")
    return result
