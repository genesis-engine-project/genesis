# Provenance — source journal event import adapter v0.1

## Identity and lineage

- Target: `genesis-engine-project/genesis`.
- Target module: `source_event_import_v01.py`.
- Replay integration: `state_reconstruction_v01.py`, event kind `SOURCE_EVENT_IMPORTED`.
- Source candidate: `rtynbirf/commons@d3d5793de44cd19c13b1137465239102b4b814b8`.
- Inspected source journal: `blood/journal.py`, Git blob `37f7b11077cd88dd102c4760b21f6289222121e6`.
- Source envelope implementation: `blood/envelope.py`, Git blob `bd0410a21a53188bc81664508767b8f0c987fc00`.
- Source capability record: `SRC-ORGANISM-COMMONS-001` in `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json`.

## What the adapter guarantees

- Requires explicit source repository, commit object ID, normalized relative source path and source blob object ID.
- Requires a source envelope object with non-empty `id` and `event_type`.
- Preserves the full source envelope as opaque JSON data.
- Computes a canonical SHA-256 digest over the preserved envelope.
- During replay, recomputes that digest and checks the event ID/type against the preserved envelope.
- Rejects duplicate imported source event identities within one reconstructed run.
- Records provenance in the reconstructed state without interpreting the source event as an artifact, evidence, authority decision or release.

## What it does not guarantee

- It does not reimplement or invoke COMMONS' `jsonschema` validation. Import is not certification that the source envelope passed the source schema.
- It does not establish that the source event is true, complete, authorized or correctly ordered in its original journal.
- It does not port COMMONS idempotency, `prev_id`, `prev_sha256`, seal or external-anchor semantics.
- It does not claim semantic equivalence between COMMONS and GENESIS event models.
- A source record cannot create GENESIS PASS evidence or authorize execution/release.

## Verification

- Tests: `test_state_reconstruction_v01.py`.
- Cases: exact provenance preservation; imported record remains non-semantic and cannot populate artifact/release state; digest mismatch fails closed; duplicate identity fails closed; noncanonical source path rejected.
- Exact-head CI: pending at PR #12 creation. Record the final workflow run and conclusion only after it completes.

## Rollback

Revert the adapter, replay extension and tests with new commits. Preserve the source record and failed attempt; do not rewrite event history. Existing state reconstruction remains the fallback for GENESIS-native event kinds. No source repository is modified.
