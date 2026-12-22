#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent verification of GENESIS run evidence and release bindings.

This module intentionally does not import the runtime, planner, event builder,
or producer-side event-chain verifier. It recomputes hashes from serialized
observations and treats missing external trust anchors as PARTIAL, never PASS.
stdlib only.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import subprocess
from typing import Any, Callable, Mapping


SCHEMA_VERSION = "0.1.0"
VERIFIER_ID = "genesis-independent-witness-v1"
VALID_STATUSES = {
    "PASS", "FAIL", "UNKNOWN", "ABSENT", "UNAVAILABLE",
    "NOT_RUN", "INCONCLUSIVE", "BLOCKED", "PARTIAL",
}


def _canonical(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True,
        separators=(",", ":"), allow_nan=False,
    ).encode("utf-8")


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


def verify_event_chain(events: list[Mapping[str, Any]]) -> dict:
    """Independent event-chain verifier; does not call producer code."""
    if not isinstance(events, list) or not events:
        return {"status": "ABSENT", "reason": "event_chain_empty"}
    previous = None
    run_id = None
    previous_occurred_at = None
    for index, event in enumerate(events):
        if not isinstance(event, Mapping):
            return {"status": "FAIL", "index": index, "reason": "event_not_object"}
        required_fields = {
            "schema", "schema_version", "event_id", "run_id", "sequence",
            "kind", "actor", "occurred_at", "payload",
            "previous_event_hash", "event_hash",
        }
        if set(event) != required_fields:
            return {"status": "FAIL", "index": index, "reason": "event_field_set_mismatch"}
        if (not isinstance(event.get("kind"), str) or not event["kind"].strip()
                or not isinstance(event.get("actor"), str) or not event["actor"].strip()
                or not isinstance(event.get("occurred_at"), str) or not event["occurred_at"].strip()
                or not isinstance(event.get("payload"), Mapping)):
            return {"status": "FAIL", "index": index, "reason": "event_required_field_invalid"}
        try:
            occurred_at = datetime.fromisoformat(event["occurred_at"].replace("Z", "+00:00"))
            if occurred_at.tzinfo is None or occurred_at.utcoffset() is None:
                raise ValueError("timezone required")
            occurred_at = occurred_at.astimezone(timezone.utc)
        except (TypeError, ValueError, OverflowError):
            return {"status": "FAIL", "index": index, "reason": "event_timestamp_invalid"}
        if previous_occurred_at is not None and occurred_at < previous_occurred_at:
            return {"status": "FAIL", "index": index, "reason": "event_timestamp_regression"}
        previous_occurred_at = occurred_at
        if event.get("sequence") != index or isinstance(event.get("sequence"), bool):
            return {"status": "FAIL", "index": index, "reason": "sequence_gap"}
        if event.get("schema") != "genesis.event" or event.get("schema_version") != SCHEMA_VERSION:
            return {"status": "FAIL", "index": index, "reason": "event_schema_mismatch"}
        if not isinstance(event.get("run_id"), str) or not event["run_id"].strip():
            return {"status": "FAIL", "index": index, "reason": "run_id_missing"}
        if run_id is None:
            run_id = event["run_id"]
        elif event["run_id"] != run_id:
            return {"status": "FAIL", "index": index, "reason": "mixed_run_ids"}
        if event.get("event_id") != f"{run_id}:{index}":
            return {"status": "FAIL", "index": index, "reason": "event_id_mismatch"}
        if event.get("previous_event_hash") != previous:
            return {"status": "FAIL", "index": index, "reason": "previous_hash_mismatch"}
        body = {key: event.get(key) for key in (
            "schema", "schema_version", "event_id", "run_id", "sequence",
            "kind", "actor", "occurred_at", "payload", "previous_event_hash",
        )}
        try:
            calculated = _digest(body)
        except (TypeError, ValueError):
            return {"status": "FAIL", "index": index, "reason": "event_payload_not_canonical"}
        if event.get("event_hash") != calculated:
            return {"status": "FAIL", "index": index, "reason": "event_hash_mismatch"}
        if not isinstance(event.get("payload"), Mapping):
            return {"status": "FAIL", "index": index, "reason": "event_payload_invalid"}
        previous = calculated
    if events[0].get("kind") != "RUN_STARTED":
        return {"status": "FAIL", "reason": "run_start_not_first"}
    return {
        "status": "PASS", "run_id": run_id, "event_count": len(events),
        "event_head_sha256": previous,
        "external_checkpoint": "ABSENT",
        "limitation": "hash chain alone cannot detect complete history rewrite",
    }


