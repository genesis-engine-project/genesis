# Protohuman Reality Check 001

**Date:** 2026-12-27  
**Status:** PROPOSED — planning package only; not an approved protocol, registered study, runtime contract, or authorization to execute.  
**Owner domain:** AAPS Research / GENESIS  
**Related research:** [RI-011 — Autonomous Research & Discovery Intelligence](../RI-011_autonomous_research_intelligence.md)  
**Related implementation proposal:** PR #195 — Protohuman GENESIS workload (Draft; not merged).

## Executive decision

Run one bounded, evidence-first readiness and three-attempt cycle-design initiative before adding further research infrastructure. Its purpose is to determine whether the existing GENESIS/AAPS mechanisms can support one faithful, independently reviewable three-attempt cycle under the already-frozen Protohuman v1.2 K2+ protocol.

This initiative does **not** attempt to prove Protohuman, validate its theory, or certify the current software as production-ready. It tests the chain of custody, procedural feasibility, evidence handling, role separation, and ability to preserve inconclusive or negative outcomes.

The work is deliberately located under `AAPS/research/`, adjacent to RI-011 and the existing mechanism-inventory/reuse audits. It is not placed in `GENESIS/production/`, a cycle registry, or a canonical protocol directory because the work is still a proposal and must not imply production authority.

## Why this location and framing

Repository evidence changes the appropriate next step:

- RI-011 is explicitly **PROPOSED**, not an approved cycle specification.
- `AAPS/architecture/research_to_runtime_readiness.v0.1.0.json` explicitly says a research dossier is not implementation evidence, source owners retain verdict authority, reuse precedes building, and no autonomous production action is authorized by the map.
- PR #195 is an open Draft against `main`; it is not an accepted runtime integration.
- The frozen Protohuman v1.2 K2+ materials remain controlling. The latest Observer-A preliminary assessment is recorded in closed, unmerged PR #205: attempt 1 (W3C) is exploratory because search preceded a valid boundary record and screening was contaminated; attempts 2–3 (IETF and OSMF) do not establish prospective preregistration or complete search exhaustion. The joint result is preliminary/inconclusive under frozen §11.1; no protocol-level K2+ pass or fail is claimed. This package is a readiness/prototype track, not a fourth attempt or replacement for any of those attempts.
- A prior role-boundary breach involving premature external search is recorded in accountability material. The new design must make role contamination visible and must not relabel self-audit as independent review.

Therefore the correct artifact is a **research plan + prototype requirements + staged roadmap**, with no runtime write authority.

## Latest implementation challenge

The full repository CI at PR #206 HEAD passed: **2,247 tests and 68 subtests**. A subsequent static challenge of the synthetic harness is recorded in [IMPLEMENTATION_CONTRADICTION_002.md](IMPLEMENTATION_CONTRADICTION_002.md). It identifies six gaps, including a misleading AT-10 test, mandatory checks disconnected from adjudication, caller-asserted provenance booleans, and the absence of an end-to-end evidence-bundle reconstruction test.

Consequently, a green repository test suite is not treated as proof that the prototype is protocol-faithful. The current readiness status remains **NOT READY FOR LIVE EXECUTION**.

## Objective

Produce a defensible go/no-go decision for one first three-attempt K2+ cycle, and, only if all gates pass, a complete, traceable pilot evidence package.

### Success means

1. The frozen protocol and source corpus are identified by immutable references and hashes.
2. Every existing GENESIS/AAPS mechanism is mapped to a source owner, contract, evidence of implementation, or explicit gap.
3. No parallel mechanism is built where a source-owned mechanism can be reused.
4. Role separation, prior exposure, candidate selection, exclusions, timestamps, and deviations are auditable without pretending self-reports prove real-world behavior.
5. The prototype can represent PASS, FAIL, INCONCLUSIVE, SKIPPED, and UNAVAILABLE distinctly.
6. A pilot can be stopped safely and its raw records preserved.
7. A reviewer who did not design or execute the pilot can reconstruct what happened and challenge the conclusion.

### Non-goals

- Proving or disproving the complete Protohuman theory from one pilot.
- Rewriting the frozen protocol during execution.
- Promoting RI-011 to an approved autonomous runtime.
- Creating another generic research orchestrator, evidence ledger, task graph, or quality gate.
- Treating CI success, schema validity, hash consistency, or agent agreement as empirical validation.
- Claiming human independence or identity from a declared actor ID alone.
- Automatically merging code, changing production canon, or authorizing external participants.

