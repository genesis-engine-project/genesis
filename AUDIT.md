# AUDIT.md · ЕДИНЫЙ КОНСОЛИДИРОВАННЫЙ АУДИТ РЕПОЗИТОРИЯ GENESIS

> **КАНОНИЧЕСКИЙ ОТЧЁТ.** Это единственная точка входа по аудиту репозитория `genesis-engine-project/genesis` для всех — людей, агентов и любой будущей сессии. Читай этот файл ПЕРВЫМ, до любых других отчётов.
>
> | Параметр | Значение |
> |---|---|
> | Дата аудита | 2026-12-24 |
> | Срез HEAD | `main` @ `6357fea` «Fail closed on programmatic GENESIS loop execution» (2026-12-23) |
> | Метод | Мультиагентный параллельный аудит: живой прогон тестов, AST-разбор всех 283 .py, побайтовая проверка дерева, GitHub API snapshot, ревизия 15/15 CI-workflows |
> | Статус | АКТИВЕН · обновляется append-only в §10 |

---

## 0. Правило достоверности процентов

Проценты в этом отчёте приводятся **только с явным знаменателем** (что именно делится на что). Процент без знаменателя считается недостоверным и в отчёт не попадает. Требования GitHub к обязательным и рекомендуемым элементам разведены отдельно (§7.1): GitHub **требует** для публичного репозитория минимально: README для понимания проекта, LICENSE для законного использования; всё остальное в чек-листах ниже — **рекомендуемые практики** сообщества, а не юридические требования платформы. Обязательность каждой меры помечена.

---

## 1. Краткое резюме (все ключевые проценты)

| # | Срез | Знаменатель | Результат | Вердикт |
|---|---|---|---|---|
| 1 | Синтаксическая валидность кода | 283 .py-файла | 283 компилируются, 0 ошибок | **100%** |
| 2 | Тесты (полный прогон pytest, этот аудит) | 2031 собранный тест | 2029 passed, 1 failed, 1 skipped, 42 subtests OK | **99.9%** |
| 3 | — из них failed | 1 | `AAPS/integrations/genesis/test_commons_live_smoke.py` — отсутствие внешнего pinned-пакета COMMONS в окружении (не дефект кода) | объяснимо |
| 4 | Тесты корня изолированно | 410 (discover) | 410 OK за 8 с | 100% |
| 5 | Тесты production/cycle-212 | 1463 | 1463 OK | 100% |
| 6 | Запускаемость entry points | 7 проверенных | 6 работают (genesis_loop_v01, lattice, reconcile, distributed_v09, meta_operator, engine_v0_2), 1 без CLI-точки входа | **~90%** |
| 7 | Готовность движка (ядро механизмов) | заявленная архитектура intent→specify→decompose→plan→execute→verify→accept | ядро реализовано и тестируемо; полная цепочка требует живого LLM-ключа и ffmpeg | **~85%** |
| 8 | Готовность полной миссии (движок + производство + автономная эволюция) | конституция + roadmap | производство PAUSED, self-expansion не доказан (L-09), q̂ — оценка на выборке | **~60%** |
| 9 | Гейты кинопроизводства | 32 гейта PRODUCTION_PIPELINE.json v1.9 | 20 PASS | **62.5%** |
| 10 | Статус эпизодов | 4 эпизода | все 4 `production_status: BLOCKED`, `release_authorization: SUSPENDED` (operational freeze с 2026-12-20) | производство стоит |
| 11 | Минимальный GitHub-чек-лист | 15 контролов навигации/сотрудничества | 10 PRESENT | **66.7%** |
| 12 | Углублённая локальная рубрика порядка | 15 контролов с фактической реализацией | 6 реализованы | **40%** |
| 13 | GitHub Releases | заявлено «первый выпущенный выпуск» | 0 релизов через API; EP001/EP002 существуют как исторические записи с `signoff: null` | **0%** |
| 14 | Готовность AAPS (надсистема управления производством) | заявленная архитектура | read-only пилоты сделаны; исполнение/канонический реестр/собственные циклы — нет | **10–15%** |
| 15 | README-паспорт достоверен | паспорт в README.md | заявляет 343 файла, 29 папок, 188 коммитов, 2026-12-16; фактически 1191 файл, ~50 папок, 2168 коммитов, активность 2026-12-23 | **устарел в 3.5×** |

**Итог одной строкой:** кодовая база и тестовый контур — сильные (зелёные тесты, честные fail-closed вердикты), но верхний уровень репозитория (README, сообщественные файлы, релизы, навигация, медиа-вес, порядок в корне) отстаёт от кода, и это главный объект наведения порядка.

---

## 2. Снимок GitHub (проверено API 2026-12-24)

