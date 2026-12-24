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

## Full migration plan A–J from the attached source

The attached document's unified migration plan (lines 17,240–17,588) defines ten gated phases. Current status is deliberately separated from the existence of documents or code.

| Phase | Source requirement | Current target evidence | Status / exit gap |
|---|---|---|---|
| A — Source-account passport | Exact inventory of all source repos, IDs, branches, tags, releases, history, trees, LFS, workflows, permissions, issues/PRs, licenses and dependencies | `ACCOUNT_ATLAS.md`, `SOURCE_BASELINE.md`, source audit snapshots, 92-repository validator | PARTIAL — live refresh and complete historical/LFS/license/dependency coverage not closed |
| B — Functional audit | Inspect real code, tests, CI, imports, runtime participation, provenance, duplicates and counterexamples across all source repos | Four bounded source-evidence batches, capability registry, source-overlap audit | PARTIAL — 19 pinned capability records do not constitute a full 92-repository functional audit |
| C — Contract design and testing | Canonical Intent, Authority, Decree, Event, Artifact, Evidence, Manifest and Release semantics; compatibility and negative tests | GENESIS contracts v0.1, Core v0.9, adapters and test suites | PARTIAL — cross-source semantic compatibility and complete golden/property/differential suite not established |
| D — New GENESIS Core | Integrate minimum whole mechanism: normative gate, runtime, memory/event journal, worker admission, supervisor, sandbox, Witness and recovery | Core v0.9, Decree verification, state reconstruction, recovery, execution supervisor, fail-closed Docker policy | PARTIAL — real Docker isolation acceptance, independent checkpoint custody and full process/runtime wiring remain open |
| E — Strengthening and deduplication | Select mechanisms by guarantees, tests, runtime participation and rollback; preserve alternatives and lineage | Capability registry, source evidence, provenance, exact overlap audit | PARTIAL — no donor admission yet; full source-account coverage and duplicate resolution remain open |
| F — Full production | Run approved production flow and independently verify real outputs, not synthetic media only | Canonical apo-chemu pipeline, G0–G7, Core media synthetic integration test | BLOCKED — project-wide operational freeze ACTIVE; no production generation/edit/QC/package/release |
| G — Self-expansion | Discover gap → specify worker → build in isolation → independent test → witness → admit → activate/revoke | Worker admission contract, AAPS reconstructed cycle registry, sandbox policy | PARTIAL — autonomous end-to-end capability discovery/admission/revocation not demonstrated |
| H — Autonomous full cycle | One intent enters; planning, authority, execution, evidence, recovery and release produce a verified result | Core pipeline and tests across layers | PARTIAL — end-to-end full autonomy and independent real-world acceptance not demonstrated |
| I — New GitHub home | Transfer only after gates, preserving source and provenance; new-home governance and permissions | Existing `genesis-engine-project/genesis` repository and PR #7 | NOT STARTED as an account/org migration — no new org transfer authorized or performed |
| J — Parallel operation and switching | Parallel comparison, tested rollback, acceptance, and only then controlled switch | Rollback plan and migration acceptance criteria | NOT RUN — no source shutdown or switching performed |

## Non-negotiable migration constraints

- The `rtynbirf` source account and its repositories remain untouched.
- No repository is selected as core by name, age, size or commit count alone.
- No mass copy, deletion, archive, destructive rewrite or transfer before dependency/evidence gates.
- Preserve competing implementations and their provenance until an authorized comparison disposition exists.
- A passing CI or synthetic media run does not establish full production quality.
- The active `apo-chemu` production freeze remains authoritative and blocks production activity.
- No new organization, transfer or source-account shutdown is claimed.

## Review-method internal findings

The attached source also contains IR-001–IR-010 (lines 14,839–14,986). They are preserved in `INTERNAL_REVIEW_FINDINGS.json`. Their corrections are operationalized in `IDENTIFIER_LEDGER.jsonl`, `REVIEW_PROTOCOL_v0.1.md` and `REVIEW_PACKAGE.json`; unresolved authority questions remain open rather than being filled by implementation assumptions.

## Runtime-integrated isolation update

- The fail-closed Docker runner is registered through `sandbox_worker_adapter_v01.py` in the existing `runtime_v06.WorkerRegistry`; this is an adapter to the current runtime, not a second registry.
- Its worker version is bound to image digest, allowlist, limits, output root and caller builder version. External file-path outputs are non-cacheable to prevent stale cache reuse.
- BLOCKED/FAIL/UNKNOWN container outcomes raise `NonRetryableWorkerError`; runtime v0.6 stops after one attempt rather than replaying uncertain side effects.
- Output files are SHA-256 listed and symlinks/special files are rejected. The output root is still external to the durable file-artifact store; custody/retention and real-daemon isolation acceptance remain open.
- MCR method v0.3.0, the JSONL identifier ledger, CE-MCR register and executable review-package validator are present. The constitutional source baseline and independent challenge remain NOT ESTABLISHED / PENDING.


| Release QA subject binding | `distributed_v09.py`, `test_distributed_v09.py` | IMPLEMENTED / CI PENDING | Require explicit QA-output-to-subject mapping and match both artifact ID and SHA-256; independent assessor identity, semantic/artistic correctness and multi-host release custody remain open |


## Distributed release QA subject binding

The release manifest requires an explicit mapping from each required QA output to a required subject artifact. It verifies both the exact artifact ID and SHA-256, records the mapping and attested values in the manifest, and rejects a missing subject without raising an unhandled exception. Disabling required QA while naming required QA outputs is a contract error. This proves subject binding, not assessor independence or artistic/semantic correctness.


## Temporal criteria / IR-004 implementation update

`temporal_integrity_v01.py` provides event-time criteria selection, monotonic effective-time/version enforcement, incomplete-observation UNKNOWN handling, and immutable hash-chained assessment receipts. Tests are `test_temporal_integrity_v01.py`. This is implementation evidence for the temporal assessment primitive only; it does not close source-specific constitutional review, establish the original model baseline, or provide independent external checkpoint custody.
