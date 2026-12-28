#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Root-authenticated policy binding for externally witnessed commitments.

This module does not implement RFC 3161/CMS. A configured receipt verifier must
still perform full token, certificate-chain, policy-OID, nonce, time and
revocation validation. The root-signed policy is now verified at the
TimestampAuthority boundary rather than being an unused standalone helper.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
from typing import Any, Callable, Mapping

from trust_policy_root_v01 import TrustRootError, verify_signed_trust_policy


class ExternalCommitmentError(ValueError):
    """Raised when an external timestamp cannot be established or verified."""


@dataclass(frozen=True)
class TrustPolicy:
    """Immutable, content-addressed TSA policy signed by a pinned root."""
    policy_id: str
    version: str
    tsa_certificate_sha256: tuple[str, ...]
    allowed_hash_algorithm: str = "sha256"

    def __post_init__(self):
        if not isinstance(self.policy_id, str) or not self.policy_id.strip():
            raise ExternalCommitmentError("policy_id must be non-empty")
        if not isinstance(self.version, str) or not self.version.strip():
            raise ExternalCommitmentError("policy version must be non-empty")
        if self.allowed_hash_algorithm != "sha256":
            raise ExternalCommitmentError("only sha256 is supported")
        if not isinstance(self.tsa_certificate_sha256, tuple) or not self.tsa_certificate_sha256:
            raise ExternalCommitmentError("TSA certificate fingerprints must be a non-empty tuple")
        if len(set(self.tsa_certificate_sha256)) != len(self.tsa_certificate_sha256):
            raise ExternalCommitmentError("duplicate TSA certificate fingerprints are forbidden")
        for fingerprint in self.tsa_certificate_sha256:
            if (not isinstance(fingerprint, str) or len(fingerprint) != 64
                    or any(ch not in "0123456789abcdef" for ch in fingerprint)):
                raise ExternalCommitmentError("TSA certificate fingerprints must be lowercase SHA-256")

    def as_dict(self) -> dict[str, Any]:
        return {"policy_id": self.policy_id, "version": self.version,
                "tsa_certificate_sha256": list(self.tsa_certificate_sha256),
                "allowed_hash_algorithm": self.allowed_hash_algorithm}

    @property
    def policy_sha256(self) -> str:
        return hashlib.sha256(json.dumps(
            self.as_dict(), sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class TimestampAuthority:
    submit_digest: Callable[[str], Mapping[str, Any]]
    verify_receipt: Callable[[str, Mapping[str, Any]], bool]
    trust_policy: TrustPolicy
    root_public_key_hex: str
    pinned_root_sha256: str
    root_policy_signature_hex: str

    def __post_init__(self):
        """Authenticate the exact TSA policy before this authority can be used."""
        try:
            verified = verify_signed_trust_policy(
                self.trust_policy.as_dict(), self.root_policy_signature_hex,
                self.root_public_key_hex, self.pinned_root_sha256,
            )
        except (TrustRootError, TypeError, ValueError) as exc:
            raise ExternalCommitmentError("root-authenticated TSA policy is invalid") from exc
        if verified != self.trust_policy.policy_sha256:
            raise ExternalCommitmentError("root-authenticated TSA policy digest mismatch")

    @property
    def root_key_sha256(self) -> str:
        return hashlib.sha256(bytes.fromhex(self.root_public_key_hex)).hexdigest()


def canonical_commitment_digest(commitment: Mapping[str, Any]) -> str:
    try:
        payload = json.dumps(commitment, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ExternalCommitmentError("commitment must be canonical JSON") from exc
    return hashlib.sha256(payload).hexdigest()


def _verify_receipt(digest: str, receipt: Mapping[str, Any],
                    authority: TimestampAuthority) -> None:
    fingerprint = receipt.get("tsa_certificate_sha256")
    if fingerprint not in authority.trust_policy.tsa_certificate_sha256:
        raise ExternalCommitmentError("receipt TSA certificate is not allowed by root-authenticated policy")
    try:
        valid = authority.verify_receipt(digest, receipt)
    except Exception as exc:
        raise ExternalCommitmentError("timestamp receipt verification failed") from exc
    if valid is not True:
        raise ExternalCommitmentError("timestamp receipt is invalid or does not bind commitment")


def anchor_commitment(commitment: Mapping[str, Any],
                      authority: TimestampAuthority) -> dict[str, Any]:
    """Obtain and validate a receipt under the root-authenticated TSA policy."""
    digest = canonical_commitment_digest(commitment)
    try:
        receipt = authority.submit_digest(digest)
    except Exception as exc:
        raise ExternalCommitmentError("timestamp authority submission failed") from exc
    if not isinstance(receipt, Mapping) or not receipt:
        raise ExternalCommitmentError("timestamp authority returned no receipt")
    _verify_receipt(digest, receipt, authority)
    return {
        "schema": "genesis.external-commitment",
        "version": "0.3.0",
        "trust_policy": authority.trust_policy.as_dict(),
        "trust_policy_sha256": authority.trust_policy.policy_sha256,
        "root_key_sha256": authority.root_key_sha256,
        "root_policy_signature_sha256": hashlib.sha256(
            bytes.fromhex(authority.root_policy_signature_hex)
        ).hexdigest(),
        "algorithm": "sha256",
        "commitment_sha256": digest,
        "receipt": dict(receipt),
        "verification": "ROOT_POLICY_VERIFIED_RECEIPT_VALIDATOR_ACCEPTED",
    }


def verify_anchor(anchor: Mapping[str, Any], commitment: Mapping[str, Any],
                  authority: TimestampAuthority) -> bool:
    if not isinstance(anchor, Mapping):
        raise ExternalCommitmentError("anchor must be an object")
    if anchor.get("schema") != "genesis.external-commitment" or anchor.get("version") != "0.3.0":
        raise ExternalCommitmentError("unsupported external commitment anchor")
    digest = canonical_commitment_digest(commitment)
    if anchor.get("trust_policy") != authority.trust_policy.as_dict():
        raise ExternalCommitmentError("trust policy mismatch")
    if anchor.get("trust_policy_sha256") != authority.trust_policy.policy_sha256:
        raise ExternalCommitmentError("trust policy digest mismatch")
    if anchor.get("root_key_sha256") != authority.root_key_sha256:
        raise ExternalCommitmentError("root key mismatch")
    signature_digest = hashlib.sha256(bytes.fromhex(authority.root_policy_signature_hex)).hexdigest()
    if anchor.get("root_policy_signature_sha256") != signature_digest:
        raise ExternalCommitmentError("root policy signature mismatch")
    if anchor.get("algorithm") != "sha256" or anchor.get("commitment_sha256") != digest:
        raise ExternalCommitmentError("anchor does not bind supplied commitment")
    receipt = anchor.get("receipt")
    if not isinstance(receipt, Mapping) or not receipt:
        raise ExternalCommitmentError("anchor receipt is missing")
    _verify_receipt(digest, receipt, authority)
    return True