def _artifact_integrity(record: Mapping[str, Any]) -> dict:
    if not isinstance(record, Mapping):
        return {"status": "FAIL", "reason": "artifact_record_not_object"}
    value_hash = _digest(record.get("value"))
    if record.get("content_sha256") != value_hash:
        return {"status": "FAIL", "reason": "artifact_content_hash_mismatch"}
    expected_id = _digest({
        "name": record.get("name"),
        "content_sha256": value_hash,
    })
    if record.get("artifact_id") != expected_id:
        return {"status": "FAIL", "reason": "artifact_id_mismatch"}
    body = {key: value for key, value in record.items() if key != "record_sha256"}
    if record.get("record_sha256") != _digest(body):
        return {"status": "FAIL", "reason": "artifact_record_hash_mismatch"}
    return {"status": "PASS", "sha256": value_hash}


def verify_media_file(
    path: str | Path, expected_sha256: str, *, ffprobe: str = "ffprobe",
    require_audio: bool = False, min_duration: float = 0.1,
    allowed_root: str | Path | None = None,
) -> dict:
    """Independently hash and structurally inspect the exact final media file.

    This is technical verification only. It does not assess story, semantics,
    aesthetics, rights, loudness policy or production authorization.
    """
    if (not isinstance(require_audio, bool)
            or not isinstance(min_duration, (int, float))
            or isinstance(min_duration, bool)
            or not math.isfinite(min_duration)
            or min_duration < 0
            or not isinstance(ffprobe, str) or not ffprobe.strip()):
        return {"status": "FAIL", "reason": "media_verification_policy_invalid"}
    try:
        target = Path(path).resolve(strict=True)
        if allowed_root is not None:
            root = Path(allowed_root).resolve(strict=True)
            if not target.is_relative_to(root):
                return {"status": "FAIL", "reason": "media_path_outside_sandbox_root"}
        if not target.is_file() or target.stat().st_size <= 0:
            return {"status": "FAIL", "reason": "media_file_missing_or_empty"}
        hasher = hashlib.sha256()
        with target.open("rb") as media_stream:
            for chunk in iter(lambda: media_stream.read(1024 * 1024), b""):
                hasher.update(chunk)
        actual_sha256 = hasher.hexdigest()
        if not isinstance(expected_sha256, str) or actual_sha256 != expected_sha256:
            return {"status": "FAIL", "reason": "final_media_sha256_mismatch"}
        completed = subprocess.run(
            [ffprobe, "-v", "error", "-show_streams", "-show_format",
             "-of", "json", str(target)],
            capture_output=True, text=True, timeout=30, check=False,
        )
        if completed.returncode != 0:
            return {
                "status": "FAIL", "reason": "independent_ffprobe_failed",
                "stderr_tail": completed.stderr[-1000:],
            }
        probe = json.loads(completed.stdout)
        streams = probe.get("streams")
        media_format = probe.get("format")
        if not isinstance(streams, list) or not isinstance(media_format, Mapping):
            return {"status": "FAIL", "reason": "ffprobe_schema_invalid"}
        stream_types = [
            item.get("codec_type") for item in streams if isinstance(item, Mapping)
        ]
        if "video" not in stream_types:
            return {"status": "FAIL", "reason": "final_master_has_no_video_stream"}
        if require_audio and "audio" not in stream_types:
            return {"status": "FAIL", "reason": "final_master_has_no_audio_stream"}
        try:
            duration = float(media_format.get("duration"))
        except (TypeError, ValueError):
            return {"status": "FAIL", "reason": "final_master_duration_unavailable"}
        if not math.isfinite(duration) or duration <= 0:
            return {"status": "FAIL", "reason": "final_master_duration_invalid"}
        if duration < min_duration:
            return {"status": "FAIL", "reason": "final_master_duration_below_minimum"}
        return {
            "status": "PASS",
            "sha256": actual_sha256,
            "size_bytes": target.stat().st_size,
            "duration_seconds": duration,
            "stream_types": sorted(set(stream_types)),
            "raw_evidence_refs": [
                f"file://{target}",
                f"ffprobe://{target.name}",
            ],
            "method": "independent-file-sha256-and-ffprobe-structure-v1",
        }
    except FileNotFoundError:
        return {"status": "UNAVAILABLE", "reason": "media_file_or_ffprobe_unavailable"}
    except subprocess.TimeoutExpired:
        return {"status": "UNKNOWN", "reason": "independent_ffprobe_timeout"}
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        return {"status": "UNKNOWN", "reason": f"media_verification_error:{type(exc).__name__}"}


