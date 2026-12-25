#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integration tests for the GENESIS CORE v0.9 execution boundary."""
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from genesis_core_v09 import HashChainedJournal, execute_genesis, _JournaledExecutionEngine
from genesis_contracts_v01 import sha256_value
from independent_witness_v01 import verify_event_chain, verify_final_release
from planner_v06 import ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, WorkerRegistry


NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
INTENT = {
    "schema": "genesis.intent", "schema_version": "0.1.0",
    "intent_id": "intent-core-001",
    "objective": "Create one content-addressed result",
    "required_outputs": ["master"],
    "constraints": {},
    "acceptance_criteria": {},
    "preferences": {},
}
DECREE = {
    "schema": "genesis.decree", "schema_version": "0.1.0",
    "decree_id": "decree-core-001", "intent_id": "intent-core-001",
    "action": "execute", "decision": "ALLOW", "issuer_id": "policy-engine",
    "policy_version": "policy-v1",
    "scope": ["intent:intent-core-001", "action:execute", "action:release", "artifact:master"],
    "issued_at": "2026-12-22T11:00:00Z", "expires_at": "2026-12-22T13:00:00Z",
    "signature": {"algorithm": "test-only", "key_id": "key-1", "value": "signed"},
}
DECREE_POLICY = {
    "version": "policy-v1",
    "issuers": {"policy-engine": {"actions": ["execute"]}},
}
AUTHORITY = {
    "schema": "genesis.authority-decision", "schema_version": "0.1.0",
    "decision_id": "authority-core-001", "intent_id": "intent-core-001",
    "authority": {"principal_id": "owner-1", "role": "owner"},
    "decision": "APPROVED",
    "scope": ["execute", "release", "intent:intent-core-001"],
    "issued_at": "2026-12-22T11:00:00Z", "expires_at": "2026-12-22T13:00:00Z",
    "signature": {"algorithm": "test-only", "key_id": "key-1", "value": "signed"},
}
AUTHORITY_POLICY = {
    "version": "authority-v1",
    "principals": {"owner-1": {"roles": ["owner"], "actions": ["execute", "release"]}},
}


def checkpoint_adapter_fixture():
    def write(payload):
        return {"stored_payload": dict(payload), "test_receipt": "fixture-only"}

    def verify(receipt, payload):
        return (
            isinstance(receipt, dict)
            and receipt.get("stored_payload") == dict(payload)
            and receipt.get("test_receipt") == "fixture-only"
        )
    return write, verify


class ArtifactRegistrationFailClosedTests(unittest.TestCase):
    """CD-13 / issue #65: unknown worker output IDs must not vanish silently."""

    def test_unknown_output_artifact_changes_worker_verdict_to_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _JournaledExecutionEngine(
                ProcessCatalog(), WorkerRegistry(), ArtifactRegistry(),
                Path(tmp) / "events.jsonl",
                intent_id="intent-cd13", decree_status="PASS",
                authority_status="PASS", intent_sha256="0" * 64,
            )
            engine._event("run-cd13", "RUN_STARTED", goal_id="goal-cd13")
            engine._event(
                "run-cd13", "TASK_ACCEPTED",
                task_id="worker-cd13", attempts=1,
                outputs={"master": "artifact-id-that-was-never-registered"},
            )
            events = engine.canonical_journal.events
            worker = next(
                event for event in events
                if event["kind"] == "WORKER_STATUS_CHANGED"
            )
            self.assertEqual(worker["payload"]["status"], "FAIL")
            self.assertEqual(
                worker["payload"]["phase"], "ARTIFACT_REGISTRATION_REJECTED"
            )
            self.assertIn("unknown artifact", worker["payload"]["error"])
            self.assertFalse(any(
                event["kind"] == "ARTIFACT_REGISTERED" for event in events
            ))


