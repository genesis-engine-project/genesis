# AUDIT · Консолидированный аудит репозитория `genesis-engine-project/genesis` — 2026-12-24

| Параметр | Значение |
|---|---|
| Baseline | main @ `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b` (2026-12-23 08:30 +0300, «Fail closed on programmatic GENESIS loop execution») |
| Аудитор | POLIMAT+MULTIAGENT: оркестратор + 3 параллельных агента (аудит кода · аудит гигиены GitHub · дайджест прежних аудитов) |
| Метод | GitHub REST API + локальный клон + построчный разбор ключевых модулей + локальный прогон тестов + сверка выводов с ветками `audit/repository-deep-audit-2026-12-23` и `audit/repository-assessment-2026-12-24` |
| Правила дома | Соблюдены (AGENTS.md): числа только из прогонов; witness/CI не ослаблялись; branch protection не обходится — отчёт доставлен в репо через PR |

**Состав репо на baseline:** 1191 tracked-файл · 2168 коммитов · 86 каталогов в дереве · 89 корневых py-модулей (~19 021 строк не-тестового кода) · 141 тест-файл · 15 workflow yml · 53 ветки (44 `agent/*`) · 0 тегов · 0 релизов · открытых issues: 0 · открытых PR: 24 (14 ready / 10 draft) · MIT · public.

---

## 0. Резюме (TL;DR)

Система — добротный, честно задокументированный «переезд» исполняемого ядра GENESIS в новый дом. Ядро линии v0.5→v0.10 сильное (fail-closed семантика, провенанс, свидетели, чистые subprocess-контракты), но **идентификационные артефакты репо всё ещё описывают старый дом `rtynbirf/genesis-v05`**, 92,5 % веса дерева — mp4/wav в git, а GitHub community-файлы отсутствуют. Критических интеграционных дефектов в ядре нет; есть 13 точечных кодовых дефектов и 9 CI/репо-дефектов, все с точными координатами.

| Ось готовности | Знаменатель | Оценка |
|---|---|---|
| **A. Исполнимое ядро** (17 ключевых модулей/линий) | среднее экспертных оценок аудита | **81,1 %** |
| **B. Production-контур «А ПОЧЕМУ?»** | 20 из 32 врат PASS (`PRODUCTION_PIPELINE.json` v1.9) | **62,5 %**, статус PAUSED |
| **C. Гигиена репо** (community standards GitHub) | чек-лист 15 пунктов (§2.3) | **36,7 %** |
| **D. CI-зрелость** | 4 метрики workflows (§2.4) | **56,7 %** |
| **Сводная** | среднее четырёх осей | **59,2 %** |

Единого «процента продукта» без знаменателя не существует — все предыдущие аудиторы это зафиксировали, мы согласны. Свидетельство свежести: **410/410 unittest OK** локально на baseline (ffmpeg/ffprobe в наличии), рабочее дерево после прогона чистое.

---

## 1. Масштаб и стек

- **Язык:** Python 3 (stdlib-only в исполняемом ядре — закон дома), 283 py-файла, 485 md, 240 json, 16 yml, 88 wav, 10 mp4.
- **Вес:** ~310 МБ tracked-дерева, из них **286,8 МБ (92,5 %) — медиа-ассеты** `GENESIS/production/apo-chemu/assets/` (138 файлов; топ: `animatic_scratch_v1.mp4` 39,5 МБ, `ep002_master_16x9_v1.mp4` 38,7 МБ, 8 stem-файлов по 12,48 МБ). `.git` — 209 МБ.
- **Слои:** корень — версионная линия ядра v0.5 (lattice/meta-operator/witness) → v0.6 (operator space, planner, runtime) → v0.7 (media adapters, pipeline, Final Artifact Gate) → v0.8 (real video runtime) → v0.9 (distributed store, visual QA, core) → v0.10 (creative discovery) → v0.1-механизмы (loop, contracts, supervisors, registries); каталоги `GENESIS/production/cycle-212` (исполнимый цикл 212 items), `GENESIS/production/apo-chemu` (продакшн «А ПОЧЕМУ?»), `AAPS`, `docs/` (migration, architecture, provenance, assurance, security, governance), `tools/`, `pentad/`, `demo/`.
- **CI:** 15 локальных workflow, все actions SHA-pinned, permissions объявлены, `pull_request_target` нет.

---

## 2. ЧТО СДЕЛАНО — проценты с открытыми знаменателями

### 2.1 Ось A — исполнимое ядро: 81,1 %

Среднее по 17 модулям/линиям, каждый оценён по трём критериям (реализовано / заявлено / протестировано). Полные обоснования — у агентов аудита; главные минусы каждого модуля перечислены в §4.

| Модуль | Оценка | Ключевое состояние |
|---|---:|---|
| `sandbox_execution_v01.py` | 92 % | Docker-изоляция образцово: no-network, digest-pin, kill-verify |
| `genesis_pipeline_v07.py` | 90 % | Final Artifact Gate честный; атомарный release через mkstemp+replace |
| `distributed_v09.py` | 88 % | SQLite WAL, `BEGIN IMMEDIATE`, claim-token, CAS failover; 21 тест |
| `genesis_core_v09.py` | 87 % | ворота Decree/Authority, hash-chain + fsync, fail-closed |
| `media_adapters_v07.py` | 87 % | symlink/TOCTOU-защита; минус: обход `input_path` (B-05) |
| `runtime_v06.py` | 85 % | локи, откат после persist-ошибки; минус: temp-гонка, без fsync (B-06) |
| `planner_v06.py` | 85 % | DAG, параллельные пакеты, ресурсные блокировки |
| `intent_runtime_v08.py` | 85 % | one-call Intent → артефакт |
| `visual_qa_v09.py` | 85 % | PPM-парсер с лимитами, TOCTOU-снапшот |
| `genesis_recovery_v01.py` | 85 % | UNKNOWN-семантика, без false-PASS |
| `independent_witness_v01.py` | 85 % | независимый пересчёт |
| `integrity_model_v01.py` | 85 % | fail-closed реестр критериев |
| `real_video_runtime_v08.py` | 80 % | контракты SHA/размер; завязан на `real_video_engine.py` вне корня |
| `creative_discovery_v10.py` | 78 % | гейты и различимость честные; минус: усечение пространства (B-07) |
| линия v0.5 (lattice, meta_operator, witness_v05, reconcile, engine_v0_2) | 72 % | демо-уровень; обрезка `R_ij[:8]` (B-02) |
| `genesis_loop_v01.py` | 70 % | закон целостности реализован; rlimits молча теряются (B-04) |
| `llm_anthropic_v01.py` | 40 % | нет обработки ошибок; тестов нет (B-09) |

