# GENESIS Rollback and Recovery Plan v0.1

## Principles
Rollback is a new, traceable state transition, not deletion of history. Preserve original sources and all evidence. Never infer that a failed or timed-out operation did not execute.

## Before activation
Record candidate digest, current active version, authority, dependencies, migration state, backup/checkpoint IDs and rollback target. Verify restore material before activation.

## Activation
Use bounded/canary scope where possible. Record each state transition. Maintain a kill switch independent of the candidate being activated. Do not grant production permissions during test activation.

## Trigger conditions
Integrity/provenance mismatch; unexpected authority expansion; failed independent witness; semantic divergence; resource/security boundary violation; unrecoverable state; evidence invalidation; explicit authorized stop.

## Rollback procedure
1. Stop new work and isolate the affected worker/capability.
2. Preserve volatile diagnostics and append a stop event.
3. Revoke candidate credentials/leases and prevent new dispatch.
4. Verify last known-good artifact, state snapshot and external checkpoint.
5. Restore only from a verified checkpoint; do not overwrite the forensic copy.
6. Re-run integrity, identity, continuity and independent witness checks.
7. Record rollback result, residual risk and whether service can resume.
8. Require explicit authority before reactivation.

## Retry safety
A timeout is not proof of non-execution. Retry only with independent NOT_EXECUTED evidence or a proven idempotency key and effect contract. Otherwise HOLD.

## Drills
Test process kill, host restart, partial artifact write, journal truncation, checkpoint loss, credential revocation and rollback to a prior capability version. Record exact commit and evidence bundle.
