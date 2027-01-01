#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for trusted_keys_v01 — real Ed25519 crypto end-to-end.

Real-crypto tests generate an actual keypair with openssl and sign actual
bytes; they are skipped only when the openssl binary is absent. Fail-closed
behaviour (missing tool) is covered by a mocked test that always runs.
"""
from __future__ import annotations

import json
import multiprocessing
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from genesis_contracts_v01 import canonical_json
from decree_verification_v01 import verify_decree
from trusted_keys_v01 import (
    KEY_ADMITTED,
    KEY_REVOKED,
    _journal_lock,
    TrustedKeyRegistry,
    TrustedKeyRegistryError,
    decree_signature_verifier,
    generate_ed25519_keypair,
    sign_payload,
    signed_decree_bytes,
    verify_decree_signature,
    verify_registry_chain,
    verify_signature_bytes,
)

OPENSSL = shutil.which("openssl")
NOW = datetime(2027, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
LATER = NOW + timedelta(hours=1)
MUCH_LATER = NOW + timedelta(days=400)


def _iso(moment: datetime) -> str:
    return moment.isoformat()


def _crash_while_holding_lock(path: str) -> None:
    with _journal_lock(Path(path)):
        import os
        os._exit(0)


def _concurrent_revoke_worker(path: str, barrier, results) -> None:
    registry = TrustedKeyRegistry(path)
    barrier.wait(timeout=10)
    try:
        registry.revoke_key("owner-signing-2027-01", reason="concurrent test",
                            actor="multiprocess-test")
        results.put("PASS")
    except TrustedKeyRegistryError:
        results.put("REJECTED")


class TrustedKeysFixture:
    """Fresh registry plus a real generated Ed25519 keypair per test."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.private, self.public = generate_ed25519_keypair(root / "keys")
        self.other_private, self.other_public = generate_ed25519_keypair(root / "other-keys")
        self.registry = TrustedKeyRegistry(root / "key-registry.jsonl")
        self.registry.admit_key(
            "owner-signing-2027-01",
            (root / "keys" / "signing-key.pub.pem").read_text(encoding="utf-8"),
            owner_role="HUMAN_OWNER",
            provenance="generated in test key ceremony",
            actor="test-key-ceremony",
            expires_at=_iso(NOW + timedelta(days=200)),
        )
        self.registry.admit_key(
            "other-signing-2027-01",
            (root / "other-keys" / "signing-key.pub.pem").read_text(encoding="utf-8"),
            owner_role="SUPERVISOR",
            provenance="generated in test key ceremony",
            actor="test-key-ceremony",
        )

    def make_decree(self, **overrides) -> dict:
        decree = {
            "schema": "genesis.decree",
            "schema_version": "0.1.0",
            "decree_id": "decree-test-001",
            "intent_id": "intent-test-001",
            "action": "release",
            "issuer_id": "owner",
            "policy_version": "policy-2027-01",
            "decision": "ALLOW",
            "scope": ["intent:intent-test-001", "action:release", "artifact:master"],
            "issued_at": _iso(NOW),
            "expires_at": _iso(LATER),
            "signature": None,
        }
        decree.update(overrides)
        return decree

    def sign_decree(self, decree: dict, private_path: Path | None = None) -> dict:
        signed = {k: v for k, v in decree.items() if k != "signature"}
        signature = sign_payload(
            private_path or self.private, signed_decree_bytes(signed))
        decree["signature"] = {
            "algorithm": "ed25519",
            "key_id": "owner-signing-2027-01",
            "value": signature,
        }
        return decree

    def policy(self) -> dict:
        return {
            "version": "policy-2027-01",
            "issuers": {"owner": {"actions": ["release"]}},
        }


class TrustedKeysTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="trusted-keys-tests-")
        self.fixture = TrustedKeysFixture(Path(self._tmp.name))
        self.addCleanup(self._tmp.cleanup)

    def test_registry_admit_revoke_and_reload_verifies_chain(self):
        registry = self.fixture.registry
        self.assertEqual(registry.key_state("owner-signing-2027-01"), "ADMITTED")
        registry.revoke_key("other-signing-2027-01", reason="test revocation",
                            actor="test-key-ceremony")
        self.assertEqual(registry.key_state("other-signing-2027-01"), "REVOKED")
        self.assertEqual([e["kind"] for e in registry.events],
                         [KEY_ADMITTED, KEY_ADMITTED, KEY_REVOKED])
        reloaded = TrustedKeyRegistry(registry.path)
        self.assertEqual(reloaded.key_state("owner-signing-2027-01"), "ADMITTED")
        self.assertEqual(reloaded.key_state("other-signing-2027-01"), "REVOKED")
        self.assertEqual(verify_registry_chain(reloaded.events)["status"], "PASS")

    def test_multiprocess_duplicate_revoke_is_serialized(self):
        path = self.fixture.registry.path
        context = multiprocessing.get_context("spawn")
        barrier = context.Barrier(2)
        results = context.Queue()
        workers = [
            context.Process(target=_concurrent_revoke_worker,
                            args=(str(path), barrier, results))
            for _ in range(2)
        ]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(20)
            self.assertFalse(worker.is_alive(), "writer did not terminate")
            self.assertEqual(worker.exitcode, 0)
        outcomes = sorted(results.get(timeout=2) for _ in workers)
        self.assertEqual(outcomes, ["PASS", "REJECTED"])
        reopened = TrustedKeyRegistry(path)
        self.assertEqual(reopened.key_state("owner-signing-2027-01"), "REVOKED")
        self.assertEqual(verify_registry_chain(reopened.events)["status"], "PASS")
        self.assertEqual(sum(e["kind"] == KEY_REVOKED for e in reopened.events), 1)

    def test_process_crash_releases_registry_lock(self):
        path = self.fixture.registry.path
        context = multiprocessing.get_context("spawn")
        worker = context.Process(target=_crash_while_holding_lock, args=(str(path),))
        worker.start()
        worker.join(10)
        self.assertEqual(worker.exitcode, 0)
        # OS-managed locks must be released even though the holder skipped cleanup.
        with _journal_lock(path, timeout=1.0):
            self.assertTrue(True)

    def test_tampered_registry_fails_closed(self):
        path = self.fixture.registry.path
        lines = path.read_text(encoding="utf-8").splitlines()
        event = json.loads(lines[0])
        event["payload"]["owner_role"] = "SILENTLY_ESCALATED"
        lines[0] = json.dumps(event, ensure_ascii=False, sort_keys=True)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        with self.assertRaises(TrustedKeyRegistryError) as caught:
            TrustedKeyRegistry(path)
        self.assertIn("chain verification failed", str(caught.exception))

    def test_each_event_is_terminated_by_one_real_newline_byte(self):
        path = self.fixture.registry.path
        raw = path.read_bytes()
        self.assertTrue(raw.endswith(b"\\n"))
        self.assertNotIn(b"\\\\n", raw)
        self.assertEqual(raw.count(b"\\n"), len(self.fixture.registry.events))

    def test_registry_events_are_append_only_jsonl(self):
        path = self.fixture.registry.path
        before = path.read_text(encoding="utf-8")
        self.fixture.registry.revoke_key(
            "owner-signing-2027-01", reason="test", actor="test-key-ceremony")
        after = path.read_text(encoding="utf-8")
        self.assertTrue(after.startswith(before), "existing journal bytes were rewritten")

    def test_duplicate_admission_rejected(self):
        public_pem = (self.fixture.root / "keys" / "signing-key.pub.pem").read_text(
            encoding="utf-8")
        with self.assertRaises(TrustedKeyRegistryError):
            self.fixture.registry.admit_key(
                "owner-signing-2027-01", public_pem, owner_role="HUMAN_OWNER",
                provenance="duplicate", actor="test-key-ceremony")

    def test_revoke_unknown_key_rejected(self):
        with self.assertRaises(TrustedKeyRegistryError):
            self.fixture.registry.revoke_key("no-such-key", reason="test",
                                             actor="test-key-ceremony")

    def test_double_revoke_rejected(self):
        self.fixture.registry.revoke_key(
            "owner-signing-2027-01", reason="first", actor="test-key-ceremony")
        with self.assertRaises(TrustedKeyRegistryError):
            self.fixture.registry.revoke_key(
                "owner-signing-2027-01", reason="second", actor="test-key-ceremony")

    def test_signed_bytes_are_canonical_and_deterministic(self):
        decree = self.fixture.make_decree()
        first = signed_decree_bytes(decree)
        reordered = dict(reversed(list(decree.items())))
        self.assertEqual(first, signed_decree_bytes(reordered))
        self.assertNotIn(b"signature", first)

    @unittest.skipUnless(OPENSSL, "openssl binary required")
    def test_real_ed25519_signature_passes_through_decree_path(self):
        decree = self.fixture.sign_decree(self.fixture.make_decree())
        result = verify_decree_signature(self.fixture.registry, decree)
        self.assertEqual(result["status"], "PASS", result)
        integration = verify_decree(
            decree,
            intent_id="intent-test-001",
            action="release",
            required_scope=["artifact:master"],
            policy=self.fixture.policy(),
            signature_verifier=decree_signature_verifier(self.fixture.registry),
            now=NOW,
        )
        self.assertEqual(integration["status"], "PASS", integration)
        self.assertTrue(integration["signature_verified"])

    @unittest.skipUnless(OPENSSL, "openssl binary required")
    def test_wrong_key_signature_fails(self):
        decree = self.fixture.make_decree()
        unsigned = {k: v for k, v in decree.items() if k != "signature"}
        signature = sign_payload(self.fixture.other_private, signed_decree_bytes(unsigned))
        decree["signature"] = {
            "algorithm": "ed25519",
            "key_id": "owner-signing-2027-01",
            "value": signature,
        }
        result = verify_decree_signature(self.fixture.registry, decree)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "signature_invalid")

    @unittest.skipUnless(OPENSSL, "openssl binary required")
    def test_tampered_decree_fails(self):
        decree = self.fixture.sign_decree(self.fixture.make_decree())
        decree["scope"] = ["intent:intent-test-001", "action:release", "artifact:secret"]
        result = verify_decree_signature(self.fixture.registry, decree)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "signature_invalid")

    @unittest.skipUnless(OPENSSL, "openssl binary required")
    def test_revoked_key_signature_fails_even_when_cryptographically_valid(self):
        decree = self.fixture.sign_decree(self.fixture.make_decree())
        self.fixture.registry.revoke_key(
            "owner-signing-2027-01", reason="compromised", actor="test-key-ceremony")
        result = verify_decree_signature(self.fixture.registry, decree)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "key_revoked")

    @unittest.skipUnless(OPENSSL, "openssl binary required")
    def test_expired_key_fails_at_verification_time(self):
        decree = self.fixture.sign_decree(self.fixture.make_decree())
        self.assertEqual(
            self.fixture.registry.key_state("owner-signing-2027-01", at=MUCH_LATER),
            "EXPIRED")
        result = verify_decree_signature(self.fixture.registry, decree, at=MUCH_LATER)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "key_expired")

    def test_unknown_key_fails(self):
        decree = self.fixture.make_decree()
        decree["signature"] = {
            "algorithm": "ed25519", "key_id": "ghost-key", "value": "AAAA"}
        result = verify_decree_signature(self.fixture.registry, decree)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "key_unknown")

    def test_bad_signature_mappings_fail_closed(self):
        for signature in (
            None,
            {"algorithm": "ed25519"},
            {"algorithm": "rsa", "key_id": "owner-signing-2027-01", "value": "AAAA"},
            {"algorithm": "ed25519", "key_id": "owner-signing-2027-01", "value": "!!not-base64!!"},
        ):
            decree = self.fixture.make_decree()
            decree["signature"] = signature
            with self.subTest(signature=signature):
                result = verify_decree_signature(self.fixture.registry, decree)
                self.assertEqual(result["status"], "FAIL")
                self.assertIn(result["reason"], (
                    "signature_missing", "unsupported_signature_algorithm:rsa",
                    "signature_key_id_missing", "signature_value_missing",
                    "signature_value_not_base64", "key_unknown"))

    def test_missing_openssl_is_unavailable_never_pass(self):
        decree = self.fixture.make_decree()
        decree["signature"] = {
            "algorithm": "ed25519", "key_id": "owner-signing-2027-01", "value": "AAAA"}
        with patch("trusted_keys_v01.shutil.which", return_value=None):
            result = verify_signature_bytes(
                self.fixture.registry, "owner-signing-2027-01", b"payload", "AAAA")
        self.assertEqual(result["status"], "UNAVAILABLE")
        self.assertEqual(result["reason"], "openssl_unavailable")
        with patch("trusted_keys_v01.shutil.which", return_value=None):
            verifier = decree_signature_verifier(self.fixture.registry)
            self.assertIs(verifier(decree), False)

    def test_non_ed25519_key_rejected_at_admission(self):
        if not OPENSSL:
            self.skipTest("openssl binary required")
        import subprocess
        with tempfile.TemporaryDirectory(prefix="rsa-") as tmp:
            rsa_path = Path(tmp) / "rsa.pem"
            subprocess.run(
                ["openssl", "genpkey", "-algorithm", "RSA", "-out", str(rsa_path),
                 "-pkeyopt", "rsa_keygen_bits:2048"],
                capture_output=True, check=True)
            pub_path = Path(tmp) / "rsa.pub.pem"
            subprocess.run(
                ["openssl", "pkey", "-in", str(rsa_path), "-pubout", "-out", str(pub_path)],
                capture_output=True, check=True)
            with self.assertRaises(TrustedKeyRegistryError) as caught:
                self.fixture.registry.admit_key(
                    "rsa-key", pub_path.read_text(encoding="utf-8"),
                    owner_role="X", provenance="test", actor="test-key-ceremony")
            self.assertIn("only ed25519 keys are admitted", str(caught.exception))

    def test_empty_registry_starts_clean(self):
        with tempfile.TemporaryDirectory(prefix="empty-registry-") as tmp:
            registry = TrustedKeyRegistry(Path(tmp) / "absent.jsonl")
            self.assertEqual(registry.events, [])
            self.assertEqual(registry.key_state("anything"), "UNKNOWN")
            self.assertEqual(verify_registry_chain(registry.events)["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
