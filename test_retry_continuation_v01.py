#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Crash-boundary and single-dispatch tests for supervised continuation."""
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from retry_effect_ledger_v01 import EffectLedger
from retry_fence_v01 import RetryFence
from retry_continuation_v01 import RetryContinuation

NOW = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)
INVOCATION = {"execution_id": "exec-cont-1", "worker_id": "worker-1",
              "attempt": 1, "lease_expires_at": "2026-12-23T11:59:00Z"}
OBSERVATION = {"execution_id": "exec-cont-1", "worker_id": "worker-1",
               "attempt": 1, "outcome": "NOT_EXECUTED",
               "observer_id": "independent-witness",
               "observed_at": "2026-12-23T12:00:00Z",
               "evidence_sha256": "a" * 64}
POLICY = {"allow_retry": True, "max_attempts": 3}
CONTRACT_SHA = "c" * 64


class RetryContinuationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.fence = RetryFence(root / "retry.sqlite3")
        self.effects = EffectLedger(root / "effects.sqlite3")
        self.controller = RetryContinuation(self.fence, self.effects)
        self.calls = []

        def worker(payload, idempotency_token):
            self.calls.append((dict(payload), idempotency_token))
            return {"provider_receipt": "untrusted-worker-return"}

        worker.supports_idempotency = True
        worker.idempotency_contract_sha256 = CONTRACT_SHA
        self.worker = worker

    def tearDown(self):
        self.tmp.cleanup()

    def invoke(self, worker=None):
        return self.controller.continue_once(
            INVOCATION, OBSERVATION, policy=POLICY,
            evidence_verifier=lambda _: True, effect_name="upload",
            payload={"artifact_sha256": "b" * 64},
            worker=worker or self.worker,
            worker_contract_sha256=CONTRACT_SHA, now=NOW,
        )

    def test_first_call_dispatches_once_with_retry_token_and_waits_for_witness(self):
        result = self.invoke()
        self.assertEqual(result["decision"], "DISPATCHED")
        self.assertEqual(result["status"], "PENDING_WITNESS")
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0][1], result["idempotency_token"])
        self.assertFalse(result["worker_result_trusted"])
        self.assertEqual(self.effects.get(result["effect_id"])["state"], "UNKNOWN")

    def test_duplicate_delivery_never_calls_worker_twice(self):
        first = self.invoke()
        second = self.invoke()
        self.assertEqual(first["decision"], "DISPATCHED")
        self.assertEqual(second["decision"], "NO_DISPATCH")
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(second["effect_state"], "UNKNOWN")

    def test_crash_after_prepare_before_dispatch_can_resume_once(self):
        claim = self.fence.claim_retry(
            INVOCATION, OBSERVATION, policy=POLICY,
            evidence_verifier=lambda _: True, now=NOW,
        )
        self.effects.prepare(
            retry_token=claim["idempotency_token"], effect_name="upload",
            payload={"worker_contract_sha256": CONTRACT_SHA,
                     "payload": {"artifact_sha256": "b" * 64}},
        )
        resumed = self.invoke()
        self.assertEqual(resumed["decision"], "DISPATCHED")
        self.assertEqual(len(self.calls), 1)

    def test_crash_after_dispatch_start_blocks_replay(self):
        claim = self.fence.claim_retry(
            INVOCATION, OBSERVATION, policy=POLICY,
            evidence_verifier=lambda _: True, now=NOW,
        )
        prepared = self.effects.prepare(
            retry_token=claim["idempotency_token"], effect_name="upload",
            payload={"worker_contract_sha256": CONTRACT_SHA,
                     "payload": {"artifact_sha256": "b" * 64}},
        )
        self.effects.begin_dispatch(prepared["effect_id"])
        reopened = RetryContinuation(
            RetryFence(Path(self.tmp.name) / "retry.sqlite3"),
            EffectLedger(Path(self.tmp.name) / "effects.sqlite3"),
        )
        result = reopened.continue_once(
            INVOCATION, OBSERVATION, policy=POLICY,
            evidence_verifier=lambda _: True, effect_name="upload",
            payload={"artifact_sha256": "b" * 64}, worker=self.worker,
            worker_contract_sha256=CONTRACT_SHA, now=NOW,
        )
        self.assertEqual(result["decision"], "NO_DISPATCH")
        self.assertEqual(len(self.calls), 0)

    def test_worker_failure_remains_unknown_and_is_not_replayed(self):
        def broken(payload, token):
            self.calls.append((payload, token))
            raise TimeoutError("provider response lost")
        broken.supports_idempotency = True
        broken.idempotency_contract_sha256 = CONTRACT_SHA
        first = self.invoke(broken)
        second = self.invoke(broken)
        self.assertEqual(first["status"], "UNKNOWN")
        self.assertEqual(second["decision"], "NO_DISPATCH")
        self.assertEqual(len(self.calls), 1)

    def test_worker_without_idempotency_contract_is_rejected(self):
        def unsafe(payload, token):
            self.calls.append((payload, token))
        result = self.invoke(unsafe)
        self.assertEqual(result["reason"], "worker_idempotency_contract_not_declared")
        self.assertEqual(self.calls, [])
        self.assertEqual(self.fence.claims(), [])


if __name__ == "__main__":
    unittest.main()
