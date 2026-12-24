#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from datetime import datetime, timedelta, timezone

from verification_lease_v01 import check_lease, issue_lease, require_live_lease


NOW = datetime(2026, 12, 24, 20, 0, 0, tzinfo=timezone.utc)


def _lease(**overrides):
    base = issue_lease(
        subject_kind="capability",
        subject_id="cap:render-v1",
        independent_verdict="PASS",
        independent_run_id="run-1",
        independent_sha256="a" * 64,
        issued_at=(NOW - timedelta(minutes=5)).isoformat(),
        expires_at=(NOW + timedelta(hours=1)).isoformat(),
    )
    base.update(overrides)
    return base


class VerificationLeaseTests(unittest.TestCase):
    def test_live_pass(self):
        r = check_lease(_lease(), now=NOW, expected_subject_id="cap:render-v1")
        self.assertEqual(r["status"], "PASS")
        self.assertTrue(r["live"])

    def test_absent_blocks(self):
        r = require_live_lease(None)
        self.assertEqual(r["status"], "BLOCKED")
        self.assertIn("lease_absent", r["reason"])

    def test_stale_expired(self):
        lease = _lease(expires_at=(NOW - timedelta(seconds=1)).isoformat())
        r = check_lease(lease, now=NOW)
        self.assertEqual(r["status"], "STALE")
        self.assertFalse(r["live"])

    def test_non_pass_verdict_blocks(self):
        lease = _lease(independent_verdict="PARTIAL")
        r = require_live_lease(lease, now=NOW)
        self.assertEqual(r["status"], "BLOCKED")
        self.assertIn("independent_verdict_not_pass", r["reason"])

    def test_subject_mismatch(self):
        r = check_lease(_lease(), now=NOW, expected_subject_id="cap:other")
        self.assertEqual(r["status"], "BLOCKED")

    def test_max_age(self):
        lease = _lease(issued_at=(NOW - timedelta(hours=2)).isoformat())
        r = check_lease(lease, now=NOW, max_age_seconds=3600)
        self.assertEqual(r["status"], "STALE")
        self.assertEqual(r["reason"], "lease_max_age_exceeded")


if __name__ == "__main__":
    unittest.main()
