# GE-001d — Discovery Provenance Mutation Challenge

**Status:** investigation opened; provenance gaps reproduced by source inspection.
**Scope:** synthetic tests only. No production execution, freeze change, or release action.

## Confirmed source facts

1. Creative Discovery computes `provenance.request_sha256` for the complete request.
2. The selected candidate has a deterministic `hypothesis_id` derived from its axes.
3. The current IntentSpec adapter carries `discovery_id`, `hypothesis_id`, selected axes, schema and score in preferences.
4. The adapter does not currently carry the request digest or a digest of the selected candidate.
5. The canonical `validate_intent` contract validates the shape of `preferences` as a mapping; it does not authenticate Discovery provenance or bind those IDs to a report.

These facts establish a provenance-binding gap. They do **not** by themselves establish that every downstream Core path can be exploited to release an artifact: that requires end-to-end mutation experiments and must remain a separate verdict.

## Executable probes

`test_ge001d_provenance_mutation.py` contains three intentional expected failures:

- MUT-01: request digest is absent from the IntentSpec preferences.
- MUT-02: selected-candidate digest is absent from the IntentSpec preferences.
- MUT-03: canonical Intent validation accepts forged Discovery identity fields because it does not validate their provenance.

The tests are marked `expectedFailure` so CI records the known gaps without falsely reporting them as fixed. An unexpected success will fail the test suite, forcing an explicit review when the contract is strengthened.

## Required closure conditions

1. Define a versioned provenance envelope linking request, report, selected candidate and canonical Intent.
2. Canonically hash each immutable source object; avoid self-referential report hashing.
3. Validate the chain at the Core boundary, not only in the Discovery adapter.
4. Bind evidence to both the exact artifact and the provenance-envelope digest.
5. Add mutation tests for altered IDs, changed request content, swapped candidate, stale evidence and cross-run replay.
6. Replace each expected failure with a normal passing rejection test only after the corresponding enforcement exists.

## Current verdict

**GE-001d is OPEN.** The first three probes describe missing bindings, not a completed security fix. GE-002 remains behind this gate. Production remains frozen.
