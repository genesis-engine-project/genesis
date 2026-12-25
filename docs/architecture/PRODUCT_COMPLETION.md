# GENESIS Product Completion Loop

**Status:** operational work contract; this file does not grant execution or release authority.
**Introduced:** 2026-12-25
**Canonical integration line:** `main`
**Capability inventory:** `docs/architecture/CAPABILITY_REGISTRY.json`
**Dependency map:** `docs/architecture/DEPENDENCY_GRAPH.md`

## Objective

Increase the count of capabilities that are integrated into the existing GENESIS runtime and independently accepted. Do not optimize for module count, document count, PR count, or nominal completion percentages.

## Execution loop

1. **Observe** — pin the exact target commit, active PRs, CI runs, runtime state and production pause state. A mixed-SHA audit is diagnostic only.
2. **Reconcile** — compare proposed work with the current capability registry, dependency map and open changes. Extend existing records; do not create parallel inventories.
3. **Choose** — select the smallest dependency cut whose completion unlocks the greatest verified end-to-end capability. Record why it outranks alternatives.
4. **Build** — change the existing implementation and wire it through the existing runtime and downstream consumers. Prefer one complete vertical slice over disconnected parallel modules.
5. **Challenge** — run positive, negative, boundary, mutation, failure, retry and recovery tests as applicable. Verify authority, consent, sandbox and rollback boundaries.
6. **Witness** — bind evidence to exact commit SHA, workflow run, artifact digest and verifier. A producer's own assertion is not independent acceptance.
7. **Integrate** — merge only through existing branch protection, CI, accountability and Witness gates. Rebase/reassess if the target base changes.
8. **Learn** — update the existing registry and dependency graph with observed facts, unresolved questions and the next executable step. Never silently promote UNKNOWN.

## Capability acceptance

A capability is `ACCEPTED` only when all applicable dimensions pass:

- implementation exists in the canonical target;
- execution through the actual GENESIS runtime path is demonstrated;
- downstream integration is demonstrated;
- reliability and failure behavior are tested;
- authority/security boundaries are enforced;
- observability provides enough information to diagnose a run;
- every PASS test record pins the full source commit SHA, workflow run reference and subject artifact SHA-256;
- an acceptance record binds that same commit and artifact to distinct producer and verifier identities;
- an independent verifier confirms the evidence.

`PARTIAL`, `UNKNOWN`, `NOT_RUN`, `BLOCKED`, `ABSENT` and `UNAVAILABLE` are valid outcomes. Missing evidence is never interpreted as success.

## Work selection policy

Priority is determined by:
1. safety, authority, data-integrity or release-gate risks;
2. dependencies blocking multiple capabilities;
3. shortest complete vertical slice that exercises the real runtime;
4. operational reliability and recovery gaps;
5. usability and throughput improvements.

Parallelize only independent work packages with explicit file ownership and integration points. Do not create conflicting edits to shared registries, runtime contracts or release gates.

## Current baseline — 2026-12-25

- Baseline target: `80868d990a333f0bdfe66fed970812cdfb88addaf7e3fc24ebac30209638bc22`.
- The capability registry contains 11 records. Their existing implementation labels are PARTIAL; this change adds per-dimension assessment fields but does not upgrade any capability.
- The dependency graph explicitly remains partial: call graph coverage, non-default branch dependencies, data schema compatibility, shared failure domains, authority/secret dependencies, deployment topology and rollback dependencies are not fully established.
- The audit dated 2026-12-24 mixes code and platform snapshots and must not be presented as a single-SHA current audit.
- Existing PRs #165 and #166 and runtime/recovery work must be reconciled before new work touches the same surfaces.
- Production remains paused. Synthetic CI media is not a finished production deliverable, and this program does not lift the pause.

## Required work-package record

Every package must state: capability IDs; exact base SHA; owner; independent verifier; files/surfaces owned; dependencies; expected runtime path; tests; authority/security impact; rollback; acceptance evidence; unresolved risks; and next action.

## Completion rule

A work package is complete only after implementation, runtime integration, tests, independent evidence verification and registry update. A merged PR without those proofs is not a completed capability.
