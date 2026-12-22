# Platform blockers — formal register

**Target:** genesis-engine-project/genesis  
**Date:** 2026-12-22  
**Rule:** blockers are first-class states, not excuses to skip gates.

## BLOCKED_BILLING

| Field | Value |
|-------|--------|
| ID | PLAT-BLOCK-BILLING-2026-12-22 |
| Symptom | GitHub Actions jobs annotation: payments failed or spending limit |
| Effect | Required checks do not start; CI cannot certify exact-head |
| Observed on | PR #7, #16 heads (session) |
| Local mitigation | unittest discover PASS observed on wave-1 tip — **not** a substitute for Actions |
| Owner | account / org billing admin |
| Unblock | restore payment method and/or raise Actions spending limit; re-run checks |
| Status | **OPEN** until successful workflow run on exact SHA |

## BLOCKED_PLATFORM_PROTECTION

| Field | Value |
|-------|--------|
| ID | PLAT-BLOCK-PROTECTION-2026-12-22 |
| Symptom | REST branch protection / rulesets API returns 403 — upgrade to Pro/Team required for private repo |
| Effect | Cannot enforce required checks / no force-push via GitHub native protection |
| Mitigation options | (1) upgrade plan (2) org rulesets on Team+ (3) external gate + documented manual process |
| Owner | account admin |
| Status | **MITIGATED** via `docs/migration/MAIN_MERGE_GATE_MANUAL_v1.md` (native protection may remain plan-blocked) |

## Non-claims

- These blockers do not authorize weakening fail-closed tests.
- These blockers do not authorize production release.
- Clearing a blocker requires evidence, not assertion.