### 2.2 Ось B — production «А ПОЧЕМУ?»: 62,5 %

По машинно-проверяемым вратам `PRODUCTION_PIPELINE.json` v1.9: **20/32 PASS**, `project_status=PAUSED`, `operational_freeze=ACTIVE`, `release_authorization=SUSPENDED`. Пауза — осознанный guardrail, не дефект. Готовность кинопроизводства как продукта: UNKNOWN / NOT ESTABLISHED (честная формулировка сохранена из конституции).

### 2.3 Ось C — гигиена репо (community standards): 36,7 %

Счёт: ✅=1, ⚠️=0,5, ❌=0 → 5,5 из 15.

| Пункт | Статус | Деталь |
|---|---|---|
| README.md | ✅ | подробный (25,9 КБ), но с устаревшим паспортом (B-20) |
| LICENSE | ✅ | MIT, владелец указан |
| Description | ✅ | есть |
| SECURITY.md | ✅ | канал: Private vulnerability reporting, SLA 24 ч; жаргон дома непонятен внешнему репортеру |
| CODEOWNERS | ⚠️ | `.github/CODEOWNERS` валиден, но единственный владелец; корневой дубль 12 байт — мёртвый файл (GitHub читает только `.github/`) |
| CHANGELOG.md | ⚠️ | есть, но запись-заглушка `## [x.y.z] - 2026-12-DD` |
| CITATION.cff | ⚠️ | `repository-code` указывает на чужой репо `rtynbirf/genesis-v05`; version 0.5.0 при 0 релизов |
| topics | ❌ | пусто |
| homepage | ❌ | пусто |
| CONTRIBUTING.md | ❌ | нет |
| CODE_OF_CONDUCT.md | ❌ | нет |
| ISSUE_TEMPLATE | ❌ | нет |
| PULL_REQUEST_TEMPLATE | ❌ | нет |
| Releases | ❌ | 0 |
| Теги | ❌ | 0 |

### 2.4 Ось D — CI-зрелость: 56,7 %

| Метрика | Значение | Деталь |
|---|---:|---|
| SHA-пины actions | 33/33 = **100 %** | лучший practice; но setup-python — два разных SHA (7+7), upload-artifact — два (3+1) |
| timeout-minutes | 3/15 = **20 %** | 12 workflow без лимита времени |
| concurrency | 5/15 = **33,3 %** | у 10 нет отмены параллельных прогонов |
| PR path-фильтры | 11/15 = **73,3 %** | расхождения push/PR в 2 AAPS-workflow (B-15) |

### 2.5 Сводная и свидетельства

Сводная 59,2 % = (81,1 + 62,5 + 36,7 + 56,7) / 4. Это доля готовности «механизма в целом по четырём осям», не «процента кода».

**Свежие прогоны (2026-12-24, Python 3.12.16, ffmpeg/ffprobe в системе):**

```
python3 -m unittest discover -s . -p "test_*.py"
Ran 410 tests in 7.918s — OK   (exit 0, рабочее дерево чистое, baseline 6357fead)
```

**CI на main:** последние прогоны всех 12 запускаемых workflow — `success`, но на точном HEAD `6357fea` запускались только 3 из 15 (integrity-contracts, genesis-v05-watch, pentad); остальные — на более старых HEAD по path-фильтрам. Это корректное поведение фильтров и одновременно корень проблемы required-check (B-14).

---

## 3. ЧТО НЕ СДЕЛАНО

### 3.1 Продукт (движок и производство)

1. **q̂ как теорема** — путь Банаха оценён на парах типов, не на всех парах состояний (KNOWN_ISSUES №1).
2. **Свидетель с независимой семантикой** — вторая реализация правил, не делящая код с генератором (KNOWN_ISSUES №4).
3. **Bridges-композит / пересмотр Budget(24)** (KNOWN_ISSUES №2, TODO).
4. **Автоматическое изобретение новых типов операций** — v0.6 умеет версионировать/заменять наборы правил, но не изобретать операции (KNOWN_ISSUES №3).
5. **Мультихостовое хранилище** — distributed_v09 координирует процессы через общий файловый корень; сетевой магазин (S3/OSS-класс) не реализован (README:125, TODO:52–54 частично устарели: сами leases/очереди реализованы).
6. **Эстетическая/редакторская приёмка** — ffprobe- и пиксельный QA — структурная живость, не эстетика; остаётся человеческим решением (README:93, 125).
7. **VBench-1.0/2.0** — объективный QC видео, рубеж R3 (TODO).
8. **GEN-PROD-071 story phases** — фазировка истории на основе структуры 070 (TODO).
9. **Паспорт целостности артефакта** (OAIS/PREMIS/BagIt, S11–S15) → R5 Release Evidence (TODO).
10. **revomat-автомат** — отложено до подтверждения необходимости (KNOWN_ISSUES №5).
11. **Production un-pause** — требуются утверждение сценария и человеческие sign-offs; release-ворота G6+ закрыты приостановкой.
12. **Тесты для `llm_anthropic_v01.py` и `source_event_import_v01.py`** — отсутствуют вовсе.

### 3.2 Репозиторий и инфраструктура

