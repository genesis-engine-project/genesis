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

| `sandbox_worker_adapter_v01 → runtime_v06 → media_adapters_v07.BinaryArtifactStore` | Runtime adapter imports, registration tests and content-addressed store verification test | Isolated output files can be published to the existing binary store when explicitly configured; the store is optional and does not prove real Docker isolation or production admission |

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

### Second source comparison batch (2026-12-22)

| Source | Observed code-level result | Consequence |
|---|---|---|
| `singulyar/БИБЛИОТЕКИ/рантайм-намерений/src/singulyar_runtime.py` | Runtime state machine distinguishes UNKNOWN/ABSENT/UNAVAILABLE, verifies postconditions before CONFIRMED, and only fails over on NotExecuted. | Strong runtime semantics candidate; target still requires mandatory Decree/Authority adapter. |
| `singulyar/БИБЛИОТЕКИ/рантайм-намерений/src/sqlite_ledger.py` | SQLite WAL/FULL synchronous, BEGIN IMMEDIATE, chain verification on open, checkpoint/verify_against. It imports hash/canonicalization from the runtime module. | Promising durable ledger design, but not an independent checker; inspected test suite does not exercise SQLiteEvidenceLedger. |
| `runtime-protocol/runtime_protocol.py` | Numerical phase-transition model and GENESIS_EXEC phase demonstration; source explicitly says coefficients are not operationalized on real data and integration is Euler/demo-scale. | Reclassified as a mathematical/research model, not a production execution runtime. |
| `nous/src/lib/ledger.sh` | Full SHA-256 canonical-JSON chain; tests cover append, hash agreement, tamper and deletion. | Useful differential ledger implementation; external anchor is Git history and signature is explicitly deferred. |

The second batch is discovery-only. It changes candidate classification, not runtime dependencies or donor admission. Exact pins and test references are in `SOURCE_CAPABILITY_EVIDENCE.json`.

### Third source comparison batch (2026-12-22)

| Source | Observed code-level result | Consequence |
|---|---|---|
| `task-graph-propagator/propagator_engine.py` | Semiring-based DAG sweep and Kahn order compute reachability, schedule/critical path, shortest path, path count and reliability; damped iteration is used for cyclic mode. | Planning/graph-analysis candidate only; it is not an executor or worker runtime. |
| `cell-swarm/scripts/verify.py` + `handshake.py` | Peer consent is scoped to named methods and expiry; unknown, silent, out-of-scope and expired peers are denied. | Useful pre-execution consent grammar; target Authority/Decree remains authoritative. |
| `cell-swarm/tools/seal_agent_cards.py` → `verify_card_seals.py` | Agent Cards are sealed with a 64-hex SHA-256 chain; the verifier independently reimplements canonicalization/hash and fails closed on broken chain or unsealed card. | Useful independent byte-integrity pattern; no PKI means publisher identity is not authenticated. |
| `polymath-gen/core/orchestrator.py` → `critic.py` | Prompt/generate/critic/refine loop exists, but disabled critic returns score 10/ok and critic exceptions return score 8/ok; orchestrator accepts scores above threshold. | Creative iteration candidate only; critic cannot be final QA until disabled/error paths become UNKNOWN/BLOCKED. |
| `lex-naturae/lex_naturae.py` | Machine-checks artifact hashes, CSV cell values, text excerpts, units, dates and claim structure; explicitly separates evidence checks from truth. | Strong candidate for Evidence validation; it cannot be a truth oracle or semantic release judge. |
| `disciplina-myshleniya/thinking_engine/store.py` → `automaton.py` | SQLite WAL/FULL event store with append-only triggers, full SHA-256 event chain, content-addressed blobs and event-folded finite-state machine. | Candidate for state-replay/context tests; domain automaton is not a generic GENESIS runtime and needs an external anchor. |

The five records are pinned in `SOURCE_CAPABILITY_EVIDENCE.json`. No source code was copied; source repositories remain read-only.


## GENESIS Core v0.9 — implemented execution dependencies

```text
Canonical Intent
  ├─> Decree Verification ─┐
  └─> Authority Decision ─┴─> DAG Planner
                                  │
                                  v
                            Runtime / Workers
                                  │
                    ┌─────────────┴────────────┐
                    v                          v
             Hash-chained Journal       Artifact Registry
                    │                          │
                    └─────────────┬────────────┘
                                  v
                         Independent Witness
                                  │
                       Evidence Bundle + State
                                  │
                    External Checkpoint Adapter
                                  │
                             Release Gate
```

Media path: `GENESIS Core → genesis_pipeline_v07 → media_adapters_v07 → BinaryArtifactStore → final master → independent_witness_v01.verify_media_file (SHA-256 + ffprobe)`.

External checkpoint and signature/key services are interfaces only; production implementations remain ABSENT. Media path is test-only while production pause is active.

### Fourth source comparison batch (2026-12-22)

| Source | Observed code-level result | Consequence |
|---|---|---|
| `polymath-multiagent` | Parallel orchestrator uses `asyncio.gather`; PID1 supervises coroutines with bounded restart/backoff/quarantine; optional Docker runner has strong isolation flags but defaults off and falls back to local RLIMIT when Docker is unavailable. USE strict evidence is opt-in. | Candidate for orchestration, event/evidence and sandbox design only after fail-closed Docker, pinned image and mandatory strict-evidence changes. |
| `factum` | Scheduled external GitHub repository-health witness; 12-hex truncated chain. | Monitoring candidate only, not a release Witness. |
| `lex-domus` | Full SHA-256 chain over data payload, but event metadata (sequence/time/type/note/source) is outside the hash. | Claim FSM candidate only after hashing the complete canonical record and metadata mutation tests. |
| `cell65-host` | Network proxy/Codespaces node and tunnel management. | Reclassified out of generic worker-supervisor capability. |
| `os-forge` | Reproducible OS image/ISO builder. | Reclassified out of process sandbox/worker-supervisor capability. |

Exact source commits, license blobs, code/test/workflow blobs and limitations are pinned in `SOURCE_CAPABILITY_EVIDENCE.json`. These remain discovery records, not donor admission.


## Release QA binding

The distributed release gate now supports explicit QA-output-to-subject mappings. When required, it checks the QA attestation's artifact ID and media SHA-256 against the exact subject artifact in the required-output set. This closes the stale/cross-subject binding gap at the release manifest boundary; verifier independence and semantic/artistic acceptance remain separate claims.
