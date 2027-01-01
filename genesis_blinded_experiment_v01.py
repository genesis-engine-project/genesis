#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Blinded multi-executor experiment harness (stdlib only).

This is an orchestration boundary, not a model provider. Executor adapters are
injected by the caller. Distinct adapter IDs and commitments do NOT prove
independent model weights, operators, infrastructure, or absence of collusion.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable, Mapping

from external_commitment_v01 import (
    ExternalCommitmentError, TimestampAuthority, anchor_commitment, verify_anchor,
)

SCHEMA = "genesis.blinded-experiment"
VERSION = "0.1.0"


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256(value: Any) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def freeze_json(value: Any, field: str) -> Any:
    """Detach caller-owned mutable objects and enforce canonical JSON data."""
    try:
        return json.loads(canonical_bytes(value).decode("utf-8"))
    except (TypeError, ValueError) as exc:
        raise ExperimentError(f"{field} must contain finite, JSON-serializable data") from exc


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


@dataclass(frozen=True)
class Executor:
    executor_id: str
    execute: Callable[[Mapping[str, Any]], Mapping[str, Any]]
    execution_boundary: str = "injected-callable"
    execution_metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Reviewer:
    reviewer_id: str
    assess: Callable[[Mapping[str, Any]], Mapping[str, Any]]


class ExperimentError(ValueError):
    pass


