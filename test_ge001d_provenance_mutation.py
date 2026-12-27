#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GE-001d red-team probes for Discovery provenance.

Expected failures are intentional: they expose missing guarantees without
turning an observed weakness into a passing security assertion. Remove
expectedFailure only after the production contract rejects the mutation.
"""
import copy
import unittest

import creative_discovery_v10 as cd
from genesis_contracts_v01 import validate_intent
from provenance_envelope_v01 import domain_hash
from test_creative_discovery_v10 import _base_request


class DiscoveryProvenanceMutationTests(unittest.TestCase):
    def setUp(self):
        self.request = _base_request()
        self.report = cd.run_discovery(copy.deepcopy(self.request))
        self.assertEqual(self.report["status"], "SELECTED")
        self.intent = {
            "schema": "genesis.intent",
            "schema_version": "0.1.0",
            "intent_id": self.report["intent_spec"]["intent_id"],
            "objective": self.report["intent_spec"]["objective"],
            "required_outputs": list(self.report["intent_spec"]["required_outputs"]),
            "constraints": {},
            "acceptance_criteria": {},
            "preferences": dict(self.report["intent_spec"]["preferences"]),
        }

    def test_request_digest_is_bound_into_intent_spec(self):
        """Discovery's request digest must survive the adapter into Intent."""
        self.assertEqual(
            self.intent["preferences"].get("discovery_request_sha256"),
            self.report["provenance"]["request_sha256"],
        )

    def test_selected_hypothesis_digest_is_bound_into_intent_spec(self):
        """The selected candidate content must be addressable, not ID-only."""
        selected_id = self.report["selection"]["hypothesis_id"]
        candidate = next(
            item for item in self.report["candidates"]
            if item["hypothesis_id"] == selected_id
        )
        self.assertEqual(
            self.intent["preferences"].get("hypothesis_sha256"),
            domain_hash("GENESIS:DISCOVERY:HYPOTHESIS:v1", candidate),
        )

    @unittest.expectedFailure
    def test_forged_discovery_identity_is_rejected_by_canonical_contract(self):
        """A syntactically valid Intent must not bless forged provenance IDs."""
        forged = copy.deepcopy(self.intent)
        forged["preferences"]["discovery_id"] = "DISC-FORGED"
        forged["preferences"]["hypothesis_id"] = "H-FORGED"
        with self.assertRaises(ValueError):
            validate_intent(forged)


if __name__ == "__main__":
    unittest.main()
