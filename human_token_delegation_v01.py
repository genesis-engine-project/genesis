#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Direct-use adapter for a human-delegated access key.

The key is passed in memory only to the explicitly supplied task resolver.
It is never echoed, hashed, fingerprinted, logged, or persisted here.
The resolver is expected to apply the key directly at the delegated target
and return canonical Decree/Authority inputs for Core's independent gates.
"""
from __future__ import annotations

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
    """Use the human-provided key only through the delegated target resolver.

    No token-derived identifier is produced. Exceptions are reported by type
    only; exception messages may contain secrets and are intentionally omitted.
    """
    if not isinstance(token, str) or not token:
        return {"status": "ABSENT", "reason": "delegated_key_absent"}
    if not callable(resolver):
        return {"status": "UNAVAILABLE", "reason": "delegated_target_resolver_unavailable"}
    try:
        resolved = resolver(token, intent)
    except Exception as exc:
        return {"status": "UNKNOWN", "reason": f"delegated_target_access_error:{type(exc).__name__}"}
    if not isinstance(resolved, Mapping):
        return {"status": "FAIL", "reason": "delegated_resolution_not_mapping"}
    missing = [field for field in REQUIRED_RESOLUTION_FIELDS if field not in resolved]
    if missing:
        return {"status": "BLOCKED", "reason": "delegated_resolution_incomplete:" + ",".join(missing)}
    if not callable(resolved.get("decree_signature_verifier")) or not callable(
        resolved.get("authority_signature_verifier")
    ):
        return {"status": "UNAVAILABLE", "reason": "delegated_signature_verifier_unavailable"}
    if not isinstance(resolved.get("decree_policy"), Mapping) or not isinstance(
        resolved.get("authority_policy"), Mapping
    ):
        return {"status": "UNAVAILABLE", "reason": "delegated_trust_policy_unavailable"}
    return {
        "status": "PASS",
        "resolved": {field: resolved[field] for field in REQUIRED_RESOLUTION_FIELDS},
    }
