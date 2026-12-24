#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Issue a Verification Lease from an independent witness result (membrane).

Does not relax witness verdicts. Non-PASS → no lease (ABSENT/BLOCKED).
stdlib only.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Mapping

from verification_lease_v01 import issue_lease


def lease_from_witness(
    witness: Mapping[str, Any],
    *,
    subject_kind: str,
    subject_id: str,
    ttl_seconds: int = 3600,
    now: datetime | None = None,
) -> dict:
    if not isinstance(witness, Mapping):
        return {"status": "BLOCKED", "reason": "witness_not_mapping", "lease": None}

    verdict = witness.get("status") or witness.get("verdict")
    if verdict not in {"PASS", "CONFIRMED"}:
        return {
            "status": "BLOCKED",
            "reason": f"witness_not_pass:{verdict}",
            "lease": None,
        }

    run_id = witness.get("run_id") or witness.get("independent_run_id")
    sha = witness.get("sha256") or witness.get("result_sha256") or witness.get("independent_sha256")
    if not isinstance(run_id, str) or not run_id:
        return {"status": "BLOCKED", "reason": "witness_run_id_missing", "lease": None}
    if not isinstance(sha, str) or len(sha) < 32:
        return {"status": "BLOCKED", "reason": "witness_sha_missing", "lease": None}

    now_dt = now or datetime.now(timezone.utc)
    if now_dt.tzinfo is None:
        now_dt = now_dt.replace(tzinfo=timezone.utc)
    lease = issue_lease(
        subject_kind=subject_kind,
        subject_id=subject_id,
        independent_verdict="PASS" if verdict == "CONFIRMED" else verdict,
        independent_run_id=run_id,
        independent_sha256=sha,
        issued_at=now_dt.isoformat(),
        expires_at=(now_dt + timedelta(seconds=ttl_seconds)).isoformat(),
        witness_id=str(witness.get("verifier_id") or witness.get("witness_id") or "independent-witness"),
    )
    return {"status": "PASS", "reason": "lease_issued_from_witness", "lease": lease}
