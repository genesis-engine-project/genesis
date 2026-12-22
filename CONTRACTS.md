# GENESIS Canonical Contracts v0.1

These contracts define interoperable boundaries. Implementations may use different internal structures but MUST preserve the externally testable semantics.

## 1. Run contract
A run is identified by immutable `run_id` and binds: `intent_ref`, `intent_sha256`, `decree_ref`, `authority_ref`, `plan_ref`, `runtime_version`, `started_at`, `terminal_state`. Terminal states: `PASS`, `FAIL`, `HOLD`, `UNKNOWN`, `BLOCKED`, `CANCELLED`. No implicit PASS.

## 2. Capability contract
A capability record MUST include stable ID/version, description, input/output contract, source repository and immutable source revision (or explicit UNKNOWN), source paths and digests, transformations, dependencies, execution boundary, authority requirements, tests, evidence, limitations, lifecycle state and rollback/revocation procedure.

Lifecycle: `DISCOVERED → MAPPED → ADAPTED → TESTED → INTEGRATED → INDEPENDENTLY_ACCEPTED`. Transitions may branch or be reverted; states are not inferred from file presence.

## 3. Evidence contract
Evidence MUST bind subject digest, method/version, observer identity, observation time, expected result, actual result, deviations, confidence/uncertainty, raw evidence reference and verdict. Verdicts: `PASS | FAIL | UNKNOWN | BLOCKED | INVALIDATED`. Evidence for another digest cannot validate the current subject.

## 4. Event contract
Events carry `event_id`, `run_id`, sequence, timestamp, actor, action, subject, prior-event digest, payload digest and authority reference. Corrections append a superseding event. Hash chains require external checkpoints to resist complete-history replacement.

## 5. Artifact contract
Artifacts have immutable identity, media/type, digest, producer, source run, provenance, validation evidence, storage locator and retention class. A final master is a deliverable artifact, not a storyboard or intermediate.

## 6. Independent witness contract
Witness returns a signed/attributable verdict against exact artifact and evidence digests, with method and limitations. Producer identity or shared uncontrolled credentials invalidate independence.

## 7. Release contract
Release requires explicit release authority, terminal successful run, all mandatory evidence PASS, no unresolved blocking finding, independent witness PASS, provenance completeness and a reproducible manifest. Execution authority never implies release authority.

## 8. Recovery contract
Recovery validates event-chain continuity, external checkpoint, state snapshot, artifact digests, authority validity and evidence freshness. Side effects are not repeated unless NOT_EXECUTED is independently established or idempotency is proven.

## 9. Error/uncertainty contract
Missing or contradictory information MUST remain explicit. No defaulting missing authority/evidence to success. Fail closed for safety-critical gates; preserve enough evidence to diagnose and resume safely.

## 10. Compatibility
Contracts are versioned. Breaking changes require adapters or explicit migration; prior evidence remains bound to its original contract and is not silently reinterpreted.
