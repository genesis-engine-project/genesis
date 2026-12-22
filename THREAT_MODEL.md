# GENESIS Threat Model v0.1

## Assets
Intent and semantic constraints; authority/decree material; source code and capability lineage; runtime state; causal journal; checkpoints; artifacts and final masters; evidence; signing keys; release decisions; historical repository content.

## Trust boundaries
1. User intent → parser/planner.
2. Planner → runtime scheduler.
3. Runtime → worker/container/host.
4. Worker → artifact registry.
5. Producer → independent witness.
6. Local journal → external checkpoint store.
7. Evidence bundle → release authority.
8. Source repositories → migration/adaptation boundary.
9. Governance policy → policy evaluator and amendment authority.

## Adversaries and failure sources
Compromised or misconfigured workers; prompt injection in source/docs/assets; malicious dependencies; compromised credentials; confused-deputy authority; producer self-certification; stale or replayed evidence; clock skew; partial writes; process/host termination; storage rollback; hash-chain truncation/replacement; dependency drift; semantic drift; reviewer collusion; accidental destructive migration.

## Required controls
- Least privilege, scoped credentials, secret redaction and rotation.
- Pinned source revisions, dependency digests and reproducible builds where feasible.
- Isolated execution with resource, network, filesystem and time limits.
- Explicit authority checks at every privileged transition.
- Independent verification bound to exact bytes and method.
- External append-only checkpoints and restore drills.
- Idempotency keys and NOT_EXECUTED proof for retries.
- Safe HOLD/UNKNOWN states and emergency stop.
- Immutable source archive; no destructive migration before independent acceptance.
- Adversarial tests for authority escalation, semantic contradiction, evidence replay, journal tampering and identity substitution.

## Risk treatment
Each risk record states likelihood, impact, detection, mitigation, owner, residual risk and evidence. Unassessed risk is UNKNOWN, not LOW.

## Scope limits
This document is a threat model, not proof that controls exist. Controls become IMPLEMENTED only when linked to code, tests and exact-head CI evidence. External trust anchors and key custody require separate operational validation.