def inspect_run(
    events: list[Mapping[str, Any]],
    artifact_snapshot: Mapping[str, Any],
    required_outputs: list[str],
    *,
    observed_at: str | None = None,
    artifact_verifier: Callable[[Mapping[str, Any]], Mapping[str, Any] | bool] | None = None,
) -> dict:
    """Check execution prerequisites and mint artifact-bound evidence records."""
    if (not isinstance(required_outputs, list) or not required_outputs
            or any(not isinstance(name, str) or not name for name in required_outputs)
            or len(set(required_outputs)) != len(required_outputs)):
        return {"status": "FAIL", "reason": "required_outputs_invalid", "evidence": []}
    if not isinstance(artifact_snapshot, Mapping):
        return {"status": "FAIL", "reason": "artifact_snapshot_invalid", "evidence": []}
    chain = verify_event_chain(events)
    if chain["status"] != "PASS":
        return {"status": chain["status"], "reason": chain.get("reason"), "evidence": []}

    kinds = [event.get("kind") for event in events]
    payloads = [event.get("payload", {}) for event in events]
    decree = [p.get("status") for k, p in zip(kinds, payloads) if k == "DECREE_STATUS_CHANGED"]
    authority = [p.get("status") for k, p in zip(kinds, payloads) if k == "AUTHORITY_STATUS_CHANGED"]
    run_status = [p.get("status") for k, p in zip(kinds, payloads) if k == "RUN_STATUS_CHANGED"]
    if not decree or decree[-1] != "PASS":
        return {"status": "BLOCKED", "reason": "decree_not_verified", "evidence": []}
    if not authority or authority[-1] != "PASS":
        return {"status": "BLOCKED", "reason": "authority_not_verified", "evidence": []}
    if not run_status or run_status[-1] != "PASS":
        return {"status": "BLOCKED", "reason": "runtime_not_accepted", "evidence": []}

    workers = {}
    for kind, payload in zip(kinds, payloads):
        if kind == "WORKER_STATUS_CHANGED":
            workers[payload.get("worker_id")] = payload.get("status")
    if not workers or any(status != "PASS" for status in workers.values()):
        return {"status": "FAIL", "reason": "worker_state_not_all_pass", "evidence": []}

    artifacts = artifact_snapshot.get("artifacts")
    latest = artifact_snapshot.get("latest")
    if not isinstance(artifacts, list) or not isinstance(latest, Mapping):
        return {"status": "FAIL", "reason": "artifact_snapshot_invalid", "evidence": []}
    by_id = {
        item.get("artifact_id"): item for item in artifacts
        if isinstance(item, Mapping) and isinstance(item.get("artifact_id"), str)
    }
    artifact_events = {
        p.get("artifact_id"): p.get("sha256")
        for k, p in zip(kinds, payloads) if k == "ARTIFACT_REGISTERED"
    }
    timestamp = observed_at or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    evidence = []
    missing = []
    for output_name in required_outputs:
        artifact_id = latest.get(output_name)
        record = by_id.get(artifact_id)
        if not isinstance(artifact_id, str) or record is None:
            missing.append(output_name)
            continue
        integrity = _artifact_integrity(record)
        if integrity["status"] != "PASS":
            return {"status": "FAIL", "reason": integrity["reason"], "evidence": []}
        digest = integrity["sha256"]
        external_observation = None
        if callable(artifact_verifier):
            try:
                external_observation = artifact_verifier(record.get("value", {}))
            except Exception:
                return {"status": "UNKNOWN", "reason": "artifact_verifier_error", "evidence": []}
            if external_observation is True:
                external_observation = {"status": "PASS"}
            if not isinstance(external_observation, Mapping):
                return {"status": "FAIL", "reason": "artifact_verifier_result_invalid", "evidence": []}
            if external_observation.get("status") != "PASS":
                return {
                    "status": external_observation.get("status", "UNKNOWN"),
                    "reason": external_observation.get("reason", "external_artifact_verification_failed"),
                    "evidence": [],
                }
        if artifact_events.get(artifact_id) != digest:
            return {"status": "FAIL", "reason": "artifact_event_binding_mismatch", "evidence": []}
        producer = record.get("producer")
        if not isinstance(producer, str) or not producer.strip():
            return {"status": "FAIL", "reason": "artifact_producer_missing", "evidence": []}
        subject_sha256 = (
            external_observation.get("sha256")
            if isinstance(external_observation, Mapping) and isinstance(external_observation.get("sha256"), str)
            else digest
        )
        subject_ref = (
            external_observation.get("subject_ref")
            if isinstance(external_observation, Mapping) and isinstance(external_observation.get("subject_ref"), str)
            else f"artifact://{artifact_id}"
        )
        evidence_id = _digest({
            "run_id": chain["run_id"], "artifact_id": artifact_id,
            "subject_sha256": subject_sha256, "verifier_id": VERIFIER_ID,
        })
        evidence.append({
            "schema": "genesis.evidence", "schema_version": SCHEMA_VERSION,
            "evidence_id": evidence_id,
            "artifact_id": artifact_id,
            "claim_id": f"artifact-integrity:{artifact_id}",
            "subject_ref": subject_ref,
            "subject_sha256": subject_sha256,
            "producer_id": producer,
            "verifier_id": VERIFIER_ID,
            "method": (
                "independent-json-content-hash-event-binding-and-external-artifact-check-v1"
                if external_observation is not None
                else "independent-json-content-hash-and-event-binding-v1"
            ),
            "observed_at": timestamp,
            "status": "PASS",
            "raw_evidence_refs": [
                f"artifact://{artifact_id}",
                f"event-chain://{chain['run_id']}/{chain['event_count'] - 1}",
                *(
                    list(external_observation.get("raw_evidence_refs", []))
                    if isinstance(external_observation, Mapping) else []
                ),
            ],
        })
    if missing:
        return {"status": "BLOCKED", "reason": "required_artifacts_missing",
                "missing_outputs": missing, "evidence": evidence}
    return {
        "status": "PASS", "run_id": chain["run_id"],
        "event_head_sha256": chain["event_head_sha256"],
        "evidence": evidence,
        "artifact_ids": [latest[name] for name in required_outputs],
    }


