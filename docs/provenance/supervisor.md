# CORE_MANIFEST — current and candidate GENESIS mechanisms

**Status:** living manifest; not a declaration that all candidates are admitted.

## Present in target repository

| Mechanism | Target files | Status |
|---|---|---|
| Operator/lattice/reconcile | `engine_v0_2.py`, `lattice.py`, `operator_space_v06.py`, `meta_operator.py`, `reconcile.py` | PRESENT; scope is operator/fixed-point experiments |
| Intent/process ontology/DAG | `intent_runtime_v08.py`, `planner_v06.py` | PRESENT; contract integration partial |
| Execution/artifact registry | `runtime_v06.py` | PRESENT; durable local state, not a complete distributed runtime |
| Distributed queue/leases | `distributed_v09.py` | PRESENT; one shared filesystem; multi-host absent |
| Binary media store/adapters | `media_adapters_v07.py` | PRESENT; explicit provider commands |
| Manifest-driven run/final gate | `genesis_pipeline_v07.py` | PRESENT; production release is still gated |
| Real video engine bridge | `real_video_runtime_v08.py` | PRESENT; real production execution not accepted |
| Visual statistical QA | `visual_qa_v09.py` | PRESENT; not aesthetic/semantic QA |
| Operator witness | `witness_v05.py` | PRESENT; independence limited by shared imports |
| Worker admission | `worker_admission_v01.py` | PRESENT; evaluates evidence and authority, but does not build or sandbox workers |
| Canonical contract primitives | `genesis_contracts_v01.py` | FIRST IMPLEMENTATION; exercised by Core v0.9, full subsystem integration remains open |
| GENESIS Core orchestrator | `genesis_core_v09.py` | IMPLEMENTED / PARTIAL; generic and sandbox-media end-to-end paths tested; external checkpoint and production release remain gated |
| Independent artifact Witness | `independent_witness_v01.py` | IMPLEMENTED / PARTIAL; separate hash implementation and real-file ffprobe check; same process/trust domain, no independent checkpoint custody |

## Candidate mechanisms not yet admitted

| Source | Candidate role | Admission status |
|---|---|---|
| `polymath-os` | Decree, authority, runtime substrate | CANDIDATE |
| `singulyar` | semantic interaction, consent and review contracts | CANDIDATE; read-only adapter exists |
| `commons` | organism, memory, taskgraph and recovery | CANDIDATE; read-only taskgraph adapter exists |
| `task-graph-propagator` | graph propagation alternative | CANDIDATE |
| `cell-swarm` | worker coordination | CANDIDATE |
| `nemoy-svidetel` | witness genealogy and provenance | CANDIDATE |
| `cell-rs` | independent Rust checker | CANDIDATE |
| `agryp` | process supervisor | CANDIDATE |
| `lex-naturae`, `disciplina-myshleniya` | epistemic and semantic reasoning | CANDIDATE |
| `polymath-gen` | media generation capability | CANDIDATE |

## Admission rule

A candidate becomes CORE only after exact source pinning, license review, contract mapping, tests (positive, negative and failure-injection), runtime-use evidence, provenance, independent comparison, security review and rollback design. No repository is selected by name, size, age, or commit count.

## Fail-closed container execution boundary

| Mechanism | Target files | Status |
|---|---|---|
| Digest-pinned OS/container worker boundary | `sandbox_execution_v01.py`, `test_sandbox_execution_v01.py` | POLICY IMPLEMENTED / CI TESTING; not admitted for untrusted production execution until a real Docker daemon, pinned approved image, adversarial escape tests and cleanup/fault tests are accepted |

The runner requires an immutable SHA-256 image reference, local digest verification, no network, read-only root, dropped capabilities, no-new-privileges, non-root UID/GID, CPU/RAM/PID limits, read-only input mount and isolated writable output mount. Docker or image preflight failure blocks execution; there is no local fallback. Timeout returns UNKNOWN and never authorizes retry. Container exit PASS is not artifact or release acceptance.

- The caller must supply an explicit approved-image digest allowlist; a merely pinned but unapproved image is BLOCKED. The runner overrides the image ENTRYPOINT with the declared command and uses Docker init to reap child processes.


## Container process supervision — implementation update

The isolated worker boundary now checks container termination independently before cleanup. After a timeout it requests termination, queries the Docker daemon for the container running state, and records `termination_status`, `termination_verified`, `container_running_before_cleanup` and `kill_status`. If the daemon cannot prove that the container stopped, the result remains `UNKNOWN`; retry is never authorized. A successful kill request or forced removal is not treated as proof of termination.

The test suite includes a failure-injection case where the container remains running after the kill request. The expected result is UNKNOWN, termination_status FAIL, termination_verified false and retry_authorized false.

This is a bounded container lifecycle control, not a deployed host supervisor or distributed lease authority. Core automatic retry remains disabled pending independently verified NOT_EXECUTED evidence.

## Runtime adapter and binary artifact custody

The adapter `sandbox_worker_adapter_v01.py` registers into the existing `runtime_v06.WorkerRegistry`; it does not create a second runtime. When the caller supplies the existing `media_adapters_v07.BinaryArtifactStore`, every sandbox output is atomically copied into content-addressed storage and the returned descriptor SHA-256 is checked against the adapter's output manifest. The integration test resolves the stored descriptor and verifies the exact bytes.

This is a storage integration capability, not a production admission decision. The store is optional for compatibility, retention/GC and replication are not configured here, and fake Docker tests do not establish kernel isolation. Automatic retry remains prohibited unless the separate supervisor produces exact, independently verified NOT_EXECUTED evidence.


## Per-claim fencing tokens

`distributed_v09.py` now creates a cryptographically random capability token for every successful queue claim. Heartbeat, completion, failure reporting and abandonment require the exact token in addition to the worker identity; the token is rotated on every claim and cleared on completion/requeue. The event journal records only its SHA-256 digest, not the bearer token. A stale process reusing the same worker ID therefore cannot publish after a later claim has been granted.

- Schema migration adds `tasks.claim_token` to existing SQLite stores without deleting queue data.
- Regression coverage includes same-owner stale completion after independently authorized requeue, missing-token mutation attempts and invalid lease durations.
- Scope remains a single SQLite database/shared filesystem. This fencing token is not a distributed consensus protocol and does not by itself fence arbitrary external systems that do not validate the token.


## Host OS-process lifecycle adapter — v0.1 (PR #28)

`process_supervisor_v01.py` adds a local host-process lifecycle adapter. It launches an explicit argv without a shell, persists a canonical invocation record using atomic replace + fsync, binds the process to a Linux `/proc/<pid>/stat` start-time token, waits through the owning `Popen` handle, and writes a digest-bound terminal receipt.

Recovery semantics are deliberately conservative:
- a matching live process identity is `RUNNING / WAIT`;
- a valid terminal receipt is `SUCCEEDED` or `FAILED / NO_RETRY`;
- a missing, killed, zombie, reused or otherwise unverifiable process without a terminal receipt is `UNKNOWN / NO_RETRY`;
- invocation or receipt digest mismatch is `FAIL / HOLD`.

The test suite exercises real child processes, including a child killed after its launching supervisor exits. It does not claim that a restarted supervisor can reattach to or reap an existing process: the durable record supports safe classification, while process adoption/reattachment requires a separately deployed OS service. The record digest is unkeyed integrity detection, not signer authentication or external checkpoint custody. This adapter does not provide cgroups/container isolation, multi-host leases, exactly-once side effects, retry authority or release authority.
