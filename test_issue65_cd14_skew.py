"""CD-14 (issue #65): lease checks tolerate a declared clock skew.

Criteria: accountability/criteria/cd14-lease-clock.json (declared first).
"""
import math
import tempfile
import unittest
from unittest import mock

import distributed_v09 as d

PLAN = {"status": "READY", "nodes": [{"process_id": "t1", "capability": "c",
        "requires": [], "produces": ["out"], "acceptance": {}}]}


class SkewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.now = 1000.0
        patcher = mock.patch.object(d, "time", lambda: self.now)
        patcher.start()
        self.addCleanup(patcher.stop)

    def claimed(self, tolerance):
        store = d.DistributedStore(self.tmp.name, clock_skew_tolerance=tolerance)
        store.enqueue_plan(PLAN)
        task = store.claim("w", ttl_seconds=10)
        return store, task

    def test_live_inside_tolerance(self):
        store, task = self.claimed(5)
        self.now = 1014.0
        self.assertEqual(store.run_state()["stale_running"], [])
        self.assertTrue(store.heartbeat(task["task_id"], "w", 10, claim_token=task["claim_token"]))
        self.now = 1028.0
        self.assertTrue(store.complete(task["task_id"], "w", {"out": 1}, claim_token=task["claim_token"]))

    def test_stale_beyond_tolerance(self):
        store, task = self.claimed(5)
        self.now = 1015.5
        self.assertEqual(store.run_state()["stale_running"], [task["task_id"]])
        self.assertFalse(store.complete(task["task_id"], "w", {"out": 1}, claim_token=task["claim_token"]))

    def test_failover_sees_expiry_plus_tolerance(self):
        store, task = self.claimed(5)
        verdict = {"decision": "NO_RETRY", "status": "BLOCKED", "reason": "x"}
        with mock.patch.object(d, "evaluate_failover", return_value=verdict) as spy:
            store.authorize_failover(task["task_id"], None, policy={}, evidence_verifier=None)
        self.assertEqual(spy.call_args.args[0]["lease_expires_at"], "1970-01-01T00:16:55Z")

    def test_abandon_inside_tolerance(self):
        store, task = self.claimed(5)
        self.now = 1014.0
        self.assertTrue(store.abandon(task["task_id"], "w", "r", claim_token=task["claim_token"]))

    def test_invalid_tolerance(self):
        for bad in (-1, True, math.nan, math.inf, "5"):
            with self.assertRaises(ValueError):
                d.DistributedStore(self.tmp.name, clock_skew_tolerance=bad)


if __name__ == "__main__":
    unittest.main()
