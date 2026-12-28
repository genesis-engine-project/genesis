# GENESIS ENGINE — Organism Map (2026-12-27)

**Status:** evidence-labelled working baseline; not a declaration of production readiness.  
**Base:** `main` at `f0e24133126dfafaacde215d5a4fa93b5679435ed037206728d47859daa33ddb`.  
**Repository tree:** 1,430 entries; recursive Git tree response was not truncated.  
**Production posture:** HOLD / ACTIVE PROJECT FREEZE. This document does not authorize production work.

## 1. Purpose

This is the current navigation and integration view for the GENESIS ENGINE repository. It consolidates and points to existing inventories and maps; it does not replace them or create a competing architecture.

The governing objective remains:

`INTENT → VERIFIED RESULT`

One creative intent should become a reproducible, independently verified final film, with causal history and evidence. A successful unit test, a released legacy episode, or a sandbox candidate is not by itself proof of that end-to-end capability.

## 2. Existing maps that must be reused

The repository already contains substantial ecosystem and dependency work. Do not recreate it:

| Existing asset | What it already provides | Boundary / remaining limitation |
|---|---|---|
| `AAPS/research/AAPS-MI-005_ecosystem_capability_integration_map.md` | Ecosystem topology, ownership boundaries, candidate systems and federation principle | Bounded inspection; not a full live audit of all source repositories |
| `AAPS/research/AAPS-MI-008_production_dependency_graph_cross_system_data_flow.md` | Evidence-labelled production dependencies and cross-system data-flow baseline | Reconstructed edges are not all canonical executable dependencies |
| `AAPS/architecture/ecosystem_capability_reuse_map.v0.1.0.json` | Machine-readable capability ownership/reuse records | Scoped baseline; individual candidates still require admission evidence |
| `AAPS/architecture/production_dependency_graph.v0.1.0.json` | Dependency-only graph with execution authority disabled | Not an executable schedule |
| `AAPS/architecture/research_to_runtime_readiness.v0.1.0.json` | Research-to-runtime readiness records | Must be reconciled with current code and live tests |
| `AAPS/research/AAPS-MI-007_runtime_verification_first_end_to_end_integration.md` | First runtime integration verification and gaps | Read together with later integration and Core evidence |
| `AAPS/research/AAPS-MI-009_artifact_ownership_interface_contract_mapping.md` | Artifact ownership and interface-contract mapping | Verify each contract against current callers and producers |
| `AAPS/research/AAPS-MI-012_evidence-labelled_capability_reuse_and_gap_disposition.md` | Reuse decisions and gap disposition | Not a substitute for current runtime proof |
| `docs/architecture/DEPENDENCY_GRAPH.md` | Current target dependency/trust graph | Review its revision and claims before changing topology |
| `docs/migration/MIGRATION_ACCEPTANCE.md` | Migration gates A–J and acceptance conditions | Several gates remain partial, blocked or not run |

## 3. Logical organism map

This map separates creative meaning, orchestration, execution, media, assurance and release. Arrows below are intended data/control relationships; they are not all proven runtime call edges.

```mermaid
flowchart TD
  I[Intent / Decree / Authority] --> C[Creative Intelligence & Discovery]
  C --> O[Process Ontology / Contracts]
  O --> P[Planner / DAG]
  P --> K[GENESIS CORE]
  K --> R[Runtime / Supervisor]
  R --> W[Admitted Media Workers]
  W --> A[Artifacts / Final Master]
  A --> Q[Independent Witness & Domain QA]
  Q --> E[Evidence Bundle / Run Manifest]
  E --> G[Final Artifact & Release Gate]
  G --> V[Verified Result]
  K -. event journal .-> E
  R -. recovery / state .-> E
  C -. intent interpretation .-> E
```

### 3.1 Component inventory and current evidence

