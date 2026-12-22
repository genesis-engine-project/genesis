# Provenance — Production capability

- Capability: CAP-PROD-001
- Target implementation: `genesis_pipeline_v07.py`, `real_video_runtime_v08.py`, `media_adapters_v07.py`, production engine under `GENESIS/production/apo-chemu/`.
- Source lineage: imported `rtynbirf/genesis-v05`; import method and history conversion are documented in `docs/migration/HOME_ESTABLISHMENT.md`.
- Observed behavior: real engine worker can invoke ART/ASSEMBLE/VERIFY; independent final-master QA rechecks the exact master; package worker requires matching QA evidence.
- Tests: `test_one_run_real_media_v07.py` uses synthetic test media; `test_real_video_runtime_v08.py` tests the adapter with fixtures.
- Status: PARTIAL and production BLOCKED by the project-wide pause in `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json`.
- Next: keep production paused; complete runtime/authority work and obtain the exact human sign-offs before any real project run.
