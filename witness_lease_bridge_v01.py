#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Issue a Verification Lease only after independent witness verification.

A witness-shaped mapping is untrusted input. This bridge never treats a claimed
PASS, run id, or digest as proof: callers must provide the independent verifier.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Mapping

from verification_lease_v01 import issue_lease


def lease_from_witness(
    witness: Mapping[str, Any],
    *,
    subject_kind: str,
    subject_id: str,
    witness_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
    ttl_seconds: int = 3600,
    now: datetime | None = None,
) -> dict:
    if not isinstance(witness, Mapping):
        return {"status": "BLOCKED", "reason": "witness_not_mapping", "lease": None}
    if not callable(witness_verifier):
        return {"status": "BLOCKED", "reason": "independent_witness_verifier_missing", "lease": None}
    if not isinstance(subject_kind, str) or not subject_kind.strip():
        return {"status": "BLOCKED", "reason": "subject_kind_invalid", "lease": None}
    if not isinstance(subject_id, str) or not subject_id.strip():
        return {"status": "BLOCKED", "reason": "subject_id_invalid", "lease": None}
    if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, int) or ttl_seconds <= 0:
        return {"status": "BLOCKED", "reason": "lease_ttl_invalid", "lease": None}

    try:
        independently_verified = witness_verifier(witness)
    except Exception:
        independently_verified = False
    if independently_verified is not True:
        return {"status": "BLOCKED", "reason": "independent_witness_verification_failed", "lease": None}

    verdict = witness.get("status") or witness.get("verdict")
    if verdict not in {"PASS", "CONFIRMED"}:
        return {"status": "BLOCKED", "reason": f"witness_not_pass:{verdict}", "lease": None}

    run_id = witness.get("run_id") or witness.get("independent_run_id")
    sha = witness.get("sha256") or witness.get("result_sha256") or witness.get("independent_sha256")
    witness_id = witness.get("verifier_id") or witness.get("witness_id")
    if not isinstance(run_id, str) or not run_id.strip():
        return {"status": "BLOCKED", "reason": "witness_run_id_missing", "lease": None}
    if not isinstance(sha, str) or re.fullmatch(r"[0-9a-fA-F]{64}", sha) is None:
        return {"status": "BLOCKED", "reason": "witness_sha_invalid", "lease": None}
    if not isinstance(witness_id, str) or not witness_id.strip():
        return {"status": "BLOCKED", "reason": "witness_identity_missing", "lease": None}

    now_dt = now or datetime.now(timezone.utc)
    if not isinstance(now_dt, datetime):
        return {"status": "BLOCKED", "reason": "lease_clock_invalid", "lease": None}
    if now_dt.tzinfo is None:
        now_dt = now_dt.replace(tzinfo=timezone.utc)
    lease = issue_lease(
        subject_kind=subject_kind,
        subject_id=subject_id,
        independent_verdict="PASS" if verdict == "CONFIRMED" else verdict,
        independent_run_id=run_id,
        independent_sha256=sha.lower(),
        issued_at=now_dt.isoformat(),
        expires_at=(now_dt + timedelta(seconds=ttl_seconds)).isoformat(),
        witness_id=witness_id,
    )
    return {"status": "PASS", "reason": "independently_verified_witness_lease_issued", "lease": lease}
