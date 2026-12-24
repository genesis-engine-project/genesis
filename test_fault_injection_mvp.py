#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fault-injection MVP drills (FI-01, FI-02, FI-03) against DistributedStore.

Binding: docs/assurance/FAULT_INJECTION_PLAN_v1.md and ROADMAP STREAM-D.
Does not authorize production release or unfreeze.
"""
from __future__ import annotations

import tempfile
import threading
import time
import unittest

from distributed_v09 import DistributedStore
from planner_v06 import ProcessSpec
from test_distributed_v09 import plan_for


class FaultInjectionMVPTests(unittest.TestCase):
    def test_FI01_stale_token_and_forged_owner_cannot_complete(self):
        """Kill -9 analogue: abandoned claim; stale/forged complete fails closed."""
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "solo",
            ))
            task = store.claim("worker-a", ttl_seconds=60)
            self.assertIsNotNone(task)
            token = task["claim_token"]
            self.assertFalse(store.complete(
                "solo", "worker-a", {"x1": {"kind": "after-crash"}},
                claim_token="dead-token",
            ))
            self.assertFalse(store.complete(
                "solo", "forged-owner", {"x1": {"kind": "forged"}},
                claim_token=token,
            ))
            self.assertTrue(store.complete(
                "solo", "worker-a", {"x1": {"kind": "valid"}},
                claim_token=token,
            ))

    def test_FI02_duplicate_concurrent_claim_single_winner(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "solo",
            ))
            winners: list[str] = []
            barrier = threading.Barrier(8)
            stores = [DistributedStore(tmp) for _ in range(8)]

            def contender(i: int) -> None:
                barrier.wait()
                t = stores[i].claim(f"w{i}", ttl_seconds=30)
                if t is not None:
                    winners.append(t["task_id"])

            threads = [threading.Thread(target=contender, args=(i,)) for i in range(8)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            self.assertEqual(len(winners), 1)

    def test_FI03_expired_lease_complete_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "solo",
            ))
            task = store.claim("worker-a", ttl_seconds=0.2)
            self.assertIsNotNone(task)
            time.sleep(0.4)
            self.assertFalse(store.complete(
                "solo", "worker-a", {"x1": {"kind": "late"}},
                claim_token=task["claim_token"],
            ))


if __name__ == "__main__":
    unittest.main()
