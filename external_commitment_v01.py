#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed interface for externally witnessed blind-review commitments.

This module deliberately does not implement RFC 3161 or trust a timestamp
server by name. Deployments inject a transport and a cryptographic receipt
validator backed by a pinned TSA certificate/policy. A receipt is accepted
only when the validator confirms that it binds the exact commitment digest.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import hashlib
from typing import Any, Callable, Mapping


class ExternalCommitmentError(ValueError):
    """Raised when an external timestamp cannot be established or verified."""


@dataclass(frozen=True)
class TrustPolicy:
    """Immutable, content-addressed trust configuration.

    Fingerprints identify externally provisioned trust anchors; they do not
    establish that those anchors are trustworthy or securely provisioned.
    """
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
        if not self.tsa_certificate_sha256:
            raise ExternalCommitmentError("at least one TSA certificate fingerprint is required")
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
        return hashlib.sha256(__import__("json").dumps(
            self.as_dict(), sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class TimestampAuthority:
    submit_digest: Callable[[str], Mapping[str, Any]]
    verify_receipt: Callable[[str, Mapping[str, Any]], bool]
    trust_policy: TrustPolicy


def canonical_commitment_digest(commitment: Mapping[str, Any]) -> str:
    import json
    try:
        payload = json.dumps(commitment, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ExternalCommitmentError("commitment must be canonical JSON") from exc
    return hashlib.sha256(payload).hexdigest()


def anchor_commitment(commitment: Mapping[str, Any],
                      authority: TimestampAuthority) -> dict[str, Any]:
    """Obtain and validate a receipt before callers disclose committed material."""
    digest = canonical_commitment_digest(commitment)
    try:
        receipt = authority.submit_digest(digest)
    except Exception as exc:
        raise ExternalCommitmentError("timestamp authority submission failed") from exc
    if not isinstance(receipt, Mapping) or not receipt:
        raise ExternalCommitmentError("timestamp authority returned no receipt")
    try:
        valid = authority.verify_receipt(digest, receipt)
    except Exception as exc:
        raise ExternalCommitmentError("timestamp receipt verification failed") from exc
    if valid is not True:
        raise ExternalCommitmentError("timestamp receipt is invalid or does not bind commitment")
    # Keep the complete receipt for later independent verification. The
    # boolean above is meaningful only if verifier uses pinned trust material.
    return {
        "schema": "genesis.external-commitment",
        "version": "0.2.0",
        "trust_policy": authority.trust_policy.as_dict(),
        "trust_policy_sha256": authority.trust_policy.policy_sha256,
        "algorithm": "sha256",
        "commitment_sha256": digest,
        "receipt": dict(receipt),
        "verification": "VALIDATED_BY_CONFIGURED_TRUST_POLICY",
    }


def verify_anchor(anchor: Mapping[str, Any], commitment: Mapping[str, Any],
                  authority: TimestampAuthority) -> bool:
    if not isinstance(anchor, Mapping):
        raise ExternalCommitmentError("anchor must be an object")
    if anchor.get("schema") != "genesis.external-commitment" or anchor.get("version") != "0.2.0":
        raise ExternalCommitmentError("unsupported external commitment anchor")
    digest = canonical_commitment_digest(commitment)
    if anchor.get("trust_policy") != authority.trust_policy.as_dict():
        raise ExternalCommitmentError("trust policy mismatch")
    if anchor.get("trust_policy_sha256") != authority.trust_policy.policy_sha256:
        raise ExternalCommitmentError("trust policy digest mismatch")
    if anchor.get("algorithm") != "sha256" or anchor.get("commitment_sha256") != digest:
        raise ExternalCommitmentError("anchor does not bind supplied commitment")
    receipt = anchor.get("receipt")
    if not isinstance(receipt, Mapping) or not receipt:
        raise ExternalCommitmentError("anchor receipt is missing")
    try:
        valid = authority.verify_receipt(digest, receipt)
    except Exception as exc:
        raise ExternalCommitmentError("timestamp receipt verification failed") from exc
    if valid is not True:
        raise ExternalCommitmentError("timestamp receipt is invalid or does not bind commitment")
    return True
