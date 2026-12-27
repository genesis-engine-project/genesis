# Singular offline providers (свой image-ref + local TTS)

Репозиторий развития: `genesis-engine-project/genesis`.
Вендоры не используются.

## Доказанный прогон tech_30s

```bash
python tools/produce_episode.py \
  GENESIS/production/apo-chemu/scripts/examples/tech_30s.txt \
  --config providers_singular.json \
  --work /tmp/tech30s_work
```

`providers_singular.json` в корне репо (пути эталонов от корня).

Результат: `work/assets/release/ep999/ep999_master_16x9_v1.mp4` + `provenance.json`.
Статус: `TEST_ONLY` (offline singular, не выпуск; РШ-027).
