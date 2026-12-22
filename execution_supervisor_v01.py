#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed execution supervision and safe failover decision v0.1.

This module decides whether retry/failover is safe; it does not launch or kill
operating-system processes. A retry is permitted only with independently
verified evidence that the prior attempt did not execute.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, Callable, Mapping

from genesis_contracts_v01 import Status, require_sha256, require_text, require_timestamp, sha256_value


OBSERVATIONS = {"NOT_EXECUTED", "EXECUTED", "UNKNOWN"}


def evaluate_failover(
    invocation: Mapping[str, Any],
    observation: Mapping[str, Any] | None,
    *,
    policy: Mapping[str, Any] | None,
    evidence_verifier: Callable[[Mapping[str, Any]], bool] | None,
    now: datetime | None = None,
) -> dict:
    """Authorize retry only after lease expiry and verified NOT_EXECUTED proof."""
    try:
        if not isinstance(invocation, Mapping):
            raise ValueError("invocation must be an object")
        execution_id = require_text(invocation.get("execution_id"), "execution_id")
        worker_id = require_text(invocation.get("worker_id"), "worker_id")
        attempt = invocation.get("attempt")
        if not isinstance(attempt, int) or isinstance(attempt, bool) or attempt < 1:
            raise ValueError("attempt must be a positive integer")
        lease_expires = require_timestamp(invocation.get("lease_expires_at"), "lease_expires_at")
    except (TypeError, ValueError) as exc:
        return {"status": Status.FAIL.value, "decision": "NO_RETRY", "reason": f"invocation_invalid: {exc}"}

    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        return {"status": Status.FAIL.value, "decision": "NO_RETRY", "reason": "supervisor_clock_must_be_timezone_aware"}
    current = current.astimezone(timezone.utc)
    if current < lease_expires:
        return {"status": Status.BLOCKED.value, "decision": "WAIT", "reason": "worker_lease_not_expired"}

    if observation is None:
        return {"status": Status.UNKNOWN.value, "decision": "NO_RETRY", "reason": "execution_outcome_unknown"}
    try:
        if not isinstance(observation, Mapping):
            raise ValueError("observation must be an object")
        outcome = observation.get("outcome")
        if outcome not in OBSERVATIONS:
            raise ValueError("outcome must be NOT_EXECUTED, EXECUTED or UNKNOWN")
        if observation.get("execution_id") != execution_id or observation.get("attempt") != attempt:
            raise ValueError("observation does not bind to exact execution attempt")
        if observation.get("worker_id") != worker_id:
            raise ValueError("observation does not bind to exact worker")
        observer_id = require_text(observation.get("observer_id"), "observer_id")
        if observer_id == worker_id:
            raise ValueError("observer must be independent from worker")
        observed_at = require_timestamp(observation.get("observed_at"), "observed_at")
        if observed_at < lease_expires or observed_at > current:
            raise ValueError("observation must be made after lease expiry and not in the future")
        require_sha256(observation.get("evidence_sha256"), "evidence_sha256")
    except (TypeError, ValueError) as exc:
        return {"status": Status.FAIL.value, "decision": "NO_RETRY", "reason": f"observation_invalid: {exc}"}

    if outcome == "EXECUTED":
        return {"status": Status.BLOCKED.value, "decision": "NO_RETRY", "reason": "prior_attempt_executed"}
    if outcome == "UNKNOWN":
        return {"status": Status.UNKNOWN.value, "decision": "NO_RETRY", "reason": "prior_attempt_outcome_unknown"}
    if not isinstance(policy, Mapping) or policy.get("allow_retry") is not True:
        return {"status": Status.BLOCKED.value, "decision": "NO_RETRY", "reason": "retry_policy_unavailable_or_denied"}
    if not callable(evidence_verifier):
        return {"status": Status.UNAVAILABLE.value, "decision": "NO_RETRY", "reason": "independent_evidence_verifier_unavailable"}
    # A verifier is an extension point, not an authority to rewrite the
    # observation being authorized. Verify a detached snapshot and reject
    # callbacks that mutate it (including mutations to nested evidence).
    try:
        verifier_input = deepcopy(dict(observation))
        observation_digest = sha256_value(verifier_input)
        verified = evidence_verifier(verifier_input)
        unchanged = __import__("genesis_contracts_v01").sha256_value(verifier_input) == observation_digest
    except Exception as exc:
        return {"status": Status.UNKNOWN.value, "decision": "NO_RETRY", "reason": f"evidence_verification_error: {type(exc).__name__}"}
    if not unchanged:
        return {"status": Status.FAIL.value, "decision": "NO_RETRY", "reason": "evidence_verifier_mutated_observation"}
    if verified is not True:
        return {"status": Status.FAIL.value, "decision": "NO_RETRY", "reason": "not_executed_evidence_invalid"}
    max_attempts = policy.get("max_attempts")
    if not isinstance(max_attempts, int) or isinstance(max_attempts, bool) or max_attempts < 1:
        return {"status": Status.FAIL.value, "decision": "NO_RETRY", "reason": "retry_policy_invalid"}
    if attempt >= max_attempts:
        return {"status": Status.BLOCKED.value, "decision": "NO_RETRY", "reason": "max_attempts_reached"}
    return {
        "status": Status.PASS.value,
        "decision": "RETRY_ALLOWED",
        "execution_id": execution_id,
        "previous_worker_id": worker_id,
        "previous_attempt": attempt,
        "next_attempt": attempt + 1,
        "observer_id": observer_id,
        "evidence_sha256": observation["evidence_sha256"],
        "note": "This authorizes a new attempt; it does not assert exactly-once side effects.",
    }
