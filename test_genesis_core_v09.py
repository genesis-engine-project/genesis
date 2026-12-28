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
from state_reconstruction_v01 import reconstruct_state as reconstruct_state_real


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

        # GE-001d.3a: Core, Runtime, journal, manifest and release must share
        # one execution identity. Runtime must not mint a replacement ID.
        run_id = result["run_id"]
        self.assertTrue(run_id)
        self.assertEqual(result["run"]["run_id"], run_id)
        self.assertEqual(result["manifest"]["run_id"], run_id)
        self.assertEqual(result["release"]["run_id"], run_id)
        self.assertTrue(all(event["run_id"] == run_id for event in result["events"]))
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
            # GE-001d.3a: preflight denial must retain the Core-allocated
            # identity across the BLOCKED result, journal, manifest and release.
            run_id = result["run_id"]
            self.assertTrue(run_id)
            self.assertEqual(result["manifest"]["run_id"], run_id)
            self.assertEqual(result["release"]["run_id"], run_id)
            self.assertTrue(all(event["run_id"] == run_id for event in result["events"]))
            bundle = Path(result["evidence_bundle_path"])
            self.assertTrue((bundle / "run_manifest.json").is_file())
            persisted_manifest = json.loads(
                (bundle / "run_manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(persisted_manifest["run_id"], run_id)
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


class IncrementalCheckpointProjectionTests(unittest.TestCase):
    """CD-12 regression (AUDIT.md 6.3): the journal must stop replaying the
    full event chain on every append and must surface checkpoint failures
    instead of silently degrading them into a permanent UNKNOWN."""

    def system(self):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render-master", (), ("master",), "render"),
            reason="integration fixture",
        )
        workers = WorkerRegistry()

        def render(_):
            return {"master": {"kind": "test-artifact", "payload": "GENESIS"}}

        workers.register("render", render, version="fixture-render-1")
        return catalog, workers

    def journal(self, tmp, *, run_id="run-cd12", writer=None, verifier=None):
        if writer is None or verifier is None:
            fixture_writer, fixture_verifier = checkpoint_adapter_fixture()
            writer = writer or fixture_writer
            verifier = verifier or fixture_verifier
        return HashChainedJournal(Path(tmp) / "events.jsonl", run_id,
                                  checkpoint_writer=writer,
                                  checkpoint_verifier=verifier)

    @staticmethod
    def valid_specs(count):
        specs = [
            ("RUN_STARTED", {"intent_id": "intent-cd12", "required_outputs": ["master"]}),
            ("DECREE_STATUS_CHANGED", {"status": "PASS"}),
            ("AUTHORITY_STATUS_CHANGED", {"status": "PASS"}),
        ]
        for index in range(count):
            specs.append(("WORKER_STATUS_CHANGED", {
                "worker_id": f"w-{index}", "execution_id": "run-cd12",
                "attempt": 1, "status": "PASS", "phase": "ACCEPTED",
            }))
            specs.append(("ARTIFACT_REGISTERED", {
                "artifact_id": f"master-{index}", "sha256": "a" * 64,
                "name": "master" if index == 0 else f"support-{index}",
            }))
        specs.append(("RUN_STATUS_CHANGED", {"status": "PASS"}))
        return specs

    def test_long_run_passes_checkpoints_with_bounded_full_replays(self):
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            journal = self.journal(tmp)
            with mock.patch("genesis_core_v09.reconstruct_state",
                            side_effect=lambda events, **kwargs: (
                                reconstruct_state_real(events, **kwargs))) as probe:
                for kind, payload in self.valid_specs(count=60):
                    journal.append(kind, payload, "test")
            # 124 appends: O(N^2) replay would call reconstruct_state 124
            # times; the incremental projection calls it only on resyncs.
            self.assertLessEqual(probe.call_count, 6)
            self.assertGreaterEqual(probe.call_count, 1)
        self.assertEqual(journal.checkpoint_status, "PASS")
        self.assertIsNone(journal.checkpoint_error)
        batch = reconstruct_state_real(journal.events)
        self.assertEqual(batch["status"], "PASS")
        self.assertEqual(
            journal.latest_checkpoint_payload["state_sha256"],
            batch["state_sha256"],
        )
        self.assertEqual(journal.latest_checkpoint_payload["sequence"],
                         len(journal.events) - 1)

    def test_checkpoint_adapter_error_is_surfaced_and_recoverable(self):
        fixture_writer, fixture_verifier = checkpoint_adapter_fixture()
        with tempfile.TemporaryDirectory() as tmp:
            calls = {"n": 0}

            def flaky_writer(payload):
                calls["n"] += 1
                if calls["n"] <= 2:
                    raise RuntimeError("boom")
                return fixture_writer(payload)

            journal = self.journal(tmp, writer=flaky_writer,
                                   verifier=fixture_verifier)
            journal.append("RUN_STARTED", {"intent_id": "i", "required_outputs": ["x"]}, "test")
            self.assertEqual(journal.checkpoint_status, "UNKNOWN")
            self.assertIn("RuntimeError: boom", journal.checkpoint_error)
            self.assertEqual(journal.checkpoint_failures, 1)
            journal.append("DECREE_STATUS_CHANGED", {"status": "PASS"}, "test")
            self.assertEqual(journal.checkpoint_status, "UNKNOWN")
            self.assertEqual(journal.checkpoint_failures, 2)
            journal.append("AUTHORITY_STATUS_CHANGED", {"status": "PASS"}, "test")
            self.assertEqual(journal.checkpoint_status, "PASS")
            self.assertIsNone(journal.checkpoint_error)
            self.assertEqual(journal.checkpoint_failures, 2)

    def test_projection_divergence_fails_closed_and_sticks(self):
        fixture_writer, fixture_verifier = checkpoint_adapter_fixture()
        with tempfile.TemporaryDirectory() as tmp:
            journal = self.journal(tmp, writer=fixture_writer,
                                   verifier=fixture_verifier)
            journal._resync_interval = 1
            journal.append("RUN_STARTED", {"intent_id": "i", "required_outputs": ["x"]}, "test")
            self.assertEqual(journal.checkpoint_status, "PASS")
            # Simulate internal divergence between the incremental projection
            # and the durable event chain. A phantom artifact is not derived
            # from any journal event, so the next full-replay resync must
            # detect the mismatch.
            journal._projection.state["artifacts"]["ghost-artifact"] = "b" * 64
            journal.append("DECREE_STATUS_CHANGED", {"status": "PASS"}, "test")
            self.assertEqual(journal.checkpoint_status, "FAIL")
            self.assertIn("projection_divergence", journal.checkpoint_error)
            self.assertEqual(journal.checkpoint_failures, 1)
            # Fail-closed: no further checkpoint is anchored for this run.
            journal.append("AUTHORITY_STATUS_CHANGED", {"status": "PASS"}, "test")
            self.assertEqual(journal.checkpoint_status, "FAIL")
            self.assertIn("projection_divergence", journal.checkpoint_error)

    def test_bundle_checkpoint_record_carries_journal_error_fields(self):
        fixture_writer, fixture_verifier = checkpoint_adapter_fixture()
        catalog, workers = self.system()
        calls = {"n": 0}

        def flaky_writer(payload):
            calls["n"] += 1
            if calls["n"] <= 2:
                raise RuntimeError("boom")
            return fixture_writer(payload)

        with tempfile.TemporaryDirectory() as tmp:
            result = execute_genesis(
                INTENT, catalog, workers,
                decree=DECREE, decree_policy=DECREE_POLICY,
                decree_signature_verifier=lambda record: record["signature"]["value"] == "signed",
                authority_decision=AUTHORITY, authority_policy=AUTHORITY_POLICY,
                authority_signature_verifier=lambda record: record["signature"]["value"] == "signed",
                journal_path=Path(tmp) / "events.jsonl",
                artifact_store_path=Path(tmp) / "artifacts",
                checkpoint_writer=flaky_writer, checkpoint_verifier=fixture_verifier,
                now=NOW,
            )
            record = json.loads(
                (Path(result["evidence_bundle_path"]) / "checkpoint.json").read_text(encoding="utf-8")
            )
        self.assertIn("checkpoint_error", record)
        self.assertIn("checkpoint_failures", record)
        self.assertGreaterEqual(record["checkpoint_failures"], 1)
        self.assertGreaterEqual(result["journal_checkpoint_failures"], 1)


if __name__ == "__main__":
    unittest.main()
