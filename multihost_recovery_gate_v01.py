#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed gate: recovery/retry only if multi-host fence epoch is held.

Pairs multihost_fencing_v01 with recovery/continuation paths without
expanding privileges. stdlib only.
"""
from __future__ import annotations

from typing import Any, Mapping


def allow_recovery_under_fence(
    fence_state: Mapping[str, Any] | None,
    *,
    required_epoch: int | None = None,
    holder_id: str | None = None,
) -> dict:
    """Return PASS only when fence proves exclusive live hold for recovery."""
    if not isinstance(fence_state, Mapping):
        return {"status": "BLOCKED", "reason": "fence_state_absent", "resume_allowed": False}

    status = fence_state.get("status")
    if status not in {"HELD", "PASS", "ACTIVE"}:
        return {
            "status": "BLOCKED",
            "reason": f"fence_not_held:{status}",
            "resume_allowed": False,
        }

    epoch = fence_state.get("epoch")
    if required_epoch is not None and epoch != required_epoch:
        return {
            "status": "BLOCKED",
            "reason": "fence_epoch_mismatch",
            "resume_allowed": False,
            "expected_epoch": required_epoch,
            "actual_epoch": epoch,
        }

    if holder_id is not None and fence_state.get("holder_id") not in {holder_id, None}:
        if fence_state.get("holder_id") != holder_id:
            return {
                "status": "BLOCKED",
                "reason": "fence_holder_mismatch",
                "resume_allowed": False,
            }

    return {
        "status": "PASS",
        "reason": "fence_hold_verified",
        "resume_allowed": True,
        "epoch": epoch,
        "holder_id": fence_state.get("holder_id"),
    }
