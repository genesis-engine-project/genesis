#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed GENESIS Decree verification contract v0.1.

A Decree is a normative decision, distinct from an Authority credential.
This module validates the record and delegates cryptographic verification to
an explicitly supplied verifier. It never treats a missing verifier as approval.
stdlib only.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable, Mapping

from genesis_contracts_v01 import Status, require_text, require_timestamp

SCHEMA = "genesis.decree"
VERSION = "0.1.0"
DECISIONS = {"ALLOW", "DENY", "PENDING"}


def validate_decree(record: Mapping[str, Any]) -> dict:
    if not isinstance(record, Mapping):
        raise ValueError("decree must be an object")
    if record.get("schema") != SCHEMA or record.get("schema_version") != VERSION:
        raise ValueError("unsupported decree schema/version")
    for field in ("decree_id", "intent_id", "action", "issuer_id", "policy_version"):
        require_text(record.get(field), field)
    if record.get("decision") not in DECISIONS:
        raise ValueError("decision must be ALLOW, DENY or PENDING")
    scope = record.get("scope")
    if not isinstance(scope, list) or not scope or any(not isinstance(x, str) or not x.strip() for x in scope):
        raise ValueError("scope must be a non-empty list of non-empty strings")
    if len(set(scope)) != len(scope):
        raise ValueError("scope entries must be unique")
    issued = require_timestamp(record.get("issued_at"), "issued_at")
    expires = require_timestamp(record.get("expires_at"), "expires_at")
    if expires <= issued:
        raise ValueError("expires_at must be later than issued_at")
    signature = record.get("signature")
    if not isinstance(signature, Mapping):
        raise ValueError("signature must be an object")
    for field in ("algorithm", "key_id", "value"):
        require_text(signature.get(field), f"signature.{field}")
    return dict(record)


def verify_decree(
    decree: Mapping[str, Any] | None,
    *,
    intent_id: str,
    action: str,
    required_scope: list[str] | None = None,
    policy: Mapping[str, Any] | None,
    signature_verifier: Callable[[Mapping[str, Any]], bool] | None,
    now: datetime | None = None,
) -> dict:
    """Verify exact intent/action/scope, policy, validity and signature.

    PASS means the supplied policy and signature verifier accepted this exact
    Decree. It does not mean the requested operation has been executed.
    """
    if decree is None:
        return {"status": Status.ABSENT.value, "reason": "decree_absent"}
    try:
        record = validate_decree(decree)
        require_text(intent_id, "intent_id")
        require_text(action, "action")
        scopes = required_scope or []
        if not isinstance(scopes, list) or any(not isinstance(x, str) or not x.strip() for x in scopes):
            raise ValueError("required_scope must be a list of non-empty strings")
    except (TypeError, ValueError) as exc:
        return {"status": Status.FAIL.value, "reason": f"decree_invalid: {exc}"}

    if record["intent_id"] != intent_id or record["action"] != action:
        return {"status": Status.BLOCKED.value, "reason": "decree_intent_or_action_mismatch"}
    if record["decision"] != "ALLOW":
        return {"status": Status.BLOCKED.value, "reason": "decree_not_allow"}
    required = {f"intent:{intent_id}", f"action:{action}", *scopes}
    if not required.issubset(set(record["scope"])):
        return {"status": Status.BLOCKED.value, "reason": "decree_scope_incomplete"}

    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        return {"status": Status.FAIL.value, "reason": "decree_clock_must_be_timezone_aware"}
    current = current.astimezone(timezone.utc)
    issued = require_timestamp(record["issued_at"], "issued_at")
    expires = require_timestamp(record["expires_at"], "expires_at")
    if current < issued or current >= expires:
        return {"status": Status.BLOCKED.value, "reason": "decree_not_current"}

    if not isinstance(policy, Mapping):
        return {"status": Status.BLOCKED.value, "reason": "decree_policy_unavailable"}
    if policy.get("version") != record["policy_version"]:
        return {"status": Status.BLOCKED.value, "reason": "decree_policy_version_mismatch"}
    issuers = policy.get("issuers")
    issuer = issuers.get(record["issuer_id"]) if isinstance(issuers, Mapping) else None
    if not isinstance(issuer, Mapping):
        return {"status": Status.BLOCKED.value, "reason": "decree_issuer_not_trusted"}
    actions = issuer.get("actions")
    if not isinstance(actions, list) or action not in actions:
        return {"status": Status.BLOCKED.value, "reason": "decree_issuer_action_not_authorized"}

    if not callable(signature_verifier):
        return {"status": Status.UNAVAILABLE.value, "reason": "decree_signature_verifier_unavailable"}
    try:
        verified = signature_verifier(record)
    except Exception as exc:
        return {"status": Status.UNKNOWN.value, "reason": f"decree_signature_verification_error: {type(exc).__name__}"}
    if verified is not True:
        return {"status": Status.FAIL.value, "reason": "decree_signature_invalid"}
    return {
        "status": Status.PASS.value,
        "decree_id": record["decree_id"],
        "intent_id": intent_id,
        "action": action,
        "issuer_id": record["issuer_id"],
        "policy_version": record["policy_version"],
        "signature_verified": True,
    }
