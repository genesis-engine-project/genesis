#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Human delegation token adapter for GENESIS Core.

The chat token is a human delegation credential, not a self-authenticating
signature and not an independent grant of arbitrary system privileges.
A trusted resolver validates it and returns the canonical Decree and
Authority inputs, which Core independently verifies through its existing gates.
stdlib only; raw token values are never returned or persisted.
"""
from __future__ import annotations

import hashlib
from typing import Any, Callable, Mapping

REQUIRED_RESOLUTION_FIELDS = (
    "decree", "decree_policy", "decree_signature_verifier",
    "authority_decision", "authority_policy", "authority_signature_verifier",
)


def resolve_human_token(
    token: str | None,
    intent: Mapping[str, Any],
    *,
    resolver: Callable[[str, Mapping[str, Any]], Mapping[str, Any]] | None,
) -> dict:
    """Resolve a human token into scoped canonical authority inputs.

    The resolver is a trusted integration boundary (token registry / identity
    service). It must validate token authenticity, principal, expiry, revocation,
    and scope, and return signed Decree + Authority records and their verifier
    dependencies. Core still verifies those records independently.
    """
    if not isinstance(token, str) or not token.strip():
        return {"status": "ABSENT", "reason": "human_delegation_token_absent"}
    if not callable(resolver):
        return {"status": "UNAVAILABLE", "reason": "human_token_resolver_unavailable"}

    token_fingerprint = hashlib.sha256(token.encode("utf-8")).hexdigest()
    try:
        resolved = resolver(token, intent)
    except Exception as exc:
        return {
            "status": "UNKNOWN",
            "reason": f"human_token_resolution_error:{type(exc).__name__}",
            "token_fingerprint": token_fingerprint,
        }
    if not isinstance(resolved, Mapping):
        return {
            "status": "FAIL", "reason": "human_token_resolution_not_mapping",
            "token_fingerprint": token_fingerprint,
        }
    missing = [field for field in REQUIRED_RESOLUTION_FIELDS if field not in resolved]
    if missing:
        return {
            "status": "BLOCKED",
            "reason": "human_token_resolution_incomplete:" + ",".join(missing),
            "token_fingerprint": token_fingerprint,
        }
    if not callable(resolved.get("decree_signature_verifier")) or not callable(
        resolved.get("authority_signature_verifier")
    ):
        return {
            "status": "UNAVAILABLE",
            "reason": "human_token_signature_verifier_unavailable",
            "token_fingerprint": token_fingerprint,
        }
    if not isinstance(resolved.get("decree_policy"), Mapping) or not isinstance(
        resolved.get("authority_policy"), Mapping
    ):
        return {
            "status": "UNAVAILABLE",
            "reason": "human_token_trust_policy_unavailable",
            "token_fingerprint": token_fingerprint,
        }
    return {
        "status": "PASS",
        "token_fingerprint": token_fingerprint,
        "resolved": {field: resolved[field] for field in REQUIRED_RESOLUTION_FIELDS},
    }
