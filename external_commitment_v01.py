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
class TimestampAuthority:
    submit_digest: Callable[[str], Mapping[str, Any]]
    verify_receipt: Callable[[str, Mapping[str, Any]], bool]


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
        "version": "0.1.0",
        "algorithm": "sha256",
        "commitment_sha256": digest,
        "receipt": dict(receipt),
        "verification": "VALIDATED_BY_CONFIGURED_TRUST_POLICY",
    }


def verify_anchor(anchor: Mapping[str, Any], commitment: Mapping[str, Any],
                  authority: TimestampAuthority) -> bool:
    if not isinstance(anchor, Mapping):
        raise ExternalCommitmentError("anchor must be an object")
    if anchor.get("schema") != "genesis.external-commitment" or anchor.get("version") != "0.1.0":
        raise ExternalCommitmentError("unsupported external commitment anchor")
    digest = canonical_commitment_digest(commitment)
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
