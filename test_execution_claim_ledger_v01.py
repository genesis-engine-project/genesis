#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from execution_claim_ledger_v01 import ExecutionClaimLedger

NOW = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)
REQUEST = "a" * 64
RESULT = "b" * 64


class ExecutionClaimLedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = str(Path(self.tmp.name) / "claims.sqlite3")
        self.ledger = ExecutionClaimLedger(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def claim(self, owner="worker-a", now=NOW, lease=30, key="key-1", request=REQUEST):
        return self.ledger.claim(idempotency_key=key, execution_id="exec-1",
            request_sha256=request, owner=owner, lease_seconds=lease, now=now)

    def test_first_claim_is_atomic_and_duplicate_is_busy(self):
        first = self.claim()
        second = self.claim(owner="worker-b")
        self.assertEqual(first["status"], "CLAIMED")
        self.assertEqual(second["status"], "BUSY")
        self.assertEqual(second["fencing_token"], 1)

    def test_expired_claim_reclaimed_with_monotonic_fencing_token(self):
        first = self.claim()
        second = self.claim(owner="worker-b", now=NOW + timedelta(seconds=31))
        self.assertEqual(first["claim"].fencing_token, 1)
        self.assertEqual(second["status"], "RECLAIMED")
        self.assertEqual(second["claim"].fencing_token, 2)

    def test_stale_worker_cannot_commit_after_reclaim(self):
        self.claim()
        new = self.claim(owner="worker-b", now=NOW + timedelta(seconds=31))["claim"]
        stale = self.ledger.commit(idempotency_key="key-1", execution_id="exec-1",
            owner="worker-a", fencing_token=1, result_sha256=RESULT,
            now=NOW + timedelta(seconds=32))
        self.assertEqual(stale["reason"], "stale_or_foreign_fencing_token")
        good = self.ledger.commit(idempotency_key="key-1", execution_id="exec-1",
            owner="worker-b", fencing_token=new.fencing_token, result_sha256=RESULT,
            now=NOW + timedelta(seconds=32))
        self.assertEqual(good["status"], "COMMITTED")

    def test_commit_is_idempotent_and_conflicting_result_rejected(self):
        claim = self.claim()["claim"]
        args = dict(idempotency_key="key-1", execution_id="exec-1", owner="worker-a",
                    fencing_token=claim.fencing_token, now=NOW + timedelta(seconds=1))
        self.assertEqual(self.ledger.commit(**args, result_sha256=RESULT)["status"], "COMMITTED")
        self.assertEqual(self.ledger.commit(**args, result_sha256=RESULT)["status"], "ALREADY_COMMITTED")
        self.assertEqual(self.ledger.commit(**args, result_sha256="c" * 64)["status"], "CONFLICT")

    def test_key_cannot_be_reused_for_different_request(self):
        self.claim()
        self.assertEqual(self.claim(request="c" * 64)["status"], "CONFLICT")

    def test_claim_survives_ledger_reconstruction(self):
        self.claim()
        reopened = ExecutionClaimLedger(self.path)
        self.assertEqual(reopened.get("key-1")["status"], "CLAIMED")

    def test_expired_lease_cannot_commit(self):
        claim = self.claim()["claim"]
        result = self.ledger.commit(idempotency_key="key-1", execution_id="exec-1",
            owner="worker-a", fencing_token=claim.fencing_token,
            result_sha256=RESULT, now=NOW + timedelta(seconds=31))
        self.assertEqual(result["reason"], "claim_lease_expired")

    def test_get_closes_its_sqlite_connection(self):
        connections = []
        original_connect = self.ledger._connect

        def tracked_connect():
            connection = original_connect()
            connections.append(connection)
            return connection

        self.ledger._connect = tracked_connect
        self.assertIsNone(self.ledger.get("missing"))
        self.assertEqual(len(connections), 1)
        with self.assertRaises(sqlite3.ProgrammingError):
            connections[0].execute("SELECT 1")

    def test_concurrent_claims_have_exactly_one_winner(self):
        barrier = threading.Barrier(8)
        results = []
        lock = threading.Lock()
        def run(index):
            barrier.wait()
            result = self.claim(owner=f"worker-{index}")
            with lock:
                results.append(result["status"])
        threads = [threading.Thread(target=run, args=(i,)) for i in range(8)]
        for thread in threads: thread.start()
        for thread in threads: thread.join()
        self.assertEqual(results.count("CLAIMED"), 1)
        self.assertEqual(results.count("BUSY"), 7)


if __name__ == "__main__":
    unittest.main()
