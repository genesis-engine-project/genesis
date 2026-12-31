# RC001 Reuse-First Source Audit 001

**Date:** 2026-12-27  
**Baseline:** repository `main` at the source file revisions cited below  
**Status:** SCOPED SOURCE INSPECTION — NOT A COMPLETE ECOSYSTEM AUDIT  
**Authority:** source owners retain their contracts and verdicts; this document is non-canonical.

## Executive finding

GENESIS/AAPS already contains a reusable read-only evidence observation path. The next prototype must compose or fixture that path rather than invent a second generic evidence ledger, event-integrity framework, production gate engine or scheduler.

The existing path does **not** implement the Protohuman three-attempt K2+ research lifecycle. No inspected artifact demonstrates attempt pre-registration, candidate-universe selection, role/exposure enforcement, screening-to-analysis release, K2+ adjudication or the corpus §11 joint aggregation. Those are research-specific requirements still needing a minimal synthetic harness or explicit source-owner mapping.

## Verified source inventory

| Capability | Existing source | What is actually evidenced | RC001 disposition |
|---|---|---|---|
| GENESIS project gates and acceptance | `GENESIS/production/apo-chemu/PRODUCTION_GATES_G0_G7.md`; `PRODUCTION_VALIDATOR.py` (identified by MI-010) | GENESIS owns project-specific gates and validation; PASS is not equivalent to human signoff | Reuse read-only references; do not copy/redefine gate rules |
| Pipeline observation normalization | `AAPS/integrations/genesis/read_only_adapter.py` | Validates `genesis-production-pipeline`, normalizes products/gates, marks mode read_only and preserves source evidence references | Reuse as observation adapter where source manifest is appropriate |
| Evidence presence/fingerprinting | `AAPS/integrations/genesis/verify_manifest_evidence.py` | Read-only path resolution within repository root; computes SHA-256 for present evidence and records missing/empty references | Reuse for file integrity/presence only; hashes do not prove semantic truth or completeness |
| Joined observation snapshot | `AAPS/integrations/genesis/build_aaps_snapshot.py` | Joins normalized observation and evidence audit against one manifest fingerprint; checks referenced product IDs | Reuse snapshot composition pattern; do not treat it as a case ledger |
| Snapshot contract | `AAPS/integrations/genesis/aaps-genesis-integration-snapshot.schema.json` | Requires read_only mode and explicit authority invariants | Preserve the contract; do not extend it silently for Protohuman case semantics |
| Adapter/snapshot tests | `AAPS/integrations/genesis/test_read_only_adapter.py`, `test_verify_manifest_evidence.py`, `test_build_aaps_snapshot.py` | Existing tests cover source normalization, evidence audit and snapshot composition | Run/reuse as upstream regression tests; not substitutes for RC001 fixtures |
| Generic DAG mathematics | `AAPS/integrations/commons_taskgraph_adapter.py` and its tests | Existing COMMONS taskgraph adapter; MI-016 says keep DAG math in COMMONS and source-specific execution owner is not selected | No new generic DAG engine; no executor selection implied |
| Research workflow concept | `AAPS/research/RI-011_autonomous_research_intelligence.md` | Proposed Observe→Research→Compare→Hypothesize→Experiment→Evaluate→Decide→Integrate→Monitor process and artifacts | Conceptual guidance only; not an approved runtime or executable contract |
| Artifact ownership boundary | `AAPS/research/AAPS-MI-009_artifact_ownership_interface_contract_mapping.md` | GENESIS owns source artifacts/approvals; AAPS owns mapping/adapter, not source acceptance | Preserve source ownership |
| Quality/evidence reuse boundary | `AAPS/research/AAPS-MI-010_quality_intelligence_reuse_coverage_audit.md` | GENESIS gates/validator own project acceptance; POLYMATH OS is a candidate owner for proven-audit pattern; SINGULYAR owns consent-aware communication | No copying donor schema or claiming integration without contract/license/runtime review |
| Read-only evidence integration | `AAPS/research/AAPS-MI-011_genesis_observation_evidence_integration.md` | Documents successful joined snapshot, its limits and CI artifact publication | Strongest existing integration candidate; scope remains observation-only |

