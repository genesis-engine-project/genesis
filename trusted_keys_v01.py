#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS trusted key registry v0.1 — cryptographic authority for decrees.

Append-only, hash-chained registry of trusted public keys with lifecycle
(admission, expiry, revocation) and real Ed25519 signature verification
through the openssl command-line tool (external tool contract, the same
class of dependency as ffprobe for the witness). Fail-closed everywhere:
an unknown, revoked or expired key, a missing tool, a non-parsing key or a
failing verification NEVER produces PASS.

Honest boundary (do not overclaim):
- This module makes forged authority signatures cryptographically
  infeasible and the key lifecycle tamper-evident.
- It does NOT establish who admits the first key: root-of-trust admission
  stays a human act performed out of band and recorded here with
  provenance.
- It does NOT separate the verification domain: the verifier still runs in
  the same process and infrastructure as the executor.

These remain open items of CAP-AUTH-001 and CAP-WITNESS-001.

stdlib only, plus the openssl binary by contract.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import time
from contextlib import contextmanager
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from genesis_contracts_v01 import canonical_json, require_text, require_timestamp

SCHEMA = "genesis.trusted-keys"
VERSION = "0.1.0"
EVENT_SCHEMA = "genesis.trusted-keys.event"
SUPPORTED_ALGORITHM = "ed25519"
KEY_ADMITTED = "KEY_ADMITTED"
KEY_REVOKED = "KEY_REVOKED"
KEY_STATES = {"UNKNOWN", "ADMITTED", "REVOKED", "EXPIRED"}


class TrustedKeyRegistryError(ValueError):
    """Fail-closed registry contract violation (duplicate, unknown, tamper)."""


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _event_hash(event: Mapping[str, Any]) -> str:
    body = {k: v for k, v in event.items() if k != "event_hash"}
    return hashlib.sha256(canonical_json(body)).hexdigest()


def _build_event(sequence: int, kind: str, actor: str, occurred_at: str,
                 payload: Mapping[str, Any], previous_event_hash: str | None) -> dict:
    event = {
        "schema": EVENT_SCHEMA,
        "sequence": sequence,
        "kind": kind,
        "actor": actor,
        "occurred_at": occurred_at,
        "payload": dict(payload),
        "previous_event_hash": previous_event_hash,
    }
    event["event_hash"] = _event_hash(event)
    return event


def verify_registry_chain(events: list[dict]) -> dict:
    """Recompute the chain of an event list. PASS only on exact match."""
    previous = None
    for index, event in enumerate(events):
        if not isinstance(event, Mapping):
            return {"status": "FAIL", "reason": f"event {index}: not an object"}
        if event.get("schema") != EVENT_SCHEMA:
            return {"status": "FAIL", "reason": f"event {index}: wrong schema"}
        if event.get("sequence") != index:
            return {"status": "FAIL", "reason": f"event {index}: sequence broken"}
        expected_prev = previous["event_hash"] if previous else None
        if event.get("previous_event_hash") != expected_prev:
            return {"status": "FAIL", "reason": f"event {index}: previous hash mismatch"}
        if event.get("event_hash") != _event_hash(event):
            return {"status": "FAIL", "reason": f"event {index}: event hash mismatch"}
        if event.get("kind") not in (KEY_ADMITTED, KEY_REVOKED):
            return {"status": "FAIL", "reason": f"event {index}: unknown kind"}
        previous = event
    return {"status": "PASS"}


def signed_decree_bytes(record: Mapping[str, Any]) -> bytes:
    """Exact bytes a decree signature covers: the record without signature."""
    return canonical_json({k: v for k, v in record.items() if k != "signature"})


