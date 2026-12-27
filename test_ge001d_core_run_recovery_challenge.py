#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GE-001d.3a-R: non-destructive Core Run recovery probes.

These tests characterize the current boundary; they do not implement recovery.
A replayed projection is not treated as permission to resume execution.
"""
import json
import tempfile
import unittest
from pathlib import Path

from genesis_core_v09 import HashChainedJournal
from state_reconstruction_v01 import reconstruct_state


class CoreRunRecoveryCharacterizationTests(unittest.TestCase):
    def test_cr01_disk_journal_reconstructs_original_run_identity(self):
        """A fresh process can replay persisted events and recover the same ID."""
        with tempfile.TemporaryDirectory() as tmp:
            journal_path = Path(tmp) / "run.jsonl"
            original_run_id = "ge001d-cr01-original-run"

            journal = HashChainedJournal(journal_path, original_run_id)
            journal.append(
                "RUN_STARTED",
                {"intent_id": "ge001d-cr01-intent", "required_outputs": ["master"]},
                "genesis-core",
            )
            # Simulate process loss: discard the in-memory journal object.
            del journal

            persisted_events = [
                json.loads(line)
                for line in journal_path.read_text(encoding="utf-8").splitlines()
            ]
            recovered = reconstruct_state(persisted_events)

            self.assertEqual(recovered["status"], "PASS")
            self.assertEqual(recovered["state"]["run_id"], original_run_id)
            self.assertEqual(recovered["state"]["run_status"], "RUNNING")
            self.assertEqual(recovered["external_checkpoint"], "ABSENT")

    def test_existing_journal_is_not_reopenable_for_continuation(self):
        """Current exclusive-create behavior prevents appending after restart."""
        with tempfile.TemporaryDirectory() as tmp:
            journal_path = Path(tmp) / "run.jsonl"
            run_id = "ge001d-cr01-existing-run"

            first_process = HashChainedJournal(journal_path, run_id)
            first_process.append("RUN_STARTED", {"intent_id": "intent"}, "genesis-core")
            del first_process

            with self.assertRaisesRegex(FileExistsError, "refusing to overwrite"):
                HashChainedJournal(journal_path, run_id)


if __name__ == "__main__":
    unittest.main()
