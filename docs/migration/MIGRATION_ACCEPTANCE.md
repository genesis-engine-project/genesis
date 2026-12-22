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
| D | Minimal Core: Intent, Authority, Decree, Journal, State, Runtime, Registry, Supervisor, Witness, Evidence | PARTIAL | Decree verification, deterministic state replay, and queue failover integration now require independently verified NOT_EXECUTED evidence before requeue; still required: independent checkpoint custody, process-level supervision beyond shared-filesystem workers, and controlled fault/recovery acceptance |
| E | Resolve duplicates, harden sandbox/fail-closed, external journal checkpoints | NOT_RUN / PARTIAL | Comparative tests, independent checker and trusted external checkpoint |
| F | Real production artifact with Run Manifest and independent technical/semantic/artistic QA | BLOCKED | Current production pause remains; require the explicit production gate and human sign-offs |
| G | Self-discovered capability gap → build → sandbox → independent tests → admission | PARTIAL | Admission contract exists; full discovery/build/sandbox/activation/revocation cycle remains |
| H | Reproducible autonomous run including interruption, recovery, worker failure and re-verification | NOT_RUN | One real end-to-end run with controlled fault injection and restored state |
| I | Target GitHub home protected, reproducible and independent of source account | PARTIAL | Organization/repository exist; root and `.github/CODEOWNERS` both assign `@rtynbirf`; agent PR gate exists. Branch protection/rulesets, environments, backups and isolated operation are not yet verified |
| J | Parallel comparison, tested rollback and independent switching acceptance | NOT_RUN | Run side-by-side comparison and accepted rollback drill; separate switching decision |

The compact stages 0–7 in the earlier matrix map to these detailed gates: A–B → 0–1, C → 2, D → 3, E → 4, F → 5, G → 6, H–J → 7. The detailed Gate A–J sequence is retained because it distinguishes full autonomous operation, target-home hardening and final switching.
