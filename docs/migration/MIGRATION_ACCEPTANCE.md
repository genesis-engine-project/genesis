# MIGRATION_ACCEPTANCE — gates and evidence

**Acceptance is per capability, not per repository.** A copied file or passing unit test does not constitute migration acceptance.

## Capability admission checklist

A capability is eligible for acceptance only when all applicable items are satisfied:

1. Exact source repository, commit SHA, path and blob hash recorded.
2. License, attribution and third-party obligations reviewed.
3. Original contract and behavior captured.
4. Target contract mapped without loss of meaningful states.
5. Positive, negative, boundary and mutation tests pass.
6. Worker failure, interruption and recovery behavior tested.
7. Real runtime participation is demonstrated by trace/run evidence.
8. Independent verifier rechecks the relevant property without reusing the producer's decision.
9. Artifact/evidence provenance and stale-evidence invalidation are verified.
10. Threat model and resource/privilege boundaries are reviewed.
11. Rollback path is exercised or explicitly marked NOT_RUN.
12. All limitations and unresolved disagreements are recorded.

## System gates

| Gate | Required proof | Status |
|---|---|---|
| G0 Source preservation | 92-repository baseline, branches/tags/releases/workflows, checksums and immutable source policy | PARTIAL |
| G1 Discovery | Complete capability and dependency map with alternatives | PARTIAL |
| G2 Contracts | Versioned canonical schemas and property/differential tests | PARTIAL |
| G3 Foundation | Admitted Contracts, Authority, Runtime, Journal, Orchestrator, Witness, Supervisor and Production mechanisms | PARTIAL |
| G4 Fault tolerance | Negative paths, worker loss, unknown result, journal tampering, process kill/restart | PARTIAL |
| G5 Real production | Real requested artifact and full Evidence Bundle | BLOCKED by production pause |
| G6 Evolution | Self-detected gap → new worker → sandbox → independent admission | ABSENT |
| G7 Parallel operation | Side-by-side comparison, tested rollback and independent final acceptance | NOT_RUN |

## Release acceptance

A release requires:
- exact Intent and valid Authority;
- exact artifact bytes and SHA-256;
- current independent technical evidence;
- separate semantic/editorial/artistic evidence appropriate to the intent;
- explicit human/rights-holder sign-off where required;
- complete event and provenance chain;
- release manifest and rollback reference;
- no unresolved blocker or hidden UNKNOWN.

Current production pause is a hard blocker. No synthetic test, PR, or technical PASS overrides it.


## Detailed gates A–J

| Gate | Required outcome | Current status | Closure condition |
|---|---|---|---|
| A | Full account inventory: repositories, refs, releases, trees, workflows, licenses, checksums | PARTIAL / RUNNING | Complete live audit artifact, then close dependency, secret and license-file dimensions |
| B | Functional capability passports for all mechanisms and alternatives | PARTIAL | Inspect code, calls, tests, CI and runtime evidence for all 92 repositories |
| C | Canonical contracts v0.1 with property/negative tests and compatibility mappings | PARTIAL | Exact-head CI pass, cross-module integration and differential tests |
| D | Minimal Core: Intent, Authority, Decree, Journal, State, Runtime, Registry, Supervisor, Witness, Evidence | PARTIAL | Core v0.9 generic and real-ffmpeg sandbox paths pass; recovery replay/authorization tests pass. Still required: deployed external checkpoint custody, production signer/key lifecycle, OS process isolation, controlled process-kill/restart and continuation of interrupted media runs |
| E | Resolve duplicates, harden sandbox/fail-closed, external journal checkpoints | NOT_RUN / PARTIAL | Comparative tests, independent checker and trusted external checkpoint |
| F | Real production artifact with Run Manifest and independent technical/semantic/artistic QA | BLOCKED | Current production pause remains; require the explicit production gate and human sign-offs |
| G | Self-discovered capability gap → build → sandbox → independent tests → admission | PARTIAL | Admission contract exists; full discovery/build/sandbox/activation/revocation cycle remains |
| H | Reproducible autonomous run including interruption, recovery, worker failure and re-verification | NOT_RUN | Controlled OS-process fault injection and restored continuation of a real media run; current recovery replay/authorization tests alone do not close this gate |
| I | Target GitHub home protected, reproducible and independent of source account | PARTIAL | Organization/repository exist; root and `.github/CODEOWNERS` both assign `@rtynbirf`; agent PR gate exists. Branch protection/rulesets, environments, backups and isolated operation are not yet verified |
| J | Parallel comparison, tested rollback and independent switching acceptance | NOT_RUN | Run side-by-side comparison and accepted rollback drill; separate switching decision |

The compact stages 0–7 in the earlier matrix map to these detailed gates: A–B → 0–1, C → 2, D → 3, E → 4, F → 5, G → 6, H–J → 7. The detailed Gate A–J sequence is retained because it distinguishes full autonomous operation, target-home hardening and final switching.


## Engineering controls adopted from Playbook v1.1

