#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest

from human_token_delegation_v01 import resolve_human_token


class HumanTokenDelegationTests(unittest.TestCase):
    def setUp(self):
        self.intent = {"intent_id": "intent-1"}
        self.resolution = {
            "decree": {}, "decree_policy": {},
            "decree_signature_verifier": lambda _: True,
            "authority_decision": {}, "authority_policy": {},
            "authority_signature_verifier": lambda _: True,
        }

    def test_valid_resolution_returns_scoped_inputs_without_token_derived_identifier(self):
        seen = []
        result = resolve_human_token(
            "secret-token", self.intent,
            resolver=lambda token, intent: (seen.append((token, intent)) or self.resolution),
        )
        self.assertEqual(result["status"], "PASS")
        self.assertNotIn("secret-token", str(result))
        self.assertNotIn("fingerprint", str(result))
        self.assertEqual(seen[0][0], "secret-token")

    def test_missing_token_or_resolver_never_passes(self):
        self.assertEqual(resolve_human_token(None, self.intent, resolver=lambda *_: self.resolution)["status"], "ABSENT")
        self.assertEqual(resolve_human_token("secret", self.intent, resolver=None)["status"], "UNAVAILABLE")

    def test_incomplete_or_untrusted_resolution_never_passes(self):
        incomplete = resolve_human_token("secret", self.intent, resolver=lambda *_: {"decree": {}})
        self.assertEqual(incomplete["status"], "BLOCKED")
        no_verifier = dict(self.resolution, authority_signature_verifier=None)
        result = resolve_human_token("secret", self.intent, resolver=lambda *_: no_verifier)
        self.assertEqual(result["status"], "UNAVAILABLE")

    def test_resolver_exception_does_not_expose_token(self):
        result = resolve_human_token("secret-token", self.intent, resolver=lambda *_: (_ for _ in ()).throw(RuntimeError("offline")))
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertNotIn("secret-token", str(result))
        self.assertNotIn("fingerprint", str(result))


if __name__ == "__main__":
    unittest.main()
