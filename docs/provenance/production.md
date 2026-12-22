# Provenance — Production capability

- Capability: CAP-PROD-001
- Target implementation: `genesis_pipeline_v07.py`, `real_video_runtime_v08.py`, `media_adapters_v07.py`, production engine under `GENESIS/production/apo-chemu/`.
- Source lineage: imported `rtynbirf/genesis-v05`; import method and history conversion are documented in `docs/migration/HOME_ESTABLISHMENT.md`.
- Observed behavior: real engine worker can invoke ART/ASSEMBLE/VERIFY; independent final-master QA rechecks the exact master; package worker requires matching QA evidence.
- Tests: `test_one_run_real_media_v07.py` uses synthetic test media; `test_real_video_runtime_v08.py` tests the adapter with fixtures.
- Status: PARTIAL and production BLOCKED by the project-wide pause in `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json`.
- Next: keep production paused; complete runtime/authority work and obtain the exact human sign-offs before any real project run.


## Core v0.9 media adapter

- `execute_genesis_media` connects Core to `genesis_pipeline_v07.run_pipeline` as a registered worker.
- Sandbox-only: persistent binary store, runtime state, media journal and release directory must resolve under the supplied sandbox root. Production mode returns BLOCKED while the project pause is active.
- The independent Witness re-hashes the exact final master and independently runs ffprobe. Evidence and the Core Run Manifest reference the final file's SHA-256, not merely the JSON descriptor hash.
- Test: `test_genesis_core_media_v09.py` creates synthetic H.264/AAC media with real ffmpeg, independently checks it, rejects a missing audio stream, blocks production mode and rejects path escape. Full CI [51164260858](https://github.com/genesis-engine-project/genesis/actions/runs/51164260858) — SUCCESS.
- Status: PARTIAL. This is a technical sandbox test, not a production film, OS-level sandbox, semantic/artistic review or production release. The canonical release is HOLD.
