#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed replay and recovery assessment for GENESIS Core v0.9.

This module verifies a persisted run and decides whether a pending worker may
be retried. It never executes a retry. The caller must consume an explicit
RETRY_ALLOWED authorization in a separately controlled continuation.
"""
from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
from typing import Any, Callable, Mapping

from execution_supervisor_v01 import evaluate_failover
from genesis_contracts_v01 import (
    Status, sha256_value, validate_evidence, validate_release,
    validate_run_manifest,
)
from independent_witness_v01 import verify_event_chain
from runtime_v06 import ArtifactRegistry


MAX_JOURNAL_BYTES = 64 * 1024 * 1024
MAX_EVENT_LINE_BYTES = 2 * 1024 * 1024
MAX_JOURNAL_EVENTS = 250_000
MAX_BUNDLE_JSON_BYTES = 4 * 1024 * 1024
from state_reconstruction_v01 import reconstruct_state


def _read_json(path: Path) -> dict | None:
    if path.is_symlink():
        raise ValueError(f"{path.name} must not be a symlink")
    if not path.is_file():
        return None
    if path.stat().st_size > MAX_BUNDLE_JSON_BYTES:
        raise ValueError(f"{path.name} exceeds the {MAX_BUNDLE_JSON_BYTES}-byte recovery limit")
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} must contain a JSON object")
    return value


def _read_events(path: Path) -> list[dict]:
    if path.is_symlink():
        raise ValueError("journal must not be a symlink")
    if path.stat().st_size > MAX_JOURNAL_BYTES:
        raise ValueError(f"journal exceeds the {MAX_JOURNAL_BYTES}-byte recovery limit")
    events = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if len(line.encode("utf-8")) > MAX_EVENT_LINE_BYTES:
            raise ValueError(f"journal event at line {line_no} exceeds the line-size limit")
        if len(events) >= MAX_JOURNAL_EVENTS:
            raise ValueError(f"journal exceeds the {MAX_JOURNAL_EVENTS}-event recovery limit")
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid journal JSON at line {line_no}") from exc
        if not isinstance(event, dict):
            raise ValueError(f"journal event at line {line_no} is not an object")
        events.append(event)
    return events


def recover_genesis_run(
    journal_path: str | Path,
    artifact_store_path: str | Path,
    *,
    checkpoint_receipt: Mapping[str, Any] | None = None,
    checkpoint_payload: Mapping[str, Any] | None = None,
    checkpoint_verifier: Callable[[Mapping[str, Any], Mapping[str, Any]], bool] | None = None,
    supervisor_invocations: list[Mapping[str, Any]] | None = None,
    supervisor_observations: list[Mapping[str, Any]] | None = None,
    supervisor_policy: Mapping[str, Any] | None = None,
    supervisor_evidence_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
    artifact_verifier: Callable[[Mapping[str, Any]], Mapping[str, Any] | bool] | None = None,
    now: datetime | None = None,
) -> dict:
    """Verify a run's journal, state, artifacts, evidence and checkpoint.

    For a nonterminal worker, only exact, independently verified
    NOT_EXECUTED evidence after lease expiry can produce RETRY_ALLOWED.
    No retry is performed here.
    """
    journal = Path(journal_path)
    if not journal.is_file():
        return {"status": "ABSENT", "reason": "journal_missing", "resume_allowed": False}
    try:
        events = _read_events(journal)
    except (OSError, ValueError) as exc:
        return {"status": "FAIL", "reason": f"journal_read_failed:{exc}", "resume_allowed": False}

    chain = verify_event_chain(events)
    if chain.get("status") != "PASS":
        return {"status": chain.get("status", "FAIL"),
                "reason": chain.get("reason", "event_chain_invalid"),
                "resume_allowed": False}

    state_before_anchor = reconstruct_state(events)
    if state_before_anchor.get("status") != "PASS":
        return {"status": state_before_anchor.get("status", "FAIL"),
                "reason": "state_reconstruction_failed",
                "state": state_before_anchor, "resume_allowed": False}

    bundle_dir = journal.with_name(journal.stem + ".bundle")
    if bundle_dir.is_symlink():
        return {"status": "FAIL", "reason": "evidence_bundle_directory_must_not_be_symlink",
                "resume_allowed": False}
    manifest = None
    release = None
    bundle_index = None
    checkpoint_file = None
    try:
        manifest = _read_json(bundle_dir / "run_manifest.json")
        release = _read_json(bundle_dir / "release.json")
        bundle_index = _read_json(bundle_dir / "evidence_bundle.json")
        checkpoint_file = _read_json(bundle_dir / "checkpoint.json")
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return {"status": "FAIL", "reason": f"evidence_bundle_read_failed:{exc}",
                "resume_allowed": False}

    if checkpoint_payload is None and isinstance(checkpoint_file, Mapping):
        saved_payload = checkpoint_file.get("payload")
        if isinstance(saved_payload, Mapping):
            checkpoint_payload = saved_payload
    if checkpoint_receipt is None and isinstance(checkpoint_file, Mapping):
        saved_receipt = checkpoint_file.get("receipt")
        if isinstance(saved_receipt, Mapping):
            checkpoint_receipt = saved_receipt

    expected_payload = {
        "run_id": chain["run_id"],
        "sequence": len(events) - 1,
        "event_head_sha256": chain["event_head_sha256"],
        "state_sha256": state_before_anchor["state_sha256"],
    }
    if manifest is not None:
        expected_payload["manifest_sha256"] = sha256_value(manifest)

    checkpoint_status = "ABSENT"
    if (
        isinstance(checkpoint_payload, Mapping)
        and isinstance(checkpoint_receipt, Mapping)
        and callable(checkpoint_verifier)
    ):
        if dict(checkpoint_payload) != expected_payload:
            return {"status": "FAIL", "reason": "checkpoint_does_not_bind_current_journal_state",
                    "resume_allowed": False, "checkpoint_status": "FAIL"}
        try:
            checkpoint_ok = checkpoint_verifier(checkpoint_receipt, expected_payload)
        except Exception:
            checkpoint_ok = False
        if checkpoint_ok is not True:
            return {"status": "FAIL", "reason": "external_checkpoint_verification_failed",
                    "resume_allowed": False, "checkpoint_status": "FAIL"}
        checkpoint_status = "PASS"
    else:
        return {
            "status": "BLOCKED",
            "reason": "external_checkpoint_unavailable; recovery and retry are not authorized",
            "run_id": chain["run_id"],
            "event_head_sha256": chain["event_head_sha256"],
            "state": state_before_anchor,
            "checkpoint_status": checkpoint_status,
            "resume_allowed": False,
            "retry_authorizations": [],
        }

    trusted_state = reconstruct_state(
        events,
        trusted_checkpoint={
            "sequence": expected_payload["sequence"],
            "event_head_sha256": expected_payload["event_head_sha256"],
            "state_sha256": expected_payload["state_sha256"],
        },
    )
    if trusted_state.get("status") != "PASS" or trusted_state.get("external_checkpoint") != "PASS":
        return {"status": "FAIL", "reason": "trusted_state_reconstruction_failed",
                "state": trusted_state, "resume_allowed": False}

    store_root = Path(artifact_store_path)
    if not store_root.exists():
        return {"status": "BLOCKED", "reason": "artifact_store_missing",
                "state": trusted_state, "resume_allowed": False}
    try:
        artifact_snapshot = ArtifactRegistry(store_root).snapshot()
    except Exception as exc:
        return {"status": "FAIL", "reason": f"artifact_store_read_failed:{type(exc).__name__}",
                "resume_allowed": False}
    artifacts_by_id = {
        item.get("artifact_id"): item for item in artifact_snapshot.get("artifacts", [])
        if isinstance(item, Mapping)
    }
    for event in events:
        if event.get("kind") != "ARTIFACT_REGISTERED":
            continue
        payload = event.get("payload", {})
        artifact_id = payload.get("artifact_id")
        record = artifacts_by_id.get(artifact_id)
        if record is None:
            return {"status": "FAIL", "reason": "journal_artifact_missing_from_registry",
                    "artifact_id": artifact_id, "resume_allowed": False}
        if record.get("content_sha256") != payload.get("sha256"):
            return {"status": "FAIL", "reason": "journal_artifact_digest_mismatch",
                    "artifact_id": artifact_id, "resume_allowed": False}
        if sha256_value(record.get("value")) != record.get("content_sha256"):
            return {"status": "FAIL", "reason": "artifact_registry_content_mutated",
                    "artifact_id": artifact_id, "resume_allowed": False}

    evidence_records = []
    if isinstance(bundle_index, Mapping):
        for reference in bundle_index.get("evidence_refs", []):
            evidence_id = reference.get("evidence_id") if isinstance(reference, Mapping) else None
            if not isinstance(evidence_id, str):
                return {"status": "FAIL", "reason": "evidence_bundle_reference_invalid",
                        "resume_allowed": False}
            evidence = _read_json(bundle_dir / "evidence" / f"{evidence_id}.json")
            if evidence is None:
                return {"status": "FAIL", "reason": "evidence_record_missing",
                        "evidence_id": evidence_id, "resume_allowed": False}
            try:
                validate_evidence(evidence)
            except (TypeError, ValueError) as exc:
                return {"status": "FAIL", "reason": f"evidence_record_invalid:{exc}",
                        "evidence_id": evidence_id, "resume_allowed": False}
            if evidence.get("evidence_id") != evidence_id:
                return {"status": "FAIL", "reason": "evidence_id_mismatch", "resume_allowed": False}
            artifact_id = evidence.get("artifact_id")
            artifact = artifacts_by_id.get(artifact_id)
            if artifact is None:
                return {"status": "FAIL", "reason": "evidence_subject_artifact_missing",
                        "artifact_id": artifact_id, "resume_allowed": False}
            if callable(artifact_verifier):
                try:
                    observation = artifact_verifier(artifact.get("value", {}))
                except Exception:
                    observation = {"status": "UNKNOWN", "reason": "artifact_verifier_error"}
                if observation is True:
                    observation = {"status": "PASS"}
                if not isinstance(observation, Mapping) or observation.get("status") != "PASS":
                    return {"status": "FAIL", "reason": "independent_artifact_recheck_failed",
                            "artifact_id": artifact_id, "resume_allowed": False}
                current_subject_hash = observation.get("sha256")
            else:
                current_subject_hash = sha256_value(artifact.get("value"))
            if evidence.get("status") == "PASS" and evidence.get("subject_sha256") != current_subject_hash:
                return {"status": "FAIL", "reason": "evidence_subject_hash_is_stale",
                        "artifact_id": artifact_id, "resume_allowed": False}
            if evidence.get("status") == "PASS" and evidence.get("producer_id") == evidence.get("verifier_id"):
                return {"status": "FAIL", "reason": "self_verified_evidence",
                        "artifact_id": artifact_id, "resume_allowed": False}
            evidence_records.append(evidence)

    if manifest is not None:
        try:
            validate_run_manifest(manifest)
        except (TypeError, ValueError) as exc:
            return {"status": "FAIL", "reason": f"run_manifest_invalid:{exc}",
                    "resume_allowed": False}
        if manifest.get("run_id") != chain["run_id"]:
            return {"status": "FAIL", "reason": "manifest_run_id_mismatch", "resume_allowed": False}
        if manifest.get("event_head_sha256") != chain["event_head_sha256"]:
            return {"status": "FAIL", "reason": "manifest_event_head_mismatch", "resume_allowed": False}
        manifest_evidence = {
            (item.get("evidence_id"), item.get("subject_sha256"))
            for item in manifest.get("evidence_refs", []) if isinstance(item, Mapping)
        }
        observed_evidence = {
            (item.get("evidence_id"), item.get("subject_sha256"))
            for item in evidence_records
        }
        if manifest_evidence != observed_evidence:
            return {"status": "FAIL", "reason": "manifest_evidence_binding_mismatch",
                    "resume_allowed": False}

    if release is not None:
        try:
            validate_release(release)
        except (TypeError, ValueError) as exc:
            return {"status": "FAIL", "reason": f"release_record_invalid:{exc}",
                    "resume_allowed": False}
        if manifest is None or release.get("manifest_sha256") != sha256_value(manifest):
            return {"status": "FAIL", "reason": "release_manifest_binding_mismatch",
                    "resume_allowed": False}
        if release.get("run_id") != chain["run_id"]:
            return {"status": "FAIL", "reason": "release_run_id_mismatch", "resume_allowed": False}

    replayed_state = trusted_state.get("state", {})
    retry_authorizations = []
    retry_blockers = []
    invocations = supervisor_invocations or []
    observations = supervisor_observations or []
    for worker_id, worker_state in replayed_state.get("workers", {}).items():
        if worker_state.get("status") == "PASS":
            continue
        invocation = next((
            item for item in invocations
            if item.get("worker_id") == worker_id
            and item.get("execution_id") == worker_state.get("execution_id")
            and item.get("attempt") == worker_state.get("attempt")
        ), None)
        observation = next((
            item for item in observations
            if item.get("worker_id") == worker_id
            and item.get("execution_id") == worker_state.get("execution_id")
            and item.get("attempt") == worker_state.get("attempt")
        ), None)
        decision = evaluate_failover(
            invocation, observation, policy=supervisor_policy,
            evidence_verifier=supervisor_evidence_verifier, now=now,
        )
        if decision.get("decision") == "RETRY_ALLOWED":
            retry_authorizations.append(decision)
        else:
            retry_blockers.append({
                "worker_id": worker_id,
                "phase": worker_state.get("phase"),
                "status": worker_state.get("status"),
                "reason": decision.get("reason", "retry_not_authorized"),
                "decision": decision.get("decision"),
            })

    release_pass = (
        isinstance(release, Mapping)
        and release.get("decision") == "RELEASE"
        and release.get("status") == "PASS"
        and isinstance(manifest, Mapping)
        and manifest.get("status") == "PASS"
        and replayed_state.get("release_decision") == "RELEASE"
    )
    if release_pass and not retry_blockers and not retry_authorizations:
        status = "PASS"
        reason = "completed_run_replayed_and_checkpoint_verified"
    elif retry_authorizations:
        status = "PARTIAL"
        reason = "recovery_verified; explicit NOT_EXECUTED retry authorization available but not executed"
    elif replayed_state.get("run_status") == "RUNNING" or retry_blockers:
        status = "BLOCKED"
        reason = "incomplete_run_requires_supervisor_resolution"
    else:
        status = "PARTIAL"
        reason = "state_replayed_and_anchored; release is not PASS"

    return {
        "schema": "genesis.recovery-report.v0.1",
        "status": status,
        "reason": reason,
        "run_id": chain["run_id"],
        "event_count": chain["event_count"],
        "event_head_sha256": chain["event_head_sha256"],
        "checkpoint_status": checkpoint_status,
        "state": trusted_state,
        "artifact_snapshot": artifact_snapshot,
        "evidence": evidence_records,
        "manifest": manifest,
        "release": release,
        "worker_states": replayed_state.get("workers", {}),
        "retry_authorizations": retry_authorizations,
        "retry_authorized": bool(retry_authorizations),
        "retry_blockers": retry_blockers,
        # A retry authorization permits a separately controlled new attempt;
        # it does not resume or continue the original Core Run.
        "resume_allowed": False,
        "continuation_allowed": False,
        "retry_executed": False,
    }