def _evidence_binds_artifact(item: Mapping[str, Any], artifact_id: str, digest: str) -> bool:
    """Require a PASS attestation to identify this exact artifact, not just its hash."""
    return (
        item.get("schema") == "genesis.evidence"
        and item.get("schema_version") == SCHEMA_VERSION
        and item.get("status") == "PASS"
        and item.get("verifier_id") == VERIFIER_ID
        and isinstance(item.get("producer_id"), str)
        and bool(item.get("producer_id", "").strip())
        and item.get("verifier_id") != item.get("producer_id")
        and item.get("artifact_id") == artifact_id
        and item.get("claim_id") == f"artifact-integrity:{artifact_id}"
        and item.get("subject_sha256") == digest
        and isinstance(item.get("evidence_id"), str)
        and bool(item.get("evidence_id", "").strip())
    )


def verify_final_release(
    events: list[Mapping[str, Any]],
    artifact_snapshot: Mapping[str, Any],
    evidence_records: list[Mapping[str, Any]],
    manifest: Mapping[str, Any],
    release: Mapping[str, Any],
    checkpoint_receipt: Mapping[str, Any] | None,
    checkpoint_verifier: Callable[[Mapping[str, Any], Mapping[str, Any]], bool] | None,
    *,
    state_sha256: str | None = None,
    artifact_verifier: Callable[[Mapping[str, Any]], Mapping[str, Any] | bool] | None = None,
) -> dict:
    """Verify final release bindings and independently held checkpoint receipt."""
    if not all(isinstance(value, Mapping) for value in (artifact_snapshot, manifest, release)):
        return {"status": "FAIL", "reason": "release_input_invalid"}
    if not isinstance(evidence_records, list):
        return {"status": "FAIL", "reason": "evidence_records_invalid"}
    chain = verify_event_chain(events)
    if chain["status"] != "PASS":
        return {"status": chain["status"], "reason": chain.get("reason")}
    if manifest.get("event_head_sha256") != chain["event_head_sha256"]:
        return {"status": "FAIL", "reason": "manifest_event_head_mismatch"}
    manifest_hash = _digest(manifest)
    if release.get("manifest_sha256") != manifest_hash:
        return {"status": "FAIL", "reason": "release_manifest_hash_mismatch"}
    if release.get("decision") != "RELEASE" or release.get("status") != "PASS":
        return {"status": "BLOCKED", "reason": "release_not_authorized"}
    if not callable(checkpoint_verifier) or not isinstance(checkpoint_receipt, Mapping):
        return {"status": "PARTIAL", "reason": "external_checkpoint_unavailable"}
    checkpoint_payload = {
        "run_id": chain["run_id"],
        "sequence": chain["event_count"] - 1,
        "event_head_sha256": chain["event_head_sha256"],
        "manifest_sha256": manifest_hash,
    }
    if state_sha256 is not None:
        checkpoint_payload["state_sha256"] = state_sha256
    try:
        anchored = checkpoint_verifier(checkpoint_receipt, checkpoint_payload)
    except Exception:
        return {"status": "UNKNOWN", "reason": "checkpoint_verifier_error"}
    if anchored is not True:
        return {"status": "FAIL", "reason": "external_checkpoint_invalid"}

    if manifest.get("run_id") != chain["run_id"] or release.get("run_id") != chain["run_id"]:
        return {"status": "FAIL", "reason": "release_run_id_mismatch"}
    if release.get("intent_id") != manifest.get("intent_id") or manifest.get("status") != "PASS":
        return {"status": "FAIL", "reason": "release_manifest_identity_or_status_mismatch"}
    artifact_records = artifact_snapshot.get("artifacts")
    if not isinstance(artifact_records, list):
        return {"status": "FAIL", "reason": "artifact_snapshot_records_invalid"}
    by_id: dict[str, Mapping[str, Any]] = {}
    for index, item in enumerate(artifact_records):
        if not isinstance(item, Mapping):
            return {"status": "FAIL", "reason": "artifact_snapshot_record_invalid"}
        artifact_id = item.get("artifact_id")
        if not isinstance(artifact_id, str) or not artifact_id.strip():
            return {"status": "FAIL", "reason": "artifact_snapshot_id_invalid"}
        if artifact_id in by_id:
            # A dict comprehension silently hid duplicate identities, making
            # the selected record depend on ordering in an untrusted snapshot.
            return {"status": "FAIL", "reason": "artifact_snapshot_id_duplicate",
                    "artifact_id": artifact_id, "index": index}
        by_id[artifact_id] = item
    manifest_refs = manifest.get("artifact_refs")
    if not isinstance(manifest_refs, list) or not manifest_refs:
        return {"status": "FAIL", "reason": "manifest_artifact_refs_invalid"}
    expected = set()
    for item in manifest_refs:
        if (not isinstance(item, Mapping)
                or not isinstance(item.get("artifact_id"), str) or not item.get("artifact_id")
                or not isinstance(item.get("sha256"), str)
                or len(item.get("sha256", "")) != 64):
            return {"status": "FAIL", "reason": "manifest_artifact_ref_invalid"}
        pair = (item["artifact_id"], item["sha256"])
        if pair in expected or any(existing[0] == pair[0] for existing in expected):
            return {"status": "FAIL", "reason": "manifest_artifact_refs_duplicate"}
        expected.add(pair)
    for artifact_id, digest in expected:
        record = by_id.get(artifact_id)
        if record is None:
            return {"status": "FAIL", "reason": "manifest_artifact_missing_from_store"}
        integrity = _artifact_integrity(record)
        if integrity.get("status") != "PASS":
            return {"status": "FAIL", "reason": "artifact_store_integrity_failed"}
        if callable(artifact_verifier):
            try:
                observation = artifact_verifier(record.get("value", {}))
            except Exception:
                return {"status": "UNKNOWN", "reason": "final_artifact_verifier_error"}
            if observation is True:
                observation = {"status": "PASS"}
            if not isinstance(observation, Mapping) or observation.get("status") != "PASS":
                return {
                    "status": observation.get("status", "UNKNOWN") if isinstance(observation, Mapping) else "FAIL",
                    "reason": observation.get("reason", "final_artifact_external_check_failed") if isinstance(observation, Mapping) else "final_artifact_verifier_result_invalid",
                }
            if observation.get("sha256") != digest:
                return {"status": "FAIL", "reason": "external_artifact_hash_mismatch"}
        elif integrity.get("sha256") != digest:
            return {"status": "FAIL", "reason": "artifact_store_hash_mismatch"}
    observed = {
        (item.get("artifact_id"), item.get("sha256"))
        for item in release.get("artifact_refs", []) if isinstance(item, Mapping)
    }
    if expected != observed or not expected:
        return {"status": "FAIL", "reason": "release_artifact_set_mismatch"}
    evidence_by_artifact = {}
    seen_evidence_ids = set()
    for item in evidence_records:
        if not isinstance(item, Mapping):
            return {"status": "FAIL", "reason": "evidence_record_invalid"}
        if item.get("schema") != "genesis.evidence" or item.get("schema_version") != SCHEMA_VERSION:
            return {"status": "FAIL", "reason": "evidence_schema_invalid"}
        if item.get("status") not in VALID_STATUSES:
            return {"status": "FAIL", "reason": "evidence_status_invalid"}
        evidence_id = item.get("evidence_id")
        if not isinstance(evidence_id, str) or not evidence_id or evidence_id in seen_evidence_ids:
            return {"status": "FAIL", "reason": "evidence_id_missing_or_duplicate"}
        seen_evidence_ids.add(evidence_id)
        if (item.get("status") == "PASS"
                and isinstance(item.get("claim_id"), str)
                and item["claim_id"].startswith("artifact-integrity:")):
            artifact_id = item.get("artifact_id")
            if (not isinstance(artifact_id, str) or not artifact_id
                    or artifact_id in evidence_by_artifact):
                return {"status": "FAIL", "reason": "pass_evidence_artifact_missing_or_duplicate"}
            evidence_by_artifact[artifact_id] = item
    for artifact_id, digest in expected:
        item = evidence_by_artifact.get(artifact_id)
        if item is None or not _evidence_binds_artifact(item, artifact_id, digest):
            return {"status": "FAIL", "reason": "current_pass_evidence_missing_or_misbound"}
        expected_evidence_id = _digest({
            "run_id": chain["run_id"], "artifact_id": artifact_id,
            "subject_sha256": digest, "verifier_id": VERIFIER_ID,
        })
        if item.get("evidence_id") != expected_evidence_id:
            return {"status": "FAIL", "reason": "evidence_id_recomputation_mismatch"}
    event_evidence = {
        (event.get("payload", {}).get("evidence_id"),
         event.get("payload", {}).get("subject_sha256"))
        for event in events if event.get("kind") == "EVIDENCE_REGISTERED"
    }
    manifest_evidence_refs = manifest.get("evidence_refs")
    release_evidence_refs = release.get("evidence_refs")
    if not isinstance(manifest_evidence_refs, list) or not isinstance(release_evidence_refs, list):
        return {"status": "FAIL", "reason": "release_evidence_refs_invalid"}
    manifest_evidence = {
        (item.get("evidence_id"), item.get("subject_sha256"))
        for item in manifest_evidence_refs if isinstance(item, Mapping)
    }
    release_evidence = {
        (item.get("evidence_id"), item.get("subject_sha256"))
        for item in release_evidence_refs if isinstance(item, Mapping)
    }
    if (len(manifest_evidence) != len(manifest_evidence_refs)
            or len(release_evidence) != len(release_evidence_refs)
            or manifest_evidence != release_evidence):
        return {"status": "FAIL", "reason": "release_evidence_binding_mismatch"}
    supplied_evidence = {
        (item.get("evidence_id"), item.get("subject_sha256"))
        for item in evidence_records if isinstance(item, Mapping)
    }
    if not manifest_evidence or manifest_evidence != supplied_evidence or not manifest_evidence.issubset(event_evidence):
        return {"status": "FAIL", "reason": "evidence_event_or_manifest_binding_mismatch"}
    release_events = [
        event.get("payload", {}).get("decision")
        for event in events if event.get("kind") == "RELEASE_DECIDED"
    ]
    if not release_events or release_events[-1] != "RELEASE":
        return {"status": "FAIL", "reason": "release_event_missing_or_held"}
    return {
        "status": "PASS", "run_id": chain["run_id"],
        "event_head_sha256": chain["event_head_sha256"],
        "manifest_sha256": manifest_hash,
        "checkpoint_status": "PASS",
        "verifier_id": VERIFIER_ID,
    }
