# Test run evidence — 2026-12-24 (audit session 3)

**Статус:** VALID — живое исполнение полного набора тестов на локальном клоне `main`.
**Проверенный HEAD:** `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b` (main на момент среза).
**Среда:** Linux x86_64, Python 3.12.16 (CPython), ffmpeg 7.1.5 + ffprobe 7.1.5, чистый процесс на модуль.
**Метод:** каждый тестовый модуль запускался ИЗОЛИРОВАННО: `timeout 180 python3 -m unittest -v <module>` из своего каталога (root — 48 модулей, подкаталоги — 93 модуля: production-cycle-212 (77), apo-chemu/tests (4), full-cycle-1585 (1), AAPS/registry (4), AAPS/integrations/genesis (5), AAPS/integrations (2)). Перед прогоном — `python3 -m compileall`: 0 синтаксических ошибок.

## Сводка

| Метрика | Значение |
|---|---|
| Исполнено модулей | 141/141 (0 не импортировались, 0 зависаний/таймаутов) |
| Исполнено тестов | 2029 |
| PASSED | 2027 |
| SKIPPED | 1 (by-design skip в адаптерных тестах) |
| FAILED | 0 |
| ERROR | 1 — только ENV, не дефект кода |
| Модулей с кодом возврата 0 | 140/141 |
| Максимальное время модуля | 4 c (нет тестов дольше 180 c) |

## Единственный ненулевой код возврата

| Модуль | Каталог | Код | Причина |
|---|---|---|---|
| `test_commons_live_smoke` | `AAPS/integrations/genesis` | 1 | ENV: отсутствует пиннутый внешний пакет COMMONS (`rtynbirf/commons` @ `7e2020a6…`, SPEC-0011) — `ModuleNotFoundError: No module named 'taskgraph'`. Адаптер намеренно переводит это в `TaskGraphAdapterError("COMMONS taskgraph is not installed; install the pinned COMMONS package")` (`AAPS/integrations/commons_taskgraph_adapter.py:50-56`). Это by-design «live smoke»-модуль, а не дефект кода; соседний `AAPS/integrations/test_commons_taskgraph_adapter.py` корректно пропускается через `skipIf`. |

## Подтверждённые зелёные зоны (выборочно, с реальным ffmpeg)

- `test_one_run_real_media_v07` (2 теста) и `test_genesis_core_media_v09` (4 теста) — реальное кодирование lavfi-синтезированного A/V (H.264/AAC) end-to-end.
- `test_real_video_runtime_v08` — 14 тестов OK; `test_visual_qa_v09` — 5 OK (включая guard недопустимого сэмплирования до запуска ffmpeg); `test_media_runtime_bridge_v07` — 7 OK.
- `test_distributed_v09` — 21 тест, 3.3 c, race-free.
- `test_v05` — 33 теста; production-cycle-212 — 77 модулей; full-cycle-1585 mutation suite — 22 теста.

## Границы достоверности

- Доказано поведение ТОЛЬКО на Python 3.12.16 / Linux / ffmpeg 7.1.5. На других версиях Python результаты не проверялись.
- 98 медиа-файлов (`*.wav`/`*.mp4` под `GENESIS/production/apo-chemu/assets/`) отсутствовали в локальном клоне (не влияют: все исполнявшиеся тесты синтезируют fixture'ы через `ffmpeg -f lavfi`; ни один тест на них не ссылается).
- Зелёный набор тестов НЕ доказывает production-приёмку фильма и не устраняет статически найденные дефекты кода (см. журнал аудита, раздел CD-01…CD-18).
- Сырые логи исполнения сохранены вне репозитория (3,757 строк); в репозиторий фиксируется эта сводка и `MODULE_STATUS.tsv` (141 строка: модуль | каталог | exit | wall-сек).

## Файлы

- `MODULE_STATUS.tsv` — машиночитаемая таблица 141 модуля.
- `SHA256SUMS.txt` — контрольные суммы файлов этой директории.