class GenesisCoreV09Tests(unittest.TestCase):
    def system(self, *, worker_status="ok"):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render-master", (), ("master",), "render"),
            reason="integration fixture",
        )
        workers = WorkerRegistry()
        def render(_):
            if worker_status != "ok":
                raise RuntimeError("fixture worker failure")
            return {"master": {"kind": "test-artifact", "payload": "GENESIS"}}
        workers.register("render", render, version="fixture-render-1")
        return catalog, workers

    def execute(self, root, *, worker_status="ok", checkpoint=True,
                decree=DECREE, authority=AUTHORITY, intent=INTENT,
                semantic_assessor=None):
        catalog, workers = self.system(worker_status=worker_status)
        writer, verifier = checkpoint_adapter_fixture() if checkpoint else (None, None)
        return execute_genesis(
            intent, catalog, workers,
            decree=decree, decree_policy=DECREE_POLICY,
            decree_signature_verifier=lambda record: record["signature"]["value"] == "signed",
            authority_decision=authority, authority_policy=AUTHORITY_POLICY,
            authority_signature_verifier=lambda record: record["signature"]["value"] == "signed",
            journal_path=Path(root) / "events.jsonl",
            artifact_store_path=Path(root) / "artifacts",
            checkpoint_writer=writer, checkpoint_verifier=verifier,
            semantic_assessor=semantic_assessor,
            now=NOW,
        )

    def test_one_intent_reaches_independently_witnessed_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.execute(tmp)
            # The bundle lives under the temporary run directory, so inspect it
            # before TemporaryDirectory cleans it up.
            bundle = Path(result["evidence_bundle_path"])
            self.assertTrue((bundle / "evidence_bundle.json").is_file())
            self.assertTrue((bundle / "run_manifest.json").is_file())
            self.assertTrue((bundle / "release.json").is_file())
            self.assertTrue((bundle / "state.json").is_file())
            self.assertTrue((bundle / "checkpoint.json").is_file())
            self.assertEqual(len(list((bundle / "evidence").glob("*.json"))), 1)
            for record in [*bundle.glob("*.json"), *bundle.joinpath("evidence").glob("*.json")]:
                json.loads(record.read_text(encoding="utf-8"))
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["decree"]["status"], "PASS")
        self.assertEqual(result["authority"]["status"], "PASS")
        self.assertEqual(result["run"]["status"], "ACCEPTED")
        self.assertEqual(result["witness"]["status"], "PASS")
        self.assertEqual(result["release"]["decision"], "RELEASE")
        self.assertEqual(result["manifest"]["status"], "PASS")
        self.assertEqual(result["state"]["external_checkpoint"], "PASS")
        self.assertEqual(result["checkpoint_status"], "PASS")
        self.assertEqual(result["journal_checkpoint_status"], "PASS")
        self.assertEqual(len(result["evidence"]), 1)
        self.assertNotEqual(
            result["evidence"][0]["producer_id"],
            result["evidence"][0]["verifier_id"],
        )
        self.assertEqual(verify_event_chain(result["events"])["status"], "PASS")
        worker_phases = [
            event["payload"].get("phase")
            for event in result["events"]
            if event["kind"] == "WORKER_STATUS_CHANGED"
        ]
        self.assertEqual(worker_phases, ["QUEUED", "STARTED", "ACCEPTED"])


    def test_release_reaches_witnessed_decision_on_multi_artifact_run(self):
        # CD-01 regression (AUDIT.md 6.1): a plan may register supporting
        # artifacts beyond the declared intent outputs. Evidence is minted
        # for intent outputs only, and the RELEASE path must stay reachable:
        # before the fix this run ended in HOLD reason=state_reconstruction_failed.
        intent = dict(INTENT, required_outputs=["master"])
        with tempfile.TemporaryDirectory() as tmp:
            catalog = ProcessCatalog()
            catalog.upsert(
                ProcessSpec("render-master", (), ("master", "render-log"), "render"),
                reason="integration fixture",
            )
            workers = WorkerRegistry()

            def render(_):
                return {
                    "master": {"kind": "test-artifact", "payload": "GENESIS"},
                    "render-log": {"kind": "test-log", "payload": "trace"},
                }

            workers.register("render", render, version="fixture-render-1")
            writer, verifier = checkpoint_adapter_fixture()
            result = execute_genesis(
                intent, catalog, workers,
                decree=DECREE, decree_policy=DECREE_POLICY,
                decree_signature_verifier=lambda record: record["signature"]["value"] == "signed",
                authority_decision=AUTHORITY, authority_policy=AUTHORITY_POLICY,
                authority_signature_verifier=lambda record: record["signature"]["value"] == "signed",
                journal_path=Path(tmp) / "events.jsonl",
                artifact_store_path=Path(tmp) / "artifacts",
                checkpoint_writer=writer, checkpoint_verifier=verifier,
                now=NOW,
            )
        self.assertEqual(result["run"]["status"], "ACCEPTED")
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["release"]["decision"], "RELEASE")
        self.assertEqual(result["state"]["status"], "PASS")
        self.assertEqual(result["witness"]["status"], "PASS")
        self.assertEqual(len(result["evidence"]), 1)
        self.assertEqual(
            result["evidence"][0]["subject_sha256"],
            result["manifest"]["artifact_refs"][0]["sha256"],
        )
        journal_run_started = [
            event for event in result["events"] if event["kind"] == "RUN_STARTED"
        ][0]
        self.assertEqual(journal_run_started["payload"]["required_outputs"], ["master"])

    def test_witness_rejects_release_evidence_refs_that_disagree_with_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.execute(tmp)
            tampered_release = dict(result["release"], evidence_refs=[])
            checkpoint_verifier = lambda receipt, payload: (
                isinstance(receipt, dict)
                and receipt.get("stored_payload") == dict(payload)
                and receipt.get("test_receipt") == "fixture-only"
            )
            witness = verify_final_release(
                result["events"], ArtifactRegistry(Path(tmp) / "artifacts").snapshot(),
                result["evidence"], result["manifest"], tampered_release,
                result["checkpoint_receipt"], checkpoint_verifier,
                state_sha256=result["state"]["state_sha256"],
            )
        self.assertEqual(witness["status"], "FAIL")
        self.assertEqual(witness["reason"], "release_evidence_binding_mismatch")

    def test_semantic_review_is_mandatory_when_intent_requires_it(self):
        semantic_intent = dict(INTENT, acceptance_criteria={"semantic_review_required": True})
        with tempfile.TemporaryDirectory() as tmp:
            result = self.execute(tmp, intent=semantic_intent)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["semantic_verification"]["status"], "BLOCKED")
        self.assertEqual(result["release"]["decision"], "HOLD")
        self.assertIn("SEMANTIC_ASSESSMENT_REGISTERED", [x["kind"] for x in result["events"]])
        self.assertEqual(result["state"]["state"]["semantic_required"], True)
        self.assertEqual(result["state"]["state"]["semantic_assessment"]["status"], "BLOCKED")

    def test_independent_semantic_assessor_is_bound_to_exact_final_artifact(self):
        semantic_intent = dict(INTENT, acceptance_criteria={"semantic_review_required": True})
        def assessor(intent, expected_artifacts):
            item = expected_artifacts["master"]
            evidence_id = "semantic-evidence-core-001"
            evidence = {
                "schema": "genesis.evidence", "schema_version": "0.1.0",
                "evidence_id": evidence_id, "claim_id": "semantic-claim-core-001",
                "subject_ref": "artifact://" + item["artifact_id"],
                "subject_sha256": item["content_sha256"],
                "producer_id": item["producer_id"], "verifier_id": "independent-semantic-witness",
                "method": "independent semantic comparison fixture",
                "observed_at": "2026-12-22T12:00:00Z", "status": "PASS",
                "raw_evidence_refs": ["review-record://core/001"],
            }
            assessment = {
                "schema": "genesis.semantic-assessment", "schema_version": "0.1.0",
                "assessment_id": "semantic-assessment-core-001",
                "intent_id": intent["intent_id"], "intent_sha256": sha256_value(intent),
                "reviewer_id": "independent-semantic-witness",
                "method": "intent-to-master independent review",
                "reviewed_at": "2026-12-22T12:00:00Z", "status": "ACCEPTED",
                "interpretation": {
                    "statement": "The produced master satisfies the declared intent.",
                    "assumptions": [], "constraints_preserved": list(intent.get("constraints", {}).keys()),
                    "unresolved_ambiguities": [],
                },
                "claims": [{
                    "claim_id": "semantic-claim-core-001", "kind": "INTENT_INTERPRETATION",
                    "statement": "The final master preserves the original intent.",
                    "status": "SUPPORTED", "sequence": 1,
                    "derived_from": ["intent:" + intent["intent_id"]],
                    "evidence_refs": [evidence_id],
                }],
                "artifact_reviews": [{
                    "output_name": "master", "artifact_id": item["artifact_id"],
                    "sha256": item["content_sha256"], "verdict": "ACCEPTED",
                    "claim_ids": ["semantic-claim-core-001"], "evidence_refs": [evidence_id],
                }],
                "transformations": [], "contradictions": [],
            }
            return {"assessment": assessment, "evidence": [evidence]}
        with tempfile.TemporaryDirectory() as tmp:
            result = self.execute(tmp, intent=semantic_intent, semantic_assessor=assessor)
            bundle = Path(result["evidence_bundle_path"])
            self.assertTrue((bundle / "semantic_assessment.json").is_file())
            self.assertTrue((bundle / "semantic_verification.json").is_file())
        self.assertEqual(
            result["status"], "PASS",
            f"semantic={result.get('semantic_verification')} release={result.get('release')} "
            f"witness={result.get('witness')} blockers={result.get('blockers')}",
        )
        self.assertEqual(result["semantic_verification"]["status"], "PASS")
        self.assertEqual(result["release"]["decision"], "RELEASE")
        self.assertEqual(result["state"]["state"]["semantic_assessment"]["status"], "PASS")
        self.assertEqual(len(result["evidence"]), 2)
        self.assertEqual(len(result["manifest"]["evidence_refs"]), 1)
        self.assertEqual(verify_event_chain(result["events"])["status"], "PASS")

    def test_semantic_compliance_counterexample_blocks_technically_valid_artifact(self):
        semantic_intent = dict(INTENT, acceptance_criteria={"semantic_review_required": True})
        def assessor(intent, expected_artifacts):
            item = expected_artifacts["master"]
            evidence_id = "semantic-evidence-counterexample-001"
            evidence = {
                "schema": "genesis.evidence", "schema_version": "0.1.0",
                "evidence_id": evidence_id, "claim_id": "semantic-claim-counterexample-001",
                "subject_ref": "artifact://" + item["artifact_id"],
                "subject_sha256": item["content_sha256"],
                "producer_id": item["producer_id"], "verifier_id": "independent-semantic-witness",
                "method": "adversarial intent-to-artifact comparison",
                "observed_at": "2026-12-22T12:00:00Z", "status": "PASS",
                "raw_evidence_refs": ["review-record://counterexample/001"],
            }
            assessment = {
                "schema": "genesis.semantic-assessment", "schema_version": "0.1.0",
                "assessment_id": "semantic-assessment-counterexample-001",
                "intent_id": intent["intent_id"], "intent_sha256": sha256_value(intent),
                "reviewer_id": "independent-semantic-witness",
                "method": "adversarial semantic comparison", "reviewed_at": "2026-12-22T12:00:00Z",
                "status": "REJECTED",
                "interpretation": {
                    "statement": "The artifact is technically valid but violates the requested intent.",
                    "assumptions": [], "constraints_preserved": [],
                    "unresolved_ambiguities": [],
                },
                "claims": [{
                    "claim_id": "semantic-claim-counterexample-001", "kind": "ARTIFACT_MEANING",
                    "statement": "The produced artifact contradicts the original intent.",
                    "status": "CONTRADICTED", "sequence": 1,
                    "derived_from": ["intent:" + intent["intent_id"]],
                    "evidence_refs": [evidence_id],
                }],
                "artifact_reviews": [{
                    "output_name": "master", "artifact_id": item["artifact_id"],
                    "sha256": item["content_sha256"], "verdict": "REJECTED",
                    "claim_ids": ["semantic-claim-counterexample-001"],
                    "evidence_refs": [evidence_id],
                }],
                "transformations": [], "contradictions": [],
            }
            return {"assessment": assessment, "evidence": [evidence]}
        with tempfile.TemporaryDirectory() as tmp:
            result = self.execute(tmp, intent=semantic_intent, semantic_assessor=assessor)
        self.assertEqual(result["run"]["status"], "ACCEPTED")
        self.assertEqual(result["semantic_verification"]["status"], "FAIL")
        self.assertEqual(result["release"]["decision"], "HOLD")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertNotEqual(result["witness"]["status"], "PASS")

    def test_missing_decree_blocks_before_any_worker_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.execute(tmp, decree=None)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["decree"]["status"], "ABSENT")
        self.assertIsNone(result["run"])
        self.assertEqual(result["release"]["decision"], "HOLD")
        self.assertEqual(result["state"]["state"]["decree_status"], "ABSENT")

    def test_missing_checkpoint_holds_release_even_when_runtime_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.execute(tmp, checkpoint=False)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(result["run"]["status"], "ACCEPTED")
        self.assertEqual(result["release"]["decision"], "HOLD")
        self.assertEqual(result["state"]["external_checkpoint"], "ABSENT")
        self.assertTrue(result["evidence"])
        self.assertEqual(result["witness"]["external_checkpoint"], "ABSENT")

    def test_invalid_authority_signature_blocks_before_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            catalog, workers = self.system()
            result = execute_genesis(
                INTENT, catalog, workers,
                decree=DECREE, decree_policy=DECREE_POLICY,
                decree_signature_verifier=lambda _: True,
                authority_decision=AUTHORITY, authority_policy=AUTHORITY_POLICY,
                authority_signature_verifier=lambda _: False,
                journal_path=Path(tmp) / "events.jsonl",
                now=NOW,
            )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["authority"]["status"], "FAIL")
        self.assertIsNone(result["run"])
        self.assertEqual(result["release"]["decision"], "HOLD")

    def test_worker_failure_cannot_create_release_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.execute(tmp, worker_status="fail")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["run"]["status"], "FAILED")
        self.assertEqual(result["release"]["decision"], "HOLD")
        self.assertEqual(result["evidence"], [])


    def test_automatic_retries_are_blocked_without_NOT_EXECUTED_supervisor_proof(self):
        with tempfile.TemporaryDirectory() as tmp:
            catalog, workers = self.system()
            result = execute_genesis(
                INTENT, catalog, workers,
                decree=DECREE, decree_policy=DECREE_POLICY,
                decree_signature_verifier=lambda _: True,
                authority_decision=AUTHORITY, authority_policy=AUTHORITY_POLICY,
                authority_signature_verifier=lambda _: True,
                journal_path=Path(tmp) / "events.jsonl",
                artifact_store_path=Path(tmp) / "artifacts",
                max_retries=1, now=NOW,
            )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("NOT_EXECUTED", result["reason"])
        self.assertIsNone(result["run"])

    def test_execution_without_release_scope_is_held(self):
        authority = dict(AUTHORITY, scope=["execute", "intent:intent-core-001"])
        policy = {
            "version": "authority-v1",
            "principals": {"owner-1": {"roles": ["owner"], "actions": ["execute"]}},
        }
        with tempfile.TemporaryDirectory() as tmp:
            catalog, workers = self.system()
            writer, verifier = checkpoint_adapter_fixture()
            result = execute_genesis(
                INTENT, catalog, workers,
                decree=DECREE, decree_policy=DECREE_POLICY,
                decree_signature_verifier=lambda _: True,
                authority_decision=authority, authority_policy=policy,
                authority_signature_verifier=lambda _: True,
                journal_path=Path(tmp) / "events.jsonl",
                artifact_store_path=Path(tmp) / "artifacts",
                checkpoint_writer=writer, checkpoint_verifier=verifier,
                now=NOW,
            )
        self.assertEqual(result["run"]["status"], "ACCEPTED")
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(result["release"]["decision"], "HOLD")

    def test_repeated_execute_on_existing_journal_returns_structured_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = self.execute(tmp)
            journal_path = Path(tmp) / "events.jsonl"
            original = journal_path.read_bytes()
            second = self.execute(tmp)
        self.assertIn(first["status"], {"PASS", "PARTIAL"})
        self.assertEqual(second["status"], "BLOCKED")
        self.assertEqual(second["reason"], "journal_path_already_in_use")
        self.assertEqual(second["release"]["decision"], "HOLD")
        self.assertIsNone(second["run"])
        self.assertEqual(journal_path.read_bytes(), original)

    def test_checkpoint_exception_is_reported_without_exception_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            catalog, workers = self.system()
            def broken_writer(_):
                raise RuntimeError("sensitive provider detail")
            result = execute_genesis(
                INTENT, catalog, workers,
                decree=DECREE, decree_policy=DECREE_POLICY,
                decree_signature_verifier=lambda _: True,
                authority_decision=AUTHORITY, authority_policy=AUTHORITY_POLICY,
                authority_signature_verifier=lambda _: True,
                journal_path=Path(tmp) / "events.jsonl",
                artifact_store_path=Path(tmp) / "artifacts",
                checkpoint_writer=broken_writer,
                checkpoint_verifier=lambda *_: True,
                now=NOW,
            )
        self.assertEqual(result["journal_checkpoint_status"], "UNKNOWN")
        self.assertEqual(result["journal_checkpoint_error"], "RuntimeError")
        self.assertNotIn("sensitive provider detail", json.dumps(result))

    def test_journal_is_exclusive_create_and_chain_detects_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            journal = HashChainedJournal(path, "run-test")
            journal.append("RUN_STARTED", {}, "test")
            with self.assertRaises(FileExistsError):
                HashChainedJournal(path, "run-other")
            events = list(journal.events)
            events[0] = dict(events[0], payload={"tampered": True})
            self.assertEqual(verify_event_chain(events)["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
