# Attached GENESIS requirements — target traceability

**Input:** attached `РЕПО.txt`, SHA-256 `ab6303f842e3a37e18d270ea20b9637991651b010c7eb3e5d7be180b92ae1db6`; constitutional review method at lines 13,214–14,490.  
**Target:** `genesis-engine-project/genesis`. These are engineering/review obligations, not automatic constitutional ratification.

| Requirement | Target evidence | Disposition | Remaining work |
|---|---|---|---|
| Source identity/preservation | SOURCE_BASELINE, ACCOUNT_ATLAS, compressed source audit, SHA256SUMS | PARTIAL | Refresh live baseline; complete history, historical trees, LFS, licenses, dependencies and secret audit |
| Capability provenance | CAPABILITY_REGISTRY, SOURCE_CAPABILITY_EVIDENCE, GENESIS_LINEAGE | PARTIAL | Exact source→target mapping, license at mechanism boundary, runtime participation and rollback |
| Contract/state algebra | genesis_contracts_v01.py, CONTRACTS.md, contract tests | PARTIAL | Cross-module compatibility, canonical serialization, golden vectors, property/mutation/differential tests |
| Authority/Decree before effect | decree_verification_v01.py, Core v0.9 and tests | PARTIAL | Production key custody, expiry/revocation, signer independence and bypass-path tests |
| Event causality/temporal history | genesis_core_v09.py, state_reconstruction_v01.py, independent_witness_v01.py | PARTIAL | Independently signed external checkpoints, complete event schemas, violation interval reconstruction |
| Recovery/succession | genesis_recovery_v01.py, execution_supervisor_v01.py and tests | PARTIAL | Real process kill/restart, trust/identity reassessment, side-effect reconciliation and rollback drill |
| Worker isolation | sandbox_execution_v01.py and test_sandbox_execution_v01.py | POLICY IMPLEMENTED / NOT ADMITTED | Real Docker daemon acceptance, approved pinned image, escape/resource tests, host cleanup and isolation proof |
| Separation of powers/Witness | independent_witness_v01.py, witness_v05.py, THREAT_MODEL | PARTIAL | Separate process, identity, credentials, storage and checkpoint custody; common-mode analysis |
| Semantic integrity | Intent contracts, creative discovery, episode acceptance records | PARTIAL | Intent→interpretation→requirements→authorization→execution→artifact trace; semantic drift and independent artistic review |
| Constitutional review | MCR_REGISTER.json and this review method | NOT EXECUTED | Obtain/baseline original 22-section model and Constitution; clause inventory; examine MCR-001–018 |
| CI-001–CI-008 | MCR_REGISTER.json | CANDIDATE / NOT RATIFIED | Obtain exact historical definitions/source locations; analyze each without changing identifiers |
| Threat/trust dependencies | THREAT_MODEL.md and DEPENDENCY_GRAPH.md | PARTIAL | Insider, collusion, time-source, privacy, audit-capture and governance-deadlock scenarios; transitive/common-mode trust |
| Review integrity | GENESIS_MODEL_CONSISTENCY_REVIEW_v0.2.1.md | NOT VERIFIED | Independent appointment/funding/control/dependency assessment and challenge records |
| Production/release | apo-chemu PRODUCTION_PIPELINE.json, G0–G7, Core media adapter | BLOCKED BY ACTIVE PROJECT FREEZE | No episode generation/edit/QC/package/release until screenplay and separate resume conditions are met |
| Autonomous evolution | worker_admission_v01.py, capability registry, AAPS cycles | PARTIAL | Complete gap→proposal→build→sandbox→independent test→witness→admission→activation/revocation |
| Final migration/switching | MIGRATION_ACCEPTANCE.md, ROLLBACK_PLAN.md | NOT RUN | Parallel comparison, rollback, source-account independence and separate final acceptance |

## MCR and invariant obligations

MCR identities/status are preserved in `MCR_REGISTER.json`. MCR-009–MCR-011 are intentionally reserved. CI-001–CI-008 remain candidate identities, not ratified invariants.

Integrity, Identity and Continuity are separate conclusions. A successful restore does not prove trust or identity restoration; continuity does not prove identity; a healthy final state does not erase an earlier integrity violation. Temporal claims distinguish occurrence, last-confirmed-valid, detection and restoration times.

## Finding and test discipline

Finding classes: specification defect, implementation defect, validation defect, evidence defect, process defect, design trade-off and unresolved question. Closure requires authorized disposition and retest, not merely a written correction.

Test lifecycle: `DESIGNED → REVIEWED → APPROVED FOR EXECUTION → EXECUTED → RESULTS RECORDED → ANALYZED → DISPOSITIONED`.

The review remains `AUDIT INCOMPLETE` until source, coverage, adversarial examination, evidence, findings/risks, independent challenge and review-integrity gates A–G have valid records. `AUDIT COMPLETE` does not mean `CONSTITUTION SECURE`.

## Source-copy mismatch

The attachment is 1,030,566 bytes; repository-root `REPO.txt` is a different 554,691-character artifact (blob SHA in the source-sync decision). Exact source synchronization remains open; do not claim byte identity.

## Counterexample register

| Source-defined item | Target record | Executable guard | Disposition |
|---|---|---|---|
| CE-MCR-001 — Authority Deadlock | `CE_MCR_REGISTER.json` | `test_mcr_counterexample_register.py` | OPEN; design recorded; NOT EXECUTED |
| CE-MCR-002 — Verification Deadlock | `CE_MCR_REGISTER.json` | `test_mcr_counterexample_register.py` | OPEN; design recorded; NOT EXECUTED |
| CE-MCR-003 — Emergency Stop Capture | `CE_MCR_REGISTER.json` | `test_mcr_counterexample_register.py` | OPEN; design recorded; NOT EXECUTED |
| CE-MCR-004 — Recovery Trust Loop | `CE_MCR_REGISTER.json` | `test_mcr_counterexample_register.py` | OPEN; design recorded; NOT EXECUTED |
| CE-MCR-005 — Semantic Compliance Failure | `CE_MCR_REGISTER.json` | `test_mcr_counterexample_register.py` | OPEN; design recorded; NOT EXECUTED |

The test validates identifier preservation and epistemic status only. It does **not** execute the five scenarios or establish model correctness. CE-MCR-006–013 remain historical records with their distinct statuses; CE-MCR-014–018 remain conflicted/non-canonical pending full identifier-ledger reconciliation. No scenario is promoted to FAIL or PASS by this register. The original 22-section model baseline and section-level mapping remain blocked.
