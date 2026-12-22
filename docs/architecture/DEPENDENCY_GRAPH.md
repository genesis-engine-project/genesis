# DEPENDENCY_GRAPH — observed runtime and source dependencies

**Status:** evidence-labelled partial graph. It is not a complete account-wide graph and must not be treated as an executable schedule.

## Current target runtime graph

```mermaid
flowchart TD
  Intent[intent_runtime_v08] --> Planner[planner_v06]
  Planner --> Runtime[runtime_v06]
  Runtime --> Engine[engine_v0_2]
  Runtime --> Registry[ArtifactRegistry + JSONL journal]
  Pipeline[genesis_pipeline_v07] --> Planner
  Pipeline --> Runtime
  Pipeline --> Media[media_adapters_v07]
  RealVideo[real_video_runtime_v08] --> Media
  RealVideo --> ProductionEngine[GENESIS real_video_engine.py]
  RealVideo --> FinalQA[FinalMasterQAWorker]
  VisualQA[visual_qa_v09] --> Media
  Distributed[distributed_v09] --> Runtime
  Distributed --> SQLite[SQLite WAL + shared filesystem]
  Witness[witness_v05] --> Engine
  Witness --> Meta[meta_operator]
```

## Source integration boundaries

```mermaid
flowchart LR
  AAPS[Target AAPS adapters] -->|read-only observation| ProductionManifest[GENESIS production manifest]
  CommonsAdapter[commons_taskgraph_adapter.py] -->|schema adapter; no execution| Commons[COMMONS TaskGraph pinned API]
  SingulyarAdapter[singulyar_intent_adapter.py] -->|human review envelope only| Singulyar[SINGULYAR contract]
  Donors[Other source repositories] -.->|candidate only; no automatic import| Target[GENESIS target]
```

## Evidence-backed edges

| Edge | Evidence | Meaning / limit |
|---|---|---|
| `intent_runtime_v08 → planner_v06 → runtime_v06` | Imports and `test_intent_runtime_v08.py` | One-call intent execution; no cryptographic authority layer |
| `genesis_pipeline_v07 → planner_v06/runtime_v06/media_adapters_v07` | Imports and `test_genesis_pipeline_v07.py` | Manifest-driven synthetic media pipeline and final artifact gate |
| `real_video_runtime_v08 → media_adapters_v07` | Imports and `test_real_video_runtime_v08.py` | Real production engine worker and separate final-master QA; production remains gated |
| `visual_qa_v09 → media_adapters_v07` | Imports and `test_distributed_v09.py` / visual QA tests | Pixel-statistical QA, not aesthetic or semantic acceptance |
| `distributed_v09 → runtime_v06` | Imports and distributed runtime tests | Multi-process coordination on one shared filesystem, not demonstrated multi-host |
| `witness_v05 → engine_v0_2/meta_operator` | Imports in `witness_v05.py` | Witness has independent check logic for selected properties but shares imported primitives; independence is scoped, not absolute |
| `commons_taskgraph_adapter → COMMONS` | Adapter + MI-007 pinned integration test record | Read-only graph construction; does not transfer COMMONS runtime ownership |
| `singulyar_intent_adapter → SINGULYAR` | Adapter source and tests | Review intent only; no transport, consent or release grant |

## Prohibited inferences

- A graph edge reconstructed from a registry is not an executable dependency until its contract and call path are verified.
- A module's presence is not proof that a run uses it.
- A CI pass is not proof of system-level or artistic correctness.
- A shared import or hash primitive can create common-mode failure between producer and witness.
- No global fixed DAG is imposed on the creative process; this graph describes code/runtime dependencies only.

## Missing graph dimensions

Call graph coverage, non-default branch dependencies, data schema compatibility, shared failure domains, secret/authority dependencies, worker deployment topology and rollback dependencies remain `PARTIAL` or `UNKNOWN`.

## Source-code observations from the first capability audit (2026-12-22)

The following edges are source-pinned observations, not admitted runtime dependencies. Full records, source commits, Git blob SHAs, license-file SHAs and test references are in `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json`.

| Source mechanism | Observed code-level edge / property | Admission boundary |
|---|---|---|
| `polymath-os/runtime/src/singulyar_runtime.py` → `decree_log.py` | Runtime checks Decree before policy only when a DecreeLog is attached. `set_decree_log(None)` is supported and the source integration test expects the Intent to reach CONFIRMED without a DecreeLog. | Direct adoption is BLOCKED for a mandatory-Decree target. An adapter must make missing Decree state fail closed. |
| `commons/blood/journal.py` → `blood/envelope.py` | Append-only envelope journal; idempotency; `prev_id` ordering and `prev_sha256` content links; `seal/verify` can compare an externally retained anchor. `resume.py` reconstructs only recorded trace facts. | Candidate for differential replay and journal tests. Anchor custody remains external; envelope imports `jsonschema`. |
| `commons/brainstem/sandbox.py` → `blood/journal.py` | `Sandbox.propose` records an unverified hypothesis with no execution authority. | Not an OS/process sandbox and must not satisfy worker-isolation requirements. |
| `nemoy-svidetel/nemoy_witness.py` → `branch_reconciliation.py` | Producer and checker are imported from the same source module. Dossier verification checks structural/hash properties; its own note says it does not re-decide truth. Ledger links use 12 hex characters and a fixed in-code anchor. | Useful witness workflow candidate, but not a sole independent release authority or external checkpoint. |
| `cell-rs/src/lib.rs` → SHA-256 / byte-chain verification | Separate Rust implementation and test path can serve as a second-language checker for byte-chain primitives. JSON event-envelope canonicalization is explicitly outside its current scope. | Candidate for cross-language golden vectors, not a complete event/Witness implementation. |
| `agryp/src/agryp.c` → process spawn / restart / namespaces | Implements process lifecycle and resource-control mechanisms. If namespace clone fails, it logs `jail-skip`, clears jail flags and retries with `fork()`. | Not admissible as a fail-closed isolation boundary until requested isolation failure blocks worker start. |

### Discovery boundary

- Six source capability records have code paths, commit pins, blob pins, repository-level license pins and test/workflow references.
- This is a bounded first batch, not six accepted donors and not a complete audit of 92 repositories.
- No source repository was modified and no donor code was copied in this discovery increment.
- The target's own execution and production edges above remain as previously documented; candidate source edges do not silently become target dependencies.
