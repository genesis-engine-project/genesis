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
