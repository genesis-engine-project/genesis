# ROLLBACK_PLAN — reversible evolution

**Principle:** rollback restores a known-good state without rewriting history or erasing the failed attempt.

## 1. Code rollback

- All work is performed on isolated branches and reviewed through PRs.
- Never force-push, reset shared history, or rewrite `main`.
- On regression, stop dependent merges/releases and identify the last verified base SHA.
- Revert the offending commit(s) with new commits; preserve the failed commits and PR discussion.
- Re-run the complete required CI on the resulting exact SHA.
- Record the regression, revert SHA, CI run IDs and residual risk in MIGRATION_LOG.

## 2. Artifact rollback

- Artifacts are content-addressed and immutable.
- Restore by artifact ID and SHA-256, not by mutable filename alone.
- Verify bytes after restore and re-run all evidence whose subject or dependencies changed.
- Never reuse evidence for a different artifact hash.

## 3. State and journal recovery

- Preserve the last known-good snapshot, event journal and manifest.
- Replay only verified events after the snapshot.
- Reject gaps, duplicate sequence numbers, invalid hashes and unrecognized schema versions.
- Reconcile uncertain external side effects before retrying; never infer that a failed worker performed no side effect.
- A hash chain without a separately stored trusted checkpoint cannot prove that the entire history was not replaced.

## 4. Source-account rollback boundary

The `rtynbirf` source account is not part of the target rollback procedure and must remain unchanged. The target must be able to restore from its own pinned sources, artifacts and backups.

## 5. Restore drill status

`NOT_RUN`. A written procedure is not a successful restore. Closure requires an isolated restore exercise, exact source/target hashes, raw logs, independent verification and a recorded acceptance.
