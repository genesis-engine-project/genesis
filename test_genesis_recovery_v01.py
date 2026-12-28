#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recovery replay and NOT_EXECUTED failover authorization tests."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path

from genesis_core_v09 import HashChainedJournal, execute_genesis
from genesis_recovery_v01 import recover_genesis_run
from planner_v06 import ProcessCatalog, ProcessSpec
from runtime_v06 import ArtifactRegistry, WorkerRegistry
from state_reconstruction_v01 import reconstruct_state
from test_genesis_core_v09 import (
    AUTHORITY, AUTHORITY_POLICY, DECREE, DECREE_POLICY, INTENT, NOW,
    checkpoint_adapter_fixture,
)


class GenesisRecoveryV01Tests(unittest.TestCase):
    def completed_run(self, root: Path):
        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec("render-master", (), ("master",), "render"),
            reason="recovery fixture",
        )
        workers = WorkerRegistry()
        workers.register(
            "render",
            lambda _: {"master": {"kind": "test-artifact", "payload": "recovery"}},
            version="recovery-render-1",
        )
        writer, verifier = checkpoint_adapter_fixture()
        result = execute_genesis(
            INTENT, catalog, workers,
            decree=DECREE, decree_policy=DECREE_POLICY,
            decree_signature_verifier=lambda record: record["signature"]["value"] == "signed",
            authority_decision=AUTHORITY, authority_policy=AUTHORITY_POLICY,
            authority_signature_verifier=lambda record: record["signature"]["value"] == "signed",
            journal_path=root / "events.jsonl",
            artifact_store_path=root / "artifacts",
            checkpoint_writer=writer, checkpoint_verifier=verifier,
            now=NOW,
        )
        return result, verifier

    def interrupted_journal(self, root: Path):
        run_id = "run-recovery-001"
        journal = HashChainedJournal(root / "events.jsonl", run_id)
        journal.append("RUN_STARTED", {"intent_id": "intent-interrupted"}, "core")
        journal.append("DECREE_STATUS_CHANGED", {"status": "PASS"}, "decree")
        journal.append("AUTHORITY_STATUS_CHANGED", {"status": "PASS"}, "authority")
        journal.append(
            "WORKER_STATUS_CHANGED",
            {
                "worker_id": "render-1", "execution_id": run_id,
                "attempt": 1, "status": "UNKNOWN", "phase": "STARTED",
            },
            "runtime",
        )
        ArtifactRegistry(root / "artifacts").snapshot()
        state = reconstruct_state(journal.events)
        payload = {
            "run_id": run_id,
            "sequence": len(journal.events) - 1,
            "event_head_sha256": journal.head_sha256,
            "state_sha256": state["state_sha256"],
        }
        receipt = {"stored_payload": dict(payload), "test_receipt": "fixture-only"}
        return journal, payload, receipt

    def test_completed_run_replays_from_checkpoint_and_evidence_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result, verifier = self.completed_run(root)
            self.assertEqual(result["status"], "PASS")
            self.assertTrue((root / "events.bundle" / "checkpoint.json").is_file())
            recovery = recover_genesis_run(
                root / "events.jsonl", root / "artifacts",
                checkpoint_verifier=verifier,
            )
        self.assertEqual(recovery["status"], "PASS")
        self.assertTrue(recovery["state"]["external_checkpoint"] == "PASS")
        self.assertEqual(recovery["retry_authorizations"], [])
        self.assertFalse(recovery["retry_executed"])

    def test_interrupted_worker_requires_exact_not_executed_proof(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            journal, payload, receipt = self.interrupted_journal(root)
            invocation = {
                "execution_id": journal.run_id, "worker_id": "render-1",
                "attempt": 1, "lease_expires_at": "2026-12-22T11:00:00Z",
            }
            observation = {
                "execution_id": journal.run_id, "worker_id": "render-1",
                "attempt": 1, "outcome": "NOT_EXECUTED",
                "observer_id": "independent-supervisor",
                "observed_at": "2026-12-22T11:05:00Z",
                "evidence_sha256": "a" * 64,
            }
            recovery = recover_genesis_run(
                root / "events.jsonl", root / "artifacts",
                checkpoint_receipt=receipt, checkpoint_payload=payload,
                checkpoint_verifier=lambda r, p: r.get("stored_payload") == dict(p),
                supervisor_invocations=[invocation],
                supervisor_observations=[observation],
                supervisor_policy={"allow_retry": True, "max_attempts": 3},
                supervisor_evidence_verifier=lambda _: True,
                now=NOW,
            )
        self.assertEqual(recovery["status"], "PARTIAL")
        self.assertTrue(recovery["retry_authorized"])
        self.assertFalse(recovery["resume_allowed"])
        self.assertFalse(recovery["continuation_allowed"])
        self.assertEqual(recovery["retry_authorizations"][0]["decision"], "RETRY_ALLOWED")
        self.assertEqual(recovery["retry_authorizations"][0]["next_attempt"], 2)
        self.assertFalse(recovery["retry_executed"])

    def test_unknown_or_missing_supervisor_proof_never_authorizes_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            journal, payload, receipt = self.interrupted_journal(root)
            recovery = recover_genesis_run(
                root / "events.jsonl", root / "artifacts",
                checkpoint_receipt=receipt, checkpoint_payload=payload,
                checkpoint_verifier=lambda r, p: r.get("stored_payload") == dict(p),
                supervisor_invocations=[{
                    "execution_id": journal.run_id, "worker_id": "render-1",
                    "attempt": 1, "lease_expires_at": "2026-12-22T11:00:00Z",
                }],
                supervisor_observations=[],
                supervisor_policy={"allow_retry": True, "max_attempts": 3},
                supervisor_evidence_verifier=lambda _: True,
                now=NOW,
            )
        self.assertEqual(recovery["status"], "BLOCKED")
        self.assertFalse(recovery["resume_allowed"])
        self.assertEqual(recovery["retry_authorizations"], [])

    def test_missing_checkpoint_blocks_recovery_even_with_not_executed_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.interrupted_journal(root)
            recovery = recover_genesis_run(
                root / "events.jsonl", root / "artifacts",
                supervisor_invocations=[{
                    "execution_id": "run-recovery-001", "worker_id": "render-1",
                    "attempt": 1, "lease_expires_at": "2026-12-22T11:00:00Z",
                }],
                supervisor_observations=[{
                    "execution_id": "run-recovery-001", "worker_id": "render-1",
                    "attempt": 1, "outcome": "NOT_EXECUTED",
                    "observer_id": "independent-supervisor",
                    "observed_at": "2026-12-22T11:05:00Z",
                    "evidence_sha256": "a" * 64,
                }],
                supervisor_policy={"allow_retry": True, "max_attempts": 3},
                supervisor_evidence_verifier=lambda _: True,
                now=NOW,
            )
        self.assertEqual(recovery["status"], "BLOCKED")
        self.assertEqual(recovery["checkpoint_status"], "ABSENT")
        self.assertFalse(recovery["resume_allowed"])

    def test_os_process_kill_preserves_checkpointed_state_and_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            journal = root / "events.jsonl"
            artifacts = root / "artifacts"
            ArtifactRegistry(artifacts).snapshot()
            checkpoint = root / "external-checkpoint.json"
            ready = root / "worker-ready"
            script = r"""
import json, os, time
from pathlib import Path
from genesis_core_v09 import HashChainedJournal
root = Path(os.environ["GENESIS_DRILL_ROOT"])
checkpoint = root / "external-checkpoint.json"
ready = root / "worker-ready"
def persist(payload):
    receipt = {"stored_payload": dict(payload), "anchor": "separate-process-test-anchor"}
    checkpoint.write_text(json.dumps({"payload": dict(payload), "receipt": receipt}), encoding="utf-8")
    return receipt
def verify(receipt, payload):
    return receipt.get("stored_payload") == dict(payload)
journal = HashChainedJournal(root / "events.jsonl", "run-process-kill-001",
    checkpoint_writer=persist, checkpoint_verifier=verify)
journal.append("RUN_STARTED", {"intent_id": "intent-process-kill"}, "core")
journal.append("DECREE_STATUS_CHANGED", {"status": "PASS"}, "decree")
journal.append("AUTHORITY_STATUS_CHANGED", {"status": "PASS"}, "authority")
journal.append("WORKER_STATUS_CHANGED", {
    "worker_id": "render-worker-1", "execution_id": "run-process-kill-001",
    "attempt": 1, "status": "UNKNOWN", "phase": "STARTED"
}, "runtime")
ready.write_text("durable", encoding="utf-8")
while True:
    time.sleep(1)
"""
            env = dict(os.environ, GENESIS_DRILL_ROOT=str(root))
            process = subprocess.Popen([sys.executable, "-c", script], env=env)
            try:
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline and not ready.exists():
                    if process.poll() is not None:
                        self.fail("child process exited before durable checkpoint")
                    time.sleep(0.05)
                self.assertTrue(ready.exists(), "child did not publish durable checkpoint")
                self.assertGreater(journal.stat().st_size, 0)
                self.assertTrue(checkpoint.is_file())
                process.kill()
                process.wait(timeout=5)
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=5)

            saved = json.loads(checkpoint.read_text(encoding="utf-8"))
            recovery = recover_genesis_run(
                journal, artifacts,
                checkpoint_payload=saved["payload"],
                checkpoint_receipt=saved["receipt"],
                checkpoint_verifier=lambda receipt, payload:
                    receipt.get("stored_payload") == dict(payload),
                now=NOW,
            )
            self.assertEqual(recovery["checkpoint_status"], "PASS")
            self.assertEqual(recovery["status"], "BLOCKED")
            self.assertFalse(recovery["resume_allowed"])
            self.assertFalse(recovery["retry_executed"])
            self.assertEqual(recovery["retry_authorizations"], [])
            self.assertEqual(recovery["retry_blockers"][0]["worker_id"], "render-worker-1")

    def test_oversized_journal_is_rejected_before_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            journal = root / "events.jsonl"
            journal.write_bytes(b" " * (64 * 1024 * 1024 + 1))
            recovery = recover_genesis_run(journal, root / "artifacts")
        self.assertEqual(recovery["status"], "FAIL")
        self.assertIn("recovery limit", recovery["reason"])
        self.assertFalse(recovery["resume_allowed"])

    def test_symlink_journal_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            real = root / "real.jsonl"
            real.write_text("{}\\n", encoding="utf-8")
            link = root / "events.jsonl"
            link.symlink_to(real)
            recovery = recover_genesis_run(link, root / "artifacts")
        self.assertEqual(recovery["status"], "FAIL")
        self.assertIn("symlink", recovery["reason"])

    def test_symlink_evidence_bundle_directory_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.interrupted_journal(root)
            journal = root / "events.jsonl"
            actual = root / "actual.bundle"
            actual.mkdir()
            (actual / "run_manifest.json").write_text("{}", encoding="utf-8")
            (root / "events.bundle").symlink_to(actual, target_is_directory=True)
            recovery = recover_genesis_run(journal, root / "artifacts")
        self.assertEqual(recovery["status"], "FAIL")
        self.assertIn("symlink", recovery["reason"])
        self.assertFalse(recovery["resume_allowed"])

    def test_tampered_journal_fails_before_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            journal, _, _ = self.interrupted_journal(root)
            lines = (root / "events.jsonl").read_text(encoding="utf-8").splitlines()
            event = json.loads(lines[1])
            event["payload"] = {"status": "FAIL"}
            lines[1] = json.dumps(event, sort_keys=True)
            (root / "events.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
            recovery = recover_genesis_run(
                root / "events.jsonl", root / "artifacts",
            )
        self.assertEqual(recovery["status"], "FAIL")
        self.assertFalse(recovery["resume_allowed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
