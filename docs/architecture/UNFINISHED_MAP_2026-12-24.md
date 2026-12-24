# UNFINISHED MAP — GENESIS critical path (2026-12-24)

**Verdict:** НЕ ЗАВЕРШЁН. This map is inventory, not a claim of completion.

| Direction | Status | Evidence / blockers |
|---|---|---|
| 1. Full architecture inventory | PARTIAL | AUDIT.md; this map; module tree on main |
| 2. Autonomous Intent→Accept cycle | PARTIAL | genesis_core_v09 + witness; production episodes BLOCKED |
| 3. Recovery / DAG continuation / fencing | PARTIAL→code | `dag_retry_bridge_v01`, `process_supervisor_v01`, `multihost_fencing_v01`, `multihost_recovery_gate_v01`, kill-restore tests; draft lineage #28/#43/#45/#46/#51 landed on session branch |
| 4. Witness membrane + Lease + Reconcile | PARTIAL→wired | lease gate in `genesis_core_v09` RELEASE path (`require_verification_lease`); modules + DEC |
| 5. HUMAN KEY full contour | PARTIAL | human_token_delegation_v01 + core wiring + law doc; account AGENTS pointers |
| 6. Self-development / capability admission | PARTIAL | capability_acceptance_v01; research PR #121 |
| 7. Real production | BLOCKED | 4 episodes BLOCKED; release SUSPENDED; 20/32 gates |

## Next executable steps (ordered)

1. Land human-token + lease + fixed-point tests green on PR.
2. Advance recovery draft PRs to reviewable non-draft with tests.
3. One witnessed multi-artifact RELEASE path e2e on pinned SHA.
4. Independent adversarial acceptance (P-05) package.
5. Production unfreeze only with evidence, not by policy edit alone.

### Code defect progress (session-4)
- CD-10, CD-11, CD-15 addressed in code+tests on this branch.
- Remaining CD-12..CD-18 still open.
