# UNFINISHED MAP — GENESIS critical path (2026-12-24)

**Verdict:** НЕ ЗАВЕРШЁН. This map is inventory, not a claim of completion.

| Direction | Status | Evidence / blockers |
|---|---|---|
| 1. Full architecture inventory | PARTIAL | AUDIT.md; this map; module tree on main |
| 2. Autonomous Intent→Accept cycle | PARTIAL | genesis_core_v09 + witness; production episodes BLOCKED |
| 3. Recovery / DAG continuation / fencing | PARTIAL | draft PR #28 #43 #45 #46 #50 #51 #52 |
| 4. Witness membrane + Lease + Reconcile | PARTIAL→executable core | verification_lease_v01, fixed_point_reconcile_v01, reconcile.py, witness_v05; DEC-20261224-01 |
| 5. HUMAN KEY full contour | PARTIAL | human_token_delegation_v01 + core wiring + law doc; account AGENTS pointers |
| 6. Self-development / capability admission | PARTIAL | capability_acceptance_v01; research PR #121 |
| 7. Real production | BLOCKED | 4 episodes BLOCKED; release SUSPENDED; 20/32 gates |

## Next executable steps (ordered)

1. Land human-token + lease + fixed-point tests green on PR.
2. Advance recovery draft PRs to reviewable non-draft with tests.
3. One witnessed multi-artifact RELEASE path e2e on pinned SHA.
4. Independent adversarial acceptance (P-05) package.
5. Production unfreeze only with evidence, not by policy edit alone.