| Organ | Located implementation / evidence | Current conclusion |
|---|---|---|
| Creative Intelligence | `creative_discovery_v10.py`; AAPS domain research under `AAPS/research/` | Creative Discovery is an identified implementation; audit describes it as an island not yet integrated into the main contour. Do not claim a complete creative intelligence system. |
| Process Ontology | Process/catalog and contract modules; AAPS cycle registry and production gate definitions | Multiple ontologies/namespaces exist. AAPS cycle IDs, GENESIS product IDs and G0–G7 gates must remain distinct. |
| Planner / DAG | v0.6 planner/runtime; COMMONS TaskGraph read-only adapter and tests | Generic graph math has a candidate owner; reconstructed AAPS graph is not an executable production schedule. |
| GENESIS CORE | `genesis_core_v09.py`; `docs/architecture/GENESIS_CORE_V09.md` | PARTIAL. Decree/Authority checks, journal, artifact store, Witness and evidence bundle are documented and tested. |
| Runtime / Supervisor | v0.6–v0.9 runtime, supervisor and recovery modules | Capabilities exist; full production wiring, process-kill/restart and side-effect reconciliation remain open. |
| Media Workers | `genesis_pipeline_v07` and media adapters; production project assets and validators | Media pipeline can be called from Core in sandbox. This does not admit production execution. |
| Independent QA / Witness | `independent_witness_v01.py`, media witness tests, project QC reports | Independent code path exists. Same-process execution is not a separate trust domain; semantic/editorial/artistic/rights QA remains distinct. |
| Final Artifact | EP001/EP002 release trees, masters, QC reports and SHA256SUMS | Historical project artifacts exist. Their existence does not prove a new intent-to-master run through Core. |
| Evidence & Provenance | hash-chained JSONL, Evidence Bundle, Run Manifest, SHA-256 records, external-checkpoint interface | Partial. External checkpoint custody and production key lifecycle are not deployed. |

## 4. Important ownership boundaries

- AAPS is the animation-production control plane and integration policy owner; it is not a duplicate owner of every donor engine.
- The `apo-chemu` tree is a project-specific production contour, not the whole GENESIS architecture.
- COMMONS TaskGraph is the selected candidate owner for generic DAG mathematics; use the existing adapter and preserve its read-only boundary until separately admitted.
- POLYMATH OS is a candidate execution/agent substrate, not creative authority by default.
- SINGULYAR provides human-intent/consent patterns; do not silently treat an adapter as full transport or authorization.
- Source repositories and the `rtynbirf` account remain preserved. This PR changes only the target repository branch.

## 5. Production freeze and release semantics

The current Core document states that `execute_genesis_media` registers `genesis_pipeline_v07.run_pipeline` as a worker, but only `mode="sandbox"` is executable. Production mode is hard-blocked while the project pause is active. A sandbox candidate is not a canonical production release.

The project pipeline manifest is currently version 1.9. Its rules explicitly distinguish artifact PASS from human sign-off and require external sign-offs; null sign-off is not replaced by an internal PASS. G0–G7 remain the project production gates.

The traceability and migration documents classify production/release as blocked by the active project freeze. No generation, editing, QC, packaging or release for a new production run is authorized by this map.

## 6. What is proven vs not proven

**Documented / test-backed at the referenced revisions**
- Core v0.9 validates Decree and Authority before execution.
- Event journal is hash-chained; artifacts are content-addressed.
- Witness independently rechecks journal/artifact hashes and media master streams/duration.
- Synthetic H.264/AAC sandbox media tests exist.
- Missing checkpoint holds release; production media mode is blocked.
- AAPS/COMMONS read-only TaskGraph adapter has a recorded CI success in MI-008.

**Not established by those facts**
- One real creative intent traverses every subsystem and creates a new production master through Core.
- Production signing/key lifecycle and independent external checkpoint custody are deployed.
- OS-level isolation is accepted; Core explicitly says path confinement is not an OS process/network/credential sandbox.
- Process-kill/restart recovery and controlled side-effect reconciliation are demonstrated.
- Independent semantic, editorial, rights and artistic QA all pass on a new end-to-end run.
- Production freeze has been formally lifted by the required authority.

## 7. Audit method for future updates

Every edge in the organism map must be labelled as one of:
- `CODE_CALL` — caller and callee are verified in code at pinned revisions;
- `CONTRACT` — versioned interface/schema exists and compatibility tests pass;
- `CI_OBSERVED` — named workflow/job/run observed passing at a pinned commit;
- `ARTIFACT_LINEAGE` — producer/consumer relationship supported by manifests or provenance;
- `PROPOSED` — intended relationship, not yet runtime-proven;
- `UNKNOWN` — evidence insufficient.

Never promote `PROPOSED` or `UNKNOWN` to integrated based on naming, directory placement, documentation or a green unrelated CI run.

## 8. Next controlled action

Use the companion `INTEGRATION_GAP_REGISTER_2026-12-27.md` to close the highest-impact gaps in dependency order. First inspect and reconcile the existing integration artifacts, then perform non-production tests. Production readiness remains HOLD until the project owner/authorized signatories satisfy the existing resume conditions and the release gates.