def subprocess_executor(*, executor_id: str, command: list[str],
                        timeout_seconds: float = 120.0,
                        env: Mapping[str, str] | None = None,
                        cwd: str | None = None) -> Executor:
    """Create an executor that invokes a separate OS process using JSON stdin/stdout.

    This provides process separation, not an OS security sandbox. The caller
    remains responsible for command trust, filesystem/network restrictions,
    resource limits, credentials, and external identity/custody evidence.
    """
    _text(executor_id, "executor_id")
    if not isinstance(command, list) or not command or not all(
        isinstance(part, str) and part for part in command
    ):
        raise ExperimentError("command must be a non-empty list of strings")
    if not isinstance(timeout_seconds, (int, float)) or timeout_seconds <= 0:
        raise ExperimentError("timeout_seconds must be positive")
    child_env = {"PATH": os.environ.get("PATH", ""),
                 "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
    executor_metadata: dict[str, Any] = {}
    if env is not None:
        if not isinstance(env, Mapping) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in env.items()
        ):
            raise ExperimentError("env must map strings to strings")
        child_env.update(env)

    def invoke(payload: Mapping[str, Any]) -> Mapping[str, Any]:
        process = subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, shell=False, close_fds=True, cwd=cwd,
            env=child_env,
        )
        # Popen exposes the OS-assigned PID; CompletedProcess from subprocess.run does not.
        executor_metadata["process_pid"] = process.pid
        try:
            stdout, stderr = process.communicate(
                input=canonical_bytes(payload), timeout=timeout_seconds
            )
        except subprocess.TimeoutExpired as exc:
            process.kill()
            process.communicate()
            raise ExperimentError(f"executor {executor_id} timed out") from exc
        if process.returncode != 0:
            raise ExperimentError(
                f"executor {executor_id} exited with status {process.returncode}"
            )
        try:
            output = json.loads(stdout.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ExperimentError(f"executor {executor_id} returned invalid JSON") from exc
        if not isinstance(output, dict) or not output:
            raise ExperimentError(f"executor {executor_id} must return a non-empty JSON object")
        return output

    return Executor(executor_id, invoke, "subprocess", executor_metadata)


def run_blinded_experiment(*, experiment_id: str, task: Mapping[str, Any],
                           protocol_sha256: str, case_sha256: str,
                           executor_a: Executor, executor_b: Executor,
                           reviewer: Reviewer,
                           timestamp_authority: TimestampAuthority | None = None) -> dict:
    """Run A and B on identical isolated input; reviewer commits before reveal.

    The orchestration never passes A's result to B or vice versa. The reviewer's
    first call sees only the task and frozen protocol/case references. Its
    second call sees both committed outputs and its own pre-reveal commitment.
    """
    _text(experiment_id, "experiment_id")
    for field, value in (("protocol_sha256", protocol_sha256), ("case_sha256", case_sha256)):
        if not isinstance(value, str) or len(value) != 64:
            raise ExperimentError(f"{field} must be a SHA-256 digest")
        try:
            int(value, 16)
        except ValueError as exc:
            raise ExperimentError(f"{field} must be hexadecimal") from exc
    if executor_a.executor_id == executor_b.executor_id:
        raise ExperimentError("executor IDs must differ")
    if reviewer.reviewer_id in {executor_a.executor_id, executor_b.executor_id}:
        raise ExperimentError("reviewer must be distinct from both executors")

    frozen_task = freeze_json(dict(task), "task")
    task_hash = sha256(frozen_task)
    task_frozen_at = utc_now()
    common = {"experiment_id": experiment_id, "task": frozen_task,
              "task_sha256": task_hash, "protocol_sha256": protocol_sha256,
              "case_sha256": case_sha256}

    # Neither executor receives the other's result, identity, or commitment.
    a_input = json.loads(canonical_bytes(common).decode("utf-8"))
    b_input = json.loads(canonical_bytes(common).decode("utf-8"))
    # Separate worker threads avoid sharing a mutable call frame. Stronger
    # isolation still belongs to the injected process/provider adapters.
    with ThreadPoolExecutor(max_workers=2, thread_name_prefix="genesis-blind") as pool:
        future_a = pool.submit(executor_a.execute, a_input)
        future_b = pool.submit(executor_b.execute, b_input)
        result_a = freeze_json(future_a.result(), "executor A output")
        result_b = freeze_json(future_b.result(), "executor B output")
    if not isinstance(result_a, dict) or not isinstance(result_b, dict):
        raise ExperimentError("executor outputs must be JSON objects")
    if not result_a or not result_b:
        raise ExperimentError("executor outputs must be non-empty objects")
    output_a = {"executor_id": executor_a.executor_id,
                "execution_boundary": executor_a.execution_boundary,
                "execution_metadata": freeze_json(executor_a.execution_metadata, "executor A metadata"),
                "result": result_a}
    output_b = {"executor_id": executor_b.executor_id,
                "execution_boundary": executor_b.execution_boundary,
                "execution_metadata": freeze_json(executor_b.execution_metadata, "executor B metadata"),
                "result": result_b}
    commit_a, commit_b = sha256(output_a), sha256(output_b)
    executors_committed_at = utc_now()

    # Blind pre-commit: no A/B identity, output, or commitment is disclosed.
    blind_input = {"experiment_id": experiment_id, "task": frozen_task,
                   "task_sha256": task_hash, "protocol_sha256": protocol_sha256,
                   "case_sha256": case_sha256, "phase": "BLIND_PRECOMMIT"}
    blind_review = freeze_json(reviewer.assess(blind_input), "reviewer blind assessment")
    if not isinstance(blind_review, dict):
        raise ExperimentError("reviewer blind assessment must be a JSON object")
    if not blind_review:
        raise ExperimentError("reviewer blind assessment must be non-empty")
    blind_commit = sha256({"reviewer_id": reviewer.reviewer_id,
                           "assessment": blind_review})
    reviewer_blind_committed_at = utc_now()

    # Fail closed: no reveal transition is possible without an externally
    # validated timestamp receipt binding the exact blind-review commitment.
    if timestamp_authority is None:
        raise ExperimentError("external timestamp authority is required before reveal")
    blind_commitment = {"experiment_id": experiment_id,
                        "reviewer_id": reviewer.reviewer_id,
                        "assessment_sha256": blind_commit,
                        "protocol_sha256": protocol_sha256,
                        "case_sha256": case_sha256}
    try:
        external_anchor = anchor_commitment(blind_commitment, timestamp_authority)
    except ExternalCommitmentError as exc:
        raise ExperimentError("external timestamp anchoring failed; reveal blocked") from exc
    external_anchor_recorded_at = utc_now()

    reveal_input = {"experiment_id": experiment_id, "phase": "POST_REVEAL",
                    "task_sha256": task_hash, "executor_commitments": {
                        "A": commit_a, "B": commit_b},
                    "outputs": {"A": output_a, "B": output_b},
                    "reviewer_precommit_sha256": blind_commit,
                    "blind_assessment": blind_review}
    outputs_revealed_at = utc_now()
    final_review = freeze_json(reviewer.assess(reveal_input), "reviewer final assessment")
    if not isinstance(final_review, dict):
        raise ExperimentError("reviewer final assessment must be a JSON object")
    if not final_review:
        raise ExperimentError("reviewer final assessment must be non-empty")
    reviewer_final_at = utc_now()

    events = []
    previous = "0" * 64
    for kind, payload, recorded_at in [
        ("TASK_FROZEN", {"task_sha256": task_hash, "protocol_sha256": protocol_sha256,
                         "case_sha256": case_sha256}, task_frozen_at),
        ("EXECUTOR_A_COMMITTED", {"executor_id": executor_a.executor_id, "output_sha256": commit_a}, executors_committed_at),
        ("EXECUTOR_B_COMMITTED", {"executor_id": executor_b.executor_id, "output_sha256": commit_b}, executors_committed_at),
        ("REVIEWER_BLIND_COMMITTED", {"reviewer_id": reviewer.reviewer_id,
                                      "assessment_sha256": blind_commit}, reviewer_blind_committed_at),
        ("EXTERNAL_TIMESTAMP_ANCHORED", {"commitment_sha256": external_anchor["commitment_sha256"],
                                         "receipt": external_anchor["receipt"]}, external_anchor_recorded_at),
        ("OUTPUTS_REVEALED", {"A": commit_a, "B": commit_b}, outputs_revealed_at),
        ("REVIEWER_FINAL", {"assessment": deepcopy(final_review)}, reviewer_final_at),
    ]:
        event = {"sequence": len(events), "kind": kind, "recorded_at": recorded_at,
                 "previous_sha256": previous, "payload": payload}
        event["event_sha256"] = sha256(event)
        previous = event["event_sha256"]
        events.append(event)

    package = {
        "schema": SCHEMA, "schema_version": VERSION, "experiment_id": experiment_id,
        "task": frozen_task, "task_sha256": task_hash,
        "protocol_sha256": protocol_sha256, "case_sha256": case_sha256,
        "executors": {"A": output_a, "B": output_b},
        "commitments": {"A": commit_a, "B": commit_b,
                        "reviewer_blind": blind_commit},
        "external_timestamp_anchor": external_anchor,
        "external_timestamp_commitment": blind_commitment,
        "reviewer": {"reviewer_id": reviewer.reviewer_id,
                     "blind_assessment": deepcopy(blind_review),
                     "final_assessment": deepcopy(final_review)},
        "events": events,
        "assurance_limitations": [
            "Distinct IDs do not prove independent model weights, operators, infrastructure, or absence of collusion.",
            "The harness does not authenticate executor or reviewer identities.",
            "The subprocess adapter creates separate OS processes but is not a security sandbox.",
            "The caller must enforce OS/container isolation, resource limits, network/filesystem policy, and preserve external custody evidence.",
            "Hash chaining is tamper-evident only when the final root is anchored outside this package.",
            "The reviewer blind phase is committed before output disclosure; the final phase necessarily sees both outputs."
        ]
    }
    package["package_sha256"] = sha256(package)
    return package


def verify_experiment(package: Mapping[str, Any],
                      timestamp_authority: TimestampAuthority | None = None) -> bool:
    if not isinstance(package, Mapping) or package.get("schema") != SCHEMA:
        raise ExperimentError("unsupported experiment package")
    events = package.get("events")
    if not isinstance(events, list) or not events:
        raise ExperimentError("events must be a non-empty list")
    expected_kinds = ["TASK_FROZEN", "EXECUTOR_A_COMMITTED", "EXECUTOR_B_COMMITTED",
                      "REVIEWER_BLIND_COMMITTED", "EXTERNAL_TIMESTAMP_ANCHORED",
                      "OUTPUTS_REVEALED", "REVIEWER_FINAL"]
    if [event.get("kind") for event in events] != expected_kinds:
        raise ExperimentError("event order does not match the blinded protocol")
    previous = "0" * 64
    previous_time = None
    for index, event in enumerate(events):
        if event.get("sequence") != index or event.get("previous_sha256") != previous:
            raise ExperimentError("event sequence or previous hash mismatch")
        try:
            event_time = datetime.fromisoformat(event.get("recorded_at", "").replace("Z", "+00:00"))
        except (TypeError, ValueError) as exc:
            raise ExperimentError("event recorded_at must be ISO-8601") from exc
        if event_time.tzinfo is None or event_time.utcoffset() is None:
            raise ExperimentError("event recorded_at must include timezone")
        if previous_time is not None and event_time < previous_time:
            raise ExperimentError("event timestamps must be monotonic")
        previous_time = event_time
        supplied = event.get("event_sha256")
        body = {k: v for k, v in event.items() if k != "event_sha256"}
        if supplied != sha256(body):
            raise ExperimentError("event hash mismatch")
        previous = supplied
    body = {k: v for k, v in package.items() if k != "package_sha256"}
    if package.get("package_sha256") != sha256(body):
        raise ExperimentError("package hash mismatch")
    if events[0]["payload"].get("task_sha256") != package.get("task_sha256"):
        raise ExperimentError("frozen task event does not match package")
    if events[1]["payload"].get("output_sha256") != package["commitments"]["A"]:
        raise ExperimentError("executor A event does not match commitment")
    if events[2]["payload"].get("output_sha256") != package["commitments"]["B"]:
        raise ExperimentError("executor B event does not match commitment")
    if events[3]["payload"].get("assessment_sha256") != package["commitments"]["reviewer_blind"]:
        raise ExperimentError("reviewer event does not match blind commitment")
    if package["commitments"]["A"] != sha256(package["executors"]["A"]):
        raise ExperimentError("executor A commitment mismatch")
    if package["commitments"]["B"] != sha256(package["executors"]["B"]):
        raise ExperimentError("executor B commitment mismatch")
    expected_blind = sha256({"reviewer_id": package["reviewer"]["reviewer_id"],
                             "assessment": package["reviewer"]["blind_assessment"]})
    if package["commitments"]["reviewer_blind"] != expected_blind:
        raise ExperimentError("reviewer blind commitment mismatch")

    # Verify semantic bindings, not merely self-consistent hashes. An attacker
    # who edits a field and recomputes the entire public hash chain must still
    # fail if the edited field no longer matches its committed source.
    if package.get("schema_version") != VERSION:
        raise ExperimentError("unsupported experiment schema version")
    if package.get("task_sha256") != sha256(package.get("task")):
        raise ExperimentError("task content does not match frozen task hash")
    if events[0]["payload"].get("protocol_sha256") != package.get("protocol_sha256"):
        raise ExperimentError("frozen protocol reference mismatch")
    if events[0]["payload"].get("case_sha256") != package.get("case_sha256"):
        raise ExperimentError("frozen case reference mismatch")
    if events[0]["payload"].get("task_sha256") != sha256(package.get("task")):
        raise ExperimentError("frozen task content mismatch")

    executors = package.get("executors", {})
    if executors.get("A", {}).get("executor_id") == executors.get("B", {}).get("executor_id"):
        raise ExperimentError("executor identities must differ")
    reviewer_id = package.get("reviewer", {}).get("reviewer_id")
    if reviewer_id in {executors.get("A", {}).get("executor_id"),
                       executors.get("B", {}).get("executor_id")}:
        raise ExperimentError("reviewer identity must be distinct")
    if events[1]["payload"].get("executor_id") != executors["A"]["executor_id"]:
        raise ExperimentError("executor A identity does not match event")
    if events[2]["payload"].get("executor_id") != executors["B"]["executor_id"]:
        raise ExperimentError("executor B identity does not match event")
    if events[3]["payload"].get("reviewer_id") != reviewer_id:
        raise ExperimentError("reviewer identity does not match event")
    if timestamp_authority is None:
        raise ExperimentError("timestamp authority is required to verify external anchor")
    expected_external_commitment = {"experiment_id": package["experiment_id"],
                                    "reviewer_id": reviewer_id,
                                    "assessment_sha256": package["commitments"]["reviewer_blind"],
                                    "protocol_sha256": package["protocol_sha256"],
                                    "case_sha256": package["case_sha256"]}
    if package.get("external_timestamp_commitment") != expected_external_commitment:
        raise ExperimentError("external timestamp commitment does not bind blind review")
    try:
        verify_anchor(package.get("external_timestamp_anchor"),
                      package.get("external_timestamp_commitment"), timestamp_authority)
    except ExternalCommitmentError as exc:
        raise ExperimentError("external timestamp anchor verification failed") from exc
    if events[4]["payload"].get("commitment_sha256") != package["external_timestamp_anchor"].get("commitment_sha256"):
        raise ExperimentError("external timestamp event does not match anchor")
    if events[5]["payload"] != {"A": package["commitments"]["A"],
                                "B": package["commitments"]["B"]}:
        raise ExperimentError("reveal event does not match committed outputs")
    if events[6]["payload"].get("assessment") != package["reviewer"].get("final_assessment"):
        raise ExperimentError("final reviewer assessment does not match event")
    return True
