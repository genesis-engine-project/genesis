# Architecture adoptions — 2026-12-24

**Decision:** [DEC-20261224-01](../decisions/DEC-20261224-01_MEMBRANE_LEASE_RECONCILE.md)  
**Status:** architecture target; not a claim that all modules are fully implemented.

## Formula (binding for maps and CORE)

> One intention → one real, independently verified result,  
> only if:  
> (1) Authority and Capability live under a **Verification Lease**,  
> (2) **Witness** is a membrane, not a conveyor step,  
> (3) branches are preserved via **Fixed-Point Reconcile** (H_до ⊆ H_после),  
> (4) every block carries **status + SHA + verdict** when readiness is claimed.

## Module map (logical)

| # | Module | Role | Annotation rule |
|---|--------|------|-----------------|
| 1 | Intent / Meaning | Interpret objective, constraints, acceptance | status + evidence |
| 2 | Decree + Authority | Normative scope + signed decision | lease-bound |
| 3 | Planner / Compositor | Minimal sufficient DAG | status + evidence |
| 4 | Runtime | Workers, sandbox, resources | status + evidence |
| 5 | Events / State | Hash-chained journal | status + evidence |
| 6 | Artifacts | Content-addressed store | status + evidence |
| 7 | Evidence | Claims bound to subject hash | status + evidence |
| 8 | **Independent Witness (membrane)** | Continuous independent check; may STOP | not a stage |
| 9 | Release Gate | Publish only on all PASS + valid authority | lease + witness |
| 10 | **Fixed-Point Reconcile** | x*=T(x*), Ψ, H_до ⊆ H_после | status + evidence |

Cross-cutting: Policies & Integrity, Contracts & Provenance, Observability & Audit, Capability Admission / Evolution.

## What we deliberately did not adopt

- Another generic agent orchestrator as the core.
- Self-certifying generators.
- Silent history rewrite.
- Tool-list authority without effect scope (effect-scoped authority remains a strengthening target).

## Agent instructions

- Do not mark implementation PASS without SHA/run evidence.
- Do not place Witness solely as step-after-artifacts in new diagrams without also showing the membrane.
- Prefer additive versioned docs; do not rewrite past assessments under new criteria.
- Red CI blocks the next wave (GENESIS_DECISIONS §6).
