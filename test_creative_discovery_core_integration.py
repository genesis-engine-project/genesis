#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthetic, non-production integration proof: Creative Discovery -> GENESIS CORE v0.9."""
import tempfile
import unittest
from pathlib import Path

import creative_discovery_v10 as cd
from genesis_core_v09 import execute_genesis
from genesis_contracts_v01 import sha256_value
from planner_v06 import ProcessCatalog, ProcessSpec
from runtime_v06 import WorkerRegistry
from test_creative_discovery_v10 import _base_request
from test_genesis_core_v09 import (
    NOW, DECREE, DECREE_POLICY, AUTHORITY, AUTHORITY_POLICY,
    checkpoint_adapter_fixture,
)


class CreativeDiscoveryCoreIntegrationTests(unittest.TestCase):
    def test_selected_hypothesis_reaches_authority_gated_core_and_witness(self):
        report = cd.run_discovery(_base_request())
        self.assertEqual(report["status"], "SELECTED")
        discovered = report["intent_spec"]
        hypothesis_id = report["selection"]["hypothesis_id"]
        self.assertEqual(discovered["preferences"]["hypothesis_id"], hypothesis_id)

        # Explicit adapter from the v0.8 IntentSpec payload to the canonical
        # v0.9 Intent contract. Discovery provenance remains in preferences.
        intent = {
            "schema": "genesis.intent",
            "schema_version": "0.1.0",
            "intent_id": discovered["intent_id"],
            "objective": discovered["objective"],
            "required_outputs": list(discovered["required_outputs"]),
            "constraints": {},
            "acceptance_criteria": {},
            "preferences": dict(discovered["preferences"]),
        }
        intent_id = intent["intent_id"]
        decree = dict(DECREE)
        decree.update({
            "decree_id": "decree-" + intent_id,
            "intent_id": intent_id,
            "scope": [
                "intent:" + intent_id, "action:execute", "action:release",
                "artifact:story_reel_plan",
            ],
        })
        authority = dict(AUTHORITY)
        authority.update({
            "decision_id": "authority-" + intent_id,
            "intent_id": intent_id,
            "scope": ["execute", "release", "intent:" + intent_id],
        })

        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec(
                "compile-story-plan", (), ("story_reel_plan",), "synthetic-compiler"
            ),
            reason="synthetic Discovery-to-Core integration fixture",
        )
        workers = WorkerRegistry()
        workers.register(
            "synthetic-compiler",
            lambda _: {
                "story_reel_plan": {
                    "discovery_id": discovered["preferences"]["discovery_id"],
                    "hypothesis_id": hypothesis_id,
                    "objective": discovered["objective"],
                }
            },
            version="synthetic-compiler-1",
        )
        writer, verifier = checkpoint_adapter_fixture()
        with tempfile.TemporaryDirectory() as tmp:
            result = execute_genesis(
                intent, catalog, workers,
                decree=decree, decree_policy=DECREE_POLICY,
                decree_signature_verifier=lambda record: record["signature"]["value"] == "signed",
                authority_decision=authority, authority_policy=AUTHORITY_POLICY,
                authority_signature_verifier=lambda record: record["signature"]["value"] == "signed",
                journal_path=Path(tmp) / "events.jsonl",
                artifact_store_path=Path(tmp) / "artifacts",
                checkpoint_writer=writer, checkpoint_verifier=verifier,
                now=NOW,
            )
            self.assertEqual(result["status"], "PASS", result.get("reason"))
            self.assertEqual(result["run"]["status"], "ACCEPTED")
            self.assertEqual(result["decree"]["status"], "PASS")
            self.assertEqual(result["authority"]["status"], "PASS")
            self.assertEqual(result["witness"]["status"], "PASS")
            self.assertEqual(result["manifest"]["intent_id"], intent_id)
            self.assertEqual(result["release"]["decision"], "RELEASE")
            self.assertEqual(len(result["evidence"]), 1)

            # GE-001c: prove semantic identity and exact artifact/evidence binding.
            started = result["events"][0]
            self.assertEqual(started["kind"], "RUN_STARTED")
            self.assertEqual(started["payload"]["intent_id"], intent_id)
            self.assertEqual(started["payload"]["intent_sha256"], sha256_value(intent))
            self.assertEqual(
                started["payload"]["required_outputs"], intent["required_outputs"]
            )
            artifact_ref = result["manifest"]["artifact_refs"][0]
            evidence = result["evidence"][0]
            self.assertEqual(evidence["artifact_id"], artifact_ref["artifact_id"])
            self.assertEqual(evidence["subject_sha256"], artifact_ref["sha256"])
            self.assertEqual(
                evidence["claim_id"],
                "artifact-integrity:" + artifact_ref["artifact_id"],
            )
            self.assertEqual(evidence["status"], "PASS")
            self.assertNotEqual(evidence["producer_id"], evidence["verifier_id"])
            self.assertEqual(
                result["events"][0]["payload"]["intent_sha256"],
                sha256_value(intent),
            )
            bundle = Path(result["evidence_bundle_path"])
            self.assertTrue((bundle / "run_manifest.json").is_file())
            self.assertTrue((bundle / "witness.json").is_file())
            self.assertTrue((bundle / "checkpoint.json").is_file())

        self.assertEqual(
            result["manifest"]["intent_id"], discovered["intent_id"]
        )
        self.assertEqual(
            result["events"][0]["payload"]["intent_id"], discovered["intent_id"]
        )

    def test_invalid_authority_blocks_before_worker_side_effect(self):
        report = cd.run_discovery(_base_request())
        discovered = report["intent_spec"]
        intent_id = discovered["intent_id"]
        intent = {
            "schema": "genesis.intent",
            "schema_version": "0.1.0",
            "intent_id": intent_id,
            "objective": discovered["objective"],
            "required_outputs": list(discovered["required_outputs"]),
            "constraints": {},
            "acceptance_criteria": {},
            "preferences": dict(discovered["preferences"]),
        }
        decree = dict(DECREE)
        decree.update({
            "decree_id": "decree-" + intent_id,
            "intent_id": intent_id,
            "scope": ["intent:" + intent_id, "action:execute", "action:release",
                      "artifact:story_reel_plan"],
        })
        authority = dict(AUTHORITY)
        authority.update({
            "decision_id": "authority-" + intent_id,
            "intent_id": intent_id,
            "scope": ["execute", "release", "intent:" + intent_id],
        })
        authority["signature"] = dict(authority["signature"])
        authority["signature"]["value"] = "invalid"
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("compile-story-plan", (), ("story_reel_plan",), "guarded-worker"),
            reason="negative authority integration fixture",
        )
        worker_calls = []
        workers = WorkerRegistry()
        workers.register(
            "guarded-worker",
            lambda _: worker_calls.append("executed") or {"story_reel_plan": {"ok": True}},
            version="guarded-worker-1",
        )
        writer, verifier = checkpoint_adapter_fixture()
        with tempfile.TemporaryDirectory() as tmp:
            result = execute_genesis(
                intent, catalog, workers,
                decree=decree, decree_policy=DECREE_POLICY,
                decree_signature_verifier=lambda record: record["signature"]["value"] == "signed",
                authority_decision=authority, authority_policy=AUTHORITY_POLICY,
                authority_signature_verifier=lambda record: record["signature"]["value"] == "signed",
                journal_path=Path(tmp) / "blocked-events.jsonl",
                artifact_store_path=Path(tmp) / "blocked-artifacts",
                checkpoint_writer=writer, checkpoint_verifier=verifier, now=NOW,
            )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["authority"]["status"], "FAIL")
        self.assertEqual(worker_calls, [])
        self.assertEqual(result["release"]["decision"], "HOLD")

    def test_blocked_discovery_cannot_enter_core(self):
        report = cd.run_discovery({})
        self.assertEqual(report["status"], "BLOCKED")
        self.assertNotIn("intent_spec", report)


if __name__ == "__main__":
    unittest.main()