## Research-specific gap analysis

| RC001 requirement | Existing implementation evidence | Decision |
|---|---|---|
| Frozen protocol identity, version, hash and authority reference | Snapshot records source manifest path/hash; not Protohuman protocol binding | Minimal case wrapper needed; keep corpus source-owned |
| Three pre-registered attempts A1–A3 and distinct discovery conditions | No inspected runtime contract for attempt register or channel-lineage equivalence | Research-specific synthetic model needed |
| Candidate universe and deterministic selection/tie-break | No verified owner found in inspected files | Research-specific fixture/harness; no claim of ecosystem-wide absence |
| Role assignments and prior exposure restrictions | No verified runtime enforcement found in inspected files; corpus itself records B's known exposure and §8.2 restrictions | Model as explicit declarations/constraints; no identity or independence claim |
| Screening/analysis release barrier | Existing read-only adapter is not a screening gate | Research-specific state transition needed |
| K2+ four-limb adjudication and T1/T2/T3 coding | No verified implementation found in inspected files | Keep source-native rule in a pure, testable function only after source conformance review |
| Archive coverage and prior approval search | Evidence audit checks referenced files, not semantic coverage of approval archives | Coverage register is research-specific; do not infer absence from file hashes |
| Three-attempt aggregation under corpus §11 | No verified owner found in inspected files | Pure deterministic aggregation function; exact table copied from frozen source |
| Append-only case event journal | Existing adapter and snapshot are immutable/read-only outputs, not a general case event store | Do not build until need is demonstrated; first assess whether Git commits + deterministic bundles suffice |
| Independent reconstruction and clean replay | Existing tests and snapshot build are reusable patterns | Add RC001-specific deterministic replay tests; no claim of human independence |

## Proposed minimum architecture (synthetic only)

1. **Input binding:** reference the frozen corpus and protocol by repository path, commit/blob and digest. Never copy or mutate canonical source files.
2. **Research-cycle record:** exactly three attempt slots A1–A3, pre-registered before execution.
3. **Attempt record:** discovery conditions, shared dependencies, candidate/search boundary, screening result, analysis release, source-native outcome and deviations.
4. **Rule functions:** deterministic pure functions for K2+ predicate and §11 aggregation, tested against synthetic fixtures. Do not embed new normative interpretations.
5. **Evidence bundle:** immutable JSON/Markdown output with source refs, hashes, limitations and event chronology. Reuse the existing AAPS snapshot pattern where its contract fits; do not force research semantics into the GENESIS production schema.
6. **Replay:** clean-checkout replay of synthetic fixtures; normalized output comparison.
7. **Human boundary:** no participant data, live search, participant contact, protocol mutation, production writes or authorization transitions.

## Explicit non-goals

- No second GENESIS gate engine.
- No second generic evidence store or DAG engine.
- No copied POLYMATH OS proof ledger or SINGULYAR communication adapter.
- No new identity, observer-independence or completeness verifier.
- No production/runtime integration or CI mutation.
- No live K2+ execution.

## Audit limitations

This pass inspected the exact files listed above plus the AAPS research-to-runtime readiness map and RI-011. It did not inspect every repository, all production projects, every donor implementation, dependency licenses, or hidden/private archives. “No verified owner found in inspected files” is a scoped unknown, not proof of absence.

## Decision and next gate

**Reuse decision:** reuse the existing read-only AAPS GENESIS observation/evidence snapshot path where compatible; keep GENESIS source verdicts authoritative. Implement only a small, isolated, synthetic RC001 cycle harness for the research-specific lifecycle, after the remaining protocol ambiguities are dispositioned.

**Current gate:** architecture fit is PARTIALLY MAPPED, not passed. The source-owned GENESIS observation contract is verified; research-specific case lifecycle remains a demonstrated gap in the inspected sources. A human source owner must review any proposed semantics before live execution.
