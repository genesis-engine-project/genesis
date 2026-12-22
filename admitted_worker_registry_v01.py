#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS admitted-worker activation boundary v0.1.

Admission evidence is not execution. This module joins a verified admission
decision to a concrete in-memory WorkerRegistry registration and records both
transitions in an append-only, hash-chained receipt ledger. It does not create
code, provision OS isolation, or grant production/release authority.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
from pathlib import Path
from threading import RLock
from typing import Callable, Mapping

from genesis_contracts_v01 import sha256_value
from worker_admission_v01 import evaluate_worker_admission

_LEDGER_LOCK = RLock()
SCHEMA = "genesis.worker-admission-ledger.v0.1"
GENESIS_HASH = "0" * 64


def _canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def _record_hash(record: Mapping) -> str:
    body = {key: value for key, value in record.items() if key != "record_sha256"}
    return hashlib.sha256(_canonical(body)).hexdigest()


def read_ledger(path: str | Path) -> list[dict]:
    ledger = Path(path)
    if not ledger.exists():
        return []
    records: list[dict] = []
    previous = GENESIS_HASH
    with ledger.open("r", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"admission ledger invalid JSON at line {line_no}") from exc
            if not isinstance(record, dict) or record.get("schema") != SCHEMA:
                raise ValueError(f"admission ledger schema mismatch at line {line_no}")
            if record.get("sequence") != line_no:
                raise ValueError(f"admission ledger sequence gap at line {line_no}")
            if record.get("previous_sha256") != previous:
                raise ValueError(f"admission ledger chain mismatch at line {line_no}")
            if record.get("record_sha256") != _record_hash(record):
                raise ValueError(f"admission ledger digest mismatch at line {line_no}")
            previous = record["record_sha256"]
            records.append(record)
    return records


def _append(path: str | Path, event: str, payload: Mapping) -> dict:
    ledger = Path(path)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with _LEDGER_LOCK, ledger.open("a+", encoding="utf-8") as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        try:
            records = read_ledger(ledger)
            previous = records[-1]["record_sha256"] if records else GENESIS_HASH
            record = {
                "schema": SCHEMA,
                "sequence": len(records) + 1,
                "event": event,
                "payload": dict(payload),
                "previous_sha256": previous,
            }
            record["record_sha256"] = _record_hash(record)
            stream.seek(0, os.SEEK_END)
            stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
            return record
        finally:
            fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def admit_and_register_worker(
    candidate: Mapping,
    source_bytes: bytes,
    worker: Callable[[dict], dict],
    registry,
    *,
    policy: Mapping | None,
    signature_verifier,
    ledger_path: str | Path,
    now=None,
) -> dict:
    """Verify exact source bytes and admission evidence before registration."""
    if not isinstance(source_bytes, bytes):
        return {"status": "BLOCKED", "reason": "source_bytes_must_be_bytes"}
    source = candidate.get("source") if isinstance(candidate, Mapping) else None
    if not isinstance(source, Mapping):
        return {"status": "BLOCKED", "reason": "candidate_source_missing"}
    observed = hashlib.sha256(source_bytes).hexdigest()
    if observed != source.get("sha256"):
        return {"status": "FAIL", "reason": "source_content_digest_mismatch",
                "expected_sha256": source.get("sha256"), "observed_sha256": observed}
    if not callable(worker):
        return {"status": "BLOCKED", "reason": "worker_callable_missing"}
    if not callable(getattr(registry, "register", None)) or not callable(getattr(registry, "get", None)):
        return {"status": "BLOCKED", "reason": "worker_registry_unavailable"}
    capability = candidate.get("capability")
    candidate_id = candidate.get("candidate_id")
    if not isinstance(capability, str) or not capability.strip():
        return {"status": "BLOCKED", "reason": "capability_missing"}
    if registry.get(capability) is not None:
        return {"status": "BLOCKED", "reason": "capability_already_registered"}
    decision = evaluate_worker_admission(
        candidate, policy=policy, signature_verifier=signature_verifier, now=now,
    )
    if decision.get("status") != "PASS":
        return {"status": decision.get("status", "UNKNOWN"),
                "reason": decision.get("reason", "admission_not_passed")}
    try:
        _append(ledger_path, "ADMISSION_ACCEPTED", {
            "candidate_id": candidate_id, "capability": capability,
            "candidate_sha256": decision["candidate_sha256"],
            "source_sha256": observed,
            "authority_decision_id": decision["authority_decision_id"],
            "verifier_id": decision["verifier_id"],
        })
        register_if_absent = getattr(registry, "register_if_absent", None)
        if not callable(register_if_absent):
            raise RuntimeError("worker registry lacks atomic register_if_absent capability")
        if register_if_absent(capability, worker, version=str(candidate["worker_version"])) is not True:
            _append(ledger_path, "WORKER_REGISTRATION_BLOCKED", {
                "candidate_id": candidate_id, "capability": capability,
                "reason": "capability_claimed_concurrently",
            })
            return {"status": "BLOCKED", "reason": "capability_claimed_concurrently",
                    "candidate_id": candidate_id, "capability": capability}
        if registry.get(capability) is not worker:
            raise RuntimeError("registry did not retain the admitted worker callable")
        _append(ledger_path, "WORKER_REGISTERED", {
            "candidate_id": candidate_id, "capability": capability,
            "worker_version": str(candidate["worker_version"]),
            "candidate_sha256": decision["candidate_sha256"],
        })
    except Exception as exc:
        return {"status": "UNKNOWN", "reason": f"activation_incomplete:{type(exc).__name__}",
                "candidate_id": candidate_id, "capability": capability}
    return {
        "status": "PASS", "decision": "WORKER_REGISTERED",
        "candidate_id": candidate_id, "capability": capability,
        "worker_version": registry.version(capability),
        "candidate_sha256": decision["candidate_sha256"],
        "source_sha256": observed,
        "ledger_records": len(read_ledger(ledger_path)),
        "scope_note": "Registered in this process only; no durable deployment or production authority is implied.",
    }
