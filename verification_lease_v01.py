#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verification Lease — Capability/Authority live only with fresh independent PASS.

Architecture target from DEC-20261224-01:
- Independent witness is a continuous fail-closed membrane, not only a pipeline stage.
- A capability or authority decision is live only while a Verification Lease is valid.
- Stale, missing, or non-PASS independent verdict → BLOCKED (fail-closed).

stdlib only. No network. No token/secret handling.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping

SCHEMA = "genesis.verification-lease.v0.1"
PASS_VERDICTS = frozenset({"PASS", "CONFIRMED"})


def _parse_ts(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        if value.endswith("Z"):
            value = value[:-1] + "+00:00"
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def issue_lease(
    *,
    subject_kind: str,
    subject_id: str,
    independent_verdict: str,
    independent_run_id: str,
    independent_sha256: str,
    issued_at: str,
    expires_at: str,
    witness_id: str = "independent-witness",
) -> dict:
    """Create a lease record. Does not validate freshness — use check_lease."""
    return {
        "schema": SCHEMA,
        "subject_kind": subject_kind,
        "subject_id": subject_id,
        "independent_verdict": independent_verdict,
        "independent_run_id": independent_run_id,
        "independent_sha256": independent_sha256,
        "issued_at": issued_at,
        "expires_at": expires_at,
        "witness_id": witness_id,
    }


def check_lease(
    lease: Mapping[str, Any] | None,
    *,
    now: datetime | None = None,
    expected_subject_kind: str | None = None,
    expected_subject_id: str | None = None,
    max_age_seconds: int | None = None,
) -> dict:
    """Fail-closed evaluation of a Verification Lease.

    Returns status in {PASS, BLOCKED, ABSENT, STALE, INVALID}.
    """
    if lease is None:
        return {"status": "ABSENT", "reason": "lease_absent", "live": False}
    if not isinstance(lease, Mapping):
        return {"status": "INVALID", "reason": "lease_not_mapping", "live": False}
    if lease.get("schema") != SCHEMA:
        return {"status": "INVALID", "reason": "lease_schema_mismatch", "live": False}

    for field in (
        "subject_kind", "subject_id", "independent_verdict",
        "independent_run_id", "independent_sha256", "issued_at", "expires_at",
    ):
        if not isinstance(lease.get(field), str) or not lease.get(field):
            return {"status": "INVALID", "reason": f"lease_field_missing:{field}", "live": False}

    if expected_subject_kind is not None and lease["subject_kind"] != expected_subject_kind:
        return {"status": "BLOCKED", "reason": "lease_subject_kind_mismatch", "live": False}
    if expected_subject_id is not None and lease["subject_id"] != expected_subject_id:
        return {"status": "BLOCKED", "reason": "lease_subject_id_mismatch", "live": False}

    verdict = lease["independent_verdict"]
    if verdict not in PASS_VERDICTS:
        return {
            "status": "BLOCKED",
            "reason": f"independent_verdict_not_pass:{verdict}",
            "live": False,
        }

    now_dt = now or datetime.now(timezone.utc)
    if now_dt.tzinfo is None:
        now_dt = now_dt.replace(tzinfo=timezone.utc)

    issued = _parse_ts(lease["issued_at"])
    expires = _parse_ts(lease["expires_at"])
    if issued is None or expires is None:
        return {"status": "INVALID", "reason": "lease_timestamp_unparseable", "live": False}
    if issued.tzinfo is None:
        issued = issued.replace(tzinfo=timezone.utc)
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)

    if now_dt > expires:
        return {"status": "STALE", "reason": "lease_expired", "live": False, "expires_at": lease["expires_at"]}
    if now_dt < issued:
        return {"status": "INVALID", "reason": "lease_issued_in_future", "live": False}

    if max_age_seconds is not None:
        age = (now_dt - issued).total_seconds()
        if age > max_age_seconds:
            return {
                "status": "STALE",
                "reason": "lease_max_age_exceeded",
                "live": False,
                "age_seconds": age,
                "max_age_seconds": max_age_seconds,
            }

    return {
        "status": "PASS",
        "reason": "lease_live",
        "live": True,
        "subject_kind": lease["subject_kind"],
        "subject_id": lease["subject_id"],
        "independent_run_id": lease["independent_run_id"],
        "independent_sha256": lease["independent_sha256"],
        "expires_at": lease["expires_at"],
    }


def require_live_lease(lease: Mapping[str, Any] | None, **kwargs: Any) -> dict:
    """Authority/capability gate helper: non-PASS → BLOCKED envelope."""
    result = check_lease(lease, **kwargs)
    if result.get("status") == "PASS" and result.get("live") is True:
        return {"status": "PASS", "lease_check": result}
    return {
        "status": "BLOCKED",
        "reason": f"verification_lease_{result.get('status', 'UNKNOWN').lower()}:{result.get('reason', 'unresolved')}",
        "lease_check": result,
    }