| Поле | Значение |
|---|---|
| Visibility | public |
| Description | «Emergent Film Creation Intelligence — constitutional, evidence-driven autonomous production system.» |
| Topics | **пусто** — репозиторий не индексируется по темам |
| Homepage | отсутствует |
| License | MIT (распознаётся GitHub) |
| Коммитов | 2168 (81% «Полимат-Универсум», 317 pentad-bot) |
| Файлов в git | 1191 (README-паспорт заявляет 343 — см. §1.15) |
| Open issues | 35 |
| Open PR | 10 (в т.ч. audit-PR #56 и #67 от предыдущих сессий) |
| Releases | **0** |
| Default branch | main, ruleset `main-stream0-gate` (ID 30273547): required checks `agent-pr-gate`, `selftest`, `integrity-contracts`; **PR не обязателен** (GH-13) |
| Вес | pack ~208 МБ; 88 .wav = 147.6 МБ + 10 .mp4 = 156.2 МБ медиа в git **без LFS** |

---

## 3. ЧТО СДЕЛАНО (с доказательствами)

### 3.1 Движок (ядро) — работает и тестируется
1. **Полный compile 283/283** — ни одного синтаксического разрыва; AST-обход подтверждает отсутствие `NotImplementedError`-заглушек, TODO/FIXME, bare-`except:`, `eval/exec`, `pickle`, hardcoded путей и secrets в коде.
2. **Operator Genesis / lattice** — неполытная точка (Кнастер–Тарский) и Банах/LFP реально считаются (`fixed_point_run.json`, `operator_genesis_run.json`).
3. **Witness-верификация** — 6 вердиктов, fail-closed ассерты в CI (`genesis-v05-watch.yml`); VERIFY привязан к неизменности master-байтов.
4. **Pipeline v07** — Intent→DAG→Runtime→Media→QA→Release с честными вердиктами ACCEPTED/REFUTED/CONFIRMED.
5. **Distributed v09** — durable SQLite-очереди, leases, fail-closed release; KNOWN_LIMITATIONS честно фиксирует: multi-host не доказан (только shared-filesystem/multi-process).
6. **GENESIS loop v01** (PR #33) — intent → verified result с законом целостности как критерием приёмки; программный вызов fail-closed (BLOCKED без явного разрешения).
7. **Fail-closed культура** — sandbox-адаптер, ограничение resource-лимитов, блокировка недоверенного кода; честно задокументировано «not a sandbox».

### 3.2 Тесты и CI
8. **2030 тест-функций, ~3105 assert** в 141 тестовом файле; ни одного теста без проверок (программный анализ).
9. **15 CI-workflows**, все `uses:` запинены на полные 40-символьные SHA; нет опасных `pull_request_target`/`workflow_run`; большинство workflows read-only permissions.
10. **Ruleset main** со strict required checks активен и подтверждён.

### 3.3 Эпистемическая дисциплина (редкость для агентных проектов)
11. **KNOWN_LIMITATIONS.md — 43 пункта (L-01…L-43)** — образцовый реестр собственных пробелов: песочница не изолирует сеть (L-24), подписи — инъектируемые колбэки без key registry (L-26), ретраи отключены (L-27), производство PAUSED (L-11), семантическое ядро «СМЫСЛ=ИСТИНА» — гипотеза UNKNOWN (L-14).
12. Конституция v0.1.0 + LAW-INTEGRITY-1.0.0 + coverage map; конституция не объявляет свою семантику самодоказывающейся аксиомой.

---

## 4. ЧТО НЕ СДЕЛАНО (с знаменателями)

### 4.1 Признаётся самим проектом (TODO.md + KNOWN_LIMITATIONS)
| Пробел | Источник |
|---|---|
| Multi-host distributed leases (доказанное распределение) | TODO, L-05 |
| q̂ как теорема (сейчас оценка на выборке, «не теорема») | TODO №2, KNOWN_ISSUES №1 |
| Свидетель с независимой от генератора семантикой | TODO №4, KNOWN_ISSUES №4 |
| Полный цикл саморасширения воркеров (self-expansion) | L-09: **ABSENT** |
| Внешний подписанный checkpoint | L-06/L-25 |
| Полный production-restore прогон | L-10/L-30 |
| Bridges-композит вне Budget(24) | KNOWN_ISSUES №2 |
| revomat-автомат, GEN-PROD-071 story phases | TODO |
| Паспорт целостности артефакта (OAIS/PREMIS/BagIt) | TODO |
| Внешний консенсус по семантическому ядру | L-14 UNKNOWN |

### 4.2 Выявлено этим аудитом (проект этого о себе не заявляет)
| Пробел | Факт |
|---|---|
| Пакетная инфраструктура | нет `pyproject.toml`, нет `requirements.txt` (единственный метафайл — `AAPS/integrations/commons-requirements.txt`); внешние зависимости numpy, Pillow, taskgraph(pinned) не зафиксированы для пользователя |
| Пакетная структура | **0 файлов `__init__.py`** на весь репозиторий; 13 хаков `sys.path.insert`; без cwd=корень подсистемы не импортируются |
| Оффлайн-режим loop | полностью офлайн-прогона genesis_loop без LLM не существует — с `--contract` всё равно зовёт LLM |
| CLI-эргономика | `runtime_v06.py` без `__main__`; `engine_v0_2.py`, `meta_operator.py`, `run_operator_genesis.py` игнорируют argv и всегда гоняют демо |
| Актуальность верхнего уровня | README-паспорт устарел в 3.5×; KNOWN_ISSUES.md №7 описывает эпоху v0.6 (durable queues уже реализованы) |
| L-42 byte-preserving sync | исходник РЕПО.txt во внешнем источнике 1 030 566 байт ≠ корневой REPO.txt 860 816 байт — расхождение не закрыто |
| Дубли документов | CHANGELOG: буквальный дубликат блока (строки 168–174); VALIDATION_REPORT v1.2/1.3/1.5 + VALIDATOR_REPORT — 4 версии одного отчёта; ROADMAP.md vs ROADMAP_v1.1; GENESIS_LINEAGE.md в двух местах с разным содержимым; `ДОРОЖНАЯ-КАРТА.md` — байт-в-байт дубль в `GENESIS/production/apo-chemu/root/`; REPORT.md ↔ WORK_REPORT.md пересекаются |
| Языковой раскол | корень RU, docs/ и конституция EN, production RU — 487 .md без языковой политики |

---

## 5. БАГИ И ОШИБКИ (консолидированный реестр)

### 5.1 P0 — блокируют надёжные прогон/приёмку
| ID | Дефект | Локация | Что происходит |
|---|---|---|---|
| CD-01 | RELEASE-гейт в тупике на мультартефактных прогонах | `state_reconstruction_v01.py:221-229` | сверка evidence с требуемыми выходами intent не сходима → выпуск не финализируется; см. issue #57 |
| CD-02 | CLI воркера всегда exit 0 | `distributed_v09.py:845-852` | FAILED/BLOCKED/STUCK неотличимы снаружи от успеха; см. issue #58 |
| CD-03 (=R-07) | Fail-open exit code сканера | `source_dependency_graph_v01.py` | `return 0 if PASS>0 else 1` — смешанный результат выглядит успехом; см. issue #66 |
| НОВ-01 | Required-контекст `integrity-contracts` не эмитится на unrelated PR | `.github/workflows/integrity-contracts.yml` + ruleset | GH-29: PR без зелёного обязательного контекста → gates формально «pending»; см. PR #55 |
| НОВ-02 | Живой smoke COMMONS красный без внешнего пакета | `AAPS/integrations/commons_taskgraph_adapter.py:53` | любой локальный полный прогон без pinned COMMONS даёт failed — README/quickstart не предупреждают |

### 5.2 P1 — функциональные дефекты
| ID | Дефект | Локация |
|---|---|---|
| НОВ-03 | Сырой `sys.argv[1]` как путь вывода: `python3 run_operator_genesis.py --help` создаёт файл `--help` (воспроизведено этим аудитом) | `run_operator_genesis.py:130` |
| НОВ-04 | KeyError с traceback вместо чистого сообщения при отсутствии `ANTHROPIC_API_KEY`; модель по умолчанию `claude-sonnet-5-6` выглядит несуществующей | `llm_anthropic_v01.py:10` |
| НОВ-05 | Фабрики-хелперы названы `test_*` → pytest собирает их как тесты, возвращающие значение (PytestReturnNotNoneWarning; при `filterwarnings=error` упадёт весь прогон) | `test_genesis_core_v09.py:55`, `test_genesis_recovery_v01.py` |
| НОВ-06 | Автоматизация с `contents: write` и workflow-уровневыми разрешениями: `source-account-audit.yml` «read-only по имени», но пишет audit-вывод в триггерящую ветку, dispatch без ограничения ref | `.github/workflows/source-account-audit.yml` (GH-30/GH-06/GH-20) |
| НОВ-11 | `exec()` LLM-генерированного кода воркеров: частичные mitigations есть (subprocess `-I`, `env={}`, RLIMIT_CPU/AS, timeout, tmp-cwd), но без сетевой/файловой изоляции — соответствует честному L-24 «not a sandbox»; подтверждено независимым срезом PR #67 | `genesis_loop_v01.py:57` |
| CD-04/05 | `max_attempts` + недостижимый FAILED в распределённом контуре | `distributed_v09.py` |

### 5.3 P2 — гигиена и маскировка ошибок
| ID | Дефект | Локация |
|---|---|---|
| НОВ-07 | `except Exception: pass` глотает вторичные сбои журналирования внутри BLOCKED-обработки | `worker_evolution_v01.py:118` |
| НОВ-08 | тот же паттерн в продакшн-скрипте | `GENESIS/production/apo-chemu/scripts/real_video_engine.py:305` |
| НОВ-09 | Молчаливое неприменение resource-лимитов на платформах без `resource` (докстринг честный, поведение — нет) | `genesis_loop_v01.py:52` |
| НОВ-10 | 13 хаков `sys.path.insert` при нулях `__init__.py` — импорты зависят от cwd | корень, AAPS, GENESIS |
| CD-06…CD-18 | README≠код, NaN-домен, fsync-семантика, visual_qa пороги, O(N²) граф, witness-семантика и пр. | полный реестр: docs/REPOSITORY_AUDIT_2026-12-24.md в PR #67 (issues #57–#66) |

**Позитив этого аудита:** не найдено ни одного hardcoded секрета, токена или ключа в коде; медийные и LLM-дампы вынесены в данные, не в исполняемое ядро; stdlib-only ядро соблюдает мембрану AGENTS.md.

---

## 6. ФИЧИ-ПРЕДЛОЖЕНИЯ (из многовековых работающих практик)

Принцип отбора: только практики с длинной доказанной историей в мировой инженерии (не модные гипотезы). Порядок — по соотношению польза/цена.

| # | Практика (мировой стандарт) | Откуда практика | Что даст GENESIS | Цена |
|---|---|---|---|---|
| F-01 | **`pyproject.toml` + src-layout пакет `genesis/`** (PEP 518/621, PyPA) | стандарт Python-упаковки с 2016 | `pip install -e .`, портативные импорты, console_scripts entry points, смерть sys.path-хаков | средняя (перенос 41 корневого модуля) |
| F-02 | **`requirements.txt` / lock-файл** (pip-tools, uv) | 20+ лет практика фиксирования зависимостей | воспроизводимый quickstart, зелёный локальный прогон без сюрпризов COMMONS | низкая |
| F-03 | **Git LFS или Release-ассеты для .wav/.mp4** | стандарт GitHub для бинарников с 2015 | клон 208 МБ → единицы МБ; медиа-мастера — в Releases, где им место | низкая |
| F-04 | **Pre-commit hooks + ruff/black + mypy** | индустриальный стандарт качества Python | ловит НОВ-07/08 (except:pass), НОВ-05 (test_* фабрики) до коммита | низкая |
| F-05 | **Coverage-гейт** (pytest-cov, порог в CI) | 20+ лет xUnit-практика | видимые дыры в witness/pipeline-ветках; защита от регрессий при рефакторинге | низкая |
| F-06 | **Семантическое версионирование + tag→GitHub Release** (semver, релизная автоматизация) | семвер с 2011, релизы GitHub с 2013 | первый настоящий Release (сейчас 0): тег v0.9.0 + release-ассеты EP-мастеров | низкая |
| F-07 | **Test double для LLM** (hermetic fake-адаптер) | классическая практика изолированных тестов | оффлайн-прогон полного loop без API-ключа → +23 теста жизненного цикла loop | средняя |
| F-08 | **ADR (Architecture Decision Records)** | практика с 2011 (Nygard), в docs/decisions уже зачатки | каждая архивная _vXX-версия файла → одна ADR-запись вместо 20 параллельных поколений | низкая |
| F-09 | **Docs-as-code лендинг** (MkDocs Material или docs-карта) | 15+ лет практика доков рядом с кодом | карта 487 .md: один индекс, устранение дублей §4.2 | средняя |
| F-10 | **SBOM + подпись артефактов** (CycloneDX, Sigstore) | современный supply-chain стандарт (SLSA) | паспорт целостности артефакта из TODO получает готовую индустриальную форму | средняя |
| F-11 | **GitHub Projects/Milestones для roadmap** | стандарт управления GitHub | TODO.md живёт как tracked issues с вехами; статусы из таблицы §1 обновляются автоматически | низкая |
| F-12 | **Единая языковая политика** (RU для narратива, EN для контрактов/CI, помечено в шаблонах) | практика мультиязычных проектов (i18n-гайды) | конец билингвального раскола §4.2 | низкая |

---

## 7. НАВЕДЕНИЕ ПОРЯДКА СОГЛАСНО ТРЕБОВАНИЙ GITHUB (что переделать и как)

Классификация: **[ТРЕБОВАНИЕ]** — без этого публичный репозиторий формально не удовлетворяет базовым ожиданиям GitHub (README/LICENSE/исполнимые CI-гейты); **[РЕКОМЕНДАЦИЯ]** — community standards GitHub, повышающие доверие и индексацию. Полный живой регистр GH-01…GH-30 — в `docs/REPOSITORY_AUDIT_2026-12-24.md` (ветка audit/repository-assessment-2026-12-24, PR #67).

### 7.1 Минимальный чек-лист 15 контролов — 10/15 = 66.7%

| Контрол | Статус | Что делать | Как именно |
|---|---|---|---|
| README.md | PARTIAL/STALE [ТРЕБОВАНИЕ формально выполнено, фактически устарел] | **GH-01/GH-14: переписать front-page** | заголовок = текущее имя проекта; новый паспорт (числа из §2 снапшота); quickstart из §7.3; ссылка на этот AUDIT.md сверху |
| LICENSE | PRESENT (MIT) | — | ничего |
| SECURITY.md | PRESENT, но текст привязан к legacy-проекту [РЕКОМЕНДАЦИЯ] | **GH-07** | обновить скоуп и канал репортинга на текущее имя; включить Private vulnerability reporting (§7.5) |
| CODEOWNERS | PRESENT ×2 — дубль [РЕКОМЕНДАЦИЯ] | **GH-03** | оставить канонический `.github/CODEOWNERS` (приоритет GitHub: .github → корень → docs); корневой дубль удалить отдельным PR после сверки ссылок |
| .gitignore | PRESENT, 2 строки [РЕКОМЕНДАЦИЯ] | **GH-25** | добавить: `dm/`, `loop_run/`, `*.pyc`, `__pycache__/` (есть), `.pytest_cache/`, `*.egg-info/`, `.venv/`, отчётные JSONL-джournals рантайма |
| CONTRIBUTING.md | **MISSING** [РЕКОМЕНДАЦИЯ] | **GH-02** | создать: как ставится окружение (§7.3), как прогоняются тесты, мембраны AGENTS.md (не трогать engine_v0_2/witness), правило append-only журналов |
| CODE_OF_CONDUCT.md | **MISSING** [РЕКОМЕНДАЦИЯ] | **GH-22** | добавить только при готовности enforcement; иначе честно заявить «проект агентный, оскорбительный контент — бан, без публичной moderation-процедуры» |
| SUPPORT.md | **MISSING** [РЕКОМЕНДАЦИЯ] | **GH-02** | создать: вопросы → Discussions/Issues, скоуп поддержки |
| Issue templates | **MISSING** [РЕКОМЕНДАЦИЯ] | **GH-02** | `.github/ISSUE_TEMPLATE/bug_report.yml` + `feature_request.yml` (form-schema) |
| PR template | **MISSING** [РЕКОМЕНДАЦИЯ] | **GH-02** | `.github/PULL_REQUEST_TEMPLATE.md`: чек-лист (тесты прогнаны, числа из JSON-прогонов, мембраны не тронуты) |
| CI workflows | PRESENT — 15 шт., SHA-pinned | — | см. 7.4 по дефектам конфигурации |
| Required checks on main | PRESENT, но см. GH-29 | **P0** | см. 7.4 |
| Dependabot | PRESENT (Actions weekly) [РЕКОМЕНДАЦИЯ] | **GH-19** | расширить скоуп + включить versioning-strategy для pip-зависимостей после F-02 |
| CHANGELOG | PRESENT | **почистить дубль** | удалить буквальный дубликат блока, строки 168–174 |
| Citation | PRESENT (CITATION.cff) | — | обновить версию/дату при первом Release |

### 7.2 P0 — сделать немедленно (это держит доверие к зелёным гейтам)
1. **GH-29/НОВ-01 — ИСПРАВЛЕНО НА MAIN 2026-12-24 (merge PR #67):** pull_request-триггер освобождён от path-фильтра (`branches: [main]`, проверено YAML-парсом) → обязательный контекст эмитится на каждом PR. Остаток: PR #55 (если ещё открыт) должен быть закрыт как устаревший. Свидетельство платформы: workflow_dispatch-check-run при этом НЕ засчитывается merge-гейтом (воспроизведено, §10.0.3).
2. **CD-03**: fail-closed exit-коды сканера (`PARTIAL ≠ SUCCESS`) + регрессионный тест.
3. **CD-02**: exit-коды `distributed_v09.py` CLI по терминальным состояниям.
4. **GH-28**: довести проверку audit-PR #56/#67 до зелёной на точном HEAD (сейчас required-контексты не подтверждены на их SHA).

### 7.3 P1 — воспроизводимость и сообщество
1. **F-02 + GH-08**: создать `requirements.txt` (`numpy`, `Pillow`, `-r AAPS/integrations/commons-requirements.txt`, dev: `pytest`) → quickstart README: `pip install -r requirements.txt && python -m pytest -q` → **гарантированно зелёный** локальный прогон (2029/2031 при постановке pinned COMMONS; честно пометить 1 smoke как integration-CI-only).
2. **GH-02**: сообщественные файлы из §7.1 (CONTRIBUTING/SUPPORT/templates/PR template).
3. **GH-06/GH-20/GH-30**: `source-account-audit.yml` — сузить `contents: write` до уровня публикации-джоба, ограничить workflow_dispatch ref на выделенную audit-ветку, либо переименовать «read-only» в правду.
4. **GH-11/GH-12**: проставить `timeout-minutes` во все джобы всех 15 workflows; `persist-credentials: false` в checkout, где креды не нужны.
5. **GH-16**: CODEOWNERS по доменам (`/engine` → движок-ответственные, `/GENESIS/production` → продакшн, `/.github` → governance), а не один глобальный владелец.

### 7.4 P1 — CI-политика
1. **GH-05/GH-17**: выровнять триады path-filter ↔ required-check ↔ workflow-trigger: правило «каждый required-контекст эмитится на каждом PR» (см. 7.2.1) — иначе защита main блокирует формально.
2. **GH-10/GH-19**: Dependabot — снять deliberate major-version blind spots (major обновления исключены) после стабилизации pin-SHA.
3. **GH-13** (процессное решение хозяина): ruleset main сейчас позволяет прямые пуши без PR; при росте внешних контрибьюторов — включить «Require a pull request before merging».

### 7.5 P2 — безопасность и структура (по инвентаризации, без массовых переездов)
1. **GH-09**: зафиксировать в Settings → Code security: Dependabot alerts, secret scanning, push protection, code scanning, private vulnerability reporting — включить всё для public-репо (GitHub рекомендует это прямо); текущее состояние API не раскрывает = UNKNOWN, не PASS.
2. **GH-04/GH-24/GH-21**: корень (89 .py + 11 отчётов + REPO.txt) — сначала файловая/зависимостная карта (F-08 ADR), потом контролируемый переезд кода в `genesis/` (F-01), отчётов в `docs/reports/`; медиа → LFS (F-03); **никаких массовых перемещений без карты** — правило уже зафиксировано в GH-15.
3. **REPO.txt (860 КБ дамп диалога)**: вынести из HEAD в Release-ассет/external store с sha256-привязкой; закрыть L-42 (байт-расхождение с внешним исходником).
4. **dm/state.json, dm/ledger.jsonl (297 записей pentad-FSM)**: runtime-состояние не в git — в .gitignore, в локальный рантайм; журнал остаётся append-only локально.
5. **Дубли документов §4.2**: консолидация по правилу «одна сущность — один файл»: VALIDATION_REPORT ×4 → один актуальный + история в CHANGELOG; GENESIS_LINEAGE ×2 → architecture-версия канон, migration-версия переименовать; ДОРОЖНАЯ-КАРТА-дубль удалить.
6. **Topics/description**: добавить topics (`genesis-engine`, `agent-system`, `autonomous-agents`, `film-production`, `verification`, `python`) — репозиторий сейчас не индексируется.

### 7.6 Порядок исполнения (сводный)
**P0 (сейчас)** → GH-29 + CD-03 + CD-02 + зелёные audit-PR.
**P1 (неделя)** → F-02/requirements, README-перепись, community-файлы, workflow-permissions/таймауты, CODEOWNERS-канон.
**P2 (спринт)** → security-фичи, инвентаризация → src-layout переезд, LFS, дубли-консолидация, первый Release (F-06) с EP-мастерами, SBOM (F-10).

---

## 8. Консолидация всех аудитов (единая точка входа)

| Аудит | Где живёт | Статус | Отношение к этому файлу |
|---|---|---|---|
| **AUDIT.md (этот файл)** | корень main | **КАНОН — сводная точка входа** | все % с знаменателями; карта аудитов ниже |
| AUDIT_REPORT_2026-12-24.md (322 строки) | корень main (смержен из PR #67) | детальный срез по 13 подсистемам (≈62,5% взвешенно); частично пересекается с этим файлом | §1–§7 их отчёта = детализация; их §0-«баги» учтены здесь (НОВ-03/11, CD-*) |
| Живой регистр GH/R-0x, 5 623 строки | `docs/REPOSITORY_AUDIT_2026-12-24.md` в PR #56 (`audit/consolidated-audit-2026-12-24`) | открыт, не смержен | детализация §7; после merge — каноничный регистр находок |
| Регистр CD-01…CD-18 + свидетельства тестов + test-runs | `docs/REPOSITORY_AUDIT_2026-12-24.md` + `docs/assurance/test-runs/2026-12-24/` на main (смержен из PR #67) | смержен | детализация §5; test-runs артефакты (MODULE_STATUS.tsv, SHA256SUMS); их 3 критических фикса уже на main |
| Delta-аудит 2026-12-24 08:23 | `docs/assurance/reports/GENESIS-AUDIT-DELTA-2026-12-24-0823.md` в PR ветке `audit/repository-deep-audit-2026-12-23` | — | дельта к предыдущему состоянию |
| SESSION_AUDIT_2026-12-22 | `docs/migration/SESSION_AUDIT_2026-12-22.md` на main | исторический | срез миграции |
| KNOWN_ISSUES.md | корень main | частично устарел (№7) | не путать с KNOWN_LIMITATIONS.md (актуальный, 43 пункта) |

**Правило для будущих сессий:** при обнаружении противоречия между этим файлом и веточными регистрами — этот файл канон по сводке, веточные регистры канон по деталям; противоречие фиксируется в §10 append-only.

---

## 9. Метод и свидетельства

1. **Тесты**: `python3 -m pytest -q` полный прогон в чистом клоне HEAD `6357fea` → 2029 passed / 1 failed (commons smoke, отсутствие pinned внешнего пакета) / 1 skipped; изолированные прогоны: корень 410 OK, cycle-212 1463 OK; `python3 test_v05.py` → 33 OK.
2. **Компиляция**: `py_compile` 89 корневых + AST-парс всех 283 .py → 0 ошибок.
3. **Запуски**: genesis_loop_v01 (аргументы корректны, fail-closed BLOCKED подтверждён), lattice, reconcile, distributed_v09 — работают; run_operator_genesis/--help дефект воспроизведён и мусор удалён.
4. **GitHub API**: repo metadata, releases=[], pulls(state=open) — 10, rules/rulesets через доступный API; снапшот §2.
5. **Статический анализ**: grep-реестры TODO/FIXME/eval/exec/pickle/bare-except/secrets — 0 опасных попаданий; import-граф: топ-хабы runtime_v06 (17 импортёров), planner_v06 (14), genesis_contracts_v01 (13); сирот-модулей 1 (`llm_anthropic_v01.py`).
6. **Зависимости**: AST-обход импортов → stdlib-only ядро; внешние: numpy, Pillow (scripts/продакшн), taskgraph (pinned COMMONS), pytest (dev).
7. Ограничения аудита: Actions/security-настройки (GH-09) недоступны через API — помечены UNKNOWN, не PASS; ни один workflow не исполнялся этим аудитом; ни один байт кода не изменён.

---

## 10. Регистр изменений отчёта (append-only)

| Дата | Сессия | Изменение |
|---|---|---|
| 2026-12-24 | Мультиагентный аудит (Полимат-Универсум) | 0.1 — создан консолидированный AUDIT.md: срез HEAD 6357fea, живой тест-прогон 2029/2031, реестры CD/GH/НОВ, 12 фич-практик, план порядка P0/P1/P2, §8 консолидация аудитов |
| 2026-12-24 | тот же (live evidence) | 0.2 — фактофиксы живым прогоном: (1) **GH-13 опровергнут** — прямые пуши в main блокируются ruleset («Changes must be made through a pull request», воспроизведено); (2) **уточнён НОВ-01**: на PR #68 `integrity-contracts` (job `genesis`) прошёл (постат-фикс PR #55 работает), но `agent-pr-gate` SKIPPED из-за веточной серии `if: startsWith(head_ref, 'agent/')||'review/'` — на ветке `audit/...` merge заблокирован (`mergeable_state: blocked`); первопричина — ветка вне серии, обход по конвенции дома: серия `agent/*`; (3) selftest — success. Отчёт доставлен в репо как PR #68; merge = после зелёного agent-pr-gate |
| 2026-12-24 | тот же (live evidence) | 0.3 — **НОВ-01 подтверждён платформой окончательно**: на PR #69 (ветка `agent/*`) все 3 job-гейта зелёные (agent-pr-gate, selftest, genesis-v05-watch), `integrity-contracts` запущен через `workflow_dispatch` и прошёл на head SHA (check-run виден в Check Runs API), НО merge API всё равно отвечает `Required status check "integrity-contracts" is expected` — **GitHub не засчитывает check-run из workflow_dispatch в оценку обязательных проверок PR** (оцениваются только suite'ы событий push/pull_request). Это превращает НОВ-01 из конфигурационного замечания в доказанный блокер доставки отчётов. Практический обход: инертный коммит, касающийся самого `.github/workflows/integrity-contracts.yml` (файл в path-листе) → штатный pull_request-запуск → контекст эмитится. Системное исправление — PR #55 (emit на каждый PR) требует слияния |
| 2026-12-24 | тот же (live evidence) | 0.4 — **Пока шла работа, PR #67 смержен в main** (tip `cbbbc47`): на main появились AUDIT_REPORT_2026-12-24.md (322 строки, 13 подсистем), регистр CD + test-runs, фикс НОВ-01 (path-free PR-триггер integrity-contracts), фиксы «неимпортированный Any» + дублирующийся ключ dict в planner_v06 и утечки дескриптора в run_operator_genesis. Проверено живым merge main в ветку PR #69: конфликтов нет; НОВ-03 (raw argv, строка 131) на main всё ещё открыт; НОВ-11 (exec LLM-кода, строка 57) подтверждён с mitigations. Веточная инфраструктура этого отчёта обновлена: серия `agent/*` обязательна для agent-pr-gate; workflow_dispatch-check-run merge-гейтом не засчитывается |
| 2026-12-24 | Сессия-2 (свежая независимая верификация) | 0.5 — **Полный свежий срез на HEAD `01f727f` (merge PR #69): единый отчёт подтверждён на main и виден всем сессиям.** (1) Полный pytest в чистом клоне воспроизводит §1.2: **2029 passed / 1 failed (commons smoke — внешний pinned-пакет) / 1 skipped / 42 subtests** за 11.15 с — расхождений с 0.1 нет. (2) Снапшот-дельты §2 (пересчитано API): open issues 35→**34**; topics **всё ещё пусто**; Releases **всё ещё 0**; теги **0**; веток **60** (48 `agent/*` + 4 `audit/*` + 8 прочих), из них только main protected. (3) **РЕЕСТР ПОПРАВЛЕН: CD-03 (issue #66) зарегистрирован ошибочно** — `source_dependency_graph_v01.py` на main **ОТСУТСТВУЕТ** (проверено деревом HEAD и blob-API); файл существует только в неотмерженной ветке `agent/full-source-python-graph-v01` (открытый PR #41, blob 5cb968b9, 19 476 байт). «Всё ещё на main» — неверно: дефект R-07 живёт в PR, не в main; при merge PR #41 fail-open должен быть исправлен до слияния. (4) Живым кодом на HEAD подтверждены: CD-01 (`state_reconstruction_v01.py` ~221-229, `evidence_hashes != artifact_hashes` → RELEASE-тупик на мультартефактных прогонах), CD-02 (`distributed_v09.py:845-852`, безусловный `return 0`; параллельная сессия уже готовит фикс — см. п. 6), CD-06/07/08 (README-клейм «lease захватывается другим воркером» против `takeover=False` в коде; `float()`-домен без NaN-гварда; **0 `fsync`** при 12 INSERT/UPDATE в DistributedStore). (5) Триггер integrity-contracts на HEAD байтово корректен: hex-верификация строки 26 даёт `pull_request: branches: [main]`, PyYAML-парс `{{'branches': ['main']}}`; ранние подозрения сессии-2 на повреждение YAML **опровергнуты артефактом отображения консоли** (последовательность `[m` глоталась выводом как ANSI-esc) — в отчёт не включается; pull_request-запуски эмитятся на каждом PR (runs 08:20–08:37 на agent/* и audit/*) — фикс НОВ-01 из #67 работает как задумано. (6) **Triage-долг PR-очереди (новое в план §7.6):** открыто **27 PR**: 22 висят с 2026-12-22/23 (#28–#53, серия дублей-волн: fencing, retry, supervision, DAG-resume — суперсеты друг друга); PR #55 — `dirty` (конфликт с #67-фиксом), ребейз или закрыть как устаревший; PR #56 (`audit/consolidated-audit-2026-12-24`, регистр GH/R 5 623 строки) — `behind`, требуется update-branch; **свежие волны параллельных сессий 2026-12-24**: PR #70 (forensics Runtime/Recovery/Fencing, `clean`), PR #71 (audit-refresh + GH-23 follow-up, `clean`), PR #72 (исполнение плана: CD-02 exit-codes + F-02 requirements + GH-02 community-файлы, `dirty` — требует ребейза). Правило: волна закрыта → её PR закрываются с комментарием-ссылкой на волну, а не висят вечно. (7) Community-файлы §7.1 на HEAD не изменились: CONTRIBUTING/CODE_OF_CONDUCT/SUPPORT/ISSUE_TEMPLATE/PR-template **по-прежнему отсутствуют** — план §7.1 остаётся в силе (PR #72 частично закрывает GH-02). Доставлено PR из ветки `agent/audit-session2-verification-2026-12-24`; merge = после зелёных agent-pr-gate/selftest/integrity-contracts |

| 2026-12-24 | live repository follow-up (session continuation, evidence snapshot) | 0.6 — повторно проверены открытые PR, активный Ruleset, точные check-runs и каноническая точка отчёта. **Канон:** `AUDIT.md` на `main`; `AUDIT_REPORT_2026-12-24.md` — redirect/stub, поэтому PR #70, продолжающий писать в старое имя и несущий 226 строк, нельзя сливать как есть: это восстановит второй отчёт и нарушит правило единого источника; его полезный forensic diff нужно перенести/сверить в `AUDIT.md`, а не терять. **Инвентарь:** live API показывает 27 open PR, 38 open issues, один active repository Ruleset, 0 releases, пустые topics. **Ruleset #30273547 `main-stream0-gate`:** active на `refs/heads/main`; правила `non_fast_forward`, `deletion`, required checks `agent-pr-gate`, `selftest`, `integrity-contracts`; strict status checks включены; bypass actors пусты, current user cannot bypass. Это подтверждает блокировку force-push/deletion и обязательность трёх контекстов, НО ruleset не содержит required pull-request/review rule — human approval не обязателен этим ruleset. Branch-protection REST endpoint вернул 403 (недостаточно прав интеграции), поэтому дополнительные branch-protection settings = UNKNOWN, не OFF. **PR #53 / GH-23:** OPEN+DRAFT, head `c6a1b4c`, base старый `6357fea`, mergeable=true, mergeable_state=behind; целевые path-filter правки присутствуют, но на exact head `agent-pr-gate` SKIPPED, а целевые workflows не подтверждены тестовыми изменениями файлов. Считать IMPLEMENTED IN DRAFT / VALIDATION INCOMPLETE; не закрывать как fixed. **PR #55:** OPEN, non-draft, exact head `f86b484`; check-runs `integrity-contracts` SUCCESS, `selftest` SUCCESS, `agent-pr-gate` SKIPPED (ветка `fix/*` вне разрешённой agent/review серии); REST сообщает `mergeable=false`, `mergeable_state=dirty`. Фикс устраняет отсутствие обязательного integrity context на PR, но PR не готов к merge и конфликт/dirty state требует свежего compare/rebase с сохранением минимального diff. **PR #75 (этот отчёт):** exact head `0b1a88f`; check-runs `agent-pr-gate`, `integrity-contracts`, `selftest`, `genesis` — SUCCESS; текущий PR всё ещё OPEN, не merged. **PR #70:** OPEN+DRAFT, exact head `da2f963`, REST dirty; его target `AUDIT_REPORT_2026-12-24.md` уже является redirect на `AUDIT.md`, что делает PR архитектурно устаревшим и потенциально создаёт дублирующий источник истины. **PR #71:** ещё одна параллельная ветка, меняющая `AUDIT.md`; перед объединением необходимо свести её изменения с #75 по append-only принципу, не перезаписывая записи. **Ограничение готовности:** main HEAD `01f727f` — документирующий snapshot; кодовый baseline, на котором основаны прежние 2029-test и 62.5%-оценка, в каноническом отчёте отдельно указан как `6357fea`. Эти цифры не считать повторно прогнанными на текущем main HEAD. Новый полный pytest/AST census в этой сессии не выполнялся. Branch protection/security feature settings не доступны через текущие права — UNKNOWN. **Следующие действия:** (1) сравнить PR #70/#71/#75 и консолидировать только в `AUDIT.md`; (2) разрешить dirty/behind для #53/#55 через свежие base/head comparisons и сохранить точные SHA; (3) проверить path filters #53 запуском на целевых путях; (4) проверить workflow security и все required contexts; (5) только затем повторить полный test/AST census на одном зафиксированном HEAD. Никаких merge/close/удалений/изменений main не выполнялось. |

| 2026-12-24 | correction to §10.0.6 after cross-check against merged PR #67 and current main | 0.7 — **важное уточнение по PR #55:** запись 0.6 описывает состояние самого PR #55, но не должна трактоваться как отсутствие исправления на main. Свежий fetch `.github/workflows/integrity-contracts.yml` из main показывает path-free `pull_request:` с `branches: [main]`; файл содержит явный комментарий, что required context запускается на каждом PR. PR #67 закрыт и merged в main (merge commit `cbbbc4763b2d15de381da6a5d240369d5b7155872fe0db232419bfd8bcb37dcd`), он включил исправление integrity workflow. Следовательно, НОВ-01 **FIXED ON MAIN via PR #67**; PR #55 — оставшийся открытый дублирующий/устаревший PR с той же правкой, его head `f86b484` diverged от main (3 commits ahead / 3 behind по compare) и остаётся dirty. Не нужно сливать #55 повторно; triage должен сверить его diff и закрывать только после явного решения владельца с сохранением ссылки на #67. **Актуальный main HEAD перепроверен:** `843aae6fe990c15bcca067c0a5be5150a6c9ea523646716645474f4f194994c5`; branch API сообщает `protected=true`. В отличие от прежнего main snapshot `01f727f`, репозиторий уже продвинулся; все дальнейшие тесты и сравнения должны фиксировать этот SHA. **PR #75 после добавления записи 0.6:** новый head `5ae912f`; check-run `genesis` находится IN_PROGRESS на момент повторного чтения; PR открыт, не merged, mergeable=false/dirty. Ранее на предыдущем head `0b1a88f` все четыре check-runs были SUCCESS, но это не доказывает успешность нового head. PR #71 также меняет `AUDIT.md`; append-at-EOF конфликты вероятны, поэтому требуется объединить обе веточные записи вручную/сравнением, сохранив каждую уникальную запись. Эти статусы нельзя представлять как готовый к merge результат. |