13. Community-файлы: CONTRIBUTING, CODE_OF_CONDUCT, ISSUE_TEMPLATE, PR_TEMPLATE — все отсутствуют (§2.3).
14. Теги/релизы — 0 при существующих CITATION.cff и CHANGELOG.
15. Git LFS / внешнее хранилище для 286,8 МБ медиа — не настроено.
16. Требуемый required-check на каждый PR (эмитация контекста) — готов PR #55, не слит.
17. Линт/формат/метрики кода: ни pytest.ini, ни ruff, ни pre-commit, ни pyproject.toml.
18. Зависшие ветки: 44 `agent/*` не удалены после слияния/остановки работ.
19. `docs/provenance/` — отличный материал, но не опубликован (нет GitHub Pages).
20. Полнота семантического аудита кода: прежние аудиторы разобрали ~5 % (12 из 283 py), наш аудит — ключевые 17 модулей корня; AAPS-подсистема и содержимое 485 md-документов не проходили содержательный аудит ни разу.

---

## 4. БАГИ И ОШИБКИ

Все координаты проверены чтением кода на baseline `6357fead`. Критичность: HIGH = ломает гарантию/гейт, MED = скрытая деградация или CI-риск, LOW = дефект качества.

### 4.1 Код ядра

| ID | Крит. | Место | Дефект | Как чинить |
|---|---|---|---|---|
| B-01 | MED | `distributed_v09.py:850–852` | CLI `main()` всегда возвращает 0 независимо от `final` (FAILED/BLOCKED/STUCK) — автоматизация по exit-коду не видит провал прогона | маппинг состояния на exit-код (0=RELEASED, 1=FAILED, 2=BLOCKED, 3=STUCK) |
| B-02 | MED | `reconcile.py:79` | `enumerate(r["R_ij"][:8])` — конфликты сверх 8 молча обрезаются при записи в хеш-журнал; нарушает собственный гарант «противоречия не разрешаются молча» (reconcile.py:14–15) | снять обрезку или fail-closed при переполнении |
| B-03 | MED | `reconcile.py:91–92` | `C_conflicts_recorded` проходит вакуумно (`all([])==True`), если `R_ij` не вложен в provenance; компенсируется witness_v05.py:129–149, но собственная функция слепа | проверять наличие ключа явным образом |
| B-04 | MED | `genesis_loop_v01.py:52–53` | `except Exception: pass` вокруг `setrlimit` — лимиты CPU/памяти молча теряются, «код под ограничениями» становится кодом без ограничений | логировать и делать fail-closed на не-Linux |
| B-05 | MED | `media_adapters_v07.py:189–204` | `inputs["input_path"]` подставляется в команду без проверки (дескрипторные входы идут через `store.resolve()`) — произвольный локальный путь достигает провайдера; противоречит README:91 | проводить все входы через resolve |
| B-06 | MED | `runtime_v06.py:131–134` | персистенция в фиксированный `registry.json.tmp` + `os.replace` без fsync; лок per-instance — два процесса на одном `storage_dir` затирают temp друг друга | mkstemp-уникальный temp + fsync перед replace |
| B-07 | MED | `creative_discovery_v10.py:348–351` | перебор декартова произведения обрывается по `max_candidates` в лексикографическом порядке — хвост пространства гипотез никогда не порождается, отчёт заявляет `generated=N` без указания отсечённого остатка | стратифицированный/случайный обход + явное «truncated: k» в отчёт |
| B-08 | MED | `test_v05.py` + CI-шаги `lattice.py fixed_point_run.json`, `run_operator_genesis.py operator_genesis_run.json` | прогоны перезаписывают закоммиченные артефакты в корне — локальный запуск мутирует рабочее дерево | вывод в tmp/каталог артефактов, коммит только по явному решению |
| B-09 | LOW | `llm_anthropic_v01.py:16` | `os.environ["ANTHROPIC_API_KEY"]` без обработки отсутствия (сырой KeyError); сетевые ошибки не обрабатываются; модель по умолчанию `"claude-sonnet-5-6"` (стр. 9) — сомнительное имя | explicit-fail с внятным сообщением; имя модели в конфиг |
| B-10 | LOW | `media_adapters_v07.py:253` | `float(data["format"]["duration"])` падает ValueError при ffprobe `"N/A"` — QA-воркер крашится вместо вердикта FAIL | guard + вердикт FAIL |
| B-11 | LOW | `worker_evolution_v01.py:118–119` | `except Exception: pass` вокруг `_emit(journal, ...)` — потеря записи журнала эволюции молча | fail-closed или счётчик |
| B-12 | LOW | `genesis_loop_v01.py:206` | предикат «нет тихой мутации» возвращает True вакуумно, когда артефакт отсутствует и в source, и в target | явная проверка required_outputs |
| B-13 | LOW | `genesis_loop_v01.py:239` | default `--llm llm_anthropic_v01.py` — относительный путь, работает только из корня репо | абсолютный путь/пакетная ссылка |

### 4.2 CI и workflows

| ID | Крит. | Место | Дефект | Как чинить |
|---|---|---|---|---|
| B-14 | HIGH | ruleset `main-stream0-gate` + `integrity-contracts.yml` paths | требуемый check не эмитится на PR, где изменённые файлы не совпадают с `paths:` (docs-only PR → `mergeable_state=blocked` навсегда). Корневая причина подтверждена прежними аудиторами (GH-58) и жива | слить PR #55 «emit required integrity check on every pull request» (ready); не ослаблять ruleset |
| B-15 | MED | `aaps-cycle-registry.yml:42` vs `:44–46`; `aaps-genesis-integration.yml` (push 6 путей / PR 4) | расхождения path-фильтров push vs pull_request (GH-23); проверено на main — проблема в этих двух файлах, в `integrity-contracts.yml` уже синхронизировано (16=16) | слить PR #53 (draft) после B-14 |
| B-16 | MED | 12 из 15 workflow | нет `timeout-minutes` — зависший job ест минуты раннера | `timeout-minutes: 15` на job-уровень |
| B-17 | MED | `pentad.yml` | cron-джоб коммитит напрямую в main; шаги `--tick … || echo`, `git commit … || echo`, `pull --rebase … || true` без финального `exit 1` — workflow зелёный даже если все пуши провалились (подтверждено предшественниками как F-02A и перепроверено) | строгая цепочка с `set -euo pipefail`, отдельный publisher, ограничения путей `dm/**` |
| B-18 | MED | `source-account-audit.yml` | push-триггер привязан к агент-ветке `agent/implement-agreements-wave-1`; `contents: write` при «read-only audit» в названии; `continue-on-error: true` на шаге публикации — зелёный статус при неудачной публикации доказательств | снять веточный триггер, разделить read/publish, убрать continue-on-error |
| B-19 | LOW | все 15 workflow | расползание SHA-пинов: setup-python два SHA (7+7), upload-artifact два (3+1) | унифицировать на один SHA (Dependabot уже обновляет) |

