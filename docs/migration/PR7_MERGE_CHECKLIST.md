# PR #7 merge checklist — implement-agreements-wave-1

**PR:** https://github.com/genesis-engine-project/genesis/pull/7  
**Head (at checklist authoring):** see PR page  
**Base:** main

## Automated (observed)

- [x] agent-pr-gate success
- [x] selftest success
- [x] source-drift success
- [x] genesis-read-only-contract success
- [x] validate-reconstruction success
- [x] production-contract success
- [x] catalogue-and-orchestration-contract success
- [ ] human re-confirm exact-head `genesis-v05-watch` on final SHA before merge

## Content gates

- [x] GENESIS_CONSTITUTION.md present on branch
- [x] CONTRACTS / LINEAGE / CAPABILITY_REGISTRY / THREAT_MODEL present
- [x] MIGRATION_ACCEPTANCE / ROLLBACK / KNOWN_LIMITATIONS present
- [x] MCR docs + identifier ledger present on branch
- [x] Explicit PARTIAL/UNKNOWN/BLOCKED language retained (not silently upgraded to PASS)
- [ ] Human review of Constitution status language (operational baseline ≠ ratification)
- [ ] Human review of non-claims in issue #7 body still accurate after merge

## Post-merge

- [ ] Enable `main` branch protection + required checks
- [ ] Do not treat merge as production release authorization
- [ ] Do not modify `rtynbirf` sources
- [ ] Publish SHA drift note (see `SHA_DRIFT_NOTE_2026-12-22.md`)

## Explicit non-merge reasons (if any remain)

- Missing human review
- Any required check red on final head
- Intent to change production pause policy without recorded decision
