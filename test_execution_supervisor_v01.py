#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from datetime import datetime, timezone

from execution_supervisor_v01 import evaluate_failover

NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
INVOCATION = {
    "execution_id": "exec-1", "worker_id": "worker-1", "attempt": 1,
    "lease_expires_at": "2026-12-22T11:59:00Z",
}
OBSERVATION = {
    "execution_id": "exec-1", "worker_id": "worker-1", "attempt": 1,
    "outcome": "NOT_EXECUTED", "observer_id": "independent-witness",
    "observed_at": "2026-12-22T12:00:00Z", "evidence_sha256": "a" * 64,
}
POLICY = {"allow_retry": True, "max_attempts": 3}


class ExecutionSupervisorTests(unittest.TestCase):
    def evaluate(self, invocation=INVOCATION, observation=OBSERVATION, **kwargs):
        return evaluate_failover(invocation, observation, policy=kwargs.get("policy", POLICY),
            evidence_verifier=kwargs.get("evidence_verifier", lambda _: True), now=kwargs.get("now", NOW))

    def test_retry_requires_expired_lease_and_independent_not_executed_proof(self):
        result = self.evaluate()
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["decision"], "RETRY_ALLOWED")
        self.assertEqual(result["next_attempt"], 2)

    def test_live_lease_waits_and_missing_or_unknown_outcome_never_retries(self):
        live = dict(INVOCATION, lease_expires_at="2026-12-22T12:01:00Z")
        self.assertEqual(self.evaluate(invocation=live)["decision"], "WAIT")
        self.assertEqual(self.evaluate(observation=None)["status"], "UNKNOWN")
        unknown = dict(OBSERVATION, outcome="UNKNOWN")
        self.assertEqual(self.evaluate(observation=unknown)["decision"], "NO_RETRY")

    def test_executed_attempt_and_self_observation_never_retry(self):
        executed = dict(OBSERVATION, outcome="EXECUTED")
        self.assertEqual(self.evaluate(observation=executed)["decision"], "NO_RETRY")
        self.assertEqual(self.evaluate(observation=dict(OBSERVATION, observer_id="worker-1"))["status"], "FAIL")

    def test_evidence_must_bind_exact_attempt_and_worker(self):
        self.assertEqual(self.evaluate(observation=dict(OBSERVATION, attempt=2))["status"], "FAIL")
        self.assertEqual(self.evaluate(observation=dict(OBSERVATION, execution_id="other"))["status"], "FAIL")
        self.assertEqual(self.evaluate(observation=dict(OBSERVATION, worker_id="other"))["status"], "FAIL")

    def test_observation_must_follow_lease_expiry_and_not_be_future_dated(self):
        early = dict(OBSERVATION, observed_at="2026-12-22T11:58:00Z")
        future = dict(OBSERVATION, observed_at="2026-12-22T12:01:00Z")
        self.assertEqual(self.evaluate(observation=early)["status"], "FAIL")
        self.assertEqual(self.evaluate(observation=future)["status"], "FAIL")

    def test_missing_or_invalid_verifier_and_policy_fail_closed(self):
        self.assertEqual(self.evaluate(evidence_verifier=None)["status"], "UNAVAILABLE")
        self.assertEqual(self.evaluate(evidence_verifier=lambda _: False)["status"], "FAIL")
        self.assertEqual(self.evaluate(policy=None)["status"], "BLOCKED")

    def test_verifier_cannot_mutate_not_executed_observation(self):
        def mutating_verifier(record):
            record["outcome"] = "EXECUTED"
            record["nested"] = {"forged": True}
            return True
        result = self.evaluate(evidence_verifier=mutating_verifier)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "evidence_verifier_mutated_observation")

    def test_verifier_receives_detached_observation(self):
        original = dict(OBSERVATION, nested={"value": 1})
        def mutating_verifier(record):
            record["nested"]["value"] = 2
            return True
        result = self.evaluate(observation=original, evidence_verifier=mutating_verifier)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(original["nested"]["value"], 1)

    def test_max_attempts_blocks_retry(self):
        self.assertEqual(self.evaluate(invocation=dict(INVOCATION, attempt=3))["decision"], "NO_RETRY")

    def test_verifier_error_is_unknown_not_approval(self):
        def broken(_):
            raise RuntimeError("unavailable")
        self.assertEqual(self.evaluate(evidence_verifier=broken)["status"], "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
