# Provenance — GENESIS Core v0.9

## Identity and lineage

- Target: `genesis-engine-project/genesis`.
- Code revision: `e92bc17c2403ae64ccb038ed7008acf0433171770358adef86a2c283c5594698`.
- Implementation: `genesis_core_v09.py`.
- Independent verifier: `independent_witness_v01.py`.
- Integrated target-native mechanisms: canonical contracts, Decree verifier, Authority decision validator, planner/DAG, Runtime/Artifact Registry, State reconstruction, existing media pipeline and binary media adapters.
- No new external donor code was copied or admitted by this increment. `genesis-v05` is source lineage for the existing production pipeline only.

## Contract and execution behavior

- Decree and Authority are checked before planning and worker execution.
- Release requires explicit release scope, independent Evidence and an externally verified checkpoint.
- Events are canonical hash-chained JSONL and append-only at the run journal path.
- Evidence, Run Manifest, Release and reconstructed State are persisted in a per-run bundle.
- Retry budget is forced to zero until NOT_EXECUTED proof is integrated.
- Media execution is sandbox-mode only; production mode is blocked by the current pause.

## Independent verification

- The Witness uses a separate event-chain implementation and recomputes content hashes.
- For media, it independently hashes the exact final file and invokes ffprobe; it does not reuse the producer's QA verdict.
- Same-process execution is a common-mode/trust-domain limitation; the external checkpoint service is not deployed.

## Evidence

- Tests: `test_genesis_core_v09.py`, `test_genesis_core_media_v09.py`, `test_one_run_real_media_v07.py`.
- CI: [51164260858](https://github.com/genesis-engine-project/genesis/actions/runs/51164260858) — SUCCESS at `e92bc17c2403ae64ccb038ed7008acf0433171770358adef86a2c283c5594698`.
- Test media is synthetic. No real project production material was processed or released.

## Known limitations

- No production key management or signature backend.
- No external checkpoint custody backend.
- No OS-level process/network/credential isolation.
- Automatic retries disabled pending NOT_EXECUTED supervisor integration.
- No controlled interruption/resume proof for the complete media path.
- Semantic, editorial, rights and aesthetic QA are not implemented by the technical Witness.
- Production release remains HOLD while the project pause is active.
