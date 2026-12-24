#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Real OS-process termination and durable retry continuation restore drills."""
import multiprocessing
import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from retry_effect_ledger_v01 import EffectLedger
from retry_fence_v01 import RetryFence
from retry_continuation_v01 import RetryContinuation

NOW = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)
INVOCATION = {
    "execution_id": "process-kill-exec-1", "worker_id": "provider-worker",
    "attempt": 1, "lease_expires_at": "2026-12-23T11:59:00Z",
}
OBSERVATION = {
    "execution_id": "process-kill-exec-1", "worker_id": "provider-worker",
    "attempt": 1, "outcome": "NOT_EXECUTED", "observer_id": "independent-witness",
    "observed_at": "2026-12-23T12:00:00Z", "evidence_sha256": "a" * 64,
}
POLICY = {"allow_retry": True, "max_attempts": 2}
CONTRACT = "c" * 64
PAYLOAD = {"artifact_sha256": "b" * 64}


def _worker_contract(fn):
    fn.supports_idempotency = True
    fn.idempotency_contract_sha256 = CONTRACT
    return fn


def _kill_after_dispatch(fence_path, effect_path):
    fence = RetryFence(fence_path)
    effects = EffectLedger(effect_path)
    controller = RetryContinuation(fence, effects)

    @_worker_contract
    def kill_worker(payload, token):
        os._exit(73)

    controller.continue_once(
        INVOCATION, OBSERVATION, policy=POLICY,
        evidence_verifier=lambda _: True, effect_name="provider-upload",
        payload=PAYLOAD, worker=kill_worker,
        worker_contract_sha256=CONTRACT, now=NOW,
    )
    os._exit(74)  # Reaching here means the worker unexpectedly returned.


def _kill_after_prepare_before_dispatch(fence_path, effect_path):
    fence = RetryFence(fence_path)
    effects = EffectLedger(effect_path)
    claim = fence.claim_retry(
        INVOCATION, OBSERVATION, policy=POLICY,
        evidence_verifier=lambda _: True, now=NOW,
    )
    if claim.get("decision") not in {"CLAIMED", "ALREADY_CLAIMED"}:
        os._exit(75)
    prepared = effects.prepare(
        retry_token=claim["idempotency_token"],
        effect_name="provider-upload",
        payload={
            "worker_contract_sha256": CONTRACT,
            "payload": PAYLOAD,
        },
    )
    if prepared.get("status") != "PASS":
        os._exit(76)
    os._exit(77)


class ProcessKillRestoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.fence_path = str(root / "retry.sqlite3")
        self.effect_path = str(root / "effects.sqlite3")
        self.ctx = multiprocessing.get_context("fork")

    def tearDown(self):
        self.tmp.cleanup()

    def _spawn_and_kill(self, target):
        child = self.ctx.Process(target=target, args=(self.fence_path, self.effect_path))
        child.start()
        child.join(timeout=10)
        if child.is_alive():
            child.kill()
            child.join(timeout=5)
            self.fail("child process did not terminate within the drill timeout")
        return child.exitcode

    def test_kill_after_durable_dispatch_never_replays_provider_call(self):
        self.assertEqual(self._spawn_and_kill(_kill_after_dispatch), 73)

        # A fresh OS process context reopens both durable ledgers from disk.
        fence = RetryFence(self.fence_path)
        effects = EffectLedger(self.effect_path)
        controller = RetryContinuation(fence, effects)
        calls = []

        @_worker_contract
        def forbidden_replay(payload, token):
            calls.append((payload, token))
            return {"unexpected": True}

        result = controller.continue_once(
            INVOCATION, OBSERVATION, policy=POLICY,
            evidence_verifier=lambda _: True, effect_name="provider-upload",
            payload=PAYLOAD, worker=forbidden_replay,
            worker_contract_sha256=CONTRACT, now=NOW,
        )
        self.assertEqual(result["decision"], "NO_DISPATCH")
        self.assertEqual(result["effect_state"], "UNKNOWN")
        self.assertEqual(calls, [])
        self.assertEqual(len(fence.claims("process-kill-exec-1")), 1)

    def test_kill_after_prepare_before_dispatch_resumes_once(self):
        self.assertEqual(self._spawn_and_kill(_kill_after_prepare_before_dispatch), 77)

        fence = RetryFence(self.fence_path)
        effects = EffectLedger(self.effect_path)
        controller = RetryContinuation(fence, effects)
        calls = []

        @_worker_contract
        def resumed_worker(payload, token):
            calls.append((dict(payload), token))
            return {"provider_receipt": "untrusted-return"}

        result = controller.continue_once(
            INVOCATION, OBSERVATION, policy=POLICY,
            evidence_verifier=lambda _: True, effect_name="provider-upload",
            payload=PAYLOAD, worker=resumed_worker,
            worker_contract_sha256=CONTRACT, now=NOW,
        )
        self.assertEqual(result["decision"], "DISPATCHED")
        self.assertEqual(result["status"], "PENDING_WITNESS")
        self.assertEqual(len(calls), 1)
        self.assertEqual(effects.get(result["effect_id"])["state"], "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
