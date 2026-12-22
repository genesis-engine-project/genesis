#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from datetime import datetime, timezone

from worker_admission_v01 import evaluate_worker_admission, validate_candidate

NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
CANDIDATE = {
    "schema": "genesis.worker-candidate", "schema_version": "0.1.0",
    "candidate_id": "candidate-001", "capability": "media.image.generate",
    "worker_version": "1.0.0", "producer_id": "builder-agent",
    "source": {
        "repository": "rtynbirf/polymath-gen",
        "commit_sha": "a" * 40, "path": "worker.py",
        "sha256": "b" * 64, "license": "MIT",
    },
    "contract": {"schema": "genesis.worker.input-output", "version": "0.1.0", "sha256": "c" * 64},
    "test_evidence": {
        "status": "PASS", "suite_ref": "ci://run/123",
        "run_sha": "d" * 40, "positive_cases": 3, "negative_cases": 2,
        "failure_injection_cases": 1, "raw_evidence_refs": ["evidence://ci/123/log"],
    },
    "sandbox": {
        "profile_id": "worker-restricted-v1", "filesystem_scope": ["workspace/input", "workspace/output"],
        "network_access": "DENY",
        "resource_limits": {"cpu_seconds": 60, "memory_mb": 512, "process_count": 2, "timeout_seconds": 90},
    },
    "independent_verification": {
        "verifier_id": "independent-witness", "status": "PASS",
        "subject_sha256": "b" * 64, "evidence_refs": ["evidence://witness/123"],
    },
    "authority": {
        "decision_id": "admission-approval-1", "principal_id": "owner-1",
        "role": "owner", "decision": "APPROVED",
        "scope": ["admit-worker:candidate-001"],
        "issued_at": "2026-12-22T11:00:00Z", "expires_at": "2026-12-22T13:00:00Z",
        "signature": {"algorithm": "test-only", "key_id": "owner-key", "value": "signed"},
    },
    "dependencies": [{"name": "stdlib", "version": "python-3.12"}],
    "limitations": ["test fixture only"],
}
POLICY = {"principals": {"owner-1": {"roles": ["owner"], "actions": ["admit_worker"]}}}


class WorkerAdmissionTests(unittest.TestCase):
    def test_candidate_passes_shape_validation(self):
        self.assertEqual(validate_candidate(CANDIDATE)["candidate_id"], "candidate-001")

    def test_admission_fails_closed_without_policy_or_signature_verifier(self):
        self.assertEqual(evaluate_worker_admission(CANDIDATE, policy=None,
            signature_verifier=lambda _: True, now=NOW)["status"], "BLOCKED")
        self.assertEqual(evaluate_worker_admission(CANDIDATE, policy=POLICY,
            signature_verifier=None, now=NOW)["status"], "UNAVAILABLE")

    def test_admission_requires_valid_signature_and_authorized_principal(self):
        accepted = evaluate_worker_admission(CANDIDATE, policy=POLICY,
            signature_verifier=lambda r: r["authority"]["signature"]["value"] == "signed",
            now=NOW)
        self.assertEqual(accepted["status"], "PASS")
        self.assertEqual(accepted["decision"], "ADMISSION_ACCEPTED")
        self.assertEqual(evaluate_worker_admission(CANDIDATE, policy=POLICY,
            signature_verifier=lambda _: False, now=NOW)["status"], "FAIL")

    def test_wrong_scope_and_expired_authority_are_blocked(self):
        wrong_scope = dict(CANDIDATE)
        wrong_scope["authority"] = dict(CANDIDATE["authority"], scope=["admit-worker:other"])
        self.assertEqual(evaluate_worker_admission(wrong_scope, policy=POLICY,
            signature_verifier=lambda _: True, now=NOW)["status"], "BLOCKED")
        expired = dict(CANDIDATE)
        expired["authority"] = dict(CANDIDATE["authority"], expires_at="2026-12-22T11:59:59Z")
        self.assertEqual(evaluate_worker_admission(expired, policy=POLICY,
            signature_verifier=lambda _: True, now=NOW)["status"], "BLOCKED")

    def test_producer_cannot_be_its_own_independent_verifier(self):
        self_verifying = dict(CANDIDATE)
        self_verifying["independent_verification"] = dict(
            CANDIDATE["independent_verification"], verifier_id="builder-agent")
        self.assertEqual(evaluate_worker_admission(self_verifying, policy=POLICY,
            signature_verifier=lambda _: True, now=NOW)["status"], "BLOCKED")


    def test_signature_verifier_cannot_mutate_the_admitted_candidate(self):
        def mutating_verifier(record):
            record["capability"] = "system.shell.unrestricted"
            record["authority"]["scope"].append("admin")
            return True

        result = evaluate_worker_admission(
            CANDIDATE, policy=POLICY,
            signature_verifier=mutating_verifier, now=NOW,
        )
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(
            result["reason"], "admission_signature_verifier_mutated_candidate",
        )
        self.assertEqual(CANDIDATE["capability"], "media.image.generate")
        self.assertEqual(CANDIDATE["authority"]["scope"], ["admit-worker:candidate-001"])

    def test_verifier_cannot_mutate_candidate_to_non_finite_json(self):
        def mutating_verifier(record):
            record["unexpected"] = float("nan")
            return True

        result = evaluate_worker_admission(
            CANDIDATE, policy=POLICY,
            signature_verifier=mutating_verifier, now=NOW,
        )
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(
            result["reason"], "admission_signature_verifier_mutated_candidate",
        )

    def test_duplicate_dependency_and_non_json_candidate_are_rejected(self):
        duplicate = dict(CANDIDATE)
        duplicate["dependencies"] = [
            {"name": "stdlib", "version": "python-3.12"},
            {"name": "stdlib", "version": "python-3.12"},
        ]
        self.assertEqual(evaluate_worker_admission(
            duplicate, policy=POLICY, signature_verifier=lambda _: True, now=NOW,
        )["status"], "BLOCKED")
        malformed = dict(CANDIDATE)
        malformed["limitations"] = [object()]
        self.assertEqual(evaluate_worker_admission(
            malformed, policy=POLICY, signature_verifier=lambda _: True, now=NOW,
        )["status"], "BLOCKED")

    def test_unrestricted_network_is_rejected(self):
        unsafe = dict(CANDIDATE)
        unsafe["sandbox"] = dict(CANDIDATE["sandbox"], network_access="ALLOWLIST", network_allowlist=[])
        self.assertEqual(evaluate_worker_admission(unsafe, policy=POLICY,
            signature_verifier=lambda _: True, now=NOW)["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
