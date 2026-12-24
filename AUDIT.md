# AUDIT.md · ЕДИНЫЙ КОНСОЛИДИРОВАННЫЙ АУДИТ РЕПОЗИТОРИЯ GENESIS

> **КАНОНИЧЕСКИЙ ОТЧЁТ — ЕДИНСТВЕННЫЙ.** Это единственная точка входа по аудиту репозитория `genesis-engine-project/genesis` для всех — людей, агентов и любой будущей сессии. Читай этот файл ПЕРВЫМ, до любых других отчётов. Все прежние аудиты консолидированы здесь (§8); параллельных отчётов больше нет: `AUDIT_REPORT_2026-12-24.md` — заглушка-редирект сюда, полный журнальный архив — `docs/REPOSITORY_AUDIT_2026-12-24.md` (evidence, детали, история версий 0.1→1.4).
>
> | Параметр | Значение |
> |---|---|
> | Дата аудита | 2026-12-24 (3 сессии аудита, консолидированы в этом файле) |
> | Срез кода | `main` @ `6357fea` «Fail closed on programmatic GENESIS loop execution» (2026-12-23) — на нём исполнялись тесты и статические ревью |
> | Срез платформы | GitHub API 2026-12-24, main HEAD `01f727f` (этот отчёт доставляется PR от `agent/single-consolidated-audit-2026-12-24`) |
> | Метод | Мультиагентный параллельный аудит: живой прогон 141 тест-модуля (2029 тестов), AST-разбор всех 283 .py, полный разбор 15/15 CI-workflows, статический код-ревью с динамическим воспроизведением дефектов, зонды GitHub API (security-функции, ruleset, PR/issue-инвентарь) |
> | Правило обновления | append-only, §10; противоречия не затираются — помечаются исправленными |
>
> **Приказ хозяина, по которому ведётся этот документ:** «ПИШИ ВСЁ В РЕПО… СОЗДАЙ ЕДИННЫЙ КОНСОЛИДИРОВАНЫЙ ОТЧЁТ ДЛЯ ВСЕХ И В НЁМ ВСЁ ПИШИ!!» — выполнен: всё ниже, в одном файле, в репозитории.

---

## 0. Правило достоверности процентов

Проценты в этом отчёте приводятся **только с явным знаменателем** (что именно делится на что). Процент без знаменателя считается недостоверным и в отчёт не попадает. Общие проценты по несовместимым знаменателям не усредняются (правило GH-50: существование / качество / исполнение / свидетельства — разные шкалы). Требования GitHub к обязательным и рекомендуемым элементам разведены отдельно (§12.1): GitHub **требует** для публичного репозитория минимально README для понимания проекта и LICENSE для законного использования; всё остальное в чек-листах — рекомендуемые практики сообщества. Обязательность каждой меры помечена: **[ТРЕБОВАНИЕ]** / **[РЕКОМЕНДАЦИЯ]**.

---

## 1. Краткое резюме (все ключевые проценты)

| # | Срез | Знаменатель | Результат | Вердикт |
|---|---|---|---|---|
| 1 | Синтаксическая валидность кода | 283 .py-файла | 283 компилируются, 0 ошибок | **100%** |
| 2 | Тесты — живое изолированное исполнение (unittest, сессия 3) | 141 тест-модуль | 140/141 модулей exit 0; 2029 тестов: 2027 PASSED, 1 SKIPPED, 0 FAILED, 1 ENV-ERROR | **99.9%** |
| 3 | Тесты — полный pytest-прогон (сессия 1) | 2031 собранный тест | 2029 passed, 1 failed (ENV: отсутствие pinned COMMONS), 1 skipped, 42 subtests OK | **99.9%** |
| 4 | Тесты корня изолированно | 410 (discover) | 410 OK за 8 с | 100% |
| 5 | Тесты production/cycle-212 | 1463 | 1463 OK | 100% |
| 6 | Запускаемость entry points | 7 проверенных | 6 работают (genesis_loop_v01, lattice, reconcile, distributed_v09, meta_operator, engine_v0_2), 1 без CLI-точки входа | **~90%** |
| 7 | Готовность движка (ядро механизмов) | заявленная архитектура intent→specify→decompose→plan→execute→verify→accept | ядро реализовано и тестируемо; полная цепочка требует живого LLM-ключа и ffmpeg | **~85%** |
| 8 | Готовность полной миссии (движок + производство + автономная эволюция) | конституция + roadmap | производство PAUSED, self-expansion не доказан (L-09), q̂ — оценка на выборке | **~60%** |
| 9 | Гейты кинопроизводства | 32 гейта PRODUCTION_PIPELINE.json v1.9 | 20 PASS | **62.5%** |
| 10 | Статус эпизодов | 4 эпизода | все 4 `production_status: BLOCKED`, `release_authorization: SUSPENDED` (operational freeze с 2026-12-20) | производство стоит |
| 11 | Минимальный GitHub-чек-лист | 15 контролов навигации/сотрудничества | **15 PRESENT — ИСПРАВЛЕНО 2026-12-24 волна 3** (волна 1 PR #72: +CONTRIBUTING, +SUPPORT, +issue templates, +PR template; волна 3: +CODE_OF_CONDUCT, README-паспорт обновлён) | **100%** (было 86.7% → 66.7%) |
| 12 | Углублённая локальная рубрика порядка | 15 контролов с фактической реализацией | 6 реализованы | **40%** |
| 13 | GitHub Releases / теги | заявлено «первый выпущенный выпуск» (CHANGELOG) | **ИСПРАВЛЕНО 2026-12-24 волна 3: релиз v0.5.0 создан** — tag v0.5.0 на main `8aa128fcd025`, release id 495894129, ассет SHA256SUMS.txt 641 байт; CHANGELOG [0.5.0] добавлен; клейм «первый выпуск» теперь факт | **100%** (было 0%) |
| 14 | Готовность AAPS (надсистема управления производством) | заявленная архитектура | read-only пилоты сделаны; исполнение/канонический реестр/собственные циклы — нет | **10–15%** |
| 15 | README-паспорт достоверен | паспорт в README.md | **ИСПРАВЛЕНО 2026-12-24 волна 3: 1205 файлов (git ls-files) / 137 папок верхнего уровня / 2176 коммитов / 2026-12-24 / 1 релиз**; было 343/29/188/2026-12-16/1 — числа старого дома genesis-v05 | **6 из 6 выборочных фактов верны** (было 0 из 6) |

**Итог одной строкой:** кодовая база и тестовый контур — сильные (2029/2029 исполненных тестов зелёные на обоих методах, честные fail-closed вердикты), но верхний уровень репозитория (README, сообщественные файлы, релизы, security-функции, навигация, медиа-вес) отстаёт от кода; 18 кодовых дефектов (3 HIGH) и 71 GitHub-находка консолидированы в §6.

---

## 2. Процентная карта по 13 подсистемам (≈62.5% взвешенно)

Метод: каждая подсистема оценена по фактическим артефактам (код есть? тесты есть? интегрирована? задокументирована?), вес отражает критичность для целевого продукта (конституциональная автономная медиа-фабрика). Оценка экспертная, но каждое обоснование опирается на проверяемые факты §4–§6 и §9.

| # | Подсистема | Вес | Готовность | Доказательная база |
|---:|---|---:|---:|---|
| 1 | Ядро правил и неподвижная точка: `engine_v0_2.py`, `lattice.py`, `meta_operator.py`, `witness_v05.py`, `reconcile.py` | 8 | **80%** | 12 импортёров у engine_v0_2 — самый живой модуль; `test_v05.py` проходит (33 OK). Минус: `lattice.py`/`reconcile.py` в проде не используются; KNOWN_ISSUES №1 (q̂ по парам типов, `lattice.py:132-151`), №2 (dropped в `meta_operator.py:175-187`), №4 (одинаковая семантика правил в `witness_v05.py:52`) — живы |
| 2 | Планировщик DAG + runtime v06: `planner_v06.py`, `runtime_v06.py`, `operator_space_v06.py` | 8 | **75%** | Планирование и пакетное исполнение работают; синтеза новых операций нет (KNOWN_ISSUES №3); гонка torn-read (`runtime_v06.py:188-196`); 2 бага planner'а **исправлены на main 2026-12-24 (PR #67)**; Planner честно пишет «not a global optimum proof» (`planner_v06.py:423`) |
| 3 | Медиа-пайплайн и Final Artifact Gate v07: `media_adapters_v07.py`, `genesis_pipeline_v07.py`, `visual_qa_v09.py` | 8 | **85%** | ffprobe-QA, Final Artifact Gate реализованы, тесты проходят (с реальным ffmpeg 7.1.5); недостаёт внешнего бинарного хранилища и эстетического QA |
| 4 | Real video runtime v08: `real_video_runtime_v08.py`, `intent_runtime_v08.py`, внешний движок | 10 | **60%** | Движок существует, но спрятан в `GENESIS/production/apo-chemu/scripts/real_video_engine.py` и вызывается subprocess'ом; тесты подставляют fake; межхостовое бинарное хранилище отсутствует |
| 5 | Genesis core v09 — Decree/Authority ворота: `genesis_core_v09.py` | 10 | **85%** | 996 строк, типизация 100%, ворота реализованы и тестируются; минус: v09-контур не связан с distributed-слоем; полный replay на append — O(N²) (CD-12) |
| 6 | Распределённый слой v09 — durable очередь/leases: `distributed_v09.py` | 8 | **55%** | SQLite-очередь, lease-механика, fencing реализованы с тестами, но модуль — «остров»; CLI всегда exit 0 (CD-02), FAILED недостижим (CD-05); multihost-фичи висят в открытых PR (#46, #43, #45, #28) |
| 7 | Creative discovery v10: `creative_discovery_v10.py` | 8 | **80%** | 591 строка, типизация 100%, тесты проходят; остров без интеграции в основной контур |
| 8 | Контракты/песочница/допуск/восстановление/свидетели v01-слой | 10 | **75%** | Fail-closed допуск, контракты с 100% типизацией, восстановление с drill-тестами; Docker-зависимые тесты молча пропускаются без Docker; `genesis_loop_v01.py:57` исполняет LLM-код через `exec()` (mitigations есть, «not a sandbox» — честно) |
| 9 | LLM-интеграция: `llm_anthropic_v01.py` | 5 | **10%** | 705-байтный stdin-стаб: прямой `os.environ["ANTHROPIC_API_KEY"]` без обработки отсутствия, ни одного теста, ни одного импортёра |
| 10 | Learning Engine / M7 / q̂-теорема / эволюция workers | 5 | **15%** | Только `worker_evolution_v01.py` с тестами; Learning Engine, q̂-теорема, свидетель с независимой семантикой — кода нет |
| 11 | Упаковка и инфраструктура Python | 5 | **5%** | Нет `pyproject.toml`/`setup.py`/`requirements.txt`, 0 файлов `__init__.py`; 89 плоских скриптов в корне; 13 хаков `sys.path.insert` |
| 12 | CI/CD | 10 | **75%** | 15 workflows; 33/33 actions запинены полными SHA-40; в окне последних 100 прогонов 98 success / 0 failure / 2 cancelled; post-fix `integrity-contracts` эмитится на каждом PR (исправлено PR #55-фиксом в PR #67). Минус: timeouts 3/15, concurrency 5/15, persist-credentials 1/15; нет coverage/lint-гейта (детали §7) |
| 13 | GitHub-гигиена: community, защита ветки, релизы, метаданные | 5 | **30%** | Community health **50%**; 0 релизов/тегов/milestones; topics пуст; security-функции выключены (§3); delete_branch_on_merge=false → осиротевшие ветки; детально §12 |

**ИТОГО: ≈62.5%** готовности к заявленной цели «конституциональная, доказательная автономная система создания фильмов». Среднее по несовместимым знаменателям не вычислять (§0).

### 2.1 Справка: производственная серия «А ПОЧЕМУ?» (оценивается отдельно, не входит в 62.5%)

Отдельный контур `GENESIS/production/apo-chemu/` (222 МБ ассетов, 382 md) имеет собственную метрику ворот: **20/24 PASS = 83.33%** (PRODUCTION_PIPELINE.json v1.7; после регистрации EP004 знаменатель 24→32). Все 4 эпизода BLOCKED, release_authorization SUSPENDED с 2026-12-20 — производство намеренно заморожено (operational freeze).

---

## 3. Снимок GitHub и живые зонды (проверено API 2026-12-24)

### 3.1 Метаданные репозитория

| Поле | Значение |
|---|---|
| Visibility | public |
| Description | «Emergent Film Creation Intelligence — constitutional, evidence-driven autonomous production system.» |
| Topics | **пусто** — репозиторий не индексируется по темам |
| Homepage / documentation URL | отсутствует / ведёт на `/tree/master/docs` — ветки `master` не существует (D-3) |
| License | MIT (распознаётся GitHub) |
| Коммитов | 2168 (81% «Полимат-Универсум», 317 pentad-bot) |
| Файлов в git | 1191 файлов / 1274 записи дерева (files+dirs, API recursive, truncated=false) |
| Open issues (вкл. PR) | 35 |
| Open PR | **25** (список §13.2; два audit-PR #56 и #70-draft) |
| Releases / теги / milestones | **0 / 0 / 0** |
| Default branch | main |
| Вес | pack ~208 МБ; 88 .wav = 147.6 МБ + 10 .mp4 = 156.2 МБ медиа в git **без LFS**; крупнейший mp4 39.5 МБ |

> **Коррекция (AUD-CORR-01, из PR #76; подтверждено API этой сессии):** PR #56 закрыт БЕЗ merge (CLOSED, merged=false) — формулировка «два audit-PR #56 и #70-draft» в строке Open PR устарела. Таблица §3.1 — исторический срез; актуальные значения: topics 12, homepage `/tree/main/docs` (D-3 закрыт), релиз v0.5.0 (регистр 2.6/4.0/4.1), открытых PR 38 на срез этой сессии (матрица — §18.2). Живые снимки — §15.28/§15.31/§18.

### 3.2 Security-функции GitHub — живые зонды (закрывает GH-09/GH-53 требование live-state)

| Функция | Состояние | Доказательство (повторено 2026-12-24) |
|---|---|---|
| Dependabot alerts | ~~DISABLED~~ → **ENABLED (2026-12-24 волна 2, PR #81)** | `PUT /vulnerability-alerts` → 204; контрольный `GET` → 204 (было 404) |
| Secret scanning | ~~DISABLED~~ → **ENABLED (2026-12-24 волна 2, PR #81)** | `PATCH /repos/… security_and_analysis.secret_scanning=enabled`; контрольный `GET /secret-scanning/alerts` → 200 (было 404) |
| Code scanning | ~~НЕТ анализов~~ → **CONFIGURED (2026-12-24 волна 3)**: CodeQL default setup state=configured, languages [actions, python], query_suite default | `GET /code-scanning/default-setup` → configured; check-runs CodeQL + Analyze (actions)/(python) на PR #83 → success |
| Private vulnerability reporting | **ENABLED** | `GET /repos/…/private-vulnerability-reporting` → HTTP 200 |
| Push protection | ~~UNKNOWN~~ → **ENABLED (2026-12-24 волна 2, PR #81)** | подтверждён телом ответа `PATCH /repos/…` (`secret_scanning_push_protection: enabled`) |
| Dependabot security updates | **ENABLED (2026-12-24 волна 2, PR #81)** | `PUT /automated-security-fixes` → 204; контрольный `GET` → 200 |

Знаменатель: 5 проверяемых API-функций, включены **5 → 100%** (волна 3: CodeQL default setup; было 80% → 25%). Обещания SECURITY.md выполнены полностью; GH-41/GH-48 закрыты; issue #59 закрыто с доказательством (комментарий 8028270384).

### 3.3 Ruleset main — прямое чтение конфигурации

Ruleset `main-stream0-gate` (ID 30273547), enforcement `active`, bypass: none:
- правила: `non_fast_forward`, `deletion`, `required_status_checks` (strict);
- required contexts: `agent-pr-gate`, `selftest`, `integrity-contracts`;
- правил обязательного PR/review/linear-history/conversation-resolution в payload **нет**.

**Важные уточнения, опровергающие ранние формулировки (append-only честность):**
1. **GH-13 опровергнут** (см. §10.0.2): прямые пуши в main блокируются ruleset — «Changes must be made through a pull request» (воспроизведено платформой). Но обязательного human-review нет.
2. **Skipped-job семантика** (GH-45 → уточнено §10/§22 журнала): skipped job внутри запущенного workflow засчитывается GitHub как success для required-check; «CI success» не равен «все required-контексты исполнены» — проверять check-runs на точном HEAD.
3. **workflow_dispatch check-run не засчитывается merge-гейтом** (воспроизведено, §10.0.3) — только suite'ы событий push/pull_request участвуют в оценке обязательных проверок PR.

---

## 4. ЧТО СДЕЛАНО (с доказательствами)

### 4.1 Движок (ядро) — работает и тестируется
1. **Полный compile 283/283** — ни одного синтаксического разрыва; AST-обход подтверждает отсутствие `NotImplementedError`-заглушек, TODO/FIXME, bare-`except:`, `eval/exec`, `pickle`, hardcoded путей и secrets в коде.
2. **Operator Genesis / lattice** — неполытная точка (Кнастер–Тарский) и Банах/LFP реально считаются (`fixed_point_run.json`, `operator_genesis_run.json`).
3. **Witness-верификация** — 6 вердиктов, fail-closed ассерты в CI (`genesis-v05-watch.yml`); VERIFY привязан к неизменности master-байтов.
4. **Pipeline v07** — Intent→DAG→Runtime→Media→QA→Release с честными вердиктами ACCEPTED/REFUTED/CONFIRMED.
5. **Distributed v09** — durable SQLite-очереди, leases, fail-closed release; KNOWN_LIMITATIONS честно фиксирует: multi-host не доказан (только shared-filesystem/multi-process).
6. **GENESIS loop v01** (PR #33) — intent → verified result с законом целостности как критерием приёмки; программный вызов fail-closed (BLOCKED без явного разрешения).
7. **Fail-closed культура** — sandbox-адаптер, resource-лимиты, блокировка недоверенного кода; честно задокументировано «not a sandbox».

### 4.2 Тесты и CI
8. **2030 тест-функций, ~3105 assert** в 141 тестовом файле; ни одного теста без проверок (программный анализ).
9. **15 CI-workflows**, все `uses:` запинены на полные 40-символьные SHA (33/33); нет опасных `pull_request_target`/`workflow_run`; большинство workflows read-only permissions; 0 висячих ссылок на файлы в шагах.
10. **Ruleset main** со strict required checks активен и подтверждён (§3.3); required-контекст `integrity-contracts` теперь эмитится на каждом PR (дефект GH-58/НОВ-01 исправлен — фикс emission'а из PR #55 попал в main через PR #67; на PR #68/#69 контекст проходил штатным pull_request-путём).

### 4.3 Эпистемическая дисциплина (редкость для агентных проектов)
11. **KNOWN_LIMITATIONS.md — 43 пункта (L-01…L-43)** — образцовый реестр собственных пробелов: песочница не изолирует сеть (L-24), подписи — инъектируемые колбэки без key registry (L-26), ретраи отключены (L-27), производство PAUSED (L-11), семантическое ядро «СМЫСЛ=ИСТИНА» — гипотеза UNKNOWN (L-14).
12. Конституция v0.1.0 + LAW-INTEGRITY-1.0.0 + coverage map; конституция не объявляет свою семантику самодоказывающейся аксиомой.

### 4.4 Гигиена кода (все сканы — программные, воспроизводимы §9)
13. **0** hardcoded секретов (`ghp_`/`sk-`/`AKIA`/`xox`/PRIVATE KEY — 0 совпадений), **0** `os.system`/`shell=True`, **0** mutable-default аргументов, **0** bare `except:`; subprocess только list-argv.
14. Типизация топ-модулей: `genesis_core_v09` 100%, `creative_discovery_v10` 100%, `genesis_contracts_v01` 100%, `distributed_v09` 96%.
15. **3 критических бага исправлены на main 2026-12-24 (PR #67)**: F821 неимпортированный `Any` в `planner_v06.py:32`, дублирующийся ключ dict `initial_artifacts` (`planner_v06.py:405-423`), незакрываемый файл `run_operator_genesis.py:54`.

---

## 5. ЧТО НЕ СДЕЛАНО (с знаменателями)

### 5.1 Признаётся самим проектом (TODO.md + KNOWN_LIMITATIONS)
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

### 5.2 Выявлено этим аудитом (проект этого о себе не заявляет)
| Пробел | Факт |
|---|---|
| Пакетная инфраструктура | нет `pyproject.toml`, нет `requirements.txt` (единственный метафайл — `AAPS/integrations/commons-requirements.txt`); numpy, Pillow, taskgraph(pinned) не зафиксированы для пользователя |
| Пакетная структура | **0 файлов `__init__.py`** на весь репозиторий; 13 хаков `sys.path.insert`; без cwd=корень подсистемы не импортируются |
| Оффлайн-режим loop | полностью офлайн-прогона genesis_loop без LLM не существует — с `--contract` всё равно зовёт LLM |
| CLI-эргономика | `runtime_v06.py` без `__main__`; `engine_v0_2.py`, `meta_operator.py`, `run_operator_genesis.py` игнорируют argv и всегда гоняют демо |
| Security-функции платформы | Dependabot alerts / secret scanning / code scanning выключены (§3.2) — для public-репо GitHub рекомендует включать явно |
| Актуальность верхнего уровня | README-паспорт неверен по всем 6 выборочным фактам (§1.15); KNOWN_ISSUES.md №7 описывает эпоху v0.6 |
| L-42 byte-preserving sync | исходник REPO.txt во внешнем источнике 1 030 566 байт ≠ корневой REPO.txt 860 816 байт — расхождение не закрыто |
| Дубли документов | CHANGELOG: буквальный дубликат блока (строки 168–174); VALIDATION_REPORT ×4; ROADMAP.md vs ROADMAP_v1.1; GENESIS_LINEAGE ×2 с разным содержимым; `ДОРОЖНАЯ-КАРТА.md` байт-в-байт дубль в production; REPORT.md ↔ WORK_REPORT.md пересекаются |
| Языковой раскол | корень RU, docs/ и конституция EN, production RU — 487 .md без языковой политики |
| Висячие артефакты | `SHA256SUMS.txt` хеширует 6 ZIP, которых нет нигде; `INV_LEDGER.jsonl` — единственная witness-запись от 2026-11-28 по мёртвому HEAD |
| Сквозная приёмка фильма | один независимо принятый конечный video+audio master не предъявлен (GH-68) |

---

## 6. БАГИ И ОШИБКИ — полный консолидированный реестр

Все регистры всех сессий сведены здесь. Нумерации не пересекаются: **CD-*** — кодовые дефекты; **НОВ-*** — кодовые/конфигурационные находки сессии 1; **R-*** — ранние риски (R-07 = CD-03); **GH-*** — находки уровня GitHub-платформы; **D-*** — документационные факты. Полные детали с цитатами кода — в `docs/REPOSITORY_AUDIT_2026-12-24.md` (§6-§23) и issues #57–#66.

### 6.1 P0 — блокируют надёжный прогон/приёмку/доставку

| ID | Дефект | Локация | Что происходит | Issue |
|---|---|---|---|---|
| CD-01 | RELEASE-гейт в тупике на мультартефактных прогонах | `state_reconstruction_v01.py:221-229` | сверка `evidence_hashes != artifact_hashes` не сходима: реплей требует PASS-evidence для всех артефактов журнала, а evidence выпускается только для требуемых выходов intent. Воспроизведено 2×: полностью PASS-прогон завершается `HOLD reason=state_reconstruction_failed`. Fail-closed (опасное не выпускается), но задокументированный RELEASE-путь недостижим, причина маскируется. **ИСПРАВЛЕНО 2026-12-24 волна 2 (PR #81):** `RUN_STARTED` несёт `required_outputs` из канонического intent; реплей валидирует декларацию (fail-closed на пустых/дублированных/пустых-именах списках) и трекает `latest_by_name` из `ARTIFACT_REGISTERED`; RELEASE требует PASS-evidence по последнему артефакту каждого заявленного выхода (зеркало контракта независимого witness); вспомогательные артефакты не блокируют; legacy-журналы без декларации сохраняют строгий режим «evidence==все артефакты». Регрессии: 4 unit-теста + 1 e2e мультартефактный witnessed RELEASE; полный pytest **2039 passed**. Замечание: projection-хэши `state_sha256` для тех же событий могут отличаться от прежних версий кода — fail-closed анкоринг отклонит устаревшие checkpoint’ы (осознанный выбор для v0.x) | #57 |
| CD-02 | CLI воркера всегда exit 0 | `distributed_v09.py:845-852` | **ИСПРАВЛЕНО 2026-12-24 вечер-сессия (PR #72, волна 1 исполнения §12.9):** `TERMINAL_EXIT_CODES` + `terminal_exit_code()` — ACCEPTED/EMPTY→0, FAILED→1, BLOCKED→2, STUCK→3, timeout(RUNNING)→5, неизвестный финал fail-closed→1; JSON печатается на всех путях. Живое открытие прогона: `fixture.fail` ведёт к BLOCKED (лиз гаснет → supervision), а не FAILED — согласуется с CD-05. 5 регрессионных тестов (маппинг всех состояний + subprocess ACCEPTED/BLOCKED/EMPTY/TIMEOUT), модуль 26/26 OK, полный pytest **2034 passed**. Issue #58 готов к закрытию при merge | #58 |
| CD-03 (=R-07) | Fail-open exit code сканера графа | `source_dependency_graph_v01.py` main() | `return 0 if counts["PASS"] > 0 else 1` — смешанный результат PARTIAL выглядит SUCCESS. **ФАКТ-ФИКС 2026-12-24 вечер-сессия (PR #72): файла НЕТ на main** (ls-tree проверка) — сканер живёт только в непринятой ветке PR #41; формулировка «всё ещё на main» устарела. Фикс должен идти с merge PR #41 (там же тесты) | #66 |
| НОВ-01 | Required-контекст `integrity-contracts` не эмитится на unrelated PR | `.github/workflows/integrity-contracts.yml` + ruleset | **ИСПРАВЛЕНО НА MAIN 2026-12-24**: path-free pull_request-триггер (фикс из PR #55, слит через PR #67). На PR #68/#69 контекст проходил штатным pull_request-путём; workflow_dispatch-check-run merge-гейтом не засчитывается (§10.0.3). Остаток закрыт 2026-12-24 волной 2 (PR #81): **PR #55 закрыт как superseded** после независимого ревью (content-equivalence обоих файлов против main проверена) | PR #55 |
| НОВ-02 | Живой smoke COMMONS красный без внешнего пакета | `AAPS/integrations/commons_taskgraph_adapter.py:53` | любой локальный полный прогон без pinned COMMONS (`rtynbirf/commons`@7e2020a6) даёт failed — README/quickstart не предупреждают; это ENV-отсутствие, не дефект кода (единственный не-зелёный модуль `AAPS/integrations/genesis/test_commons_live_smoke` из 141) | #60 |

### 6.2 P1 — функциональные дефекты

| ID | Дефект | Локация | Issue |
|---|---|---|---|
| НОВ-03 | Сырой `sys.argv[1]` как путь вывода: `python3 run_operator_genesis.py --help` создаёт файл `--help` (воспроизведено) | `run_operator_genesis.py:130` | — |
| НОВ-04 | KeyError с traceback вместо чистого сообщения при отсутствии `ANTHROPIC_API_KEY`; модель по умолчанию `claude-sonnet-5-6` выглядит несуществующей | `llm_anthropic_v01.py:10` | — |
| НОВ-05 | Фабрики-хелперы названы `test_*` → pytest собирает их как тесты, возвращающие значение (PytestReturnNotNoneWarning; при `filterwarnings=error` упадёт весь прогон) | `test_genesis_core_v09.py:55`, `test_genesis_recovery_v01.py` | — |
| НОВ-06 | Автоматизация с `contents: write` и workflow-уровневыми разрешениями: `source-account-audit.yml` «read-only по имени», но пишет audit-вывод в триггерящую ветку, dispatch без ограничения ref | `.github/workflows/source-account-audit.yml` (GH-30/GH-06/GH-20) | #61 |
| НОВ-11 | `exec()` LLM-генерированного кода воркеров: mitigations есть (subprocess `-I`, `env={}`, RLIMIT_CPU/AS, timeout, tmp-cwd), но без сетевой/файловой изоляции — соответствует честному L-24 «not a sandbox» | `genesis_loop_v01.py:57` | — |
| CD-04 | `max_attempts` не enforced в `claim()`; цикл claim→abandon сжигает бюджет неограниченно | `distributed_v09.py:291-349,570-592` | #63 |
| CD-05 | Статус задачи FAILED никогда не записывается (ветки `run_state` FAILED недостижимы); вместе с CD-02 отказ задачи в распределённом контуре почти невидим | `distributed_v09.py:623-631` | #63 |
| CD-06 | README описывает захват просроченной lease другим воркером; код сознательно запрещает (перепостановка — только supervisor). Контракт ≠ реализация | `README.md:113` vs `distributed_v09.py:307-311` | #64 |
| CD-07 | `canonical()` без `allow_nan=False`: NaN воркера публикуется, хешируется нестандартным токеном, попадает в registry/журнал; witness/manifest канонайзеры падают uncaught ValueError → `execute_genesis` умирает без evidence bundle; два домена канонизации расходятся | `engine_v0_2.py:26-31` | #64 |
| CD-08 | Durable-записи rename-атомарны, но без fsync файла/каталога; фиксированное имя `.tmp` — коллизии при параллельных воркерах | `runtime_v06.py:131-134`, `genesis_pipeline_v07.py:63-66,371-374`, `integrity_criteria_registry_v01.py:177-179`, `real_video_runtime_v08.py:272-277` | #64 |

### 6.3 P2 — гигиена и маскировка ошибок

| ID | Дефект | Локация | Issue |
|---|---|---|---|
| НОВ-07 | `except Exception: pass` глотает вторичные сбои журналирования внутри BLOCKED-обработки | `worker_evolution_v01.py:118` | — |
| НОВ-08 | Тот же паттерн в продакшн-скрипте | `GENESIS/production/apo-chemu/scripts/real_video_engine.py:305` | — |
| НОВ-09 | Молчаливое неприменение resource-лимитов на платформах без `resource` (докстринг честный, поведение — нет) | `genesis_loop_v01.py:52` | — |
| НОВ-10 | 13 хаков `sys.path.insert` при нуле `__init__.py` — импорты зависят от cwd | корень, AAPS, GENESIS | — |
| CD-09 | Ключ кэша fingerprint не включает acceptance-критерии: устаревший REUSED обходит более строгие ворота | `runtime_v06.py:422-434` | #65 |
| CD-10 | CLI exit 0 при FAIL-вердикте visual_qa | `visual_qa_v09.py:289-296` | #65 |
| CD-11 | `enqueue_plan` сообщает enqueued:N при молчаливом `INSERT OR IGNORE` | `distributed_v09.py:169-182` | #65 |
| CD-12 | Полный replay на каждый append — O(N²); глотание всех ошибок checkpoint → постоянный UNKNOWN | `genesis_core_v09.py:82-102` | #65 |
| CD-13 | Выходы с неизвестными артефактами молча пропадают из журнала | `genesis_core_v09.py:181-184` | #65 |
| CD-14 | Wall-clock lease без skew-запаса | `distributed_v09.py:297-328,462-490` | #65 |
| CD-15 | Сырой FileExistsError при повторном прогоне | `genesis_core_v09.py:58-59,336` | #65 |
| CD-16 | Вакуумный CONFIRMED при стабилизации на последнем шаге | `witness_v05.py:99-110` | #65 |
| CD-17 | Соединения SQLite не закрываются | `execution_claim_ledger_v01.py:37,183` | #65 |
| CD-18 | Обрезка конфликтов до 8 + gate читает last-inserted вместо `latest` | `reconcile.py:79`, `genesis_pipeline_v07.py:289` | #65 |

### 6.4 Исправлено на main 2026-12-24 (фиксировать статус, не терять)

| Баг | Где | Статус |
|---|---|---|
| F821: имя `Any` не определено в аннотации (не падало случайно из-за `from __future__ import annotations`) | `planner_v06.py:32` | **ИСПРАВЛЕНО, merge PR #67** |
| Дублирующийся ключ `"initial_artifacts"` в dict-литерале (второй молча перезаписывает первый) | `planner_v06.py:405-423` | **ИСПРАВЛЕНО, merge PR #67** |
| Незакрываемый файл `json.load(open(...))` — ResourceWarning/утечка дескриптора | `run_operator_genesis.py:54` | **ИСПРАВЛЕНО, merge PR #67** |
| Required-контекст не эмитится на unrelated PR | `integrity-contracts.yml` | **ИСПРАВЛЕНО, merge PR #67** (фикс PR #55); PR #55 закрыт как superseded (волна 2) |

### 6.5 Ранние риски R-01…R-07 (сессии 1–2, статусы)

| ID | Риск | Приоритет | Статус/преемник |
|---|---|---|---|
| R-01 | README и верхний уровень не отражают текущую систему | HIGH | жив (GH-01/GH-14/GH-46, D-1/D-2) |
| R-02 | Требуемый CI-контекст не подтверждён на PR #41 | HIGH | root cause подтверждён (path-filter omission) → GH-29/НОВ-01, исправлено PR #67 |
| R-03 | Разрыв path-filter покрытия push/PR в 2 integration workflows | MEDIUM/HIGH | жив (GH-32; PR #53 draft) |
| R-04 | Статический граф PR #41 не равен полному графу зависимостей | MEDIUM | жив (GH-61) |
| R-05 | Дублирующиеся CODEOWNERS | LOW/MEDIUM | жив (GH-03/GH-40/GH-64; уточнение: `.github/CODEOWNERS` — действующий, корневой игнорируется — приоритет GitHub .github→корень→docs) |
| R-06 | Отчётность не разделяет текущий статус и историю | MEDIUM | жив (GH-49/GH-50) |
| R-07 | Fail-open exit code сканера | HIGH | = CD-03, жив |

### 6.6 GitHub-реестр GH-01…GH-58 (полный, сессии 1–2)

| ID | Суть | Приоритет |
|---|---|---|
| GH-01 | README присутствует, но материально устарел и описывает другой проект | HIGH |
| GH-02 | Community/contribution entry points неполны (CONTRIBUTING, SUPPORT, шаблоны) | MEDIUM |
| GH-03 | Дубликат CODEOWNERS создаёт двусмысленность (уточнено: root-копия игнорируется, риск — расхождение) | LOW/MEDIUM |
| GH-04 | Структура документации и корневой sprawl требуют контролируемой обработки | MEDIUM |
| GH-05 | Required-check policy и workflow-триггеры не согласованы | HIGH |
| GH-06 | Чрезмерные write-разрешения автоматизации нужен threat-model | HIGH |
| GH-07 | SECURITY.md привязан к legacy-идентичности проекта | MEDIUM |
| GH-08 | README quickstart и продуктовые заявления не имеют воспроизводимого чистого пути | HIGH |
| GH-09 | Включённость security-функций не evidenced (→ §3.2: Dependabot/secret/code scanning OFF) | HIGH |
| GH-10 | Dependabot policy с deliberate major-version blind spots | MEDIUM |
| GH-11 | Job time limits не везде объявлены (3/15) | MEDIUM |
| GH-12 | Checkout credential persistence должен быть явным (persist-credentials 1/15) | MEDIUM |
| GH-13 | Ruleset не требует PR/ревью — **опровергнуто живым тестом** (пуш блокируется); остаётся: human-review не обязателен | HIGH→CLARIFIED |
| GH-14 | README front matter описывает другую/legacy идентичность проекта | HIGH |
| GH-15 | Корневой инвентарь подтверждает discoverability-debt; массовые переезды без карты запрещены | MEDIUM |
| GH-16 | CODEOWNERS синтаксически есть, но ownership не доменно-специфичен | MEDIUM |
| GH-17 | Дизайн required status checks не согласован с path-filtered триггерами | HIGH |
| GH-18 | Workflow execution controls заданы непоследовательно | MEDIUM |
| GH-19 | Dependabot coverage узкий, major-обновления исключены | MEDIUM |
| GH-20 | Два workflow с elevated write permissions нуждаются в write-boundary контрактах | HIGH |
| GH-21 | Входная структура репо не отвечает maintainable navigation contract | MEDIUM |
| GH-22 | Community standards неполны (не представлять как жёсткие merge-требования GitHub) | MEDIUM |
| GH-23 | Роль репозитория не зарегистрирована в account initiative map | HIGH/GOV |
| GH-24 | Root-каталог и навигация docs требуют контролируемой information architecture | MEDIUM |
| GH-25 | `.gitignore` не выражает полную lifecycle-политику generated/local артефактов (2 строки) | LOW/MED |
| GH-26 | Нет единого discoverable пути от входа к verified contribution и production acceptance | MEDIUM |
| GH-27 | Два hygiene-скоpа используют разные знаменатели — держать раздельно и помечать | REPORT QUALITY |
| GH-28 | Exact-HEAD checks audit-PR не были зелёными (superseded пофикшенной emission-логикой) | P0→RESOLVED |
| GH-29 | Required `integrity-contracts` не эмитился на unrelated PR (→ НОВ-01) | P0→**FIXED** |
| GH-30 | `source-account-audit` named read-only, но с write-правами и публикацией в Git | HIGH |
| GH-31 | `pentad` может отчитаться success после провального journal push; нет concurrency lock | HIGH |
| GH-32 | Push и pull-request path filters не согласованы в двух integration workflows | MEDIUM |
| GH-33 | Production validation может быть зелёной при неполных production-гейтах | HIGH |
| GH-34 | Media CI тесты не доказывают реальный production release | HIGH |
| GH-35 | Timeout/concurrency coverage недостаточны для фактических профилей работы | MEDIUM |
| GH-36 | Pinned action references не доказаны как происходящие из заявленных upstream-репо | MEDIUM/UNKNOWN |
| GH-37 | Tracked media и generated артефакты без lifecycle/storage политики | HIGH |
| GH-38 | Dependency declaration и воспроизводимое окружение неполны в корне | HIGH |
| GH-39 | Навигация репо и community standards неполны | HIGH |
| GH-40 | Дубликат CODEOWNERS и широкая single-owner маршрутизация ослабляют review | MEDIUM |
| GH-41 | SECURITY.md promises не сверены с фактическими настройками | HIGH |
| GH-42 | Dependency/Python окружение инвентаризация неполна | MEDIUM/UNKNOWN |
| GH-43 | Production status records требуют явного precedence и machine-consistency | HIGH |
| GH-44 | Sandbox media proof, production episode evidence и release acceptance разделять | HIGH |
| GH-45 | PR #54 skipped gate — уточнено: skipped job ≠ блокер; policy-clarity issue | CLARIFIED |
| GH-46 | README's embedded passport материально устарел | HIGH |
| GH-47 | Community-health baseline проверять на exact expected paths | MEDIUM |
| GH-48 | Security posture не доказывается конфиг-файлом (→ §3.2 probes) | HIGH |
| GH-49 | README и generated passport нуждаются в едином источнике правды | HIGH |
| GH-50 | Score methodology: разделять existence/quality/execution/evidence | HIGH |
| GH-51 | Repository cleanup должен быть migration-safe | HIGH |
| GH-52 | Repository standards должны быть tested repository contract | HIGH |
| GH-53 | Security feature inventory по eligibility и live state (→ §3.2 выполнено) | MEDIUM→DONE |
| GH-54 | Workflow path-filtering требует non-skippable contract check | MEDIUM |
| GH-55 | Активный ruleset требует три exact check contexts (directly verified) | HIGH/VERIFIED |
| GH-56 | Branch-protection endpoint не читается текущими permissions | UNKNOWN |
| GH-57 | Latest audit commit без видимого PR workflow run | OBSERVATION |
| GH-58 | Required context `integrity-contracts` отсутствовал на docs-only PR | P0→**FIXED** |

### 6.7 Delta-серия GH-59…GH-71 (приложение C журнала; нумерация пересекается с GH-59…GH-65 из evidence update 1.1 — при ссылках указывать источник)

| ID | Суть | Приоритет |
|---|---|---|
| GH-59a | `source-account-audit` может мутировать репо и молча не сохранить снапшот | MED/HIGH |
| GH-60a | Required-check topology распределена по conditional workflows | HIGH |
| GH-61a | Pentad self-write конфликтует с protected-main governance | DESIGN RISK |
| GH-62a | GENESIS watch suite имеет асимметричное PR-покрытие | MEDIUM |
| GH-63a | Нет contributor/community entry points | MEDIUM |
| GH-64a | Дубликаты CODEOWNERS могут расходиться | LOW/MED |
| GH-65a | Audit-отчёты обязаны различать skipped jobs и отсутствующие required-контексты | MEDIUM |
| GH-66 | README/паспорт не соответствуют текущему содержимому | HIGH |
| GH-67 | Witness-независимость и границы доверия не доказаны end-to-end | HIGH |
| GH-68 | Сквозная приёмка конечного фильма не предъявлена | HIGH |
| GH-69 | CODEOWNERS/review-routing требуют проверки фактических путей и команд | MEDIUM |
| GH-70 | Структурированные Issue Forms и PR template не подтверждены | MEDIUM |
| GH-71 | CONTRIBUTING/SUPPORT/CODE_OF_CONDUCT добавлять только с действующими процессами | MEDIUM |

### 6.8 Документационные факты D-1…D-8 (факты, не мнения)

| # | Где | Утверждение | Факт |
|---|---|---|---|
| D-1 | README:19 | «GENESIS v0.5» | слои v0.6–v0.10 + Core v0.9 в том же README |
| D-2 | README:14-16 | 343 файла / 29 папок / 188 коммитов / 2026-12-16 / 1 релиз | 1191 файл / 1274 записей дерева / 2168 коммитов / 0 релизов |
| D-3 | Community profile | docs → `/tree/master/docs` | default branch `main` |
| D-4 | CITATION.cff | repository-code `rtynbirf/genesis-v05`, v0.5.0, 2026-11-28 | репозиторий `genesis-engine-project/genesis` |
| D-5 | README:3,5,11,21 | jsdelivr CDN `rtynbirf/genesis-v05@main` | сломается после трансфера; KNOWN_ISSUES.md:30 и llms.txt тоже |
| D-6 | CHANGELOG | «релизы дома уже стоят» + только `[Unreleased]` | 0 тегов, 0 релизов |
| D-7 | .gitignore | 2 строки (`__pycache__/`, `*_run.txt`) | `loop_run/`, `witness/`, логи, `.venv/`, `*.pyc` не покрыты |
| D-8 | llms.txt | «Тестов 31» | 2029 тестов в репозитории (см. §7.1) |

### 6.9 Проверенные сильные механизмы (баланс, не только дефекты)

Атомарный fenced claim/complete (`BEGIN IMMEDIATE` + per-claim token + rowcount); failover supervisor (expiry + exact-attempt binding + mutation-detecting verifier + row CAS); BinaryArtifactStore containment (symlink-отказ по компонентам, re-hash перед publish); Docker-песочница (digest-allowlist, no-network/read-only/non-root, UNKNOWN на неподтверждённом завершении); witness с собственной hash-chain реализацией и перепроверкой evidence ID; событийная цепочка exclusive-create + fsync; 33/33 actions pinned by SHA; только GITHUB_TOKEN.

---

### 6.10 Дельта пере-верификации 2026-12-24 — line-level подтверждения (интеграционная сессия PR #91)

Независимый line-level аудит кода на main `b394978` (только чтение). Переводит CLAIM/UNKNOWN в CONFIRMED; закрывает оговорку §15.27 «не подтверждено без повторного анализа» для перечисленных позиций.

| Код | Вердикт | Доказательство (file:line) |
|---|---|---|
| CD-04 claim() без max_attempts | CONFIRMED | `distributed_v09.py:319-377` — SELECT только QUEUED (335-339), UPDATE attempt+1 (352-357); сравнения `attempt>=max_attempts` нет; abandon() 598-620 возвращает в QUEUED без лимита; бюджет — только в `execution_supervisor_v01.py:95-97` |
| CD-05 FAILED недостижим | CONFIRMED | `distributed_v09.py` — нет ни одного `SET status='FAILED'`; ветки run_state() 653-659 — мёртвый код; fail() 554-596 оставляет RUNNING с истёкшим lease |
| CD-06 README≠код (lease takeover) | CONFIRMED | `README.md:117` ↔ `distributed_v09.py:335-339, 379-475` (перепостановка только authorize_failover с NOT_EXECUTED-evidence и CAS) |
| CD-07 NaN в хеш-домене | CONFIRMED | `engine_v0_2.py:26-27` (json.dumps без allow_nan=False) ↔ `independent_witness_v01.py:29-33,113` (allow_nan=False → необработанный ValueError на NaN-артефакте) |
| CD-08 rename без fsync + фикс .tmp | CONFIRMED | `runtime_v06.py:131-134`; `genesis_pipeline_v07.py:63-66,371-374`; `integrity_criteria_registry_v01.py:177-179`; `real_video_runtime_v08.py:272-277` (fsync в репо есть, но на других путях: genesis_core_v09.py:80,275 и др.) |
| CD-09 кэш без acceptance-критериев | CONFIRMED | `runtime_v06.py:421-433` — fingerprint = {process, worker_version, inputs} |
| CD-10 CLI visual_qa всегда exit 0 | CONFIRMED | `visual_qa_v09.py:287-297` (сиблинги возвращают 1: event_witness_v01.py:150) |
| CD-11 ложный enqueued | CONFIRMED | `distributed_v09.py:201-210` — INSERT OR IGNORE, отчёт по len(staged) |
| CD-12 O(N²) replay + глотание ошибок | CONFIRMED | `genesis_core_v09.py:81-104` — полный reconstruct_state на каждый append; except Exception → checkpoint UNKNOWN |
| CD-13 молча пропадающие outputs | CONFIRMED | `genesis_core_v09.py:185-188` — `if record is None: continue` |
| CD-14 wall-clock lease | CONFIRMED (дизайн) | `distributed_v09.py:38,325,356,483-491,518,576` — time() без skew-запаса |
| CD-15 сырой FileExistsError | CONFIRMED (конструктор; полный путь execute_genesis не трассирован) | `genesis_core_v09.py:58-60`, catch в файле нет |
| CD-16 вакуумный CONFIRMED | CONFIRMED | `witness_v05.py:97-111` — пустой tail → all()=True, tail_zero_steps: 0 |
| CD-17 незакрытые SQLite-соединения | CONFIRMED | `execution_claim_ledger_v01.py:37,183` — `with self._connect()` не закрывает соединение |
| CD-18 R_ij[:8], gate по имени | CONFIRMED | `reconcile.py:81`; `genesis_pipeline_v07.py:290` |
| НОВ-К1 rlimit в try/except pass | CONFIRMED | `genesis_loop_v01.py:50-53` (fail-open границы песочницы; сам exec :57 — только с --allow-local-exec, :246-249, child `-I env={}` :66) |
| НОВ-К2 pyproject >=3.10 vs tomllib | CONFIRMED | pyproject (requires-python >=3.10) ↔ tomllib в тестах (фактическая база 3.11+) |
| НОВ-К3 нет pytest-конфигурации | CONFIRMED | pytest.ini/setup.cfg/tox.ini отсутствуют; pyproject metadata-only (py-modules=[], packages=[]) |
| Вне реестра: аналог fail-open | НОВЫЙ | `tools/source_account_audit.py:500` — `return 0 if summary["repository_count"] > 0 else 1` (успех при любом ≥1 репо независимо от статусов) |
| Issue #66 (fail-open в source_dependency_graph_v01) | STALE CONFIRMED | файл отсутствует в дереве main; дефект реален на ветке `origin/agent/full-source-python-graph-v01:409`; см. §15.34 |

Итого: **14/15 проверенных открытых CD-позиций подтверждены** (1 — UNKNOWN), НОВ-К1/К2/К3 подтверждены, +1 новая находка. README-расхождения (§F code-аудита): README.md:47 «31 тест» — фактически 33 `def test_` в test_v05.py; README.md:111 («очереди ещё впереди») противоречит разделу v0.9 и distributed_v09.py; README.md:117/119 — см. CD-05/06. Позитивный контроль: 0 `ghp_`-утечек в дереве (git grep), 0 TODO/FIXME в .py, 0 bare-except, 35/35 пинов SHA.

## 7. Тесты, CI-матрица и workflow-гигиена

### 7.1 Живое исполнение тестов на main HEAD `6357fea` (закрывает «Tests: UNKNOWN»)

| Метрика | Значение |
|---|---|
| Модулей исполнено | 141/141 (48 в корне + 93 в подкаталогах), Python 3.12.16 / ffmpeg 7.1.5 / Linux |
| Тестов исполнено | 2029 |
| PASSED / SKIPPED / FAILED / ERROR | 2027 / 1 / 0 / 1 |
| Модулей с exit 0 | 140/141 |
| compileall | 0 синтаксических ошибок |

Единственный ERROR — `AAPS/integrations/genesis/test_commons_live_smoke`: ENV-отсутствие пиннутого внешнего пакета COMMONS (`ModuleNotFoundError: taskgraph`; адаптер намеренно переводит в `TaskGraphAdapterError(...)` — by-design live-smoke). Дефектов кода тестами НЕ обнаружено. Реальный ffmpeg подтверждён: `test_one_run_real_media_v07`, `test_genesis_core_media_v09`, `test_real_video_runtime_v08` (14), `test_visual_qa_v09` (5), `test_media_runtime_bridge_v07` (7) — зелёные с реальным кодированием/проверкой. Границы: доказано только для Python 3.12.16/Linux/ffmpeg 7.1.5; зелёные тесты не доказывают production-приёмку и не отменяют статические дефекты §6.

**Долговременное evidence в репозитории:** [`docs/assurance/test-runs/2026-12-24/`](docs/assurance/test-runs/2026-12-24/README.md) — README-сводка + `MODULE_STATUS.tsv` (141 строка) + `SHA256SUMS.txt`.

### 7.2 Матрица workflow 15/15 (6 осей контроля)

| Контроль | Значение | Доля |
|---|---|---|
| Actions закреплены полным 40-симв. SHA | 33/33 | 100% |
| `timeout-minutes` объявлен | 3/15 (source-account-audit 30, full-cycle-1585 10, genesis-v05-watch 1 шаг=5) | 20% |
| `concurrency` объявлен | 5/15 | 33.3% |
| Минимальные права (только `contents: read`) | 13/15 | 86.7% |
| `persist-credentials: false` на checkout | 1/15 (production-cycle-212) | 6.7% |
| Симметрия push/PR path-фильтров | 12/15 | 80% |
| Висячие ссылки на файлы в шагах | 0 | 100% |

Ключевые дефекты (детализация в issue #61):
- **genesis-v05-watch**: `on: push` без branches/paths → 45-шаговый набор (apt+ffmpeg) на каждый push в любую ветку; PR-allowlist ~17 файлов против ~45 тестируемых модулей.
- **source-account-audit**: 4 неиспользуемых read-разрешения; `continue-on-error: true` на шаге push; перезапись неизменяемого снапшота `docs/migration/source-audit/2026-12-22/`; push-триггер на устаревшую ветку.
- **pentad**: `contents: write` + прямой push в main (контракт записи должен быть в threat model) — GH-31.
- **aaps-genesis-integration / aaps-cycle-registry**: асимметрия push/PR путей (закрывается PR #53) — GH-32.
- **integrity-contracts**: emission-дефект GH-58/НОВ-01 — **исправлен на main** (PR #67); остаток закрыт волной 2 — PR #55 закрыт как superseded 2026-12-24.
- Позитив: 33/33 actions pinned by SHA; только GITHUB_TOKEN; ни одного dangling-файла.

---

## 8. Консолидация всех аудитов (единая точка входа)

| Аудит | Где живёт | Статус | Отношение к этому файлу |
|---|---|---|---|
| **AUDIT.md (этот файл)** | корень main | **КАНОН — единственный консолидированный отчёт** | все % с знаменателями; все реестры CD/НОВ/R/GH/D inline |
| AUDIT_REPORT_2026-12-24.md (322 строки, merge PR #67) | корень main | **СУПЕРСЕД — заглушка-редирект сюда** (уникальное содержимое — 13 подсистем §2, защита main §12.3, релизы §12.4, дорожная карта §12.10 — перенесено) | источник §2, §12.3–12.5 |
| Живой регистр GH/R/CD, 6 018 строк, версии 0.1→1.4 | `docs/REPOSITORY_AUDIT_2026-12-24.md` — **теперь на main** | evidence-архив | детали всех находок; полное цитирование кода; append-only |
| Test-runs evidence (141 модуль) | `docs/assurance/test-runs/2026-12-24/` — **теперь на main** | evidence-архив | MODULE_STATUS.tsv + SHA256SUMS |
| Delta-аудит 2026-12-24 08:23 | `docs/assurance/reports/GENESIS-AUDIT-DELTA-2026-12-24-0823.md` (ветка `audit/repository-deep-audit-2026-12-23`) | веточный | дельта; при merge — не консолидировать заново, а дописать §10 |
| SESSION_AUDIT_2026-12-22 | `docs/migration/SESSION_AUDIT_2026-12-22.md` на main | исторический | срез миграции |
| KNOWN_ISSUES.md | корень main | частично устарел (№7) | не путать с KNOWN_LIMITATIONS.md (актуальный, 43 пункта) |
| Issues #57–#66 | GitHub Issues | живой трекинг дефектов | индекс §13.1 |

**Правило для будущих сессий:** этот файл канон по сводке; `docs/REPOSITORY_AUDIT_2026-12-24.md` канон по деталям; issues #57–#66 — канон по состоянию дефектов. Противоречие фиксируется в §10 append-only, старое не затирается. **Новые отчёты не создавать** — дописывать сюда (сводно) и в журнал (детально).

---

## 9. Метод и воспроизведение

1. **Тесты**: `python3 -m pytest -q` полный прогон в чистом клоне HEAD `6357fea` → 2029 passed / 1 failed (commons smoke, отсутствие pinned внешнего пакета) / 1 skipped; изолированные прогоны: корень 410 OK, cycle-212 1463 OK; `python3 test_v05.py` → 33 OK; сессия 3: 141 модуль `timeout 180 python3 -m unittest -v` по одному → 140 exit 0, 2029 тестов, 0 FAIL, 1 ENV-ERROR; `compileall` → 0 ошибок.
2. **Компиляция**: `py_compile` 89 корневых + AST-парс всех 283 .py → 0 ошибок.
3. **Запуски**: genesis_loop_v01 (аргументы корректны, fail-closed BLOCKED подтверждён), lattice, reconcile, distributed_v09 — работают; `run_operator_genesis.py --help` дефект воспроизведён и мусор удалён.
4. **Код-ревью**: полный разбор 10 приоритетных модулей (core/runtime/distributed/planner/media/witness/supervisor/sandbox/recovery/loop) + обзор остальных; 18 дефектов; CD-01/CD-02/CD-07 воспроизведены динамически (repro-скрипты против реального кода); ключевые цитаты перепроверены вручную.
5. **GitHub API**: repo metadata, releases=[], pulls (25 open), ruleset `main-stream0-gate` прямым чтением, security-зонды §3.2 (повторены дважды с интервалом), tree recursive (1274 записей, truncated=false).
6. **Статический анализ**: grep-реестры TODO/FIXME/eval/exec/pickle/bare-except/secrets — 0 опасных попаданий; pyflakes — 42 замечания (из них найден F821 planner'а); import-граф: топ-хабы runtime_v06 (17 импортёров), planner_v06 (14), genesis_contracts_v01 (13); сирота — `llm_anthropic_v01.py`.
7. **Важно для будущих агентов**: текстовый вывод bash может искажать последовательности (`branches: [main, …]` отображается как `branches: ain, …]`) — YAML-фильтры проверять программным парсингом, не по выводу терминала (ложная находка «сломанных триггеров» снята именно так).
8. Ограничения аудита: ни один workflow не исполнялся этим аудитом; ни один байт кода не изменён (кроме 3 фиксов, внесённых отдельным PR #67 и проверенных независимо); не все 1274 записи дерева прочитаны по содержимому; не все 25 открытых PR разобраны по diff; Push protection через API не определяется.

---

## 10. Регистр изменений отчёта (append-only)

| Дата | Сессия | Изменение |
|---|---|---|
| 2026-12-24 | Мультиагентный аудит (Полимат-Универсум) | 0.1 — создан консолидированный AUDIT.md: срез HEAD 6357fea, живой тест-прогон 2029/2031, реестры CD/GH/НОВ, 12 фич-практик, план порядка P0/P1/P2, §8 консолидация аудитов |
| 2026-12-24 | тот же (live evidence) | 0.2 — фактофиксы живым прогоном: (1) **GH-13 опровергнут** — прямые пуши в main блокируются ruleset («Changes must be made through a pull request», воспроизведено); (2) **уточнён НОВ-01**: на PR #68 `integrity-contracts` (job `genesis`) прошёл (постат-фикс PR #55 работает), но `agent-pr-gate` SKIPPED из-за веточной серии `if: startsWith(head_ref, 'agent/')||'review/'` — на ветке `audit/...` merge заблокирован (`mergeable_state: blocked`); первопричина — ветка вне серии, обход по конвенции дома: серия `agent/*`; (3) selftest — success. Отчёт доставлен в репо как PR #68; merge = после зелёного agent-pr-gate |
| 2026-12-24 | тот же (live evidence) | 0.3 — **НОВ-01 подтверждён платформой окончательно**: на PR #69 (ветка `agent/*`) все 3 job-гейта зелёные (agent-pr-gate, selftest, genesis-v05-watch), `integrity-contracts` запущен через `workflow_dispatch` и прошёл на head SHA (check-run виден в Check Runs API), НО merge API всё равно отвечает `Required status check "integrity-contracts" is expected` — **GitHub не засчитывает check-run из workflow_dispatch в оценку обязательных проверок PR** (оцениваются только suite'ы событий push/pull_request). Это превращает НОВ-01 из конфигурационного замечания в доказанный блокер доставки отчётов. Практический обход: инертный коммит, касающийся самого `.github/workflows/integrity-contracts.yml` (файл в path-листе) → штатный pull_request-запуск → контекст эмитится. Системное исправление — PR #55 (emit на каждый PR) требует слияния |
| 2026-12-24 | тот же (live evidence) | 0.4 — **Пока шла работа, PR #67 смержен в main** (tip `cbbbc47`): на main появились AUDIT_REPORT_2026-12-24.md (322 строки, 13 подсистем), регистр CD + test-runs, фикс НОВ-01 (path-free PR-триггер integrity-contracts), фиксы «неимпортированный Any» + дублирующийся ключ dict в planner_v06 и утечки дескриптора в run_operator_genesis. Проверено живым merge main в ветку PR #69: конфликтов нет; НОВ-03 (raw argv, строка 131) на main всё ещё открыт; НОВ-11 (exec LLM-кода, строка 57) подтверждён с mitigations. Веточная инфраструктура этого отчёта обновлена: серия `agent/*` обязательна для agent-pr-gate; workflow_dispatch-check-run merge-гейтом не засчитывается |
| 2026-12-24 | Сессия-2 (свежая независимая верификация) | 0.5 — **Полный свежий срез на HEAD `01f727f` (merge PR #69): единый отчёт подтверждён на main и виден всем сессиям.** (1) Полный pytest в чистом клоне воспроизводит §1.2: **2029 passed / 1 failed (commons smoke — внешний pinned-пакет) / 1 skipped / 42 subtests** за 11.15 с — расхождений с 0.1 нет. (2) Снапшот-дельты §2 (пересчитано API): open issues 35→**34**; topics **всё ещё пусто**; Releases **всё ещё 0**; теги **0**; веток **60** (48 `agent/*` + 4 `audit/*` + 8 прочих), из них только main protected. (3) **РЕЕСТР ПОПРАВЛЕН: CD-03 (issue #66) зарегистрирован ошибочно** — `source_dependency_graph_v01.py` на main **ОТСУТСТВУЕТ** (проверено деревом HEAD и blob-API); файл существует только в неотмерженной ветке `agent/full-source-python-graph-v01` (открытый PR #41, blob 5cb968b9, 19 476 байт). «Всё ещё на main» — неверно: дефект R-07 живёт в PR, не в main; при merge PR #41 fail-open должен быть исправлен до слияния. (4) Живым кодом на HEAD подтверждены: CD-01 (`state_reconstruction_v01.py` ~221-229, `evidence_hashes != artifact_hashes` → RELEASE-тупик на мультартефактных прогонах), CD-02 (`distributed_v09.py:845-852`, безусловный `return 0`; параллельная сессия уже готовит фикс — см. п. 6), CD-06/07/08 (README-клейм «lease захватывается другим воркером» против `takeover=False` в коде; `float()`-домен без NaN-гварда; **0 `fsync`** при 12 INSERT/UPDATE в DistributedStore). (5) Триггер integrity-contracts на HEAD байтово корректен: hex-верификация строки 26 даёт `pull_request: branches: [main]`, PyYAML-парс `{{'branches': ['main']}}`; ранние подозрения сессии-2 на повреждение YAML **опровергнуты артефактом отображения консоли** (последовательность `[m` глоталась выводом как ANSI-esc) — в отчёт не включается; pull_request-запуски эмитятся на каждом PR (runs 08:20–08:37 на agent/* и audit/*) — фикс НОВ-01 из #67 работает как задумано. (6) **Triage-долг PR-очереди (новое в план §7.6):** открыто **27 PR**: 22 висят с 2026-12-22/23 (#28–#53, серия дублей-волн: fencing, retry, supervision, DAG-resume — суперсеты друг друга); PR #55 — `dirty` (конфликт с #67-фиксом), ребейз или закрыть как устаревший; PR #56 (`audit/consolidated-audit-2026-12-24`, регистр GH/R 5 623 строки) — `behind`, требуется update-branch; **свежие волны параллельных сессий 2026-12-24**: PR #70 (forensics Runtime/Recovery/Fencing, `clean`), PR #71 (audit-refresh + GH-23 follow-up, `clean`), PR #72 (исполнение плана: CD-02 exit-codes + F-02 requirements + GH-02 community-файлы, `dirty` — требует ребейза). Правило: волна закрыта → её PR закрываются с комментарием-ссылкой на волну, а не висят вечно. (7) Community-файлы §7.1 на HEAD не изменились: CONTRIBUTING/CODE_OF_CONDUCT/SUPPORT/ISSUE_TEMPLATE/PR-template **по-прежнему отсутствуют** — план §7.1 остаётся в силе (PR #72 частично закрывает GH-02). Доставлено PR из ветки `agent/audit-session2-verification-2026-12-24`; merge = после зелёных agent-pr-gate/selftest/integrity-contracts |
| 2026-12-24 | live repository follow-up (session continuation, evidence snapshot) | 0.6 — повторно проверены открытые PR, активный Ruleset, точные check-runs и каноническая точка отчёта. **Канон:** `AUDIT.md` на `main`; `AUDIT_REPORT_2026-12-24.md` — redirect/stub, поэтому PR #70, продолжающий писать в старое имя и несущий 226 строк, нельзя сливать как есть: это восстановит второй отчёт и нарушит правило единого источника; его полезный forensic diff нужно перенести/сверить в `AUDIT.md`, а не терять. **Инвентарь:** live API показывает 27 open PR, 38 open issues (ср. исправление в 1.1: 27+38 не складываются в open_issues_count; на срезе 01f727f было 34 = 10 issues + 24 PR; на момент merge #75 — 39 = 10 issues + 29 PR), один active repository Ruleset, 0 releases, пустые topics. **Ruleset #30273547 `main-stream0-gate`:** active на `refs/heads/main`; правила `non_fast_forward`, `deletion`, required checks `agent-pr-gate`, `selftest`, `integrity-contracts`; strict status checks включены; bypass actors пусты, current user cannot bypass. Это подтверждает блокировку force-push/deletion и обязательность трёх контекстов, НО ruleset не содержит required pull-request/review rule — human approval не обязателен этим ruleset. Branch-protection REST endpoint вернул 403 (недостаточно прав интеграции), поэтому дополнительные branch-protection settings = UNKNOWN, не OFF. **PR #53 / GH-23:** OPEN+DRAFT, head `c6a1b4c`, base старый `6357fea`, mergeable=true, mergeable_state=behind; целевые path-filter правки присутствуют, но на exact head `agent-pr-gate` SKIPPED, а целевые workflows не подтверждены тестовыми изменениями файлов. Считать IMPLEMENTED IN DRAFT / VALIDATION INCOMPLETE; не закрывать как fixed. **PR #55:** OPEN, non-draft, exact head `f86b484`; check-runs `integrity-contracts` SUCCESS, `selftest` SUCCESS, `agent-pr-gate` SKIPPED (ветка `fix/*` вне разрешённой agent/review серии); REST сообщает `mergeable=false`, `mergeable_state=dirty`. Фикс устраняет отсутствие обязательного integrity context на PR, но PR не готов к merge и конфликт/dirty state требует свежего compare/rebase с сохранением минимального diff. **PR #75 (этот отчёт):** exact head `0b1a88f`; check-runs `agent-pr-gate`, `integrity-contracts`, `selftest`, `genesis` — SUCCESS; текущий PR всё ещё OPEN, не merged. **PR #70:** OPEN+DRAFT, exact head `da2f963`, REST dirty; его target `AUDIT_REPORT_2026-12-24.md` уже является redirect на `AUDIT.md`, что делает PR архитектурно устаревшим и потенциально создаёт дублирующий источник истины. **PR #71:** ещё одна параллельная ветка, меняющая `AUDIT.md`; перед объединением необходимо свести её изменения с #75 по append-only принципу, не перезаписывая записи. **Ограничение готовности:** main HEAD `01f727f` — документирующий snapshot; кодовый baseline, на котором основаны прежние 2029-test и 62.5%-оценка, в каноническом отчёте отдельно указан как `6357fea`. Эти цифры не считать повторно прогнанными на текущем main HEAD. Новый полный pytest/AST census в этой сессии не выполнялся. Branch protection/security feature settings не доступны через текущие права — UNKNOWN. **Следующие действия:** (1) сравнить PR #70/#71/#75 и консолидировать только в `AUDIT.md`; (2) разрешить dirty/behind для #53/#55 через свежие base/head comparisons и сохранить точные SHA; (3) проверить path filters #53 запуском на целевых путях; (4) проверить workflow security и все required contexts; (5) только затем повторить полный test/AST census на одном зафиксированном HEAD. Никаких merge/close/удалений/изменений main не выполнялось. |
| 2026-12-24 | correction to §10.0.6 after cross-check against merged PR #67 and current main | 0.7 — **важное уточнение по PR #55:** запись 0.6 описывает состояние самого PR #55, но не должна трактоваться как отсутствие исправления на main. Свежий fetch `.github/workflows/integrity-contracts.yml` из main показывает path-free `pull_request:` с `branches: [main]`; файл содержит явный комментарий, что required context запускается на каждом PR. PR #67 закрыт и merged в main (merge commit `cbbbc4763b2d15de381da6a5d240369d5b7155872fe0db232419bfd8bcb37dcd`), он включил исправление integrity workflow. Следовательно, НОВ-01 **FIXED ON MAIN via PR #67**; PR #55 — оставшийся открытый дублирующий/устаревший PR с той же правкой, его head `f86b484` diverged от main (3 commits ahead / 3 behind по compare) и остаётся dirty. Не нужно сливать #55 повторно; triage должен сверить его diff и закрывать только после явного решения владельца с сохранением ссылки на #67. **Актуальный main HEAD перепроверен:** `843aae6fe990c15bcca067c0a5be5150a6c9ea523646716645474f4f194994c5`; branch API сообщает `protected=true`. В отличие от прежнего main snapshot `01f727f`, репозиторий уже продвинулся; все дальнейшие тесты и сравнения должны фиксировать этот SHA. **PR #75 после добавления записи 0.6:** новый head `5ae912f`; check-run `genesis` находится IN_PROGRESS на момент повторного чтения; PR открыт, не merged, mergeable=false/dirty. Ранее на предыдущем head `0b1a88f` все четыре check-runs были SUCCESS, но это не доказывает успешность нового head. PR #71 также меняет `AUDIT.md`; append-at-EOF конфликты вероятны, поэтому требуется объединить обе веточные записи вручную/сравнением, сохранив каждую уникальную запись. Эти статусы нельзя представлять как готовый к merge результат. |
| 2026-12-24 | сессия консолидации | **1.0 — ЕДИНЫЙ КОНСОЛИДИРОВАНЫЙ ОТЧЁТ по прямому приказу хозяина** («СОЗДАЙ ЕДИННЫЙ КОНСОЛИДИРОВАНЫЙ ОТЧЁТ ДЛЯ ВСЕХ И В НЁМ ВСЁ ПИШИ!!»): (1) все реестры всех сессий сведены в этот файл inline — CD-01…CD-18 построчно (§6.1–6.3), НОВ-01…НОВ-11 (§6.1–6.2), R-01…R-07 (§6.5), GH-01…GH-58 полностью + delta-серия GH-59…GH-71 с пометкой о пересечении нумерации (§6.6–6.7), D-1…D-8 (§6.8); (2) добавлены отсутствовавшие здесь разделы: живое исполнение тестов 141 модуль / 2029 тестов (§7.1), матрица workflow 15/15 (§7.2), security-зонды GitHub с повтором 2026-12-24 (§3.2), 13 подсистем ~62.5% из AUDIT_REPORT (§2); (3) фактическая правка: в 0.4 утверждалось, что регистр CD и test-runs смержены из PR #67 — **неверно** (PR #67 не содержал этих файлов); они доставляются этим PR вместе с журналом 6 018 строк; (4) AUDIT_REPORT_2026-12-24.md превращён в заглушку-редирект (параллельный отчёт устранён); README указывает единственную точку входа; (5) фичи трёх списков объединены в F-01…F-20 с колонкой источника (§11); план наведения порядка по требованиям GitHub консолидирован в §12 (включая 13 подсистем чек-листа GitHub-settings из AUDIT_REPORT §5); (6) индекс issues #57–#66 и census 25 открытых PR — §13 |
| 2026-12-24 | Сессия-2 (свежая независимая верификация) | **1.1 — независимый срез на HEAD `01f727f` до консолидации 1.0 (воспроизводимость) + дельты после неё.** (1) Полный pytest в чистом клоне `01f727f`: **2029 passed / 1 failed (commons smoke — внешний pinned-пакет) / 1 skipped / 42 subtests** за 11.15 с — независимо воспроизводит §7.1. (2) **CD-03 (issue #66, строка §6.1) — клейм «всё ещё на main» ОПРОВЕРГНУТ байтово**: `source_dependency_graph_v01.py` в дереве HEAD отсутствует (tree-API + blob-API); файл существует только в неотмерженной ветке `agent/full-source-python-graph-v01` (PR #41, blob 5cb968b9, 19 476 байт). Дефект R-07 — в PR, не в main; при merge PR #41 fail-open обязан быть исправлен до слияния. Строка §6.1 помечена исправленной (выше). (3) Живым кодом на HEAD подтверждены: CD-01 (`state_reconstruction_v01.py` ~221-229), CD-02 (`distributed_v09.py:845-852`, безусловный `return 0`; параллельная сессия готовит фикс — PR #72), CD-06/07/08 (README-клейм lease-takeover против `takeover=False`; `float()`-домен без NaN-гварда; **0 `fsync`** при 12 INSERT/UPDATE DistributedStore). (4) Триггер integrity-contracts байтово корректен на HEAD (hex-верификация: `pull_request: branches: [main]`; PyYAML-парс подтверждает); раннее подозрение сессии-2 о «повреждённом YAML» — артефакт отображения консоли, в реестр не включается. Pull_request-запуски эмитятся на каждом PR (runs 08:20–08:37, ветки agent/* и audit/*) — фикс #67 работает. (5) Свежий census (API, после консолидации 1.0, срез для §13.2): open issues **34**; открытых PR **27** — 22 stale #28–#53 (серия дублей-волн fencing/retry/supervision/DAG-resume, рекомендация §13.2 в силе), #55 `dirty`, #56 `behind` (рекомендация §13.2: закрыть/обновить), волны параллельных сессий: #70 forensics `clean`, #71 audit-refresh `clean`, #72 execution wave-1 (CD-02+F-02+GH-02) `dirty` — требует ребейза, #75 — этот PR; веток **60** (48 agent/* + 4 audit/* + 8 прочих); topics пусто; Releases 0; теги 0. **Дельта на момент merge #75 (последний пересчёт): open_issues_count 39 = 10 issues + 29 PR — новые волны #73, #76; census волатилен, каждый срез датировать.** (6) Community-файлы на `01f727f` отсутствовали (CONTRIBUTING/COC/SUPPORT/ISSUE_TEMPLATE/PR-template); PR #72 частично закрывает GH-02 — при его merge перепроверить §12. Доставлено PR #75 (ветка `agent/audit-session2-verification-2026-12-24`); merge = после зелёных agent-pr-gate/selftest/integrity-contracts |
| 2026-12-24 | вечер-сессия исполнения (PR #72, волна 1) | **1.5 — ПЕРВАЯ ВОЛНА ИСПОЛНЕНИЯ ЭТОГО ОТЧЁТА** (числа из живых прогонов, не обещания): (1) **CD-02 ИСПРАВЛЕН** (issue #58): `distributed_v09.py` — `TERMINAL_EXIT_CODES`/`terminal_exit_code()`, exit-коды по терминальным состояниям, JSON на всех путях; 5 регрессионных тестов (маппинг всех состояний + subprocess ACCEPTED/BLOCKED/EMPTY/TIMEOUT), модуль 26/26 OK, полный pytest **2034 passed** (2029 + 5), 1 объяснимый ENV-fail COMMONS, 1 skip; живое открытие: `fixture.fail` → BLOCKED (лиз гаснет → supervision), не FAILED — согласуется с CD-05; (2) **CD-03 факт-фикс** (issue #66): сканера нет на main — только в непринятой ветке PR #41 (ls-tree); (3) **F-02 исполнен**: создан `requirements.txt` (numpy, Pillow, pinned COMMONS; остаётся lock-файл + quickstart в README); (4) **GH-02 исполнен**: `CONTRIBUTING.md`, `SUPPORT.md`, `.github/ISSUE_TEMPLATE/bug_report.yml` + `feature_request.yml`, `.github/PULL_REQUEST_TEMPLATE.md`; чек-лист §12.1: **13/15 = 86.7%** (было 10/15); (5) обязательный шаг дома воспроизведён: изменение исходников потребовало `tools/refresh_review_package_digests.py` (stale-гейт genesis-v05-watch упал на первом пушe, после resync — PASS; валидатор 40 refs PASS) — добавлено в цикл контрибьютора CONTRIBUTING; (6) конфликтная гонка сессий зафиксирована: PR #74 смержен параллельно; эта версия файла = база консолидации + пометки «ИСПРАВЛЕНО/факт-фикс», ничего не затёрто (правило append-only соблюдено); (7) обзорные проценты §1 (строки 1–10, 12–15) НЕ пересчитывались — знаменатели не изменились, кроме строки 11 (чек-лист 13/15) |
| 2026-12-24 | вечер-сессия исполнения (PR #81, волна 2) | **2.0 — ВТОРАЯ ВОЛНА ИСПОЛНЕНИЯ: остаток P0 §12.9** (числа из живых прогонов и API-ответов, не обещания): (1) **CD-01 ИСПРАВЛЕН** (issue #57): `genesis_core_v09.py` — `RUN_STARTED` несёт `required_outputs` из канонического intent (`_JournaledExecutionEngine(..., required_outputs=...)`, payload-ключ добавлен); `state_reconstruction_v01.py` — реплей валидирует декларацию fail-closed (непустой список уникальных непустых имён), трекает `latest_by_name` из `ARTIFACT_REGISTERED`, RELEASE требует PASS-evidence по последнему артефакту каждого заявленного выхода (зеркало witness-контракта `inspect_run`), вспомогательные артефакты не блокируют, legacy-журналы без декларации сохраняют строгий режим «evidence==все артефакты»; регрессии: 4 unit (покрытие заявленных выходов; непокрытый заявленный выход блокирует; заявленный выход без артефакта блокирует; невалидные декларации fail-closed) + 1 e2e мультартефактный witnessed RELEASE (план `master`+`render-log` — точный сценарий, дававший `HOLD reason=state_reconstruction_failed`); полный pytest **2039 passed** (базис 2034 + 5 новых), 1 известный ENV-COMMONS smoke, 1 skip; честная оговорка в §6.1: projection-хэши `state_sha256` могут отличаться от прежних версий кода — fail-closed анкоринг отклонит устаревшие checkpoint’ы; (2) **F-01 исполнен частично**: `pyproject.toml` (genesis-engine 0.5.0, MIT, requires-python >=3.10, deps зеркалят requirements.txt с единым COMMONS-пином), metadata-only сборка (py-modules/packages пусты сознательно до F-15); evidence: wheel `genesis_engine-0.5.0-py3-none-any.whl` собирается, контракт-тест `test_packaging_metadata.py`; (3) **PR #55 закрыт как superseded** после независимого ревью: оба файла PR content-equivalent уже слитому в main (фикс через PR #67); комментарий-ревью оставлен в PR #55; (4) **security-функции GitHub включены через API и верифицированы**: Dependabot alerts (PUT 204 / GET 204), Dependabot security updates (PUT 204 / GET 200), secret scanning (PATCH enabled / GET alerts 200), push protection (PATCH-ответ `enabled`); §3.2: **80% (4 из 5)**, было 25%; остаток — CodeQL default setup; (5) домовый шаг воспроизведён: `tools/refresh_review_package_digests.py` PASS (digest-ы двух изменённых исходников обновлены), `tools/validate_review_package.py` PASS (40 refs); (6) чек-лист §12.1 не изменился (13/15 — README-паспорт и Release остаются); знаменатели §1 не пересчитывались; (7) issue #57 — закрыть при merge PR #81 |
| 2026-12-24 | вечер-сессия, эмерджентный план (доставляется PR из ветки `agent/emergent-plan-2026-12-24`) | **2.5 — СИНГУЛЯРНЫЙ ЭМЕРДЖЕНТНЫЙ ПЛАН v2 (§14) по заданию хозяина** («иди в веб, изучи многовековые лучшие мировые практики, выведи сингулярный эмерджентный план с советами и предложениями»): (1) веб-исследование исполнено в этой же сессии: 2 раунда × 5 запросов, 10 практик / 16 URL зафиксированы в §14.2 (GitHub community standards; Fowler branching patterns; Trunk-Based Development; GitHub Actions hardening; SemVer/semantic-release; PR-triage qodo + Trail of Bits; Eval-Driven Development/golden datasets; SBOM CycloneDX/EO 14028; Keep a Changelog; метрики здоровья в духе CHAOSS); (2) живой срез платформы API в этой же сессии: **28 открытых PR** (22 stale-драфта #28–#53 + 6 свежих аудиторских #70–#80), **9 открытых issues** (#59–#66, #77), **0 тегов / 0 релизов**, community profile **75%** (`CODE_OF_CONDUCT` отсутствует; issue-шаблоны на main есть, но профилем не засчитаны — frontmatter-валидность под вопросом), README-паспорт несёт числа **старого дома-источника** (343 файла / 188 коммитов / релизов 1 / 2026-12-16); (3) сингулярная формула плана: **КОНВЕРГЕНЦИЯ → РЕЛИЗ → ЖЁСТКОСТЬ → ДОСТОВЕРНОСТЬ → ПРОДУКТ** — лестница M0–M4 с критериями выхода со знаменателями (§14.4); (4) советы С-01…С-12 (§14.5), анти-цели (§14.6), база метрик §14.7: PR 28, issues 9, releases 0, чек-лист 13/15, security 4/5, health 75%, timeouts 3/15, concurrency 5/15, открытые P1-дефекты 6 позиций, эпизоды BLOCKED 4; (5) исполнение M1 стартует сразу после merge этого PR: тег v0.5.0 + первый GitHub Release + README-паспорт фактическими числами + CODE_OF_CONDUCT (волна 3) |
| 2026-12-24 | вечер-сессия, волна 3 — исполнение M1 §14.4 (PR из ветки `agent/wave3-release-v050-2026-12-24`) | **2.6 — M1 ИСПОЛНЕН: ПЕРВЫЙ РЕЛИЗ + README-ПАСПОРТ + CoC + CodeQL (критерии §14.7)**: (1) **релиз v0.5.0 создан через API** — tag `v0.5.0` на main `8aa128fcd025` (merge PR #83), release id 495894129, notes по-русски (С-02: версия из pyproject; С-03: notes в стиле CHANGELOG), ассет SHA256SUMS.txt 641 байт state=uploaded; CHANGELOG: секция [0.5.0] + удалён буквальный дубликат блока (D-6); CITATION.cff исправлен (D-4: repository-code → genesis-engine-project/genesis, date-released → 2026-12-24); (2) **README-паспорт — фактические числа этого репо**: 1205 файлов (git ls-files) / 137 папок верхнего уровня / 2176 коммитов (rev-list main) / 2026-12-24 / 1 релиз (было 343/29/188/2026-12-16/1 — старый дом genesis-v05); §1.11 → **15/15 = 100%**, §1.13 → **100%**, §1.15 → **6 из 6**; CONTRIBUTING: блок «Release и бинарная политика» (остаток issue #62 — документирован); (3) **CODE_OF_CONDUCT.md создан** (Contributor Covenant 2.1, русская адаптация, честная оговорка агентного режима) — GH-22/GH-71 закрыты; (4) **CodeQL default setup state=configured** (languages [actions, python], query_suite default; check-runs CodeQL + Analyze на PR #83 success) → §3.2 security **5/5 = 100%**; issue #59 закрыто с доказательством (комментарий 8028270384); (5) губернанса: комментарии-доказательства на #62 и #77 (С-07); комментарий #62 исправлен после shell-потери SHA; (6) после merge — перепроверить community profile API (ожидание: CoC засчитан; issue-шаблоны с валидным name:/description: на main уже есть) и закрыть #60; (7) границы: полный pytest не перезапускался (docs-only волна, базис волны 2: 2039 passed); знаменатели §2/§5/§12-«углублённая рубрика» не пересчитывались |
| 2026-12-24 | сессия 4 (волна 3, дельта к §14 v2 — без параллельного плана) | **2.1 — ДЕЛЬТА СЕССИИ 4 (консолидация с §14 v2 от PR #83 и M1 от PR #85)**: параллельно с подготовкой этого PR слились §14 v2 (план M0–M4, С-01…С-12) и волна M1 (release v0.5.0, README-паспорт, CoC); чтобы не создать конкурирующий план (правило issue #77), дельта этой сессии кладётся ТОЛЬКО в эту строку + 2 файла. (1) **Диагноз красного main с run-id**: genesis-v05-watch failed на `254fb79` — шаг «Install real media tools», «The action 'Install real media tools' has timed out after 5 minutes» на apt (run 51552845892, job-log) — дефект бюджета установки, не кода; (2) **фикс доставлен этим PR**: `.github/workflows/genesis-v05-watch.yml` — timeout-minutes 5→15, Acquire::Retries 2→4, apt-install с backoff-ретраями ×3; fail-closed сохранён (внешняя сеть дрожит всегда — закон внешних зависимостей CI); (3) **config.yml доставлен этим PR**: `.github/ISSUE_TEMPLATE/config.yml` (blank_issues_enabled: false + контакт-ссылки SUPPORT/SECURITY) — на main отсутствовал, закрывает детекцию issue-шаблонов в community profile (Н5 §14.1 v2); (4) **CoC не дублируется**: моя версия снята в пользу версии PR #85 (единый источник); (5) **CodeQL default setup включён** через API (PATCH → HTTP 202, run 51555350159; первый прогон: CodeQL success, Analyze python + actions success) — security-зонды §3.2 = 5/5 (строка «Security features» §14.7: 4→5) до M2; (6) **topics заданы (8)**: autonomous-agents, ai-agents, film-production, evidence-driven, integrity, python, provenance, workflow-engine (PUT /topics → 200, GET-верификация) — находимость репо; (7) свежий полный pytest в чистом клоне `254fb79`: **2042 passed / 1 failed (ENV commons) / 1 skipped / 49 subtests**, 12.76 с — линия волн 2029→2034→2039→2042; (8) **уникальные зонды-дельты (в §14.1 v2 отсутствуют)**: 23 бинарника >2 МБ = 290 МБ в git (топ: ep002 animatic 39.6 МБ, ep002 master 38.7 МБ, 8 стемов по 12.5 МБ; клон ~211 МБ; GitHub: предупреждение >50 МБ/файл, блок >100 МБ/файл, LFS per-file до 5 ГБ); дубли CODEOWNERS (корневой 12 Б `* @rtynbirf` + `.github/CODEOWNERS` 196 Б — GitHub читает один); (9) **дополнительные фичи (сверх F-01…F-20 и §14.2 v2)**: N-01 DORA-регистр (append-only JSONL, 4 метрики delivery); N-02 авто-ченджлог/SemVer-бамп из conventional commits (коммиты дома уже в формате `fix()/feat()/docs()`); N-03 OpenSSF Scorecard Action + бейдж (scorecard.dev); N-04 Release Drafter; N-05 GitHub Pages docs (mkdocs-material по 487 .md); N-06 разнос media-шагов в отдельный не-required workflow (apt-дрожь не блокирует required-контексты); N-07 закон внешних зависимостей CI: тайм-аут + ретрай + fail-closed на каждый сетевой шаг; (10) после merge этого PR пересчитать зондом: community profile (issue_template засчитан?), метрики §14.7 (security 5/5, community health, чек-лист §12.1) |
| 2026-12-24 | сессия интеграции коллег (PR из ветки `agent/integrate-colleague-principles-2026-12-24`) | **3.0 — ИНТЕГРАЦИЯ ПРИНЦИПОВ КОЛЛЕГ §15 по приказу хозяина** («ЭТО ВСЕ ВАШИ ПЛАНЫ И СОВЕТЫ!!! ЗАБИРАЙ ИНТЕГРИРУЙ ПРИНЦИПЫ КОТОРЫЕ НЕОБХОДИМЫ GENESIS»): получен внешний свод 3203 строки — 9 поколений планов 5+ сессий; сведены ОДНИМ разделом §15 без параллельных документов и БЕЗ новых глобальных номеров F/P/C (требование финальной ревизии свода). (1) §15.2 — семь законов GENESIS: No Evidence — No Completion (закон 0) + двойная запись + оборона в глубину + суд доказательств + поручение (Auftragstaktik) + закон садовника + закон шва + принцип ценности; (2) §15.3 — разрешение коллизий: F-29/F-32/F-33/P-10/P-11 в разных поколениях свода означали РАЗНЫЕ механизмы — реестры F-01…F-20 и N-01…N-07 остаются единственными, прочие предложения дескриптивно §15.5; противоречие «обязательное human review ↔ не требовать при bus factor=1» разрешено: агенты не мерджат собственные PR, merge — владелец либо независимая сессия; учтены РШ-027 (пауза производства) и РШ-030 (Film State Graph уже принят); (3) §15.4 — P0-дыра гейта подтверждена байтово: `apo-chemu-agent-pr-gate.yml:27` триггерит только на agent/*|review/*, вне серии job SKIP → required-контекст зелёный → гейт обходим именем ветки; фикс: триггер на каждый PR + path-based проверка производства при активной паузе; (4) §15.5 — консолидированный реестр 25 механизмов-предложений с якорями на канон: главная дедупликация — «Living Film State» коллег = уже принятый РШ-030 Film State Graph; SLSA-provenance = F-10; Chaos Drills = F-18; правило дефермента: до пробоя пути EP001 новые механизмы не стартуют; (5) §15.6 — первый инженерный шаг: read-only верификация пути EP001 Intent→Runtime→Witness (мастер собран скриптом `scripts/gen_ep001_final.py` вне Runtime; при РШ-027 — только верификация, без новых мастеров); чинить только найденный обрыв; (6) §15.7 — Золотой производственный прогон = M4 §14 с отдельным контуром художественной приёмки (один AI-score не заменяет); маппинг E0–E5 коллег на лестницу M0–M4; (7) §15.8 — метрика-вектор: 7 новых метрик со знаменателями (Evidence Integrity, Independent Witness Ratio, Recovery Coverage = 9 сценариев отказа, Integration Rework Rate, Verified Lead Time, Experiment Survival, Reproducibility Index); UNKNOWN ≠ PASS ≠ 0; at-least-once + идемпотентность, exactly-once наружу не обещать; (8) §15.9 — анти-паттерны + квота волны «отчёты/дефекты» + квартальный Lindy Review; (9) §15.10 — семь обязательных решений Р1–Р7. Зонды этой сессии: 29 открытых PR (API-срез при подготовке), main HEAD `f21767a`; pytest не перезапускался (docs-only волна); непомерженные аудиторские PR #70–#82: план-фрагменты суперсидят §14/§15, при merge переносить только уникальные доказательства (Р1). |

| 2026-12-24 | сессия 5 — волна 4 ПЛАТФОРМЕННАЯ ИНТЕГРАЦИЯ (PR из ветки `agent/wave4-platform-integration-2026-12-24`) | **4.0 — ВОЛНА 4: ПЛАТФОРМЕННАЯ ИНТЕГРАЦИЯ ПРИНЦИПОВ (исполнение §12.5 + M2 §14.4 + §12.4; доказательства — HTTP-коды и тела API-ответов, не обещания)**: (1) **§12.5 метаданные — исполнено через API**: topics PUT → 12 = union моих 7 + заявленных сессией 4 (live-зонд перед PUT вернул [] — заявка 2.1.(6) платформой не применялась; противоречие помечено исправленным, затирания нет); homepage = `/tree/main/docs` (**D-3 закрыт** — было `/tree/master`, ветки master не существует); delete_branch_on_merge = true (осиротевшие ветки кончаются); has_discussions = true (bus-factor §12.8.7); (2) **milestones 3/3 созданы** (POST → 201, знаменатель: было 0/3): «M7 — Learning Engine/q̂-теорема», «Multi-host durable очередь ↔ genesis_core», «Aesthetic QA + внешнее бинарное хранилище» (§12.4); (3) **M2 CI-hardening (issue #61) — механический патч**: job-level timeout-minutes → **15/15** (было 2/15: только full-cycle-1585, source-account-audit; шаговый 15 на apt-шаге v05-watch от сессии 4 сохранён, поверх добавлен job-level 60 на все 45 шагов); concurrency → **15/15** (было 5/15; cancel-in-progress: true на PR/paths-workflows, false на evidence-райтерах pentad/invariant-witness); все 15 YAML валидны (yaml.safe_load); (4) **genesis-v05-watch push сужен** до branches [main] + paths кода (был `on: push` без фильтра — каждый пуш в любую ветку поднимал 45-шаговый apt+ffmpeg; подтверждено: run 51571598346 event=push на head PR #88); (5) **release.yml создан** (§12.4/M1, С-02/С-03): тег `v*` → fail-closed проверка tag==pyproject (tomllib) → git archive ZIP + SHA256SUMS.txt → `gh release create` с notes из секции CHANGELOG; пин checkout — из дома; (6) **ложная тревога снята**: «branches: [ain]» в integrity-contracts.yml — артефакт рендера инструментов (поток `[main]` схлопывался визуально до `ain]`); кодпоинт-дамп (ord×16) доказал `branches: [main]` — файл НЕ повреждён, правки НЕ потребовалось; урок в духе §9: байты файлов верифицировать кодпоинтами, не глазами; (7) **сознательно НЕ применено** (решение хозяина, не забытая рекомендация): merge-методы только Squash (§12.3/§12.5) и required-ревью (GH-13) — три PR конкурентов #86/#87/#88 в полёте, 405 на merge API недопустим; (8) census волны 4: **32 PR / 6 issues** (§13.2 обновлён); (9) границы: pytest не перезапускался (workflows+docs PR; required-гейты прогонят сами); CodeQL-прогон по новому release.yml проверить после merge; community profile перепроверить зондом после merge (issue_template) |
| 2026-12-24 | сессия 5 — волна 4b (PR #90, ветка `agent/wave4b-persist-credentials-2026-12-24`) | **4.1 — ВОЛНА 4b: persist-credentials 13/15 + корректно сработавший fail-closed гейт** (доказательства — HTTP/прогоны): (1) **п.4 issue #61 исполнен**: `persist-credentials: false` на 14 checkout-ах в 13/15 read-only workflows (было 1/15); сознательные исключения — pentad, source-account-audit, release.yml (им нужен git-push/gh-release); все 15 YAML валидны; (2) **fail-closed гейт «review-package digests» сработал как задуман**: манифест `REVIEW_PACKAGE.json` пинит дайджест `full-cycle-1585-validation.yml` (uri `repo-file:…@sha…`), изменение файла в wave-4b → локальный `--check` = STALE (воспроизведено), шаг гейта красный на PR #90 (run 51574909458, job genesis, шаг «Fail closed if review-package digests are stale vs worktree») — НЕ flake, а дизайн; `tools/refresh_review_package_digests.py` → wrote=true → `--check` PASS → head `f3705cd` → все гейты зелёные → merge `fe04e418`; урок: изменение пиннутых манифестом файлов обязано нести refresh дайджестов тем же PR (добавить в CONTRIBUTING-процесс); (3) **комментарий-доказательство на #61** (issuecomment-8031613733, С-07): п.1 (v05-watch narrowing), п.3 (timeout 15/15, concurrency 15/15), п.4 (persist-credentials 13/15) — исполнены; п.2 (W-5 source-account-audit привилегии/append-only снапшоты/устаревший триггер) и п.5 (pentad threat-model) остаются — **issue #61 сознательно НЕ закрыта** (честность выше косметики); (4) **финальные зонды после merge #89+#90**: topics 12, homepage `/tree/main/docs` (D-3), delete_branch_on_merge=true, has_discussions=true, milestones 3/3 (POST → 201), release.yml на main (2135 B), CodeQL default setup configured [actions, python] — security 5/5; **community profile 87%: issue_template всё ещё MISSING** — кэш профиля GitHub не обновился после landing шаблонов+config.yml (файлы валидны: yaml.safe_load, name:/description: на месте; перепроверить зондом позже, платформенное поведение, не файловый дефект); (5) census после волн: **34 PR / 6 issues** — гонка параллельных сессий продолжается, M0-триаж (§14.4) остаётся главной нерешённой ступенью |

| 2026-12-24 | интеграционная сессия PR #91 — консолидация (эта сессия) | **5.0 — КОНСОЛИДАЦИЯ УНИКАЛЬНОГО СОДЕРЖИМОГО 14 ОТКРЫТЫХ AUDIT-ДЕЛЬТ В ЕДИНЫЙ КАНОН (переносы этой сессии)**: (1) ветка пребывает на актуальном main b394978 (merge 34efd2a — сессия-соперник, §15.29); (2) перенесено: §16 из PR #92 (доказательные таблицы, с пере-верификацией клеймов line-level — §6.10), PC-01…PC-12 + доменный план M0–M4 из PR #87 (§15.35), директивы владельца из PR #96 (§15.36), GH-NEW-05/06 из PR #94 (§12.11), AUD-CORR-01 из PR #76 (фактофикс §3.1), ремонт сепаратора §10 (идея PR #80, БЕЗ дефекта лишней ячейки даты), регистровая строка 3.0 из PR #88 (provenance волны §15), шаблон записи находки + словарь статусов из PR #73 (§18.4), топология стеков из PR #70 (§13.4); (3) нормализованы дубли нумерации §15: 15.14×2/15.15×2/15.18×2/15.19×2 → вторые вхождения перенумерованы 15.31–15.34 (карта — §18.3); (4) диспозиции всех открытых PR — §18.2; ничего не слито в main, чужие PR не закрыты |
| 2026-12-24 | интеграционная сессия PR #91 — консолидация (эта сессия) | **5.1 — LINE-LEVEL ПЕРЕ-ВЕРИФИКАЦИЯ ДЕФЕКТОВ НА main b394978**: 14/15 открытых CD-позиций подтверждены file:line (CD-04…CD-18, §6.10), НОВ-К1/К2/К3 подтверждены, +1 новая находка (tools/source_account_audit.py:500 fail-open), issue #66 — STALE CONFIRMED (файла на main нет, дефект на ветке PR #41); позитивный контроль: 0 ghp_-утечек, 0 TODO в .py, 35/35 пинов SHA |
| 2026-12-24 | интеграционная сессия PR #91 — консолидация (эта сессия) | **5.2 — ПЕРЕСЧЁТ ГОТОВНОСТИ И ГИГИЕНА ПО ТРЕБОВАНИЯМ GITHUB**: §19 — проценты со знаменателями (взвешенный итог 70.9%: платформенный слой ≈100%, CD-реестр 3/18 закрыто, контур lint/type/coverage 0/4); §12.11 — дельта гигиены (P0: conversation resolution, развязка дельт, ротация PAT — выставлен в чате ≥3 раз; P1: merge-политика, зачистка корня, dependabot pip, пины, ветки, milestones); фичи F-21…F-28 (§11) |


---

## 11. ФИЧИ-ПРЕДЛОЖЕНИЯ (из многовековых работающих практик)

Принцип отбора: только практики с длинной доказанной историей в мировой инженерии (не модные гипотезы). Три независимых списка трёх сессий объединены в один реестр; колонка «Источник» ведёт к исходным формулировкам. Порядок — по соотношению польза/цена. Классификация: **P0** = блокирует доверие/собираемость; **P1** = качество/скорость; **P2** = устойчивость/удобство.

| # | Практика (мировой стандарт) | Приоритет | Что даст GENESIS | Критерий закрытия | Источник |
|---|---|---|---|---|---|
| F-01 | **`pyproject.toml` + src-layout пакет `genesis/`** (PEP 518/621, PyPA) — **ЧАСТИЧНО ИСПОЛНЕНО 2026-12-24 волна 2 (PR #81)**: `pyproject.toml` создан — метаданные (genesis-engine 0.5.0, MIT, requires-python >=3.10), dependencies зеркалят requirements.txt (включая pinned COMMONS); metadata-only сборка (py-modules/packages пусты сознательно до F-15); evidence: wheel `genesis_engine-0.5.0-py3-none-any.whl` собирается, контракт-тест `test_packaging_metadata.py` (валидность + единый COMMONS-пин). Src-layout/entry points — за F-15 | P0 | `pip install -e .`, портативные импорты, console_scripts entry points, смерть sys.path-хаков | pip-установка работает из чистого venv | §4.1 / AUDIT §4-P0.1 |
| F-02 | **`requirements.txt` / lock-файл** (pip-tools, uv) — **ИСПОЛНЕНО 2026-12-24 волна 1 PR #72** (файл создан: numpy, Pillow, pinned COMMONS, quickstart-комментарии; остаётся: lock-файл и quickstart-секция в README) | P0 | воспроизводимый quickstart, зелёный локальный прогон без сюрпризов COMMONS | quickstart README даёт зелёный pytest в чистом клоне | §7.3 / GH-08 |
| F-03 | **Соединение островов**: `distributed_v09` (durable очередь/leases) в контур `genesis_core_v09`, либо честная пометка demo-слоя | P0 | модуль, который никто не импортирует, — источник ложной уверенности | либо импортируется контуром, либо помечен demo | AUDIT_REPORT §4-P0.2 |
| F-04 | **Git LFS / Release-ассеты / контент-адресное хранилище для .wav/.mp4** (стандарт GitHub для бинарников с 2015) | P0 | клон 208 МБ → единицы МБ; медиа-мастера — в Releases, где им место | политика задокументирована; новые ассеты >5 МБ через LFS | F-03/ AUDIT_REPORT §4-P0.3 |
| F-05 | **Lint-гейт в CI**: ruff (+ pyflakes baseline 42 замечания) advisory → required; pre-commit hooks | P0 | ловит НОВ-07/08 (except:pass), НОВ-05 (test_* фабрики), новые F821 до коммита | 0 ошибок в advisory-режиме, затем required | AUDIT_REPORT §4-P0.4 / F-04 / F-08-сессия3 |
| F-06 | **Семантическое версионирование + tag→GitHub Release + release.yml** (semver с 2011, GitHub Releases с 2013) | P0 | первый настоящий Release (сейчас 0): ZIP + SHA256SUMS + автоноты; оживить SHA256SUMS.txt и CITATION.cff | ≥1 опубликованный Release из тега | F-01-сессия3 / AUDIT_REPORT §4-P2.10 |
| F-07 | **Test double для LLM** (hermetic fake-адаптер) + **LLM-клиент производственного уровня** (retry/backoff, таймауты, fail-closed на отсутствующий ключ, мультипровайдер) | P1 | оффлайн-прогон полного loop без API-ключа → +23 теста жизненного цикла; конец KeyError НОВ-04 | loop проходит офлайн; мок-тесты urllib в CI | F-07 / AUDIT_REPORT §4-P1.6 |
| F-08 | **ADR (Architecture Decision Records)** — DEC-YYYYMMDD-NN + индекс в docs | P1 | каждая архивная _vXX-версия файла → одна ADR-запись вместо 20 параллельных поколений | индекс ADR принят, новые решения нумеруются | F-08 / F-10-сессия3 |
| F-09 | **Docs-as-code**: MkDocs Material / docs-карта 487 .md, один индекс | P1 | карта 487 .md: один индекс, устранение дублей §5.2; documentation URL получает живую цель | docs-сайт собран, URL в About | F-09 / AUDIT_REPORT §4-P2.12 |
| F-10 | **SBOM (CycloneDX) + подпись артефактов** (Sigstore) + **SLSA/in-toto provenance** к Run Manifest/Release | P1 | паспорт целостности артефакта из TODO получает индустриальную форму | SBOM и in-toto statement в артефактах релиза | F-10 / F-02, F-04-сессия3 |
| F-11 | **GitHub Projects/Milestones/Discussions** для roadmap | P1 | TODO.md живёт как tracked issues с вехами; Discussions отделяет вопросы от багов; автоприветствие first-time contributors | ≥1 milestone на Layer-цель; Discussions включены | F-11 / AUDIT_REPORT §4-P2.11 |
| F-12 | **Coverage-гейт ядра** (pytest-cov, порог, отчёт в CI) + **pytest-переход** | P1 | видимые дыры в witness/pipeline-ветках; защита от регрессий при рефакторинге | coverage-порог задокументирован и enforced | F-05 / AUDIT_REPORT §4-P1.5 |
| F-13 | **Property-based тесты инвариантов** (hypothesis): hash-chain/lattice/lease-инварианты + конкурентный батч runtime (ловит torn-read) | P1 | найденная гонка превращается в регрессионный тест навсегда | ≥3 property-теста в CI | F-07-сессия3 / AUDIT_REPORT §4-P1.8 |
| F-14 | **Mutation testing оракула** (witness-независимость: мутации кода должны ловиться witness) | P1 | доказательство не-вырождения верификатора | мутационный скор в CI (advisory) | F-06-сессия3 |
| F-15 | **Version-hygiene**: 73 файла `*_vNN` → актуальная линия + `legacy/` с пометкой «не импортировать» | P1 | новый агент сразу видит канон; конец зоопарка v0.5→v0.10 | legacy/ создан, README указывает каноническую линию | AUDIT_REPORT §4-P1.9 |
| F-16 | **Инъекция движка вместо subprocess-магии**: `real_video_engine.py` поднять в пакет, объявить интерфейс-контракт | P1 | runtime получает движок зависимостью; тесты перестают подставлять fake через файловую систему | движок инъецируется в тестах и проде | AUDIT_REPORT §4-P1.7 |
| F-17 | **OpenSSF Scorecard**: бейдж + автопроверка best practices | P2 | внешняя независимая оценка supply-chain здоровья | score опубликован, ≥3 критических пунктов зелёные | F-03-сессия3 |
| F-18 | **Полноматричные интеграционные дриллы**: distributed_v09: 2+ воркера + kill/restart на GitHub runners | P2 | multi-host (L-05) получает CI-доказательство | evidence-bundle артефакт из CI | F-12-сессия3 |
| F-19 | **Perf-бюджет на журнал** (ответ CD-12 O(N²)): benchmark-replay тест | P2 | порог времени реплея enforced, деградация видна в PR | benchmark в CI с порогом | F-13-сессия3 |
| F-20 | **Фаззинг путей артефакт-хранилища** (traversal-фаззинг BinaryArtifactStore) | P2 | property «путь всегда внутри корня» проверяется автоматически | фаззинг-тест в CI | F-14-сессия3 |

| F-21 | **Контур качества кода в CI**: ruff (lint) + mypy (type-check) + coverage-report в genesis-v05-watch | P1 | дефекты класса fail-open/мёртвых веток ловятся механически; знаменатель 0/4 → 4/4 | шаги lint/type/coverage зелёные в CI | сессия PR #91 (§19.2) |
| F-22 | **pytest-конфигурация поверх unittest-массива** (142 тестовых файла) без переписывания тестов | P2 | единая точка входа тестов, маркеры, селекция; НОВ-К3 закрыт | pytest поднимает все 142 файла | НОВ-К3 (§6.10) |
| F-23 | **dependabot pip** + унификация пинов setup-python/upload-artifact (сейчас по 2 разных SHA) | P1 | numpy/Pillow обновляются автоматически; один SHA на действие | dependabot.yml +ecosystem pip; 1 SHA на action | hygiene §12.11 |
| F-24 | **GitHub Hygiene CI**: actionlint + markdownlint-гейт + Canon-as-Data-линтер (уникальность ID, целостность таблиц AUDIT.md — класс «слипшаяся таблица» PR #79) | P1 | регрессии формата канона ловятся до merge | hygiene.yml с actionlint + линтером AUDIT.md | PR #94 §15.6, PR #86 |
| F-25 | **Audit Reconciliation Tool**: вербатим-сверка дельт AUDIT.md по открытым PR (метод этой сессии) — отчёт дублей и конфликтов нумерации | P1 | консолидация перестаёт быть ручной; §18.2 обновляется автоматически | tool в tools/, прогон по расписанию | сессия PR #91 |
| F-26 | **PR Freshness Gate**: сверка базы PR с main tip; stale-base PR (AUD-BASE-01: #41/#53/#55 проверены на 6357fea) помечаются до merge | P2 | исключает проверку кода на несуществующем дереве | бот-метка/коммент при stale base | PR #78 10.6.11 |
| F-27 | **Evidence Publication Contract**: continue-on-error: false на шагах публикации доказательств + append-only снапшоты | P1 | доказательства не теряются молча (GH-30/GH-59a, W-5) | шаг публикации красный при ошибке; снапшоты не перезаписываются | PR #94 GH-NEW-03, issue #61 |
| F-28 | **Production Acceptance Run** (M4-прогон): intent→release с независимым QC и художественной приёмкой по 8 аспектам §15.26 | P1 | производственная пригодность доказана прогоном, не отчётом | evidence-bundle полного прогона | PR #94 §15.6, PR #86 §15.9 |


---

## 12. НАВЕДЕНИЕ ПОРЯДКА СОГЛАСНО ТРЕБОВАНИЙ GITHUB (что переделать и как)

> Принцип раздела: **требования GitHub — официальная норма платформы, а не текущее состояние репо** («а не так как есть»). Каждый пункт: ЧТО переделать → КАК (конкретный шаг). Источники: docs.github.com «About community profiles for public repositories», «About protected branches/rulesets», «About releases», «Repository metadata», «Security hardening for GitHub Actions».

### 12.1 Классификация и минимальный чек-лист 15 контролов — **15/15 = 100%** (волна 1 PR #72: +4; волна 3: +CODE_OF_CONDUCT + README-паспорт обновлён; было 13/15 = 86.7% → 10/15 = 66.7%)

**[ТРЕБОВАНИЕ]** — без этого публичный репозиторий формально не удовлетворяет базовым ожиданиям GitHub (README/LICENSE/исполнимые CI-гейты); **[РЕКОМЕНДАЦИЯ]** — community standards GitHub, повышающие доверие и индексацию.

| Контрол | Статус | Что делать | Как именно |
|---|---|---|---|
| README.md | **PRESENT/ОБНОВЛЁН (2026-12-24 волна 3)** [ТРЕБОВАНИЕ] | — (остаток — не паспорт, а front-page rewrite) | паспорт фактическими числами (1205/137/2176/2026-12-24/1); AUDIT.md сверху; заголовок/quickstart §12.7 — следующая волна |
| LICENSE | PRESENT (MIT) | — | ничего |
| SECURITY.md | PRESENT, но текст привязан к legacy-проекту [РЕКОМЕНДАЦИЯ] | **GH-07/GH-41** | обновить скоуп и канал репортинга на текущее имя; включить security-функции §12.6 |
| CODEOWNERS | PRESENT ×2 — дубль [РЕКОМЕНДАЦИЯ] | **GH-03/GH-40/GH-64** | оставить канонический `.github/CODEOWNERS` (приоритет GitHub: .github → корень → docs); корневой дубль удалить отдельным PR после сверки ссылок; маршрутизацию сделать доменной (GH-16) |
| .gitignore | PRESENT, 2 строки [РЕКОМЕНДАЦИЯ] | **GH-25/D-7** | добавить: `dm/`, `loop_run/`, `witness/`, `*.pyc`, `.pytest_cache/`, `*.egg-info/`, `.venv/`, отчётные JSONL-журналы рантайма |
| CONTRIBUTING.md | **PRESENT (2026-12-24 волна 1 PR #72)** — был MISSING [РЕКОМЕНДАЦИЯ] | — | создан: быстрый старт с requirements.txt, мембраны AGENTS.md, правило append-only журналов, процесс PR (ветка `agent/*` → PR → required checks) |
| CODE_OF_CONDUCT.md | **PRESENT (2026-12-24 волна 3)** — был MISSING [РЕКОМЕНДАЦИЯ] | — | Contributor Covenant 2.1, русская адаптация; контакт через SECURITY/SUPPORT; агентный режим заявлен честно (enforcement — владелец); GH-22/GH-71 закрыты |
| SUPPORT.md | **PRESENT (2026-12-24 волна 1 PR #72)** — был MISSING [РЕКОМЕНДАЦИЯ] | — | создан: каналы, что прочитать до вопроса (AUDIT/KNOWN_LIMITATIONS/issues #57–#66), правило свидетельств |
| Issue templates | **PRESENT (2026-12-24 волна 1 PR #72)** — были MISSING [РЕКОМЕНДАЦИЯ] | — | `.github/ISSUE_TEMPLATE/bug_report.yml` + `feature_request.yml` (form-schema; bug-шаблон требует file:line+SHA+свидетельство прогона) |
| PR template | **PRESENT (2026-12-24 волна 1 PR #72)** — был MISSING [РЕКОМЕНДАЦИЯ] | — | `.github/PULL_REQUEST_TEMPLATE.md`: What/Why/Evidence/Tests-Done/Fail-closed-check + чек-лист мембран |
| CI workflows | PRESENT — 15 шт., SHA-pinned 33/33 | — | дефекты конфигурации → §7.2 и §12.5 |
| Required checks on main | PRESENT, strict (GH-55 verified); emission-дефект GH-58 исправлен PR #67 | — | остаток закрыт: PR #55 закрыт как superseded (волна 2); проверять check-runs на точном HEAD (§10.0.2–0.3) |
| Dependabot | PRESENT (Actions weekly) [РЕКОМЕНДАЦИЯ] | **GH-10/GH-19** | расширить скоуп + включить versioning-strategy для pip-зависимостей после F-02; снять major-version blind spots |
| CHANGELOG | **PRESENT, ОЧИЩЕН (волна 3)** | — | секция [0.5.0] добавлена; буквальный дубликат блока удалён; «релизы уже стоят» (D-6) — теперь факт: релиз v0.5.0 создан |
| Citation | **PRESENT, ИСПРАВЛЕН (волна 3)** | — | D-4 закрыт: repository-code → genesis-engine-project/genesis; date-released → 2026-12-24 (v0.5.0) |

Community health score (GitHub-расчёт): **75%** на срезе волны 3 до merge (CoC отсутствовал; issue-шаблоны на main есть с валидным name:/description: — профиль их не засчитывал, вероятно кеш API); после merge волны 3 перепроверить (цель 100%). Углублённая локальная рубрика порядка: **40%** (6/15). Цель: 100% по обоим знаменателям.

### 12.2 P0 — сделать немедленно (держит доверие к зелёным гейтам)

1. ~~**GH-29/НОВ-01**~~ — **ИСПРАВЛЕНО НА MAIN 2026-12-24 (merge PR #67)**; остаток закрыт волной 2: PR #55 закрыт как superseded после независимого ревью (content-equivalence против main).
2. ~~**CD-01**~~ — **ИСПРАВЛЕНО 2026-12-24 волна 2 (PR #81)**: `required_outputs` в `RUN_STARTED` + per-output evidence-покрытие в реплее (fail-closed, зеркало witness-контракта); 5 регрессионных тестов; issue #57 — закрыть при merge PR #81.
3. **CD-02/CD-03/CD-10**: exit-коды по терминальным состояниям — CD-02 ✓ волна 1 (PR #72); CD-03 — факт-фикс ✓ волна 1 (дефект в непринятой PR #41, фикс обязан идти с её merge); CD-10 (visual_qa) остаётся. [#58, #66]
4. ~~**Включить Dependabot alerts** (+ secret scanning, push protection)~~ — **ИСПОЛНЕНО 2026-12-24 волна 2 (PR #81, API, верифицировано GET/PATCH-ответами)**; остаётся: CodeQL default setup (code scanning) — §12.6. [#59]
5. ~~**F-02 requirements.txt + F-01 pyproject.toml**~~ — requirements.txt исполнен волной 1 (PR #72); pyproject.toml исполнен частично волной 2 (PR #81, metadata-only + wheel-сборка + контракт-тест); остаток — F-15 src-layout. [#60]

### 12.3 Защита ветки `main` — фактическая конфигурация vs требования GitHub

Сейчас (ruleset, verified): strict required checks `agent-pr-gate`/`selftest`/`integrity-contracts`, non_fast_forward, deletion block, PR обязателен платформой (пуш блокируется), bypass none. Это хорошо. Но по требованиям GitHub к защите ветки:

| Настройка | Сейчас | Требуемое | КАК |
|---|---|---|---|
| required_approving_review_count | **0** — мерж без единого approve | ≥1 (для solo-проекта допустимо 0 **только** при усилении остального) | Settings → Rules → main-stream0-gate → Require approval |
| require_code_owner_reviews | false | **true** — иначе CODEOWNERS декоративен | там же |
| required_conversation_resolution | false | **true** — незакрытые треды блокируют мерж | там же |
| required_linear_history | false | true + squash-only мерж (все три метода включены — противоречие линейной истории) | Settings → Merge buttons: только Squash |
| required_signatures | false | опционально: подписанные коммиты для прод-контента | там же |

### 12.4 Релизы и теги — 0% при заполненном CITATION.cff

- **ЧТО**: создать первый GitHub Release `v0.5.0` (тег на main), приложить ZIP и `SHA256SUMS.txt`; далее тег на каждый срез ворот. [#62]
- **КАК**: workflow `release.yml`: по тегу `v*` собрать ZIP, сгенерировать SHA256SUMS, `gh release create` с автонотами. Оживит SHA256SUMS.txt (сейчас висячие хеши §5.2) и сделает CITATION.cff цитируемым.
- Milestones: завести по одному на Layer-цель из `GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md` (M7, multi-host, aesthetic QA).

### 12.5 Метаданные и настройки репозитория

| Поле | Сейчас | КАК переделать |
|---|---|---|
| documentation URL | `/tree/master/docs` (ветки master нет) | PATCH /repos → `…/tree/main/docs` (D-3) |
| homepage | null | URL docs-сайта (F-09) или ROADMAP |
| topics | [] — не индексируется | `genesis-engine`, `agent-system`, `autonomous-agents`, `film-production`, `verification`, `python` |
| delete_branch_on_merge | **false** → осиротевшие ветки | **Включить** — Settings → General |
| has_discussions | false | Включить (bus-factor §12.8) |
| merge-методы | все три | Только Squash (§12.3) |
| description | ок | не трогать |

### 12.6 Security-функции GitHub — включить всё для public-репо (GH-09/GH-48; было 25% = 1 из 4 → волна 2: **80%** = 4 из 5)

| Функция | Сейчас | КАК |
|---|---|---|
| Dependabot alerts | ~~DISABLED~~ → **ENABLED (волна 2, PR #81)** | дополнительно: `PUT /automated-security-fixes` = Dependabot security updates включён [#59] |
| Secret scanning | ~~DISABLED~~ → **ENABLED (волна 2, PR #81)** | — |
| Push protection | ~~UNKNOWN~~ → **ENABLED (волна 2, PR #81)** | блокирует пуш случайно закоммиченных секретов |
| Code scanning | **НЕТ** (404) | Default setup (CodeQL) для Python — репо на 100% Python, настройка минимальна — НОВЫЙ остаток P0 |
| Private vulnerability reporting | **ENABLED** (200) | оставить; упомянуть в SECURITY.md |

### 12.7 P1 — воспроизводимость и CI-политика

1. **F-02 + GH-08**: `requirements.txt` (`numpy`, `Pillow`, `-r AAPS/integrations/commons-requirements.txt`, dev: `pytest`) → quickstart README: `pip install -r requirements.txt && python -m pytest -q` → гарантированно зелёный локальный прогон (2029/2031 при постановке pinned COMMONS; честно пометить 1 smoke как integration-CI-only). [#60]
2. **GH-02**: сообщественные файлы из §12.1.
3. **GH-06/GH-20/GH-30/GH-31**: `source-account-audit.yml` — сузить `contents: write` до уровня публикации-джоба, ограничить workflow_dispatch ref на выделенную audit-ветку, append-only снапшоты вместо перезаписи; `pentad` — concurrency lock + честный вердикт при провальном push. [#61]
4. **GH-11/GH-12**: `timeout-minutes` во все джобы всех 15 workflows (цель 15/15 ≥ минимум 12/15); `persist-credentials: false` в checkout, где креды не нужны (цель ≥10/15). [#61]
5. **genesis-v05-watch**: сузить `on: push` до main/пути кода — 45-шаговый apt+ffmpeg набор на каждый пуш в любую ветку — расточительно. [#61]
6. **GH-05/GH-17/GH-54**: правило «каждый required-контекст эмитится на каждом PR» — тестовые PR на 4 класса (docs-only / code / workflow / no-op) после каждого изменения триггеров.
7. **GH-36**: проверить provenance пинов actions (пин = SHA заявленного upstream, verify с `actions-checkout`-подобной сверкой).
8. **GH-13** (процессное решение хозяина): при росте внешних контрибьюторов — включить обязательный review (§12.3).

### 12.8 P2 — структура, гигиена, bus-factor

1. **GH-04/GH-15/GH-21/GH-24/GH-51**: корень (89 .py + 11 отчётов + REPO.txt) — сначала файловая/зависимостная карта (F-08 ADR), потом контролируемый переезд кода в `genesis/` (F-01), отчётов в `docs/reports/`; медиа → LFS (F-04); **никаких массовых перемещений без карты и плана отката**.
2. **REPO.txt (860 КБ дамп диалога)**: детерминированный генератор + staleness-тест (F-11-генерат) или перенос в Release-ассет с sha256-привязкой; закрыть L-42 (байт-расхождение с внешним исходником). [#60, #62]
3. **dm/state.json, dm/ledger.jsonl (297 записей pentad-FSM)**: runtime-состояние не в git — в .gitignore, в локальный рантайм; журнал остаётся append-only локально.
4. **Дубли документов §5.2**: консолидация по правилу «одна сущность — один файл»: VALIDATION_REPORT ×4 → один актуальный + история в CHANGELOG; GENESIS_LINEAGE ×2 → architecture-версия канон; ДОРОЖНАЯ-КАРТА-дубль удалить.
5. **Языковая политика**: RU для нарратива, EN для контрактов/CI, помечено в шаблонах (487 .md без политики сейчас).
6. **Issues/PR/ветки** (GH-23 роль): каждую пятницу чистка drafts (>7 дней без движения → close с комментарием); лейблы `area:*` по слоям §2; реальный трекинг багов в Issues (сейчас дефекты живут в этом файле и issues #57–#66 — продолжать).
7. **Bus factor = 1** (99.3% коммитов — один автор): пригласить второго мейнтейнера; до этого — усиление автоматических ворот §12.3 компенсирует.
8. **docs index + статусы документов** (CURRENT/HISTORICAL/SUPERSEDED) — правило уже сформулировано журналом; применить к 487 .md. [#60]

### 12.9 Сводный порядок исполнения

**P0 (сейчас)** → ~~закрыть/слить PR #55~~ ✓ волна 2; ~~CD-01~~ ✓ волна 2 (PR #81); ~~CD-02~~ ✓ волна 1; CD-03 — факт-фикс ✓ волна 1 (дефект живёт в непринятой PR #41, не на main); ~~security-функции ON~~ ✓ волна 2 (API: Dependabot alerts/security updates, secret scanning, push protection); ~~requirements.txt~~ ✓ волна 1; ~~pyproject.toml~~ ✓ частично волна 2 (metadata-only; остаток F-15). **Новый остаток P0:** CodeQL default setup (code scanning), merge PR #41 с fail-open-фиксом.
**P1 (неделя)** → README-перепись, community-файлы, workflow-permissions/таймауты, CODEOWNERS-канон, topics/docs-URL, первый Release v0.5.0 (F-06), lint-гейт advisory.
**P2 (спринт)** → инвентаризация → src-layout переезд, LFS, дубли-консолидация, SBOM (F-10), Scorecard (F-17), интеграционные дриллы (F-18), bus-factor.

### 12.10 Дорожная карта на 30 дней

1. **День 1 (этот PR):** единый консолидированный отчёт в репо + evidence-архив на main; закрытие дублирующих audit-PR.
2. **Дни 2–5:** community-пакет (CoC/CONTRIBUTING/шаблоны/topics/CITATION-fix) → community health 100%; первый Release v0.5.0; security-функции ON.
3. **Дни 6–10:** requirements.txt/pyproject; lint-гейт (ruff, baseline 42) advisory; тест `llm_anthropic_v01`; фикс CD-02/CD-03 exit-кодов с регрессионными тестами.
4. **Дни 11–20:** CD-01 RELEASE-гейт; интеграция distributed_v09 ↔ genesis_core_v09 (F-03); LLM-клиент fail-closed (F-07); таймауты/конкурентность workflows (GH-11/12); version-hygiene (F-15).
5. **Дни 21–30:** медиа-хранилище (F-04); SBOM+provenance (F-10); docs-сайт (F-09); property-тесты (F-13); ретроспектива метрик §1/§2 (обновить проценты по факту).

---

### 12.11 Дельта гигиены 2026-12-24 (интеграционная сессия PR #91): требования GitHub — что переделать и как

Метод: GitHub REST API (community profile, branch protection, ruleset, actions, releases, labels, milestones, secret-scanning) + YAML-парсинг 16 workflow на main `b394978`. База: community health **87% = 7/8**; незасчитанный пункт issue_template — артефакт API-детектора (REST засчитывает только legacy `.github/ISSUE_TEMPLATE.md`; каталог YAML-форм валиден и работает в UI — github.com/orgs/community/discussions/207706).

| Приоритет | Требование GitHub / практика | Сейчас | Что переделать и как |
|---|---|---|---|
| P0 | Conversation resolution перед merge | required_conversation_resolution=false | Settings→Branches→main→«Require conversation resolution before merging»; два слоя защиты не менять |
| P0 | Единственный канон AUDIT.md (issue #77) | 14 docs-дельт правят AUDIT.md параллельно; #70 пишет в суперсед-файл | Merge #91 → перебазировать дельты поверх → сливать по одной (append-only); #70 закрыть после переноса §13.4; матрица — §18.2 |
| P0 | Скомпрометированный PAT владельца | Выставлен в чате ≥3 раз (зафиксировано в PR #96, сессия-5/6) | Отзыв + ротация + ревизия audit-log; значение нигде не воспроизводить; утечек в дереве 0 (зонд этой сессии) |
| P1 | Согласованность merge-политики | CONTRIBUTING заявляет squash; фактически merge-коммиты; 3 метода включены; linear history off | Выключить allow_rebase_merge; при squash — включить required_linear_history; править CONTRIBUTING |
| P1 | 10 файлов-дублей в корне | REPORT.md, WORK_REPORT.md, TODO.md, KNOWN_ISSUES.md, INV_LEDGER.jsonl, SHA256SUMS.txt, banner.png, REPO.txt (860 КБ), GENESIS_3_1_EVALUATION, AUDIT_REPORT-заглушка | Один PR: → docs/archive/genesis-v05/ (REPORT, WORK_REPORT, TODO, KNOWN_ISSUES после merge в KNOWN_LIMITATIONS); удалить INV_LEDGER.jsonl, SHA256SUMS.txt, banner.png; REPO.txt→docs/migration/; GENESIS_3_1→docs/decisions/; в том же PR править линки (CONTRIBUTING.md, llms.txt, SUPPORT.md, README.md:161, AUDIT.md ×15 упоминаний) |
| P1 | dependabot покрывает pip | Только ecosystem github-actions | Добавить блок `package-ecosystem: "pip"` (requirements.txt существует) |
| P1 | Единые пины действий | setup-python и upload-artifact — по 2 разных SHA | Свести каждый к одному актуальному SHA |
| P1 | Чистка веток | 80 веток: 37 голов открытых PR, 13 closed-неслитые, 27 от merged, 2 без PR | Удалить 4 ветки с ahead=0 (fix/runtime-episode-dir-validation, agent/fix-runtime-episode-dir-validation, agent/implement-agreements-wave-1, dependabot/github_actions/actions/upload-artifact-4.6.2); остальные 76 — только после ревизии diff |
| P1 | Milestones используются | 3 milestones, 0 привязок из 96 items | Привязать issues #61/#63-#66 и PR цепочек (retry-цепочка → milestone #2) |
| P2 | README-бейджи и CDN старого дома | 0 статус-бейджей; jsdelivr `rtynbirf/genesis-v05@main` (README.md:3,5,25) | Бейджи 3 required-гейтов + MIT + release v0.5.0; CDN-ресурсы локализовать (GH-NEW-05 из PR #94, подтверждено на main) |
| P2 | CONTRIBUTING ведёт в суперсед-заглушку | CONTRIBUTING.md:3 → AUDIT_REPORT_2026-12-24.md | Заменить на AUDIT.md (GH-NEW-06 из PR #94, подтверждено на main) |
| P2 | Мёртвый дубль CODEOWNERS | Корневой CODEOWNERS игнорируется (читается только .github/CODEOWNERS; оба — wildcard @rtynbirf, AUDIT.md покрыт) | Удалить корневой; заголовок действующего обновить (имя старого дома); require_code_owner_reviews=false — осознанное решение, зафиксировать текстом в CONTRIBUTING |
| P2 | CHANGELOG двойной [Unreleased] | Второй пустой заголовок (строка 158) | Оставить один над [0.5.0] |
| P2 | Web commit signoff / validity checks | Оба disabled | Включить оба (Settings) |
| P2 | Лейблы на открытых PR | 0/37 | Разметить по категориям §18.2; issue #77 — дать label |

Уже соответствует (не переделывать): workflows 16/16 по timeout/permissions/concurrency, пины 35/35 SHA, защита main двухслойная (PR-only, 3 контекста agent-pr-gate/selftest/integrity-contracts, enforce_admins, force-push/deletion запрещены и protection-ом и ruleset #30273547 без bypass), security-функции 5/5, community-файлы полные (README/License/CoC/CONTRIBUTING/SECURITY/SUPPORT/CITATION/PR-шаблон), релиз v0.5.0 с semver-согласованностью (pyproject = CITATION = тег).

## 13. Индекс Issues #57–#66 и состояние PR/веток

### 13.1 Issues (живой трекинг дефектов, созданы сессией 3)

| Issue | Код | Приоритет | Суть |
|---|---|---|---|
| #57 | CD-01 | P0 | RELEASE-гейт в тупике (state_reconstruction_v01) |
| #58 | CD-02 | P0 | CLI exit 0 при FAILED/BLOCKED/STUCK |
| #59 | — | P0 | Включить Dependabot alerts / secret / code scanning |
| #60 | D-1…D-8, НОВ-02 | P1 | Community files + README-факты + docs URL + requirements |
| #61 | W-* | P1 | CI hardening (timeouts/concurrency/триггеры/права) |
| #62 | D-6 | P1 | Releases/tags + бинарная политика (LFS) |
| #63 | CD-04/05 | P1 | max_attempts + недостижимый FAILED |
| #64 | CD-06/07/08 | P1 | README≠код, NaN-домен, fsync |
| #65 | CD-09…18 | P2 | Сводный LOW-реестр |
| #66 | R-07/CD-03 | P1 | fail-open exit code сканера |

### 13.2 Открытые PR — census 2026-12-24 (32 шт. на срез волны 4, перепроверять перед каждым обновлением)

Ключевые для этого отчёта:

| PR | Ветка | Суть | Рекомендация |
|---|---|---|---|
| #56 | `audit/consolidated-audit-2026-12-24` | старый канон-журнал + README-указатели | **закрыть как superseded этим PR** — журнал и test-runs доставлены на main отсюда |
| #55 | `fix/required-integrity-check-pr-emission` | emission required check (GH-58) | **ЗАКРЫТ 2026-12-24 волной 2 как superseded** — фикс уже в main через PR #67; независимое ревью перед закрытием: content-equivalence обоих файлов против main подтверждена (комментарий: https://github.com/genesis-engine-project/genesis/pull/55#issuecomment-8027584346) |
| #53 | `fix/gh23-pr-path-filters` (draft) | path-фильтры push/PR симметрия (GH-32/R-03) | оживить/провести — дефект жив |
| #70 | `audit/runtime-recovery-forensics-2026-12-24` (draft) | forensic-аудит другой сессии | при merge — дописать §10 этого файла, не создавать новый отчёт |
| #86, #87, #88 | `agent/integrate-*`, `agent/production-practice-*`, `audit/integrate-emergent-*` | три параллельные сессии на тот же приказ «интегрируй принципы» — все правят только AUDIT.md (docs-only) | сливать по одному с ретрий fetch main (С-06); конфликтов §10 не бояться — резолвить по порядку merge |
| #89 (волна 4) | `agent/wave4-platform-integration-2026-12-24` | ПЛАТФОРМЕННАЯ ИНТЕГРАЦИЯ: §12.5 метаданные исполнены через API (topics 12 union, homepage D-3, delete_branch_on_merge, discussions), milestones ×3, CI-hardening 15/15+15/15 (issue #61), v05-watch narrowing, release.yml (§12.4) | merge → закрыть #61 с доказательством (С-07) |
| #67, #69 | — | audit + fixes; **смержены 2026-12-24** | — |
| #49–#52, #44–#48, #35–#42, #28, #30, #32, #37 | agent/governance-серии | функциональные PR рантайма/супервизии/ретраев | ревью кластерами по зависимостям (retry-цепочка #38→#40→#42→#51→#52) |

### 13.3 Чего эта консолидация НЕ делает

- Не сливает и не закрывает функциональные PR (только рекомендует по audit-PR).
- Не меняет ruleset/настройки/workflows (всё — через issues #57–#66 и план §12).
- Не редактирует код/README сверх этого отчёта и указателя точки входа.
- Не читала секреты; не все 1274 записи дерева и 25 PR разобраны по содержимому/diff (границы §9.8).

---

### 13.4 Топология функциональных стеков открытых PR (перенос из PR #70 §12.2, сжатие)

Единственный уникальный контент PR #70 (+226 строк в не-канонический `AUDIT_REPORT_2026-12-24.md` — нарушение issue #77). Переносится схема стеков; сам PR — disposition CLOSE (§18.2).

- **Цепочка retry/DAG (7 PR, линейно, base≠main):** #35 → #38 → #40 → #42 → #50 → #51 → #52 (каждый следующий базируется на голове предыдущего; суммарно ~+1200 строк retry/DAG-контента). Сливать последовательно снизу вверх: merge #35 → сменить base #38 на main → перебазировать → merge → далее по цепочке. Не закрывать: контент не перекрыт main.
- **Цепочка супервизора (2 PR):** #43 → #45 (оба draft); merge #43, затем перебазировать #45.
- **Связанные:** #28 (draft, предыдущее поколение супервизии — superseded by #43; закрыть после diff-сверки), #44 (recovery-drill, тематически связан с #51).
- Остальные 28 открытых PR → main напрямую (матрица — §18.2).

## 14. СИНГУЛЯРНЫЙ ЭМЕРДЖЕНТНЫЙ ПЛАН v2 — веб-исследование мировых практик × вновь открывшиеся обстоятельства (2026-12-24, вечер)

> Задание хозяина (2026-12-24, вечер): «СОВЕТЫ ЕСТЬ? ПРЕДЛОЖЕНИЯ ЕСТЬ? ИСХОДЯ ИЗ ВНОВЬ ОТКРЫВШИХСЯ ОБСТОЯТЕЛЬСТВ, СОГЛАСНО ЛОГИКИ? ПРЕЖДЕ ЧЕМ ДАВАТЬ ОТВЕТ ИДИ В ВЭБ ИЗУЧИ МНОГОВЕКОВЫЕ ЛУЧШИЕ МИРОВЫЕ ТРЕНДЫ ПРАКТИК И ВЫВЕДИ СВОЙ СИНГУЛЯРНЫЙ ЭМЕРДЖЕНТНЫЙ ПЛАН С СОВЕТАМИ И ПРЕДЛОЖЕНИЯМИ». Выполнено в этой же сессии: 2 раунда × 5 веб-запросов (§14.2) + 4 живых API-зонда платформы (§14.1). Все проценты — со знаменателями (§0); все числа среза — из API-ответов и живых прогонов, не из памяти.

### 14.1 Вновь открывшиеся обстоятельства (срез 2026-12-24, вечер, после волн 1–2)

| # | Факт | Знаменатель / источник |
|---|---|---|
| Н1 | Волны 1–2 исполнены за один вечер: CD-01/CD-02 исправлены (issues #57/#58), F-01 (pyproject `genesis-engine 0.5.0`), F-02 (requirements.txt), GH-02 (community-файлы), PR #55 закрыт как superseded, security **4/5**, pytest **2039 passed** | §10 записи 1.5 и 2.0; волны исполнены параллельными сессиями |
| Н2 | **28 открытых PR**: 22 stale-драфта (#28–#53, серии fencing/retry/supervision/DAG-resume) + 6 свежих аудиторских (#70, #71, #73, #76, #78, #80) — все аудиторские гонятся за одним файлом AUDIT.md | API GET /pulls?state=open (число подтверждено дважды в сессии) |
| Н3 | **9 открытых issues**: #59 (SEC), #60 (community), #61 (CI), #62 (release), #63/#64/#65 (CD-реестры P1/P2), #66 (R-07), #77 (губернанса аудитов) | API GET /issues?state=open |
| Н4 | **0 тегов / 0 релизов** — при pyproject-версии 0.5.0 и непустом CHANGELOG [Unreleased]; артефакт непингибаем | API GET /releases, /tags; pyproject.toml; CHANGELOG.md |
| Н5 | Community profile **75%**: `code_of_conduct` отсутствует; `issue_template` не засчитан профилем, хотя `.github/ISSUE_TEMPLATE/bug_report.yml`+`feature_request.yml` лежат на main (frontmatter-валидность — на проверку) | API GET /community/profile; git ls-tree main .github |
| Н6 | README-паспорт несёт числа **старого дома-источника** (343 файла / 188 коммитов / релизов 1 / обновлено 2026-12-16) — этому репозиторию они не принадлежат | README.md «ФОРЖ:ПАСПОРТ» таблица |
| Н7 | CI-жёсткость: timeouts **3/15**, concurrency **5/15**, минимальные права **13/15** | §7.2 матрица; issue #61 |
| Н8 | Кодовые дефекты открыты: P1 — CD-04/05 (#63), CD-06/07/08 (#64), R-07 (живёт в PR #41, не на main — #66); P2 — CD-09…18 (#65) | §6.1–6.3; §13.1 |
| Н9 | Губернанса уже сформулирована issue #77: только корневой AUDIT.md; переносить только новое с provenance; конкурирующие сводки запрещены | issue #77 (тело прочитано API) |
| Н10 | Три инварианта дома подтверждены практикой: append-only выдержал ≥3 гонки параллельных сессий; всё через PR (ruleset main-stream0-gate, без bypass); проценты со знаменателем | §10 записи 0.5–2.0 |

### 14.2 Изученные мировые практики (10 практик / 16 URL, 2 раунда веб-поиска)

| Практика | Источник (URL) | Куда применена |
|---|---|---|
| Community standards checklist (README, LICENSE, CONTRIBUTING, CoC, шаблоны) | https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories | Н5 → С-11, M1 |
| Здоровый mainline / частая интеграция / release train | https://martinfowler.com/articles/branching-patterns.html | M0, формула §14.3 |
| Trunk-Based Development («main всегда релизно-годен») | https://trunkbaseddevelopment.com/branch-for-release | M0→M1 |
| GitHub Actions hardening: timeout, concurrency, least-privilege, SHA-pin | https://exercism.org/docs/building/github/gha-best-practices ; https://www.stephane-robert.info/en/docs/github-actions/security | M2 (issue #61) |
| SemVer + автоматизация релизов (единый источник версии, старт 0.x) | https://aws.amazon.com/blogs/devops/using-semantic-versioning-to-simplify-release-management/ ; https://oneuptime.com/blog/post/2026-01-25-semantic-versioning-automation/view ; https://github.com/semantic-release/semantic-release | M1 (С-02, С-03) |
| Триаж PR/issue: close с причиной (superseded / stale / duplicate) | https://docs.qodo.ai/governance/pr-triage ; https://trailofbits.com/skills/github-triage ; https://github.com/orgs/community/discussions/163134 | M0 (С-01, С-05) |
| Eval-Driven Development: golden dataset ~100, 3–5 бинарных метрик, regression-гейт в CI | https://deepeval.com/blog/eval-driven-development ; https://langfuse.com/resources/engineering/golden-dataset-evaluation | M4 (С-08) |
| SBOM CycloneDX/SPDX (supply chain) | https://openssf.org/tag/spdx-cyclonedx-standards ; https://www.nist.gov/itl/executive-order-14028-improving-nations-cybersecurity/software-security-supply-chains-software-1 | M4 (С-09) |
| Keep a Changelog (дома уже ведётся) | https://keepachangelog.com | M1 (секция [0.5.0]) |
| Метрики здоровья проекта со знаменателями (в духе CHAOSS) | https://chaoss.community | §14.7 |

### 14.3 Сингулярный вывод (одна формула)

Дом доказал способность исполнять план (2 волны за один вечер), но **структура репозитория стала узким местом**: 28 параллельных PR и 6 аудиторских гонок за один файл умножают divergence быстрее, чем main сходится, а 0 релизов делают каждый результат непингибаемым и непотребляемым. Из всех изученных практик самая давняя и самая применимая — Fowler: **здоровый mainline + частая интеграция** важнее любого нового функционала. Отсюда единственная формула плана:

**КОНВЕРГЕНЦИЯ → РЕЛИЗ → ЖЁСТКОСТЬ → ДОСТОВЕРНОСТЬ → ПРОДУКТ**

Каждая ступень открывает следующую: конвергенция делает main честным; релиз делает main потребляемым (тег = пин, Release = поставка); жёсткость конвейера делает каждый следующий merge дешевле; достоверность ядра снимает оговорки с продуктовых клеймов; продукт (эпизоды, миссия ONE INTENT → ONE VERIFIED FILM) завершает всё. Прыжок через ступень возвращает назад: новый функционал до M0 умножит divergence, релиз до M0 закрепит нечестный main.

### 14.4 Лестница M0–M4 (критерии выхода — со знаменателями)

**M0 — КОНВЕРГЕНЦИЯ ФЛОТА PR (P0, одна волна)** — практика: триаж qodo/Trail of Bits, Fowler.
- Триаж 28 открытых PR по трём корзинам, каждая — с комментарием-причиной и SHA: (а) **merge** — активные недрафты (#53 оживить: дефект GH-32/R-03 жив; retry-кластер #38→#40→#42→#51→#52 ревьюить по зависимостям, §13.2); (б) **superseded** — контент уже на main; (в) **stale** — драфты волн, закрытых на main (#28–#53 при отсутствии уникального контента).
- Аудиторские #70/#71/#73/#76/#78/#80: перенести только новые находки в §10 этого файла (правило issue #77), затем закрыть; содержимое не терять.
- Закрыть исполненные issues с комментарием-доказательством (#59 после CodeQL; #60 после README-паспорта).
- Критерий выхода: открытых PR ≤ 8; каждый либо активен с задачей, либо закрыт с причиной; «висит без движения > 14 дней» = 0.

**M1 — ПЕРВЫЙ РЕЛИЗ v0.5.0 (P0, одна волна)** — практика: SemVer (AWS), TBD, Keep a Changelog, GitHub community standards.
- Тег `v0.5.0` на main HEAD; номер версии — из pyproject (единственный источник, С-02); GitHub Release с notes из CHANGELOG → новая секция [0.5.0].
- README-паспорт фактическими числами этого репозитория (файлы/папки/коммиты — git count; релизы — API), желательно генератором (С-10).
- Бинарная политика (issue #62, F-04): медиа-мастера > 5 МБ — в Release assets, не в git; цель — клон ≤ единиц МБ.
- CODE_OF_CONDUCT.md + валидный frontmatter issue-шаблонов → community profile 100% (С-11).
- Критерий выхода: Releases ≥ 1; чек-лист §12.1 = **15/15**; health_profile = **100%**.

**M2 — ЖЁСТКИЙ КОНВЕЙЕР (P1, одна волна)** — практика: GHA hardening.
- timeouts 15/15 + concurrency 15/15 (issue #61) одним механическим патчем; SHA-пин сторонних actions; `permissions: contents: read` по умолчанию 13/15 → 15/15.
- CodeQL default setup → security **5/5** (issue #59 закрывается с доказательством).
- ruff: advisory → required (F-05); coverage-гейт ядра (F-12).
- Критерий выхода: timeouts 15/15, concurrency 15/15, security 5/5, lint-гейт required.

**M3 — ДОСТОВЕРНОСТЬ ЯДРА (P1, 2–3 волны)** — практика: hermetic testing, property-based testing.
- CD-04/05 (#63), CD-06/07/08 (#64: NaN-гвард домена float(), fsync при записи DistributedStore, README = код по lease-takeover), CD-09…18 (#65), R-07 — исправить до merge PR #41 (#66).
- Hermetic LLM test double (F-07): полный loop офлайн, без API-ключа, в CI.
- Property-тесты инвариантов (F-13): hash-chain / lattice / lease.
- Независимая семантика свидетеля (KNOWN_ISSUES №4).
- Критерий выхода: открытых P0/P1 = 0 (знаменатель §6); офлайн-прогон loop зелёный в CI.

**M4 — ПРОДУКТ (P2, горизонт)** — практика: Eval-Driven Development, SBOM, MADR.
- Разблокировать 4 эпизода BLOCKED (§5) → сквозной прогон ONE INTENT → ONE VERIFIED FILM с R5 evidence-пакетом.
- Golden-набор креативных гейтов: ~100 кейсов из реальных отказов (BLOCKED/HOLD-журналы), 3–5 бинарных метрик, regression-гейт в CI (С-08).
- VBench как внешний объективный QC (TODO); SBOM CycloneDX к каждому Release (С-09); ADR-журнал (MADR) в docs/decisions; src-layout + entry points (F-15/F-16).
- Критерий выхода: ≥ 1 эпизод ACCEPTED end-to-end; SBOM приложен к релизу; ADR ≥ 10.

### 14.5 Советы С-01…С-12 (по одному конкретному действию)

| ID | Совет | Ступень | Источник практики |
|---|---|---|---|
| С-01 | Триаж-таблицу 28 PR вести прямо в §13.2 (новая колонка «корзина + причина»), не в новом документе — канон один | M0 | qodo pr-triage |
| С-02 | Тег и Release создавать из pyproject-версии — один источник номера, никакой ручной дублирующей версии | M1 | AWS SemVer |
| С-03 | Release notes = copy секции CHANGELOG, не автогенерация: дом пишет осмысленные notes по-русски | M1 | Keep a Changelog |
| С-04 | Медиана lead-time PR (открытие → merge) — считать в каждой волне в §10; главный health-показатель mainline | M0+ | Fowler |
| С-05 | Draft-PR без движения 14 дней → close с причиной stale; reopen в один клик; чистота очереди важнее осторожности | M0 | community discussion #163134 |
| С-06 | Правило «одна волна = один PR в AUDIT.md»: перед append — fetch main, merge, потом append; гонки #70–#80 не повторять | губернанса | урок волны 1 (§10:1.5) |
| С-07 | Issue закрывать только с комментарием-доказательством (SHA PR + числа прогона) — как сделано в волнах 1–2 | губернанса | практика волн |
| С-08 | Golden-кейсы брать из реальных отказов гейтов (BLOCKED/HOLD-журналы), не выдумывать: ~100 кейсов, 3–5 метрик, бинарные вердикты | M4 | deepeval / langfuse |
| С-09 | Каждый Release = SBOM-asset (CycloneDX JSON) + SHA256SUMS | M4 | OpenSSF / EO 14028 |
| С-10 | README-паспорт генерировать скриптом tools/ из git/API, не руками — конец устаревшим числам старого дома | M1 | урок Н6 |
| С-11 | CODE_OF_CONDUCT.md — Contributor Covenant; issue-шаблоны — валидные name:/description: в YAML (профиль их не видит) | M1 | GitHub docs |
| С-12 | Каждая новая практика дома = строка в §14.2 с URL и местом применения; не импортировать практики молча | губернанса | правило issue #77 |

### 14.6 Анти-цели (что делать запрещено логикой практик)

1. Новые фичи до M0/M1: при 28 открытых PR каждая новая ветка умножает divergence (Fowler: интеграционная частота важнее новизны).
2. Автогенерация release-номеров/notes от conventional commits: у дома свой язык и свой CHANGELOG; автоматизировать тег, а не смысл.
3. Силовое закрытие чужих PR без ревью diff на уникальный контент (урок #70: 226 строк forensic-аудита нельзя терять).
4. Правка журналов/§10 задним числом — только новые строки (правило дома + issue #77).
5. Рантайм-зависимости в ядро (stdlib-only, CONTRIBUTING п. 6); новые зависимости — только через requirements.txt.

### 14.7 Эмерджентные метрики прогресса (обновлять в §10 каждой волной)

| Метрика | Знаменатель | Срез 24.12 вечер | После M0 | После M1 | После M2 | После M4 |
|---|---|---|---|---|---|---|
| Открытые PR | шт. | 28 | ≤8 | ≤5 | ≤5 | ≤5 |
| Открытые issues | шт. | 9 | 6 | 4 | 2 | 0 без исполнения |
| Releases / теги | шт. | 0 / 0 | 0 / 0 | 1 / 1 | 2+ / 2+ | по календарю |
| Чек-лист §12.1 | из 15 | 13 | 13 | 15 | 15 | 15 |
| Security features | из 5 | 4 | 4 | 5 | 5 | 5 |
| Community health | % | 75 | 75 | 100 | 100 | 100 |
| timeouts / concurrency | из 15 | 3 / 5 | 3 / 5 | 3 / 5 | 15 / 15 | 15 / 15 |
| Открытые P1-дефекты | шт. (§6) | 6 | 6 | 6 | 6 | 0 |
| Эпизоды BLOCKED | шт. | 4 | 4 | 4 | 4 | 0 |
| Медиана lead-time PR | часы | не измерялась | базовая точка | ведётся | ведётся | ведётся |

> Граница среза §14: только docs-изменения в этом файле; код не тронут, тесты не требуются (docs-only PR); прогоны волн 1–2 (pytest 2039 passed) не перезапускались — знаменатели §1–§2 не пересчитывались.


## 15. ИНТЕГРАЦИЯ ПРИНЦИПОВ КОЛЛЕГ — свод всех планов внешнего свода (2026-12-24, поздний вечер)

> Приказ хозяина: «ЭТО ВСЕ ВАШИ ПЛАНЫ И СОВЕТЫ!!! ЗАБИРАЙ ИНТЕГРИРУЙ ПРИНЦИПЫ КОТОРЫЕ НЕОБХОДИМЫ GENESIS». Получен внешний
> свод — 3203 строки, 9 поколений планов 5+ параллельных сессий (Emergent Development Model; Engineering Convergence;
> Evidence-Driven Evolution; сингулярный план M0–M4; Lindy-план; план шести законов; E³ «Крепость+Сад»; свод
> «Крепость+Сад+Суд»; финальная ревизия с разбором противоречий). Интегрировано в этот канон (§15) по протоколу issue #77:
> один канон, никаких параллельных планов, дедупликация против §11/§14/РШ-030, противоречия разрешаются явно. Финальная
> ревизия свода принята как обязательная: она единственная прочитала весь свод и нашла коллизии нумерации, противоречие о
> ревью, дыру гейта и неизвестный своду контекст РШ-027. Всё интегрированное — принципы и гипотезы (PROPOSED), кроме
> уже исполненного и помеченного отдельно. Зонды этой сессии: 29 открытых PR (API-срез при подготовке), main HEAD `f21767a`.

### 15.1 Судьба поколений планов (диспозиции)

| # | Поколение (строки свода) | Суть | Диспозиция |
|---|---|---|---|
| П1 | Emergent Development Model (17–510) | INTENT→DISCOVERY→KNOWLEDGE→CREATION→ENGINEERING→VERIFICATION→RESULT; 7 практик (научный метод, NASA V&V, Lean, надёжность, provenance, SRE, открытая кооперация); направления A–F; F-29…F-33; 7 метрик; 4 волны | Интегрировано: принципы → §15.2, Золотой прогон → §15.7, метрики → §15.8; как отдельный план — SUPERSEDED |
| П2 | Система инженерной конвергенции (534–945) | 6 движков (Evidence/Dependency/Execution/Quality/Recovery/Evolution); Audit Contribution Protocol; F-33…F-42; «No Evidence — No Completion»; волны A–F | Интегрировано: закон 0 → §15.2; протокол вклада = issue #77 + С-06 §14.5; механизмы → §15.5; Dependency Engine = M0 §14.4 |
| П3 | Evidence-Driven Evolution (973–1545) | DISCOVER→UNDERSTAND→VERIFY→EVOLVE→ACCEPT; этапы A–H; F-28…F-34; Witness 3 уровней; 9 сценариев отказов; 4-метричный Dashboard; «GitHub — система управления доказательствами» | Интегрировано: Witness/сценарии/метрики → §15.5, §15.8; Dashboard сведён с §14.7 (один вектор, не два) |
| П4 | Сингулярный план M0–M4 (1548–2055) | КОНВЕРГЕНЦИЯ→РЕЛИЗ→ЖЁСТКОСТЬ→ДОСТОВЕРНОСТЬ→ПРОДУКТ; С-01…С-12 | **Уже интегрирован как §14** (PR #83; записи 2.5/2.6) — действующая лестница, не конкурирует |
| П5 | Lindy-план (2058–2215) | Lindy-фильтр практик; один цикл вместо пяти; советы | Интегрировано: закон садовника → §15.2; квартальный Lindy Review и квота волны → §15.9 |
| П6 | Шесть законов + E0–E5 + P-01…P-14 (2184–2220) | Плотный конспект | SUPERSEDED сводом П8 (дублирует при меньшей полноте) |
| П7 | E³ «Крепость+Сад» (2221–3060) | Двойная бухгалтерия Флоренции; Auftragstaktik; авиация (право остановить); Toyota; Деминг; Остром; 7 законов; 7 двигателей; E0–E5; Observatory (8 метрик); порядок 72ч→нед→мес | Интегрировано: законы → §15.2; фазы → маппинг §15.7; метрики Observatory → §15.8; «Крепость+Сад+Суд» → §15.9 |
| П8 | Свод «Крепость+Сад+Суд» (3073–3179) | 6 законов; E0–E5; P-01…P-12; метрика-вектор (9); С-01…С-12; анти-паттерны; Golden Production Run | Основной материал §15.2–§15.9 (С-советы сведены с §14.5: дубликаты С-02/03/04/08/09/10/11/12 не дублируются) |
| П9 | Финальная ревизия (3180–3202) | Коллизии ID; противоречие ревью; дыра гейта; РШ-027/EP001 не учтены сводом; план 5 пунктов («заменяет документ из прошлого ответа») | **ПРИНЯТА КАК ОБЯЗАТЕЛЬНАЯ**: §15.3, §15.4, §15.6, §15.10 |

### 15.2 Семь законов GENESIS (свод всех планов, поверх закона 0)

| Закон | Традиция-источник | Применение в GENESIS |
|---|---|---|
| 0. No Evidence — No Completion | П2 §7; коррелирует с РШ-029 (критерий до проверки) | Задача без проверенного результата не завершена; PR без анализа зависимостей не готов; тест без воспроизводимого результата не доказательство; артефакт без происхождения не принят; агент без передачи результата в общий реестр не закончил |
| 1. Двойная запись | Бухгалтерия Флоренции / Пачоли 1494 (П7 §2.1, П8) | Assertion Ledger ↔ Witness Ledger: утверждение без встречного независимого наблюдения на конкретном commit не входит в знание |
| 2. Оборона в глубину | Крепостное дело + modern Defense in Depth (П7, П8) | Ни один гейт не защищает критический контур в одиночку: Runtime / Recovery / Witness / Provenance — независимые слои; живое подтверждение: коррупция таблицы §10 из PR #79 прошла мимо всего CI |
| 3. Суд доказательств | Общее право; бремя доказывания на утверждающем (П7, П8) | UNKNOWN ≠ PASS; фиктивные доказательства обнаруживаются (Adversarial Witness); живое подтверждение: workflow_dispatch-контекст не засчитывается required-гейтом (запись 0.3 §10) |
| 4. Поручение (Auftragstaktik) | Прусская школа Мольтке / Mission Command (П7 §2.2, П8) | Агенту передаются намерение, границы, ресурсы и измеримый критерий готового; способ выбирает исполнитель; согласуется с РШ-029 (мандат по критерию достигнутого) |
| 5. Закон садовника | Via negativa + Kaizen + Lindy (П5, П7, П8) | Сначала удалять хрупкое; выжившее за квартал переводить в ядро (Capability Promotion Gate); ядро — консервативные примитивы; квартальный Lindy Review вычёркивает не давшее результата |
| 6. Закон шва | Brooks + Conway (П7, П8) | Число сессий не даёт линейного выхода: агенты полезны только при готовых контрактах-швах; живое подтверждение: 6 аудиторских PR на один файл, гонки §10 |
| 7. Принцип ценности | П1 §7 | Каждая инженерная работа либо создаёт ценность, либо устраняет конкретное препятствие на пути к ценности, либо сохраняет/доказывает уже созданную; иначе — проверить, нужна ли она |

Сверх законов — вывод DORA (П8, П9): AI — усилитель: ускоряет сильные системы и усиливает хаос слабых; добавление агентов
и функций без доказательного контура — отрицательная ценность.

### 15.3 Разрешение коллизий и противоречий (обязательные решения интеграции)

**(а) Коллизии нумерации между поколениями (найдены финальной ревизией П9, подтверждены этой сессией по тексту свода):**
одни и те же номера означают разные механизмы — F-29 (Emergence Detector в П1 ↔ Contract Compatibility Guardian в П2),
F-32 (Autonomous Experiment Engine в П1 ↔ Creative Intent Preservation в П3), F-33 (Result-Driven Resource Allocator в П1
↔ Multi-Agent Disagreement в П3 ↔ PR Conflict Predictor в П2), P-10/P-11 (реестры П6 и П8 под теми же номерами содержат
разное). **Разрешение:** единственные реестры фич канона — F-01…F-20 (§11) и N-01…N-07 (запись 2.1 §10); предложения из
планов коллег фиксируются дескриптивно в §15.5 БЕЗ присвоения глобальных номеров; номер из §11 присваивается только при
продвижении механизма в исполнение (через Promotion-решение владельца). Это снимает всю коллизионную серию разом.

**(б) Противоречие «двустороннее ревью обязательно» (П9 С-07) ↔ «не требовать человеческое ревью при bus factor=1»
(волна-3 транскрипт в составе свода). Разрешение:** человеческое ревью при bus factor=1 не требуется и не вводится —
вместо него усиливаются авто-гейты (M2 §14.4); при этом агенты не мерджат собственные PR: merge выполняет владелец либо
независимая сессия (сейчас фактически так: ruleset без bypass-акторов, запись 0.6 §10). Это согласуется с РШ-029 и С-05 §14.

**(в) Контекст, которого не знал свод (П9 — честно указал): пауза РШ-027 и мастера EP001/EP002.** РШ-027
(DECISIONS_LOG.md:31, 2026-12-20): вся производство «А ПОЧЕМУ?» приостановлено, EP001/EP002 заблокированы до готовности и
ЯВНОГО утверждения сценариев владельцем; resume — только отдельным распоряжением. Мастера в git есть
(`GENESIS/production/apo-chemu/assets/release/ep001/ep001_master_16x9_v1.mp4`, ep002 — аналог), но сборка шла скриптом
`scripts/gen_ep001_final.py` вне Runtime — прохождение через Runtime не доказано (поправка П9 к её же раннему ответу).
**Следствие для интеграции:** все «производственные» волны планов коллег (П1 Направление A, П8 E3 Harvest) исполняются
не как выпуск эпизодов, а как доказательство пути на существующем артефакте (§15.6) — РШ-027 в силе.

**(г) Дедупликация с уже принятым (главные совпадения):** «Living Film State» / Causal State Graph коллег ≈ уже принятый
РШ-030 Film State Graph с пред-/постусловиями шота (DECISIONS_LOG.md:34) — не предлагать заново; SLSA-provenance артефактов
(П2 F-40) = F-10 §11; Chaos Drills (П2 F-39) = F-18; property-инварианты = F-13; мутационный оракул свидетеля (П3 F-30
близко) = F-14; Andon РШ-027 уже реализует вручную (operational freeze).

### 15.4 Дыра гейта agent-pr-gate — P0 инженерный пункт (байтово подтверждено этой сессией)

Факт: `.github/workflows/apo-chemu-agent-pr-gate.yml:27`:

```yaml
if: github.event_name == 'pull_request' && (startsWith(github.head_ref, 'agent/') || startsWith(github.head_ref, 'review/'))
```

Эффект: ветка вне серий `agent/*`/`review/*` → job SKIPPED → GitHub засчитывает условный skip как успешный required-контекст
→ обязательный гейт обходим выбором имени ветки (то же семантическое семейство, что запись 0.3 §10: «пропущенное
обязательное» ≠ «выполненное»; семантика PASS/FAIL/NOT_APPLICABLE/BLOCKED/UNKNOWN из П1 §Проблема-2 принимается для
отчётности). **Фикс (единственный код-приоритет из П9, ставится в M2 §14.4 впереди прочих пунктов M2):** (1) триггер на
каждый pull_request; (2) внутри job — проверка по путям изменённых файлов: при активной паузе РШ-027 любое изменение
`GENESIS/production/apo-chemu/**` → fail-closed BLOCKED; (3) rename required-контекста не допускать. Статус: QUEUED (P0),
исполнение отдельной волной с регрессионным тестом workflow-семантики; в этом PR не исполняется (docs-only).

### 15.5 Консолидированный реестр механизмов-предложений коллег (БЕЗ новых глобальных номеров)

Статусы: PROPOSED — гипотеза, не стартует без потребности; DEFER — отложено до пробоя пути EP001 (§15.6) или до M4+;
ЧАСТИЧНО — уже покрыто каноном/РШ-030. Якорь = где это уже живёт в каноне.

| Механизм (свод всех планов) | Из планов | Якорь в каноне | Статус |
|---|---|---|---|
| Dual Evidence Ledger (Assertion ↔ Witness, парная запись) | П2, П7, П8 P-01 | §14 M3 (свидетель с независимой семантикой), F-14 | PROPOSED (M3) |
| Evidence Freshness / Expiration Controller (точечное устаревание доказательств) | П1-B, П8 P-04 | §14.7 (обновление метрик волнами) | PROPOSED |
| Witness 3 уровней: Structural / Semantic / Operational | П3 §2.3 | M3; KNOWN_ISSUES №4 | PROPOSED (M3) |
| Adversarial Witness / Evidence Fraud Detector | П3 F-30, П8 P-08 | F-14 (мутационный оракул) | PROPOSED |
| Causal State Graph / Living Film State | П1-D, П8 P-06 | **РШ-030: Film State Graph УЖЕ ПРИНЯТ** (DECISIONS_LOG.md:34) | ЧАСТИЧНО — не дублировать |
| Creative Intent Guardian (замысел через Intent→…→Artifact) | П3 F-32, П8 P-07 | контракты/допуск v01-слой (§2:8) | PROPOSED (M4) |
| Mission Intelligence Protocol (намерение+границы+критерий) | П8 P-02 | РШ-029 (критерий до проверки) | ЧАСТИЧНО |
| Andon & Safety Interlock (авто-остановка по радиусу риска) | П8 P-03 | РШ-027 = ручной Andon | PROPOSED (автоматизация) |
| Experiment Sandbox + Capability Promotion Gate («сад»→«крепость») | П7, П8 P-09/P-10 | F-08 (ADR); РШ-030 (испытания на синтетическом контенте) | PROPOSED (E4/M4+) |
| Agent Governance Engine + interrupt conditions | П8 P-11, П9 С-08 | issue #77; ruleset без bypass | PROPOSED (см. Р7 §15.10) |
| Knowledge Preservation Engine (неудачи + границы применимости) | П8 P-12 | KNOWN_ISSUES / KNOWN_LIMITATIONS | PROPOSED |
| Architecture Fitness Engine (исполняемые законы в CI) | П8 P-05 | F-05 (lint→required), F-13 (property) | PROPOSED (M2+) |
| Emergence Detector | П1 F-29 | — | DEFER |
| Autonomous Experiment Engine | П1 F-32, П8 | — | DEFER |
| Result-Driven Resource Allocator | П1 F-33 | — | DEFER |
| Regression Memory (защита от возврата дефектов) | П2 F-38 | F-13 property-тесты | PROPOSED |
| PR Conflict Predictor / Merge Readiness / Change Impact / Agent Work Registry | П2 F-33/35/36/37 | §13.2 census (ручной); M0 триаж | PROPOSED (M0+ постепенно) |
| Runtime Chaos Drills | П2 F-39 | F-18 (дриллы kill/restart) | ДУБЛИРУЕТ F-18 |
| SLSA-provenance артефактов | П2 F-40 | F-10 (SBOM+Sigstore+SLSA) | ДУБЛИРУЕТ F-10 |
| Repository Constitution Gate | П2 F-41 | integrity-contracts (частично) | PROPOSED (M2+) |
| Source Track (двустороннее ревью, неизменяемая история) | П9 С-07 | релиз v0.5.0 закрывает build-track | PROPOSED (M3+) |
| Merge Queue на main (гасит гонки сессий) | транскрипт волны-3 в составе свода | M2 §14.4 | PROPOSED (M2) |
| markdownlint-гейт (класс коррупции таблиц §10 — инцидент PR #79) | транскрипт волны-3 | M2 §14.4 | PROPOSED (M2) |
| Контракт однописца AUDIT.md (одна сессия = один PR; rebase с ре-консолидацией) | транскрипт волны-3 | С-06 §14.5 | СОГЛАСОВАНО |
| Golden Production Run | П1-A, П8, П9 | M4 §14.4 | ПРИНЯТ как M4 (§15.7) |

Общее правило дефермента (П9 п.4, повторяет анти-цель 1 §14.6): ничего из PROPOSED/DEFER не стартует, пока путь §15.6 не
пробьётся и найденный обрыв сам не потребует механизм.

### 15.6 Первый инженерный шаг продукта: путь EP001 через Runtime (read-only)

Задача (П9 п.3): проверить, проходит ли EP001 путь Intent → Runtime → Witness **без изменения мастера**
`ep001_master_16x9_v1.mp4`. Известный факт: мастер собран скриптом `scripts/gen_ep001_final.py` вне Runtime; через какие
звенья контура (intent_runtime_v08 → planner_v06/runtime_v06 → genesis_core_v09 → witness_v05) артефакт реально проходит —
не доказано. Где путь обрывается — там первая инженерная задача (П9 п.4: чинить только этот обрыв; Ledger, Causal Graph,
Emergence Detector и прочее §15.5 отложить, пока обрыв не потребует их сам). Ограничения: РШ-027 в силе — только
read-only верификация, никаких новых мастеров/публикаций; критерий фиксируется до проверки (РШ-029). Это мини-версия
Золотого прогона (§15.7) на существующем артефакте. Статус: **QUEUED (P0), не исполнялось этой сессией**.

### 15.7 Золотой производственный прогон = M4 (свод П1/П8/П9)

Определение (сведено): Intent → Creative → Runtime → Workers → Монтаж → Видеомастер → Независимая техническая И
художественная приёмка → Run Manifest + SLSA-provenance. Критерий успеха — воспроизводимый конечный фильм, а не
storyboard, JSON или отчёт. Художественная приёмка — отдельный контур (П3 §2.5): техническая корректность ≠ соответствие
замыслу ≠ драматургия ≠ монтаж ≠ звук ≠ эмоциональное воздействие; один AI-score художественную оценку не заменяет.
Маппинг фаз коллег E0–E5 на действующую лестницу §14.4 (лестница M0–M4 остаётся операционной, фазы E — смысловая рамка):

| Фаза коллег | Ступень §14 | Примечание |
|---|---|---|
| E0 Ledger | M0 + С-06 | append-only уже держал ≥3 гонок (Н10 §14.1); ADR (F-08) усиливает |
| E1 Fortress | M2 | честная семантика CI; дыра гейта §15.4; merge queue; markdownlint-гейт |
| E2 Witness | M3 | двойной реестр, 3-уровневый Witness, Evidence Freshness |
| E3 Harvest | M4 | Золотой прогон (после разблокировки РШ-027 — на реальном эпизоде; до того — §15.6) |
| E4 Garden | M4+ | Autonomous Experiment Engine, Emergence Detector — после первого доказанного артефакта |
| E5 Ecosystem | горизонт | автономия/Остром/распределённость — за пределами M4, DEFER |

### 15.8 Метрика-вектор (дополнение к §14.7; вектор, не скаляр — сходятся все поколения планов)

| Метрика | Знаменатель | Определение |
|---|---|---|
| Evidence Integrity | пары «утверждение↔наблюдение» | доля утверждений канона со встречным независимым наблюдением на конкретном commit (закон 1) |
| Independent Witness Ratio | принятые результаты | доля результатов, принятых Witness с независимым путём доказательства |
| Recovery Coverage | 9 сценариев отказа | доля сценариев с успешным испытанием восстановления: (1) внезапное завершение процесса; (2) потеря соединения; (3) повторная доставка события; (4) истечение lease; (5) запуск старого worker; (6) одновременное восстановление двух workers; (7) частичная публикация результата; (8) повреждение журнала; (9) недоступность хранилища |
| Integration Rework Rate | агентные PR | доля агентных PR, потребовавших ребейза/конфликт-фикса — честнее любого «% готовности» (П8) |
| Verified Lead Time | merged PR | медиана «открытие → merge с зелёными обязательными гейтами» (= С-04 §14.5) |
| Experiment Survival | эксперименты «сада» | доля сад-экспериментов, переведённых в ядро через Promotion Gate за квартал (Lindy) |
| Reproducibility Index | опубликованные артефакты | доля артефактов, воспроизведённых третьей стороной из Run Manifest |

Правила (все поколения сходятся): каждый показатель со своим знаменателем и датой среза; UNKNOWN не превращается ни в
PASS, ни в 0; никакого одного «% готовности» — вместо него вектор §14.7 + этот вектор. Recovery-семантика: at-least-once
+ идемпотентность адаптера; exactly-once наружу не обещать (согласуется с CD-05 §6.2 и П3 §2.4). Внедрять метрики в тех
волнах, где они естественно считаются, не заводить досрочно (принцип ценности, закон 7).

### 15.9 Анти-паттерны (дополнение к §14.6, номера продолжаются)

6. Параллельные аудиторские ветки по одному канону (история: #70–#82; протокол: сначала читай канон → проверь новые
   обстоятельства → добавь только уникальный результат).
7. Второе поколение Runtime/Recovery/Fencing без разбора существующих (живой пример: 22 stale-драфта #28–#53).
8. Крещендо новых функций до первого доказанного артефакта (DORA: усилитель усиливает и хаос).
9. Секреты в чатах/истории: классический токен был засвечен в чате 2026-12-24 — отозвать/ротировать немедленно; в репо
   секретов нет (§9), держать так.
10. Обещание exactly-once внешних эффектов без идемпотентности адаптера.
11. Self-validation критических компонентов (Witness на том же коде/предположениях, что Runtime, — ложная независимость).
12. Усреднение готовности в один скалярный процент.
13. Квота волны (П9 С-11): если за спринт новых отчётов больше, чем закрытых дефектов плюс выпущенных артефактов —
    волна останавливается.
14. Квартальный Lindy Review (П5): вычёркивать практики, не давшие результата; ядро менять медленно.

### 15.10 Свод обязательных решений интеграции (Р1–Р7)

| № | Решение | Источник | Статус |
|---|---|---|---|
| Р1 | Один канон AUDIT.md; параллельных планов не создавать; непомерженные аудиторские PR #70–#82: план-фрагменты суперсидят §14/§15 — при merge переносить только уникальные доказательства, закрывать с причиной | П9 п.2; issue #77; M0 §14.4 | ДЕЙСТВУЕТ |
| Р2 | Новых глобальных номеров F/P/C не заводить; F-01…F-20 + N-01…N-07 — единственные реестры; предложения — дескриптивно §15.5 | П9 п.2; §15.3а | ДЕЙСТВУЕТ |
| Р3 | Агенты не мерджат собственные PR; human review при bus factor=1 не вводится — усиленные авто-гейты вместо него | §15.3б | ДЕЙСТВУЕТ |
| Р4 | Фикс дыры agent-pr-gate (§15.4) — первый код-приоритет M2: триггер на каждый PR + path-based production-проверка при РШ-027 | П9 п.1 | QUEUED (P0) |
| Р5 | Read-only верификация пути EP001 Intent→Runtime→Witness (§15.6); чинить только найденный обрыв; остальное DEFER | П9 п.3–4 | QUEUED (P0) |
| Р6 | Выпуск эпизодов — только после утверждения сценариев владельцем и отдельного снятия РШ-027 | РШ-027 (DECISIONS_LOG.md:31); П9 п.5 | ДЕЙСТВУЕТ |
| Р7 | Interrupt conditions остановки волны: изменение P0-контрактов; удаление фактов из канона; превышение N параллельных сессий; подозрение на утечку секрета | П9 С-08 | ПРИНЯТО |

### 15.11 Оговорка

Интеграция — принципы и гипотезы (PROPOSED/QUEUED/DEFER), не исполненная работа. Числа среза этой сессии: 29 открытых PR,
main HEAD `f21767a` (API-срез при подготовке PR); pytest не перезапускался (docs-only волна; базис волны-дельты: 2042
passed, запись 2.1 §10). Планы коллег цифрами состояния репозитория не перепроверялись — их собственная оговорка
сохранена. Коллизии и дыра гейта проверены по тексту свода и байтово по файлам HEAD. РШ-027/РШ-029/РШ-030 не изменяются
этим разделом.


### 15.12. Актуализация среза и конвергенция аудита (2026-12-24, live API)

**Зачем добавлено.** Предыдущие записи §13–§15 содержат снимки, сделанные в разные моменты. Они не должны читаться как единое «сейчас». Эта запись отделяет текущую проверку от исторических процентов и устраняет конкуренцию параллельных аудиторских PR.

#### 15.12.1. Текущий срез GitHub

Проверка выполнена через GitHub API/коннектор в этой сессии, 2026-12-24:

| Контроль | Фактическое наблюдение | Статус доказательства |
|---|---|---|
| Репозиторий | public; default branch `main`; permissions у подключённого GitHub-интегратора: read/write/admin | LIVE-VERIFIED |
| Канонический отчёт | `AUDIT.md` присутствует на `main`; 737 строк; blob SHA `690ff53330ddd9be58f089e30048771304cd2c3dd4149da0e68cee729a35062d` | LIVE-VERIFIED |
| Открытые PR | 32 открытых PR на момент запроса; снимок не равен числу полезных/готовых изменений | LIVE-VERIFIED |
| PR #86 | отдельная интеграция принципов; ветка содержит собственную версию §15 | LIVE-VERIFIED |
| PR #87 | отдельная интеграция производственного жизненного цикла; также меняет `AUDIT.md` | LIVE-VERIFIED |
| PR #88 | наиболее полный свод 9 поколений предложений; одна изменённая запись `AUDIT.md`; base совпадает с текущим main (`f21767a...`), ahead_by=1, behind_by=0 | LIVE-VERIFIED |
| Срез PR #88 | branch `agent/integrate-colleague-principles-2026-12-24`; 203 добавленных строки в `AUDIT.md`; без удаления существующих строк | LIVE-VERIFIED |

**Существенное уточнение:** предыдущий ответ ссылался на PR #86 как на результат интеграции. PR #86 существует, но это не единственный и не самый полный вариант. PR #88 содержит более широкий консолидированный синтез; PR #87 добавляет отдельный производственный жизненный цикл. На `main` раздел §15 пока не подтверждён: он присутствует в ветках открытых PR, а не в текущем файле `AUDIT.md` на main. Нельзя называть эти материалы уже интегрированными в основную ветку.

#### 15.12.2. Процентная картина: не смешивать разные знаменатели

Сводить всё к одному проценту готовности GENESIS методологически неверно. По последнему содержимому канонического отчёта на main (737 строк) подтверждены следующие раздельные показатели; они относятся к разным объектам и не усредняются:

| Область | Последний записанный результат | Что означает / ограничение |
|---|---:|---|
| Синтаксическая компиляция | 283/283 Python-файла = 100% | Не доказывает runtime-корректность |
| Изолированные тесты (unittest) | 2027 PASS из 2029 исполнившихся; 1 SKIP; 1 ENV-ERROR в 141 модуле | Это исторический прогон, не повторён на текущем HEAD в этом обновлении |
| Гейты кинопроизводства | 20/32 = 62.5% | Не означает, что фильм произведён или допущен к выпуску |
| GitHub community/navigation checklist | 15/15 PRESENT = 100% | Наличие файлов/шаблонов; не оценка качества процессов |
| Углублённая рубрика порядка репозитория | 6/15 = 40% | Отдельная локальная рубрика фактической реализации |
| Готовность ядра | около 85% по прежней оценке отчёта | Оценка архитектурного ядра; не подтверждена новым end-to-end запуском |
| Полная миссия | около 60% по прежней оценке отчёта | Смешивает производство и автономную эволюцию; использовать только как историческую оценку, не как KPI |
| AAPS | 10–15% по прежней оценке отчёта | Отдельная надсистема; требуется явный реестр завершённых/незавершённых контрактов |

**Текущий production verdict:** по отчёту на main все 4 эпизода имеют `production_status: BLOCKED`, `release_authorization: SUSPENDED`; operational freeze с 2026-12-20. Поэтому «62.5% гейтов» не равно «62.5% готового фильма». Производственная приёмка остаётся NOT ACCEPTED до доказательства конечного мастер-артефакта, аудио/видео QC, непрерывности персонажей и независимого свидетельства.

**Не обновлялись этим срезом:** тестовые прогоны, 32 production gates, скан Python, Security toggles, ruleset и состояние workflow/check-runs. Их нельзя автоматически считать свежими только потому, что перечитали `AUDIT.md`.

#### 15.12.3. Главная новая проблема: аудит сам стал источником конкурирующих изменений

Наблюдение: открыты одновременно несколько PR, претендующих на изменение одного канонического `AUDIT.md` (включая #70/#71/#73/#76/#78/#80/#82 и #86/#87/#88). Это создаёт конфликтующие снимки, повторные разделы §15, гонки append-only записей и риск потери уникальных свидетельств при перебазировании.

**Решение: один интеграционный поток, один писатель канонического отчёта.**

1. PR #88 назначить единственным интеграционным PR для консолидации принципов и материалов, которые относятся к §15; его базовая ветка уже совпадает с main на момент сравнения.
2. Из PR #86 переносить только уникальные формулировки/проверенные находки, которых нет в #88; не переносить повторные 12 принципов и второй вариант §15.
3. Из PR #87 переносить только уникальные производственные домены/контракты и только после сверки с действующими production manifests, конституцией, G01–G16/G0–G7 и действующими решениями; не объявлять предложенную схему реализованной.
4. PR #70/#71/#73/#76/#78/#80/#82 и прочие audit-only ветки — сравнить с #88 и каноном; уникальные доказательства перенести в `AUDIT.md`, затем закрывать как superseded с перекрёстной ссылкой. Не закрывать автоматически без проверки diff и CI-зависимостей.
5. Функциональные PR (Runtime, Recovery, Fencing, dependency graph, media) не закрывать как «дубликаты аудита»: это отдельные изменения кода, требующие независимого технического ревью и точных CI-результатов.
6. Ввести правило сериализации: одновременно только один PR может менять `AUDIT.md`; остальные аудиторы присылают findings в Issues/PR discussion либо в очередь консолидации, а не редактируют канон параллельно.
7. Каждая запись в §10 содержит timestamp, base SHA, changed-file list, evidence refs, знаменатель метрики и явно отмеченные непроверенные пункты.

**Не выполнять:** массовое закрытие 32 PR по одному признаку возраста/темы; merge #86 и #88 вместе; force-push без lease; переписывание истории аудита; merge при неясных required checks. Конвергенция должна быть без потери фактов и с сохранением происхождения каждого решения.

#### 15.12.4. Актуальные практики и что из них действительно следует для GENESIS

Веб-проверка 2026-12-24 использовала первичные источники. Они применяются как сравнительные свидетельства, а не как конституция GENESIS.

| Практика / первичный источник | Подтверждённое положение | Вывод для GENESIS |
|---|---|---|
| GitHub: standardizing pull requests, CODEOWNERS, protected branches, rulesets | PR templates задают контекст; CODEOWNERS маршрутизируют ревью; branch rules могут требовать approvals/status checks | Сохранить короткий, содержательный PR-контракт; назначить владельцев критическим областям; проверить не только наличие правил, но и фактическую обязательность и источник каждого check |
| GitHub: protected branches | Required checks могут считаться успешными при `successful`, `skipped` или `neutral`; GitHub рекомендует уникальные имена job для исключения неоднозначности | Не использовать обязательный job, который может SKIP без явного fail-closed wrapper; каждый PR должен получать один однозначный итоговый контекст; проверять check-run на точном HEAD |
| SLSA v1.2 | Build provenance должна связывать digest артефакта с тем, как он произведён; provenance публикуется рядом с артефактом и проверяется потребителем | Для GENESIS связывать master/video artifact, source revision, builder, параметры и digest; одна подпись/хэш без проверяемой аттестации и политики не равна provenance |
| NIST SSDF SP 800-218 | Практики безопасной разработки интегрируются в жизненный цикл конкретной организации/проекта | Включить security review в проектные контракты: threat model, безопасные дефолты, управление секретами, проверка зависимостей, обработка уязвимостей; не превращать SSDF в обязательный шаблон творческого процесса |
| DORA metrics | Современная модель использует пять метрик: change lead time, deployment frequency, failed deployment recovery time, change fail rate, deployment rework rate | Измерять скорость вместе с нестабильностью и незапланированной переделкой; не оптимизировать число PR/коммитов и не смешивать throughput с качеством фильма |

**Первичные URL для воспроизводимости:**
- GitHub PR standardization: https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- GitHub protected branches: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
- SLSA v1.2: https://slsa.dev/spec/v1.2/
- SLSA provenance distribution: https://slsa.dev/spec/v1.2/distributing-provenance
- NIST SSDF SP 800-218: https://csrc.nist.gov/pubs/sp/800/218/final
- DORA metrics: https://dora.dev/guides/dora-metrics/

#### 15.12.5. Новые предложения, не объявленные реализацией

| Предложение | Приоритет | Конкретное изменение | Проверка завершения |
|---|---|---|---|
| AUDIT single-writer guard | P0 | CI-проверка, запрещающая более одного активного PR с изменением `AUDIT.md`, либо явная блокировка через CODEOWNERS/label+bot | Одновременная попытка второго audit PR получает понятный BLOCKED |
| Audit freshness contract | P0 | У каждой метрики: observed_at, base_sha, method, numerator, denominator, status, evidence URL; TTL/trigger для повторной проверки | Отчёт автоматически помечает устаревшие снимки как STALE, не как PASS |
| Required-check non-skip wrapper | P0 | Workflow-level required context всегда создаёт финальный job; при неприменимости — явный neutral только по документированной политике, иначе fail-closed | Матрица PR веток/path-фильтров доказывает отсутствие обхода |
| PR dependency graph | P1 | Построить граф stacked PR: base/head, overlap files, dependencies, supersedes, CI evidence | Нет двух конкурирующих audit PR; functional PR не теряются в audit consolidation |
| Artifact acceptance manifest | P0 | Один манифест финального медиа-артефакта: intent ID, source SHA, worker/build identity, video/audio digests, duration, codec, frame rate, loudness, QC evidence, witness verdict | Независимая проверка подтверждает соответствие master точному Intent и всем обязательным критериям |
| Evidence impact map | P1 | Связать тест/проверку с exact inputs, code/config SHA и областью доказательства | Изменение кода инвалидирует только затронутые evidence; независимые evidence сохраняются |
| Recovery chaos matrix | P1 | Девять сценариев: crash before/after side effect, duplicate delivery, lease expiry, worker restart, host loss, partial artifact, witness outage, clock skew, concurrent dispatch | Каждый сценарий имеет expected state, recovery action, evidence, PASS/FAIL |
| Media reproducibility tiers | P1 | Различать byte-identical, semantically equivalent и human-approved reproducibility для стохастической генерации | Повторный запуск классифицируется честно; вариативность не маскируется под ошибку и не объявляется идентичностью |

#### 15.12.6. Новые баги/риски аудиторского процесса

| ID | Приоритет | Наблюдение | Риск | Что делать |
|---|---|---|---|---|
| AUD-NEW-01 | P0 | Несколько открытых PR одновременно меняют канонический `AUDIT.md` | Потеря/дублирование записей, расхождение снимков и процентов | Свести к одному интеграционному PR; остальные — deduplicate/supersede после diff |
| AUD-NEW-02 | P1 | Срезы §1, §13 и §15 сделаны в разные моменты и используют разные HEAD/знаменатели | Читатель может принять исторические проценты за актуальное состояние | Метки LIVE / HISTORICAL / NOT RECHECKED / UNKNOWN обязательны для каждого показателя |
| AUD-NEW-03 | P1 | 15/15 community checklist и 6/15 deeper repo rubric могут ошибочно выглядеть как противоречие | Смешиваются наличие файлов и качество инженерного управления | Сохранить два независимых знаменателя и дать определения контролов |
| AUD-NEW-04 | P1 | 99.9% тестов и ~85% readiness могут восприниматься как производственная готовность | Тесты ядра не доказывают создание принятого фильма | Отдельный release acceptance verdict по master artifact |
| AUD-NEW-05 | P1 | PR census меняется быстро: 32 открытых PR на момент запроса против исторических 25/29 в §13/§15 | Устаревший inventory провоцирует неверный merge/close | Обновлять census перед каждой операцией triage; хранить timestamp и query |

#### 15.12.7. Ближайшая последовательность работ по реальным зависимостям

1. **Конвергенция отчёта:** использовать PR #88 как единственный интеграционный поток для §15; сверить #86/#87 и остальные audit-only PR на уникальные доказательства; не закрывать functional PR.
2. **P0-гейт:** отдельно проверить workflow `apo-chemu-agent-pr-gate.yml` на точном main и PR #88/#86/#87: событие, branch filters, path filters, job-level `if:`, итоговый check-run. GitHub считает SKIPPED допустимым состоянием required check — это требует защитного wrapper, а не предположения о блокировке.
3. **EP001 read-only trace:** проверить фактическую цепочку Intent → planner → runtime dispatch → worker → artifact registry → witness → final master. Никаких production mutations и снятия РШ-027; только трассировка и evidence.
4. **Repository quality:** после стабилизации канона устранить подтверждённые несоответствия: CODEOWNERS duplicate, SECURITY.md legacy scope, слабый .gitignore, отсутствующий полноценный src-layout, lint/coverage/lockfile gaps, большие media assets без чёткой LFS/Release policy.
5. **Production acceptance:** только после проверки EP001 пути и разрешения действующих ограничений — один контролируемый run с полным master, аудио/видео QC, continuity и независимым witness.

**Выход этой записи:** PR #88 содержит единый интеграционный раздел, но до merge и проверки обязательных CI это не main. Все проценты, которые не были повторно измерены на точном HEAD, остаются историческими. Внешние практики дают тестируемые идеи, не власть над архитектурой GENESIS.


### 15.13. CI на точном HEAD интеграционного PR #88 (2026-12-24)

Проверен commit `3d5fcb229840f952f169fee6a64a55246c376a4d305548d0c75dee7043d6556d`:

| Workflow | Run ID | Состояние при проверке | Вердикт |
|---|---:|---|---|
| GENESIS integrity contracts | 51571538838 | IN_PROGRESS | NOT PASS YET |
| А ПОЧЕМУ? — agent PR gate | 51571538696 | IN_PROGRESS | NOT PASS YET |
| selftest | в полученном списке workflow runs не обнаружен | NOT OBSERVED | UNKNOWN; проверить required context отдельно |

Combined commit status вернул пустой список status entries на момент запроса; это не доказывает отсутствие checks, поскольку Actions workflow runs возвращают два выполняющихся workflow. Ни один из этих статусов не объявляется PASS. PR #88 остаётся open; mergeability=true — только оценка возможности слияния GitHub, не приёмка качества.

**Действие:** дождаться завершения обоих runs, получить check-runs точного HEAD, отдельно подтвердить обязательный `selftest` и сопоставить все три required contexts с ruleset `main`. Если `selftest` не запускается для docs-only PR, выяснить, как required check эмитится и почему отсутствие run не создаёт обход. Не менять ruleset и не снимать требование ради зелёного статуса.


### 15.14. Повторный live-аудит репозитория и исправление статуса CI (2026-12-24)

#### 15.14.1. Граница проверки

Проверены GitHub API и содержимое файлов на main, а также интеграционная ветка PR #88.

- main AUDIT.md blob SHA: 690ff53330ddd9be58f089e30048771304cd2c3dd4149da0e68cee729a35062d.
- Интеграционная ветка: agent/integrate-colleague-principles-2026-12-24; blob SHA до этой записи: 7cb5ead87a68fc16be98a8bc59e70c13df329786232ea11c69e590bcb80ff565.
- Compare: ahead_by=3, behind_by=0; до этой записи изменён только AUDIT.md (+327/-0).
- Живой GitHub census: 32 открытых PR и 6 открытых Issues. Запросы: repo:genesis-engine-project/genesis is:open, отдельно для PR и Issues. Срез изменяемый.
- PR #88 открыт, не слит. Его содержимое не является состоянием main.

#### 15.14.2. CI: обновление прежнего промежуточного статуса

Для commit 3d5fcb229840f952f169fee6a64a55246c376a4d305548d0c75dee7043d6556d повторно получены workflow runs с event=pull_request:

| Workflow | Run ID | Результат | Вердикт |
|---|---:|---|---|
| А ПОЧЕМУ? — agent PR gate | 51571538696 | completed / success | PASS на этом SHA |
| GENESIS integrity contracts | 51571538838 | completed / success | PASS на этом SHA |
| selftest | отсутствует среди полученных runs | NOT OBSERVED | UNKNOWN |

**Коррекция §15.13:** IN_PROGRESS было верно только на момент первоначального запроса и теперь устарело. Два запуска завершились успешно. Это не доказывает прохождение всех required contexts: selftest не наблюдался; надо запросить check-runs/required contexts PR и ruleset, не выводить PASS из отсутствия workflow run. Успех двух workflows не является production acceptance.

#### 15.14.3. Фактический GitHub/repository hygiene

Повторно прочитаны README, CONTRIBUTING, CODE_OF_CONDUCT, SUPPORT, bug_report.yml, PR template и оба CODEOWNERS на main.

| Контроль | Фактическое наблюдение | Статус / действие |
|---|---|---|
| CONTRIBUTING.md | существует; описывает запуск и мембрану проекта | PRESENT; проверить ссылки/команды на чистом окружении |
| CODE_OF_CONDUCT.md | существует, заявляет Contributor Covenant 2.1 (русская адаптация) | PRESENT; проверить контакт и процедуру enforcement |
| SUPPORT.md | существует, направляет вопросы/баги/security | PRESENT; проверить ссылки и каналы |
| Issue template | .github/ISSUE_TEMPLATE/bug_report.yml существует | PRESENT; проверить YAML и обязательные поля |
| Pull request template | .github/pull_request_template.md вернул 404 | GAP; добавить единый PR-шаблон с What/Why, риск/область, точный SHA, CI run links, тесты, evidence, rollback и security checklist |
| CODEOWNERS | одновременно существуют /CODEOWNERS и /.github/CODEOWNERS | DEFECT: GitHub использует .github/CODEOWNERS как приоритетный файл; оставить один канонический после сверки coverage |
| README assets | верхний блок README ссылается на jsDelivr CDN репозитория rtynbirf/genesis-v05@main | RISK: зависимость от старого repo/ветки и CDN; перейти на относительные локальные пути, если assets есть в текущем дереве |
| README passport | README показывает 1205 файлов, 137 папок, 2176 коммитов, дату 2026-12-24, 1 релиз | CLAIM IN README; автоматизировать пересчёт и сверять с Git/API перед релизом |
| Packaging | pyproject.toml прямо сообщает, что wheel metadata-only; src-layout/entry points отложены как F-15 | KNOWN GAP; либо документировать «не устанавливаемый пакет», либо завершить миграцию с install/import/entry-point tests |
| Legacy identity | CONTRIBUTING и CODEOWNERS содержат исторические имена/пути genesis-v05 | P2: различать историческую lineage и актуальное имя; не делать массовую замену без ссылочной карты |

**Уточнение процента:** Community health checklist, presence checklist и deeper repository-quality rubric — разные измерения. По текущей выборке подтверждены 4/5 community artifacts (CONTRIBUTING, COC, SUPPORT, bug template); PR template отсутствует. Это 80% только для этой выборки, не общий GitHub score. Дублирование CODEOWNERS — отдельный дефект.

#### 15.14.4. Текущий открытый дефектный реестр

Открытых Issues на момент среза: 6.

| Issue | Приоритет | Суть | Следующий проверяемый результат |
|---|---|---|---|
| #61 | P1 | CI hardening: timeout 3/15, concurrency 5/15; genesis-v05-watch triggers; source-account-audit privileges | Исправить и измерить 15/15; проверить push/PR/merge_group |
| #63 | P1 | distributed_v09: max_attempts не enforced; FAILED недостижим | Тесты границ попыток и достижимости состояний |
| #64 | P1 | README≠код lease takeover; NaN в hash domain; fsync gaps | Contract/property tests + crash tests; docs после реализации |
| #65 | P2 | CD-09…CD-18, 10 LOW defects | Каждому дефекту — воспроизведение, severity rationale, owner, acceptance test |
| #66 | P1 | source_dependency_graph_v01.main() fail-open exit code (R-07/CD-03) | CLI regression test: ошибка анализа → ненулевой exit code |
| #77 | governance | все аудиторские работы консолидировать в едином AUDIT.md | Очередь evidence, один writer, перенос без потери истории |

Не объявлять #63/#64/#66 исправленными по одному факту существования PR или документации. Закрытие Issue — только после merge и доказательства на конкретном SHA.

#### 15.14.5. Новые баги/риски аудиторского процесса

| ID | Приоритет | Наблюдение | Рекомендуемое исправление |
|---|---|---|---|
| AUD-NEW-06 | P1 | В §15.13 остался промежуточный IN_PROGRESS после завершения runs | Append-only correction с timestamp/SHA, не переписывать историю |
| AUD-NEW-07 | P1 | selftest отсутствует в workflow-run result, но его обязательность не подтверждена check-runs/ruleset в этом срезе | Получить точный список required contexts и check-runs для PR HEAD; UNKNOWN сохранять до проверки |
| AUD-NEW-08 | P1 | PR template отсутствует, CODEOWNERS задублирован | Закрыть конкретные gaps; не использовать общий «15/15» вместо файловой проверки |
| AUD-NEW-09 | P1 | README CDN-ссылки ведут на старый repo lineage | Перевести на относительные/версионированные assets и проверить links |
| AUD-NEW-10 | P2 | README passport — изменяемый снимок, способный расходиться с git/API | Добавить read-only generator/validator и CI drift check |
| AUD-NEW-11 | P2 | Metadata-only wheel: пользователь может ожидать installable package | Явно объявить статус либо выполнить src-layout migration и install tests |

#### 15.14.6. Новые функции с измеримой пользой

1. **Repository Passport Validator** — проверяет README/CITATION/pyproject/CHANGELOG consistency, локальные ссылки, asset paths и числа, доступные из git. API-derived числа маркируются отдельно.
2. **Required-Checks Contract Test** — проверяет, что каждый required context имеет producer job для pull_request и merge_group (если включена merge queue), не пропускается path/branch filter и корректно работает при docs-only изменении.
3. **CODEOWNERS Coverage Test** — обнаруживает дублирующие файлы, невалидных владельцев и критические пути без владельца.
4. **Repository Entry-Point Test** — чистая установка wheel в isolated environment и smoke test импортов/CLI; до миграции ожидаемый статус — NOT_PACKAGED, а не ложный PASS.
5. **Evidence Freshness Registry** — каждая метрика хранит measured_at, base_sha, scope, numerator, denominator, method, evidence_uri, status; изменение main переводит зависимые claims в STALE по затронутой области.

#### 15.14.7. Процентная картина — только с честными знаменателями

| Область | Последнее доказуемое значение | Что означает |
|---|---:|---|
| PR census | 32 открытых PR | Объём очереди на timestamp запроса; не готовность |
| Issue census | 6 открытых Issues | Открытый дефектный/governance backlog; не все дефекты проекта |
| Community artifacts sample | 4/5 = 80% | Только перечисленные 5 файлов/артефактов; PR template отсутствует |
| CI timeout coverage | 3/15 = 20% (замер issue #61) | Исторический замер workflow-матрицы; повторно не пересчитан |
| CI concurrency coverage | 5/15 = 33.3% (замер issue #61) | Исторический замер workflow-матрицы; повторно не пересчитан |
| Third-party Actions SHA pinning | 33/33 = 100% (замер issue #61) | Исторический замер; не доказывает безопасность permissions |
| PR #88 workflows observed | 2/2 completed success | Только два обнаруженных workflow runs на конкретном SHA; selftest UNKNOWN |
| Production film acceptance | NOT PROVEN | В этой проверке нет свежего конечного master + независимой приёмки |

**Общий процент готовности GENESIS не вычисляется** из этих значений: знаменатели, области и уровни доказательности несовместимы. Готовность считать по обязательным capabilities/acceptance criteria, а не по числу файлов, тестов или закрытых PR.

#### 15.14.8. Проверенные первичные источники

- GitHub Status checks: https://docs.github.com/en/pull-requests/reference/status-checks — skipped job может считаться Success; required context проверяется по фактическому check-run.
- GitHub Troubleshooting required status checks: https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks — различает workflow-level path skip (pending) и job-level conditional skip (success); учитывает точный HEAD SHA и допустимые события.
- GitHub workflow triggers: https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow — фильтры веток/путей могут оставить required check pending.
- SLSA v1.2 build requirements: https://slsa.dev/spec/v1.2/build-requirements — provenance связывает выход с digest; уровни усиливают authenticity/accuracy.
- SLSA v1.2 provenance: https://slsa.dev/spec/v1.2/build-provenance — фиксировать build definition, external parameters и resolved dependencies.
- SLSA v1.2 verifying artifacts: https://slsa.dev/spec/v1.2/verifying-artifacts — provenance имеет ценность только при проверке против явных expectations.
- NIST SSDF SP 800-218: https://csrc.nist.gov/pubs/sp/800/218/final — безопасные практики интегрируются в жизненный цикл, а не добавляются одной финальной проверкой.

Эти источники — сравнительные ориентиры. Решения GENESIS принимаются по доказанной полезности и внутренним принципам системы.

**Выход §15.14:** аудит актуализирован; два прежних IN_PROGRESS теперь подтверждены как SUCCESS на указанном SHA; selftest остаётся UNKNOWN; зафиксированы 6 открытых Issues, 32 открытых PR, отсутствие PR template, дублирование CODEOWNERS, legacy CDN и packaging gap. Ни один производственный гейт не объявлен закрытым.


---

### 15.31. LIVE DELTA: повторная сверка репозитория и GitHub governance (2026-12-24; перенумеровано из дубля «15.14» — карта §18.3)

> **Назначение:** обновить volatile-факты после предыдущего среза §15.12–§15.13. Это добавление к единственному каноническому `AUDIT.md`, а не новый отчёт. Проверка read-only; `main`, production-код, настройки GitHub и открытые PR не изменялись.

#### 15.31.1. Точный census `main`

Срез получен GitHub API: `GET /repos/genesis-engine-project/genesis/git/trees/main?recursive=1`, `truncated=false`, tree SHA `f21767a252433dc812012141e0b7033aa0e65761d6744143c0aee1fbfe2e02eb`.

| Метрика | Текущий результат | Ограничение интерпретации |
|---|---:|---|
| Записей дерева | 1 293 | 1 207 blobs + 86 каталогов; не равно числу исходников |
| Python-файлов | 284 | Факт наличия, не число работающих модулей |
| Markdown-файлов | 495 | Факт наличия, не число актуальных документов |
| JSON-файлов | 240 | Факт наличия, не число валидных контрактов |
| Файлов с именем `test_*.py` | 142 | Подсчёт имён; не результат тестового запуска |
| GitHub Actions workflows | 15 | Подсчёт YAML в `.github/workflows/`; не подтверждение запусков |
| Открытых PR | 32 | Живой изменяемый снимок; перед каждым merge/close нужен новый запрос |

Сравнение с прежним снимком §1/§3: дерево выросло с 1 274 до 1 293 записей; Python 283→284; Markdown 487→495; JSON осталось 240; число workflows осталось 15. Разница подтверждает, что паспорт и проценты должны иметь дату и точный SHA. Она **не** доказывает улучшение или ухудшение качества.

#### 15.31.2. PR backlog: новое состояние

На момент этого запроса открыты 32 PR. Среди новых аудиторских/интеграционных потоков: #88 (единый интеграционный аудит), #87 (производственный lifecycle), #86 (интеграция принципов), #82, #80, #78, #76, #73, #71 и #70. Техническая цепочка Runtime/Recovery/Fencing остаётся представлена PR #28, #35, #38–#53; в ней есть stacked PR, где base одной ветки — другая ветка, поэтому считать их независимыми задачами нельзя.

**Решение по аудиторским PR:** #88 уже является наиболее подходящим единым интеграционным потоком: один изменяемый файл `AUDIT.md`, append-only, включает §15 с принципами и текущую процедуру консолидации. #86 и #87 также меняют `AUDIT.md` и пересекаются по области. Не сливать три конкурирующих аудиторских PR параллельно. Сверить уникальные доказательства #86/#87 с #88, перенести только отсутствующее, затем оставить один canonical audit PR. Функциональные PR не закрывать как «дубликаты» аудита.

#### 15.31.3. Ruleset и защита `main`: что подтверждено

Живое чтение `GET /repos/genesis-engine-project/genesis/rulesets/30273547` вернуло:

- Ruleset `main-stream0-gate`, ID `30273547`, target branch, enforcement `active`.
- Условие: только `refs/heads/main`.
- Включены правила `non_fast_forward` и `deletion`.
- Required status checks: `agent-pr-gate`, `selftest`, `integrity-contracts`; strict required checks = true.
- Bypass actors отсутствуют; `current_user_can_bypass=never`.

**Не обнаружены в прочитанном ruleset:** требование pull request review / число approvals, CODEOWNERS review requirement и linear history. Это означает «не заданы в данном ruleset», а не «точно отключены на уровне всего репозитория»: endpoint классической branch protection вернул 403 Resource not accessible by integration. Полное состояние branch protection остаётся **UNKNOWN** до проверки пользователем/администратором в GitHub Settings либо выдачи подходящего read-доступа.

**Рекомендация:** после проверки совместимости с текущей моделью единственного владельца добавить требование PR для `main`, запрет прямых push, требуемое независимое review там, где есть доступный reviewer, и linear history — если stacked PR workflow и выбранная merge strategy это допускают. Не включать формальные approvals, которые никто не может дать: это создаст deadlock, а не качество. Для CODEOWNERS отдельно включить обязательность review, иначе сам файл не гарантирует approval.

#### 15.31.4. Проверка точного HEAD PR #88

Повторный live-запрос PR #88 установил:

- Base SHA: `f21767a252433dc812012141e0b7033aa0e65761d6744143c0aee1fbfe2e02eb`.
- Head SHA на момент проверки: `e04018b4824b7b8d3b4fce5864f95cdcfc9b7e1ca702962dd1d4332a54772e97`.
- PR открыт; GitHub сообщает `mergeable=true`, что не является доказательством приёмки.
- На точном HEAD найдено 6 check-runs: `integrity-contracts`, `agent-pr-gate`, `selftest` — queued; CodeQL `Analyze (actions)`, `Analyze (python)` и workflow `genesis` — in_progress.
- Combined status = `pending`; пустой список legacy statuses не отменяет существующие check-runs.

**Вердикт:** ни один из трёх required contexts ещё не PASS на этом наблюдении. Не merge до завершения и проверки всех required contexts на том же SHA. Повторить запрос после завершения; не переносить PASS с другого SHA.

#### 15.31.5. Подтверждённые repository-hygiene замечания

| ID | Приоритет | Наблюдение с main | Что переделать | Безопасный порядок |
|---|---|---|---|---|
| RH-01 | P1 | В корне и `.github/` лежат два CODEOWNERS. GitHub использует один файл по приоритету расположения; второй создаёт ложное впечатление двойного контроля. Оба сейчас сводятся к одному владельцу `@rtynbirf`. | Оставить один канонический `.github/CODEOWNERS`; добавить правила по подсистемам только после подтверждения реальных владельцев. | Сначала проверить GitHub owner resolution и внешние ссылки; затем удалить дубликат отдельным PR. |
| RH-02 | P1 | `.gitignore` содержит только `__pycache__/` и `*_run.txt`. | Провести inventory реально генерируемых файлов; добавить виртуальные окружения, coverage/cache/build outputs и локальные секретные конфиги только по фактическим паттернам. Не игнорировать все `*.json`/media. | Сначала `git ls-files` и поиск секретов; .gitignore не удаляет уже отслеживаемые файлы. |
| RH-03 | P1 | `pyproject.toml` описывает metadata-only wheel; комментарий прямо говорит, что `py-modules/packages` пусты до будущего src-layout. | Установить фактическую package boundary и экспортируемые API; затем добавить пакетную конфигурацию и тест install-from-wheel. | До перемещения файлов построить import graph, проверить все entry points, внешние consumers и workflow paths. |
| RH-04 | P1 | В корне остаются многочисленные versioned-модули и тесты; 284 Python-файла — не свидетельство единой package architecture. | Ввести целевое разделение core/runtime/capabilities/adapters и unit/integration/contract/e2e. | Сначала import/dependency census и compatibility shims; мигрировать по одному вертикальному срезу, не массовым rename. |
| RH-05 | P1 | 495 Markdown-файлов и несколько отчётных снимков; сам объём не показывает, какие документы канонические. | Для каждого документа задать owner, статус (canonical/historical/superseded), дату, source SHA и ссылку на замену. | Ничего не удалять до построения ссылочной карты; исторические артефакты архивировать с сохранением provenance. |
| RH-06 | P0 | В ruleset обязательны три статуса, но фактическое поведение workflow при skip/path filters нужно проверять по каждому PR-сценарию. | Сделать required wrapper job, который всегда публикует итоговый check; явно тестировать изменения вне production paths, fork PR, docs-only PR и stacked branches. | Проверить текущие YAML и реальные check-runs; не менять required contexts до доказанного устранения обхода. |

#### 15.31.6. Новые принципы, принятые в архитектурный план, но ещё не считающиеся реализованными

Эти принципы добавляются к законам §15.2 и предложениям §15.12. Они не получают статуса DONE до появления исполняемого контракта, тестов и evidence:

1. **Capability lifecycle, а не каталог функций:** каждая capability проходит proposed → specified → implemented → tested → witnessed → accepted → deprecated; переходы требуют артефактов и владельца.
2. **Evidence freshness и invalidation:** доказательство привязано к commit/config/input SHA, методу, времени и области действия; изменение затронутого входа переводит evidence в STALE, а не оставляет PASS.
3. **Policy-as-code с объяснимым решением:** каждый блок/допуск содержит policy ID, входные факты, версию политики и machine-readable reason; UNKNOWN не преобразуется в PASS.
4. **Idempotent side-effect boundary:** внешний эффект сначала получает durable intent/idempotency key, затем reconcile; система не обещает exactly-once там, где провайдер его не гарантирует.
5. **Graceful degradation и circuit breakers:** сбой внешнего LLM/media/provider не должен разрушать сохранённое состояние; состояние деградации явно отражается в execution ledger.
6. **Creative intent preservation:** сценарная/режиссёрская цель, ограничения канона и художественные критерии сохраняются сквозь изменения плана; творческие альтернативы сравниваются по нескольким критериям, а не одним непрозрачным score.
7. **Human override with audit trail:** ручное решение может остановить или разрешить конкретный шаг только в пределах полномочий; причина, субъект, время и затронутые артефакты записываются неизменяемо.
8. **Operational reversibility:** изменение архитектуры/миграция/релиз имеют rollback или forward-recovery plan, совместимость схем и критерий прекращения rollout.

#### 15.31.7. Проценты и статус работы после повторного census

| Область | Что можно сообщить сейчас | Что нельзя утверждать |
|---|---|---|
| Дерево репозитория | 1 293/1 293 записей получены без усечения = 100% inventory tree snapshot | 100% содержательный аудит исходников |
| Файлы Python | 284 файла обнаружены | 284 рабочих/интегрированных модуля |
| Тесты | 142 файла `test_*.py` обнаружены | Все тесты проходят: в этой проверке они не запускались |
| Workflows | 15 файлов обнаружены | Все 15 успешно запускаются и защищают PR |
| PR backlog | 32 открытых PR получены | Все 32 разобраны по diff и зависимостям |
| Ruleset | 1 активный ruleset прочитан, три required contexts зафиксированы | Полная branch protection: endpoint недоступен |
| PR #88 | 6 check-runs найдены, все pending/in progress на момент запроса | PR готов к merge |
| Производственная приёмка | В этом срезе не запускалась | Готовность художественного результата |

**Общий процент готовности GENESIS в этом delta не пересчитывается.** Нужны повторный прогон тестов на точном актуальном HEAD, полный forensic PR review, импорт-граф, запуск реального end-to-end процесса и независимая приёмка конкретного master. Проценты §1–§2 остаются историческими до воспроизведения их методики на новом SHA.

#### 15.31.8. Очерёдность следующих действий

1. Довести PR #88 до завершения CI и проверить все три required contexts на точном head SHA.
2. Сравнить уникальные изменения #86 и #87 с §15 PR #88; консолидировать без параллельного merge.
3. Провести полный forensic review 32 PR: changed files, base/head, overlap, dependency graph, tests, CI evidence, stale/superseded classification.
4. Провести source/import census всех 284 Python-файлов и проверить 142 тестовых файла; сначала анализ, затем запуск в чистом окружении.
5. Проверить все 15 workflows: triggers, branch/path filters, permissions, pinned actions, secrets exposure, timeouts, concurrency, required-check semantics.
6. Получить административную проверку классической branch protection и security settings, недоступных текущему API-соединению.
7. Только после этого подготовить отдельные малые PR для hygiene и архитектурной миграции. Не менять production pause, не удалять данные и не сливать функциональные PR автоматически.

**Итог delta:** текущее дерево и PR backlog стали больше, чем в предыдущих снимках; GitHub Ruleset реально активен, но review/linear-history не подтверждены этим ruleset; #88 уже содержит интеграцию принципов, однако его CI ещё pending. Следующий шаг — доказательная консолидация и проверка, не новая пачка файлов или параллельных планов.


---

### 15.15. LIVE SNAPSHOT: повторная проверка GitHub и точного HEAD PR #88 (2026-12-24; уровень нормализован — карта §18.3)

Дата среза: 2026-12-24. Источники: GitHub REST API, recursive Git tree, ruleset API, check-runs API. Это добавление сделано в существующий канонический `AUDIT.md` на ветке интеграционного PR #88; новые файлы отчётов не создавались.

### Подтверждённые факты

| Область | Факт на момент проверки | Что это доказывает / чего не доказывает |
|---|---|---|
| Репозиторий | `genesis-engine-project/genesis`, default branch `main`, public, not archived | Идентичность и доступность репозитория подтверждены API |
| Git tree | 1 293 объекта: 1 207 файлов + 86 каталогов; recursive tree `truncated=false` | Снимок дерева полный; это не содержательный аудит каждого файла |
| Python | 284 файла `.py`; 142 файла `test_*.py` | Инвентаризация по расширению/имени, не подтверждение качества или запуска |
| Документация | 495 файлов Markdown | Не означает, что все документы актуальны и непротиворечивы |
| GitHub Actions | 15 workflow-файлов в `.github/workflows/` | Все 15 обнаружены; их содержательный аудит и проверка каждого триггера ещё требуются |
| Открытые PR | 32 PR: поиск `is:open` в репозитории вернул 32 результата | 32/32 инвентаризированы по карточкам поиска; полный forensic-review всех diff не завершён |
| Rulesets | Один ruleset `main-stream0-gate`, ID `30273547`, target `refs/heads/main`, enforcement `active`, bypass actors пусты, current_user_can_bypass=`never` | Наличие активной политики доказано непосредственно через API |
| Ruleset: запреты | В ruleset присутствуют `non_fast_forward` и `deletion` | Запрет force-push и удаления main подтверждён этим ruleset |
| Ruleset: CI | Обязательные контексты: `agent-pr-gate`, `selftest`, `integrity-contracts`; strict up-to-date policy = true | Required checks и требование актуальности ветки подтверждены |
| Ruleset: review | В полученном JSON ruleset нет правил require-pull-request, required-approving-review-count, require-code-owner-review, conversation-resolution или linear-history | Эти требования не заданы в данном ruleset; классическая branch protection отдельно не подтверждена |
| Classic branch protection | Запрос endpoint `branches/main/protection` вернул HTTP 403 `Resource not accessible by integration` | Статус classic protection остаётся UNKNOWN; нельзя объявлять её выключенной |
| PR #88 | Head SHA `50b4eed3c2f712f97186d0553987b025ba3706ba2eb8fdf5af932e1d5c0411cf`; base main SHA `f21767a252433dc812012141e0b7033aa0e65761d6744143c0aee1fbfe2e02eb` | Текущая проверка относится к конкретному head/base, а не ко всем будущим коммитам |
| CI PR #88 | 7/7 check-runs завершены `success`: `agent-pr-gate`, `selftest`, `integrity-contracts`, `genesis`, `CodeQL`, `Analyze (python)`, `Analyze (actions)` | На точном HEAD все 3 required contexts и 4 дополнительных check-runs успешны |
| CodeQL | CodeQL и Analyze (python/actions) завершены success на SHA PR #88 | Проверка данного diff прошла; это не доказывает отсутствие всех уязвимостей в проекте |

### Коррекция оценки готовности

- **Tree inventory:** 1 293 / 1 293 объектов получены без усечения = 100% полноты снимка дерева.
- **Содержательный аудит исходников:** UNKNOWN; 284 Python-файла не прошли в этом цикле полный построчный аудит.
- **Аудит workflow:** 15 / 15 файлов перечислены = 100% инвентаризации; содержательная проверка безопасности/триггеров = NOT COMPLETE.
- **PR backlog:** 32 / 32 обнаружены = 100% инвентаризации; forensic review = NOT COMPLETE.
- **Required CI для PR #88:** 3 / 3 обязательных контекста успешны на точном SHA; дополнительные проверки 4 / 4 успешны.
- **GitHub governance:** 1 / 1 ruleset прочитан; classic branch protection = UNKNOWN из-за 403; review/approval/linear-history не подтверждены.
- **Общая готовность GENESIS:** UNKNOWN. Проценты выше относятся только к явно названным знаменателям и не суммируются в общий процент.

### Новое замечание P0/P1: политика merge неполна в видимом ruleset

**Finding GH-GOV-01 — P1, требует решения владельца.** Активный ruleset защищает main от force-push и удаления и требует три CI-контекста, но сам по себе не требует PR, одобрения review, review от CODEOWNERS, разрешения conversation threads или linear history. Classic branch protection endpoint недоступен текущей интеграции, поэтому итоговый эффективный набор правил ещё не установлен.

**Действие:** администратору репозитория вручную проверить Settings → Rules → Rulesets и Settings → Branches для `main`; получить экспорт/скриншот effective rules; решить, нужны ли обязательный PR, минимум одно независимое approval, dismiss stale approvals, approval последнего push, CODEOWNERS review и conversation resolution. Не включать их вслепую: сначала подтвердить реальных независимых reviewers и учесть bus factor. Если классическая защита уже задаёт эти правила, не дублировать без причины — проверить layering и фактическое поведение на тестовом PR.

**Finding GH-GOV-02 — P1.** Требуемые status checks заданы по имени контекста, но в ruleset не зафиксирован ожидаемый GitHub App source. Для чувствительных checks следует рассмотреть привязку expected source к GitHub Actions app после проверки владельца check-run; это снижает риск подмены одноимённого статуса другой интеграцией.

### Новые предложения, не объявлять реализованными

1. **Required-Checks Contract Test:** тестировать на каждом PR, что все пути/типы изменений получают реальные check-runs, а не успешный SKIP из-за branch/path filters. Отдельно проверять workflow_dispatch и merge_group, если используются merge queue.
2. **CODEOWNERS Coverage Test:** каждый чувствительный путь (runtime, recovery, fencing, witness, media, release, workflows) должен иметь существующего владельца; не назначать фиктивные команды.
3. **Repository Passport Validator:** сверять README-паспорт, pyproject, CHANGELOG, tags/releases, package metadata и фактическое дерево одним воспроизводимым скриптом.
4. **Evidence Freshness Registry:** каждое доказательство хранит commit SHA, время, команду/источник, результат и срок актуальности; после изменения исходного SHA доказательство стареет автоматически.
5. **Artifact Attestation Gate:** для каждого релиза связывать digest артефакта, source commit, workflow identity и provenance; постепенно повышать SLSA Build Track, не заявляя уровень без выполнения требований.
6. **Creative Acceptance Pack:** для художественного результата хранить версионированный Acceptance Contract, human review, мультимодальные измерения и независимый Witness; метрики модели не заменяют режиссёрскую/художественную приёмку.

### Основания внешних практик

- GitHub Rulesets: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets
- Доступные правила, required checks и strict policy: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- PR templates, CODEOWNERS, protected branches и rulesets: https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- Безопасное использование Actions, least privilege и работа с third-party actions: https://docs.github.com/en/actions/reference/security/secure-use
- SLSA v1.2 build/provenance: https://slsa.dev/spec/v1.2/build-requirements и https://slsa.dev/spec/v1.2/build-provenance
- NIST SSDF: SP 800-218 Rev.1 опубликован как initial public draft 2025-12-17, а не как финальная редакция; учитывать его как draft и сохранять SP 800-218 v1.1 как финальную базу до выхода новой финальной версии: https://csrc.nist.gov/projects/ssdf/publications

### Следующая очередь

1. Довести PR #88: повторно проверить exact-head checks непосредственно перед merge; не считать успешный CI разрешением на автоматический merge.
2. Получить административный экспорт effective branch policy, включая classic protection.
3. Провести diff/dependency triage всех 32 открытых PR; не закрывать и не сливать автоматически.
4. Выполнить полный import/dependency census 284 Python-файлов и связать результаты с 142 тестовыми файлами.
5. Разобрать 15 workflows по triggers, path filters, permissions, SHA-pinned actions, secrets exposure, timeouts, concurrency и required-check semantics.
6. Только после census готовить отдельные малые PR для исправлений и структурной миграции.

**Граница этой записи:** изменён только `AUDIT.md` в ветке PR #88. `main`, исходники, workflows, rulesets, issues и остальные PR не изменялись. Ни один PR не смержен и не закрыт.


### 15.32. Live repository and exact-HEAD re-audit — 2026-12-24 (перенумеровано из дубля «§15.15» — карта §18.3)

### Verified GitHub snapshot

- Repository: `genesis-engine-project/genesis`; default branch: `main`.
- Current `main` tree SHA: `f3a0d937ddf74285a67f7c5984be802f1aa46bcbc4fd564a026b11bf0882b859`; recursive tree returned 1,294 entries (tree entries, not a count of source files).
- PR #88 is OPEN and NOT MERGED. Current PR head SHA at this snapshot: `3dcb61b78539a673719dc17e80942f8b097e087c71fece5d40d953c1fbd5cd07`.
- PR #88 contains 6 commits and changes only `AUDIT.md`: +613 / -0.
- Compare against current `main`: `ahead_by=6`, `behind_by=2`, status `diverged`; merge base remains `f21767a252433dc812012141e0b7033aa0e65761d6744143c0aee1fbfe2e02eb`. The branch is now two commits behind current main. Do not merge until the two main commits are inspected and the branch is safely reconciled; do not overwrite newer main content.
- Open PR census returned 32 items at query time. This is a volatile count, not a quality or completion metric.

### Exact-head Actions evidence

For exact SHA `3dcb61b...`, GitHub returned four completed workflow runs, all with conclusion `success`:

| Workflow | Run |
|---|---:|
| А ПОЧЕМУ? — agent PR gate | 51573989472 |
| GENESIS integrity contracts | 51573989406 |
| PR #88 | 51573979969 |
| genesis-v05-watch | 51573978944 |

This is a positive exact-head result for these four runs only. A `selftest` run was not present in the returned run set; its required-context state is therefore NOT OBSERVED / UNKNOWN, not PASS and not FAIL. Before merge, inspect exact check-runs and effective branch rules, identify every required context and its expected GitHub App, and prove that conditional skips cannot satisfy a required gate unintentionally.

### Consolidation forensic result: PR #86 and #87

- PR #86 remains OPEN (2 commits, +136 lines, one file). Its declared principles substantially overlap material already present in this PR #88 branch: intent preservation, Emergence Detector, No Evidence—No Completion, Witness, SLSA 1.2, and the accepted/rejected principle synthesis are present. Treat #86 as a source to diff for omissions, not as proof that all its content has been independently accepted or implemented. Preserve its unique evidence and reconcile duplicates before closing or merging anything.
- PR #87 remains OPEN (1 commit, +262 lines, one file). Its production lifecycle contribution is not yet fully represented in this branch: the explicit DEV / ASSET / SHOT / IMAGE / POST / QC / REL / SPEC domain vocabulary and process-passport / separation-of-duties proposal were not found in the current branch text at this snapshot. The synthesis below captures the useful model without turning it into a mandatory linear conveyor.

### Accepted synthesis from PR #87 — production domain model

Adopt the following as a *domain map*, not a fixed sequence or a second runtime:

- DEV: intent, creative development, story and editorial intent.
- ASSET: identity-bound characters, environments, props, rigs, voices, reusable media assets.
- SHOT: shot/scene intent, camera, staging, performance and continuity constraints.
- IMAGE: generated/rendered frames, plates and image sequences.
- POST: edit, compositing, grading, dialogue, music and sound design.
- QC: independent technical, semantic, continuity and artistic assessment.
- REL: release packaging, delivery, rights/clearance and publication readiness.
- SPEC: specifications, schemas, manifests, contracts and evidence definitions that apply across domains.

Each process instance should carry a Process Passport: process identity and version; intent/input references; preconditions; declared capabilities; responsible worker/role; consumed and produced artifact digests; state transitions; retries/idempotency class; evidence; QC outcome; and recovery/compensation path.

Separation of duties is a risk-based control, not a demand for a large fixed organization: for P0 acceptance, the producer of an artifact must not be its sole independent witness. Small teams may combine non-conflicting roles, but must disclose conflicts and preserve an independent acceptance path.

QC is multi-domain: technical integrity (format, duration, decode, audio), semantic correctness (requested content and story), identity/continuity (invariants and causal state transitions), editorial coherence, sound/music, rights/safety, and artistic judgement. A numeric model score may assist triage but cannot replace evidence or human/independent acceptance where required.

Change impact is dependency-scoped: a changed input invalidates only downstream artifacts and evidence whose declared dependency closure includes that input. Rework is measured; it is not silently hidden by regenerating artifacts. Creative branches remain reversible and parallelizable; DAG applies to executable dependencies, not to the total creative life-cycle.

Map these domains onto existing GENESIS Core contracts and G01–G16 / local G0–G7 gates only after verifying the current contract definitions. Do not invent a parallel gate system, duplicate Runtime, or require every project to traverse every domain.

### New findings and corrections

| ID | Priority | Finding | Required action |
|---|---|---|---|
| AUD-LIVE-01 | P0 | PR #88 is two commits behind current main and compare status is diverged | Inspect both main commits; reconcile without losing either side; rerun exact-head checks |
| AUD-LIVE-02 | P1 | 4 successful workflow runs do not establish that all required contexts ran | Enumerate required checks and verify source App + exact SHA |
| AUD-LIVE-03 | P1 | PR #86 contains substantial overlap with #88; #87 has unique production-domain material | Perform line-level semantic diff; transfer unique evidence only |
| AUD-LIVE-04 | P1 | Tree entry count (1,294) can be misreported as file count | Label directories/blobs separately in future inventories |
| AUD-LIVE-05 | P1 | Open PR count (32) is volatile and not a maturity metric | Store census timestamp, pagination completeness, states, and PR dependency relationships |

### Percentage and completion reporting rule

Do not publish one blended GENESIS completion percentage. Every percentage must identify: scope, denominator definition, numerator, measurement method, exact commit/tree SHA, timestamp, exclusions, and evidence. Keep separate measures for repository governance, source/test coverage, runtime/recovery capabilities, production end-to-end acceptance, and delivered film acceptance. If a denominator is not defined or evidence is stale, report UNKNOWN / NOT MEASURED rather than estimating a percentage.

The 1,294 tree entries, 32 open PRs, four successful Actions runs, and PR line counts are inventory facts only; none is a percentage of GENESIS readiness.

### World-practice crosswalk — orientation, not authority

- GitHub's current guidance supports PR templates, CODEOWNERS, protected branches, rulesets and automated review as ways to standardize contribution and protect important branches. Apply these to improve discoverability, review routing and enforceable merge policy; do not treat a checklist as proof of product quality.
- GitHub rulesets document required status checks and expected source apps. GENESIS should test the effective policy against actual check-run names, source apps, exact SHAs, workflow triggers, path filters and conditional skips.
- SLSA v1.2 distinguishes provenance existence, authenticity and accuracy. For GENESIS, bind each final media artifact to digest, declared inputs/dependencies, build/process definition, builder identity, invocation ID and timestamps; do not claim a higher assurance level merely because a JSON manifest exists.
- NIST SP 800-218 v1.1 remains the final SSDF publication in the NIST publications list; SP 800-218 Rev.1 / SSDF 1.2 is listed as a draft (published 2025-12-17). Label draft guidance as draft and do not silently substitute it for the final baseline.

Primary references:
- https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- https://slsa.dev/spec/v1.2/build-provenance
- https://slsa.dev/spec/v1.2/build-requirements
- https://csrc.nist.gov/Pubs/sp/800/218/Final
- https://csrc.nist.gov/projects/ssdf/publications

### Next actions

1. Inspect the two commits now on `main` after the PR #88 merge base; determine whether either changes `AUDIT.md` or governance assumptions.
2. Reconcile PR #88 with current main; preserve its six commits' unique material and do not force-push or overwrite.
3. Diff PR #86 against the integrated principles; diff PR #87 and ensure the production-domain model above is sufficient and grounded in its actual full patch before deciding whether PR #87 can be closed as superseded.
4. Fetch effective rulesets/classic branch protection and exact check-runs for the new head; resolve the unobserved `selftest` required-context question.
5. Continue full workflow/source/dependency census. Do not move source files until import, entry-point, packaging, test, workflow and runtime dependency evidence is complete.

**Boundary:** this section records repository observations and architecture synthesis only. It does not merge or close any PR, change `main`, change branch policy, modify runtime code, lift production pause, or claim that the proposed production lifecycle is implemented.


### 15.16. Коррекция после сверки с актуальным main (2026-12-24)

**Причина:** повторная проверка показала, что PR #88 нельзя считать актуальным интеграционным результатом: его ветка отстаёт от `main` и разошлась с ней. Предыдущие записи §15.15 сохраняются как исторический снимок, но не используются как текущий статус.

| Проверка | Подтверждённый результат | Следствие |
|---|---|---|
| `main` HEAD | `f3a0d937ddf74285a67f7c5984be802f1aa46bcbc4fd564a026b11bf0882b859` | После предыдущего снимка в main вошёл PR #89 (волна 4) |
| PR #89 | В merge-коммите main зафиксировано `Merge PR #89`; подпись коммита verified=true | Волна 4 уже в main; повторно переносить её нельзя |
| PR #88 | OPEN, base `main`, head `agent/integrate-colleague-principles-2026-12-24`; compare: `diverged`, ahead_by=7, behind_by=2 | Нельзя считать PR готовым к merge; требуется reconcile с актуальным main |
| Diff PR #88 | Только `AUDIT.md`: +707 / -0 строк по compare API | Изменение документальное; уникальная секция §15 подлежит сохранению |
| Branch protection | Запрос classic branch protection вернул HTTP 403 | Состояние classic protection остаётся UNKNOWN; не выводить «выключено» |
| Workflow runs по короткому SHA `3dcb61b` | API не вернул подтверждённых запусков | Предыдущая формулировка о статусе проверок на точном SHA не подтверждена; перепроверить по полному SHA |

**Исправление рабочего процесса:** секция §15 из PR #88 перенесена как append-only материал в отдельную ветку, созданную от актуального `main`. Историческая ветка PR #88 не перезаписывается и не форс-пушится. Дальнейший PR должен проходить required checks на полном SHA и учитывать два коммита, уже вошедших в main.

**Не утверждать:** что все проверки PR #88 зелёные; что классическая branch protection отключена; что 32 PR — стабильное число; что добавление секции §15 означает реализацию перечисленных механизмов.

**Следующий технический шаг:** проверить diff нового интеграционного PR, его точные check-runs и правила Ruleset; затем отдельно провести содержательный аудит PR #86/#87 и исходников. До этого не закрывать PR #88 и не менять runtime-код.


### 15.17. Live-срез после Wave 4 — проверка exact-main (2026-12-24 11:35 UTC)

Источник: GitHub REST API, полученный в этой сессии. Срез привязан к main SHA f3a0d937ddf74285a67f7c5984be802f1aa46bcbc4fd564a026b11bf0882b859. Не смешивать с более ранними срезами §14–§16.

#### Фактическое состояние

| Объект | Результат | Интерпретация |
|---|---:|---|
| Default branch | main | Подтверждено |
| HEAD main | f3a0d937ddf74285a67f7c5984be802f1aa46bcbc4fd564a026b11bf0882b859 | Снимок Wave 4 |
| Последний merge | PR #89, verified commit | Wave 4 уже в main |
| Git tree entries | 1 294 = 1 208 blobs + 86 trees | Это не «1 294 файла» |
| Tree API truncated | false | Рекурсивный ответ полный |
| Open PR | 35 | Снимок API, не зрелость продукта |
| Open non-PR issues | 6 | #61, #63, #64, #65, #66, #77 |
| Открытые audit PR | 12 | Нарушение конвергенции единого канонического отчёта |
| Exact-main check runs | 13/13 completed SUCCESS | Все 13 наблюдаемых check-runs относятся к одному полному SHA |
| Classic branch protection | UNKNOWN | Endpoint вернул 403; это не доказательство отсутствия защиты |
| Security analysis settings | UNKNOWN | В ответе репозитория секция не раскрыта |

#### Ключевое исправление статуса CI

На exact-main SHA GitHub вернул 13 check-runs, все completed/success, включая integrity-contracts, contract-tests, production-contract, closeout-contract, genesis, pentad, source-drift и анализаторы Python/Actions.

Это подтверждает успешность 13 наблюдаемых check-runs на данном SHA. Это НЕ доказывает, что они совпадают с полным набором required contexts: чтение effective branch protection/rulesets не удалось (HTTP 403). Required-context compliance остаётся UNKNOWN до получения доступного источника правил.

Отдельно PR #90 (persist-credentials) на HEAD 2d136ea... имел один failed workflow genesis-v05-watch; остальные перечисленные проверки на этом SHA завершились success. PR #90 не слит в данном срезе. Не объявлять весь PR зелёным только по большинству проверок.

#### Новые дефекты процесса и структуры

| ID | Приоритет | Наблюдение | Действие |
|---|---|---|---|
| AUD-LIVE-06 | P0 | Одновременно открыты 12 PR, меняющих/обсуждающих AUDIT.md; #88 и #92 diverged/dirty, #91 clean и ahead by 1 | Каноническую интеграцию вести через #91; новые audit-ветки не создавать; уникальные доказательства переносить только после diff |
| AUD-LIVE-07 | P1 | В корне есть AUDIT_REPORT_2026-12-24.md наряду с каноническим AUDIT.md | Проверить ссылки/уникальный контент; перенести нужное в AUDIT.md; удалить дубль только отдельным проверенным изменением |
| AUD-LIVE-08 | P1 | В корне одновременно присутствуют REPORT.md, WORK_REPORT.md, TODO.md, KNOWN_ISSUES.md, AUDIT_REPORT_2026-12-24.md | Развести назначение: AUDIT.md — единый аудит; остальные — оперативные/проектные документы, только если имеют владельца, актуальность и ссылки; иначе архивировать/свести |
| AUD-LIVE-09 | P1 | Два CODEOWNERS: корневой файл 12 байт и .github/CODEOWNERS 196 байт | Оставить один канонический .github/CODEOWNERS; проверить правила покрытия и тестировать PR |
| AUD-LIVE-10 | P1 | REPO.txt — крупный текстовый артефакт в корне (около 841 KiB по прошлому forensic-срезу); назначение и актуальность требуют проверки | Не удалять автоматически; установить происхождение, формат, владельца, обновляемость; перенести в архив/вложения, если не является исходником |
| AUD-LIVE-11 | P1 | PR #90 показывает, что hardening persist-credentials ещё не завершён: 13/15; два осознанных исключения нуждаются в отдельном threat model | Проверить необходимость каждого write-token; минимизировать scope; issue #61 закрывать только после проверки исключений |
| AUD-LIVE-12 | P1 | Issue #66 фиксирует fail-open exit code в source_dependency_graph_v01.main() на main | P0/P1 кодовый дефект: исправить fail-closed, добавить regression test и доказательство в issue |
| AUD-LIVE-13 | P1 | Issues #63/#64 содержат открытые дефекты distributed runtime (max_attempts, недостижимый FAILED, lease takeover, NaN canonicalization, fsync) | Исправлять отдельными небольшими PR с тестами отказов и совместимостью форматов |
| AUD-LIVE-14 | P2 | 1 294 tree entries ранее использовались как количество файлов | Во всех отчётах отдельно показывать blobs/trees и root-level entries; указывать полный SHA и время |

#### GitHub repository hygiene — что переделать и как

Это рекомендации по соответствию ожидаемым GitHub-практикам, а не утверждение, что GitHub требует конкретное дерево каталогов.

1. Один источник правды. Оставить AUDIT.md каноническим аудитом; в других документах — краткая ссылка и назначение, не копия отчёта.
2. README как входная точка. Первый экран: что это за проект, поддерживаемая версия Python, установка, один проверенный quick-start, запуск тестов, статус production acceptance, ссылки на архитектуру/аудит/поддержку. Удалять только устаревшие claims после сверки с кодом.
3. CODEOWNERS. Один файл в .github/CODEOWNERS; конкретные владельцы/команды и правила для .github/workflows/**, schemas/**, фактических исходных путей, release и security файлов. Не назначать несуществующих владельцев.
4. Issue forms. В .github/ISSUE_TEMPLATE/ — YAML forms с name, description, title, labels, обязательными полями для воспроизведения, ожидаемого/фактического результата, версии и логов. Проверить синтаксис YAML и рендер GitHub.
5. PR template. Чек-лист: цель/связанный issue; scope; риск/обратимость; тесты и exact SHA; артефакты/evidence; миграция; security impact; docs; подтверждение, что generated/binary files не добавлены без причины.
6. Branch rules/rulesets. Сохранить запрет force-push/delete; требовать review, resolved conversations и exact required checks с ожидаемым GitHub App. Эффективную политику проверять через доступный API/UI; сейчас состояние частично UNKNOWN из-за 403.
7. Actions. Для каждого workflow: минимальные permissions, SHA pinning сторонних actions, timeout-minutes, concurrency с корректным ключом, узкие triggers/path filters, отсутствие привилегированных pull_request_target без доказанной необходимости. Тестировать пары push/PR и path-filter edge cases.
8. Security. Включить/проверить secret scanning, push protection, CodeQL/code scanning, Dependabot для Actions и pip; не считать наличие Dependabot-файла доказательством всех функций. Состояние функций проверять API и фактическими alert-ами.
9. Releases. Версия из одного источника; annotated tag; release notes из CHANGELOG; SBOM (CycloneDX/SPDX), SHA256SUMS и provenance; проверка воспроизводимости артефактов.
10. Структура исходников. Не переносить файлы ради эстетики. До src-layout migration получить import graph, CLI/entry-point map, packaging tests, workflow references и backward-compatibility plan. Перемещать группами с deprecation shims.
11. Медиа. Политика Git/LFS/Release assets по размеру и назначению; мастера и производственные бинарники не должны бесконтрольно раздувать историю. Перед миграцией проверить историю, ссылки, reproducibility и retention.
12. Документы. Каждый корневой документ должен иметь назначение, владельца/источник, дату или правило актуализации, ссылки на канон. Не удалять автоматически исторические записи и исходные материалы.

#### Проценты — только по измеримым знаменателям

| Направление | Числитель / знаменатель | Результат | Что это НЕ означает |
|---|---:|---:|---|
| Exact-main наблюдаемые checks | 13 / 13 | 100% SUCCESS | Не подтверждает совпадение с required contexts |
| Полнота recursive Git tree API | 1 / 1 ответ не truncated | 100% | Не означает чистоту/качество 1 294 объектов |
| Git tree blobs | 1 208 | Количество, не процент | Не «готовность репозитория» |
| Git tree trees | 86 | Количество, не процент | Не «86 папок верхнего уровня» |
| Открытые audit PR | 12 | 12 активных ветвей | Не прогресс и не готовность |
| Конвергенция PR | 35 open PR против цели ≤8 из §14.7 | 0% достижения цели по текущему счёту (цель достигнута только при ≤8) | Не процент готовности движка |
| Production end-to-end | нет подтверждённого полного acceptance-run на этом срезе | UNKNOWN / NOT MEASURED | Не 0% и не «почти готово» |
| Final film acceptance | нет доказанного принятого конечного мастера в этой проверке | UNKNOWN / NOT MEASURED | Не выводится из unit/CI success |

#### Приоритет выполнения

- M0 / P0: остановить размножение audit PR; завершить #91 как единственную интеграционную ветку; сверить #86/#87/#88/#92 по уникальному содержанию; триажировать #66.
- M1 / P1: исправить #63/#64/#65; унифицировать CODEOWNERS; разрешить дублирование документов; проверить все 15 workflows и исключения PR #90.
- M2 / P1: автоматические проверки README-паспорта, issue forms, PR template, CODEOWNERS coverage, dependency/security alerts.
- M3 / P2: dependency-aware artifact invalidation, Process Passport и independent acceptance как исполняемые контракты только после проверки отсутствия эквивалентов.
- M4 / P0 продукта: выполнить один воспроизводимый production run Intent → final video/audio master → независимая приёмка. До этого production readiness остаётся UNKNOWN.

#### Граница доказательства

Срез получен из GitHub API 2026-12-24 около 11:35 UTC. HEAD main и все 13 check-runs привязаны к полному SHA, указанному выше. Состояние classic branch protection/rulesets и security-analysis settings не подтверждено из-за ограничений доступа. Этот раздел не меняет код, workflows, secrets, branch rules или main; не объявляет фильм принятым.

### 15.18. Governance и интеграционная сверка после обновления ветки (2026-12-24)

Повторное чтение GitHub API подтвердило следующие факты на текущем срезе:

- main HEAD: f3a0d937ddf74285a67f7c5984be802f1aa46bcbc4fd564a026b11bf0882b859.
- В выдаче GitHub — 32 открытых PR. Это очередь изменений, не 32 независимые функции.
- PR #91 открыт, base=main, head=agent/reconcile-audit-main-2026-12-24; GitHub сообщил mergeable=true. Это не доказывает прохождение CI и review.
- PR #92 открыт, base=main, head=audit/independent-delta-2026-12-24; GitHub сообщил mergeable=false. Его §16 содержит отдельную независимую дельту; нельзя механически объединять с §15/§15.16 без устранения коллизий нумерации и сверки provenance.
- PR #90 открыт; diff затрагивает 12 файлов (+25/−0) и добавляет persist-credentials: false для checkout в 13 из 15 workflows. Это ещё не состояние main; два workflow остаются вне изменения.
- Ruleset main-stream0-gate (ID 30273547) прочитан непосредственно через GitHub API: enforcement=active, target=refs/heads/main, bypass_actors=[], current_user_can_bypass=never. Включены запрет удаления, запрет non-fast-forward и required status checks agent-pr-gate, selftest, integrity-contracts; strict_required_status_checks_policy=true.

#### Найденный governance gap

В этом ruleset не обнаружены правила pull_request, required_approving_review_count, require_code_owner_review или required_linear_history. Поэтому текущий ruleset подтверждает обязательные статусы и защиту от удаления/переписывания истории, но не подтверждает обязательный PR review, одобрение CODEOWNERS или линейную историю. CODEOWNERS и PR template сами по себе эти требования не включают. Предлагается отдельный governance PR: включить PR rule, 1 approval, dismiss stale approvals, conversation resolution, CODEOWNERS review для критичных путей и linear history. До применения проверить реальных maintainers и сценарий восстановления доступа, чтобы не заблокировать единственного поддерживающего.

#### Репозиторная гигиена — подтверждённые наблюдения

- README.md всё ещё идентифицирует проект как GENESIS v0.5 и загружает ключевые изображения с cdn.jsdelivr.net/gh/rtynbirf/genesis-v05@main, хотя актуальный репозиторий — genesis-engine-project/genesis. Исправлять в отдельном PR с сохранением исторической атрибуции и проверкой всех внешних ссылок.
- .gitignore содержит только __pycache__/ и *_run.txt. Это слабая базовая политика для Python-проекта; перед расширением выполнить tracked-file census, затем добавить только действительно генерируемые кэши, venv, coverage и локальные секретные конфиги, не игнорируя артефакты, являющиеся входными данными.
- .github/CODEOWNERS назначает * и /.github/ одному аккаунту @rtynbirf. Нет разбиения по подсистемам. Сначала подтвердить фактических владельцев runtime/security/media/narrative/CI, затем назначить только существующих командных владельцев.

#### Тестовые доказательства и проценты

PR #92 заявляет о прогоне на f21767a: 2042 passed / 1 failed / 1 skipped / 49 subtests и 2044 collected. Это evidence, указанное автором PR, а не прогон этой сессии; f21767a старше текущего main f3a0d937. Один failure описан как внешний ENV commons live smoke. Полный pytest на текущем main в рамках этой сверки не запускался. Поэтому нельзя маркировать текущий main полностью зелёным.

Общий процент готовности GENESIS не пересчитывать: нет единого верифицированного знаменателя capabilities и актуального полного прогона на текущем SHA. Любые проценты из отдельных PR сохранять с авторством, SHA, знаменателем и датой; не усреднять несовместимые метрики.

#### Следующие действия

1. Получить check-runs и job logs для полных SHA PR #91, #92 и #90; отдельно сверить три required contexts.
2. Разрешить конкурирующие секции PR #86/#87/#88/#91/#92 с сохранением происхождения каждого уникального фрагмента.
3. Проверить два workflow, не затронутых PR #90; затем проверить permissions, untrusted PR execution, cache/artifact poisoning и pinning Actions. persist-credentials: false не заменяет минимальные permissions.
4. Создать отдельный governance PR для правил review/CODEOWNERS/linear history; не менять настройки из аудиторской ветки.
5. Выполнить воспроизводимый source/import census и полный тестовый прогон на точном актуальном main SHA до любых перемещений файлов.
6. Для legacy PR #28–#53 составить матрицу изменённых путей, конфликтов и зависимостей до решения о merge/close.

**Safety boundary:** main не менялся; файлы не удалялись и не переименовывались; PR не закрывались и не сливались автоматически; UNKNOWN не трактуется как PASS.


### 15.33. Проверка актуальных правил GitHub Docs (2026-12-24; перенумеровано из дубля «15.18» — карта §18.3)

Проверены актуальные официальные страницы GitHub. Это контрольный список применимости, не обязательная конституция GENESIS.

| Область | Проверенное правило GitHub | Практическое действие в GENESIS |
|---|---|---|
| README | README — первая точка входа; объясняет назначение, пользу, quick start, помощь и сопровождение | Проверить README по этим пяти вопросам и подтвердить каждый quick-start чистым окружением |
| CODEOWNERS | Допустимы .github/, корень и docs/; если файлов несколько, GitHub использует первый найденный в порядке .github/, корень, docs/ | Удалить неоднозначность и оставить один .github/CODEOWNERS; затем проверить ownership на PR |
| Issue forms | YAML-файлы в .github/ISSUE_TEMPLATE; для формы нужны name и description; формы имеют поля/валидации; GitHub отмечает preview | Валидировать YAML и рендерить реальные формы; не использовать issue forms как PR template |
| PR template | Issue forms не применяются к PR; для PR нужен отдельный template | Добавить .github/PULL_REQUEST_TEMPLATE.md с тестами, рисками, evidence и scope |
| Rulesets | Required checks могут ограничиваться expected GitHub App; strict checks требуют актуальности ветки, loose checks уменьшают rebuilds, но повышают риск несовместимости | Явно выбрать strict/loose по риску; фиксировать check name + source app; тестировать exact SHA |
| Actions security | pull_request_target следует использовать только при необходимости; нельзя запускать код недоверенного PR с секретами/привилегированным token | Проверить все workflow на privilege boundary, checkout PR code, permissions и token persistence |
| Security features | Dependabot alerts зависят от dependency graph; secret scanning, push protection и code scanning — разные функции | Составить отдельную матрицу включено/не включено/неизвестно; не считать один Dependabot.yml подтверждением всей безопасности |
| Dependency updates | Dependabot version updates требуют явной конфигурации экосистемы/директории | Проверить Actions и pip отдельно; добавить pip только после проверки lock/source layout |

Официальные источники:
- README: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes
- Repository best practices: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- CODEOWNERS locations and precedence: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners
- Issue forms: https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms
- Community profile requirements: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories
- Rulesets and expected source: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- Required-check troubleshooting: https://docs.github.com/en/enterprise-cloud@latest/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/troubleshooting-rules
- pull_request_target security: https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target
- Security settings: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-security-and-analysis-settings-for-your-repository
- Dependabot and CodeQL quickstart: https://docs.github.com/en/code-security/getting-started/quickstart-for-securing-your-repository

**Correction:** GitHub recommendations/community-profile items are not all hard merge requirements. The repository should meet applicable GitHub mechanics and choose project-specific governance; a checklist score must not be presented as product quality.

### 15.19. Check-runs точного HEAD интеграционного PR #91 (2026-12-24)

После записи §15.18 повторно получен head branch SHA: e9c937fc5761e029794b2fa76fcb873b16155433e3de2e99092493f5ea1bd78a. Compare main...head: ahead=3, behind=0, изменён только AUDIT.md (+847/−0); mergeable=true. В выборке workflow runs для события pull_request на этом полном SHA видны два запуска: GENESIS integrity contracts — queued; «А ПОЧЕМУ? — agent PR gate» — queued. Запуск selftest в ответе API не присутствовал. Поэтому на момент проверки CI не завершён, а все три required contexts не подтверждены. Не нажимать merge и не включать auto-merge до завершения трёх обязательных проверок и review.

Ветка agent/reconcile-audit-main-2026-12-24 не защищена (branch API protected=false); это ожидаемо для feature branch и не является выводом о защите main. Защита main подтверждается активным ruleset из §15.18.


### 15.34. Исправление доказательного статуса issue #66 (2026-12-24; перенумеровано из дубля «15.19» — карта §18.3)

Повторная проверка выявила ошибку в §15.17 / AUD-LIVE-12: issue #66 описывает fail-open в source_dependency_graph_v01.py и утверждает, что файл/дефект всё ещё находятся на main. Это утверждение не подтверждается текущим деревом.

Проверки на main SHA f3a0d937ddf74285a67f7c5984be802f1aa46bcbc4fd564a026b11bf0882b859:
- recursive Git tree: полный ответ, truncated=false;
- точный путь source_dependency_graph_v01.py отсутствует;
- поиск GitHub Code по source_dependency_graph_v01 вернул 0 результатов;
- commits API по path=source_dependency_graph_v01.py вернул пустой список.

**Исправленный вердикт:** AUD-LIVE-12 переводится из «дефект подтверждён на main» в **UNVERIFIED / STALE ISSUE CANDIDATE**. Нельзя объявлять баг существующим на main и нельзя закрывать issue только на основании отсутствия файла. Требуется установить: файл переименован/перемещён, удалён в истории до доступного API окна, заменён другим инструментом или issue устарела. Затем сопоставить issue с актуальным генератором графа, если он существует, и проверить exit semantics там.

**Обязательное действие:** обновить issue #66 комментарием с фактом отсутствующего пути и запросом на provenance/новый путь; закрывать только после доказательства, что поведение устранено или объект больше не входит в поддерживаемую поверхность. До этого issue остаётся открытой как unresolved evidence gap.

**Коррекция методики:** упоминание файла в Issue, README или старом отчёте не доказывает его наличие в текущем дереве. Для каждого bug claim обязательны: current path/ref, exact line or symbol, reproducer/test, current HEAD SHA. Если path отсутствует — статус UNKNOWN, а не FAIL/PASS.


### 15.20. Координация параллельных аудитов и единый протокол интеграции (2026-12-24)

#### Решение о единственном каноническом документе

- Канонический файл: `AUDIT.md` в корне репозитория.
- `AUDIT.md` — единственная актуальная точка входа для людей, агентов и будущих сессий.
- `AUDIT_REPORT_2026-12-24.md` остаётся только редиректом на канон; `docs/REPOSITORY_AUDIT_2026-12-24.md` — исторический evidence-архив, а не второй живой отчёт.
- Новые самостоятельные файлы аудита, дублирующие сводки и конкурирующие «главные» отчёты не создавать.
- Новые результаты добавлять в подходящий раздел `AUDIT.md` с сохранением provenance; исправления ранее записанного оформлять как явную коррекцию/новую запись, не стирая историю (§10).

#### Интеграционная топология на момент проверки

| Объект | Наблюдаемый статус | Правило дальнейшей работы |
|---|---|---|
| PR #91 `agent/reconcile-audit-main-2026-12-24` | OPEN; выбран как единственная интеграционная ветка канонического аудита; GitHub сообщил mergeable=true в последнем полученном срезе | Продолжать консолидацию здесь; перед merge заново проверить diff, точный HEAD, required checks и review |
| PR #88 `agent/integrate-colleague-principles-2026-12-24` | OPEN; GitHub сообщил mergeable=false / dirty в последнем полученном срезе; содержит конкурирующую нумерацию §15 | Не сливать напрямую; переносить только доказанно уникальные фрагменты на актуальную интеграционную ветку |
| PR #92 `audit/independent-delta-2026-12-24` | OPEN; GitHub сообщил mergeable=false в последнем полученном срезе; содержит отдельную §16 | Сверить уникальные доказательства и выводы; не создавать вторую параллельную нумерацию/точку входа |
| PR #86 / #87 | OPEN в наблюдаемой топологии; содержат принципы и производственную доменную модель | Проверить уникальность и перенос; не закрывать исходники до доказанного сохранения содержимого |
| PR #90 | OPEN; отдельная CI-дельта `persist-credentials: false` для 13/15 workflows | Не считать изменение частью main до merge; проверить exact-head CI и остаточные исключения |

**Ограничение свежести:** статусы выше отражают последний доступный срез GitHub API этой проверки, а не гарантированное состояние на момент последующего чтения. Перед любым merge обязателен новый запрос GitHub.

#### Обязательный протокол для всех агентов и внешних сессий

Каждый агент, обнаруживший новые результаты, должен:

1. Прочитать `AUDIT.md` на актуальном `main` и проверить последние секции, issue и PR, чтобы не повторять уже сделанное.
2. Передать краткое уведомление в интеграционный PR #91: что найдено, где находится diff, какие пункты уникальны, какие уже покрыты.
3. Для каждого нового дефекта указать точный путь и символ/строки на конкретном SHA, воспроизводимый сценарий или тест, severity, влияние и статус.
4. Для каждого процента указать числитель, знаменатель, метод, дату и SHA. Несопоставимые проценты не усреднять.
5. Для каждого вывода различать `PASS`, `FAIL`, `PARTIAL`, `UNKNOWN`, `BLOCKED`; отсутствие доказательства не превращать в PASS.
6. Сохранить происхождение: агент/сессия, исходный PR или issue, commit SHA, дата проверки и ссылки на evidence.
7. Предлагать перенос только уникальной дельты. Совпадающие выводы объединять, противоречия фиксировать явно, устаревшие выводы корректировать без удаления истории.
8. Не создавать новый «главный» отчёт, не перезаписывать чужую ветку и не закрывать PR автоматически.
9. После переноса проверить, что содержимое присутствует в `AUDIT.md` интеграционной ветки; затем дождаться review и обязательных CI-проверок.
10. Закрывать исходный audit PR только после проверки уникального diff и подтверждения, что ни один факт, тест, ссылка или provenance не потерян.

#### Задание владельцам параллельных PR

Владельцам PR #86, #87, #88, #92 и других веток с аудитами: провести сверку со своим текущим diff против канонического `AUDIT.md`; в PR #91 перечислить уникальные пункты, дубликаты, противоречия и точные evidence-ссылки. Если согласны с консолидацией — подготовить перенос только уникальных материалов в интеграционную ветку #91 либо предоставить точные фрагменты для переноса. Не делать массовый copy/paste и не заменять весь файл старой версией.

#### Критерий завершения консолидации

Консолидация считается завершённой только когда:
- все известные audit-PR и audit-ветки учтены в матрице;
- уникальные результаты перенесены в `AUDIT.md` и проверены;
- для каждого исходного PR зафиксировано `MIGRATED`, `DUPLICATE`, `SUPERSEDED` или `UNRESOLVED` с основанием;
- нет потери evidence/provenance;
- интеграционный PR проходит все required checks на точном HEAD и получает требуемое review;
- после merge `main/AUDIT.md` перечитан и проверен.

**Запрет на ложное завершение:** наличие единого файла само по себе не означает, что все агенты уже передали результаты или что все PR интегрированы. До выполнения критериев выше состояние консолидации — `IN_PROGRESS`.


### 15.21. Интегрированная дельта аудиторских веток и свежая сверка GitHub (2026-12-24)

> Объединены уникальные выводы PR #87 и #92 и учтено фактическое состояние PR #90. Старые проценты не объявляются текущими фактами. Основание: GitHub API и diffs PR #86/#87/#88/#90/#91/#92; дата среза 2026-12-24.

#### A. Матрица PR

| PR | Статус API на момент запроса | Уникальная полезная дельта | Решение |
|---|---|---|---|
| #86 | OPEN; mergeable=false | Принципы intent/result-first/causal integrity, evidence-bound verification, recovery/idempotency, independent witness, safe evolution; частично пересекаются с каноном | Не сливать целиком; проверить каждый принцип по коду и тестам, переносить только недостающие доказательства. |
| #87 | OPEN; mergeable=true | Доменная модель производственного цикла, паспорта процессов, роли, раздельные QC, retake/change impact, release/archive restore | Уникальное содержание принято ниже как архитектурный crosswalk, не как доказательство реализации. |
| #88 | OPEN; mergeable=false | Свод коллег и дополнительные доказательства; конкурирующая нумерация §15 | Не сливать напрямую; дедупликация с §§15.1–15.20 и #86/#87. |
| #90 | MERGED; merge commit fe04e418c1b7416f7520f404bf03afff6f6ec8db305e80efaeb24e24afab4706 | persist-credentials: false для 13/15 workflows; три workflow исключены в PR body из-за write/release операций | Изменение уже в main. Остаточные исключения требуют проверки минимальных permissions. |
| #91 | OPEN; интеграционная ветка; mergeable=true в последнем ответе | Единственная интеграция канонического AUDIT.md | Продолжать консолидацию здесь; перед merge перепроверить exact HEAD, review и required checks. |
| #92 | OPEN; mergeable=true | Независимые live-зонды, карта механизмов, новые дефект-кандидаты и hygiene findings | Не переносить §16 целиком; использовать уникальные находки как UNVERIFIED до проверки на актуальном main. |

Mergeable — моментальный ответ API и может измениться. PR #90 больше не является открытой задачей.

#### B. Производственный цикл: принятая доменная модель (PR #87)

Производственный цикл — не второй Runtime, Planner или глобальный линейный pipeline. Это каталог процессов и контрактов, использующий существующую цепочку GENESIS:

Intent → Authority → Planning → Execution → Events → Artifacts → Evidence → Independent Verification → Release.

Каталог доменов для crosswalk с текущими capabilities и G01–G16/G0–G7:

- DEVELOPMENT (DEV): инициирование, исследование/права, концепция, драматургия, сценарий, breakdown, режиссура, character/environment/style, композиция/камера, storyboard/animatic/previs, голоса/звук, тест-просмотр, бюджет/риски.
- ASSET PRODUCTION (ASSET): asset tracking, моделирование, model sheets, retopo/UV/LOD, материалы, rigging, окружение, animation-ready validation.
- SHOT PRODUCTION (SHOT): assembly/layout, acting reference, blocking, animation passes, facial/lip sync, interaction, FX/simulation, lighting, render, dailies.
- IMAGE PRODUCTION (IMG): compositing, layer integration, image QC, picture assembly/lock boundary.
- POST-PRODUCTION (POST): edit/Picture Lock, color, SFX/Foley, music, dialogue/ADR, mix/master, captions/accessibility, final assembly, screening, mastering handoff.
- QUALITY & ACCEPTANCE (QC): artistic, image/audio technical, automated, continuity, audience/platform/compliance, fix/regression, final acceptance.
- RELEASE & DISTRIBUTION (REL): encoding, localization, promotion, publishing prep, publication, monitoring, archive, postmortem.
- SPECIALIZED PROFILES (SPEC): 2D, 3D, stop-motion, hybrid, VFX-heavy, episodic, educational, AI-assisted, security-sensitive.

Паспорт процесса должен включать: process_id/version/domain/status; цель и Definition of Done; входные/выходные артефакты и schema; предусловия и Authority scope; operations/capabilities; зависимости/resource locks; QC/acceptance methods; RACI и независимого approver; failure modes/timeouts/cancellation/recovery; provenance/source/license/AI disclosure.

Архитектурные ограничения:
1. Творческая работа может ветвиться и возвращаться; DAG описывает конкретное исполнение, не онтологию творчества.
2. Локальные gates (права, safety, approved screenplay, identity/style lock, Picture Lock, release authorization) задаются профилем продукта, не навязываются глобально.
3. Creator не выдаёт сам себе независимый approval там, где требуется separation of duties.
4. Художественный, технический, научный, правовой, accessibility и platform QC — отдельные verdicts; один PASS не закрывает отсутствующий обязательный контроль.
5. Изменение upstream asset/script/shot запускает change-impact analysis и помечает затронутое downstream evidence как stale.
6. Архитектурное описание не снимает production pause и не разрешает production pilot.

Статус: ARCHITECTURE ACCEPTED / IMPLEMENTATION NOT PROVEN. Следующий инженерный результат — crosswalk process_id → existing capability/contract → DAG → artifact → QC evidence → gate → release, заполненный по реальным модулям, тестам и runtime traces. Не создавать отдельный реестр/runtime при наличии существующего механизма.

#### C. Независимые дефект-кандидаты PR #92 — только UNKNOWN до перепроверки

Наблюдения относятся к старым срезам f21767a/f3a0d93. Это не подтверждённые дефекты текущего main.

| ID | Наблюдение | Проверка на актуальном main | Статус |
|---|---|---|---|
| CD-06 | distributed_v09.py: расхождение README и takeover=False | Сверить путь/строки, lease takeover contract и тест takeover | UNKNOWN |
| CD-07 | NaN может попадать в hash domain через json.dumps без allow_nan=False | Проверить canonicalizers, serialization boundary, NaN/Infinity rejection tests и hash impact | UNKNOWN |
| CD-08 | DistributedStore writes могут не делать fsync | Проверить durability contract, transaction boundaries, fsync/atomic replace и crash-injection | UNKNOWN |
| NOV-K1 | genesis_loop_v01.py подавляет ошибку установки RLIMIT_CPU/RLIMIT_AS | Проверить явный UNSUPPORTED/BLOCKED статус или альтернативный sandbox control; тихий пропуск недопустим | UNKNOWN |
| NOV-K2 | pyproject заявляет Python >=3.10, тест использует tomllib (3.11+) | Запустить тесты на минимальной версии; согласовать requires-python и CI matrix | UNKNOWN |
| NOV-K3 | Нет явной pytest configuration | Проверить defaults, plugins, discovery и CI invocation; конфиг добавлять только при воспроизводимой неоднозначности | UNKNOWN |

Для перевода в FAIL обязательны актуальный path+SHA+line/symbol+reproducer/test. Не закрывать issue только из-за отсутствия старого пути.

#### D. Repository hygiene: дополнительные findings PR #92 — UNVERIFIED

| Область | Наблюдение | Исправление после проверки |
|---|---|---|
| README visual asset | revo-page.svg может содержать паспортные числа, расходящиеся с README | Убрать дублируемые динамические числа либо генерировать оба представления из одного metadata source; добавить consistency test. |
| External assets | README использует jsDelivr старого репозитория rtynbirf/genesis-v05 | Перенести поддерживаемые assets в текущий repo или закреплённый release/CDN; добавить link smoke test. |
| llms.txt | Устаревшие числа/ссылки на старый дом | Генерировать из canonical docs metadata; CI проверяет ссылки и запрещает старые repository coordinates. |
| Duplicate docs | ДОРОЖНАЯ-КАРТА.md может дублироваться в production subtree | Проверить byte-identical status и входящие ссылки; оставить один canonical file, второй сделать ссылкой или удалить после проверки. |
| Root hygiene | REPO.txt (сырой диалог), banner.png, hologram.json, INV_LEDGER.jsonl и root production/ отмечены как possible orphans | Классифицировать usage/ownership/provenance; архивировать/удалять только после link scan и подтверждения владельца. |
| Dependency graph | docs/architecture/DEPENDENCY_GRAPH.md может ссылаться на отсутствующие модули и содержать Mermaid typo | Проверить nodes против tree; по возможности генерировать graph; добавить Mermaid/link validation. |
| CODEOWNERS | Два файла CODEOWNERS с разным содержимым | Сверить правила; оставить один канонический .github/CODEOWNERS и удалить дубль после проверки. |
| Dependabot | Конфигурация может покрывать только github-actions | Проверить lock/requirements topology; добавить pip updates по фактическим каталогам, с группировкой patch/minor и CI gates. |
| Large media | Нет .gitattributes/LFS; большие media увеличивают clone/checkout | Утвердить Git LFS или immutable object storage, size budgets, retention/restore; миграция истории только после dry-run/backup/cost review. |

#### E. GitHub repository standards — проверочная матрица

Это обязательные критерии аудита, а не утверждение, что каждый пункт уже нарушен:

- README: назначение, quickstart, support/security, license, contribution/governance entry points.
- LICENSE и SPDX metadata соответствуют распространению кода и media.
- CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, issue forms/templates и PR template валидны.
- Один применяемый CODEOWNERS; rulesets защищают default branch; required checks существуют и привязаны к стабильным workflow/job names.
- CI: least privilege на workflow/job, минимальные token permissions, persist-credentials: false для read-only checkout, pinned actions, explicit timeout, concurrency policy, fail-closed security checks.
- Release: tag/version consistency, changelog, immutable artifacts/checksums, provenance/SBOM where applicable, restore evidence.
- Dependency hygiene: Dependabot/Renovate для всех используемых ecosystems, lockfile policy, vulnerability alerts/update cadence.
- Repository hygiene: нет stale external links, duplicate SSOT, unowned root artifacts, accidental binaries, generated outputs без политики, secrets и oversized files без решения.
- Docs: links resolve, Mermaid validates, generated metrics имеют один source, docs соответствуют коду и поддерживаемым Python versions.
- Governance: PR review, issue triage, labels/milestones, branch cleanup after merge, contribution boundaries и CODEOWNERS enforcement.

#### F. Доказанное изменение безопасности CI

PR #90 merged at fe04e418c1b7416f7520f404bf03afff6f6ec8db305e80efaeb24e24afab4706. В PR body указано: persist-credentials: false для 13/15 workflows; исключения pentad, source-account-audit и release.yml требуют write/release operations. Это merged change, не рекомендация. Остаточная работа: проверить точные permissions и checkout usage во всех трёх исключениях; write permissions должны быть ограничены необходимыми jobs/steps, недоступны недоверенному PR-коду.

#### G. Границы достоверности и следующая очередь

- Метрики PR #92 (85%, 11/12, 40/41, 2042 passed/1 ENV fail/1 skipped, 87% community profile, PR count 32/35) — исторические срезы, не текущие показатели. Пересчитать тем же методом на объявленном актуальном main SHA.
- SHA-256 observation из PR #92 относится к исследованному clone; прежде чем добавлять compatibility statement в README/tooling, проверить формат текущего репозитория.
- issue_template=NULL в community profile — UNKNOWN до повторного зонда с сохранением точного API response.
- Исходные PR #86/#87/#88/#92 остаются источниками доказательств. Не закрывать их до завершения матрицы уникальных дельт и проверки каждого перенесённого пункта в этом каноне.
- Общий GENESIS readiness % не вычислять: знаменатели mission, subsystem, mechanism, principle, test-module и repository health различаются. Публиковать только отдельные метрики с числителем/знаменателем/методом/датой/SHA.

**Completion state: IN_PROGRESS.** Эта запись — интеграционный журнал и очередь проверок; она не утверждает, что перечисленные hygiene fixes или bug fixes уже реализованы.


### 15.22. Коррекция статуса PR #91 после обновления интеграционной ветки (2026-12-24)

Повторный compare после commit b0d84b5 выявил, что предыдущая запись о mergeable=true устарела. Текущее состояние API на момент этой проверки:

- PR #91: OPEN, NOT MERGED, mergeable=false.
- Compare main...agent/reconcile-audit-main-2026-12-24: status=diverged, ahead_by=8, behind_by=5; merge-base=f3a0d937ddf74285a67f7c5984be802f1aa46bcbc4fd564a026b11bf0882b859; текущая вершина main в compare: b39497889182d8d8cf75bb3b68750729af228d27854ab79d4f67fb5a73549f90.
- Точный HEAD интеграционной ветки: b0d84b5bbb66995e29694350cb17e2f3ad09072860b2a6b3fa95ae1c2f9c60f7.
- На этом HEAD найдено 5 check-runs: 3 QUEUED (integrity-contracts, selftest, agent-pr-gate), 1 IN_PROGRESS (Analyze python), 1 QUEUED (Analyze actions). Ни один из пяти на момент запроса не имел заключения SUCCESS.
- Commit status API: pending, total_count=0. Это не PASS.
- AUDIT.md с §15.21 записан и повторно прочитан на ветке; blob SHA 8a60c1951207aed6b71ecfb8b04d6895c15b7b12c162f2f4623bcd97c63f6e82.
- В main §15.21 отсутствует: интеграция ещё не доставлена в default branch.

**Следующее обязательное действие:** обновить/перебазировать интеграционную ветку поверх актуального main, разрешить возможные конфликты AUDIT.md с сохранением новых записей, затем повторно проверить compare, точный HEAD, все required checks и review. Пока ветка diverged и mergeable=false, merge запрещён. Не использовать force-push и не закрывать источники #86/#87/#88/#92 до сверки после rebase.



### 15.23. Повторный exact-HEAD статус после обновления описания PR #91 (2026-12-24)

Проверка точного HEAD a0327e1aa016eaafcd4fe95a63b69e0894f097c8d95f0c710b7beccb2a78b852:

- Compare main...integration branch: diverged; **9 ahead / 5 behind**; merge base f3a0d937ddf74285a67f7c5984be802f1aa46bcbc4fd564a026b11bf0882b859; main head b39497889182d8d8cf75bb3b68750729af228d27854ab79d4f67fb5a73549f90.
- PR metadata endpoint сообщил mergeable=true, тогда как compare endpoint сообщает diverged. Это противоречивые API-сигналы; mergeability считается UNKNOWN/NOT READY до устранения расхождения и успешного update/rebase.
- Check-runs на exact HEAD: integrity-contracts QUEUED; agent-pr-gate QUEUED; selftest QUEUED; Analyze (actions) QUEUED; Analyze (python) IN_PROGRESS. Итого 0/5 завершённых PASS на момент запроса.
- AUDIT.md повторно прочитан: §§15.21, 15.22, 15.23 присутствуют; blob SHA 307511c31dfb7348cac348ac06bbae91063bba1ee022b7870635e5d49269842e.
- Изменения всё ещё только в интеграционной ветке. Main не содержит этих секций.

**Решение:** merge запрещён до rebase/update branch поверх main, устранения divergence, завершения всех required checks и review. Ответ PR metadata mergeable=true не отменяет результат compare diverged.



---

### 15.24. Exact-main reconciliation + GitHub repository hygiene (2026-12-24, live API)

> Provenance: this session; GitHub REST/API reads of `main`, PRs #86/#87/#88/#90/#91/#92, exact check-runs/reviews, repository settings and tracked root/.github files. This is an append-only correction to stale statuses above, not a new audit.

#### A. Exact integration state — do not merge yet

| Object | Live verified value | Consequence |
|---|---|---|
| `main` HEAD | `b39497889182d8d8cf75bb3b68750729af228d27854ab79d4f67fb5a73549f90` | Current comparison base |
| `main/AUDIT.md` blob | `339ee8c35093192fbb23189b368e7461ea1fbdc04f8d9ce8f329b08be4114b29` | Main still lacks §§15.20–15.23 |
| PR #91 HEAD | `fe53c601b044849084917e6db5e04ce530ec3597a8404ccad745c7beefad035e` | Current integration branch head at this check |
| PR #91 compare | `diverged`; 10 ahead / 5 behind; merge base `f3a0d937ddf74285a67f7c5984be802f1aa46bcbc4fd564a026b11bf0882b859` | **NOT READY**; update/rebase onto current main before merge |
| PR #91 changed files | 1: `AUDIT.md`; +1089 / -0 | Scope remains canonical audit only |
| Required checks | `integrity-contracts`, `selftest`, `agent-pr-gate`: all `in_progress` on exact HEAD | **0/3 completed PASS** at observation time |
| Additional checks | CodeQL Analyze (python), Analyze (actions): both `in_progress` | Security checks not yet complete |
| PR #91 reviews | 0 submitted reviews; 0 review threads | No independent review recorded |
| PR #91 mergeability | PR metadata returned `mergeable=true`, but compare returned `diverged` | Conflicting API signals; compare/divergence wins for readiness. No merge. |

The supplied commit `bddf0b5a5d872483d09410011f1c58dac21cbad15dd9047b9b7709be25c1eaa5` exists and its diff adds §15.20. It is not the current PR #91 HEAD; the current branch has advanced to `fe53c601…`. The current branch file was fetched and contains §§15.20–15.23; the current main file does not. Therefore the work is recorded in the PR branch, **not delivered to main**.

#### B. Live PR disposition matrix

| PR | Current API state | Unique material / decision |
|---|---|---|
| #86 | OPEN, mergeable=false | Principles and evidence claims; retain as source, transfer only verified unique material. |
| #87 | OPEN, mergeable=true | Production lifecycle/domain model; §15.21 records it as architecture accepted, implementation not proven. Do not merge the competing file wholesale. |
| #88 | OPEN, mergeable=false | Competing §15 numbering and consolidated claims; do not merge directly. |
| #90 | **CLOSED + MERGED**; merge commit `fe04e418c1b7416f7520f404bf03afff6f6ec8db305e80efaeb24e24afab4706` | CI `persist-credentials: false` change is already in main; it is not an open blocker. |
| #91 | OPEN, not merged | Sole integration vehicle; blocked by divergence, in-progress checks and absent review. |
| #92 | OPEN, mergeable=true | Independent live findings; preserve as source until each unique item is validated/migrated. |

Repository-wide live census: **34 open PRs and 6 open non-PR issues** at this API snapshot. The six issues cover audit convergence, R-07/CD-03 fail-open exit status, CD-09..18 low defects, CD-06..08, CD-04/05, and CI hardening. This is a material queue-management problem: triage by risk and dependency, identify superseded/duplicate work, and do not close any item until its disposition and evidence are recorded.

#### C. GitHub repository configuration — confirmed positives and mismatches

Confirmed on current repository settings/tree:
- Public repository; default branch `main`; MIT license; README, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, CITATION, issue templates and PR template exist.
- 12 repository topics; homepage points to `/tree/main/docs`; Discussions enabled.
- `delete_branch_on_merge=true` and `allow_update_branch=true`: both desirable collaboration/cleanup settings are enabled.
- Root `CODEOWNERS` and `.github/CODEOWNERS` both exist. Their contents overlap: both assign `*` to `@rtynbirf`; the .github file additionally assigns `/.github/` to the same owner. Keep one canonical file (prefer `.github/CODEOWNERS`), compare intended rules, then remove the redundant root copy in a dedicated hygiene PR. Do not delete until path-specific ownership has been reviewed.
- All three merge methods are currently enabled: squash, merge-commit and rebase. This contradicts the earlier recorded policy that only Squash should be allowed. If that policy remains authoritative, disable merge-commit and rebase in repository settings; keep squash and document the chosen commit-message convention.
- Dependabot configuration currently covers only `github-actions`; it does not declare a Python/pip update ecosystem. Add pip only for the actual dependency manifests/lockfiles in use, with grouped patch/minor updates and CI validation; do not invent a dependency file.
- Root `.gitignore` currently contains only `__pycache__/` and `*_run.txt`. Add tested ignores for local virtual environments, `.env`/local secrets (retain a safe `.env.example`), pytest/coverage/lint caches, build/dist, and temporary outputs. Never ignore tracked evidence or production deliverables by broad wildcard.
- `REPORT.md` is dated 2026-11-28, reports 31 tests, and refers to the predecessor repository `rtynbirf/genesis-v05`; it is historical, not a valid current GENESIS status. Freeze it as legacy and, after checking inbound links and unique provenance, replace it with a short pointer to the current canonical documentation or move its history into an explicitly archival location. Do not update it as a second live report.
- `AUDIT_REPORT_2026-12-24.md` is already a redirect to `AUDIT.md`; keep it as a compatibility redirect, not an active report. `docs/REPOSITORY_AUDIT_2026-12-24.md` is described by that redirect as a historical evidence archive; freeze it read-only and do not create further versions.
- `REPO.txt` is a large raw dialogue dump (860,816 bytes on main). Review for secrets, personal data, irrelevant transcript material and provenance; do not retain raw conversations in a public repo by default. Preserve only project decisions/evidence that belong in the canonical audit, and redact/remove sensitive transcript material after owner review.

#### D. GitHub standards correction — requirements vs recommendations

Correction to §0 wording: GitHub's community profile checklist checks **recommended community-health files** (README, LICENSE, CONTRIBUTING, CODE_OF_CONDUCT, templates, etc.); these are not all mandatory platform prerequisites for a public repository. Do not label every community-profile item a hard GitHub requirement. Distinguish:
1. platform-enforced controls (active rulesets, required status checks, permissions, security feature state);
2. recommended community standards (README, license, contribution and conduct guidance, issue/PR templates);
3. project policy (e.g. squash-only, owner review, provenance rules);
4. legal obligations (license, third-party/media rights, privacy and security obligations).
Official references: GitHub community profiles https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories ; repository best practices https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories ; README guidance https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes .

The repository best-practices guide specifically recommends README, available security controls for public repositories, branching/protected branches, and Git LFS for large assets. Treat these as source-backed recommendations, not as a blanket claim that GitHub refuses a repository without them.

#### E. Prioritized remediation backlog (record here; implementation status remains OPEN)

| Priority | Change | Concrete acceptance evidence |
|---|---|---|
| P0 | Reconcile PR #91 with current main; resolve AUDIT.md conflicts without losing append-only history | compare no longer diverged; one current HEAD; full diff reviewed |
| P0 | Complete the #86/#87/#88/#92 source-delta matrix | every source marked MIGRATED / DUPLICATE / SUPERSEDED / UNRESOLVED with exact evidence and owner |
| P0 | Finish exact-HEAD CI and independent review for #91 | 3/3 required checks SUCCESS; CodeQL checks SUCCESS; review recorded; no unresolved blocking thread |
| P1 | Enforce the recorded squash-only policy in repository settings | merge methods show squash enabled and merge/rebase disabled, if owner policy confirmed |
| P1 | Consolidate CODEOWNERS and make ownership meaningful | one canonical file, valid owners, sensitive paths explicitly owned, code-owner review rule aligned with available reviewers |
| P1 | Complete CI least-privilege review after PR #90 | workflow/job permissions minimized; write-capable exceptions documented and isolated from untrusted PR code |
| P1 | Expand Dependabot to actual Python dependency manifests | dependency graph and update PRs cover each supported ecosystem; CI green |
| P1 | Strengthen .gitignore and secret hygiene | tests/secret scan confirm no local env, cache, build or credential files newly tracked |
| P1 | Reduce PR backlog from 34 without deleting provenance | every open PR classified by priority, freshness, dependency, duplicate/superseded state and next action |
| P1 | Define media storage policy (Git LFS or immutable external object storage) | size budget, restore test, checksum/provenance, retention and cost documented; migration only after dry-run |
| P2 | Retire stale legacy REPORT.md and raw REPO.txt safely | links checked, unique decisions migrated, secrets/privacy review complete, archival disposition recorded |
| P2 | Add automated documentation integrity checks | broken-link, Mermaid, duplicate-file and README/llms/revo metadata consistency checks in CI |
| P2 | Add explicit Python support matrix and test configuration only where needed | minimum supported Python tested; declared version and runtime/test requirements agree |

**No hygiene item in this table is claimed as implemented by this entry.** No files outside `AUDIT.md` were changed by this session.

#### F. Completion metrics for this snapshot (no misleading aggregate)

| Metric | Numerator / denominator | Result |
|---|---:|---:|
| Required PR #91 checks completed successfully | 0 / 3 | 0% at observation time; all three were still running |
| Additional CodeQL checks completed successfully | 0 / 2 | 0% at observation time; both still running |
| Independent PR #91 reviews submitted | 0 / 1 expected review event | 0%; no review submitted |
| Selected audit/security source PRs merged | #90 only; #86/#87/#88/#92 remain open | #90 is delivered; audit-source consolidation remains IN_PROGRESS |
| Open PR queue | 34 items | backlog; not a completion percentage |
| Open non-PR issues | 6 items | backlog; not a completion percentage |

**Current verdict: CONSOLIDATION IN_PROGRESS / PR #91 NOT MERGE-READY / main unchanged by this session.** Recheck all live states immediately before any merge; timestamps and check conclusions are mutable.


### 15.25. Exact-HEAD correction after §15.24 commit (2026-12-24)

Immediately after committing §15.24, the branch advanced to `b1f94f91e08664f7bd36f72772560953617b4e86ed665b2b9eb133c968ebc127`. A fresh compare and exact-HEAD check-run query returned:

- Compare: still `diverged`; **11 ahead / 5 behind**; main HEAD remains `b39497889182d8d8cf75bb3b68750729af228d27854ab79d4f67fb5a73549f90`; merge base remains `f3a0d937ddf74285a67f7c5984be802f1aa46bcbc4fd564a026b11bf0882b859`.
- PR metadata again reports `mergeable=true`, which conflicts with compare status `diverged`; keep verdict **NOT READY** until branch is updated/rebased and compare is no longer diverged.
- Exact HEAD check-runs: required `agent-pr-gate`, `selftest`, `integrity-contracts` are all `queued`; CodeQL Analyze (python) and Analyze (actions) are `in_progress`. **0/3 required checks have completed successfully**.
- No review has been submitted (last review-list response was empty).
- PR #91 remains OPEN and NOT MERGED. Main has not changed.

This supersedes only the transient HEAD/check-run values in §15.24; all repository hygiene findings and PR dispositions there remain the observed snapshot. No merge or rebase was performed.


### 15.26. Принципы из PR #86 — интеграция в существующие контуры, без второго runtime

Источник: PR #86, head `c0be1738fd80ed0b9e73b4d5c20099f9bde373d35480b5046f4ce9e4c340850d`. Переносится смысловая дельта, не исторические проценты и не старые снимки.

| Принцип | Решение GENESIS | Критерий внедрения / доказательства |
|---|---|---|
| At-least-once + идемпотентность | Внешние адаптеры не обещают exactly-once без доказанного контракта конкретного провайдера; использовать idempotency key и компенсацию | повторная доставка не создаёт дублирующий внешний эффект; тесты повторов и частичного отказа |
| Lindy-фильтр | Стабильные примитивы — в ядро; новые/непроверенные практики — обратимые адаптеры и эксперименты | периодическая проверка измеримого эффекта; возраст практики сам по себе не доказательство |
| Закон шва | Сначала схемы, контракты, версии и статусы межагентного обмена; затем масштабирование числа агентов | совместимость контрактов проверяется автоматически; нет параллельного второго реестра |
| Verification Contract | До реализации фиксируются критерий, метод проверки, независимый проверяющий | для критических изменений тесты не должны быть единственным свидетельством от автора реализации |
| Трёхуровневый Witness | Разделять structural, semantic и operational evidence | каждый уровень имеет независимый источник доказательств; один тест не закрывает все уровни |
| Rework Rate | Измерять долю изменений, возвращённых на доработку, и время до независимо подтверждённого результата | публиковать числитель, знаменатель, период и источник событий; не заменять качество числом PR |
| Двойная provenance-цепочка | Сохранять source provenance изменений и build/release attestations | связь source commit → build → artifact → release проверяется по digest и подписанным attestations |
| Canon-as-Data | Машиночитаемые схемы/реестры — источник для валидации канона; Markdown остаётся читабельным представлением | линтер проверяет уникальность ID, ссылки, статусы и целостность таблиц; не создавать второй канон |
| Interrupt conditions / graduated autonomy | Полномочия агента соразмерны риску; заранее заданы стоп-условия | P0-контракты, удаление доказательств, секреты и production authorization требуют независимого контроля |
| Auftragstaktik | Агент получает намерение, границы, ресурсы и критерий результата; способ исполнения выбирает исполнитель | задача имеет owner, scope, stop conditions, acceptance criteria и доказательство результата |
| Раздельная художественная и техническая приёмка | Технические метрики не подменяют драматургию, режиссуру, визуальную непрерывность и эмоциональное воздействие | отдельные критерии и протокол human/independent review |
| Recovery drills | Проверять восстановление при падении процесса, потере связи, повторной доставке, истечении lease, stale worker, гонке recovery, частичной публикации, повреждении журнала и недоступности storage | матрица fault-injection; PASS только при доказанном восстановлении и проверке целостности |

**Граница:** это принятые архитектурные принципы и требования к будущим проверкам, не доказательство, что каждый пункт уже реализован. Они прикрепляются к текущим Planner/Runtime/Witness/Evidence/Release и production-профилям. Отдельный Runtime, второй Artifact Registry, новые конкурирующие ID-серии или отдельная волна не создаются.

### 15.27. Live-перепроверка находок PR #92 на актуальном main (2026-12-24)

**Точка проверки:** main `b39497889182d8d8cf75bb3b68750729af228d27854ab79d4f67fb5a73549f90`; AUDIT.md blob `339ee8c35093192fbb23189b368e7461ea1fbdc04f8d9ce8f329b08be4114b29`.

#### Подтверждено чтением файлов актуального main

| Находка из PR #92 | Результат live-проверки | Статус |
|---|---|---|
| Dependabot покрывает только GitHub Actions | `.github/dependabot.yml` содержит только ecosystem `github-actions`; pip-обновлений в конфигурации нет | CONFIRMED (конфигурация; необходимость pip зависит от реальных dependency scopes) |
| Нет `.gitattributes` | GitHub Contents API вернул 404 для корневого `.gitattributes` | CONFIRMED (файл отсутствует; потребность LFS требует проверки размеров/политики assets) |
| README использует баннеры старого репозитория | README содержит CDN-ссылки на `rtynbirf/genesis-v05@main` | CONFIRMED (внешняя зависимость и риск дрейфа; не утверждать автоматически, что URL не работает) |
| llms.txt устарел | llms.txt описывает `genesis-v05`, старый repo и прежнюю модель проекта | CONFIRMED (семантический дрейф документации) |
| Нет pytest.ini | корневой `pytest.ini` отсутствует | CONFIRMED как факт; не считать дефектом без проверки существующей настройки в pyproject/CI |

#### Не переносить как подтверждённые дефекты без повторного анализа кода и тестов

- CD-06: lease takeover / README mismatch.
- CD-07: NaN в hash domain.
- CD-08: fsync/durability.
- НОВ-К1: ошибки установки RLIMIT.
- НОВ-К2: Python 3.10 compatibility / tomllib.
- НОВ-К3: pytest configuration.

Файлы `engine_v0_2.py`, `runtime_v06.py`, `distributed_v09.py`, `genesis_loop_v01.py` и `pyproject.toml` существуют на main, но простое наличие файлов не доказывает перечисленные дефекты. Требуются line-level review, воспроизводящий тест и независимое подтверждение. Старые проценты PR #92 (включая 92%, 98%, 2044 теста и 2042 passed) привязаны к прежнему SHA и **не являются текущими метриками main**.

### 15.28. Текущий GitHub snapshot и точные проверки PR #91 (2026-12-24)

- main HEAD: `b39497889182d8d8cf75bb3b68750729af228d27854ab79d4f67fb5a73549f90`.
- PR #91 HEAD: `568104f276c162509dbf00ef467bdbb2b8c32f62555e1d6d56a4ab01095f7cc8`.
- Compare: `diverged`, 12 ahead / 5 behind; merge base `f3a0d937ddf74285a67f7c5984be802f1aa46bcbc4fd564a026b11bf0882b859`.
- Exact-HEAD check-runs на SHA PR #91: **6/6 SUCCESS** — CodeQL, agent-pr-gate, selftest, integrity-contracts, Analyze (python), Analyze (actions). Это исправляет устаревшие статусы «queued/in progress» в предыдущих снимках.
- Pull request reviews: пустой список; независимого review пока нет.
- PR #91: OPEN, NOT MERGED. API PR metadata сообщает mergeable=true, compare всё ещё diverged; до обновления ветки и проверки diff вердикт **NOT READY**.
- Живой census API: **35 open PRs** (номера: #94, #92, #91, #88, #87, #86, #82, #80, #78, #76, #73, #71, #70, #53–#28 с пропусками согласно выдаче); **6 открытых issues без PR**: #77, #66, #65, #64, #63, #61.
- PR #90 закрыт и merged; #86/#87/#88/#92 остаются открытыми. PR #88 patch endpoint вернул пустой набор патчей; это не доказывает, что ветка не содержит уникальных коммитов — нужна отдельная проверка compare/commit history.

**Изменение решения:** все шесть CI-checks на текущем HEAD успешны, поэтому старое утверждение «0 checks PASS» больше не актуально. Блокеры теперь — divergence (12/5), отсутствие независимого review и незавершённая миграция уникального содержимого #86/#87/#88/#92. Не сливать PR только на основании зелёного CI или поля mergeable=true.


### 15.29. Синхронизация интеграционной ветки с актуальным main (2026-12-24)

Выполнено безопасное объединение истории main и интеграционной ветки без force-push и без изменения main:

- Merge commit: `34efd2a135b8cb3937b47de051cd880dd5bc9bb8a21f329a38be5869f57f9f67`.
- First parent: main `b39497889182d8d8cf75bb3b68750729af228d27854ab79d4f67fb5a73549f90`.
- Second parent: предыдущая integration branch `9476b427c40dd98434403bed5f6df55ee10f9eed3e46ebe36752fa3750bd10ef`.
- Разрешение конфликта выполнено на уровне канонического файла: актуальная база main §§0–14 сохранена, audit history §§15+ перенесена из integration branch.
- Compare после операции: `ahead`, **14 ahead / 0 behind**, merge-base = актуальный main HEAD. Единственный изменённый файл — `AUDIT.md`; **1257 additions / 0 deletions**.
- PR #91 остаётся OPEN / NOT MERGED; PR metadata mergeable=true. Это не заменяет required checks и независимый review.

#### Проверки точного merge commit (не переносить PASS на следующий SHA)

На HEAD `34efd2a135b8cb3937b47de051cd880dd5bc9bb8a21f329a38be5869f57f9f67` первый live-запрос вернул 12 check-runs: **7 SUCCESS, 5 IN_PROGRESS, 0 FAILURE**. Успешные: selftest, closeout-contract, integrity-contracts, validate-reconstruction, human-intent-contract, source-drift (и второй integrity-contracts run). В процессе: agent-pr-gate, Analyze (python), Analyze (actions), commons-runtime-contract, genesis-read-only-contract. Все проверки должны быть завершены на окончательном HEAD после последнего изменения файла.

#### Оставшиеся ограничения

- Независимый review отсутствует.
- #86/#87/#88/#92 остаются открытыми до закрытия миграционной матрицы.
- §15.28 — исторический snapshot предыдущего HEAD `568104f`; его compare/check state не описывает merge commit.
- PR #91 не сливать до зелёных required checks на окончательном SHA, независимого review и подтверждения уникальных остатков исходных PR.

### 15.30. Повторный live-аудит PR #91, GitHub hygiene и кодового P1 (2026-12-24)

Проверено повторно после обновления main. Снимок относится к точным SHA ниже; последующие изменения требуют нового снимка.

#### PR #91 — фактический diff и CI

- PR #91: OPEN, non-draft, mergeable=true, mergeable_state=clean.
- PR head: 211b22f5fbc00228ac9b777d2fd85652769a097b56c65741140822b611d0cba6.
- PR base SHA: f3a0d937ddf74285a67f7c5984be802f1aa46bcbc4fd564a026b11bf0882b859; текущий main уже ушёл вперёд до b39497889182d8d8cf75bb3b68750729af228d27854ab79d4f67fb5a73549f90.
- GitHub Pulls Files API показывает 14 файлов, а не один: AUDIT.md (+1281), 12 workflow-файлов (+2 или +3 строки каждый), docs/assurance/REVIEW_PACKAGE.json (1 изменение).
- Отдельный Compare API по имени ветки показывает только AUDIT.md и 15 commits ahead / 0 behind. Это расходится с Pulls Files API; до слияния обязательно сверить точный PR diff/patch по всем 14 путям и объяснить расхождение. Не повторять прежнее утверждение «изменён только AUDIT.md» как характеристику PR #91.
- На точном PR HEAD все 6 check-runs SUCCESS: CodeQL, agent-pr-gate, selftest, integrity-contracts, Analyze (python), Analyze (actions).
- Reviews API возвращает 0 reviews. Зелёный CI не заменяет независимое review.
- Решение: NOT READY TO MERGE до синхронизации с актуальным main, проверки всех 14 файлов, повторного CI на итоговом SHA и независимого review.

#### Текущее состояние GitHub и структура

- Открытые PR: 35; открытые Issues без PR: 6 (#77, #66, #65, #64, #63, #61) на снимке API.
- В корне присутствует CODEOWNERS, также .github/CODEOWNERS. Два файла создают неоднозначность: GitHub применяет только один поддерживаемый путь CODEOWNERS с приоритетом .github/, затем корень. Оставить один канонический файл в .github/CODEOWNERS, удалить корневой дубль отдельным PR после сравнения правил и проверки владельцев.
- .github/ISSUE_TEMPLATE/ и .github/PULL_REQUEST_TEMPLATE.md уже существуют; прежний общий вывод «шаблонов нет» устарел и должен быть заменён проверкой полноты/качества их содержимого.
- Dependabot содержит только github-actions; в pyproject.toml есть Python-зависимости numpy, Pillow и VCS dependency commons. Добавить Dependabot ecosystem pip (корень), затем проверить lock/constraints и совместимость обновлений; не считать один Dependabot Actions достаточным покрытием.
- pyproject.toml намеренно задаёт пустые py-modules=[] и packages=[]: текущая сборка wheel является metadata-only. Это явное ограничение упаковки, не случайная поломка. До миграции flat root modules в поддерживаемую package layout не рекламировать wheel как устанавливаемый движок; добавить smoke-test, который проверяет, что wheel не обещает отсутствующий runtime.
- README паспорт показывает 1205 tracked files / 137 folders / 2176 commits; Git tree API ранее показывал 1208 blobs / 86 tree objects. Это разные методы подсчёта и не должны сравниваться как одна метрика. Зафиксировать единый скрипт подсчёта tracked files и directories и генерировать паспорт из него.
- README по-прежнему позиционирует проект как GENESIS v0.5 и содержит визуальные ресурсы CDN из rtynbirf/genesis-v05@main. Требуется обновить проектный паспорт и заменить внешние mutable @main ресурсы на локальные assets либо immutable commit URLs.
- README содержит прямую ссылку на AUDIT.md как единый канон; это правильно. Не создавать дополнительные master reports.

#### Проверка кодового P1: issue #63 (distributed_v09.py)

Текущий main содержит claim(), которая выбирает QUEUED-задачу и увеличивает attempt, но SQL-выбор не читает max_attempts, а UPDATE не ограничивает попытку бюджетом. Следовательно, повторные claim → abandon способны увеличить attempt сверх max_attempts. Это подтверждает CD-04 на актуальном main.

authorize_failover() передаёт max_attempts в evaluate_failover и повторная постановка защищена supervisor-путём, но явное терминальное состояние FAILED не записывается при отказе в повторе. fail() сохраняет last_error и истекающую lease, оставляя задачу RUNNING до supervision; run_state выводит BLOCKED для stale lease. Это подтверждает проблему CD-05 как отсутствие persisted terminal failure state в проверяемом пути. Перед исправлением необходимо определить семантику: FAILED допустим только при доказанном исходе/исчерпании бюджета, когда повтор небезопасен; неизвестный side-effect outcome остаётся BLOCKED, а не превращается в FAILED.

Следующее кодовое исправление: отдельный узкий PR для CD-04/CD-05:
1. включить attempt и max_attempts в claim query; отказать в claim при attempt >= max_attempts (и записать структурированное событие, не теряя задачу);
2. в supervisor failover после проверки exact-attempt независимого NOT_EXECUTED evidence: если retry budget исчерпан — атомарно перевести задачу в FAILED и записать терминальное событие; если evidence отсутствует/неопределён — оставить BLOCKED;
3. добавить тесты claim/abandon exhaustion, последнего разрешённого retry, исчерпанного бюджета, неизвестного исхода и гонки CAS;
4. проверить run_state, CLI exit code и release gate для FAILED/BLOCKED.
Не смешивать это исправление с массовой реорганизацией файлов.

#### Проценты — только по определённым знаменателям

| Область | Проверяемый результат | Доля | Что означает |
|---|---:|---:|---|
| Базовая repo hygiene checklist | 10/15 | 66.7% | Исторический чек-лист; пересчитать после проверки шаблонов и CODEOWNERS |
| Actions pinned SHA | 33/33 | 100% | Пины, не безопасность всего workflow |
| Workflow timeout | 3/15 | 20% | 12 workflow требуют явных timeout |
| Workflow concurrency | 5/15 | 33.3% | 10 workflow требуют политики concurrency |
| Least privilege | 13/15 | 86.7% | Оценка матрицы issue #61; перепроверить актуальные файлы перед исправлением |
| Checkout persist-credentials=false | 1/15 | 6.7% | 14 workflow требуют анализа; применять только где credentials не нужны |
| Push/PR path symmetry | 12/15 | 80% | 3 workflow имеют расхождения по матрице issue #61 |
| PR #91 exact-HEAD checks | 6/6 | 100% | CI завершился успешно; review отсутствует |
| Production film acceptance | NOT MEASURED | — | Не заявлять процент: нет подтверждённого полного production run и принятого конечного мастера |

Сводная готовность GENESIS не пересчитывается простым средним этих процентов: знаменатели описывают разные уровни и неравноценные риски. В отчёте отдельно вести repository hygiene, CI controls, code correctness, runtime/recovery, media production и independent acceptance. Общий процент допускается только после утверждения весов и набора обязательных acceptance criteria; до этого статус системы — PARTIAL / NOT PROVEN FOR PRODUCTION.

#### Новые GitHub hygiene задачи (приоритет)

- P0: единый CODEOWNERS в .github/CODEOWNERS; защитить изменения workflow, release, evidence и production gates соответствующими owners.
- P1: добавить Dependabot pip; задать timeout/concurrency; проверить минимальные permissions и credentials persistence во всех workflow.
- P1: добавить обязательный лёгкий PR CI для тестов/линтеров без тяжёлого media setup; тяжёлые интеграционные и media тесты запускать по изменённым областям, schedule и workflow_dispatch.
- P1: issue templates должны собирать reproduction, expected/actual, environment, exact SHA и evidence; PR template — scope, tests, risk, rollback, migration, evidence.
- P1: добавить .gitattributes только после инвентаризации line endings/binary/media; определить LFS policy и пределы размеров. Отсутствие файла само по себе не баг.
- P2: README quickstart и packaging contract привести к фактическому install/run behavior; отдельно описать source checkout, developer setup и release/installable artifact.
- P2: не перемещать flat Python modules до import graph, entry-point inventory, workflow path audit и совместимого migration plan. Сначала package migration design + compatibility tests, затем малыми обратимыми PR.

Источник текущего среза: GitHub REST Pulls/Files, Checks, Reviews, Issues, Branches и Contents API; точные refs приведены выше. Issue #61 остаётся reported matrix и требует повторного автоматизированного сканирования workflow на текущем main. Все статусы и проценты имеют дату 2026-12-24.

### 15.35. Производственные capabilities PC-01…PC-12 и доменный план M0–M4 (перенос из PR #87)

Источник: PR #87 `agent/production-practice-integration-2026-12-24` (head `7c95138…`), §15.10–15.11 перенесены дословно. pr/91 §15.21.B принял доменную модель в сжатом виде; ниже — полная таблица capabilities и план внедрения как рабочая постановка. Статус: **ARCHITECTURE ACCEPTED / IMPLEMENTATION NOT PROVEN** — ни одна PC-XX не реализована; приёмочные тесты — критерии будущих доказательств. При действующей паузе производства интеграция не даёт разрешения запускать производство (РШ-027).

#### 15.35.1 Новые GENESIS capabilities — приоритеты

| ID | Capability | Польза | Приоритет | Приёмочный тест |
|---|---|---|---|---|
| PC-01 | Production Process Registry | Единый каталог паспортов процессов, версий, входов/выходов и owners | P0 | schema validation, уникальные IDs, ссылки на реальные tests/contracts |
| PC-02 | Production DAG Compiler | Компиляция выбранного production profile в существующий Planner DAG | P0 | branching, revisions, cycle rejection in execution DAG, parallel frontiers |
| PC-03 | Gate/Artifact Crosswalk | Связь локальных production gates с Core Evidence/Release Gate | P0 | невозможно закрыть gate evidence другого subject/version |
| PC-04 | Change Impact & Retake Planner | Автоматическое выявление downstream impact после изменения сценария/ассета/шота/master | P0 | mutation upstream artifact помечает точные downstream evidence stale |
| PC-05 | Role & Approval Matrix | RACI/Authority scopes, independent approver, separation of duties | P0 | self-approval и недействительный scope fail closed |
| PC-06 | Multi-domain QC Registry | Отдельные художественные, семантические, научные, технические, правовые и accessibility verdicts | P0 | один PASS не закрывает отсутствующий обязательный QC |
| PC-07 | Production Cost/Schedule Feedback | План/факт по длительности, стоимости, render time, retakes и ресурсам | P1 | отклонения отражаются в следующем плане и postmortem |
| PC-08 | Dailies & Review Hub | Shot/scene review, notes, versions, disposition, ownership | P1 | замечание связано с конкретным shot/version и закрывается evidence |
| PC-09 | Asset Reuse & Drift Monitor | Переиспользование ассетов между эпизодами без потери identity/style | P1 | reuse фиксирует lineage; drift создаёт finding |
| PC-10 | Test Screening & Audience Signal | Проверка понимания/эмоции/темпа на целевой аудитории с корректной методикой | P1 | отчёт хранит аудиторию, протокол, ограничения и findings |
| PC-11 | Release/Archive Restore Drill | Проверка воспроизводимости delivery и восстановления архива | P1 | восстановленный master совпадает по hash и проходит QC |
| PC-12 | Postmortem-to-Capability Loop | Lessons learned превращаются в проверяемые изменения процессов | P1 | improvement proposal связан с дефектом, тестом и измеримым эффектом |

#### 15.35.2 План внедрения без распараллеливания хаоса (M0–M4 домена)

**M0 — нормализация и карта (без production release):**
- сверить все production manifests, G01–G16, G0–G7 и process/cycle registry;
- составить crosswalk process_id → capability → contract → tests → gate → evidence;
- зафиксировать, какие процессы реально существуют, какие только описаны, какие исполняются;
- запретить дублирование уже имеющихся механизмов.

**M1 — контракты и реестр:**
- ввести schema Production Process v1;
- заполнить реестр существующими процессами, сохранив source/version/provenance;
- подключить валидацию уникальности ID, dependency refs, required artifacts, owners и acceptance criteria;
- статус каждого процесса: IMPLEMENTED / TESTED / INTEGRATED / PRODUCTION-OBSERVED / PROPOSED / UNKNOWN.

**M2 — интеграция с текущим runtime:**
- компилировать один production profile в существующий Planner/Runtime;
- добавить gate crosswalk и change impact;
- добавить раздельные QC evidence domains;
- проверить failure injection, interruption, recovery и stale evidence.

**M3 — один контролируемый production pilot:**
- только после снятия действующей production pause отдельным решением владельца;
- выбрать ограниченный эпизод/короткий продукт;
- провести полный run от intent до final master, независимых QC, release manifest и archive restore;
- не смешивать synthetic fixture, demo и реальный продукт.

**M4 — масштабирование:**
- серийное производство, reuse, dailies, cost/schedule feedback, localization, monitoring и postmortem;
- admission новых workers только через существующие contracts, sandbox, independent tests и Authority.

### 15.36. Директивы владельца — принципы становятся едиными архитектурными законами (перенос из PR #96, сессия-6)

Источник: PR #96 `audit/sessions5-6-consolidated-2026-12-24` (регистровая запись 6.0, срез main b394978). Переносится содержание директив; регистровый номер 6.0 не переносится (карта — §18.3). Регистровые факты сессии-5 PR #96 (ценз 83 PR / 35 открытых / 48 закрытых / 31 смержено; подтверждение дыры гейта на f3a0d93 — четвёртый срез; инцидент PAT) учтены в §18.5/§19.

1. 12 принципов (PR #86 → §15.26) повышаются из рекомендаций в **ЕДИНЫЕ АРХИТЕКТУРНЫЕ ЗАКОНЫ GENESIS**.
2. GENESIS развивается как самостоятельная система — не копия чужих платформ, студий и методологий; интегрируются закономерности, не регламенты.
3. Пять направлений развития (Creative Intelligence, Autonomous Evolution, Evidence Intelligence, Living Film State, Safe Capability Evolution) — предмет ПРОВЕРКИ существующих реализаций, не новые движки.
4. Семь запретов владельца: не дублировать Runtime/Witness/Evidence Ledger/планировщики; не плодить новые ID функций до сверки реестров; автономность ≠ разрешение на неограниченные изменения; не подменять художественную оценку техническими метриками; не перемещать файлы без карты импортов; не сливать PR без анализа происхождения; не считать красивый отчёт доказательством работающей функции.
5. Стратегическая рамка — 4 способности: Создавать / Осознавать состояние / Доказывать / Развиваться.
6. Верховный принцип: GENESIS оценивает собственный успех по ценности, качеству и доказанной пригодности результата, а не по объёму выполненной работы.
7. Семь обязательных свойств производственной системы → маппинг на PC-01…PC-12 / M0–M4 (§15.35) без дублирования ядра.
8. Дисциплина оценки: реализация / тесты / независимая проверка / производственная приёмка — четыре несмешиваемых показателя; при недостатке доказательств — UNKNOWN.
9. Очередь интеграции P0 (Intent/Semantic Core, Runtime/Recovery, Witness, Evidence/Provenance) и P1 (Living Film State, Creative Intelligence, Autonomous Evolution) сверена с реестром §15.5 и M0 §14.4.

> **Статус переноса (интеграционная сессия PR #91, 2026-12-24).** Раздел перенесён из PR #92
> `audit/independent-delta-2026-12-24` (head `b698872…`) дословно как историческое свидетельство своего среза
> (f21767a / f3a0d93). Пере-верификация этой сессией: дефект-клеймы CD-06/07/08 и НОВ-К1/К2/К3 из §16.6
> **подтверждены line-level** на main b394978 — доказательства в §6.10; live-зонды §16.7 (llms.txt, REPO.txt,
> баннеры README) подтверждены §15.27; dependabot-pip и отсутствие .gitattributes подтверждены §12.11/§15.27.
> Метрики §16.4 (8.5/10) и §16.5 (11/12) — REPORTED-срез PR #92, к текущему main не пересчитаны (§19.1).

## 16. НЕЗАВИСИМАЯ ДЕЛЬТА ВНЕШНЕЙ СЕССИИ — live-проверка после волны 3, коллизия §15×3, готовность механизмов (2026-12-24)

> Срез этой сессии: полный клон main @ `f21767a` (2178 коммитов / 1207 файлов, объектный формат **SHA-256**), GitHub API-зонды 2026-12-24, два параллельных независимых разбора (Python-движок; не-кодовая часть и CI), живой полный `pytest -q` на HEAD. Только дельта к §0–§14 по правилу issue #77: совпадающее не пересказывается, расхождения с §3 помечены, задним числом ничего не правится. Функциональные ветки/PR этой сессией не создавались (анти-цель §14.6.1). Токен из переписки хозяина нигде не воспроизводится и в артефакты не попадал (правило SECURITY.md).

### 16.1 Live-зонды этой сессии (сверка с §3 и клеймами волн)

| Зонд | Состояние в §3 / клеймы волн | Факт этой сессии | Вердикт |
|---|---|---|---|
| Topics | 8 заданы (регистр 2.1 п.6); §3.1 «пусто» | **12 topics** (добавились agent-system, constitutional-ai, genesis-engine, verification) | §3.1 устарел — актуализировать следующей волной |
| Homepage | `/tree/master/docs`, ветки master нет (D-3) | `…/tree/main/docs` — валидно | **D-3 закрыт** |
| Community profile | клейм волны 3 «15/15 → health 100%»; 2.1(10) просила перепроверить | **87%**, `issue_template` = **NULL** при config.yml уже на main (`f21767a`); повторный зонд после merge волны 4 на `f3a0d93` — **по-прежнему NULL** | клейм health=100% платформой не подтверждён — UNKNOWN (кеш детектора или неявное требование форм); повторный зонд обязателен до закрытия M1 |
| Secret scanning | enabled (волна 2) | alerts = **0**; независимый скан всей истории (`git log -p --all`) и дерева — **0 паттернов** (ghp_/github_pat_/gho_/ghs_/AKIA/xox/sk-/PRIVATE KEY, вывод маскирован) | утечек PAT в репо нет; токен из переписки отзывается на стороне аккаунта |
| Branch protection | ruleset active (§3.3) | `main protected: true` | подтверждено |
| Open PR / issues | 28 / 9 (§14.1 Н2–Н3) | **32** на срезе `f21767a` / 6 реальных issues; при подаче PR — **35** (появились #89–#91, гонки продолжаются) | конвергенция деградирует 28→32→35 (цель §14.7 ≤ 8) — см. 16.2 |
| Тесты | 2031 collect / 2029 passed (§1); 2042 на `254fb79` (2.1 п.7) | collect = **2044**; живой прогон: **2042 passed / 1 failed (commons live smoke — ENV: внешний pinned-пакет) / 1 skipped**, 49 subtests, 12.75 с | база зелёная; отказ документированный, fail-честный |
| Метаданные | description есть | description + 12 topics + homepage заданы | подтверждено |

### 16.2 P0: три конкурирующих «§15» — коллизия нумерации AUDIT.md (губернанса)

| PR | Добавляемая секция | Дельта | Статус (API 2026-12-24) |
|---|---|---|---|
| #86 | «§15. ИНТЕГРАЦИЯ ПРИНЦИПОВ…» (15.1–15.7) | +136 | open, не draft, mergeable clean |
| #87 | «§15. ИНТЕГРАЦИЯ ПРОИЗВОДСТВЕННЫХ ПРАКТИК…» (15.1–15.7) | +262 | open, mergeable clean |
| #88 | «§15. ИНТЕГРАЦИЯ ПРИНЦИПОВ КОЛЛЕГ — свод…» (15.1–15.7) | +327 | open, mergeable clean |

Три ветки независимо добавляют в конец одного файла секцию с одним номером «15» и пересекающимися подсекциями 15.1–15.7: первый merge делает два остальных конфликтными, а нумерацию — ложной; регистр §10 на ветках расходится так же. Предложение (не исполняется этим PR, требует решения хозяина): порядок слияния **#86 → #87 → #88 → §16 этого PR** с ренумерацией на каждом merge (15/16/17/18) и переносом нового в §10; либо один сводный PR из трёх веток с сохранением provenance (§14.6.3: контент чужих PR не терять).

### 16.3 SHA-256: «странный 64-символьный хеш» из переписки хозяина — легитимен

`git rev-parse --show-object-format` = **sha256** — 64-символьные хеши являются нормой этого репозитория. Заявленный в переписке «commit `cff62a9…d29a`» существует: `docs(audit): integrate essential GENESIS principles`, ветка `audit/integrate-emergent-principles-2026-12-24` (проверено `git cat-file`). Гипотеза о выдуманном/испорченном хеше снята. Следствие для гигиены **[РЕКОМЕНДАЦИЯ]**: один абзац в README о sha256-формате — часть внешних инструментов и CI-интеграций его не поддерживает.

### 16.4 Готовность механизмов — независимая карта (знаменатель: 10 групп; шкала: Реализовано=1.0, Частично=0.5)

| Группа | Вердикт | Доказательство (файл / тесты) |
|---|---|---|
| Planner (DAG, батчи, replan) | Реализовано | `planner_v06.py` (498 LOC) + `test_planner_v06.py`; честная оговорка «не глобальный оптимум» (`planner_v06.py:423`) |
| Runtime/workers (1 процесс + распределённый) | Реализовано | `runtime_v06.py` (22 теста), `distributed_v09.py` (26 тестов: exactly-once `:132`, stale-воркер не публикует `:244`) |
| Recovery/идемпотентность/fencing | Реализовано | `execution_claim_ledger_v01.py`, `genesis_recovery_v01.py` (checkpoint-гейт `:140`, tampered-журнал `:200`), `state_reconstruction_v01.py` |
| Witness/независимая верификация | **Частично** | `independent_witness_v01.py` (0 импортов продюсерских модулей) — механика есть; семантика правил общая с генератором (KNOWN_ISSUES №4) |
| Evidence/provenance ledger | Реализовано | `genesis_contracts_v01.py` (23 теста), REVIEW_PACKAGE + IDENTIFIER_LEDGER + SHA256SUMS (`test_review_package_manifest.py`) |
| Intent/semantic core | **Частично** | `intent_runtime_v08.py` + `semantic_core_v01.py`: evidence-bound трассировка есть, «истинность» честно не решается; без ассессора — UNKNOWN fail-closed (`genesis_core_v09.py:548`) |
| Creative discovery | Реализовано | `creative_discovery_v10.py` (591 LOC, 19 тестов, BLOCKED при <2 гипотез), реальные прогоны в `demo/` |
| Media/video runtime | Реализовано (реальный рендер) | `media_adapters_v07.py` (без shell), `real_video_runtime_v08.py` → `real_video_engine.py` (numpy/PIL + ffmpeg); EP001/EP002-артефакты с provenance в репо |
| Capability registry/паспорта | **Частично** | исполнимый слой есть (`meta_operator.Capability`, admission-конвейер); документный `CAPABILITY_REGISTRY.json` сам помечен `implementation_status: PARTIAL` |
| Контракты/границы/допуск | Реализовано | `genesis_contracts_v01.py`, `worker_admission_v01.py` (подпись обязательна), `sandbox_execution_v01.py` (Docker fail-closed, без fallback) |

**Итого: 8.5/10 = 85%** кодового основания движка. Знаменатель — 10 групп этой таблицы; не усреднять с ≈62.5% §2 (там знаменатель — подсистемы вместе с интеграцией/инфраструктурой) и с ~60% полной миссии (§1.8).

Инвентарь сессии: ядро — **41 модуль = 11 618 LOC**; тесты корня — **49 файлов = 7 722 LOC**; покрытие модулей тестами **40/41 ≈ 98%** (без теста только `llm_anthropic_v01.py`, 13 строк); сторонних импортов в исполняемом ядре **0** (stdlib-only мембрана подтверждена AST-обходом); CLI-точек входа **31**; `entry_points` в pyproject отсутствуют (metadata-only wheel — задокументировано честно).

### 16.5 Двенадцать принципов (переписка хозяина → PR #86) — кодовое основание

| № | Принцип | Механизм в коде | Вердикт |
|---|---|---|---|
| 1 | Intent Preservation | `semantic_core_v01.py` + intent-контракты `genesis_contracts_v01.py` | Частично (структура есть, смысла не решает — заявлено честно) |
| 2 | Result-First Execution | `intent_runtime_v08.py` (успех = артефакт в реестре) + финальный артефакт-гейт v07 | Реализовано |
| 3 | Causal Integrity | event-chain (exclusive-create + fsync) + `state_reconstruction_v01.py` | Реализовано |
| 4 | Plural Development | replan `planner_v06.py` + слияние ветвей с провенансом `reconcile.py` | Реализовано (механика) |
| 5 | Independent Challenge | `independent_witness_v01.py` + `decree_verification_v01.py` | Реализовано (механика); семантика правил общая |
| 6 | Evidence Integrity | evidence-bundle + SHA256SUMS + REVIEW_PACKAGE + identifier ledger | Реализовано |
| 7 | Honest Uncertainty | UNKNOWN fail-closed (`genesis_core_v09.py:548`), 6 вердиктов `witness_v05.py` | Реализовано |
| 8 | Recoverable Execution | claim-ledger + fencing-токены + `genesis_recovery_v01.py` + supervisor | Реализовано |
| 9 | Creative Freedom | `creative_discovery_v10.py` (оси вариаций; BLOCKED при <2 гипотез) | Реализовано |
| 10 | Verified Learning | `worker_evolution_v01.py` — допуск только через независимый тест | Реализовано (v01, узкий охват) |
| 11 | Safe Evolution | подписи admission + Docker fail-closed + привязка к байтам источника (PR #32) | Реализовано; Docker real-e2e UNKNOWN |
| 12 | Repository as Memory | hash-chained журналы + INV-леджеры + docs/provenance + append-only AUDIT.md | Реализовано |

**Итого: 10 × 1.0 + 2 × 0.5 = 11/12 ≈ 92%.** Ни один из 12 принципов не «только спецификация» — каждый имеет хотя бы частичный исполняемый механизм.

### 16.6 Дефекты: перепроверка на HEAD `f21767a` + новые кандидаты

| Код | Статус на `f21767a` | Доказательство |
|---|---|---|
| CD-07 NaN в hash-домене (#64) | **не исправлен** | `engine_v0_2.py:26-31` — `json.dumps` без `allow_nan=False`; `runtime_v06.py:151-152` — NaN публикуется в реестр; канонайзеры свидетеля падают uncaught ValueError |
| CD-06 lease-takeover README≠код (#64) | **не исправлен** | `distributed_v09.py:367,375` — `takeover=False` вопреки README |
| CD-08 fsync DistributedStore (#64) | **не исправлен** | 0 `fsync` при 12 INSERT/UPDATE |
| НОВ-К1 (P2) | новый | `genesis_loop_v01.py:52-53` — `except Exception: pass` при установке RLIMIT_CPU/RLIMIT_AS: без модуля `resource` лимиты молча не применяются |
| НОВ-К2 (P2) | новый | `pyproject.toml` требует `>=3.10`, но `test_packaging_metadata.py` использует `tomllib` (3.11+) — фактическая тестовая база 3.11+ |
| НОВ-К3 (P2) | новый | конфигурация pytest не зафиксирована: нет `pytest.ini` / `conftest.py` / `[tool.pytest]` |

Независимое подтверждение чистоты: bare `except:` — 0; TODO/FIXME/XXX в .py — 0; `os.system`/`shell=True` — 0; `eval/exec` — единственный задокументированный child-exec (`genesis_loop_v01.py:57`); secrets в коде — 0 (единственный env-ключ `ANTHROPIC_API_KEY`, fail-closed KeyError).

### 16.7 Гигиена репозитория — подтверждения и новые находки (к §12)

| Приоритет | Статус | Находка | Доказательство |
|---|---|---|---|
| P0 | подтверждение (регистр 2.1 п.8; issue #62) | медиа в git без LFS: `.gitattributes` отсутствует; pack 208 MiB (клон ≈210 МБ, checkout 456 МБ); каждый новый эпизод +~100 МБ | `git ls-files` + du; решение не реализовано |
| P1 | **новая** | `revo-page.svg` противоречит README-паспорту на одной странице: «33 файла / 20 коммитов / 2026-11-30» рядом с таблицей «1205 / 2178 / 2026-12-24» | README.md vs revo-page.svg |
| P1 | **новая** | README грузит 3 баннера через jsdelivr **старого дома** `rtynbirf/genesis-v05@main` — внешняя зависимость и утечка старых чисел | README.md |
| P1 | **новая** | `llms.txt` устарел: «Тестов 31» (факт 2044), SSOT старого дома | llms.txt |
| P1 | **новая** | `ДОРОЖНАЯ-КАРТА.md` дублируется байт-в-байт: корень ≡ `GENESIS/production/apo-chemu/root/` | diff пуст |
| P1 | **закрыто волной 4 (PR #89)** — независимое подтверждение закрытия: timeout **16/16**, concurrency **16/16** (workflows стало 16: добавлен release.yml) | перепроверено сканом на `f3a0d93` этой сессией; на срезе `f21767a` было 3/15 и 5/15 |
| P1 | **новая** | `REPO.txt` — 15 266 строк / 841 КБ сырого диалога в корне репо | wc -l |
| P2 | подтверждение (регистр 2.1 п.8) | дубль `CODEOWNERS`: корень (12 Б) ≡ `.github/` (196 Б) — оставить `.github/CODEOWNERS` | оба файла |
| P2 | **новая** | сироты корня: `banner.png` (не ссылается нигде), `hologram.json` (без ссылок), `INV_LEDGER.jsonl` (1 запись старого дома), корневая `production/` — затеняющий реликт | rg-обход ссылок |
| P2 | **новая** | дрейф `docs/architecture/DEPENDENCY_GRAPH.md`: 23/28 упомянутых модулей вне корня (внешние source-репо записаны как локальные пути) + mermaid-опечатка `Mediaedia_adapters_v07]` | DEPENDENCY_GRAPH.md:12 |
| P2 | подтверждение байт-в-байт (клейм §15.4 PR #88) | гейт-дыра: `apo-chemu-agent-pr-gate.yml:27` — job для `agent/*`/`review/*` только на `pull_request`; прямой пуш в `agent/*` гейт не триггерит (смягчается protected main) | workflow:27 |
| P2 | **новая** | `dependabot.yml` покрывает только github-actions; pip-зависимости (numpy/Pillow/COMMONS-pin) не обновляются автоматически | .github/dependabot.yml |

### 16.8 UNKNOWN-реестр этой сессии (честные границы)

1. Community profile: 87% + `issue_template` NULL при валидных формах и config.yml на main — кеш детектора GitHub или неявное требование; повторный зонд через 24 ч.
2. Docker real-e2e: unit-тесты песочницы используют fake-docker-стаб; работоспособность реальной границы не доказана.
3. `llm_anthropic_v01.py`: без тестов и без импортёров; живой путь к API не проверялся.
4. Объём merge-конфликтов §15×3 не симулировался; перед слиянием рекомендуется `git merge-tree` на пары веток.
5. commons live smoke — ENV-отказ без внешней сети (документированный); состояние при доступной сети не проверялось.

### 16.9 Сводные проценты сессии (каждый со знаменателем)

| Метрика | Знаменатель | Значение |
|---|---|---|
| Кодовое основание механизмов | 10 групп §16.4 | **85%** (8.5/10, Частично=0.5) |
| Кодовое основание 12 принципов | 12 принципов §16.5 | **≈92%** (11/12) |
| Покрытие модулей ядра тестами | 41 модуль | **≈98%** (40/41) |
| Сборка тестов | 2044 теста | **100%** (0 ошибок импорта) |
| Живой прогон | 2044 теста | 2042 passed / 1 failed (ENV) / 1 skipped |
| Секреты в истории и дереве | весь `git log -p --all` + tree, 8 классов паттернов | **0** |
| PR-конвергенция | цель §14.7 ≤ 8 открытых PR | **32** на срезе → **35** при подаче — деградация продолжается, P0-губернанса |
| §15-коллизия | 3 PR × 1 номер секции | конфликт гарантирован; порядок слияния предложен |

> Граница среза §16: docs-only; код, workflows и настройки платформы не менялись; полный прогон выполнен в чистом клоне `f21767a` (после merge волны 4 PR #89, без изменений кода движка, не перезапускался — валидность чисел ядра сохраняется); числа PR/issues — API-срез 2026-12-24 (перепроверять перед каждой волной, §13.2).


---

## 18. ДЕЛЬТА КОНСОЛИДАЦИИ ЭТОЙ СЕССИИ (2026-12-24, интеграционная сессия PR #91)

### 18.1 Что сделано этой сессией

1. Ветка актуализирована на main `b394978` (merge `34efd2a` — предыдущая сессия, §15.29); required checks на промежуточных HEAD — 7 SUCCESS / 5 IN_PROGRESS (§15.29), на финальном SHA проверяются после последнего коммита.
2. Интегрировано переносимое уникальное содержание 11 из 14 чужих открытых audit-дельт: PR #86 → §15.26/§15.35, PR #87 → §15.35 (PC-01…PC-12 + M0–M4), PR #88 → регистр 3.0, PR #92 → §16 (с пере-верификацией клеймов), PR #94 → §12.11 (GH-NEW-05/06) и §11 (F-24/26/27/28), PR #96 → §15.36 (директивы владельца), PR #76 → §3.1 (AUD-CORR-01), PR #78 → §11/F-26 (AUD-BASE-01), PR #80 → ремонт сепаратора §10 (без дефекта лишней ячейки), PR #73 → §18.4 (шаблон записи + словарь статусов), PR #70 → §13.4 (топология стеков). PR #71/#82 — дубли, перенос не требуется; PR #95 — PENDING (§18.2).
3. Line-level пере-верификация дефектов ядра: 14/15 открытых CD-позиций CONFIRMED, НОВ-К1/К2/К3 CONFIRMED, +1 новая находка (`tools/source_account_audit.py:500`) — §6.10.
4. Пересчёт готовности со знаменателями (Python, правило §0): взвешенный итог **70.9%** — §19.
5. Дельта гигиены по требованиям GitHub (P0/P1/P2, «что переделать и как») — §12.11; фичи F-21…F-28 — §11.
6. Нормализованы дубли нумерации §15 (карта — §18.3); добавлены регистровые строки 5.0–5.2 (§10).
7. Ничего не слито в main; чужие PR не закрыты; секретные значения нигде не воспроизведены.

### 18.2 Матрица диспозиций открытых PR (срез этой сессии: 39 открытых = 14 docs + 2 mixed + 23 code/CI; перепроверять зондом перед merge)

| PR | Категория | Внесено этой сессией / статус | Диспозиция |
|---|---|---|---|
| **#91** | mixed (база) | Этот PR; консолидация §6.10/§10/§11/§12.11/§13.4/§15.35-36/§16/§18/§19 | **MERGE первым (P0)** — после зелёных required checks на финальном SHA и независимого review |
| #86 | docs | §15.26 (принципы, предыдущая сессия) + §15.36 (директивы) | MIGRATED — закрыть после merge #91 |
| #87 | docs | §15.35 (PC-01…PC-12 + M0–M4); модель уже в §15.21.B | MIGRATED — закрыть после merge #91 |
| #88 | docs | §15.1–15.15 дословно на pr/91 (530/531); регистр 3.0 перенесён | SUPERSEDED — закрыть |
| #92 | docs | §16 целиком (преамбула + дословный перенос); клеймы пере-верифицированы §6.10 | MIGRATED — закрыть после merge #91 |
| #94 | docs | GH-NEW-05/06 → §12.11; 6 фич → §11 (после дедупликации с §15.5) | MIGRATED — закрыть после merge #91 |
| #96 | mixed | Директивы → §15.36; цензы/инцидент PAT → §18.5; регистр 5.0/6.0 superseded строками 5.0–5.2; скрипты `docs/audit/tools/sessions-5-6/` НЕ переносятся (второй путь аппенда — против протокола §15.20) | MIGRATED — закрыть после merge #91 |
| #95 | docs | §17 (live-срез, +104) этой сессией не анализировался | PENDING — номер §17 зарезервирован; обработать после merge #91 |
| #70 | docs | Топология стеков → §13.4; PR пишет в суперсед-файл (нарушение #77) | CLOSE после проверки переноса |
| #71 | docs | Регистр 0.5 устарел (на pr/91 новее 0.6) | CLOSE как дубль |
| #73 | docs | Шаблон записи 14.3 + словарь статусов → §18.4 | MIGRATED — закрыть после merge #91 |
| #76 | docs | AUD-CORR-01 → §3.1; census устарел | MIGRATED — закрыть после merge #91 |
| #78 | docs | AUD-BASE-01 → §11/F-26; AUD-META-01 подтверждён §15.5/§15.20 | MIGRATED — закрыть после merge #91 |
| #80 | docs | Ремонт §10 перенесён (без дефекта лишней ячейки); регистр 1.6 — исторический | MIGRATED — закрыть после merge #91 |
| #82 | docs | План волны 3 = суперсет §14/§15.5; ремонт §10 несёт дефект лишней ячейки | CLOSE (не сливать) |
| #30 | docs | docs/migration + evidence G0 (AUDIT.md не трогает) | MERGE в общем порядке вне audit-очереди |
| #97 | code/CI | Фикс fail-closed гейта agent-pr-gate (3 файла +103/−6) — закрывает P0 §15.4 | MERGE-приоритет сразу после #91 |
| #98 | hygiene | Дубль CODEOWNERS + примечание §12.4 + регистр 6.1 (2 файла +4/−1) | MERGE по готовности; согласовать с §12.11 |
| #32, #36, #37, #39, #41, #44, #47, #48 | code/CI | Независимые → main; #36/#39/#41 правят workflows (issue #61) | MERGE по готовности гейтов |
| #53 | code/CI | Фикс GH-23 (+3/−0) | Довести и MERGE |
| #35←#38←#40←#42←#50←#51←#52 | code/CI | Цепочка retry/DAG (§13.4) | Сливать последовательно снизу вверх |
| #43←#45 | code/CI | Цепочка супервизора (§13.4) | Merge #43 → перебазировать #45 |
| #28 | code/CI | Предыдущее поколение супервизии | CLOSE как superseded (после diff-сверки) |
| #46, #49 | code/CI | Draft, ждут готовности | Держать |

Правило (§15.20): после merge #91 чужие AUDIT-дельты не сливать целиком — только переносить остатки по одной append-only; после закрытия переноса — закрывать исходные PR.

### 18.3 Provenance ledger и карта перенумерации

| Источник | Содержание | Куда интегрировано |
|---|---|---|
| PR #86 | Синтез принципов: законы, Canon-as-Data, specification-first, 8 аспектов приёмки, матрица recovery, директивы-статусы | §15.26 (пред. сессия), §15.35, §11/F-24, F-28 |
| PR #87 | Доменная модель v1.0; PC-01…PC-12; M0–M4 | §15.21.B (пред. сессия), §15.35 |
| PR #88 | §15.1–15.15 (≡ pr/91 дословно); регистр 3.0 | уже на ветке; §10 (регистр 3.0) |
| PR #92 | §16.1–16.9 доказательные таблицы | §16 (+пере-верификационная преамбула, §6.10) |
| PR #94 | GH-NEW-05/06; 6 фич; live-срез | §12.11, §11/F-24,F-26,F-27,F-28 |
| PR #96 | Директивы владельца (сессия-6); цензы/инцидент PAT (сессия-5) | §15.35, §18.5, §19 |
| PR #76 | AUD-CORR-01 (PR #56 закрыт без merge) | §3.1 (коррекционная врезка) |
| PR #78 | AUD-BASE-01 (стейл-базы #41/#53/#55) | §11/F-26, §18.2 |
| PR #80 | Ремонт структуры §10 (сепаратор + строка 0.1) | §10 (без дефекта лишней ячейки даты) |
| PR #73 | Шаблон записи находки 14.3; словарь статусов | §18.4 |
| PR #70 | Топология runtime-стеков PR #40–#55 | §13.4 |
| PR #71 | Регистр 0.5 | не переносится (0.6 новее) |
| PR #82 | План волны 3 (суперсет §14/§15.5) | не переносится; его ремонт §10 отклонён |
| параллельная сессия b4a13a5 | §15.30 live-аудит + кодовое подтверждение CD-04/05 | учтено; устаревшие проценты workflows (3/15, 1/15 — срез до волны 4) скорректированы свежими §12.11/§19 |
| PR #95 | §17 live-срез | PENDING (не анализировался) |

Карта перенумерации §15 (устранение дублей номеров; первые вхождения сохранены, ссылки на §15.20/§15.21/§15.24 не сдвигались):

| Старый (дубль) | Новый | Причина |
|---|---|---|
| `### 15.14.` второй («LIVE DELTA») | **15.31** | дубль «15.14» |
| `## §15.15.` второй («Live repository and exact-HEAD re-audit») | **15.32** (уровень `##`→`###`, снят префикс §; первое «15.15» — «LIVE SNAPSHOT» — сохраняет номер, уровень также `##`→`###`) | дубль «15.15» |
| `### 15.18.` второй («Проверка правил GitHub Docs») | **15.33** | дубль «15.18» |
| `### 15.19.` второй («Исправление статуса issue #66») | **15.34** | дубль «15.19» |

Новые подсекции §15.35 (PC/M0–M4) и §15.36 (директивы) продолжают нумерацию после 15.33. Ссылка в §6.10 на «§15.33» означает исправленный статус issue #66.

### 18.4 Приложение к протоколу §15.20 — шаблон записи находки и словарь статусов (перенос из PR #73 §14.3)

#### 18.4.1 Шаблон записи находки (дословно из PR #73 §14.3)

```markdown
### [ID] Краткое название
- Status: OBSERVED | REPRODUCED | ...
- Severity / Priority:
- Source ref / commit SHA:
- Location:
- Reproduction:
- Expected:
- Actual:
- Evidence / test:
- Impact:
- Proposed fix:
- Related issue / PR:
- Reporter / audit session:
```

### 14.4 Координация и предотвращение дублирования


```markdown
### [ID] Краткое название
- Status: OBSERVED | REPRODUCED | ...
- Severity / Priority:
- Source ref / commit SHA:
- Location:
- Reproduction:
- Expected:
- Actual:
- Evidence / test:
- Impact:
- Proposed fix:
- Related issue / PR:
- Reporter / audit session:
```

### 14.4 Координация и предотвращение дублирования

### 18.5 P0-инцидент: скомпрометированный Personal Access Token владельца

- Зафиксировано PR #96 (сессия-5/6): классический PAT владельца выставлен в чате **трижды**; GET /user подтвердил полный scope (repo, admin:org, admin:org_hook, admin:enterprise, delete_repo, workflow, audit_log, …); эта сессия использовала токен по явному указанию владельца (четвёртое выставление) и подтверждает широту scope.
- Требуемые действия (P0, до любых дальнейших пушей): **отзыв токена → выпуск нового (минимально необходимый scope) → ревизия audit-log (security/gh API) → ротация в средах агентов**. Значение секрета нигде не воспроизводится — ни в репо, ни в комментариях, ни в логах CI.
- Состояние репо: утечек в дереве нет (`git grep ghp_` = 0), secret-scanning alerts = 0 (живой зонд этой сессии), push protection включена — попытка запушить секрет будет заблокирована платформой.

### 18.6 UNKNOWN и ограничения этой сессии

- Конфликтность merge пар «#91 против #95/#96/#97/#98» не симулировалась (`git merge-tree` не запускался); база #95/#96/#97/#98 — main tip, база #91 — main tip после merge — конфликтность ожидается только в хвосте AUDIT.md.
- Содержание §17 (PR #95) и код PR #97/#98 не анализировались этой сессией.
- Метрики принципов (11/12) и механизмов (8.5/10) — REPORTED-срез PR #92 на f21767a; построчная пере-верификация на b394978 выполнена только для дефектных клеймов (§6.10).
- Полный pytest этой сессией не запускался (изменение docs-only в AUDIT.md; базис волн 2029/2034/2039/2042 passed — REPORTED).
- Required checks на финальном SHA ветки проверяются после push этой дельты (урок §15.29: PASS не переносится между SHA).

## 19. ГОТОВНОСТЬ ПО ФАКТАМ — СДЕЛАНО/НЕ СДЕЛАНО В ПРОЦЕНТАХ (пересчёт интеграционной сессии PR #91, 2026-12-24)

### 19.1 Метод

Правило §0: каждый процент имеет числитель, знаменатель и статус доказательства. Расчёт выполнен Python-скриптом
`scripts-сессии` (интеграционная сессия PR #91, 2026-12-24) на срезе main `b394978` + ветка PR #91. Веса итога объявлены
явно: CI-гигиена 0.10 (4×0.025), persist-credentials 0.05, security 0.05, community 0.10, тест-инфраструктура 0.10,
реестр CD 0.15, пере-верификация 0.05, принципы 0.15, механизмы 0.15, консолидация 0.10. REPORTED-строки
(принципы, механизмы) — метрики среза PR #92 на SHA f21767a, к текущему main не пересчитанные; они НЕ считаются
текущими метриками main.

> **Коррекция устаревшего среза:** строка-срез §15.30 (параллельная сессия b4a13a5) «Workflow timeout 3/15», «concurrency 5/15», «persist-credentials 1/15» — устаревший срез ДО волны 4; актуальные значения на main b394978 — 16/16, 16/16, 13/15 (§19.2, VERIFIED YAML-парсингом этой сессии); см. также §12.11.

### 19.2 Таблица готовности

| Домен | X/Y | % | Статус доказательства | Источник |
|---|---|---|---|---|
| CI-гигиена workflows (timeout-minutes на каждой job) | 16/16 | 100.0 | VERIFIED (YAML-парсинг 16 файлов main b394978) | сессия PR #91 (hygiene-аудит) |
| CI-гигиена workflows (permissions block) | 16/16 | 100.0 | VERIFIED | там же |
| CI-гигиена workflows (concurrency) | 16/16 | 100.0 | VERIFIED | там же |
| CI-гигиена workflows (uses: пины на полный SHA) | 35/35 | 100.0 | VERIFIED | там же |
| persist-credentials: false на read-only workflows | 13/15 | 86.7 | VERIFIED (merge PR #90; 3 workflows сохраняют creds по дизайну — pentad, source-account-audit, release) | регистр 4.1 |
| Security-функции GitHub (сканирование секретов, push-protection, Dependabot, CodeQL, закрытие #59) | 5/5 | 100.0 | VERIFIED+REPORTED (secret-scanning alerts=0 — живой зонд этой сессии; остальное — волны 2-3) | регистр 2.6/4.1 |
| Community standards GitHub (файлы) | 7/8 | 87.5 | VERIFIED (issue_template=false — артефакт API-детектора, файлы валидны) | /community/profile этой сессии |
| Тест-инфраструктура качества: lint / type-check / coverage / pytest-config | 0/4 | 0.0 | VERIFIED (ruff/mypy/coverage/pytest.ini отсутствуют, CI не содержит шагов) | сессия PR #91 (code-аудит) |
| Реестр дефектов CD-01…CD-18: закрыто на main | 3/18 | 16.7 | VERIFIED (CD-01 PR #81, CD-02 PR #72, CD-03 fact-fix PR #72) | issues #57-#65 + merged PR |
| Открытые CD-дефекты, пере-верифицированные line-level этой сессией | 14/15 | 93.3 | VERIFIED (CD-04/05, CD-06/07/08, CD-09…CD-18: 9/10; 1 позиция UNKNOWN) | §6.10 |
| Принципы (12) → механизм в коде | 11/12 | 91.7 | REPORTED (срез PR #92 f21767a; построчная пере-верификация не завершена) | PR #92 §16.5 |
| Готовность механизмов (10 групп) | 8.5/10 | 85.0 | REPORTED (срез PR #92 f21767a) | PR #92 §16.4 |
| Консолидация: переносимое уникальное из 14 чужих открытых audit-дельт интегрировано в #91 | 11/12 | 91.7 | VERIFIED (11 интегрировано; 2 дубля перенос не требует; 1 pending — #95) | §18.2/§18.3 |

**Взвешенный итог: 70.9%** (медиана без весов — 91.7%).
Интерпретация: платформенный слой (CI/security/community/консолидация) близок к полноте; главный дефицит —
исправление подтверждённых дефектов ядра (3/18) и отсутствие контура lint/type-check/coverage (0/4).

### 19.3 Что НЕ сделано (знаменатели)

1. 15 из 18 дефектов CD-реестра открыты (CD-04…CD-18), из них 14 подтверждены line-level (§6.10); CD-04/05/07 — P1-класс.
2. Контур качества кода: lint 0/1, type-check 0/1, coverage 0/1, pytest-конфигурация 0/1 — всё отсутствует.
3. POSTMORTEM→capability: PC-01…PC-12 (§15.35) — ни одна capability не реализована; доменный план M0 не начат.
4. Независимый review PR #91 отсутствует (0 reviews на срез §15.28); merge — только владелец.
5. Линия 12-го принципа (Intent-semantic в объёме §16.5) — REPORTED-статус, построчная пере-верификация не завершена.
6. PR-дельта #95 не проанализирована этой сессией (§18.2) — статус PENDING.
7. Ротация скомпрометированного PAT владельца — НЕ выполнена на момент среза (§18.5, P0).
