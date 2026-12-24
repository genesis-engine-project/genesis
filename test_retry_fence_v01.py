#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Durability, replay and concurrency tests for retry fencing."""
import multiprocessing
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from retry_fence_v01 import RetryFence

NOW = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)
INVOCATION = {
    "execution_id": "exec-fence-1", "worker_id": "worker-1",
    "attempt": 1, "lease_expires_at": "2026-12-23T11:59:00Z",
}
OBSERVATION = {
    "execution_id": "exec-fence-1", "worker_id": "worker-1",
    "attempt": 1, "outcome": "NOT_EXECUTED",
    "observer_id": "independent-witness",
    "observed_at": "2026-12-23T12:00:00Z", "evidence_sha256": "a" * 64,
}
POLICY = {"allow_retry": True, "max_attempts": 3}


def _claim_in_process(database, queue):
    result = RetryFence(database).claim_retry(
        INVOCATION, OBSERVATION, policy=POLICY,
        evidence_verifier=lambda _: True, now=NOW,
    )
    queue.put(result["decision"])


class RetryFenceV01Tests(unittest.TestCase):
    def claim(self, fence, *, invocation=INVOCATION, observation=OBSERVATION):
        return fence.claim_retry(
            invocation, observation, policy=POLICY,
            evidence_verifier=lambda _: True, now=NOW,
        )

    def test_claim_is_durable_and_same_authorization_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "fence.sqlite3"
            first = self.claim(RetryFence(db))
            second = self.claim(RetryFence(db))
            reopened = RetryFence(db)
            claims = reopened.claims("exec-fence-1")
        self.assertEqual(first["decision"], "CLAIMED")
        self.assertFalse(first["execution_started"])
        self.assertEqual(second["decision"], "ALREADY_CLAIMED")
        self.assertEqual(first["idempotency_token"], second["idempotency_token"])
        self.assertEqual(len(claims), 1)

    def test_unknown_or_unverified_outcome_never_creates_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            fence = RetryFence(Path(tmp) / "fence.sqlite3")
            unknown = self.claim(fence, observation=dict(OBSERVATION, outcome="UNKNOWN"))
            rejected = fence.claim_retry(
                INVOCATION, OBSERVATION, policy=POLICY,
                evidence_verifier=lambda _: False, now=NOW,
            )
            claims = fence.claims()
        self.assertEqual(unknown["decision"], "NO_CLAIM")
        self.assertEqual(rejected["decision"], "NO_CLAIM")
        self.assertEqual(claims, [])

    def test_conflicting_evidence_cannot_reuse_an_attempt(self):
        with tempfile.TemporaryDirectory() as tmp:
            fence = RetryFence(Path(tmp) / "fence.sqlite3")
            first = self.claim(fence)
            conflict = self.claim(
                fence, observation=dict(OBSERVATION, evidence_sha256="b" * 64)
            )
        self.assertEqual(first["decision"], "CLAIMED")
        self.assertEqual(conflict["decision"], "FENCED")

    def test_attempt_sequence_cannot_skip_a_fence(self):
        with tempfile.TemporaryDirectory() as tmp:
            fence = RetryFence(Path(tmp) / "fence.sqlite3")
            skipped = self.claim(
                fence, invocation=dict(INVOCATION, attempt=2),
                observation=dict(OBSERVATION, attempt=2),
            )
        self.assertEqual(skipped["decision"], "FENCED")
        self.assertEqual(skipped["reason"], "retry_attempt_sequence_gap_or_stale_authorization")

    def test_concurrent_processes_create_one_single_use_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = str(Path(tmp) / "fence.sqlite3")
            ctx = multiprocessing.get_context("spawn")
            queue = ctx.Queue()
            processes = [ctx.Process(target=_claim_in_process, args=(db, queue)) for _ in range(6)]
            for process in processes:
                process.start()
            for process in processes:
                process.join(15)
            self.assertTrue(all(process.exitcode == 0 for process in processes))
            decisions = [queue.get(timeout=2) for _ in processes]
            claims = RetryFence(db).claims()
        self.assertEqual(decisions.count("CLAIMED"), 1)
        self.assertEqual(decisions.count("ALREADY_CLAIMED"), 5)
        self.assertEqual(len(claims), 1)

    def test_symlink_database_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "target.sqlite3"
            target.touch()
            link = root / "link.sqlite3"
            link.symlink_to(target)
            with self.assertRaisesRegex(ValueError, "symlink"):
                RetryFence(link)

    def test_dangling_symlink_database_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            link = root / "dangling.sqlite3"
            link.symlink_to(root / "missing.sqlite3")
            with self.assertRaisesRegex(ValueError, "symlink"):
                RetryFence(link)


if __name__ == "__main__":
    unittest.main()