### 4.3 Идентичность и гигиена репо

| ID | Крит. | Место | Дефект | Как чинить |
|---|---|---|---|---|
| B-20 | HIGH | `README.md:14–16` | паспорт «343 файла / 29 папок / 188 коммитов / 2026-12-16 / 1 релиз» при факте 1191 / 86 / 2168 / 2026-12-23 / 0 — паспорт описывает умерший дом genesis-v05 | **исправляется в PR настоящего аудита** |
| B-21 | HIGH | `CITATION.cff` | `repository-code: https://github.com/rtynbirf/genesis-v05` — чужой репозиторий; `version: 0.5.0`, `date-released: 2026-11-28` при 0 тегов/релизов | переписать на `genesis-engine-project/genesis`, синхронизировать с первым тегом |
| B-22 | MED | `README.md:3,5,21` | картинки с `cdn.jsdelivr.net/gh/rtynbirf/genesis-v05@main/...` — внешний дом; при его удалении README остаётся без графики; локальные копии svg/png есть | перевести на локальные пути (после подтверждения владельцем — канон стиля) |
| B-23 | MED | `SHA256SUMS.txt` | все 6 записей ссылаются на отсутствующие zip (`GENESIS_v0_6_1_PROCESS_FIXED_POINT.zip` …) — мёртвый манифест наследия | перегенерировать по факту или удалить |
| B-24 | MED | `llms.txt`, `INV_LEDGER.jsonl` | оба описывают `rtynbirf/genesis-v05`, head `d43ece83d037` — устаревшая идентичность | переписать под этот дом |
| B-25 | MED | `CHANGELOG.md:123` | запись-заглушка `## [x.y.z] - 2026-12-DD` — невалидный semver и плейсхолдер даты | заменить реальной версией/датой |
| B-26 | LOW | `CODEOWNERS` (корень, 12 байт) | GitHub читает только `.github/CODEOWNERS` — корневой файл мёртвый дубль | удалить корневой |
| B-27 | LOW | `REPO.txt` (860 КБ) | черновик плана миграции с непрезентабельным текстом в корне public-репо | перенести в `docs/migration/archive/` или удалить |
| B-28 | LOW | `ДОРОЖНАЯ-КАРТА.md` (корень + `GENESIS/production/apo-chemu/root/ДОРОЖНАЯ-КАРТА.md`) | кириллические имена ломают git-квотинг и ссылки; каталог `root/` внутри production-пакета лишний | переименовать в латиницу (`ROADMAP_RU.md`), каталог `root/` устранить |
| B-29 | LOW | `README.md:95,181` | `real_video_engine.py` упомянут как будто в корне; фактически он в `GENESIS/production/apo-chemu/scripts/` | уточнить путь в README |
| B-30 | LOW | `TODO.md:52–54` | «distributed leases не реализовано» при реализованном `distributed_v09.py` (856 строк, 21 тест) | обновить TODO (частично закрыто) |

### 4.4 Закрыто после предыдущих аудитов (подтверждено)

| Было | Статус | Чем закрыто |
|---|---|---|
| Fail-open программного запуска GENESIS loop | ЗАКРЫТО | `6357fead` (baseline): fail-closed + тест + `docs/GENESIS_LOOP.md` |
| Digest drift review-пакетов | ЗАКРЫТО | `bec800d` (fail-closed stale digest gate) + `d917f24` |
| Checker bootstrap fallback из PR | СОННЫЙ | checker уже на main; fallback не активируется |

### 4.5 Что проверено и чисто

По всему дереву **не найдено**: `shell=True`, `os.system`, `eval`/`exec` вне контролируемого `genesis_loop_v01.py:57`, `md5`, mutable default arguments, маркеров TODO/FIXME/XXX/HACK (0). Все `subprocess.run` — списками аргументов, с timeout и явной проверкой returncode (образцово: `sandbox_execution_v01.py:120–204`, `visual_qa_v09.py:126–135`). `except Exception` в v0.9/v01-модулях — это осознанный fail-closed → `UNKNOWN`/`NOT_ESTABLISHED`, соответствует конституции. Секреты только через env; захардкоженных путей/хостов нет. SQLite-координация (`BEGIN IMMEDIATE`, claim-token, CAS) — гонок не найдено.

---

## 5. ПРЕДЛОЖЕНИЯ ФИЧ — из многовековых работающих мировых практик

### 5.1 Инженерия репо и CI

