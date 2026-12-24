#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Single-host supervised retry continuation for idempotent provider workers.

The controller consumes the durable retry authorization, persists the effect
intent, crosses a one-way dispatch fence, and invokes a worker with the exact
idempotency token. It never interprets the worker return value as independent
proof of provider outcome; the effect remains UNKNOWN until a Witness reconciles it.
"""
from __future__ import annotations

import hashlib
from typing import Any, Callable, Mapping

from retry_effect_ledger_v01 import EffectLedger
from retry_fence_v01 import RetryFence


def _valid_sha256(value: Any) -> bool:
    if not isinstance(value, str) or len(value) != 64:
        return False
    try:
        int(value, 16)
    except ValueError:
        return False
    return True


class RetryContinuation:
    """One-shot bridge from retry authorization to an idempotency-aware worker."""

    def __init__(self, fence: RetryFence, effects: EffectLedger):
        self.fence = fence
        self.effects = effects

    def continue_once(
        self,
        invocation: Mapping[str, Any],
        observation: Mapping[str, Any],
        *,
        policy: Mapping[str, Any] | None,
        evidence_verifier: Callable[[Mapping[str, Any]], bool] | None,
        effect_name: str,
        payload: Mapping[str, Any],
        worker: Callable[[dict, str], Any],
        worker_contract_sha256: str,
        now=None,
    ) -> dict:
        """Dispatch at most once; return pending evidence state, never ACCEPTED."""
        if not callable(worker):
            return {"status": "BLOCKED", "reason": "worker_callable_missing"}
        if getattr(worker, "supports_idempotency", False) is not True:
            return {"status": "BLOCKED", "reason": "worker_idempotency_contract_not_declared"}
        if (not _valid_sha256(worker_contract_sha256)
                or getattr(worker, "idempotency_contract_sha256", None) != worker_contract_sha256):
            return {"status": "BLOCKED", "reason": "worker_idempotency_contract_digest_mismatch"}

        claim = self.fence.claim_retry(
            invocation, observation, policy=policy,
            evidence_verifier=evidence_verifier, now=now,
        )
        if claim.get("decision") not in {"CLAIMED", "ALREADY_CLAIMED"}:
            return {"status": claim.get("status", "BLOCKED"),
                    "decision": "NO_DISPATCH", "reason": claim.get("reason", "retry_not_claimed")}

        token = claim.get("idempotency_token")
        if not isinstance(token, str) or not token:
            return {"status": "BLOCKED", "decision": "NO_DISPATCH",
                    "reason": "retry_idempotency_token_missing"}

        effect_payload = {
            "worker_contract_sha256": worker_contract_sha256,
            "payload": dict(payload),
        }
        prepared = self.effects.prepare(
            retry_token=token, effect_name=effect_name, payload=effect_payload,
        )
        if prepared.get("status") != "PASS":
            return {"status": prepared.get("status", "BLOCKED"),
                    "decision": "NO_DISPATCH",
                    "reason": prepared.get("reason", "effect_intent_not_prepared")}
        effect_id = prepared["effect_id"]

        dispatch = self.effects.begin_dispatch(effect_id)
        if dispatch.get("decision") != "DISPATCH_STARTED":
            return {"status": "BLOCKED", "decision": "NO_DISPATCH",
                    "reason": dispatch.get("reason", "dispatch_fenced"),
                    "effect_id": effect_id, "effect_state": dispatch.get("state")}

        try:
            result = worker(dict(payload), effect_id)
        except Exception as exc:
            # Even interruption-like failures leave the durable state UNKNOWN.
            return {
                "status": "UNKNOWN", "decision": "DISPATCH_OUTCOME_PENDING",
                "reason": f"worker_call_ended_without_witness:{type(exc).__name__}",
                "effect_id": effect_id, "idempotency_token": effect_id,
                "retry_authorization_token": token, "worker_result_trusted": False,
            }
        return {
            "status": "PENDING_WITNESS", "decision": "DISPATCHED",
            "effect_id": effect_id, "idempotency_token": effect_id,
            "retry_authorization_token": token, "effect_state": "UNKNOWN", "worker_result": result,
            "worker_result_trusted": False,
            "next_required_step": "independent_effect_reconciliation",
        }
