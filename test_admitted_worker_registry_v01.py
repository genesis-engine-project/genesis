#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Activation-boundary tests: admission, exact source pin and durable receipt."""
import copy
import hashlib
import tempfile
from concurrent.futures import ThreadPoolExecutor
import unittest
from datetime import datetime, timezone
from pathlib import Path

from admitted_worker_registry_v01 import admit_and_register_worker, read_ledger
from runtime_v06 import WorkerRegistry
from test_worker_admission_v01 import CANDIDATE, POLICY

NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
SOURCE = b"def worker(inputs):\n    return {'image': 'fixture'}\n"


class AdmittedWorkerRegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ledger = Path(self.tmp.name) / "admission.jsonl"
        self.candidate = copy.deepcopy(CANDIDATE)
        source_digest = hashlib.sha256(SOURCE).hexdigest()
        self.candidate["source"]["sha256"] = source_digest
        # Independent verification must bind the exact worker/source bytes.
        self.candidate["independent_verification"] = dict(
            self.candidate["independent_verification"],
            subject_sha256=source_digest,
        )
        self.registry = WorkerRegistry()
        self.worker = lambda inputs: {"image": "fixture"}

    def admit(self, **overrides):
        args = dict(
            candidate=self.candidate, source_bytes=SOURCE, worker=self.worker,
            registry=self.registry, policy=POLICY,
            signature_verifier=lambda record: record["authority"]["signature"]["value"] == "signed",
            ledger_path=self.ledger, now=NOW,
        )
        args.update(overrides)
        return admit_and_register_worker(**args)

    def test_valid_candidate_is_registered_and_both_transitions_are_recorded(self):
        result = self.admit()
        self.assertEqual(result["status"], "PASS")
        self.assertIs(self.registry.get("media.image.generate"), self.worker)
        self.assertEqual(self.registry.version("media.image.generate"), "1.0.0")
        records = read_ledger(self.ledger)
        self.assertEqual([r["event"] for r in records],
                         ["ADMISSION_ACCEPTED", "WORKER_REGISTERED"])
        self.assertEqual(records[0]["payload"]["source_sha256"],
                         hashlib.sha256(SOURCE).hexdigest())

    def test_source_bytes_must_match_candidate_digest(self):
        result = self.admit(source_bytes=b"tampered source")
        self.assertEqual(result["status"], "FAIL")
        self.assertIsNone(self.registry.get("media.image.generate"))
        self.assertFalse(self.ledger.exists())

    def test_missing_signature_verifier_blocks_registration(self):
        result = self.admit(signature_verifier=None)
        self.assertEqual(result["status"], "UNAVAILABLE")
        self.assertIsNone(self.registry.get("media.image.generate"))
        self.assertFalse(self.ledger.exists())

    def test_existing_capability_is_never_overwritten(self):
        original = lambda inputs: {"original": True}
        self.registry.register("media.image.generate", original, version="old")
        result = self.admit()
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIs(self.registry.get("media.image.generate"), original)
        self.assertEqual(self.registry.version("media.image.generate"), "old")

    def test_ledger_tampering_is_detected_before_new_admission(self):
        self.assertEqual(self.admit()["status"], "PASS")
        records = self.ledger.read_text(encoding="utf-8").splitlines()
        records[0] = records[0].replace("ADMISSION_ACCEPTED", "ADMISSION_REJECTED")
        self.ledger.write_text("\n".join(records) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            read_ledger(self.ledger)

    def test_concurrent_admissions_cannot_overwrite_same_capability(self):
        workers = [lambda inputs, n=n: {"worker": n} for n in range(2)]
        def attempt(worker):
            return admit_and_register_worker(
                self.candidate, SOURCE, worker, self.registry, policy=POLICY,
                signature_verifier=lambda record: record["authority"]["signature"]["value"] == "signed",
                ledger_path=self.ledger, now=NOW,
            )
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt, workers))
        self.assertEqual(sorted(x["status"] for x in results), ["BLOCKED", "PASS"])
        active = self.registry.get("media.image.generate")
        self.assertIn(active, workers)
        records = read_ledger(self.ledger)
        self.assertEqual(sum(r["event"] == "WORKER_REGISTERED" for r in records), 1)

    def test_registration_receipt_is_hash_chained(self):
        self.assertEqual(self.admit()["status"], "PASS")
        records = read_ledger(self.ledger)
        self.assertEqual(records[1]["previous_sha256"], records[0]["record_sha256"])
        self.assertEqual(records[1]["sequence"], 2)


if __name__ == "__main__":
    unittest.main()
