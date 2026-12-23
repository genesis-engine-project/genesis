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

## Canonical episode production boundary and Core media adapter (2026-12-22)

- Canonical project pipeline: `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json` blob `f563346b53c9ffdbf8d01db47fb3a0cf26c2e92f3d58af75176c1b1df0c3ed04`; episode engine `scripts/real_video_engine.py` blob `1e9746c9e24ab291f778ca2b3e7018f5daf2cd471f13d04e617e10c00bf4c99d`; EP002 G6 acceptance `PILOT_002_G6_ACCEPTANCE.md` blob `23febd766b627e1daf598a258fd339768881d359ad0b7bb95d12c6e3e5200307`.
- Canonical EP002 master acceptance is 260.000 s, 1920×1080 at 25 FPS, H.264 + AAC; the acceptance record also binds the 30 subtitle blocks, 30 voice dubs, final mix, stems, shorts, thumbnail and QC evidence.
- The production manifest has `project_status=PAUSED`, `operational_freeze.status=ACTIVE`, `production_status=BLOCKED`, `release_authorization=SUSPENDED`. The freeze permits read-only audit/backup and work on the blocking/control mechanism; it prohibits episode production, generation, editing, QC as a production stage, packaging and release. Historical PASS/GitHub Releases do not lift the freeze.
- Core media adapter pins: `genesis_core_v09.py` blob `a55d3dee03524c650ed173c537c12dd7ef6f770166d4b12836d8a5c9d9e42b17`; `media_adapters_v07.py` blob `903dff852f4b60e1b35e3bafc51e85891a6c92fc1976f06dc740a1ff53f7462c`; independent verifier `independent_witness_v01.py` blob `5c2273d39f9d15c7e3a5fa0b3c6cb7ac1840ceb3a05e75b9ae150732faaafffe`.
- The new Core media test uses a synthetic ffmpeg-generated master and returns HOLD; it does not run EP001/EP002 production or release. The adapter currently wraps the generic `genesis_pipeline_v07` path; it does not yet invoke the canonical `real_video_engine.py` episode contract.
- Current generic media QA checks stream presence and a minimum duration. It does not yet enforce the full episode-specific profile (expected duration, dimensions, FPS, audio loudness/true peak, voice-window coverage, captions, luma/flash checks, derived formats and human reviews).
- `sandbox_root` provides path confinement, not OS-level process isolation. The media worker launches a configured command with `subprocess`; no container/namespace boundary is established by this adapter. It is therefore a mechanism test, not a production sandbox.
- Decision: preserve the canonical episode pipeline and project-wide freeze. Next integration must connect Core to the existing episode engine and G0–G7 gate adapter, require actual OS isolation for untrusted workers, and bind the complete episode acceptance policy before any production authority can be considered.


## Real episode-engine preflight integration (2026-12-23)

The runtime adapter `real_video_runtime_v08.py` now invokes the checked-in `GENESIS/production/apo-chemu/scripts/real_video_engine.py` in read-only `preflight` mode with `--check-inputs` before it invokes ART, ASSEMBLE or VERIFY. The engine's new flag verifies the episode contract and all referenced audio inputs (dubs, SFX, beds and jingle) without creating or changing production artifacts. A missing input fails closed before rendering begins.

The adapter exposes `RealVideoEngineWorker.preflight()` so the same exact check can be executed and inspected without starting production. Tests exercise the actual EP002 engine/config pair, compare release-artifact hashes before/after preflight, and inject a missing audio path. These tests are validation-only: they do not render, mix, package or release media.

This does not authorize EP003 production. The apo-chemu freeze remains ACTIVE; production stays BLOCKED until its existing owner-defined approvals are supplied and the pause is explicitly lifted.
