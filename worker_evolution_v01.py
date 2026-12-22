#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS worker evolution orchestrator v0.1.

Coordinates gap proposal -> candidate construction -> independent testing ->
admission -> process-local registration. Code creation and test execution are
injected capabilities: this module never executes generated source itself.
It fails closed and records each stage in a caller-supplied append-only journal.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import hashlib
import json
from typing import Callable, Mapping

from admitted_worker_registry_v01 import admit_and_register_worker

SCHEMA = "genesis.worker-evolution"
VERSION = "0.1.0"


def _canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def _digest(value: object) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


def _emit(journal: Callable[[Mapping], object] | None, event: str,
          run_id: str, payload: Mapping) -> None:
    if not callable(journal):
        raise RuntimeError("evolution journal unavailable")
    journal({"schema": SCHEMA, "version": VERSION, "run_id": run_id,
             "event": event, "payload": deepcopy(dict(payload))})


def evolve_worker(gap: Mapping, *, run_id: str,
                  discover: Callable[[Mapping], Mapping],
                  build: Callable[[Mapping], Mapping],
                  independent_test: Callable[[Mapping, bytes], Mapping],
                  registry, policy: Mapping | None, signature_verifier,
                  ledger_path, journal: Callable[[Mapping], object] | None,
                  now: datetime | None = None) -> dict:
    """Run one worker evolution without treating proposal or tests as admission.

    Builder returns candidate, source_bytes and worker. The independent test
    callback returns status, verifier_id, subject_sha256 and evidence_refs.
    """
    if not isinstance(run_id, str) or not run_id.strip():
        return {"status": "BLOCKED", "reason": "run_id_required"}
    if not isinstance(gap, Mapping):
        return {"status": "BLOCKED", "reason": "gap_must_be_object"}
    try:
        _emit(journal, "EVOLUTION_STARTED", run_id, {"gap_sha256": _digest(gap)})
        proposal = discover(deepcopy(dict(gap)))
        if not isinstance(proposal, Mapping):
            raise ValueError("discovery must return an object")
        _emit(journal, "CAPABILITY_PROPOSED", run_id, {"proposal_sha256": _digest(proposal)})
        built = build(deepcopy(dict(proposal)))
        if not isinstance(built, Mapping):
            raise ValueError("builder must return an object")
        candidate = deepcopy(built.get("candidate"))
        source_bytes, worker = built.get("source_bytes"), built.get("worker")
        if not isinstance(candidate, dict) or not isinstance(source_bytes, bytes) or not callable(worker):
            raise ValueError("builder must return candidate, source_bytes and worker")
        source = candidate.get("source")
        if not isinstance(source, dict):
            raise ValueError("candidate source record is missing")
        source_sha = hashlib.sha256(source_bytes).hexdigest()
        if source.get("sha256") != source_sha:
            raise ValueError("candidate source digest does not match built bytes")
        # The callable activated in Runtime must be explicitly bound by the
        # trusted builder adapter to the exact source bytes independently tested
        # below. Without this binding, tests could approve source A while the
        # registry activates callable B.
        worker_source_sha = built.get("worker_source_sha256")
        if worker_source_sha != source_sha:
            raise ValueError("runtime worker is not bound to the exact tested source bytes")
        _emit(journal, "WORKER_CANDIDATE_BUILT", run_id, {
            "candidate_id": candidate.get("candidate_id"), "source_sha256": source_sha,
            "worker_source_sha256": worker_source_sha,
            "candidate_sha256": _digest(candidate)})
        test = independent_test(deepcopy(candidate), source_bytes)
        if not isinstance(test, Mapping):
            raise ValueError("independent test runner must return an object")
        if test.get("status") != "PASS":
            _emit(journal, "WORKER_TEST_REJECTED", run_id,
                  {"status": test.get("status", "UNKNOWN")})
            return {"status": test.get("status", "UNKNOWN"),
                    "reason": "independent_worker_tests_not_passed"}
        if test.get("subject_sha256") != source_sha:
            raise ValueError("independent tests are not bound to exact source bytes")
        if test.get("verifier_id") == candidate.get("producer_id"):
            raise ValueError("worker producer cannot be its independent verifier")
        refs = test.get("evidence_refs")
        if not isinstance(refs, list) or not refs or any(not isinstance(x, str) or not x.strip() for x in refs):
            raise ValueError("independent test evidence references are required")
        candidate["test_evidence"] = dict(candidate["test_evidence"])
        candidate["test_evidence"].update({"status": "PASS", "raw_evidence_refs": list(refs)})
        candidate["independent_verification"] = {
            "verifier_id": test["verifier_id"], "status": "PASS",
            "subject_sha256": source_sha, "evidence_refs": list(refs)}
        _emit(journal, "WORKER_TESTED", run_id, {
            "candidate_id": candidate["candidate_id"], "source_sha256": source_sha,
            "verifier_id": test["verifier_id"], "evidence_refs": list(refs)})
        activation = admit_and_register_worker(
            candidate, source_bytes, worker, registry, policy=policy,
            signature_verifier=signature_verifier, ledger_path=ledger_path, now=now)
        _emit(journal, "WORKER_ACTIVATION_RESULT", run_id, {
            "candidate_id": candidate.get("candidate_id"),
            "status": activation.get("status"), "decision": activation.get("decision"),
            "reason": activation.get("reason")})
        return {"status": activation.get("status", "UNKNOWN"), "run_id": run_id,
                "candidate_id": candidate.get("candidate_id"),
                "capability": candidate.get("capability"), "source_sha256": source_sha,
                "activation": activation,
                "scope_note": "At most process-local registration; not durable deployment or production authority."}
    except Exception as exc:
        try:
            _emit(journal, "WORKER_EVOLUTION_BLOCKED", run_id,
                  {"error_type": type(exc).__name__, "reason": str(exc)})
        except Exception:
            pass
        return {"status": "BLOCKED", "run_id": run_id,
                "reason": f"worker_evolution_blocked:{type(exc).__name__}:{exc}"}
