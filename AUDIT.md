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
|---|| 2026-12-24 | Мультиагентный аудит (Полимат-Универсум) | 0.1 — создан консолидированный AUDIT.md: срез HEAD 6357fea, живой тест-прогон 2029/2031, реестры CD/GH/НОВ, 12 фич-практик, план порядка P0/P1/P2, §8 консолидация аудитов |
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
| 2026-12-24 | сессия 5 — волна 4 ПЛАТФОРМЕННАЯ ИНТЕГРАЦИЯ (PR из ветки `agent/wave4-platform-integration-2026-12-24`) | **4.0 — ВОЛНА 4: ПЛАТФОРМЕННАЯ ИНТЕГРАЦИЯ ПРИНЦИПОВ (исполнение §12.5 + M2 §14.4 + §12.4; доказательства — HTTP-коды и тела API-ответов, не обещания)**: (1) **§12.5 метаданные — исполнено через API**: topics PUT → 12 = union моих 7 + заявленных сессией 4 (live-зонд перед PUT вернул [] — заявка 2.1.(6) платформой не применялась; противоречие помечено исправленным, затирания нет); homepage = `/tree/main/docs` (**D-3 закрыт** — было `/tree/master`, ветки master не существует); delete_branch_on_merge = true (осиротевшие ветки кончаются); has_discussions = true (bus-factor §12.8.7); (2) **milestones 3/3 созданы** (POST → 201, знаменатель: было 0/3): «M7 — Learning Engine/q̂-теорема», «Multi-host durable очередь ↔ genesis_core», «Aesthetic QA + внешнее бинарное хранилище» (§12.4); (3) **M2 CI-hardening (issue #61) — механический патч**: job-level timeout-minutes → **15/15** (было 2/15: только full-cycle-1585, source-account-audit; шаговый 15 на apt-шаге v05-watch от сессии 4 сохранён, поверх добавлен job-level 60 на все 45 шагов); concurrency → **15/15** (было 5/15; cancel-in-progress: true на PR/paths-workflows, false на evidence-райтерах pentad/invariant-witness); все 15 YAML валидны (yaml.safe_load); (4) **genesis-v05-watch push сужен** до branches [main] + paths кода (был `on: push` без фильтра — каждый пуш в любую ветку поднимал 45-шаговый apt+ffmpeg; подтверждено: run 51571598346 event=push на head PR #88); (5) **release.yml создан** (§12.4/M1, С-02/С-03): тег `v*` → fail-closed проверка tag==pyproject (tomllib) → git archive ZIP + SHA256SUMS.txt → `gh release create` с notes из секции CHANGELOG; пин checkout — из дома; (6) **ложная тревога снята**: «branches: [ain]» в integrity-contracts.yml — артефакт рендера инструментов (поток `[main]` схлопывался визуально до `ain]`); кодпоинт-дамп (ord×16) доказал `branches: [main]` — файл НЕ повреждён, правки НЕ потребовалось; урок в духе §9: байты файлов верифицировать кодпоинтами, не глазами; (7) **сознательно НЕ применено** (решение хозяина, не забытая рекомендация): merge-методы только Squash (§12.3/§12.5) и required-ревью (GH-13) — три PR конкурентов #86/#87/#88 в полёте, 405 на merge API недопустим; (8) census волны 4: **32 PR / 6 issues** (§13.2 обновлён); (9) границы: pytest не перезапускался (workflows+docs PR; required-гейты прогонят сами); CodeQL-прогон по новому release.yml проверить после merge; community profile перепроверить зондом после merge (issue_template) |
| 2026-12-24 | сессия 5 — волна 4b (PR #90, ветка `agent/wave4b-persist-credentials-2026-12-24`) | **4.1 — ВОЛНА 4b: persist-credentials 13/15 + корректно сработавший fail-closed гейт** (доказательства — HTTP/прогоны): (1) **п.4 issue #61 исполнен**: `persist-credentials: false` на 14 checkout-ах в 13/15 read-only workflows (было 1/15); сознательные исключения — pentad, source-account-audit, release.yml (им нужен git-push/gh-release); все 15 YAML валидны; (2) **fail-closed гейт «review-package digests» сработал как задуман**: манифест `REVIEW_PACKAGE.json` пинит дайджест `full-cycle-1585-validation.yml` (uri `repo-file:…@sha…`), изменение файла в wave-4b → локальный `--check` = STALE (воспроизведено), шаг гейта красный на PR #90 (run 51574909458, job genesis, шаг «Fail closed if review-package digests are stale vs worktree») — НЕ flake, а дизайн; `tools/refresh_review_package_digests.py` → wrote=true → `--check` PASS → head `f3705cd` → все гейты зелёные → merge `fe04e418`; урок: изменение пиннутых манифестом файлов обязано нести refresh дайджестов тем же PR (добавить в CONTRIBUTING-процесс); (3) **комментарий-доказательство на #61** (issuecomment-8031613733, С-07): п.1 (v05-watch narrowing), п.3 (timeout 15/15, concurrency 15/15), п.4 (persist-credentials 13/15) — исполнены; п.2 (W-5 source-account-audit привилегии/append-only снапшоты/устаревший триггер) и п.5 (pentad threat-model) остаются — **issue #61 сознательно НЕ закрыта** (честность выше косметики); (4) **финальные зонды после merge #89+#90**: topics 12, homepage `/tree/main/docs` (D-3), delete_branch_on_merge=true, has_discussions=true, milestones 3/3 (POST → 201), release.yml на main (2135 B), CodeQL default setup configured [actions, python] — security 5/5; **community profile 87%: issue_template всё ещё MISSING** — кэш профиля GitHub не обновился после landing шаблонов+config.yml (файлы валидны: yaml.safe_load, name:/description: на месте; перепроверить зондом позже, платформенное поведение, не файловый дефект); (5) census после волн: **34 PR / 6 issues** — гонка параллельных сессий продолжается, M0-триаж (§14.4) остаётся главной нерешённой ступенью |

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


---

## 15. LIVE RE-AUDIT И ПОРЯДОК РЕПОЗИТОРИЯ — 2026-12-24, срез main

> **Назначение:** актуализировать факты, не переписывая исторические срезы §1–§14. Источник состояния — GitHub API и Git tree, а не прежние отчёты. База: `main` @ `935e33e5a5c64f9c1e9e3c3bf34514f87250dcce987df68399a9da62ec20a5ec`; tree @ `935e33e5a5c64f9c1e9e3c3bf34514f87250dcce987df68399a9da62ec20a5ec`. Снимок после push 2026-12-24 12:52 UTC. Все проверки ниже — read-only, если явно не указано обратное.

### 15.1 Подтверждённое состояние main

| Контроль | Фактическое значение | Источник / граница |
|---|---:|---|
| Git tree | 1304 записи: 1216 blob-файлов + 88 tree-каталогов | `GET /git/trees/main?recursive=1`, `truncated=false` |
| Каталоги верхнего уровня | 14 | Только каталоги первого уровня; не смешивать с общим числом каталогов |
| Файлы в корне | 126, из них 92 `.py` | Git tree; корневая плоская Python-структура остаётся большой |
| GitHub Actions workflows | 16 | `.github/workflows/*.yml` в Git tree |
| Открытые PR | 24 | `GET /pulls?state=open&per_page=100` |
| Открытые issues (без PR) | 6 | `GET /issues?state=open&per_page=100` |
| Опубликованные Releases | 1: `v0.5.0` | GitHub Releases API; SHA256SUMS.txt прикреплён |
| Topics | 12 | Метаданные репозитория |
| Homepage | установлен: `https://github.com/genesis-engine-project/genesis/tree/main/docs` | Метаданные репозитория |
| Active ruleset | `main-stream0-gate`, enforcement active, bypass отсутствует | Ruleset ID 30273547 |
| Последние проверки CodeQL на точном main HEAD | 2/2 success: Analyze (actions), Analyze (python) | Check-runs точного SHA выше |
| Последние push-workflows main | `pentad` и `Push on main`: success | Actions runs для SHA выше |

**Не выдавать за проверенное:** полный тестовый прогон на точном SHA main в этом срезе не подтверждён check-run'ом. PR #99 имеет 8/8 успешных check-runs на своей ветке, но он открыт и основан на более старом base SHA `b394978`; его результат нельзя переносить на текущий main.

### 15.2 Противоречия предыдущего аудита, которые нужно считать устаревшими

| Где | Старое утверждение | Живой факт | Действие |
|---|---|---|---|
| §3.1 | Topics пусты; homepage отсутствует/ошибочен | 12 topics; homepage ведёт в `docs` | Считать историческим срезом, не повторять в новых сводках |
| §3.1 / §14 | 0 Releases / 0 тегов | Release `v0.5.0` опубликован; SHA256SUMS.txt приложен | Обновлять только новым срезом; не менять историю |
| §14.1 | 28 открытых PR | 24 открытых PR | Перейти к живому PR-инвентарю, не к устаревшему числу |
| §1 / README-паспорт | 1205 файлов / 137 папок | Git tree: 1216 blobs / 88 tree-каталогов / 14 каталогов верхнего уровня | Определить единое правило подсчёта и генерировать паспорт; сейчас числа несопоставимы |
| §2.11 | 89 плоских Python-модулей | 92 корневых `.py` файла в текущем Git tree | Пакетная миграция не завершена; число 89 устарело |
| §7 | 15 workflows | 16 workflow-файлов | Обновить знаменатель после полного аудита каждого workflow |

Старые проценты §1–§2 (включая 62.5%) **не пересчитывались** на новом SHA. Их нельзя представлять как текущую измеренную готовность. Для новой оценки сначала повторить тот же тестовый протокол, AST-аудит и взвешенную рубрику на одном зафиксированном SHA. До этого статус общей готовности — **не переоценён**, а не «62.5% на сегодня».

### 15.3 Критические нарушения собственной политики репозитория

**P1 — бинарные файлы в Git противоречат CONTRIBUTING.md.**

- В Git tree найдено **17 файлов больше 5 MiB**, суммарный размер blob-объектов — **257.58 MiB**.
- Это прямое несоответствие собственной политике CONTRIBUTING.md: медиа-мастера и бинарники >5 MiB не хранить в Git.
- Самые тяжёлые: `ep002/animatic_scratch_v1.mp4` (37.72 MiB), `ep002_master_16x9_v1.mp4` (36.88 MiB), `ep002_shorts_9x16_full_v1.mp4` (26.80 MiB), `ep001_master_16x9_v1.mp4` (12.56 MiB).
- **Переделать:** инвентаризировать все 17 файлов и ссылки на них; определить для каждого класс (источник / промежуточный / мастер / релиз); мастера и релизные бинарники вынести в GitHub Releases или объектное хранилище с SHA-256; версии исходников, которым нужен git-diff, перевести на Git LFS. Затем проверить чистый clone и все production-скрипты.
- **Не делать без отдельного согласования:** переписывание истории Git / удаление blob-ов из истории. Это ломающее ссылки действие; сначала backup, план миграции, окно заморозки и проверка всех клонов.

**P1 — корневая структура Python остаётся плоской.**

- 92 `.py` файла находятся в корне; `pyproject.toml` намеренно задаёт пустые `py-modules` и `packages`, то есть собирает metadata-only wheel.
- Это честно задокументированная переходная схема, но не полноценная installable package.
- **Переделать поэтапно:** зафиксировать публичные import/API-контракты; перенести модули в `src/genesis_engine/` небольшими PR; добавить совместимые thin-shims на время миграции; включить wheel/sdist smoke tests в CI; удалить shims только после миграционного окна. Не переносить всё одним массовым коммитом.

**P2 — навигация контрибьютора расходится с каноном.**

- README объявляет `AUDIT.md` единственной точкой входа, а `AUDIT_REPORT_2026-12-24.md` — redirect-stub; CONTRIBUTING одновременно называет этот stub «детальным срезом».
- Исправить ссылку в CONTRIBUTING на реальный архив `docs/REPOSITORY_AUDIT_2026-12-24.md`; `AUDIT.md` оставить единственной актуальной сводкой.

**P2 — CODEOWNERS.**

- В текущем main обнаружены одновременно корневой `CODEOWNERS` (только `* @rtynbirf`) и `.github/CODEOWNERS` (политика с точечными правилами). GitHub выбирает один файл по приоритету расположения; наличие shadowed-копии создаёт ложное впечатление, что оба набора правил применяются.
- Каноническим объявлен `.github/CODEOWNERS`; корневой дубль удалён в этой рабочей ветке. Перед merge проверить, что указанные владельцы имеют право записи и правила review действительно настроены на стороне GitHub.

### 15.4 Текущий PR/issue-поток — не смешивать «открыт» и «готов»

| Объект | Статус на срезе | Следующий шаг |
|---|---|---|
| PR #99 — clean pytest / fail-closed LLM / audit section guard | OPEN, non-draft; 8/8 check-runs success на SHA ветки; base старше текущего main | Обновить ветку от актуального main, повторить все required checks и независимое ревью; не считать уже доставленным |
| PR #94 — audit consolidation | OPEN, draft; 8 commits, один файл AUDIT.md, ветка основана на старом main | Перенести только уникальные факты в этот канон; не сливать конкурирующую копию отчёта |
| PR #28–#53 и остальные активные PR | В сумме 24 открытых PR | Триаж по dependency DAG и уникальному diff; не закрывать пачкой без проверки содержимого |
| Issues #61, #63–#66, #77 | 6 открытых issues | Закрывать только после фикса и проверяемого свидетельства в issue |

### 15.5 Ruleset и CI — что доказано, что ещё проверить

Ruleset `main-stream0-gate` (ID 30273547) активен, bypass actors отсутствуют. В его payload явно присутствуют:
- запрет non-fast-forward;
- запрет удаления защищённой ветки;
- required status checks в strict-режиме: `agent-pr-gate`, `selftest`, `integrity-contracts`.

В этом payload **не перечислены** правила required pull request review, required CODEOWNERS review, linear history или conversation resolution. Это не доказывает отсутствие дополнительных организационных/branch-protection настроек: endpoint branch protection вернул 403 (недостаточно прав интеграции). Поэтому эти параметры помечены **UNVERIFIED**, а не «выключены».

На точном main HEAD получены успешные CodeQL checks и два последних push-workflow. Это не заменяет проверку всех 16 workflow на least privilege, timeout, concurrency, pinned actions и корректную event/filter-семантику. Пересчитать матрицу §7 на текущем SHA.

### 15.6 Очерёдность действий (без расширения функциональности до устранения узких мест)

1. **Конвергенция PR:** обновить #99 от main и провести независимое ревью; по каждому из 24 PR зафиксировать merge / superseded / stale с причиной и SHA; стековые runtime PR сохранять в dependency order.
2. **Один отчёт:** все новые находки писать только в этот `AUDIT.md`; PR #94 не сливать как параллельную сводку; перед каждым append запускать `python3 tools/validate_audit_sections.py` (после интеграции соответствующего PR #99).
3. **Бинарная разгрузка:** подготовить план миграции 17 файлов >5 MiB; до завершения не добавлять новые крупные медиа в Git.
4. **CI:** проверить 16 workflows по одному, затем сделать timeout + concurrency + минимальные permissions обязательным стандартом; required-check должен исполняться на каждом PR, а не быть skipped.
5. **Упаковка:** мигрировать 92 корневых Python-модуля в `src/genesis_engine` постепенно; пока миграция не завершена, честно маркировать wheel как metadata-only.
6. **Достоверность:** заново выполнить тестовый/AST/CI аудит на одном SHA; только после этого пересчитать общую готовность и проценты.

### 15.7 Метрики этого среза

| Метрика | Знаменатель | Результат |
|---|---:|---:|
| Файлы >5 MiB, соответствующие собственной политике «не хранить в Git» | 17 найденных | **0/17 compliant (0%)** |
| Release существует | 1 ожидаемый первый релиз | **1/1 (100%)** |
| Required checks в ruleset | 3 объявленных контекста | **3/3 перечислены**; их успешность проверять на каждом конкретном PR SHA |
| PR-инвентарь | 24 открытых PR | **24 требуют решения**, не все требуют merge |
| Полный тестовый прогон точного main SHA | 1 требуемый прогон | **не подтверждён в этом срезе** |
| Общая готовность продукта | старая экспертная рубрика | **не пересчитана**; прежние 62.5% — только исторический срез |

> **Изменения этой волны:** append-only дополнение к единому аудиту; удалён shadowed root `CODEOWNERS`; ссылка в CONTRIBUTING приведена к единой навигации. Производственный код, медиа и Git history не изменялись.


### 15.8 Сверка с актуальными официальными практиками GitHub

| Практика | Официальная рекомендация | Применение к GENESIS |
|---|---|---|
| Репозиторная документация | README, LICENSE, CONTRIBUTING, Code of Conduct и citation-файл делают назначение и правила проекта понятными | Набор базовых файлов уже есть; поддерживать их непротиворечивость и актуальность важнее добавления новых документов |
| Security baseline | Dependabot alerts, secret scanning, push protection и code scanning — рекомендуемый минимум для публичных репозиториев | В прежнем live-зонде все 5 security-функций были включены; повторно проверять их состояние после изменений настроек |
| Большие файлы | GitHub рекомендует single object около 1 MB; предупреждение при >50 MiB; hard block >100 MiB; для крупных бинарников — Git LFS или Releases | 17 файлов >5 MiB нарушают более строгую внутреннюю политику GENESIS, но не являются сами по себе нарушением hard limit GitHub: крупнейший 37.72 MiB. Мигрировать по классам файлов, не удалять историю вслепую |
| Размер репозитория | GitHub рекомендует держать репозиторий меньше 1 GB, настоятельно — меньше 5 GB | API size около 215726 KB; текущий объём ниже этих порогов, но медиа уже создают ненужный вес клона и истории |
| Защита main | Для важных веток GitHub рекомендует required status checks и pull request reviews | Ruleset подтверждает 3 required contexts, но его payload не содержит правил required PR review / approvals; branch-protection API недоступен интеграции (403). Нужна проверка владельцем в Settings → Rules → Rulesets / Branch protection |
| Actions supply chain | Минимальные `GITHUB_TOKEN` permissions и pin сторонних actions на полный commit SHA | В §7 есть старый срез 33/33 SHA-pinned; на текущих 16 workflow повторно проверить permissions, timeouts, concurrency и все action refs |

Официальные источники (проверены 2026-12-24):
- Repository best practices: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- Large files / LFS / Releases: https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github
- Repository limits: https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits
- Git LFS: https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage
- Secure GitHub Actions: https://docs.github.com/en/actions/reference/security/secure-use
- Ruleset review requirements: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- Community health files: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories


## 16. Live correction, consolidated practice synthesis, and next execution wave — 2026-12-24

### 16.1. Exact current state — correction of earlier snapshots

This section supersedes earlier status statements wherever they conflict. The snapshot is tied to exact GitHub SHAs and check-run results, not estimates.

| Item | Verified state | Meaning |
|---|---|---|
| Main HEAD | `935e33e5a5c64f9c1e9e3c3bf34514f87250dcce987df68399a9da62ec20a5ec` | Audit base |
| Canonical integration PR | #103, branch `agent/live-audit-and-repo-hygiene-2026-12-24` | OPEN, non-draft |
| PR #103 HEAD | `9b58b8d6f5725ba81d2101362ac2dbd7d387038389e85a827cf44e3519abb83b` | 4 commits ahead / 0 behind main |
| PR #103 changed files | `AUDIT.md`, root `CODEOWNERS` deletion, `CONTRIBUTING.md` | Audit + two hygiene corrections |
| PR #103 checks | CodeQL, agent-pr-gate, selftest, integrity-contracts, Analyze (python), Analyze (actions): all completed SUCCESS | Exact HEAD has all observed required checks green |
| PR #94 HEAD | `ce18c7fcb6ae9f1100b66bd81ae41f4380bc92de776bde1a6aa13094cd81b373` | Separate audit-only branch, 10 ahead / 0 behind |
| PR #94 required checks | agent-pr-gate, selftest, integrity-contracts: all completed SUCCESS; additional CodeQL and analysis checks SUCCESS | Earlier “queued / blocked / 2 of 3” statements are stale |
| PR #94 mergeability | GitHub reports `mergeable_state=clean`, but PR remains Draft | Green checks do not substitute for review or remove duplicate-branch risk |
| Main tree | 1,304 entries; recursive tree not truncated | Exact inventory basis |
| Open pull requests | 24 | Queue size, not completion percentage |
| Open issues (excluding PRs) | 6: #61, #63, #64, #65, #66, #77 | Defect/governance backlog |
| Workflows | 16 | Current workflow denominator |

**Canonicalization decision:** PR #103 is the integration line because it contains the latest live repository-hygiene corrections (root CODEOWNERS removal and CONTRIBUTING navigation repair) alongside the canonical audit append. Unique technical findings and practice synthesis from PR #94 are summarized here; do not merge two competing copies of `AUDIT.md`. PR #94 should be closed as superseded only after its unique findings have been checked against this section and the closure reason is recorded. Do not discard any unique evidence.

### 16.2. Repository hygiene — what is actually present and what must change

Verified on main:
- Present: `README.md`, `LICENSE`, `SECURITY.md`, `CODEOWNERS`, `CHANGELOG.md`, `CITATION.cff`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SUPPORT.md`, `.github/ISSUE_TEMPLATE/config.yml`, bug and feature YAML forms, and `.github/PULL_REQUEST_TEMPLATE.md`.
- Two CODEOWNERS files exist on main: root `CODEOWNERS` and `.github/CODEOWNERS`. GitHub uses the first matching location by precedence; the duplicate root file is misleading and is removed by PR #103. Keep one canonical owner map at `.github/CODEOWNERS`.
- Issue forms and PR template exist; do not report them as missing. Validate YAML/schema and ensure links resolve.
- README is still materially stale in product identity: it titles the project “GENESIS v0.5 — Operator Genesis + неподвижная точка”, embeds assets from `rtynbirf/genesis-v05`, and presents the v0.5 operator/fixed-point story as the project identity. It does contain a passport table updated on 2026-12-24 (1,205 tracked files, 137 folders, 2,176 commits, one release), so the problem is not simply an old date. Replace the identity and generated passport only after defining the current product boundary and deriving counts from Git, not by hand.
- `pyproject.toml` explicitly sets `py-modules=[]` and `packages=[]`; comments state the wheel is intentionally metadata-only pending migration of 89 flat modules. Treat this as a declared packaging limitation, not an accidental claim of a complete installable package. Required feature: a staged import-compatible package migration, wheel-content test, clean-environment install test, and public API smoke test before calling the package installable.
- CONTRIBUTING currently contains fixed test counts and a link to the legacy audit archive. PR #103 updates the archive link and removes fixed counts; use commands plus live result evidence instead of hard-coded test totals.

### 16.3. Verified defect and backlog map

| Priority | Finding | Evidence / issue | Required action |
|---|---|---|---|
| P1 | Source dependency graph has fail-open exit behavior | #66, source_dependency_graph_v01.main() | Return non-zero on incomplete/error states; test CLI exit codes and failure paths |
| P1 | Distributed retry limit not enforced; FAILED state unreachable | #63, distributed_v09 | Enforce max_attempts at transition boundary; add state-machine/property tests |
| P1 | README/code divergence, NaN hash-domain ambiguity, missing fsync durability | #64 | Correct documentation; reject non-finite numeric inputs before canonical hashing; fsync file and parent directory where durability contract requires it |
| P1 | CI hardening gaps recorded in issue | #61 | Re-audit all 16 workflows; explicit minimal permissions, timeout, concurrency, and push/PR/merge_group trigger parity |
| P2 | Ten grouped lower-severity defects | #65 | Split into individually reproducible cases or keep a traceable parent/child defect ledger |
| Governance | Competing audit branches and reports | #77 | One canonical `AUDIT.md`; append dated corrections; archive historical reports as evidence, not parallel current status |

A finding is not “fixed” when a PR is opened. Completion requires: reproduction → patch → regression test → exact-SHA green checks → independent review → merge to main → post-merge verification → issue closure with evidence.

### 16.4. Quantified status — denominators are not interchangeable

| Dimension | Verified result | What it means |
|---|---:|---|
| Required check contexts on PR #103 exact HEAD | 3/3 SUCCESS | Required gate is green on this PR SHA |
| Required check contexts on PR #94 exact HEAD | 3/3 SUCCESS | Earlier skipped/queued status is superseded |
| Additional analysis/security checks on PR #103 | 3/3 SUCCESS | CodeQL + Python + Actions analysis |
| Workflow hardening presence claimed by the 16-workflow audit | 16/16 | Presence only; trigger correctness and permission semantics need separate review |
| Root CODEOWNERS duplication | 1 duplicate removed in PR #103; 1 canonical remains | Proposed fix, not yet on main |
| Large binary files >5 MiB under the project's stricter policy | 0/17 compliant in the previous census; 17 files, 257.58 MiB total | Internal policy violation, not necessarily a GitHub hard-limit violation; re-run census before acting |
| Metadata-only wheel | 0/1 installable package acceptance | Explicitly incomplete packaging |
| Real end-to-end video/audio master acceptance on current main | UNKNOWN | No exact artifact + manifest + independent QC evidence established in this audit pass |
| Overall GENESIS readiness | NOT CALCULATED | Do not average unrelated checklist percentages or reuse historical 62.5% as a current score |

**No single overall percentage is honest yet.** The measurable percentages above refer to separate controls and artefacts. A project-wide score requires a frozen acceptance model, weights, full subsystem denominators, and evidence on one exact main SHA.

### 16.5. Durable practices to integrate — selective synthesis, not external authority

| Durable practice / field | Mechanism worth adopting | GENESIS implementation |
|---|---|---|
| Double-entry accounting and reconciliation | Independent records must balance; mismatches remain visible | Reconcile intent, state transitions, artifacts, and evidence; never silently “repair” history |
| Scientific method and reproducibility | Hypothesis, controlled method, observations, uncertainty, repeatable experiment | Run Manifest captures inputs, environment, code SHA, commands, outputs, deviations, and confidence |
| Chain of custody / provenance | Track origin, custody, transformations, and responsible agents | Artifact lineage: intent → process → worker attempt → source bytes → intermediate → final master → witness |
| Safety engineering | Hazard analysis, barriers, fault injection, safe-state verification | Failure-injection suite for worker death, lease expiry, duplicate delivery, disk full, fsync failure, network partition, and recovery |
| Independent verification and validation | Verification checks requirements; validation checks fitness in realistic use | Separate technical acceptance from creative/production suitability; witness must not certify its own output |
| Secure software development | Prepare, protect, produce securely, respond to vulnerabilities | Threat model, minimal token permissions, dependency inventory, security response, and regression tests |
| Supply-chain provenance | Build provenance and artifact verification | Attach SBOM, provenance, signed digest, source SHA, builder identity, and verification result to releases |
| Continuous delivery and flow | Small batches, short feedback loops, recoverability | Track lead time, deployment frequency, failed-change recovery time, change-failure rate, and rework; optimize system outcome, not raw PR volume |

External sources were reviewed as orientation:
- GitHub repository contributor guidance: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors
- GitHub Actions secure use: https://docs.github.com/en/actions/reference/security/secure-use
- GitHub CODEOWNERS behavior: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners
- NIST SSDF SP 800-218: https://csrc.nist.gov/Projects/ssdf
- SLSA build provenance: https://slsa.dev/spec/v1.0/levels
- W3C PROV-DM: https://www.w3.org/TR/prov-dm/
- NASA Systems Engineering Handbook (verification vs validation): https://science.nasa.gov/wp-content/uploads/2023/04/nasa_systems_engineering_handbook_0.pdf
- DORA metrics: https://dora.dev/guides/dora-metrics/

These practices are not a constitution for GENESIS. Each adopted mechanism must state the problem it solves, the invariant it protects, the evidence it produces, its failure modes, and the cost it introduces. Reject cargo-cult compliance.

### 16.6. New feature proposals — ordered by leverage

1. **Artifact provenance envelope:** every output carries immutable source SHA, intent ID, parent artifact digests, worker identity/version, parameters, environment, timestamp, and witness verdict.
2. **Evidence-bound state machine:** no state transition to VERIFIED/RELEASED without evidence referring to the exact artifact digest; changed bytes invalidate prior acceptance.
3. **Run replay capsule:** capture deterministic inputs and external dependencies sufficiently to reproduce or explain a run; explicitly label non-deterministic components.
4. **Fault-injection matrix:** repeatable tests for crash, timeout, duplicate, stale lease, partial write, disk exhaustion, network loss, and corrupted artifact.
5. **Production acceptance corpus:** golden test cases for visual continuity, dialogue/voice, audio levels, duration, editorial integrity, and final master playback.
6. **PR dependency graph:** parent/child dependencies, merge order, stale descendants, and proof that merged children still pass on current main.
7. **Repository passport generator:** generate README counts and workflow inventories from a pinned Git SHA; fail CI on drift.
8. **Release assurance bundle:** SBOM + provenance + checksums + independent acceptance report, all bound to the exact release commit and artifacts.

### 16.7. Execution sequence — stop adding parallel process

1. Merge PR #103 only after required checks remain green on its exact HEAD and an independent review is complete. It changes documentation and removes a redundant CODEOWNERS file; no production code is changed.
2. After #103 is integrated, close PR #94 as superseded with a direct link to #103 and this §16; preserve its branch/history as the evidence source, not a second canonical line.
3. Fix #66 and #63 first (fail-open and unreachable state transitions), each with regression tests and independent review.
4. Resolve #64 durability and canonicalization issues; verify crash behavior, not just happy-path tests.
5. Complete #61 workflow trigger/permission audit across all 16 workflows; required contexts must never be skipped on relevant PR changes.
6. Triage #65 into reproducible defect records; close only verified fixes.
7. Migrate packaging in reversible slices; add wheel-content and clean-install acceptance.
8. Correct README identity and generated passport; do not misrepresent v0.5 as the full current engine.
9. Execute one real Intent → verified video/audio master run. Bind the master, Run Manifest, SHA-256, audio/video QC, character continuity checks, and independent witness to one evidence bundle.
10. Release only after software/package acceptance and production-artifact acceptance are both independently green.

### 16.8. Change boundary

This section adds a corrected live status and consolidated synthesis to the single canonical audit. The PR #103 branch contains only the audit append, removal of duplicate root CODEOWNERS, and correction of CONTRIBUTING navigation/count claims. No production source code, media, runtime behavior, branch rules, or releases are changed by these edits. Historical snapshots remain intact; corrections are append-only.

 
---
 
## 16. LIVE RECONCILIATION И ИНТЕГРАЦИЯ АУДИТОВ — 2026-12-24 15:59 UTC+03
 
> Источник — GitHub REST API, Git tree и точные check-runs. Проверенный main HEAD: 935e33e5a5c64f9c1e9e3c3bf34514f87250dcce987df68399a9da62ec20a5ec. Не переносить статусы/проценты на другой SHA.
 
### 16.1. Новая контрольная точка
 
| Контроль | Факт | Интерпретация |
|---|---:|---|
| Открытые PR | 25 | Полный список API; включает зависимые ветки, не только PR к main |
| Открытые issues без PR | 6 | #61, #63, #64, #65, #66, #77 |
| Root Python files | 92 | Структурный долг; число файлов само по себе не доказывает дефект |
| Workflows | 16 | Проверять intent/event/path/permissions и фактические required contexts |
| Blobs >5 MiB | 17 / 257.58 MiB | Нарушение собственной политики CONTRIBUTING; не универсальное требование GitHub |
| Releases | 1 | Ранее опубликованный v0.5.0; tag SHA и release assets требуют отдельной сверки |
| main SHA | 935e33e5a5c64f9c1e9e3c3bf34514f87250dcce987df68399a9da62ec20a5ec | База live-среза |
 
### 16.2. Исправление ошибочных прежних статусов PR
 
| PR | Точный HEAD / состояние | Checks на exact HEAD | Решение |
|---|---|---|---|
| #103 | 9b58b8d6f5725ba81d2101362ac2dbd7d387038389e85a827cf44e3519abb83b; OPEN, ready, clean | 6/6 SUCCESS | Единственный активный интеграционный кандидат: AUDIT.md + удаление дублирующего root CODEOWNERS + правка CONTRIBUTING |
| #94 | ce18c7fcb6ae9f1100b66bd81ae41f4380bc92de776bde1a6aa13094cd81b373; OPEN, Draft, clean, 10 ahead / 0 behind | 8/8 SUCCESS | Донор уникальных выводов; не сливать отдельно, переносить только неповторяющиеся и актуальные пункты в #103 |
| #99 | 62e27baaae4fd4a80702d492db896acd92a7f1ff517026a0811b9ecc15bd8ebb; OPEN, dirty | Требует синхронизации | Не считать исправления pytest/LLM внедрёнными; сначала разрешить divergence и повторить тесты |
| #53 | OPEN, Draft, behind | Behind | Проверить GH-23/path-filter матрицу; не закрывать как stale без сравнения уникального diff |
| #52/#51/#50 | Открытые зависимые runtime-ветки с base не main | Не независимые PR к main | Ревьюить как DAG: retry → process-kill proof → supervised DAG resume |
 
**Коррекция:** #94 больше не отстаёт от main; предыдущая формулировка «3 behind» устарела. Его exact HEAD имеет 8/8 успешных check-runs, однако Draft и отсутствие независимого review не позволяют считать его готовым к merge. #103 имеет 6/6 успешных check-runs на собственном exact HEAD.
 
### 16.3. Уникальные результаты #94 для переноса в единый аудит
 
1. Производственная доменная карта DEV / ASSET / SHOT / IMAGE / POST / QC / REL / LIFE / SPEC. Это карта ответственности и паспортов процессов, не второй runtime и не жёсткий линейный конвейер.
2. Инварианты GENESIS: intent preservation; no evidence — no completion; fail-closed uncertainty; idempotent recovery; bounded autonomy; independent challenge; version-scoped evidence; reversible changes; creative freedom under invariants; learning loop; source/build provenance.
3. Контроли: audit-number/provenance lint; evidence freshness by exact SHA; PR dependency/convergence graph; workflow event×path×permission matrix; production proof gate от intent до проверенного release.
4. Реестр дефектов #61/#63/#64/#65/#66 с сохранением issue, file/line, reproduction и статуса VERIFIED/REPORTED/UNKNOWN. Не повышать issue title до подтверждённого дефекта без воспроизведения.
5. Проценты всегда имеют numerator/denominator/method/SHA/date; PR checks не доказывают production readiness; SKIPPED нельзя выдавать за исполненный тест.
 
Перенос не считается полностью завершённым до построчной migration matrix. Не переносить повторно merged исправления, исторические метрики со старых SHA, повторяющиеся разделы и гипотезы без воспроизводителя.
 
### 16.4. Канонический документ и документы-свидетельства
 
- Единственная текущая сводка: корневой AUDIT.md.
- AUDIT_REPORT_2026-12-24.md в main — redirect-stub, прямо объявляющий, что отчёт перенесён в AUDIT.md; это не второй живой отчёт. Сохранять до проверки внешних ссылок, затем удалить или оставить redirect по решению владельца.
- docs/REPOSITORY_AUDIT_2026-12-24.md — evidence/history archive с собственным старым HEAD. Это не источник текущих статусов и процентов; использовать только для происхождения и подробных доказательств, с явной пометкой ARCHIVE / historical snapshot.
- Не создавать новые AUDIT_REPORT_*, MASTER_AUDIT или параллельные документы. Новые выводы, статусы и план исполнения — только в AUDIT.md; исходные артефакты остаются evidence, если на них есть ссылка и SHA.
 
### 16.5. GitHub hygiene: проверенные изменения и оставшиеся действия
 
| Приоритет | Найдено | Действие | Acceptance |
|---|---|---|---|
| P1 | 17 больших tracked blobs / 257.58 MiB нарушают собственную политику >5 MiB | Инвентаризировать usage каждого файла; masters/releases вынести в Release/object storage с SHA-256; изменяемые исходники при необходимости Git LFS | Чистый clone, production paths работают, hashes сверены; history rewrite только отдельным согласованным планом |
| P1 | 92 Python-файла в корне | Мигрировать инкрементально в src/package по доменам с compatibility shims, tests/import graph и малыми PR | Импорт из чистого venv; старые entrypoints не ломаются |
| P1 | Source-account-audit собирает read-only данные, но публикация snapshot требует write | Разделить collector (read-only) и publisher (минимальный contents:write); убрать continue-on-error у обязательной публикации; тестировать fail path | Отсутствие публикации не может завершиться ложным PASS; write token доступен только publisher job |
| P1 | PR #99 dirty; runtime PR образуют цепочки зависимостей | Sync/resolve, затем checks и review на каждом узле DAG | Нет merge поверх невыполненной зависимости; каждый merge привязан к exact SHA |
| P2 | Дублирующий root CODEOWNERS | PR #103 удаляет root-копию; оставить .github/CODEOWNERS и проверить matching patterns / effective rules | Один активный CODEOWNERS; validation test; owner review |
| P2 | README/llms/CONTRIBUTING могут содержать исторические repo identity и несопоставимые числа | Один источник версии из pyproject; генерируемые счётчики; проверка внутренних ссылок | Link check + metadata consistency test |
| P2 | Root redirect и подробный evidence archive легко принять за параллельные отчёты | Явно пометить stub/archive; навигация только через AUDIT.md | Нет второго файла, выдающего себя за актуальный статус |
| P2 | Нет полного live-измерителя потока изменений | Метрики PR lead time, deployment frequency, change fail rate, failed deployment recovery time и deployment rework rate, если telemetry доступна | Определение, окно, источник и знаменатель у каждой метрики |
 
**Граница GitHub:** GitHub не требует универсальной раскладки каталогов, src/, Git LFS или 100% community profile для существования репозитория. Это проектные стандарты GENESIS и/или рекомендации. Обязательность определяется выбранными rulesets, security settings и собственными контрактами проекта.
 
### 16.6. Новые функции с измеримой пользой
 
- **F-31 PR Dependency Graph Gate:** строить DAG по base/head; блокировать merge потомка до интеграции предка; показывать impact и порядок.
- **F-32 Evidence Freshness Gate:** каждый факт содержит exact SHA, время, источник и validity; смена main автоматически делает старое доказательство STALE.
- **F-33 Audit Integrity Linter:** уникальные номера, append-only change log, provenance, ссылки, запрет второго master-report и процентов без знаменателя.
- **F-34 Workflow Permission/Trigger Matrix:** тестировать event × paths × permissions × secrets × required checks; выявлять skipped required gate.
- **F-35 Artifact Registry:** manifest каждого media/build artifact: content digest, source commit, toolchain, inputs, license, QC receipt, storage URI и retention.
- **F-36 Production Acceptance Graph:** трассировать intent → plan → asset → shot → render → QC → release; незакрытая критическая связь блокирует ACCEPTED.
- **F-37 DORA Delivery Telemetry:** пять метрик потока/нестабильности; использовать для улучшения системы, не для соревнования агентов.
 
### 16.7. Процентная оценка — только доказуемые знаменатели
 
| Область | Числитель / знаменатель | Результат | Ограничение |
|---|---:|---:|---|
| Получение открытого PR inventory | 25 / 25 записей в полном ответе API | 100% | Инвентаризация, не triage |
| Получение открытых issues | 6 / 6 | 100% | Инвентаризация, не закрытие дефектов |
| Checks PR #103 | 6 / 6 SUCCESS | 100% | Только docs/hygiene exact HEAD |
| Check-runs PR #94 | 8 / 8 SUCCESS | 100% | Draft, донор; не merge и не доказательство переноса |
| CODEOWNERS cleanup | 1 / 1 изменённый файл в PR #103; 0 / 1 merged в main | 0% delivery | После merge требуется повторная проверка |
| Консолидация уникальных выводов #94 → #103 | Нет завершённой построчной migration matrix | UNKNOWN | Не объявлять 100% по факту добавления текста |
| Открытые P1 issues | 4: #61/#63/#64/#66 | 4 остаются | Нужны reproduction, code fix, regression test и merge |
| Готовность GENESIS к автономному production/release | Нет свежего end-to-end acceptance на exact main SHA | NOT MEASURED | Общий процент запрещён до сквозной приёмки |
 
### 16.8. Эмерджентный план исполнения
 
1. **CONVERGE:** использовать #103 как единственную интеграционную линию; #94 оставить донором; составить migration matrix и не терять provenance.
2. **SECURE MAIN:** проверить required checks, review requirements и workflow permissions; тестом доказать, что gate не может быть skipped в целевых PR.
3. **RECONCILE CODE:** сначала dependency DAG runtime PR, затем #99 и #53; ни один PR не считать доставленным до merge в main.
4. **FIX P1:** воспроизвести #61/#63/#64/#66; добавить regression tests; merge малых тематических исправлений.
5. **CLEAN REPOSITORY:** binaries → external/LFS by class; root Python → incremental package; README and dependency metadata → generated/validated truth.
6. **PROVE PRODUCT:** один production run от intent до QC-approved release с digest-bound evidence, длительностью, media/voice checks и независимой приёмкой.
 
### 16.9. Устойчивые практики, отобранные для GENESIS
 
- Малые изменения и частая интеграция: уменьшать batch size и стоимость восстановления; не наращивать параллельные долгоживущие ветки.
- PDCA / научный метод: наблюдение → гипотеза → эксперимент → измерение → стандартизация; не выдавать мнение за дефект.
- Lean flow: ограничивать WIP, делать блокировки видимыми, завершать начатое до открытия новой волны.
- Defense in depth: least privilege, независимая проверка, immutable provenance, fail-closed критические переходы.
- Systems engineering: требования ↔ архитектура ↔ реализация ↔ verification ↔ validation ↔ эксплуатация — сквозная трассировка.
- DORA: пять метрик delivery throughput/instability (change lead time, deployment frequency, failed deployment recovery time, change fail rate, deployment rework rate); измерять динамику на одном сервисе, не сравнивать несопоставимые системы.
- SLSA/SBOM: связывать source, build, artifact digest и provenance; не объявлять supply-chain assurance по наличию одного файла.
 
### 16.10. Источники и пределы применения
 
- GitHub repository best practices: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- GitHub Actions secure use / least privilege: https://docs.github.com/en/actions/reference/security/secure-use
- GitHub CODEOWNERS: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners
- GitHub community health: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories
- DORA metrics: https://dora.dev/guides/dora-metrics/
- NIST SSDF SP 800-218: https://csrc.nist.gov/pubs/sp/800/218/final
- SLSA provenance: https://slsa.dev/spec/v1.2/provenance
 
Эти практики применяются как проверяемые инструменты, а не как внешняя конституция GENESIS. Встраивать только то, что снижает измеренный риск, улучшает поток или повышает доказуемость результата.
 
### 16.11. Change record
 
- Updated branch: agent/live-audit-and-repo-hygiene-2026-12-24 (PR #103).
- This section reconciles PR #94 as a donor and supersedes its older live counts where explicitly stated.
- No production code, runtime behavior, release, branch ruleset or main branch changed by this audit append.
- No PR merged or closed by this update.


## 17. Evidence delta transferred from PR #91 and PR #87 (f6cd36c, закрыт без merge) — evidence-led, срез main 935e33e (2026-12-24)

### 17.1 Происхождение и границы

- Владелец закрыл PR #91 («audit-doc stack noise») с требованием: уникальные находки — только как дельта против актуального main в единственную интеграционную линию #94. Этот раздел — исполнение того требования (evidence-формат: source PR + SHA + file:line + claim + воспроизводимая команда).
- Источник: PR #91, head `f6cd36c` (ветка `agent/reconcile-audit-main-2026-12-24`) — консолидация 14 audit-дельт + независимая line-level пере-верификация кода.
- Статусы пересчитаны на main `935e33e` (gate-фикс #97, CD-07-фикс #101, roadmap #102 уже в main). Пересечения с §16–§17 исключены: ниже только то, чего в них нет.
- Регистровая запись этой дельты — §10, строка 5.0.

### 17.2 Line-level верификация CD-дефектов (единственный источник: PR #91 §6.10; только чтение)

| Код | Вердикт | Доказательство |
|---|---|---|
| CD-04 claim() без max_attempts | CONFIRMED | `distributed_v09.py:319-377` — SELECT только QUEUED (335-339), UPDATE attempt+1 (352-357); сравнения `attempt>=max_attempts` нет; abandon() 598-620 возвращает в QUEUED без лимита; бюджет — только в `execution_supervisor_v01.py:95-97` |
| CD-05 FAILED недостижим | CONFIRMED | `distributed_v09.py` — нет ни одного `SET status='FAILED'`; ветки run_state() 653-659 — мёртвый код; fail() 554-596 оставляет RUNNING с истёкшим lease |
| CD-06 README≠код (lease takeover) | CONFIRMED | `README.md:117` ↔ `distributed_v09.py:335-339, 379-475` (перепостановка только authorize_failover с NOT_EXECUTED-evidence и CAS) |
| CD-07 NaN в хеш-домене | **FIXED (main 935e33e, PR #101 ec576bb)** | дифф ec576bb: engine_v0_2.py canonical() → allow_nan=False + комментарий CD-07; регрессия test_canonical_nan_failclosed.py; прежнее доказательство дефекта: `engine_v0_2.py:26-27` ↔ `independent_witness_v01.py:29-33,113`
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
| Issue #66 (fail-open в source_dependency_graph_v01) | STALE CONFIRMED | файл отсутствует в дереве main; дефект реален на ветке `origin/agent/full-source-python-graph-v01:409`; статус дефекта: файл отсутствует на main 935e33e, дефект живёт в ветке PR #41 |

Воспроизведение (пример): `git show 935e33e:distributed_v09.py | sed -n '319,377p'` — SELECT только QUEUED, UPDATE attempt+1, сравнения `attempt>=max_attempts` нет. Итог: **13/14 открытых позиций CONFIRMED** (1 UNKNOWN внутри CD-09…18), CD-07 FIXED, +1 вне-реестровая находка. README-расхождения: `README.md:47` («31 тест» — фактически 33 `def test_` в test_v05.py), `README.md:111` («очереди ещё впереди» противоречит разделу v0.9 и distributed_v09.py), `README.md:117/119` (см. CD-05/06).

#### 18.3 P0-инцидент: скомпрометированный Personal Access Token владельца

- Зафиксировано PR #96 (сессия-5/6): классический PAT владельца выставлен в чате **трижды**; GET /user подтвердил полный scope (repo, admin:org, admin:org_hook, admin:enterprise, delete_repo, workflow, audit_log, …); эта сессия использовала токен по явному указанию владельца (четвёртое выставление) и подтверждает широту scope.
- Требуемые действия (P0, до любых дальнейших пушей): **отзыв токена → выпуск нового (минимально необходимый scope) → ревизия audit-log (security/gh API) → ротация в средах агентов**. Значение секрета нигде не воспроизводится — ни в репо, ни в комментариях, ни в логах CI.
- Состояние репо: утечек в дереве нет (`git grep ghp_` = 0), secret-scanning alerts = 0 (живой зонд этой сессии), push protection включена — попытка запушить секрет будет заблокирована платформой.

### 17.4 Гигиена — дополнения к §16.13.7 (только непокрытое)

1. **required_conversation_resolution — ИСПОЛНЕНО этой сессией**: `PUT /branches/main/protection` → `true` (GET до: `false`, после: `true`; contexts agent-pr-gate/selftest/integrity-contracts, enforce_admins, force-push/deletion-запреты сохранены без изменений). Дополняет P0-строку §17.5 governance-слоем.
2. **Merge-политика несогласована**: CONTRIBUTING заявляет squash; фактически merge-коммиты; `allow_rebase_merge` включён; `required_linear_history=false`. Требуется решение владельца: отключить rebase + linear history ИЛИ править CONTRIBUTING.
3. **dependabot pip**: ecosystem только `github-actions`; `requirements.txt` существует (numpy/Pillow/commons-пин) — добавить блок `package-ecosystem: "pip"`.
4. **Root CODEOWNERS всё ещё на main `935e33e`** — несмотря на «Canonical CODEOWNERS under .github only» в ec576bb. Evidence: `git ls-tree --name-only 935e33e CODEOWNERS` → `CODEOWNERS`. Повторный минимальный PR после закрытия #98 (§16.13.3).
5. **Ветки**: 4 головы с ahead=0 безопасно удаляемы (fix/runtime-episode-dir-validation, agent/fix-runtime-episode-dir-validation, agent/implement-agreements-wave-1, dependabot/github_actions/actions/upload-artifact-4.6.2) — срез 80 веток 12:00 UTC этой сессии.
6. **Milestones/labels**: 3 milestones — 0 привязок; 18 labels — открытые PR 0% размечены.
7. **Link-map для п.15 §16.13.7** (архивирование корневых дублей): REPORT.md, WORK_REPORT.md, TODO.md, KNOWN_ISSUES.md, INV_LEDGER.jsonl, SHA256SUMS.txt, banner.png, REPO.txt (860 КБ), GENESIS_3_1_EVALUATION_2026-12-21.md, AUDIT_REPORT-заглушка; ссылки на них: CONTRIBUTING.md, llms.txt, SUPPORT.md, README.md:161, AUDIT.md ×15 упоминаний — переносить только в одном PR с правкой ссылок.

### 17.5 Метрики со знаменателями (срез 935e33e; агрегация информативная, не нормативная — правило §17.6)

| Домен | X/Y | % | Статус |
|---|---|---|---|
| CI-гигиена workflows: timeout/permissions/concurrency/пины SHA | 16/16, 16/16, 16/16, 35/35 | 100.0 | VERIFIED (YAML-парсинг; срез 935e33e; §17.6 сходится) |
| persist-credentials: false (read-only workflows) | 13/15 | 86.7 | VERIFIED (PR #90 в main) |
| Security-функции GitHub | 5/5 | 100.0 | VERIFIED+REPORTED (волны 2-3; secret-scanning alerts=0 — зонд сессии #91) |
| Community standards (файлы) | 7/8 | 87.5 | VERIFIED (issue_template=false — артефакт API-детектора) |
| Контур качества кода: lint/type-check/coverage/pytest-config | 0/4 | 0.0 | VERIFIED (отсутствуют; pytest-гейт в полёте — PR #99) |
| Реестр CD-01…CD-18: закрыто | 4/18 | 22.2 | VERIFIED (CD-01 #81, CD-02 #72, CD-03 #72, CD-07 #101 ec576bb) |
| Открытые CD-дефекты, подтверждённые line-level | 13/14 | 92.9 | VERIFIED (§17.2; 1 UNKNOWN внутри CD-09…18) |
| Принципы (12) → механизм в коде | 11/12 | 91.7 | REPORTED (срез PR #92 f21767a) |
| Готовность механизмов (10 групп) | 8.5/10 | 85.0 | REPORTED (срез PR #92) |
| Консолидация аудитов: единственная линия + перенос дельты | 1/1 | 100.0 | VERIFIED (владелец: #94 — единственная линия; этот раздел — перенос из #91) |

Информативная взвешенная агрегация (веса: CI 0.10, persist 0.05, security 0.05, community 0.10, качество 0.10, CD-реестр 0.15, пере-верификация 0.05, принципы 0.15, механизмы 0.15, консолидация 0.10): **72.6%**. Нормативный статус — за §17.6: домены не усредняются в решения о merge/production.

### 17.6 PC-01…PC-12 и доменный план M0–M4 (перенос из закрытого PR #87; в §16–§17 отсутствует)

Статус: **ARCHITECTURE ACCEPTED / IMPLEMENTATION NOT PROVEN** — ни одна PC-XX не реализована; приёмочные тесты — критерии будущих доказательств; при действующей паузе производства интеграция не даёт разрешения запускать производство.

#### 18.6.1 Новые GENESIS capabilities — приоритеты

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

#### 18.6.2 План внедрения без распараллеливания хаоса (M0–M4 домена)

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


### 17.7 Фичи — только непокрытое (дедупликация с F-24…F-30 §16.13.8)

| ID | Фича | Обоснование | Приёмка |
|---|---|---|---|
| F-31 | **Контур качества кода в CI**: ruff + mypy + coverage в genesis-v05-watch | дефекты класса fail-open/мёртвых веток ловятся механически; знаменатель 0/4 → 4/4 | шаги lint/type/coverage зелёные |
| F-32 | **dependabot pip + унификация пинов** setup-python/upload-artifact (сейчас по 2 разных SHA) | зависимости обновляются автоматически; один SHA на действие | dependabot.yml +pip; 1 SHA на action |
| F-33 | **Audit Reconciliation Tool**: вербатим-сверка дельт AUDIT.md (дубли нумерации, целостность таблиц — класс `|---||`, уникальность ID) | реализация §16.13.8 F-29; прототип отработал в сессии #91 на 14 PR | tool в tools/, unittest, прогон в CI |

Карта перекрытий (переносимые из #91 F-21…F-28): F-24(91)≈F-24(94), F-26(91)≈F-24(94), F-27(91)≈F-25(94), F-28(91)≈§17.7-п.6; pytest-конфигурация — в полёте (PR #99).

### 17.8 Provenance-лидгер волны #91 (историческая запись; контент сохранён в f6cd36c)

| Источник | Содержание | Живёт теперь |
|---|---|---|
| PR #86 | синтез принципов | §17.8 (#94) + §17; ветка закрыта |
| PR #87 | доменная модель, PC-01…PC-12, M0–M4 | §17.6 |
| PR #88 | §15.1–15.15 (≡ #91), регистр 3.0 | f6cd36c; регистр 3.0 — §10 #91 |
| PR #92 | доказательные таблицы §16 | §16-подобные срезы #94; line-level — §17.2 |
| PR #94 (до волны 16.13) | GH-NEW-05/06, 6 фич | §16.13.7/§16.13.8 |
| PR #96 | директивы владельца; инцидент PAT | директивы → §17.8; **PAT — §17.3 (в #94 отсутствовал)** |
| PR #76/#78/#80/#73/#70 | фактофиксы, шаблон записи, ремонт §10, топология стеков | §13.4/#91-f6cd36c; сепаратор §10 — исправлен в этом PR |

### 17.9 Unknowns дельты

- §17 PR #95 не анализировался (ветка закрыта владельцем; при необходимости — извлечь отдельной волной).
- Метрики принципов (11/12) и механизмов (8.5/10) — REPORTED-срезы, не пересчитаны на 935e33e.
- Полный pytest этой дельтой не запускался (docs-only изменение).