The detailed implementation requirements are defined in [ENGINEERING_PLAYBOOK_v1.1.md](../engineering/ENGINEERING_PLAYBOOK_v1.1.md). This section maps those controls to acceptance evidence; it does not change any current gate to PASS.

| Control family | Required acceptance evidence | Gate |
|---|---|---|
| Source fidelity | Refreshed repository/ref/tree/LFS/workflow/license inventory, source digests and exact audit-tool revision | G0 |
| Capability provenance | Capability passport with source SHA, blob hashes, license, callers, tests, runtime-use evidence and rollback | G1 |
| Contract compatibility | Versioned schemas, canonical serialization, golden vectors, property/mutation and differential tests | G2 |
| Authority and state integrity | Signed scoped authority, expiry/revocation, deterministic replay, independent signed checkpoint custody | G3 |
| Distributed safety | Durable attempts, fencing tokens, idempotency, ambiguous-side-effect reconciliation, real sandbox and process isolation | G4 |
| Production reality | Actual provider execution, immutable artifact digest, run manifest, raw logs, clean-clone execution | G5 |
| Independent quality | Separate technical/semantic/editorial/rights evidence bound to exact bytes; unavailable assessors never imply PASS | G6 |
| Controlled evolution | Independently admitted worker, canary, monitoring, revocation and exercised rollback | G7 |
| Release integrity | SBOM, signed provenance, verified attestations, protected promotion of the same artifact digest, restore evidence | G8 |
| Source independence | Clean isolated run with source account unavailable, side-by-side comparison and accepted rollback | G9 |

### Additional release invariants

- Build once and promote the same content digest; do not rebuild between verification and release.
- Every state-changing event has stable identity, sequence, causation/correlation links and a versioned schema.
- A queue redelivery is expected; exactly-once execution is not claimed without a proved protocol. Idempotency and reconciliation are explicit.
- A verifier failure, missing checkpoint, missing rights approval or unknown external side effect blocks release.
- Telemetry is correlated end-to-end but never substitutes for raw evidence; secrets and personal data are redacted.
- DORA delivery metrics and GENESIS outcome metrics are used for improvement, never as acceptance shortcuts.



## Core v0.9 evidence — Gate D remains PARTIAL

- Exact code revision: `e92bc17c2403ae64ccb038ed7008acf0433171770358adef86a2c283c5594698`; CI run [51164260858](https://github.com/genesis-engine-project/genesis/actions/runs/51164260858) — SUCCESS.
- Positive path: signed test-only Decree and Authority callbacks → one DAG worker → content-addressed artifact → independent Witness → manifest and external checkpoint adapter contract → Release.
- Negative paths: absent Decree, invalid Authority signature, missing release scope, missing checkpoint, worker failure, event mutation and unsafe retry request.
- Media path: actual ffmpeg creates a synthetic H.264/AAC master; a separate Witness re-hashes the final file and independently runs ffprobe. The canonical production release remains HOLD.
- Tests use test-only signers and a test checkpoint adapter. They do not prove production key custody, independent infrastructure, OS sandboxing, interruption recovery or a real project film.


## Core v0.9 and recovery verification — 22 December 2026

- Exact tested revision: `4be3a6eb488b49526499ddf57cd6982543f3604576728cf4a9fe78a50d3a4c3a`.
- Full workflow [51167619104](https://github.com/genesis-engine-project/genesis/actions/runs/51167619104) — **SUCCESS**.
- Core integration tests: 8 passed.
- Recovery tests: 5 passed.
- Core real-media sandbox Witness: passed with synthetic H.264/AAC output and independent ffprobe/final-file hash verification.
- Existing one-run real-ffmpeg and production-engine Runtime adapter / Final Master QA steps: passed.
- PR gate, read-only integration and reconstructed cycle registry checks for the same revision: all SUCCESS.
- This does not lift the production pause, prove OS-level recovery, deploy production checkpoint custody or authorize a production release. Gate D remains PARTIAL; Gate F remains BLOCKED; Gate H remains NOT_RUN for controlled process-kill/restore continuation.

## Attached-plan A–J gate mapping

The current A–J migration status and exit conditions are controlled in `docs/assurance/REQUIREMENT_TRACEABILITY.md`. This section is the acceptance summary: A/B/C/D/E/G/H are PARTIAL; F is BLOCKED by the active project-wide freeze; I is NOT STARTED as a new-account transfer; J is NOT RUN. No phase is PASS solely because its design document or module exists.


## Capability passport completeness pre-gate — 2026-12-23

`capability_acceptance_v01.py` implements a fail-closed, per-capability evidence-completeness gate. It checks source and target identity pins, license review, original/target contract compatibility, test classes, recovery, runtime use, independent verifier separation and exact-digest binding, threat-model review, rollback evidence and explicit limitations.

Its only positive result is `READY_FOR_INDEPENDENT_ACCEPTANCE`; it cannot return `PASS` or `ADMITTED`, cannot verify evidence truth or signatures, and cannot grant execution authority. The new test suite is wired into `genesis-v05-watch`. This is a Gate B/G increment, not closure of either gate.
