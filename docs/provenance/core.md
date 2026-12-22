# Provenance — GENESIS Core v0.9

## Identity and lineage

- Target: `genesis-engine-project/genesis`.
- Code revision: `4be3a6eb488b49526499ddf57cd6982543f3604576728cf4a9fe78a50d3a4c3a`.
- Implementation: `genesis_core_v09.py`.
- Independent verifier: `independent_witness_v01.py`.
- Integrated target-native mechanisms: canonical contracts, Decree verifier, Authority decision validator, planner/DAG, Runtime/Artifact Registry, State reconstruction, existing media pipeline and binary media adapters.
- No new external donor code was copied or admitted by this increment. `genesis-v05` is source lineage for the existing production pipeline only.

## Contract and execution behavior

- Decree and Authority are checked before planning and worker execution.
- Release requires explicit release scope, independent Evidence and an externally verified checkpoint.
- Events are canonical hash-chained JSONL and append-only at the run journal path.
- Evidence, Run Manifest, Release and reconstructed State are persisted in a per-run bundle.
- Runtime retry budget remains zero. `genesis_recovery_v01.py` can issue a non-executing retry authorization only after an exact worker/execution/attempt match, expired lease, and independently verified `NOT_EXECUTED` evidence.
- Media execution is sandbox-mode only; production mode is blocked by the current pause.

## Independent verification

- The Witness uses a separate event-chain implementation and recomputes content hashes.
- For media, it independently hashes the exact final file and invokes ffprobe; it does not reuse the producer's QA verdict.
- Same-process execution is a common-mode/trust-domain limitation; the external checkpoint service is not deployed.

## Evidence

- Tests: `test_genesis_core_v09.py`, `test_genesis_recovery_v01.py`, `test_genesis_core_media_v09.py`, `test_one_run_real_media_v07.py`, `test_real_video_runtime_v08.py`.
- CI: [51167619104](https://github.com/genesis-engine-project/genesis/actions/runs/51167619104) — SUCCESS at `4be3a6eb488b49526499ddf57cd6982543f3604576728cf4a9fe78a50d3a4c3a`.
- Recovery tests: 5 passed, including completed replay, verified `NOT_EXECUTED` retry authorization (authorization only; no retry executed), missing-proof blocking and journal tamper detection.
- Media tests: real ffmpeg generated synthetic H.264/AAC test media; the independent final-master Witness verified the final file and ffprobe stream/duration observations. The same workflow's Core media, v0.7 one-run and v0.8 production-adapter QA steps all passed.
- Test media is synthetic. No real project production material was processed or released.

## Known limitations

- No production key management or signature backend.
- No external checkpoint custody backend.
- No OS-level process/network/credential isolation.
- Automatic retries disabled pending NOT_EXECUTED supervisor integration.
- Recovery replay is tested against completed and synthetic interrupted journals; controlled OS-process kill/restart and continuation of a real media run remain unproven.
- Semantic, editorial, rights and aesthetic QA are not implemented by the technical Witness.
- Production release remains HOLD while the project pause is active.


## Conditional semantic release gate

When the canonical Intent declares `acceptance_criteria.semantic_review_required=true`, Core v0.9 requires an independent semantic assessment bound to every required final artifact. The assessment and its verification result are preserved in the Evidence Bundle and journal. Missing, invalid, unknown, inconclusive or rejected assessment cannot authorize release. The gate is conditional: Intent without this requirement does not silently acquire a new semantic policy.

The gate does not replace the independent technical Witness, does not certify artistic quality, and does not claim that a producer or validator can establish universal truth. A real semantic assessor must provide independently reviewable evidence.
