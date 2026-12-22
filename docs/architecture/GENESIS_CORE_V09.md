# GENESIS CORE v0.9 — implemented integration boundary

**Implementation:** `genesis_core_v09.py`, `independent_witness_v01.py`  
**Code revision tested:** `e92bc17c2403ae64ccb038ed7008acf0433171770358adef86a2c283c5594698`  
**CI:** [run 51164260858](https://github.com/genesis-engine-project/genesis/actions/runs/51164260858) — SUCCESS  
**Status:** PARTIAL. Working target-native integration, not completion of all migration gates.

## Entry points

### Generic artifact run

`execute_genesis(intent, catalog, workers, ...)`

Requires a canonical Intent, Decree and policy/verifier, Authority decision and policy/verifier, persistent `artifact_store_path`, and a unique `journal_path`.

It validates Decree and Authority before planning/execution. Decree scope must cover release and each required output. Authority decision and policy must authorize both `execute` and `release` for a release to be possible.

Runtime events are written as canonical hash-chained JSONL. The journal is exclusive-created; every append is flushed and fsynced. Artifacts are content-addressed. A separate Witness rechecks the event chain, artifact records and content hashes. Each run persists an Evidence Bundle with per-claim Evidence, Run Manifest, Release, reconstructed State, Witness report and summary.

A release is possible only when independent checks pass and an external checkpoint writer/verifier confirms a payload binding run ID, event sequence/head, reconstructed state hash and manifest hash.

### Media run

`execute_genesis_media(pipeline_manifest, ...)`

Connects the Core to `genesis_pipeline_v07.run_pipeline` as a registered worker. The independent Witness resolves the exact final-master path, checks sandbox-root containment, recomputes SHA-256 from the final bytes and invokes ffprobe independently to check video/audio streams and duration.

Only `mode="sandbox"` is executable. Production mode is hard-blocked while the project pause is active. The media pipeline may create a sandbox `RELEASE_CANDIDATE`, but the canonical production release remains `HOLD`.

## Safety decisions

- Decree and Authority are separate mandatory gates.
- Missing Decree or invalid Authority blocks before worker execution.
- Missing release scope can allow execution but cannot allow release.
- Missing external checkpoint holds release.
- A failed worker cannot produce PASS evidence; event mutation fails chain verification.
- Automatic retries are disabled (`max_retries=0`). Nonzero retry requests are blocked until independently verified `NOT_EXECUTED` evidence is integrated with the Supervisor.
- Persistent media paths are confined to the sandbox root. This is **not** an OS-level process/network/credential sandbox.
- Signature verification is injected. CI uses test-only callbacks; production key registry, rotation, revocation and signer attestation are not implemented.
- Witness is a separate code path, but same-process execution is not a separate trust domain. External checkpoint custody is not deployed.

## Verification performed

- `test_genesis_core_v09.py`: positive/negative execution, Decree/Authority failures, release scope, checkpoint, worker failure, retry gate, journal mutation and Evidence Bundle persistence.
- `test_genesis_core_media_v09.py`: real ffmpeg synthetic H.264/AAC master, independent SHA-256 + ffprobe, missing-audio rejection, production-mode block and sandbox path-escape rejection.
- `test_one_run_real_media_v07.py`: existing direct real-ffmpeg pipeline tests.
- CI run 51164260858 completed SUCCESS at code revision `e92bc17c2403ae64ccb038ed7008acf0433171770358adef86a2c283c5594698`.

## Not accepted by this increment

Gate D remains PARTIAL until external checkpoint custody, production signing/key lifecycle, OS process isolation, process-kill/restart recovery and controlled side-effect reconciliation are demonstrated. Gate F remains BLOCKED by the production pause. Semantic, editorial, rights and artistic QA remain separate required evidence. Gate H has not been run.
