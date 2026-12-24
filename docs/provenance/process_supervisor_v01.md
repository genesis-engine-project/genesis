# Process Supervisor v0.1 — provenance and acceptance

**Target:** `genesis-engine-project/genesis`  
**Implementation:** `process_supervisor_v01.py`  
**Tests:** `test_process_supervisor_v01.py`  
**Contract:** `genesis.process-supervisor.v0.1`  
**Status:** implementation present; focused CI PASS; broader integration NOT_RUN until the full workflow completes.

## Purpose

Close the concrete gap between the failover decision contract in `execution_supervisor_v01.py` and actual operating-system process lifecycle management. The adapter starts a worker as an argv vector without a shell, places it in a new POSIX session/process group, durably records lifecycle events, enforces a wall-clock timeout, terminates the entire process group, and records bounded output plus full-stream SHA-256 digests.

## Durable lifecycle

- `STARTED` is appended and fsynced after process creation, including PID, Linux `/proc` start-time discriminator, working directory and command digest (not raw arguments).
- `FINISHED` is appended and fsynced after process exit, including return code, timeout flag, output sizes and hashes.
- Each JSONL event has a sequence number, previous-event digest and SHA-256 digest.
- Duplicate execution journal use is rejected.
- A completed execution is reported as `EXECUTED`, regardless of exit success; nonzero exit and timeout are failures, not permission to retry.
- A surviving process is reported as `RUNNING/PARTIAL`; missing or changed PID identity after an interrupted `STARTED` record is `UNKNOWN`, never `NOT_EXECUTED`.
- Timeout sends SIGTERM to the process group, waits for the grace interval, then sends SIGKILL to remaining group members.

## Verification

Focused workflow: [GENESIS durable process supervisor v0.1](https://github.com/genesis-engine-project/genesis/actions/workflows/process-supervisor-v01.yml)

Exact verified revision: `4a58cc483073b69f18eb3049f516a89daafb9872c83681b5c4a108931a0ab977`  
Focused CI run: [51264272437](https://github.com/genesis-engine-project/genesis/actions/runs/51264272437) — PASS (compile + twelve regression tests), including real parent SIGKILL with surviving worker.

Cases cover successful execution, nonzero exit, timeout, descendant ignoring SIGTERM, output truncation with full digest, interrupted STARTED record, real supervisor-parent SIGKILL while the worker survives (classified PARTIAL/UNKNOWN), journal tampering, duplicate execution journal, Runtime WorkerRegistry registration/invocation, non-retryable process failure, and duplicate capability refusal. (Twelve test methods.)

## Security and epistemic boundaries

This module is **process supervision, not a security sandbox**. It does not provide namespaces, seccomp, cgroups, network isolation, filesystem isolation, privilege separation, Windows support, durable remote leases, external checkpoint custody, exactly-once side effects or automatic retries. The caller remains responsible for executable/image trust, authority, resource policy and sandbox selection.

A process may start in the narrow interval before the STARTED record is durably written. Therefore a missing or incomplete record never proves non-execution. Recovery is observational only and never retries. Linux PID start-time matching reduces PID-reuse ambiguity but is not a cryptographic process identity.

## Acceptance boundary

The focused tests prove this adapter's local POSIX lifecycle behavior on GitHub Actions Ubuntu. They do not prove integration into the distributed runtime, process survival across host loss, multi-host lease coordination, independent external checkpointing or production worker safety. Those remain PARTIAL/NOT_RUN and are not represented as closed.
