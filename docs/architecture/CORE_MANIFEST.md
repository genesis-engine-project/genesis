# Provenance — Process supervisor capability

- Capability: CAP-SUPERVISOR-001
- Source candidate: `rtynbirf/agryp` (current source HEAD is recorded in `GENESIS_LINEAGE.md` and SOURCE_BASELINE).
- Target implementation: none admitted.
- Observed behavior: not established in the target repository.
- Tests: none in target.
- Status: ABSENT.
- Next: inspect supervisor code, isolation model, failure semantics, license and interfaces; compare against current worker runtime before any port.

## Source comparison — exact observed candidate (2026-12-22)

- Source: `rtynbirf/agryp@0a3bf9e1d6242dd7e325d909c353bb746ca39862` (MIT; license blob `747ea2b370a6fad848cb46586eebea948f100b99`).
- Code: `src/agryp.c` blob `7a4eed48f65b1f37c4a5cc88542450375aab2db8`; host jail audit helper `demo/audit_jail_host.py` blob `50566c2410abf6dd442c31339eaddeca55f37d12`; CI workflow blob `d8357a41dbebc9f5ecf33010054db398365c52d2`.
- Finding: actual process lifecycle, restart/backoff and resource budget mechanisms exist. However, if namespace clone fails, code logs `jail-skip`, disables jail flags and retries with ordinary `fork()`.
- Decision: remains a process-supervisor candidate, not an accepted isolation boundary. Target integration must block start when required isolation cannot be established.
- Full pin and evidence: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-SUPERVISOR-AGRYP-001`.

## Fourth source comparison batch (2026-12-22)

- `polymath-multiagent/universal/brain.py` blob `12446c0d39cde948e3e3e909d02202a1dba00724` can run Docker with network disabled, read-only root, dropped capabilities, no-new-privileges, non-root UID and CPU/RAM/PID limits.
- Critical boundary: Docker mode is opt-in and defaults off; when Docker is unavailable the code falls back to local RLIMIT execution. The default image is a mutable tag, not a digest. The Docker tests use a fake CLI, not a real daemon.
- `polymath/pid1.py` is a coroutine supervisor, not an OS process supervisor. `polymath/supervisor.py` is an in-process invariant audit.
- Reclassification: `cell65-host` is a network/Codespaces node; `os-forge` builds OS images. Neither is a generic worker sandbox or supervisor.
- Decision: Polymath Docker runner is a strong candidate only after required-isolation failure blocks execution, image digest is pinned, and real Docker negative tests pass. Agryp remains separately blocked by its namespace-to-fork fallback.
- Full pins: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-ORCH-POLYMATH-MULTIAGENT-001`, `#SRC-RECLASSIFIED-CELL65-HOST-001`, `#SRC-RECLASSIFIED-OS-FORGE-001`.

## Target-native fail-closed container boundary (v0.1)

- `sandbox_execution_v01.py` implements a Docker-only worker execution boundary. It requires a pinned `@sha256:` image and verifies the local RepoDigest before starting.
- Enforced policy: `--network none`, read-only root, `--cap-drop ALL`, `no-new-privileges`, non-root UID/GID, CPU/memory/PID limits, read-only input, writable output-only mount, no inherited host environment, `--pull never`.
- Missing Docker, unavailable daemon, missing/wrong image digest or invalid boundary returns BLOCKED; no local execution fallback exists. Timeout returns UNKNOWN, cleans up the named container and explicitly denies retry.
- Tests use a fake Docker CLI to verify command policy and fail-closed behavior. They do not prove actual kernel/container isolation. Real-daemon smoke, escape, resource exhaustion and process-tree cleanup acceptance remain required before worker admission.

The allowlist is an explicit caller-supplied policy; no image is implicitly trusted because it is digest-pinned. The configured command replaces the image ENTRYPOINT so an image cannot silently wrap or intercept the worker command.

The runtime-native adapter is `sandbox_worker_adapter_v01.py`: it registers a Docker-only worker in the existing `runtime_v06.WorkerRegistry`, produces a content-hashed output manifest and raises `NonRetryableWorkerError` on BLOCKED/FAIL/UNKNOWN. Runtime v0.6 stops automatic retries for this exception after one attempt. This does not admit a worker until its image digest is approved and real-daemon isolation acceptance passes.

### Binary artifact store publication from isolated workers

The runtime adapter accepts the existing `media_adapters_v07.BinaryArtifactStore` as an optional publication target. When supplied, every regular file from the isolated output directory is copied atomically into the SHA-256 content-addressed store; the returned descriptor is re-checked against the sandbox output manifest before being exposed to downstream GENESIS workers. The original output directory remains for diagnostics and is never treated as durable storage. Store integration is tested with the existing media store; real Docker daemon isolation and retention/GC policy remain separate acceptance gates.

### Distributed release QA subject binding

`distributed_v09.DistributedStore.build_release_manifest` can require named QA outputs and an explicit `qa_subjects` mapping. For each required QA output, release checks both the attested artifact ID and SHA-256 against the exact required subject artifact before returning RELEASED. This blocks stale or cross-artifact PASS records. It does not establish that the QA worker is independent or that technical/pixel QA proves semantic or artistic quality.


## POSIX process supervisor and Runtime adapter

| Mechanism | Target files | Status |
|---|---|---|
| Durable POSIX process supervision | `process_supervisor_v01.py`, `test_process_supervisor_v01.py` | IMPLEMENTED / PARTIAL; shell-free process-group lifecycle, fsync'd receipts, timeout termination, parent-kill UNKNOWN classification, and a trusted command adapter registered into `runtime_v06.WorkerRegistry`; not a security sandbox or distributed lease service |

The adapter is suitable only for trusted host-side command builders. It raises `NonRetryableWorkerError` on failed/ambiguous execution and does not retry side effects. Distributed queue/planner integration, cgroups/resource limits, host-loss recovery and sandbox admission remain separate gates.