@contextmanager
def _journal_lock(path: Path, *, timeout: float = 10.0):
    """Cross-process advisory lock; the OS releases it when a process exits."""
    lock_path = path.with_name(path.name + ".lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    stream = lock_path.open("a+b")
    try:
        if os.name == "nt":
            import msvcrt
            if lock_path.stat().st_size == 0:
                stream.write(b"\\0")
                stream.flush()
            deadline = time.monotonic() + timeout
            while True:
                try:
                    stream.seek(0)
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    if time.monotonic() >= deadline:
                        raise TrustedKeyRegistryError("registry lock timeout")
                    time.sleep(0.01)
            try:
                yield
            finally:
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            deadline = time.monotonic() + timeout
            while True:
                try:
                    fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() >= deadline:
                        raise TrustedKeyRegistryError("registry lock timeout")
                    time.sleep(0.01)
            try:
                yield
            finally:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
    finally:
        stream.close()


def _write_exclusive(path: Path, text: str) -> None:
    with path.open("x", encoding="utf-8") as stream:
        stream.write(text)
        stream.flush()
        os.fsync(stream.fileno())


def _run_openssl(openssl_bin: str, args: list[str], *, data: bytes | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [openssl_bin, *args],
        input=data,
        capture_output=True,
        check=False,
    )


def generate_ed25519_keypair(directory: str | Path, *, openssl_bin: str = "openssl") -> tuple[Path, Path]:
    """Generate an Ed25519 keypair for key ceremonies and tests."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    private_path = directory / "signing-key.pem"
    public_path = directory / "signing-key.pub.pem"
    if private_path.exists() or public_path.exists():
        raise TrustedKeyRegistryError("refusing to overwrite existing key files")
    generated = subprocess.run(
        [openssl_bin, "genpkey", "-algorithm", SUPPORTED_ALGORITHM, "-out", str(private_path)],
        capture_output=True, check=False,
    )
    if generated.returncode != 0:
        raise TrustedKeyRegistryError(
            f"key generation failed (exit {generated.returncode}): "
            f"{generated.stderr.decode('utf-8', 'replace').strip()[:200]}")
    os.chmod(private_path, 0o600)
    extracted = subprocess.run(
        [openssl_bin, "pkey", "-in", str(private_path), "-pubout", "-out", str(public_path)],
        capture_output=True, check=False,
    )
    if extracted.returncode != 0:
        raise TrustedKeyRegistryError("public key extraction failed")
    return private_path, public_path


def _validate_public_key_pem(public_key_pem: str, *, openssl_bin: str) -> None:
    if not isinstance(public_key_pem, str) or "BEGIN PUBLIC KEY" not in public_key_pem \
            or "END PUBLIC KEY" not in public_key_pem:
        raise TrustedKeyRegistryError("public_key_pem must be a PEM public key block")
    if shutil.which(openssl_bin) is None:
        raise TrustedKeyRegistryError("openssl_unavailable: cannot validate key material")
    with tempfile.TemporaryDirectory(prefix="genesis-trusted-keys-") as tmp:
        pub = Path(tmp) / "key.pub.pem"
        pub.write_text(public_key_pem, encoding="utf-8")
        parsed = _run_openssl(openssl_bin, ["pkey", "-pubin", "-in", str(pub), "-noout"])
        if parsed.returncode != 0:
            raise TrustedKeyRegistryError("public_key_pem does not parse as a public key")
        described = _run_openssl(openssl_bin, ["pkey", "-pubin", "-in", str(pub), "-text", "-noout"])
        text = described.stdout.decode("utf-8", "replace")
        if described.returncode != 0 or "ED25519" not in text.upper():
            raise TrustedKeyRegistryError(
                f"only {SUPPORTED_ALGORITHM} keys are admitted by this registry")


class TrustedKeyRegistry:
    """Append-only, hash-chained journal of trusted key lifecycle events."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.events: list[dict] = []
        if self.path.exists():
            self._load()

    def _load(self) -> None:
        self.events = []
        if not self.path.exists():
            return
        with self.path.open(encoding="utf-8") as stream:
            for number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    event = json.loads(line)
                except ValueError as exc:
                    raise TrustedKeyRegistryError(
                        f"registry line {number} is not valid JSON") from exc
                self.events.append(event)
        result = verify_registry_chain(self.events)
        if result["status"] != "PASS":
            raise TrustedKeyRegistryError(f"registry chain verification failed: {result['reason']}")

    def _append(self, kind: str, payload: Mapping[str, Any], actor: str) -> dict:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with _journal_lock(self.path):
                # Reload and verify under the process lock; the instance snapshot
                # may have become stale since construction.
                self._load()
                key_id = payload.get("key_id")
                admitted = self._admitted_records()
                revoked = self._revoked_keys()
                if kind == KEY_ADMITTED and key_id in admitted:
                    raise TrustedKeyRegistryError(f"key_id already admitted: {key_id}")
                if kind == KEY_REVOKED:
                    if key_id not in admitted:
                        raise TrustedKeyRegistryError(f"cannot revoke unknown key_id: {key_id}")
                    if key_id in revoked:
                        raise TrustedKeyRegistryError(f"key_id already revoked: {key_id}")
                event = _build_event(
                    sequence=len(self.events),
                    kind=kind,
                    actor=actor,
                    occurred_at=_utc_now().isoformat(),
                    payload=payload,
                    previous_event_hash=self.head_sha256 or None,
                )
                encoded = json.dumps(event, ensure_ascii=False, sort_keys=True) + "\\n"
                with self.path.open("a", encoding="utf-8") as stream:
                    stream.write(encoded)
                    stream.flush()
                    os.fsync(stream.fileno())
                self.events.append(event)
                return event
        except TrustedKeyRegistryError:
            raise
        except OSError as exc:
            raise TrustedKeyRegistryError(f"registry persistence failed: {exc}") from exc

    @property
    def head_sha256(self) -> str:
        return self.events[-1]["event_hash"] if self.events else ""

    def _admitted_records(self) -> dict[str, dict]:
        """Latest KEY_ADMITTED payload per key_id (admission overrides nothing)."""
        records: dict[str, dict] = {}
        for event in self.events:
            if event["kind"] == KEY_ADMITTED:
                records[event["payload"]["key_id"]] = event["payload"]
        return records

    def _revoked_keys(self) -> set[str]:
        return {e["payload"]["key_id"] for e in self.events if e["kind"] == KEY_REVOKED}

    def admit_key(self, key_id: str, public_key_pem: str, *, owner_role: str,
                  provenance: str, actor: str, expires_at: str | None = None,
                  openssl_bin: str = "openssl") -> dict:
        require_text(key_id, "key_id")
        require_text(owner_role, "owner_role")
        require_text(provenance, "provenance")
        require_text(actor, "actor")
        if key_id in self._admitted_records():
            raise TrustedKeyRegistryError(f"key_id already admitted: {key_id}")
        if expires_at is not None:
            require_timestamp(expires_at, "expires_at")
        _validate_public_key_pem(public_key_pem, openssl_bin=openssl_bin)
        payload = {
            "key_id": key_id,
            "algorithm": SUPPORTED_ALGORITHM,
            "public_key_pem": public_key_pem,
            "owner_role": owner_role,
            "provenance": provenance,
            "expires_at": expires_at,
        }
        return self._append(KEY_ADMITTED, payload, actor)

    def revoke_key(self, key_id: str, *, reason: str, actor: str) -> dict:
        require_text(key_id, "key_id")
        require_text(reason, "reason")
        require_text(actor, "actor")
        if key_id not in self._admitted_records():
            raise TrustedKeyRegistryError(f"cannot revoke unknown key_id: {key_id}")
        if key_id in self._revoked_keys():
            raise TrustedKeyRegistryError(f"key_id already revoked: {key_id}")
        return self._append(KEY_REVOKED, {"key_id": key_id, "reason": reason}, actor)

    def key_state(self, key_id: str, *, at: datetime | None = None) -> str:
        if key_id not in self._admitted_records():
            return "UNKNOWN"
        if key_id in self._revoked_keys():
            return "REVOKED"
        expires_at = self._admitted_records()[key_id].get("expires_at")
        if expires_at is not None:
            moment = (at or _utc_now())
            if moment.tzinfo is None or moment.utcoffset() is None:
                raise TrustedKeyRegistryError("at must be timezone-aware")
            if moment.astimezone(timezone.utc) >= require_timestamp(expires_at, "expires_at"):
                return "EXPIRED"
        return "ADMITTED"

    def public_key_pem(self, key_id: str, *, at: datetime | None = None) -> str | None:
        if self.key_state(key_id, at=at) != "ADMITTED":
            return None
        return self._admitted_records()[key_id]["public_key_pem"]


def sign_payload(private_key_pem_path: str | Path, payload: bytes, *,
                 openssl_bin: str = "openssl") -> str:
    """Sign exact bytes with an Ed25519 private key; returns base64 signature."""
    with tempfile.TemporaryDirectory(prefix="genesis-trusted-keys-") as tmp:
        payload_path = Path(tmp) / "payload.bin"
        payload_path.write_bytes(payload)
        signed = _run_openssl(
            openssl_bin,
            ["pkeyutl", "-sign", "-inkey", str(Path(private_key_pem_path)), "-rawin",
             "-in", str(payload_path)],
        )
        if signed.returncode != 0:
            raise TrustedKeyRegistryError(
                f"signing failed (exit {signed.returncode}): "
                f"{signed.stderr.decode('utf-8', 'replace').strip()[:200]}")
        return base64.b64encode(signed.stdout).decode("ascii")


def verify_signature_bytes(registry: TrustedKeyRegistry, key_id: str, payload: bytes,
                           signature_b64: str, *, at: datetime | None = None,
                           openssl_bin: str = "openssl") -> dict:
    """Verify a base64 Ed25519 signature against a registry key. Fail-closed."""
    if not isinstance(signature_b64, str) or not signature_b64.strip():
        return {"status": "FAIL", "reason": "signature_value_missing"}
    try:
        signature = base64.b64decode(signature_b64, validate=True)
    except (ValueError, TypeError):
        return {"status": "FAIL", "reason": "signature_value_not_base64"}
    state = registry.key_state(key_id, at=at)
    if state == "UNKNOWN":
        return {"status": "FAIL", "reason": "key_unknown"}
    if state == "REVOKED":
        return {"status": "FAIL", "reason": "key_revoked"}
    if state == "EXPIRED":
        return {"status": "FAIL", "reason": "key_expired"}
    public_key_pem = registry.public_key_pem(key_id, at=at)
    if public_key_pem is None:
        return {"status": "FAIL", "reason": "key_material_unavailable"}
    if shutil.which(openssl_bin) is None:
        return {"status": "UNAVAILABLE", "reason": "openssl_unavailable"}
    with tempfile.TemporaryDirectory(prefix="genesis-trusted-keys-") as tmp:
        pub = Path(tmp) / "key.pub.pem"
        sig = Path(tmp) / "signature.bin"
        data = Path(tmp) / "payload.bin"
        pub.write_text(public_key_pem, encoding="utf-8")
        sig.write_bytes(signature)
        data.write_bytes(payload)
        try:
            verified = _run_openssl(
                openssl_bin,
                ["pkeyutl", "-verify", "-pubin", "-inkey", str(pub), "-rawin",
                 "-in", str(data), "-sigfile", str(sig)],
            )
        except OSError:
            return {"status": "UNAVAILABLE", "reason": "openssl_unavailable"}
        if verified.returncode == 0:
            return {"status": "PASS", "key_id": key_id}
        return {"status": "FAIL", "reason": "signature_invalid"}


def verify_decree_signature(registry: TrustedKeyRegistry, decree: Mapping[str, Any], *,
                             at: datetime | None = None,
                             openssl_bin: str = "openssl") -> dict:
    """Verify the signature field of a decree record against the registry."""
    signature = decree.get("signature") if isinstance(decree, Mapping) else None
    if not isinstance(signature, Mapping):
        return {"status": "FAIL", "reason": "signature_missing"}
    algorithm = signature.get("algorithm")
    if algorithm != SUPPORTED_ALGORITHM:
        return {"status": "FAIL", "reason": f"unsupported_signature_algorithm:{algorithm}"}
    key_id = signature.get("key_id")
    if not isinstance(key_id, str) or not key_id.strip():
        return {"status": "FAIL", "reason": "signature_key_id_missing"}
    value = signature.get("value")
    if not isinstance(value, str) or not value.strip():
        return {"status": "FAIL", "reason": "signature_value_missing"}
    return verify_signature_bytes(
        registry, key_id, signed_decree_bytes(decree), value, at=at, openssl_bin=openssl_bin)


def decree_signature_verifier(registry: TrustedKeyRegistry, *, at: datetime | None = None,
                               openssl_bin: str = "openssl") -> Any:
    """Drop-in signature_verifier for decree_verification_v01.verify_decree.

    Returns True only for a cryptographically valid signature by an
    admitted, non-revoked, non-expired registry key. Never True on doubt.
    """
    def _verifier(decree: Mapping[str, Any]) -> bool:
        result = verify_decree_signature(
            registry, decree, at=at, openssl_bin=openssl_bin)
        return result.get("status") == "PASS"
    return _verifier
