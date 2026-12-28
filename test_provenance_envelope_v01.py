#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthetic contract tests for GE-001d.2; HMAC key is test-only."""
import copy
import hashlib
import hmac
import unittest

import creative_discovery_v10 as cd
from provenance_envelope_v01 import build_envelope, domain_hash, validate_envelope
from test_creative_discovery_v10 import _base_request

_TEST_KEY = b"GE-001d.2 synthetic test key; not a production trust root"


def _sign(digest):
    return {"algorithm": "HMAC-SHA256-TEST-ONLY", "key_id": "fixture-key",
            "value": hmac.new(_TEST_KEY, digest.encode("ascii"), hashlib.sha256).hexdigest()}


def _verify(digest, signature):
    if signature.get("algorithm") != "HMAC-SHA256-TEST-ONLY" or signature.get("key_id") != "fixture-key":
        return False
    expected = _sign(digest)["value"]
    return hmac.compare_digest(expected, signature.get("value", ""))


class ProvenanceEnvelopeContractTests(unittest.TestCase):
    def setUp(self):
        self.request = _base_request()
        self.report = cd.run_discovery(copy.deepcopy(self.request))
        self.assertEqual(self.report["status"], "SELECTED")
        self.selected = next(
            item for item in self.report["candidates"]
            if item["hypothesis_id"] == self.report["selection"]["hypothesis_id"]
        )
        p = self.report["intent_spec"]
        self.intent = {
            "schema": "genesis.intent", "schema_version": "0.1.0",
            "intent_id": p["intent_id"], "objective": p["objective"],
            "required_outputs": list(p["required_outputs"]),
            "constraints": {}, "acceptance_criteria": {},
            "preferences": dict(p["preferences"]),
        }
        self.envelope = build_envelope(
            self.request, self.report, self.selected, self.intent,
            run_id="run-fixture-001", signer=_sign,
        )

    def test_domain_separation_changes_digest(self):
        self.assertNotEqual(
            domain_hash("GENESIS:DISCOVERY:REQUEST:v1", self.request),
            domain_hash("GENESIS:DISCOVERY:REPORT:v1", self.request),
        )

    def test_valid_envelope_passes_with_explicit_test_verifier(self):
        result = validate_envelope(
            self.envelope, self.request, self.report, self.selected, self.intent,
            expected_run_id="run-fixture-001", signature_verifier=_verify,
        )
        self.assertEqual(result["status"], "PASS", result)

    def test_request_mutation_is_rejected(self):
        changed = copy.deepcopy(self.request)
        changed["intent"]["objective"] += " mutated"
        result = validate_envelope(
            self.envelope, changed, self.report, self.selected, self.intent,
            expected_run_id="run-fixture-001", signature_verifier=_verify,
        )
        self.assertEqual(result["status"], "BLOCKED")

    def test_report_request_digest_mismatch_is_rejected(self):
        changed = copy.deepcopy(self.report)
        changed["provenance"]["request_sha256"] = "0" * 64
        result = validate_envelope(
            self.envelope, self.request, changed, self.selected, self.intent,
            expected_run_id="run-fixture-001", signature_verifier=_verify,
        )
        self.assertEqual(result["status"], "BLOCKED")

    def test_hypothesis_substitution_is_rejected(self):
        changed = copy.deepcopy(self.selected)
        changed["pitch"] += " substituted"
        result = validate_envelope(
            self.envelope, self.request, self.report, changed, self.intent,
            expected_run_id="run-fixture-001", signature_verifier=_verify,
        )
        self.assertEqual(result["status"], "BLOCKED")

    def test_intent_mutation_is_rejected(self):
        changed = copy.deepcopy(self.intent)
        changed["objective"] += " mutated"
        result = validate_envelope(
            self.envelope, self.request, self.report, self.selected, changed,
            expected_run_id="run-fixture-001", signature_verifier=_verify,
        )
        self.assertEqual(result["status"], "BLOCKED")

    def test_replay_under_another_run_id_is_rejected(self):
        result = validate_envelope(
            self.envelope, self.request, self.report, self.selected, self.intent,
            expected_run_id="run-fixture-002", signature_verifier=_verify,
        )
        self.assertEqual(result["status"], "BLOCKED")

    def test_recomputed_unkeyed_hashes_do_not_forge_trust(self):
        changed_request = copy.deepcopy(self.request)
        changed_request["intent"]["objective"] += " rewritten"
        changed_report = copy.deepcopy(self.report)
        request_digest = domain_hash("GENESIS:DISCOVERY:REQUEST:v1", changed_request)
        changed_report["provenance"]["request_sha256"] = request_digest
        changed_intent = copy.deepcopy(self.intent)
        changed_intent["preferences"]["discovery_request_sha256"] = request_digest
        changed_envelope = copy.deepcopy(self.envelope)
        changed_envelope["discovery"]["request_sha256"] = request_digest
        changed_envelope["discovery"]["report_sha256"] = domain_hash(
            "GENESIS:DISCOVERY:REPORT:v1", changed_report
        )
        changed_envelope["intent"]["intent_sha256"] = domain_hash(
            "GENESIS:INTENT:v1", changed_intent
        )
        body = {k: v for k, v in changed_envelope.items()
                if k not in {"envelope_sha256", "signature"}}
        changed_envelope["envelope_sha256"] = domain_hash(
            "GENESIS:PROVENANCE:ENVELOPE:v1", body
        )
        # The attacker recomputes every public digest and keeps all object
        # relationships internally consistent, but cannot forge the old
        # trust-anchor signature over the rewritten envelope.
        result = validate_envelope(
            changed_envelope, changed_request, changed_report, self.selected, changed_intent,
            expected_run_id="run-fixture-001", signature_verifier=_verify,
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("trust anchor verification failed", result["reason"])

    def test_signature_tampering_is_rejected(self):
        changed = copy.deepcopy(self.envelope)
        changed["signature"]["value"] = "0" * 64
        result = validate_envelope(
            changed, self.request, self.report, self.selected, self.intent,
            expected_run_id="run-fixture-001", signature_verifier=_verify,
        )
        self.assertEqual(result["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
