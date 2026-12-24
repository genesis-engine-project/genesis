#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import copy
import hashlib
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from runtime_v06 import WorkerRegistry
from test_worker_admission_v01 import CANDIDATE, POLICY
from worker_evolution_v01 import evolve_worker

NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
SOURCE = b'worker fixture\\n'

class WorkerEvolutionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ledger = Path(self.tmp.name) / 'admission.jsonl'
        self.registry = WorkerRegistry()
        self.events = []
        self.candidate = copy.deepcopy(CANDIDATE)
        digest = hashlib.sha256(SOURCE).hexdigest()
        self.candidate['source']['sha256'] = digest
        self.candidate['independent_verification']['subject_sha256'] = digest
        self.worker = lambda inputs: {'ok': True}

    def run_evolution(self, test_result=None, **overrides):
        def discover(gap):
            return {'capability': 'media.fixture', 'gap_id': gap['id']}
        def build(proposal):
            return {'candidate': copy.deepcopy(self.candidate),
                    'source_bytes': SOURCE, 'worker': self.worker,
                    'worker_source_sha256': hashlib.sha256(SOURCE).hexdigest()}
        def independent_test(candidate, source_bytes):
            return test_result or {'status': 'PASS', 'verifier_id': 'witness-2',
                'subject_sha256': hashlib.sha256(source_bytes).hexdigest(),
                'evidence_refs': ['evidence://worker-test/1']}
        args = dict(gap={'id': 'gap-1'}, run_id='evolution-1', discover=discover,
            build=build, independent_test=independent_test, registry=self.registry,
            policy=POLICY, signature_verifier=lambda r: r['authority']['signature']['value'] == 'signed',
            ledger_path=self.ledger, journal=self.events.append, now=NOW)
        args.update(overrides)
        return evolve_worker(**args)

    def test_passed_independent_test_admits_and_registers_worker(self):
        result = self.run_evolution()
        self.assertEqual(result['status'], 'PASS')
        self.assertIs(self.registry.get('media.image.generate'), self.worker)
        self.assertEqual([x['event'] for x in self.events], [
            'EVOLUTION_STARTED', 'CAPABILITY_PROPOSED', 'WORKER_CANDIDATE_BUILT',
            'WORKER_TESTED', 'WORKER_ACTIVATION_RESULT'])

    def test_failed_independent_test_never_registers_worker(self):
        result = self.run_evolution({'status': 'FAIL', 'verifier_id': 'witness-2',
            'subject_sha256': hashlib.sha256(SOURCE).hexdigest(),
            'evidence_refs': ['evidence://failed']})
        self.assertEqual(result['status'], 'FAIL')
        self.assertIsNone(self.registry.get('media.image.generate'))
        self.assertEqual(self.events[-1]['event'], 'WORKER_TEST_REJECTED')

    def test_runtime_worker_must_be_bound_to_exact_tested_source(self):
        def discover(gap):
            return {'capability': 'media.fixture', 'gap_id': gap['id']}
        def build(proposal):
            return {'candidate': copy.deepcopy(self.candidate),
                    'source_bytes': SOURCE, 'worker': self.worker,
                    'worker_source_sha256': '0' * 64}
        result = self.run_evolution(build=build)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIsNone(self.registry.get('media.image.generate'))
        self.assertEqual(self.events[-1]['event'], 'WORKER_EVOLUTION_BLOCKED')

    def test_missing_runtime_source_binding_blocks_admission(self):
        def discover(gap):
            return {'capability': 'media.fixture', 'gap_id': gap['id']}
        def build(proposal):
            return {'candidate': copy.deepcopy(self.candidate),
                    'source_bytes': SOURCE, 'worker': self.worker}
        result = self.run_evolution(build=build)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIsNone(self.registry.get('media.image.generate'))

    def test_test_evidence_for_other_bytes_is_blocked(self):
        result = self.run_evolution({'status': 'PASS', 'verifier_id': 'witness-2',
            'subject_sha256': '0' * 64, 'evidence_refs': ['evidence://wrong-subject']})
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIsNone(self.registry.get('media.image.generate'))

    def test_missing_journal_blocks_evolution(self):
        result = self.run_evolution(journal=None)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIsNone(self.registry.get('media.image.generate'))

    def test_producer_cannot_be_independent_test_witness(self):
        result = self.run_evolution({'status': 'PASS', 'verifier_id': 'builder-agent',
            'subject_sha256': hashlib.sha256(SOURCE).hexdigest(),
            'evidence_refs': ['evidence://self-witness']})
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIsNone(self.registry.get('media.image.generate'))

if __name__ == '__main__':
    unittest.main()
