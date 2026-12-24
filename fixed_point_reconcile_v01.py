#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fixed-Point Reconcile gate — H_до ⊆ H_после and branch preservation.

Complements reconcile.py (engine_v0_2 branch merge). This module is the
architecture-level gate from DEC-20261224-01:

  x* = T(x*)  and  H_before ⊆ H_after

Fail-closed. stdlib only.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence


def history_prefix_preserved(before: Sequence[Any], after: Sequence[Any]) -> dict:
    """H_до ⊆ H_после as prefix (order-preserving inclusion of prior history)."""
    if not isinstance(before, (list, tuple)) or not isinstance(after, (list, tuple)):
        return {"status": "INVALID", "reason": "history_not_sequence", "ok": False}
    n = len(before)
    if len(after) < n:
        return {
            "status": "BLOCKED",
            "reason": "history_shrunk",
            "ok": False,
            "before_len": n,
            "after_len": len(after),
        }
    if list(after[:n]) != list(before):
        return {
            "status": "BLOCKED",
            "reason": "history_prefix_mutated",
            "ok": False,
        }
    return {
        "status": "PASS",
        "reason": "history_prefix_preserved",
        "ok": True,
        "before_len": n,
        "after_len": len(after),
        "appended": len(after) - n,
    }


def fixed_point_step(
    state: Mapping[str, Any],
    transform: Mapping[str, Any],
    *,
    history_key: str = "history",
) -> dict:
    """One reconcile step: require transform reports ok and history inclusion.

    transform may be output of reconcile()/reconcile_into-style dict with
    keys ok, merged (optional), or explicit before_history/after_history.
    """
    if not isinstance(state, Mapping) or not isinstance(transform, Mapping):
        return {"status": "INVALID", "reason": "inputs_not_mapping", "ok": False}

    if transform.get("ok") is False:
        return {
            "status": "BLOCKED",
            "reason": f"transform_rejected:{transform.get('reason', 'unspecified')}",
            "ok": False,
        }

    before = transform.get("before_history")
    after = transform.get("after_history")
    if before is None and history_key in state:
        before = state.get(history_key)
    if after is None and isinstance(transform.get("merged"), Mapping):
        after = transform["merged"].get(history_key)

    if before is None or after is None:
        return {
            "status": "BLOCKED",
            "reason": "history_not_provided_for_inclusion_check",
            "ok": False,
        }

    inclusion = history_prefix_preserved(before, after)
    if not inclusion.get("ok"):
        return {
            "status": "BLOCKED",
            "reason": inclusion.get("reason", "history_inclusion_failed"),
            "ok": False,
            "inclusion": inclusion,
        }

    return {
        "status": "PASS",
        "reason": "fixed_point_step_admissible",
        "ok": True,
        "inclusion": inclusion,
        "fixed_point_candidate": list(before) == list(after),
    }
