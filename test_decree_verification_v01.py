#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from datetime import datetime, timezone

from decree_verification_v01 import validate_decree, verify_decree

NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
DECREE = {
    "schema": "genesis.decree", "schema_version": "0.1.0",
    "decree_id": "decree-1", "intent_id": "intent-1",
    "action": "execute", "decision": "ALLOW", "issuer_id": "policy-engine",
    "policy_version": "policy-v1",
    "scope": ["intent:intent-1", "action:execute", "artifact:film-1"],
    "issued_at": "2026-12-22T11:00:00Z", "expires_at": "2026-12-22T13:00:00Z",
    "signature": {"algorithm": "ed25519", "key_id": "key-1", "value": "signed"},
}
POLICY = {"version": "policy-v1", "issuers": {"policy-engine": {"actions": ["execute"]}}}


class DecreeVerificationTests(unittest.TestCase):
    def test_valid_decree_passes_only_with_external_verifier(self):
        result = verify_decree(DECREE, intent_id="intent-1", action="execute",
            required_scope=["artifact:film-1"], policy=POLICY,
            signature_verifier=lambda _: True, now=NOW)
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["signature_verified"])

    def test_missing_decree_and_verifier_fail_closed(self):
        self.assertEqual(verify_decree(None, intent_id="intent-1", action="execute",
            policy=POLICY, signature_verifier=lambda _: True, now=NOW)["status"], "ABSENT")
        self.assertEqual(verify_decree(DECREE, intent_id="intent-1", action="execute",
            policy=POLICY, signature_verifier=None, now=NOW)["status"], "UNAVAILABLE")

    def test_intent_action_and_scope_are_exact(self):
        kwargs = {"policy": POLICY, "signature_verifier": lambda _: True, "now": NOW}
        self.assertEqual(verify_decree(DECREE, intent_id="other", action="execute", **kwargs)["status"], "BLOCKED")
        self.assertEqual(verify_decree(DECREE, intent_id="intent-1", action="publish", **kwargs)["status"], "BLOCKED")
        self.assertEqual(verify_decree(DECREE, intent_id="intent-1", action="execute",
            required_scope=["artifact:other"], **kwargs)["status"], "BLOCKED")

    def test_deny_pending_expired_and_policy_mismatch_never_pass(self):
        kwargs = {"intent_id": "intent-1", "action": "execute", "policy": POLICY,
                  "signature_verifier": lambda _: True, "now": NOW}
        self.assertEqual(verify_decree(dict(DECREE, decision="DENY"), **kwargs)["status"], "BLOCKED")
        self.assertEqual(verify_decree(dict(DECREE, decision="PENDING"), **kwargs)["status"], "BLOCKED")
        self.assertEqual(verify_decree(dict(DECREE, expires_at="2026-12-22T11:59:59Z"), **kwargs)["status"], "BLOCKED")
        self.assertEqual(verify_decree(dict(DECREE, policy_version="policy-v2"), **kwargs)["status"], "BLOCKED")

    def test_invalid_signature_and_verifier_error_are_not_approval(self):
        kwargs = {"intent_id": "intent-1", "action": "execute", "policy": POLICY, "now": NOW}
        self.assertEqual(verify_decree(DECREE, signature_verifier=lambda _: False, **kwargs)["status"], "FAIL")
        def broken(_):
            raise RuntimeError("offline")
        self.assertEqual(verify_decree(DECREE, signature_verifier=broken, **kwargs)["status"], "UNKNOWN")

    def test_shape_validation_rejects_duplicate_scope(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            validate_decree(dict(DECREE, scope=["intent:intent-1", "intent:intent-1"]))


if __name__ == "__main__":
    unittest.main()
