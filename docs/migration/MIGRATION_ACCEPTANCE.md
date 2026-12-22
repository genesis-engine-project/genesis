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