## Workstreams

| ID | Workstream | Deliverable | Exit condition |
|---|---|---|---|
| W0 | Baseline and provenance | Frozen input register | Exact protocol, corpus, versions, hashes, owners and authority are recorded |
| W1 | Reuse-first architecture audit | Capability-to-owner matrix | Every requirement maps to an existing owner, a justified gap, or an unresolved question |
| W2 | Protocol and role-boundary review | Adversarial review record | Contamination, selection, blinding, deviations and stop rules are testable |
| W3 | Minimal prototype | Non-authoritative, read-only research case | One synthetic end-to-end case preserves states and provenance |
| W4 | Independent readiness review | Reviewer report | Reviewer can reproduce the audit and identify unresolved risks |
| W5 | Pilot authorization package | Go/no-go dossier | All preconditions are met; authorization remains with designated human authority |
| W6 | Bounded pilot and closeout | Evidence package and decision record | Pilot executed under frozen protocol or explicitly recorded as not executed |

## Decision gates

- **G0 — Baseline frozen:** source materials and authority boundaries are immutable and traceable.
- **G1 — Architecture fit:** reuse-first mapping is complete; no unsupported runtime claims remain.
- **G2 — Protocol feasibility:** the frozen K2+ procedure can be executed without silently changing roles or criteria.
- **G3 — Prototype integrity:** synthetic tests demonstrate correct state, provenance, and failure handling.
- **G4 — Independent readiness:** a reviewer outside the design/execution chain approves readiness or lists blockers.
- **G5 — Human authorization:** the responsible human authority explicitly authorizes a bounded pilot. No agent or CI job can satisfy this gate.
- **G6 — Pilot closeout:** raw evidence, deviations, limitations, and result state are preserved. No automatic theory promotion follows.

A failed gate means HOLD or REWORK, not an automatic waiver.

## Governance and role separation

The design team may prepare materials, inspect repository evidence, write code, and run synthetic tests. It may not impersonate Observer A, Observer B, a participant, or an independent reviewer.

For any real pilot:
- The human authority appoints named roles and confirms eligibility.
- Observer B's prior exposure is assessed and recorded before candidate selection.
- Observer A's selection actions and the candidate universe are captured with enough provenance to permit challenge.
- Screening and analysis materials are separated according to the frozen protocol.
- The independent reviewer must not have authored the implementation or performed the screened/analytic steps being reviewed.
- Any role conflict, prior exposure, missing record, or procedural deviation is surfaced; it is not silently repaired after the fact.

A declared ID, timestamp, signature, or hash proves only the corresponding record property unless a separately specified mechanism establishes more.

## Measurement and reporting

Report separately:
- protocol/document readiness;
- software/prototype readiness;
- operational readiness;
- actual execution status;
- empirical outcome;
- independent reproducibility status.

Never collapse these into one percentage or one PASS. A pilot that was not run is **NOT RUN**, not 0% empirical success and not a negative scientific finding.

## Immediate next actions

1. Complete W0 and W1 against `main`, not only against the PR #195 branch.
2. Reconcile PR #195 with source-owned GENESIS/AAPS contracts; retain Draft status until the reconciliation is complete.
3. Have a methodologist not involved in the implementation conduct W2/W4.
4. Build only the smallest synthetic prototype needed to test the chain.
5. Do not recruit, select, or contact pilot participants until G0–G5 are satisfied.

## Source anchors

- `AAPS/research/RI-011_autonomous_research_intelligence.md`
- `AAPS/architecture/research_to_runtime_readiness.v0.1.0.json`
- `AAPS/research/AAPS-MI-006_integration_contract_adapter_engineering.md`
- `AAPS/research/AAPS-MI-007_runtime_verification_first_end_to_end_integration.md`
- `AAPS/research/AAPS-MI-009_artifact_ownership_interface_contract_mapping.md`
- `AAPS/research/AAPS-MI-010_quality_intelligence_reuse_coverage_audit.md`
- `AAPS/research/AAPS-MI-011_genesis_observation_evidence_integration.md`
- `corpus/Проточеловек/Пакет документов испытательного цикла.md`
- `accountability/records/2026-12-27-protohuman-chain-boundary-audit.json`

See [prototype requirements](PROTOTYPE_SPEC.md) and [roadmap](ROADMAP.md).