| ID | Фича | Практика-источник | Обоснование |
|---|---|---|---|
| F-01 | Git LFS для `*.mp4`, `*.wav` (+ `.gitattributes`), иммутабельные master-файлы — в GitHub Releases | большие бинарники в git — антипаттерн; GitHub Docs «About large files» | clone падает с сотен МБ; 92,5 % веса дерева — медиа |
| F-02 | Semver-тег `v0.10.0` + GitHub Release с цитатой CHANGELOG; CITATION.cff синхронно | semantic versioning + releases | CITATION и CHANGELOG уже есть — им не хватает цели |
| F-03 | GitHub Pages из `docs/provenance/` (index.md уже существует) | docs-as-code | витрина провенанса для внешних наблюдателей |
| F-04 | `pyproject.toml` (PEP 621) + `pytest.ini` + `.python-version` (3.12) + `Makefile` + `.editorconfig` | стандарт упаковки Python | 283 py-файла и 141 тест живут без единого манифеста; python-version в workflows разнится 3.11/3.12 |
| F-05 | Hardening CI: `timeout-minutes`, `concurrency.cancel-in-progress`, наименьшие permissions per job, единый SHA-пин setup-python | best practices GitHub Actions / OWASP CI-CD | 12 workflow без timeout; write-разрешения шире нужного |
| F-06 | CodeQL-анализ + secret scanning + push protection | штатная безопасность GitHub | репо про автономных агентов — атака через подсказки/секреты реалистична |
| F-07 | SBOM (CycloneDX) + release attestations (provenance в духе SLSA) на каждый Release | SLSA / supply-chain | у репо уже есть культура digest/provenance — осталось вынести на уровень релизов |
| F-08 | Hermetic-раннеры: пин версий ffmpeg/ffprobe (или контейнер) для media-QC | воспроизводимость сборок | CI-вердикты медиа зависят от версии ffprobe на раннере |
| F-09 | Тест-маркеры fast/media + разделение suites (сейчас монолит 50+ шагов в `genesis-v05-watch`) | pytest/unittest-практики | быстрее обратная связь, меньше шумных провалов |
| F-10 | Автогенерируемая страница статуса (run_manifest.json + CI runs → Pages) | observability | «числа только из прогонов» получают постоянную витрину |

### 5.2 Продуктовые

| ID | Фича | Обоснование |
|---|---|---|
| F-11 | Абстракция backend DistributedStore (файловый/S3/OSS) — мультихост | TODO:52–54; единственный не-закрытый рубеж распределённой линии |
| F-12 | HUMAN_GATE (069, un-pause производства) через GitHub Environment approvals | штатный механизм GitHub «required reviewers» вместо самописных подписей |
| F-13 | N-version свидетель + дифференциальный/фузз-тест семантики правил | KNOWN_ISSUES №4; вторая реализация ловит класс ошибок, недоступный одному свидетельству |
| F-14 | Интеграция VBench-1.0/2.0 как объективного QC | уже в TODO (рубеж R3); закрывает разрыв «структурная живость ≠ качество» |
| F-15 | GEN-PROD-071 story phases на базе 070 | уже в TODO; следующий исполняемый шаг концептуальной цепочки |
| F-16 | Паспорт целостности артефакта OAIS/PREMIS/BagIt → R5 Release Evidence | уже в TODO (S11–S15); мировая практика архивной долговечности |

---

## 6. НАВЕДЕНИЕ ПОРЯДКА ПО ТРЕБОВАНИЯМ GITHUB — ЧТО ПЕРЕДЕЛАТЬ И КАК

Требования GitHub разделены на **обязательные** (branch protection, least-privilege токены, синтаксис CODEOWNERS с владельцами, имеющими write, осторожность с untrusted PR, SHA-пины) и **community standards** (файлы здоровья, templates, topics, releases). Ниже — порядок действий.

### P0 — критично (неделя)

