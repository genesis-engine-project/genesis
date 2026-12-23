#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Adversarial tests for multihost_fencing_v01 (durable cross-host fencing).

Simulated worlds include: split-brain after lease expiry, hard process death
and restart, concurrent acquirers racing for one resource, direct database
tampering, forged tokens, and a storage that refuses write locks.
"""
from __future__ import annotations

import json
import sqlite3
import threading
import unittest
import uuid

from multihost_fencing_v01 import (
    FencingError,
    FencingStore,
    FencingUnavailable,
)


class SteadyClock:
    """Deterministic clock: tests move time explicitly."""

    def __init__(self, start: float = 1000.0) -> None:
        self.t = float(start)

    def __call__(self) -> float:
        return self.t

    def tick(self, dt: float) -> None:
        self.t += float(dt)


def side_effect_ledger(store: FencingStore, token: dict, name: str, applied: list) -> dict:
    """Apply an external side effect only behind a valid fencing verdict.

    This is the integration contract: the fence decision strictly precedes
    the effect, and a rejected or blocked token never reaches the executor.
    """
    verdict = store.check_write(token)
    if verdict["status"] != "PASS":
        return verdict
    applied.append(name)
    return verdict


class MultihostFencingTests(unittest.TestCase):
    def setUp(self) -> None:
        import tempfile

        self.tmp = tempfile.TemporaryDirectory()
        self.path = f"{self.tmp.name}/fencing.sqlite"
        self.clock = SteadyClock()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def new_store(self) -> FencingStore:
        return FencingStore(self.path, clock=self.clock, lock_retry_deadline_s=1.0)

    # ------------------------------------------------------------------
    def test_acquire_grants_strictly_monotonic_epochs(self):
        s = self.new_store()
        t1 = s.acquire("publication", "host-a", ttl_s=60)
        self.assertEqual(t1["status"], "PASS")
        self.assertEqual(t1["token"]["epoch"], 1)
        self.clock.tick(1)
        t2 = s.acquire("publication", "host-b", ttl_s=60)
        self.assertEqual(t2["status"], "BLOCKED")
        self.clock.tick(120)
        t3 = s.acquire("publication", "host-b", ttl_s=60)
        self.assertEqual(t3["status"], "PASS")
        self.assertEqual(t3["token"]["epoch"], 2)
        self.assertEqual(t3["token"]["epoch"], t1["token"]["epoch"] + 1)

    def test_second_host_is_blocked_while_lease_is_valid(self):
        s = self.new_store()
        s.acquire("publication", "host-a", ttl_s=60)
        verdict = s.acquire("publication", "host-b", ttl_s=60)
        self.assertEqual(verdict["status"], "BLOCKED")
        self.assertEqual(verdict["held_by"], "host-a")
        self.assertGreater(verdict["expires_at"], self.clock.t)

    def test_expired_lease_reports_blocked_not_pass(self):
        s = self.new_store()
        grant = s.acquire("publication", "host-a", ttl_s=10)
        token = grant["token"]
        self.clock.tick(11)
        verdict = s.check_write(token)
        self.assertEqual(verdict["status"], "BLOCKED")
        self.assertIn("expired", verdict["reason"])

    def test_takeover_fences_out_the_previous_epoch(self):
        s = self.new_store()
        grant = s.acquire("publication", "host-a", ttl_s=10)
        stale_token = grant["token"]
        self.clock.tick(11)
        takeover = s.acquire("publication", "host-b", ttl_s=60)
        self.assertEqual(takeover["status"], "PASS")
        self.assertEqual(takeover["token"]["epoch"], stale_token["epoch"] + 1)
        verdict = s.check_write(stale_token)
        self.assertEqual(verdict["status"], "FAIL")
        self.assertIn("superseded", verdict["reason"])

    def test_split_brain_cannot_double_apply_side_effect(self):
        s = self.new_store()
        grant = s.acquire("outputs", "host-a", ttl_s=10)
        token_a = grant["token"]
        applied: list[str] = []
        self.assertEqual(side_effect_ledger(s, token_a, "render-part-1", applied)["status"], "PASS")
        self.assertEqual(applied, ["render-part-1"])
        self.clock.tick(11)
        s.acquire("outputs", "host-b", ttl_s=60)
        # host-a wakes up after its crash believing it still owns the lease
        verdict = side_effect_ledger(s, token_a, "render-part-1", applied)
        self.assertEqual(verdict["status"], "FAIL")
        self.assertEqual(applied, ["render-part-1"], "stale host must not apply again")

    def test_state_survives_hard_process_death_and_restart(self):
        s = self.new_store()
        grant = s.acquire("publication", "host-a", ttl_s=3600)
        self.clock.tick(2)
        s.close()
        reopened = self.new_store()
        verdict = reopened.check_write(grant["token"])
        self.assertEqual(verdict["status"], "PASS")
        self.assertEqual(verdict["epoch"], 1)
        next_grant = reopened.acquire("publication", "host-b", ttl_s=60)
        self.assertEqual(next_grant["status"], "BLOCKED")
        self.assertEqual(reopened.verify_store()["status"], "PASS")

    def test_concurrent_acquire_produces_exactly_one_winner(self):
        barrier = threading.Barrier(2)
        results: dict[str, dict] = {}
        errors: list[str] = []

        def worker(host: str) -> None:
            # Each simulated host owns its own connection, as in real life.
            try:
                store = FencingStore(
                    self.path, clock=self.clock, lock_retry_deadline_s=5.0
                )
                barrier.wait()
                results[host] = store.acquire("gpu-slot", host, ttl_s=30)
            except Exception as exc:  # pragma: no cover - surfaced below
                errors.append(f"{host}: {exc}")

        threads = [threading.Thread(target=worker, args=(h,)) for h in ("host-a", "host-b")]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(errors, [])
        statuses = sorted(r["status"] for r in results.values())
        self.assertEqual(statuses, ["BLOCKED", "PASS"])
        winner = next(r for r in results.values() if r["status"] == "PASS")
        self.assertEqual(winner["token"]["epoch"], 1)

    def test_renew_extends_only_the_current_lease(self):
        s = self.new_store()
        grant = s.acquire("publication", "host-a", ttl_s=10)
        token = grant["token"]
        self.clock.tick(5)
        renewed = s.renew(token, ttl_s=30)
        self.assertEqual(renewed["status"], "PASS")
        fresh_token = renewed["token"]
        self.assertEqual(fresh_token["epoch"], 1)
        self.assertGreater(fresh_token["expires_at"], self.clock.t + 20)
        self.clock.tick(6)
        self.assertEqual(s.check_write(fresh_token)["status"], "PASS")
        self.clock.tick(100)
        takeover = s.acquire("publication", "host-b", ttl_s=30)
        self.assertEqual(takeover["status"], "PASS")
        late_renew = s.renew(fresh_token, ttl_s=30)
        self.assertEqual(late_renew["status"], "FAIL")

    def test_release_fences_the_token_and_epoch_is_never_reused(self):
        s = self.new_store()
        grant = s.acquire("publication", "host-a", ttl_s=60)
        token = grant["token"]
        released = s.release(token)
        self.assertEqual(released["status"], "PASS")
        self.assertEqual(s.check_write(token)["status"], "FAIL")
        regrant = s.acquire("publication", "host-a", ttl_s=60)
        self.assertEqual(regrant["status"], "PASS")
        self.assertEqual(regrant["token"]["epoch"], 2)
        self.assertEqual(s.check_write(token)["status"], "FAIL")

    def test_forged_and_unknown_tokens_are_rejected(self):
        s = self.new_store()
        grant = s.acquire("publication", "host-a", ttl_s=60)
        token = grant["token"]
        with self.assertRaises(FencingError):
            s.check_write({"token_id": token["token_id"]})
        forged = dict(token, epoch=9)
        self.assertEqual(s.check_write(forged)["status"], "FAIL")
        stranger = s.check_write(dict(token, token_id=uuid.uuid4().hex, record_hash="0" * 64))
        self.assertEqual(stranger["status"], "FAIL")

    def test_direct_database_tampering_is_detected(self):
        s = self.new_store()
        s.acquire("publication", "host-a", ttl_s=60)
        s.acquire("publication", "host-b", ttl_s=60)  # blocked, still journaled? no
        conn = sqlite3.connect(self.path)
        conn.execute(
            "UPDATE fencing_journal SET host_id='intruder' WHERE seq=1"
        )
        conn.commit()
        conn.close()
        verdict = s.verify_store()
        self.assertEqual(verdict["status"], "FAIL")
        self.assertIn("tampered", verdict["reason"])

    def test_blocked_acquire_never_becomes_a_journaled_grant(self):
        s = self.new_store()
        s.acquire("publication", "host-a", ttl_s=60)
        before = len(s.history("publication"))
        verdict = s.acquire("publication", "host-b", ttl_s=60)
        self.assertEqual(verdict["status"], "BLOCKED")
        self.assertEqual(len(s.history("publication")), before)

    def test_storage_lock_is_fail_closed_unavailable(self):
        s = self.new_store()
        blocker = sqlite3.connect(self.path, isolation_level=None)
        blocker.execute("PRAGMA journal_mode=WAL")
        blocker.execute("BEGIN EXCLUSIVE")
        try:
            with self.assertRaises(FencingUnavailable):
                s.acquire("publication", "host-a", ttl_s=60)
        finally:
            blocker.execute("ROLLBACK")
            blocker.close()
        self.assertEqual(s.verify_store()["status"], "PASS")

    def test_evidence_snapshot_is_witness_ready(self):
        s = self.new_store()
        s.acquire("publication", "host-a", ttl_s=60)
        evidence = s.evidence("publication")
        self.assertEqual(evidence["kind"], "multihost-fencing-evidence")
        self.assertEqual(evidence["chain_verification"]["status"], "PASS")
        self.assertGreaterEqual(len(evidence["records"]), 1)
        payload = json.dumps(evidence)
        self.assertIn("record_hash", payload)

    def test_argument_validation_is_fail_closed(self):
        s = self.new_store()
        with self.assertRaises(FencingError):
            s.acquire("", "host-a", ttl_s=10)
        with self.assertRaises(FencingError):
            s.acquire("publication", "host-a", ttl_s=0)
        with self.assertRaises(FencingError):
            s.acquire("publication", "host-a", ttl_s=10**9)


if __name__ == "__main__":
    unittest.main()
