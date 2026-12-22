# Provenance — Runtime and recovery capability

- Capability: CAP-RUNTIME-001
- Target implementation: `runtime_v06.py`, `distributed_v09.py`.
- Source candidates: `polymath-os`, `singulyar`, `runtime-protocol`.
- Observed behavior: worker registry, DAG execution, artifact registration, retries, local persistence and shared-filesystem leases.
- Tests: `test_runtime_v06.py`, `test_distributed_v09.py`.
- Status: PARTIAL. Distributed module explicitly scopes coordination to multiple OS processes sharing one filesystem; multi-host deployment is not demonstrated.
- Next: source-level comparison, process-kill recovery, duplicate side-effect and fencing tests, then multi-host transport/store evaluation.

## Source comparison — exact observed candidate (2026-12-22)

- `rtynbirf/polymath-os@19d9530faf1f89b2eeb0136f479d9845c3d5e7f8`: runtime source blob `d367f627fb7021f5d5c82d9198af28528559796d`.
- The source runtime's state algebra and adapter semantics are valuable comparison points: UNKNOWN is distinct from ABSENT/UNAVAILABLE; CONFIRMED requires independent postcondition PASS; adapter failover is restricted to NotExecuted.
- The same source runtime's Decree gate is optional when no log is attached; therefore these runtime properties cannot be transplanted without preserving the target's mandatory authority/Decree invariant.
- The target production/runtime source `rtynbirf/genesis-v05@3e8b99b89b499916337eedcd8e88d0e4cbcffb37` is already represented by imported history; source files `intent_runtime_v08.py`, `runtime_v06.py`, and `genesis_pipeline_v07.py` are pinned in the source evidence register. Imported history does not itself close property acceptance.
- Full pins and evidence: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json`.

## Second source comparison batch (2026-12-22)

- `rtynbirf/singulyar@9aee4e116d8b0497e16d70a4c924dacc26cbee51`: runtime blob `33c6d9c4bf936dd0d3160004addf4a6e786beef0`; SQLite ledger blob `12a91d3d89162f96e3b618a4e557cf2805cd7fa5`; inspected runtime test blob `99e836a3a9bc13cc13d55c8be0535b77f099d75a`.
- Finding: runtime semantics are a strong comparison candidate (UNKNOWN recovery, postcondition verification, NotExecuted-only failover). The SQLite ledger has WAL/FULL and checkpoint methods, but it imports canonicalization/hash from the runtime module and the inspected test suite does not exercise the SQLite class.
- `rtynbirf/runtime-protocol@11c8c428504a49067ab93cd6900261cfaa3afa3f` is a mathematical phase-transition model; its own source docstring says the coefficients are not operationalized on real data and the integrator is Euler/demo-scale. It is not admitted as an execution-runtime donor.
- Full pins: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-RUNTIME-SINGULAR-001` and `#SRC-RUNTIME-PROTOCOL-MODEL-001`.


## Core v0.9 runtime composition

- `genesis_core_v09.py` composes the existing planner and runtime with mandatory Decree/Authority preflight, canonical hash-chained events, persistent Artifact Registry, independent Witness and release manifest.
- Each journal is exclusive-created; events are appended and fsynced. Evidence, manifest, release and reconstructed state are persisted in a per-run Evidence Bundle.
- Automatic retries are intentionally disabled in Core until `execution_supervisor_v01` provides independently verified `NOT_EXECUTED` evidence bound to the exact worker/execution/attempt.
- Generic and real-media sandbox integration tests pass in CI run [51164260858](https://github.com/genesis-engine-project/genesis/actions/runs/51164260858).
- Status: PARTIAL. Process-kill resume, idempotent external side effects, OS sandbox and multi-host recovery are not proven.


## Recovery assessment v0.1

- `genesis_recovery_v01.py` independently replays the hash-chained journal, reconstructs the state projection, validates the externally supplied checkpoint, checks Artifact Registry content, rebinds Evidence to exact artifacts, and verifies Run Manifest/Release references.
- For nonterminal workers it calls `execution_supervisor_v01.evaluate_failover`; only exact worker/execution/attempt binding, an expired lease, and independently verified `NOT_EXECUTED` evidence can produce `RETRY_ALLOWED`.
- The recovery function never launches a retry. Runtime retry remains disabled; a returned authorization is evidence for a separately controlled continuation, not proof of exactly-once side effects.
- Tests: `test_genesis_recovery_v01.py` — 5 passed in CI run [51167619104](https://github.com/genesis-engine-project/genesis/actions/runs/51167619104).
- Limitation: this is deterministic replay and authorization assessment, not OS-level process recovery or a deployed external checkpoint service.

## Isolated worker execution integration

`sandbox_worker_adapter_v01.py` registers a worker into the existing `WorkerRegistry`; it does not create a parallel registry or execution engine. The adapter runs through `sandbox_execution_v01.py`, hashes every regular output file, rejects symlinks/special files and emits a manifest artifact. `NonRetryableWorkerError` stops runtime retry loops after one attempt when the container outcome is BLOCKED, FAIL or UNKNOWN. This prevents a timeout/unknown side effect from being replayed automatically.


## Failover-gated runtime replanning

- `ExecutionEngine.execute_with_recovery` no longer treats a worker exception as evidence that side effects did not occur.
- Alternative-process replanning is blocked unless each failed task has an exact supervisor authorization: `status=PASS`, `decision=RETRY_ALLOWED`, matching execution/run ID, task ID, and first-attempt binding.
- Recovery replanning requires `max_retries=0` so one failed task cannot hide multiple unobserved side-effect attempts behind a single authorization.
- Regression tests cover both the no-proof blocked path and an exact authorization path.
- This is a local runtime failover guard; it does not prove exactly-once behavior for arbitrary external side effects.

### Content-addressed binary publication

`register_isolated_worker(..., artifact_store=BinaryArtifactStore(...))` publishes each sandbox output file through the existing v0.7 content-addressed media store. The adapter checks the store descriptor SHA-256 against its independently generated output manifest and returns both records. This is additive to the existing media boundary; it does not duplicate the store implementation. The store is optional for compatibility, so deployments that omit it retain only the external output directory and must not claim durable custody.


## Run-scoped final artifact attribution

`intent_runtime_v08.execute_intent` now consumes the artifact snapshot captured inside the completed runtime result. It does not re-read a shared mutable registry after execution, preventing a concurrent run from publishing a newer artifact under the same output name and having that foreign artifact attributed to the current intent.