| # | Что переделать | Как именно |
|---|---|---|
| P0-1 | README-паспорт | Привести строку 16 к факту: `1191 / 86 / 2168 / 2026-12-23 / 0` — **сделано в PR настоящего аудита**; дальше — генерировать из дерева, как рекомендовали предшественники |
| P0-2 | Required-check emission | Слить PR #55 (ready): эмитация integrity-контекста на каждый PR; ruleset не ослаблять. После — PR #53 (path-фильтры AAPS) |
| P0-3 | Community-файлы | Добавить `CONTRIBUTING.md` (stdlib-only, `python3 -m unittest`, fail-closed CI, append-only журналы), `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1), `.github/ISSUE_TEMPLATE/bug_report.yml` + `feature_request.yml` (GitHub issue forms), `.github/PULL_REQUEST_TEMPLATE.md` (Intent / Scope / Tests / Evidence / Risks / Rollback — совпадает с их AGENT_CONTRACT.md) |
| P0-4 | Медиа → LFS/Releases | `.gitattributes`: `GENESIS/production/apo-chemu/assets/**/*.mp4 filter=lfs`, `.../*.wav filter=lfs`; историю не переписывать без явного приказа владельца (осознанное решение через `git filter-repo`) |
| P0-5 | CITATION.cff | `repository-code` → `https://github.com/genesis-engine-project/genesis`; version/date — синхронно с первым тегом |
| P0-6 | CHANGELOG | Заменить заглушку `## [x.y.z] - 2026-12-DD` на `## [0.10.0] - 2026-12-24` (или `[Unreleased]`) |

### P1 — важно (2 недели)

| # | Что переделать | Как именно |
|---|---|---|
| P1-7 | CI-гигиена | `timeout-minutes: 15` во все 12 job; `concurrency: {group: ${{ github.workflow }}-${{ github.ref }}, cancel-in-progress: true}`; унифицировать SHA setup-python; снять push-триггер с agent-ветки в `source-account-audit.yml`; убрать `continue-on-error` на публикации |
| P1-8 | pentad.yml | `set -euo pipefail`; запись ограничить `dm/**`; обязательный `exit 1` при провале пуша |
| P1-9 | Теги и релизы | Тег `v0.10.0` + Release с CHANGELOG-цитатой и SHA256SUMS перегенерированным под реальные файлы |
| P1-10 | Ветки | Settings → «Automatically delete head branches»; удалить 44 слитых/остановленных `agent/*` (`git branch -r --merged main`); правило именования `agent/<task>-<nn>` сохранить |
| P1-11 | Topics + homepage | `autonomous-agents`, `ai-film-production`, `constitutional-ai`, `evidence-driven`, `fixed-point`, `python`, `stdlib-only`, `workflow-orchestration`, `provenance`, `witness-system`, `generative-video`, `research-engineering`; homepage — будущая Pages |
| P1-12 | Переезд корневых артефактов | `REPO.txt` → `docs/migration/archive/`; `REPORT.md`, `WORK_REPORT.md`, `GENESIS_3_1_EVALUATION_2026-12-21.md` → `docs/reports/`; `fixed_point_run.json`, `operator_genesis_run.json`, `hologram.json`, `INV_LEDGER.jsonl` → `data/runs/`; `banner.png` → в `.github/` или удалить; `llms.txt` переписать под этот дом; `SHA256SUMS.txt` удалить/перегенерировать |
| P1-13 | Имена и дубли | `ДОРОЖНАЯ-КАРТА.md` → `docs/ROADMAP_RU.md` (латиница), устранить каталог `apo-chemu/root/`; удалить корневой `CODEOWNERS` (мёртвый дубль) |
| P1-14 | SECURITY.md | Добавить человеческую формулировку канала (PVR) без внутренних регалий |

### P2 — полировка (месяц)

| # | Что переделать | Как именно |
|---|---|---|
| P2-15 | Манифест Python | `pyproject.toml` + `pytest.ini` + `.python-version` + `Makefile` + `.editorconfig` (F-04) |
| P2-16 | Линт | ruff + pre-commit; включить CodeQL и secret scanning в Settings (F-06) |
| P2-17 | Pages | Публикация `docs/provenance/` + страницы статуса (F-03, F-10) |
| P2-18 | README-графика | Локальные пути вместо jsdelivr чужого дома (после подтверждения канона владельцем — B-22) |
| P2-19 | Разбить монолит | `genesis-v05-watch` (50+ шагов) → матрица джобов с уникальными именами для required checks |
| P2-20 | Синхронизация документации | README:113 (failover-семантика), README:95/181 (путь real_video_engine), TODO:52–54 (distributed реализован) |

**Порядок слияния существующих PR:** #55 (required-check) → #53 (GH-23) → #54 (assessment) и PR настоящего аудита → далее batch #30/#32/#35–#42/#44/#47/#48 (ready) по стекам зависимостей (#38→#40→#42→#50, #51→#52).

---

## 7. ДОРОЖНАЯ КАРТА

- **Немедленно (этот PR):** AUDIT.md в репо + факт-паспорт README; рекомендация слияния #55/#53.
- **0–2 недели:** community-файлы (P0-3), LFS (P0-4), CITATION/CHANGELOG (P0-5/P0-6), CI-гигиена (P1-7/P1-8), тег v0.10.0 + Release (P1-9), topics/homepage (P1-11), чистка веток (P1-10).
- **1 месяц:** кодовые фиксы B-01…B-08, тесты для llm_anthropic/source_event_import, переезд корня (P1-12), Pages (P2-17), hermetic-пины ffmpeg (F-08).
- **Квартал:** witness N-version (F-13), VBench (F-14), GEN-PROD-071 (F-15), OAIS-паспорт (F-16), мультихост-бэкенд (F-11), un-pause production через GitHub Environment approvals (F-12).

---

## 8. РЕЕСТР ПРОГРЕССА ДЛЯ СЛЕДУЮЩИХ СЕССИЙ

Продолжение — по протоколу AGENTS.md (реестр инициатив, append-only журналы, передача через пакет непрерывности). Чек-боксы обновлять при закрытии, привязывать к SHA.

- [ ] A-01 Слить PR #55 (required-check emission), проверить: docs-only PR больше не blocked
- [ ] A-02 Слить PR #53 (GH-23 path-фильтры), сверить 2 AAPS-workflow
- [ ] A-03 Слить PR #54 и PR настоящего аудита; удалить дублирующие ветки `audit/*`
- [ ] A-04 Community-файлы: CONTRIBUTING / CODE_OF_CONDUCT / ISSUE_TEMPLATE / PR_TEMPLATE (P0-3)
- [ ] A-05 `.gitattributes` + Git LFS для mp4/wav (P0-4)
- [ ] A-06 CITATION.cff → этот дом (P0-5)
- [ ] A-07 CHANGELOG: заменить заглушку (P0-6)
- [ ] A-08 Тег `v0.10.0` + GitHub Release + свежий SHA256SUMS (P1-9)
- [ ] A-09 timeout/concurrency/uniform-pins во все workflow (P1-7)
- [ ] A-10 pentad.yml: set -euo pipefail + dm/** + exit-контракт (P1-8)
- [ ] A-11 source-account-audit.yml: снять веточный триггер, убрать continue-on-error (P1-7)
- [ ] A-12 Чистка 44 agent/* веток + auto-delete head branches (P1-10)
- [ ] A-13 Topics (12 шт.) + homepage (P1-11)
- [ ] A-14 Переезд корневых артефактов в docs//data/ (P1-12)
- [ ] A-15 ROADMAP_RU.md (латиница), устранение root/, дубля CODEOWNERS (P1-13)
- [ ] A-16 Кодовые фиксы: B-01 exit-коды, B-02/B-03 R_ij, B-04 rlimits, B-05 input_path, B-06 fsync, B-07 усечение, B-08 мутация репо тестами
- [ ] A-17 Тесты: llm_anthropic_v01, source_event_import_v01
- [ ] A-18 pyproject/pytest.ini/Makefile/.editorconfig (P2-15)
- [ ] A-19 ruff + pre-commit + CodeQL + secret scanning (P2-16)
- [ ] A-20 GitHub Pages: docs/provenance + страница статуса (P2-17)
- [ ] A-21 Локальные пути README-графики (P2-18, после подтверждения канона)
- [ ] A-22 Синхронизация README/TODO с фактической семантикой (P2-20, B-29/B-30)
- [ ] A-23 Содержательный аудит AAPS-подсистемы и 485 md-документов (разрыв §3.2-20)
- [ ] A-24 Негативные динамические тесты: PENTAD fail-path, failover после kill -9, empty-manifest exit

---

## 9. МЕТОДИКА, ГРАНИЦЫ, СВИДЕТЕЛЬСТВА

**Сделано в этом аудите:** чтение ключевых документов (README, TODO, KNOWN_ISSUES, AGENTS.md, конституция-ссылки), построчный разбор 15+ корневых модулей, grep-паттерны дефектов по всему дереву, инвентаризация 15 workflow (триггеры/пины/perms/timeout), community-чек-лист, метрики дерева (размеры/типы/крупнейшие файлы), пересчёт SHA256SUMS (мёртв на 100 %), локальный прогон 410 тестов на baseline, API-сверка CI/защиты веток/PR/issues, дайджест 12 документов предыдущих аудитов (обе ветки, ~2400+6200 строк) с выделением устаревшего.

**Границы (честно):** семантический разбор покрыл не 283 py-файла, а ключевые 17 модулей корня (плюс ~5 % предшественников); динамических негативных/security-тестов не запускалось; содержимое медиа-ассетов и 485 md-документов не рецензировалось; AAPS-подсистема не аудитилась; попытка воспроизведения required-check блокировки на живом PR не проводилась (диагноз унаследован от LIVE-дельты §9.1 и подтверждён конфигурацией ruleset/workflow).

**Свидетельства:** baseline `6357fead…` · прогон: `Ran 410 tests in 7.918s — OK` (2026-12-24) · API: branch main protected=true; последние прогоны 12 workflow — success; PR: 24 открытых (#55 ready — required-check; #53 draft — GH-23; #54 draft — assessment) · предыдущие аудиты: `origin/audit/repository-deep-audit-2026-12-23` (10 документов, `audit-workspace/reports/`), `origin/audit/repository-assessment-2026-12-24` (`docs/REPOSITORY_AUDIT_2026-12-24.md`, `docs/REPOSITORY_AUDIT_DELTA_2026-12-24_LIVE.md`).


---

# LIVE DELTA — единый источник аудита, повторная проверка GitHub API

**Срез:** 2026-12-24 (после создания PR #56).  
**Канонический документ:** `/AUDIT.md`. Все новые результаты аудита добавлять сюда; предыдущие документы в `docs/` и старых audit-ветках считать историческими доказательствами/рабочими материалами, не параллельными актуальными отчётами. Не удалять их в рамках консолидации.

## A. Статус доставки этого консолидированного отчёта

- PR: [#56 — консолидированный аудит](https://github.com/genesis-engine-project/genesis/pull/56).
- Ветка: `audit/consolidated-audit-2026-12-24`.
- Head на момент проверки: `8444c2c91521b8a48a80af592b37dfb08ef026e8b066a1f2e3618b61a02b02b2`.
- Base: `main` @ `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`.
- PR открыт, не объединён; GitHub сообщает `mergeable=true`.
- Изменяются два файла: `AUDIT.md` и `README.md`. README получает краткую ссылку на единый отчёт и исправленный snapshot-паспорт.
- На точном head SHA API вернул 2 workflow runs; среди них `А ПОЧЕМУ? — agent PR gate` — completed/success. Это **не** доказательство прохождения всех трёх required contexts Ruleset и не основание объявлять PR полностью прошедшим merge gate. Нужна проверка всех contexts на одном head SHA перед merge.

## B. Актуальный PR census — исправление устаревшего числа

Повторная сверка двумя независимыми способами — REST `GET /pulls?state=open&per_page=100` и GitHub Search `state=open` — вернула одинаковый результат: **25 открытых PR**. Номера: `#56, #55, #54, #53, #52, #51, #50, #49, #48, #47, #46, #45, #44, #43, #42, #41, #40, #39, #38, #37, #36, #35, #32, #30, #28`. Предыдущие «22», «23» и «24» относятся к более ранним срезам и устарели. Для полного реестра дополнительно сохранить `updated_at`, draft/state, base/head SHA, changed files, mergeability и check runs каждого PR.

## C. Прямая проверка GitHub Ruleset — теперь CONFIRMED

Прочитан непосредственно endpoint `GET /repos/genesis-engine-project/genesis/rulesets/30273547`.

- Ruleset: `main-stream0-gate`.
- Enforcement: `active`.
- Target: branch; include: `refs/heads/main`.
- Required status contexts (строгое соответствие): `agent-pr-gate`, `selftest`, `integrity-contracts`.
- Включены правила `non_fast_forward` и `deletion`.
- `bypass_actors=[]`; `current_user_can_bypass=never`.

**Что это означает:** прямое доказательство существования активного Ruleset получено. Он требует три status contexts и запрещает non-fast-forward обновления и удаление защищённой ветки. При этом в прочитанном ruleset **не обнаружены** правила обязательного PR, обязательного review/approval, CODEOWNERS review или linear history. Не заявлять, что эти требования включены. Проверить отдельно branch protection и остальные rulesets, если они существуют.

Сопоставление с PR #55 остаётся приоритетом: его цель — гарантировать эмиссию required `integrity-contracts` check на каждом PR, чтобы path-filter не оставлял обязательный context отсутствующим/pending. PR #55 ещё не слит в base данного среза.

## D. Workflow inventory — уточнение

GitHub Contents API вернул **15 workflow-файлов** в `.github/workflows` на `main`. Это подтверждает количество файлов, но не означает, что все 15 были полностью прочитаны и сопоставлены с триггерами, permissions, secrets, timeouts, concurrency и required contexts. Полная матрица всё ещё NOT DONE.

Ранее записанные метрики 33/33 SHA-pinned actions, timeout 3/15, concurrency 5/15 и path filters 11/15 — сохранять как результаты базового локального анализа из основного аудита, а не как результат этой повторной API-проверки. Требуется воспроизводимый скрипт/таблица с workflow path и точным commit SHA.

## E. Исправление противоречий и границы процентов

Числа из основного аудита (ядро 81,1%; production 62,5%; repo hygiene 36,7%; CI 56,7%; сводная 59,2%) **не являются универсальным процентом готовности продукта**:
- 81,1% — экспертная оценка 17 выбранных ключевых модулей, а не всего 283 Python-файлов.
- 62,5% — 20/32 production gates PASS при PAUSED/SUSPENDED состоянии; PASS не означает разрешение production release.
- 36,7% — 5,5/15 community/governance пунктов по шкале PASS=1, PARTIAL=0,5, FAIL=0.
- 56,7% — агрегат четырёх CI-метрик, а не доля успешно исполняемых workflows.
- 59,2% — невзвешенное среднее четырёх разных осей с разными знаменателями. Показывать только как обзорный индекс конкретной методики, рядом с четырьмя отдельными оценками и ограничениями. Не называть «готовностью GENESIS» без оговорки.

**Надёжная текущая формулировка:** «по выбранной аудиторской методике — обзорный индекс 59,2%; production release paused; полная архитектурная, security и художественная приёмка не доказана». UNKNOWN не приравнивать к PASS и не подменять нулём.

## F. Приоритетные дефекты и замечания GitHub, уже заведённые в основном отчёте

Продолжать использовать существующие ID B-01…B-30, GH-23, GH-58 и F-01…F-16. Не плодить дублирующие ID. В частности:

1. **P0 — required-check reliability:** проверить PR #55 против contexts `agent-pr-gate`, `selftest`, `integrity-contracts`; убедиться, что каждый required context публикуется для каждого PR.
2. **P0 — source-of-truth:** текущий единый отчёт — только `AUDIT.md`; README содержит ссылку, а не отдельную конкурирующую оценку.
3. **P0 — воспроизводимость процентов:** для каждого процента хранить знаменатель, метод подсчёта, commit SHA, команду/артефакт доказательства и timestamp.
4. **P1 — governance:** Ruleset активен, но обязательные PR/review/linear-history правила в нём не обнаружены. Решение об их добавлении принимать после проверки текущего процесса и допустимых исключений.
5. **P1 — CODEOWNERS:** разделить ownership по подсистемам только на реально назначенных maintainers; затем включить требование code-owner review в Ruleset/branch protection, если это желаемый процесс.
6. **P1 — community health:** добавить CONTRIBUTING, CODE_OF_CONDUCT, issue forms (bug/feature), PR template, support/security guidance; согласовать с фактическим процессом.
7. **P1 — supply chain:** dependency pinning/lock policy, Dependency Review, Dependabot, CodeQL, secret scanning и push protection; статус каждой функции подтверждать настройками GitHub и run evidence, а не наличием YAML.
8. **P1 — artifacts:** проверить необходимость Git LFS/external object storage для тяжёлых media; не удалять committed assets до проверки ссылок, воспроизводимости и provenance.
9. **P2 — releases:** согласовать SemVer, changelog, tags/releases, SBOM и build provenance; выпускать только после acceptance contract.
10. **P2 — repo layout:** сначала import/reference/workflow/consumer census, затем compatibility shims и поэтапные перемещения. Никаких массовых переименований до карты зависимостей.

## G. Реестр измеримого прогресса для следующих сессий

| ID | Работа | Текущий статус |
|---|---|---|
| A-01 | Зафиксировать единый источник `AUDIT.md` и ссылку из README | DONE IN PR #56; merge pending |
| A-02 | Прочитать активный Ruleset main-stream0-gate | DONE; 3 required contexts подтверждены |
| A-03 | Получить точный список всех открытых PR через REST + Search и устранить count mismatch | IN PROGRESS |
| A-04 | Полная матрица 15 workflows: triggers/filters/permissions/secrets/timeouts/concurrency | NOT DONE |
| A-05 | Проверить три required contexts на head каждого PR | NOT DONE |
| A-06 | Проверить branch protection и все rulesets | PARTIAL |
| A-07 | Полный source/import/dynamic-import/entrypoint census | NOT DONE |
| A-08 | Проверить все 30 заявленных дефектов на точном baseline и текущем diff | PARTIAL |
| A-09 | Полная security posture: alerts, secret scanning, push protection, CodeQL, dependency review | NOT DONE |
| A-10 | SBOM + provenance workflow | NOT DONE |
| A-11 | Runtime/Recovery/Fencing/Witness fault-injection и независимая приёмка | NOT DONE |
| A-12 | Narrative/Dramaturgy/Directing/Media Quality acceptance benchmark | NOT DONE |
| A-13 | Проверить все открытые PR на overlap/dependency/mergeability/checks | NOT DONE |
| A-14 | Репозиторная миграция после consumer/import map | BLOCKED BY A-07 |

## H. Правило обновления этого документа

Каждая новая сессия:
1. Сначала читает `AUDIT.md` на актуальном `main` и проверяет открытые audit PR.
2. Добавляет датированный LIVE DELTA в этот файл, а не создаёт новый отчёт.
3. Для каждого finding записывает ID, severity, точный файл/строку или GitHub setting, evidence SHA, reproduction/verification status и remediation.
4. Разделяет CONFIRMED / LIKELY / UNKNOWN / FIXED / NOT MERGED.
5. Не переписывает исторические выводы без пояснения и ссылки на новое доказательство.
6. Не меняет `main`, Rulesets, PR или production assets без отдельного согласованного изменения и read-back проверки.

**Никаких массовых удалений, перемещений, переписываний и автоматических merge.**


### B.1 Проверка количества PR — завершено

- REST `pulls?state=open&per_page=100`: **25**.
- GitHub Search `state=open`: **25**.
- Списки номеров полностью совпали: #56, #55, #54, #53, #52, #51, #50, #49, #48, #47, #46, #45, #44, #43, #42, #41, #40, #39, #38, #37, #36, #35, #32, #30, #28.
- PR #56 head SHA `8444c2c91521b8a48a80af592b37dfb08ef026e8b066a1f2e3618b61a02b02b2`: два workflow runs completed/success — `А ПОЧЕМУ? — agent PR gate` и `genesis-v05-watch`. Это подтверждает только эти два runs; required contexts `agent-pr-gate`, `selftest`, `integrity-contracts` всё ещё нужно сверить отдельно на точном head SHA.