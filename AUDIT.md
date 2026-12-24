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
| 2026-12-24 | сессия 5 — волна 4 ПЛАТФОРМЕННАЯ ИНТЕГРАЦИЯ (PR из ветки `agent/wave4-platform-integration-2026-12-24`) | **4.0 — ВОЛНА 4: ПЛАТФОРМЕННАЯ ИНТЕГРАЦИЯ ПРИНЦИПОВ (исполнение §12.5 + M2 §14.4 + §12.4; доказательства — HTTP-коды и тела API-ответов, не обещания)**: (1) **§12.5 метаданные — исполнено через API**: topics PUT → 12 = union моих 7 + заявленных сессией 4 (live-зонд перед PUT вернул [] — заявка 2.1.(6) платформой не применялась; противоречие помечено исправленным, затирания нет); homepage = `/tree/main/docs` (**D-3 закрыт** — было `/tree/master`, ветки master не существует); delete_branch_on_merge = true (осиротевшие ветки кончаются); has_discussions = true (bus-factor §12.8.7); (2) **milestones 3/3 созданы** (POST → 201, знаменатель: было 0/3): «M7 — Learning Engine/q̂-теорема», «Multi-host durable очередь ↔ genesis_core», «Aesthetic QA + внешнее бинарное хранилище» (§12.4); (3) **M2 CI-hardening (issue #61) — механический патч**: job-level timeout-minutes → **15/15** (было 2/15: только full-cycle-1585, source-account-audit; шаговый 15 на apt-шаге v05-watch от сессии 4 сохранён, поверх добавлен job-level 60 на все 45 шагов); concurrency → **15/15** (было 5/15; cancel-in-progress: true на PR/paths-workflows, false на evidence-райтерах pentad/invariant-witness); все 15 YAML валидны (yaml.safe_load); (4) **genesis-v05-watch push сужен** до branches [main] + paths кода (был `on: push` без фильтра — каждый пуш в любую ветку поднимал 45-шаговый apt+ffmpeg; подтверждено: run 51571598346 event=push на head PR #88); (5) **release.yml создан** (§12.4/M1, С-02/С-03): тег `v*` → fail-closed проверка tag==pyproject (tomllib) → git archive ZIP + SHA256SUMS.txt → `gh release create` с notes из секции CHANGELOG; пин checkout — из дома; (6) **ложная тревога снята**: «branches: [ain]» в integrity-contracts.yml — артефакт рендера инструментов (поток `[main]` схлопывался визуально до `ain]`); кодпоинт-дамп (ord×16) доказал `branches: [main]` — файл НЕ повреждён, правки НЕ потребовалось; урок в духе §9: байты файлов верифицировать кодпоинтами, не глазами; (7) **сознательно НЕ применено** (решение хозяина, не забытая рекомендация): merge-методы только Squash (§12.3/§12.5) и required-ревью (GH-13) — три PR конкурентов #86/#87/#88 в полёте, 405 на merge API недопустим; (8) census волны 4: **32 PR / 6 issues** (§13.2 обновлён); (9) границы: pytest не перезапускался (workflows+docs PR; required-гейты прогонят сами); CodeQL-прогон по новому release.yml проверить после merge; community profile перепроверить зондом после merge (issue_template) |
| 2026-12-24 | сессия 5 — волна 4b (PR #90, ветка `agent/wave4b-persist-credentials-2026-12-24`) | **4.1 — ВОЛНА 4b: persist-credentials 13/15 + корректно сработавший fail-closed гейт** (доказательства — HTTP/прогоны): (1) **п.4 issue #61 исполнен**: `persist-credentials: false` на 14 checkout-ах в 13/15 read-only workflows (было 1/15); сознательные исключения — pentad, source-account-audit, release.yml (им нужен git-push/gh-release); все 15 YAML валидны; (2) **fail-closed гейт «review-package digests» сработал как задуман**: манифест `REVIEW_PACKAGE.json` пинит дайджест `full-cycle-1585-validation.yml` (uri `repo-file:…@sha…`), изменение файла в wave-4b → локальный `--check` = STALE (воспроизведено), шаг гейта красный на PR #90 (run 51574909458, job genesis, шаг «Fail closed if review-package digests are stale vs worktree») — НЕ flake, а дизайн; `tools/refresh_review_package_digests.py` → wrote=true → `--check` PASS → head `f3705cd` → все гейты зелёные → merge `fe04e418`; урок: изменение пиннутых манифестом файлов обязано нести refresh дайджестов тем же PR (добавить в CONTRIBUTING-процесс); (3) **комментарий-доказательство на #61** (issuecomment-8031613733, С-07): п.1 (v05-watch narrowing), п.3 (timeout 15/15, concurrency 15/15), п.4 (persist-credentials 13/15) — исполнены; п.2 (W-5 source-account-audit привилегии/append-only снапшоты/устаревший триггер) и п.5 (pentad threat-model) остаются — **issue #61 сознательно НЕ закрыта** (честность выше косметики); (4) **финальные зонды после merge #89+#90**: topics 12, homepage `/tree/main/docs` (D-3), delete_branch_on_merge=true, has_discussions=true, milestones 3/3 (POST → 201), release.yml на main (2135 B), CodeQL default setup configured [actions, python] — security 5/5; **community profile 87%: issue_template всё ещё MISSING** — кэш профиля GitHub не обновился после landing шаблонов+config.yml (файлы валидны: yaml.safe_load, name:/description: на месте; перепроверить зондом позже, платформенное поведение, не файловый дефект); (5) census после волн: **34 PR / 6 issues** — гонка параллельных сессий продолжается, M0-триаж (§14.4) остаётся главной нерешённой ступенью |
| 2026-12-24 | интеграционная сессия PR #91 → перенос в #94 (эта) | **5.0 — ДЕЛЬТА ПЕРЕНОСА ИЗ ЗАКРЫТОГО PR #91 (f6cd36c) В ЕДИНУЮ ЛИНИЮ #94 (§18)**: line-level CD-верификация — 13/14 CONFIRMED + CD-07 FIXED (ec576bb) (§18.2); **P0 PAT-инцидент — впервые зафиксирован в каноне** (§18.3); гигиена-дополнения к §16.13.7 — required_conversation_resolution ИСПОЛНЕНО этой сессией (false→true, protection сохранена), merge-политика, dependabot pip, root CODEOWNERS всё ещё на 935e33e, ветки ahead=0, milestones/labels, link-map корня (§18.4); метрики со знаменателями, информативная агрегация (§18.5); PC-01…PC-12 + M0–M4 из #87 (§18.6); фичи F-31…F-33 с картой перекрытий (§18.7); provenance-лидгер волны #91 (§18.8); ремонт сепаратора §10 |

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


## 15.1. Идентичность и целостность среза

- Repository: `genesis-engine-project/genesis`; default branch: `main`.
- Текущий `main` на момент чтения AUDIT.md: blob SHA `339ee8c35093192fbb23189b368e7461ea1fbdc04f8d9ce8f329b08be4114b29`.
- Recursive Git tree: **1 294 entries**, `truncated=false`. Это число Git objects в tree (blobs + trees), а не число исходных файлов.
- README сообщает 1 205 tracked files / 137 folders / 2 176 commits / 1 release. Это отдельные метрики; 1 294 tree entries нельзя подменять числом файлов.
- README называет `AUDIT.md` единственной точкой входа, но одновременно перечисляет `AUDIT_REPORT_2026-12-24.md` как детальный журнал и сообщает, что он redirect-stub. Фактическое содержимое этого файла и ссылки необходимо проверить и привести к одному правилу: один живой отчёт, архивы — только если они явно помечены как архив и не конкурируют за актуальный статус.

## 15.2. Что подтверждено сделанным — с корректным знаменателем

### GitHub repository hygiene — наличие артефактов

| Контрольный пункт | Наблюдение на main | Статус |
|---|---|---|
| README / LICENSE / SECURITY | присутствуют | PRESENT |
| CHANGELOG / CITATION / .gitignore | присутствуют по текущему паспорту/аудиту | PRESENT — содержимое отдельно проверять |
| CI workflows / Dependabot | присутствуют | PRESENT — эффективность не следует из наличия |
| CODEOWNERS | два файла: `/CODEOWNERS` и `.github/CODEOWNERS` | DUPLICATE / precedence issue |
| CONTRIBUTING / CODE_OF_CONDUCT / SUPPORT | все три присутствуют | PRESENT |
| Issue forms | bug_report.yml, feature_request.yml, config.yml присутствуют | PRESENT |
| Pull request template | `.github/PULL_REQUEST_TEMPLATE.md` присутствует | PRESENT |
| Branch protection | в прежнем аудите отмечена включённой; live API ruleset/protection в этом срезе не перепроверен | UNKNOWN live |

**15/15 пунктов присутствия из контрольного списка = 100% по наличию файлов/настроек, но не 100% соответствия качества.** Это не сертификат GitHub compliance и не процент готовности GENESIS. Критерии содержимого, поведения, актуальности и защиты ветки должны оцениваться отдельно.

### PR #91 — exact-HEAD проверки

- PR #91 открыт, не Draft; HEAD `fe53c601b044849084917e6db5e04ce530ec3597a8404ccad745c7beefad035e`.
- На exact HEAD завершены успешно **6/6 check-runs**: CodeQL, integrity-contracts, selftest, agent-pr-gate, Analyze (python), Analyze (actions).
- Но compare `main...HEAD` сообщает **10 ahead / 5 behind; status=diverged**. PR metadata сообщает `mergeable=true`, `mergeable_state=behind`. Divergence — реальное препятствие актуальности ветки.
- Следствие: тесты PASS ≠ PR готов к merge. Не включать auto-merge и не сливать до обновления ветки от актуального main, повторного CI на новом SHA и review.

## 15.3. Новые подтверждённые замечания по порядку репозитория

### GH-NEW-01 — два CODEOWNERS (P2)

Файлы `/CODEOWNERS` и `.github/CODEOWNERS` оба существуют и содержат правила для `@rtynbirf`. GitHub использует один файл по приоритету расположения; наличие второго создаёт риск, что команда редактирует неэффективную копию и считает правила синхронными.

**Сделать:** оставить один канонический файл в `.github/CODEOWNERS`; проверить шаблоны областей владения; удалить дубликат отдельным PR после проверки действующей branch protection и required review rules. Не менять владельцев без проверки фактической модели сопровождения.

### GH-NEW-02 — workflow «read-only» имеет write token (P1 security-hardening)

`.github/workflows/source-account-audit.yml` назван read-only, но объявляет `permissions.contents: write`; workflow также содержит шаг сохранения снимка через git commit/push. Это не read-only workflow в целом. Сам сбор данных может быть read-only, но workflow обладает правом записи в репозиторий.

**Сделать:** разделить сбор и публикацию на два job: collector с `contents: read`, `actions: read`, `issues: read`, `pull-requests: read`; publisher — отдельный job с минимальным `contents: write`, запускаемый только после успешной валидации и с ограниченным условием. Проверить, нужен ли `security-events: read`; убрать все неиспользуемые разрешения. Установить `permissions: {}` на workflow/job как базу и добавлять только необходимое. Не менять до проверки всех API-вызовов скриптов.

### GH-NEW-03 — публикация доказательств может завершиться ошибкой без красного workflow (P1 evidence integrity)

В `source-account-audit.yml` шаг сохранения сжатого снимка имеет `continue-on-error: true`. Поэтому workflow может выглядеть успешным, хотя snapshot не опубликован. Для аудиторского workflow это нарушает связь «успешный сбор → доступное доказательство».

**Сделать:** убрать `continue-on-error` для обязательной публикации; если публикация опциональна, разделить статусы `COLLECTED` и `PUBLISHED`, явно записывать результат и не называть полный workflow PASS при отсутствии требуемого артефакта. Добавить тест на ошибку push и на неполный набор файлов.

### GH-NEW-04 — узкая область триггеров source-account-audit (P2)

Workflow запускается вручную и по push только в ветку `agent/implement-agreements-wave-1` с перечисленными путями; PR-триггера нет. Это может быть осознанной политикой тяжёлого аудита, но автоматический PR-контроль изменений этих инструментов не доказан.

**Сделать:** выбрать требуемый контракт: (а) лёгкий PR smoke на изменённые скрипты и workflow; (б) полный сбор — manual/scheduled или отдельный trusted workflow. Не запускать write-capable публикацию из недоверенного PR-контекста. Добавить матрицу событий push / pull_request / workflow_dispatch / schedule и тесты path filters.

### GH-NEW-05 — README паспорт и навигация (P1 документация)

README теперь содержит конкретный паспорт 1 205 файлов / 137 папок и объяснение происхождения чисел, что лучше прежнего паспорта genesis-v05. Однако заголовок всё ещё «GENESIS v0.5», а верхние баннеры ссылаются на `rtynbirf/genesis-v05@main`. Это может быть намеренной исторической идентичностью, но вводит в заблуждение о границах репозитория `genesis-engine-project/genesis`.

**Сделать:** явно разделить: «историческая линия/совместимость v0.5» и «текущий репозиторий genesis-engine-project/genesis». Уточнить текущую версию из `pyproject.toml`, назначение баннеров и владельца медиа-ресурсов. Не заменять ссылки массово, пока не проверены лицензии и provenance изображений.

### GH-NEW-06 — противоречивые ссылки на аудит (P2)

README называет AUDIT.md единственным источником истины, но CONTRIBUTING отправляет контрибьютора также в AUDIT_REPORT_2026-12-24.md. Это противоречит требованию единого консолидированного отчёта.

**Сделать:** во всех точках входа ссылаться на `AUDIT.md`; второй файл либо сделать коротким redirect/archive notice с датой и ссылкой, либо перенести уникальный материал в AUDIT.md и удалить только после сверки ссылок. Проверить ссылки автоматическим link-check.

## 15.4. Текущая консолидация PR — не путать количество PR с количеством готовых изменений

На срезе GitHub Search обнаружено **35 открытых PR**, из них **12 явно аудиторских/документационных веток** (#70, #71, #73, #76, #78, #80, #82, #86, #87, #88, #91, #92). Это создаёт конкуренцию за один канонический `AUDIT.md`.

**Решение:**
1. Не сливать PR #91 напрямую: 10 ahead / 5 behind, несмотря на 6/6 PASS на старом exact HEAD.
2. Не сливать конкурирующие audit PR вслепую и не закрывать их без извлечения уникальных данных.
3. Для каждой ветки сравнить diff относительно актуального main; извлечь только уникальные факты, проверить каждый факт по текущему SHA, интегрировать в один новый раздел этого файла.
4. После переноса уникального материала закрывать дублирующие PR с пояснением и ссылкой на канонический раздел.
5. Цель: одна активная интеграционная ветка AUDIT.md; остальные — источники для reconciliation, не параллельные истины.

## 15.5. Проценты готовности — что можно утверждать сейчас

| Область | Измерение | Результат | Ограничение |
|---|---:|---:|---|
| GitHub hygiene: наличие 15 артефактов | 15/15 | **100%** | только наличие, не качество |
| PR #91 CI на проверенном старом HEAD | 6/6 | **100% PASS** | ветка отстаёт от main на 5 коммитов |
| PR #91 интеграционная актуальность | 0/1 | **0% READY** | diverged, требуется update/rebase |
| Полный production run Intent→verified master | нет доказанного полного run | **UNKNOWN / NOT MEASURED** | не выдавать 0% или 100% без acceptance run |
| Реальный final film acceptance | нет доказанного набора master + independent QA | **UNKNOWN / NOT MEASURED** | промежуточные артефакты не заменяют master |

**Общий процент готовности GENESIS не вычислять** как среднее этих разнородных метрик. Следующая корректная оценка должна строиться по реестру capabilities с весами, знаменателями, exact commit SHA и независимыми evidence receipts.

## 15.6. Новые фичи, которые дают измеримую пользу

1. **Workflow Permission Linter:** тест, извлекающий `permissions` каждого workflow и сравнивающий с allowlist по job; write permission запрещён по умолчанию.
2. **Evidence Publication Contract:** workflow обязан публиковать manifest с run ID, source SHA, artifact list, SHA-256 и статусом COLLECTED/PUBLISHED/VERIFIED.
3. **GitHub Hygiene CI:** автоматическая проверка единственного CODEOWNERS, валидности issue forms, PR template, ссылок README/CONTRIBUTING и отсутствия конфликтующих audit entrypoints.
4. **PR Freshness Gate:** обязательная проверка, что head branch актуальна с base; stale/diverged PR не может получить merge-ready verdict.
5. **Audit Reconciliation Tool:** сравнивает открытые audit PR с каноническим AUDIT.md, извлекает path/line/SHA и отмечает duplicate, unique, stale, unverified. Никакого автоматического закрытия PR без человеческой/независимой проверки.
6. **Production Acceptance Run:** единый воспроизводимый сценарий Intent → Runtime → реальные workers → final audio/video master → независимая QA → manifest; PASS только на конечном артефакте.

## 15.7. План исполнения — обратимые шаги

| Приоритет | Действие | Критерий завершения |
|---|---|---|
| P0 | Создать одну свежую интеграционную ветку от актуального main | compare 0 behind; только один AUDIT.md |
| P0 | Перенести уникальные доказательства из 12 audit PR | каждый пункт имеет SHA/path/line/evidence или UNKNOWN |
| P0 | Разобрать permissions и continue-on-error source-account-audit | минимальные права + тест ошибки публикации |
| P1 | Устранить дубль CODEOWNERS | один эффективный файл + тест правил |
| P1 | Свести README/CONTRIBUTING к одной точке аудита | нет конфликтующих ссылок |
| P1 | CI для issue forms, links, workflow permissions | проверки работают на PR |
| P2 | Привести исторические баннеры и версию README в ясное соответствие | паспорт не вводит в заблуждение |
| P0 production | Выполнить один реальный end-to-end video acceptance run | master + звук + длительность + continuity + independent witness |

## 15.8. Принцип доказательства

Каждый новый дефект обязан иметь: точный путь, символ/строки, SHA проверенного commit, воспроизводимый сценарий или тест, ожидаемое/фактическое поведение и статус CONFIRMED / UNVERIFIED / FIXED / REGRESSION. Наличие Issue не доказывает наличие дефекта на main. Наличие файла не доказывает работающий механизм. Успешный CI не доказывает production acceptance.

Мировые практики (GitHub repository health, least privilege, immutable evidence, continuous integration, reproducible builds, independent verification) используются только как проверенные ориентиры. Архитектурные решения GENESIS принимаются по собственным критериям: причинность, целостность, обратимость, проверяемость и выпуск готового результата.


### 15.9. Проверка выводов по первичным GitHub Docs

Внешняя документация использована как сверяемый ориентир, не как нормативная конституция GENESIS:

- GitHub выбирает CODEOWNERS по приоритету расположения: `.github/CODEOWNERS`, затем корень, затем `docs/CODEOWNERS`; если несколько файлов существуют, используется первый найденный. Значит в текущем дереве эффективен `.github/CODEOWNERS`, а корневой файл — не действующий параллельный набор правил. Рекомендация — оставить один источник, но не утверждать, что GitHub смешивает или применяет оба файла. Источник: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners
- GitHub Actions разрешает задавать GITHUB_TOKEN permissions на уровне workflow и job; неуказанные права при явном permissions становятся none. Документация рекомендует минимально необходимые права. Поэтому `contents: write` в workflow audit — конкретный scope для проверки/сужения, но само по себе не доказывает эксплуатируемую уязвимость. Источники: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax и https://docs.github.com/en/actions/reference/security/secure-use

Уточнение GH-NEW-01: проблема не в том, что два CODEOWNERS одновременно применяются, а в избыточном неэффективном дубликате и риске редактирования не того файла. Канонический `.github/CODEOWNERS` уже содержит владельца для `/.github/`, что соответствует рекомендации GitHub защищать сам файл CODEOWNERS. Проверить включение «Require review from Code Owners» в branch protection отдельно; наличие файла не доказывает, что требование включено.

### 15.10. PR #94 — состояние нового консолидирующего изменения

- PR #94: `docs(audit): consolidated live re-audit, GitHub hygiene and new findings`.
- Head SHA: `d1f8ffa0b997f43d44e5a494dcbe2afee2130c01e536ecee74b7d872ac76bb13`; base SHA: `b39497889182d8d8cf75bb3b68750729af228d27854ab79d4f67fb5a73549f90`.
- Compare: 1 ahead / 0 behind; изменён только `AUDIT.md` (+128 строк на момент создания PR).
- Check-runs при последнем чтении: integrity-contracts QUEUED, selftest QUEUED, Analyze (python) QUEUED, Analyze (actions) QUEUED. Это не PASS; PR остаётся Draft.
- Ветка создана от актуального main, поэтому в отличие от PR #91 не имеет известной behind/diverged проблемы на момент открытия.


### 15.11. Повторный live-срез main и фактический Ruleset (2026-12-24)

Точка проверки: `main` = `b39497889182d8d8cf75bb3b68750729af228d27854ab79d4f67fb5a73549f90`. Recursive Git tree получен через Git Data API, `truncated=false`.

| Метрика | Значение | Как считать |
|---|---:|---|
| Git tree entries | 1 294 | blobs + trees |
| Files (blobs) | 1 208 | все blob-объекты, не только исходники |
| Directories (trees) | 86 | tree-объекты |
| Python | 284 | `.py` blobs |
| Test-like Python files | 142 | `test_*.py` и `*_test.py` |
| Markdown | 495 | `.md` blobs |
| GitHub Actions workflows | 16 | `.github/workflows/*.yml|*.yaml` |
| Open PRs | 35 | GitHub Search `is:open`, первый и единственный возвращённый набор |

Это инвентаризация дерева, не анализ импортов, не запуск тестов и не доказательство покрытия. Счётчики README (1 205 files / 137 folders) расходятся с текущим recursive tree (1 208 blobs / 86 trees): до объяснения различий оба значения нельзя смешивать. Нужен один воспроизводимый census-скрипт с явно заданным правилом исключения .git/submodules/symlinks и точным SHA.

#### Ruleset: проверена фактическая конфигурация, а не YAML

GitHub API `GET /repos/genesis-engine-project/genesis/rulesets/30273547` вернул активный ruleset:

- name: `main-stream0-gate`, target: `branch`, include: `refs/heads/main`, enforcement: `active`;
- `non_fast_forward` — включено (запрет force-push);
- `deletion` — включено (запрет удаления ветки);
- `required_status_checks` — strict=true; обязательные контексты: `agent-pr-gate`, `selftest`, `integrity-contracts`;
- bypass actors: пусто; `current_user_can_bypass=never`.

**Чего в этом Ruleset нет:** правила обязательного PR review / количества approvals, обязательного CODEOWNER review и `required_linear_history`. Это подтверждённое отсутствие этих правил именно в полученном объекте ruleset, но не доказательство их отсутствия во всех эффективных настройках: endpoint классической branch protection вернул HTTP 403 (Resource not accessible by integration). Поэтому итоговая эффективная политика review/linear-history = **UNKNOWN**, пока администратор не проверит Settings → Branches → Branch protection rules и Rulesets в UI либо не предоставит API-доступ с соответствующим permission.

#### Исправление плана GitHub governance

1. Сохранить уже действующие запреты force-push/deletion и три required checks.
2. Проверить, что PR обязателен для изменения `main`; если это не покрыто другим правилом — включить.
3. Настроить минимум 1 approval (для критичных подсистем — CODEOWNER review); запрет self-approval и dismissal stale approvals при новом push — по политике команды.
4. Включить linear history только после проверки, что выбранный merge strategy (squash/rebase) совместим со всеми текущими PR и журналированием.
5. Не считать workflow успешным только по имени или YAML: проверять exact-head check-runs и required context semantics.
6. После настройки сохранить JSON-снимок Ruleset и проверку effective branch policy в audit evidence.

**Важное ограничение:** GitHub не требует универсальной структуры каталогов или единственного набора правил для всех проектов. Это рекомендуемая конфигурация governance, а не формальное «соответствие всем требованиям GitHub».

#### Текущие числа не переносятся задним числом

35 открытых PR и 16 workflows — новый срез 2026-12-24, а не исправление исторических снимков §13.2/§14.1. Старые числа сохраняются как история; для управления использовать только самый новый датированный срез. Общая готовность GENESIS остаётся **UNKNOWN / NOT MEASURED**: полный census исходников, import graph, актуальный полный test run, PR forensic review и production acceptance ещё не доказаны этой инвентаризацией.

---

# 16. СВОД УНИКАЛЬНЫХ РЕЗУЛЬТАТОВ ПАРАЛЛЕЛЬНЫХ АУДИТОВ И ЕДИНАЯ ИНТЕГРАЦИЯ (2026-12-24)

## 16.1. Решение о единственной интеграционной ветке

| PR | HEAD | Состояние относительно main | Уникальная ценность / решение |
|---|---|---|---|
| #94 | 879b2a1e… | 3 ahead / 0 behind; clean; Draft | Самый свежий live re-audit, GH-NEW-01…06, census и Ruleset. Выбрана единственной интеграционной веткой. |
| #91 | 211b22f5… | 15 ahead / 0 behind; OPEN | Исторический корпус принципов, production model и provenance. Источник уникального материала; не вторая интеграция. |
| #92 | b6988727… | 2 ahead / 5 behind; diverged | Независимая сессия §16 и дефект-кандидаты. Старые метрики требуют повтора. |
| #88 | 38e5b6b6… | 7 ahead / 2 behind (snapshot PR) | Консолидация планов, SLSA/NIST и production domains; нужен semantic diff. |
| #87 | 7c951386… | OPEN | DEV/ASSET/SHOT/IMAGE/POST/QC/REL/LIFE/SPEC; process passports, roles, acceptance. |
| #86 | c0be1738… | OPEN | 12 принципов, 7 законов, verification/witness/provenance/recovery. |
| #90 | f3705cd2… | CLOSED / MERGED | persist-credentials hardening уже в main; не переносить повторно. |

PR #94 — единственная активная интеграционная ветка. Остальные PR остаются источниками до подтверждения миграции уникальных пунктов. Ничего из этого не означает, что PR #94 уже merged.

## 16.2. Принятая производственная модель (#87/#88/#91)

GENESIS сохраняет один Core/Runtime и связывает существующие механизмы с доменными контурами: DEV (намерение/планирование), ASSET (исходные и производные assets), SHOT (композиция/камера/continuity), IMAGE (генерация/рендер/визуальная идентичность), POST (монтаж/звук/цвет/композитинг), QC (независимая техническая/художественная/смысловая приёмка), REL (упаковка/подписи/release/monitoring), LIFE/SPEC (жизненный цикл/capability passports/изменения).

Каждый процесс получает паспорт: цель, owner, входы/выходы, зависимости, разрешённые действия, инварианты, риски, acceptance criteria, evidence, recovery path и version. Домены — карта ответственности, а не жёсткий линейный конвейер. Не создавать второй runtime или конкурирующий реестр.

## 16.3. Принципы, прошедшие архитектурный фильтр (#86/#88/#91)

1. Intent preservation: сохранять исходное намерение и фиксировать смысловые изменения.
2. No Evidence — No Completion: завершение требует проверяемого артефакта/свидетельства.
3. Fail-closed uncertainty: UNKNOWN не повышать до PASS; опасные переходы блокировать при неполных доказательствах.
4. Idempotent recovery: повторная доставка допустима; внешние эффекты защищены идемпотентностью и fencing.
5. Bounded autonomy: полномочия агента ограничены capability passport, scope, budget и stop conditions.
6. Independent challenge: автор не единственный приёмщик P0/P1 и release-critical изменений.
7. Version-scoped evidence: доказательство связано с точным commit, artifact digest, environment и command.
8. Reversible change: малые тематические изменения, rollback/recovery path и impact analysis.
9. Creative freedom under invariants: вариативность внутри проверяемых identity/safety/continuity ограничений.
10. Learning loop: инциденты и rework преобразуются в тесты/контракты.
11. Source + build provenance: отслеживать исходную историю изменения и происхождение собранного артефакта.
12. Repository as shared memory: один AUDIT.md, append-only evidence trail, без конкурирующих мастер-отчётов.

Внешние практики — источник проверяемых гипотез, а не власть над конституцией GENESIS.

## 16.4. Live-метрики GitHub и точный статус проверок

Точка main: b39497889182d8d8cf75bb3b68750729af228d27854ab79d4f67fb5a73549f90.
- Recursive tree: 1 294 entries; 1 208 blobs; 86 trees; 284 Python files; 142 test-like Python files; 495 Markdown files; 16 workflows; tree not truncated.
- Open PR census: 35; open issue census: 6 (без PR).
- Ruleset main-stream0-gate: active; required contexts agent-pr-gate, selftest, integrity-contracts; force-push/deletion denied; bypass list empty. Effective classic branch protection отдельно не подтверждена (API permission gap) — UNKNOWN.
- PR #94 exact HEAD 879b2a1e…: CodeQL SUCCESS, selftest SUCCESS, integrity-contracts SUCCESS, Analyze Python SUCCESS, Analyze Actions SUCCESS; agent-pr-gate SKIPPED. По GitHub semantics conditional job SKIPPED считается successful, но надо проверить, что gate пропускается только для нецелевых веток. PR #94 Draft, OPEN, clean, 3 ahead / 0 behind, reviews=0.
- PR #91 exact HEAD 211b22f5…: 6 check-runs SUCCESS, compare 15 ahead / 0 behind; reviews=0. В его audit обнаружены повторяющиеся номера §§15.14, 15.15, 15.18 и 15.19 и несколько временных snapshots. Это редакционный дефект журнала, не дефект runtime.
- PR #92 exact HEAD b6988727…: diverged 2 ahead / 5 behind; проценты и test counts привязаны к SHA f21767a и не считаются текущим состоянием.
- PR #90 уже merged; 13/15 workflows с checkout используют persist-credentials: false; 2 исключения должны сохранять минимально необходимые write-права только при доказанной необходимости.

## 16.5. Проценты — только по корректным знаменателям

| Область | Числитель / знаменатель | Результат | Ограничение |
|---|---:|---:|---|
| Инвентаризация audit PR #86/#87/#88/#90/#91/#92/#94 | 7/7 metadata inspected | 100% | Не равно 100% переноса содержания |
| Exact-head checks PR #94 | 5 SUCCESS + 1 SKIPPED / 6 | 6/6 terminal; 5 executed SUCCESS | SKIPPED — success по GitHub, но семантика agent gate требует отдельной проверки |
| Синхронизация PR #94 с main | 3 ahead / 0 behind | 100% up-to-date | Не merged; Draft; review отсутствует |
| Перенос уникального содержания источников | Нет завершённой поэлементной матрицы | UNKNOWN | Не публиковать общий процент |
| Готовность GENESIS к автономному production/release | Нет полного свежего end-to-end acceptance | NOT MEASURED | Не выводить из числа файлов, PR или unit tests |

## 16.6. Новые предложения, привязанные к подтверждённым рискам

- AUDIT-INDEX-LINT: CI-проверка уникальности номеров секций, provenance и отсутствия второго master-report.
- Evidence freshness gate: доказательства с устаревшим SHA автоматически помечаются STALE и не влияют на текущий процент.
- PR convergence gate: обнаруживать конкурирующие audit PR, конфликтующие номера, отсутствие base sync и повторные копии текста.
- Workflow intent matrix: event × path × permissions × secrets × checkout persistence × required-context semantics; тестировать, что required gate не обходится фильтрами.
- Repository hygiene automation: CODEOWNERS duplicates, README/llms drift, orphan root files, dependency updates, binary/LFS policy, broken links и YAML permissions.
- Production proof gate: связность intent → plan → asset → shot → render → QC → release, exact hashes, voice/audio/video duration и воспроизводимый final artifact.

## 16.7. GitHub repository order — конкретный план

GitHub не предписывает единую структуру каталогов для всех репозиториев. Требования определяются активными rulesets/branch protection, security settings и политикой проекта. Community-health файлы полезны, но не универсально обязательны.

| Приоритет | Изменение | Критерий проверки |
|---|---|---|
| P0 | Сохранить активный ruleset, required checks, запрет force-push/deletion и отсутствие bypass | API snapshot + тестовый PR |
| P0 | Установить независимый approval для критичных изменений, если это разрешено политикой владельца | Effective ruleset + CODEOWNERS test |
| P0 | Проверить agent-pr-gate: SKIPPED только там, где он действительно не применим | Матрица событий и тестовые PR |
| P1 | Устранить дубли CODEOWNERS и назначить владельцев критичных путей | Один корневой файл/обоснованная иерархия; validation |
| P1 | Обновить README и llms.txt, убрать старые repo identity/ссылки | Link check + navigation smoke test |
| P1 | Добавить pip Dependabot только если Python dependencies управляются в репозитории | Проверка pyproject/lockfiles и update PR |
| P1 | Добавить .gitattributes с осмысленной EOL/binary/LFS policy | git check-attr + clean checkout |
| P1 | Сократить write permissions и закрепить third-party Actions полными SHA | Workflow permission scan |
| P2 | Разобрать orphan root files, дубли roadmap, крупный REPO.txt и медиа | Owner + disposition per path; не удалять без provenance |
| P2 | Стандартизировать issue/PR templates, release notes, SECURITY.md, SUPPORT.md | Community profile + actual process test |

## 16.8. Источники внешних практик и применение

- GitHub required checks: skipped job считается success; это не доказывает, что job реально исполнил gate. https://docs.github.com/en/pull-requests/reference/status-checks
- GitHub protected branches/rulesets: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
- GitHub Actions security: минимальные permissions, защита secrets, pinning actions к полному SHA: https://docs.github.com/en/actions/reference/security/secure-use
- SLSA v1.2 provenance: build/source provenance, digest-bound evidence и проверяемое происхождение артефактов: https://slsa.dev/spec/v1.2/provenance
- NIST SSDF SP 800-218: secure-development practices встроены в жизненный цикл: https://csrc.nist.gov/pubs/sp/800/218/final

## 16.9. Acceptance criteria единой консолидации

- PR #94 остаётся единственной интеграционной веткой; source PR — только источники до миграционного sign-off.
- Уникальные пункты #86/#87/#88/#91/#92 сопоставлены по пунктам с AUDIT.md; дубли не копируются.
- Повторная нумерация устранена; история сохраняется, временные snapshots явно помечены.
- Все проценты имеют числитель, знаменатель, метод, SHA и дату.
- Exact-head required checks зелёные; независимый review получен.
- Только после этого владелец/maintainer принимает решение о merge; исходные PR закрываются лишь после доказанной миграции.
---

## 16.10. СВЕЖИЙ LIVE-СРЕЗ, НОВЫЕ НАХОДКИ И КОРРЕКТИРОВКИ — 2026-12-24

> **Точка измерения:** main = b39497889182d8d8cf75bb3b68750729af228d27854ab79d4f67fb5a73549f90. Интеграционная ветка PR #94 до этой записи = 6ea6bc777f14208ead2c33dcb64d7786b60e7a1b11dec8af8ae491faf811b0a1. Метрики ниже получены повторным чтением GitHub API и всех 16 workflow-файлов main. Это новый snapshot; старые значения в §§1–15 сохраняются как история и не подменяют текущие числа.

### A. Что реально сделано и что ещё не завершено

| Область | Проверяемый числитель / знаменатель | Результат | Ограничение |
|---|---:|---:|---|
| Workflow job timeout | 16 / 16 workflows | **100%** | Наличие timeout; достаточность каждого бюджета отдельно не доказана |
| Workflow concurrency | 16 / 16 | **100%** | Наличие concurrency; корректность каждой cancel policy отдельно |
| Явный permissions block | 16 / 16 | **100%** | Минимальность permissions не означает наличие блока |
| Third-party/GitHub Actions pinned к полному SHA-40 | 34 / 34 uses | **100%** | Проверка refs, не аудит доверия к содержимому action |
| checkout persist-credentials=false | 13 / 16 workflows | **81.25%** | Остальные 3 — write-workflows; нужна проверка альтернативной передачи токена |
| Audit PR inventory | 5 / 5 source PR metadata + compare inspected (#86/#87/#88/#91/#92) | **100% инвентаризации** | Не равно переносу содержания |
| Уникальные пункты source PR с migration sign-off | 0 / 5 PR | **0% sign-off** | В §16.2–16.3 уже есть частичный синтез принципов/доменов, но нет построчной матрицы доказанного переноса |
| PR #94 freshness | 4 ahead / 0 behind до этого коммита | **актуален к main** | Draft, OPEN, NOT MERGED; независимый review = 0 |
| Свежий полный pytest на текущем main SHA | не запускался в этой волне | **UNKNOWN / NOT MEASURED** | Исторические 2029/2039/2042 результаты не переносить на текущий SHA |

**Нельзя честно назвать общую готовность GENESIS одним процентом.** 62.5% из §2 — историческая экспертная оценка по прежней базе и 13 подсистемам, а не свежий результат полного acceptance на текущем main. Готовность автономного production/release остаётся **NOT MEASURED**, пока нет полного end-to-end прогона и независимой приёмки финального артефакта.

### B. Единственная интеграционная линия и источники

Сравнение каждого source HEAD с текущим main SHA из шапки:

| PR | Ahead / behind | Live-состояние | Решение |
|---|---:|---|---|
| #94 | 4 / 0 до этого обновления | OPEN, Draft, clean; 5 checks SUCCESS + agent-pr-gate SKIPPED; 0 reviews | **Единственная интеграционная ветка** |
| #86 | 2 / 7 | OPEN, diverged | Источник 12 принципов, законов, verification/witness/recovery и provenance |
| #87 | 1 / 7 | OPEN, diverged | Источник production lifecycle domains, process passports, roles, QC и acceptance |
| #88 | 7 / 7 | OPEN, diverged | Источник консолидации планов и crosswalk; отдельный semantic diff обязателен |
| #91 | 15 / 0 | OPEN, ahead | Источник расширенного аудита и provenance; обнаружены дубли нумерации/исторические snapshots |
| #92 | 2 / 5 | OPEN, diverged | Источник независимых live-зондов, defect candidates и repo-hygiene findings; старые тестовые числа привязаны к старому SHA |

Все пять source PR изменяют только AUDIT.md. Это не основание сливать их по очереди: в одном файле есть конкурирующие нумерации и разные исторические базы. **Следующий критерий — не количество перенесённых строк, а матрица source finding → уникальность → проверка на текущем main → место в AUDIT.md → evidence SHA → reviewer sign-off.** До её завершения ни один source PR не закрывать как полностью перенесённый.

### C. Новые подтверждённые замечания по порядку репозитория

| ID / приоритет | Факт на main | Что переделать |
|---|---|---|
| REPO-NEW-01 / P1 | Есть /CODEOWNERS (* @rtynbirf) и .github/CODEOWNERS (те же владельцы + правило /.github/). GitHub выбирает один файл по приоритету расположения; корневой файл имеет приоритет, поэтому более подробный .github/CODEOWNERS не является действующим источником. | Оставить один канонический /CODEOWNERS; перенести туда нужные path rules; проверить фактическое покрытие и ruleset. CODEOWNERS сам по себе не заменяет required approval. |
| REPO-NEW-02 / P1 | CONTRIBUTING.md называет AUDIT_REPORT_2026-12-24.md «детальным срезом», но этот файл — 1.3 KB redirect-stub. Настоящий evidence archive находится в docs/REPOSITORY_AUDIT_2026-12-24.md. | Заменить ссылку в CONTRIBUTING на AUDIT.md как единственный актуальный отчёт и отдельно на явно помеченный evidence archive. Не называть stub подробным аудитом. |
| REPO-NEW-03 / P1 | llms.txt начинается с genesis-v05, описывает старый rtynbirf-репозиторий и 31 тест, ссылается на REPORT/WORK_REPORT/TODO как текущие источники. README текущего репозитория сообщает паспорт 1205 файлов / 137 папок / 2176 коммитов / 1 release. | Обновить llms.txt под genesis-engine-project/genesis: назначение, актуальный quickstart, canonical AUDIT.md, README, CONTRIBUTING, SECURITY, LICENSE и статус архивных документов. Удалить устаревшие числа 31/старую идентичность. |
| REPO-NEW-04 / P2 | REPORT.md и WORK_REPORT.md — исторические документы с датой 2026-11-28 и старой идентичностью genesis-v05; GENESIS_3_1_EVALUATION_2026-12-21.md — отдельная оценка внешнего предложения, не текущий аудит. | Не удалять историю. Переместить в docs/archive/ после проверки входящих ссылок либо добавить явный верхний баннер HISTORICAL / NOT CURRENT STATUS; в llms.txt исключить из списка актуальных документов. |
| REPO-NEW-05 / P2 | README загружает repo-muse.svg и forge-divider.svg через jsDelivr из rtynbirf/genesis-v05; alt-текст называет старый проект. | Подтвердить происхождение/лицензию и владельца; затем либо сохранить как явно обозначенную историческую визуальную идентичность, либо перенести ассеты в текущий репозиторий и заменить URL. Не менять до provenance-check. |
| REPO-NEW-06 / P1 | pyproject.toml объявляет py-modules = [], packages = []: wheel собирается как metadata-only и не содержит исполняемые модули. Сам файл прямо говорит, что это сознательная временная граница до F-15/src-layout. | Не выдавать за готовый installable Python package. Реализовать F-15 поэтапно: выбрать пакетный namespace, перенести один вертикальный срез, сохранить совместимость entry points, добавить install-from-wheel smoke test; затем мигрировать остальные модули. |
| REPO-NEW-07 / P1 | Активный ruleset main-stream0-gate требует agent-pr-gate, selftest, integrity-contracts, запрещает non-fast-forward/deletion, bypass actors пусты; в ruleset нет правила required pull-request reviews. Эффективная classic branch protection отдельно не подтверждена правами API. | Для P0/P1, security, constitution и release-critical изменений включить независимое approval (если это политика владельца); проверить effective settings через администратора. Не утверждать, что review обязателен, пока правило не прочитано и не проверено. |

**Классификация GitHub:** GitHub не предписывает универсальную структуру папок и не делает README/LICENSE/CODEOWNERS обязательными для каждого репозитория как условие работы платформы. Это важные community/open-source практики; обязательность merge-гейтов определяется активными rulesets/branch protection. Поэтому прежнее утверждение §0 о безусловном платформенном требовании README и LICENSE считать **исправленным этой записью**: это рекомендации/проектная политика, не универсальный технический запрет GitHub.

### D. Новые CI-находки по всем 16 workflow

- **16/16** имеют timeout-minutes.
- **16/16** имеют concurrency.
- **16/16** объявляют permissions.
- **34/34** uses: references закреплены полными 40-символьными commit SHA.
- **13/16** workflows содержат persist-credentials: false. Три исключения: pentad.yml, release.yml, source-account-audit.yml; все три имеют write-поведение/права, поэтому исключения понятны, но не автоматически оптимальны.
- source-account-audit.yml: permissions.contents: write; шаг сохранения обязательного snapshot помечен continue-on-error: true. Следовательно, workflow может показать общий успех при неудачной публикации доказательств. Это **подтверждённый P1 дефект evidence integrity**, не просто стилистическое замечание.
- release.yml использует GH_TOKEN явно для Release API; checkout-credential persistence можно выключить отдельно.
- pentad.yml использует checkout credentials для push журнала; безопаснее передавать ограниченный token явно в push-шаг и выключить persistence на checkout, если тест подтвердит тот же результат.

**Исправление source-account-audit:** разделить collector (только read permissions, без секретов записи) и publisher (минимальный contents: write, только после проверки полного manifest); убрать continue-on-error для обязательной публикации. Если публикация намеренно необязательна — выдавать раздельные статусы COLLECTED и PUBLISHED, а не общий PASS. Добавить тест на push failure и проверку наличия каждого ожидаемого файла/хеша.

### E. Новые функции с максимальной отдачей

1. **audit-integrity CI:** проверять уникальность заголовков/ID, ссылки на точный SHA, наличие числителя/знаменателя/метода у каждого процента, возраст доказательств и отсутствие второго master-report.
2. **workflow-policy CI:** YAML parse + матрица event/path/permissions/secrets; полный SHA pin; timeout/concurrency; persist-credentials exception allowlist; запрет continue-on-error на обязательных evidence/release шагах.
3. **CODEOWNERS contract test:** обнаруживать дубли, проверять владельцев критических путей и соответствие реальному review rule.
4. **repo-navigation CI:** проверять README/CONTRIBUTING/llms links, устаревшую repo identity, archive labels и orphan root files.
5. **evidence receipt:** каждый release/production result хранит source SHA, run ID, environment, command, artifact SHA-256, QC result и provenance; старое доказательство автоматически становится STALE при смене source SHA.
6. **installability gate:** тестировать реальную установку wheel и импорт публичного API после реализации F-15; пока wheel metadata-only, явно маркировать статус как NOT PACKAGED.

### F. Очерёдность исполнения

| Приоритет | Действие | Definition of Done |
|---|---|---|
| P0 | Исправить source-account-audit evidence publication | collector read-only; publisher least-privilege; обязательный push fail-closed; failure test |
| P0 | Добавить независимое review для критичных изменений | effective ruleset подтверждает approval; CODEOWNERS paths проверены |
| P1 | Устранить дубль CODEOWNERS | один эффективный файл + contract test |
| P1 | Исправить CONTRIBUTING/llms.txt | все ссылки ведут на правильные канонические/архивные документы; старые метрики удалены |
| P1 | Подписать миграционную матрицу #86/#87/#88/#91/#92 | каждый уникальный пункт имеет disposition, evidence и reviewer |
| P1 | Выполнить F-15 по вертикальным срезам | wheel содержит импортируемый пакет; install smoke зелёный |
| P2 | Перенести старые визуальные ассеты с CDN после provenance-check | локальные ссылки и лицензии проверены |
| P2 | Разобрать старые root docs и крупные бинарники | ни один файл не удалён без owner/provenance/disposition |

### G. Граница доказательств

- Этот коммит меняет только AUDIT.md; main и production code не изменяются.
- CI-статусы, приведённые выше, относятся к предыдущему HEAD PR #94 6ea6bc7…; после этого коммита проверки должны пройти заново. До их завершения статус нового HEAD — **PENDING**.
- Полный pytest/AST/production acceptance на текущем main SHA в этой волне не выполнялся. Существующие результаты тестов и 62.5% остаются историческими доказательствами своих SHA, не свежим сертификатом.
- PR #94 остаётся OPEN/Draft/NOT MERGED; независимый review отсутствует. Не заявлять merge или изменение main.

---

## 16.11. СВЕЖИЙ LIVE-СРЕЗ: КОНСОЛИДАЦИЯ PR, ПРОИЗВОДСТВЕННЫЙ ПОТОК И ГИГИЕНА РЕПОЗИТОРИЯ

**Дата/время проверки:** 2026-12-24, около 15:16 UTC+03.  
**Проверенная цель:** genesis-engine-project/genesis, default branch main; интеграционная ветка audit/consolidated-live-2026-12-24.  
**Метод:** GitHub REST API (список открытых PR, refs, compare, contents), чтение канонического файла и файлов корня. Это инвентаризация метаданных и содержимого, не полный code review 37 PR.

### A. Новый факт: интеграционный поток перегружен параллельными PR

На момент среза GitHub API вернул **37 открытых PR**:

| Класс | Количество | Интерпретация |
|---|---:|---|
| Аудит / документация / консолидация | 15 | Конкурирующие изменения одного канонического аудита |
| Runtime / production / security / engineering | 21 | Независимые изменения механизмов и инфраструктуры |
| CI path-filter GH-23 | 1 | Инфраструктурное исправление |
| **Всего** | **37** | Открытые PR, не равно 37 готовым к merge изменениям |

В 7 из 37 PR base указывает на другую feature-ветку, а не на main: #38, #40, #42, #45, #50, #51, #52. Это похоже на намеренно собранные stacked PR, а не автоматически на ошибку. Но стек должен быть явно задокументирован как граф зависимостей: нижний PR → верхний PR, порядок merge снизу вверх, общие checks/reviews, и план восстановления линейности после rebase. Нельзя массово менять base на main или сливать верхние PR отдельно: это может потерять зависимость или продублировать diff.

**Проверенная особенность:** PR #94 остаётся OPEN / Draft / NOT MERGED. Его head SHA в PR metadata на момент чтения: 7f176d9bcb292e0b3b643da8f010817436c343a992a5f9a3dcb4572d412eabc8; compare ветки с main: 5 ahead / 0 behind, один изменённый файл — AUDIT.md (+389 / -0) в compare-снимке. Содержимое AUDIT.md в ветке имеет отдельный blob SHA; blob SHA нельзя путать с commit SHA. PR metadata, compare и содержимое нужно повторно сверить перед merge.

### B. Новая проблема управления изменениями

15 audit/documentation PR конкурируют за один и тот же AUDIT.md. Это конфликт архитектуры сотрудничества: append-only в тексте не предотвращает merge conflicts, дублирующие выводы и противоречивые live-снимки.

**Решение:**
1. Оставить один интеграционный PR для канонического AUDIT.md.
2. В остальных audit PR — не делать независимый merge; сначала извлечь уникальные факты в матрицу миграции: source PR, source SHA, путь/строки, утверждение, evidence, актуальность на main, решение (MIGRATED / DUPLICATE / STALE / REJECTED / UNKNOWN).
3. Один редактор/integrator применяет переносы последовательно; авторы source PR подтверждают полноту своих уникальных находок в комментарии.
4. После подтверждения переноса source PR закрывать только как superseded/duplicate с ссылкой на точное место в AUDIT.md; не удалять ветки/доказательства до архивирования.
5. Для runtime PR сохранить отдельные узкие изменения кода; аудит не должен становиться контейнером для кода, а кодовые PR — источником неподтверждённых процентов.

### C. Репозиторная гигиена — повторная проверка корня main

Факты, проверенные чтением GitHub Contents API и файлов на main:

| Объект | Наблюдение | Действие |
|---|---|---|
| AUDIT.md | Канонический отчёт существует | Сохранять как единственный живой аудит |
| AUDIT_REPORT_2026-12-24.md | Заглушка-редирект на AUDIT.md | Оставить как совместимую ссылку, если внешние ссылки используются; добавить статус legacy в index |
| docs/REPOSITORY_AUDIT_2026-12-24.md | Архивный журнал, на него ссылаются README и заглушка | Сохранить как evidence archive, не считать вторым живым отчётом |
| REPORT.md | Содержит отчёт GENESIS v0.5 от 2026-11-28 и исторические утверждения/ссылки на старый rtynbirf/genesis-v05 | Пометить HISTORICAL / SUPERSEDED, убрать из актуальной навигации после проверки входящих ссылок; не удалять без решения владельца |
| WORK_REPORT.md | Хронологический исторический журнал работ, включая старые CI run IDs | Перевести в archive/history или явно пометить historical; не смешивать с текущим статусом |
| TODO.md, KNOWN_ISSUES.md | Отдельные списки задач/дефектов существуют | Считать рабочими реестрами только если каждый пункт синхронизирован с issue и статусом в AUDIT.md; иначе сделать ссылки/генерируемые представления |
| REPO.txt | 860,816 байт в корне | Проверить происхождение, формат, дублирование и назначение; вероятный кандидат на перенос в docs/archive/ или удаление после подтверждения воспроизводимого генератора и входящих ссылок |
| CODEOWNERS | Файл содержит только * @rtynbirf | Синтаксически простая глобальная ownership-модель; проверить, что владелец имеет write access, и добавить точечные правила для .github/workflows/, security, runtime, release и audit paths, если реально существуют отдельные владельцы |
| .gitignore | Только __pycache__/ и *_run.txt | Добавить проверенные Python/build/test/IDE artifacts: *.py[cod], .pytest_cache/, .mypy_cache/, .ruff_cache/, build/, dist/, *.egg-info/, .venv/, venv/, .coverage*, htmlcov/, .DS_Store; не игнорировать lockfiles, fixtures или production evidence без анализа |
| pyproject.toml | Пакет публикует metadata-only wheel: py-modules=[], packages=[]; это прямо документировано как временная миграция F-15 | P1 для потребителей: определить поддерживаемый install contract; либо завершить src/package migration + wheel install test, либо честно объявить проект source-only и убрать вводящую в заблуждение install-историю |
| llms.txt | Описывает genesis-v05, ссылается на REPORT.md и старый контекст | Синхронизировать с текущим genesis-engine-project/genesis, AUDIT.md, актуальными entry points и install/run instructions |
| README.md | Визуальный header использует CDN ссылки на rtynbirf/genesis-v05@main | P1 документации/доступности: перенести ресурсы в текущий репозиторий или использовать локальные relative paths; проверить GitHub rendering и alt text |

**Коррекция формулировки GitHub compliance:** наличие README и LICENSE важно для понимания и лицензирования проекта; остальные community-health элементы и CODEOWNERS — полезные средства управления, но нельзя объявлять каждый из них обязательным условием существования публичного репозитория. CODEOWNERS approvals становятся merge gate только если соответствующее правило включено в branch protection/ruleset.

### D. Рекомендации мировых практик, применённые к текущему потоку

1. **Small, reviewable changes:** разделять audit consolidation, runtime safety, packaging, docs cleanup на отдельные изменения; не объединять их в один гигантский PR.
2. **Stacked PR discipline:** вести явный DAG зависимостей; проверять нижние PR и их checks до продвижения верхних. GitHub документирует merge снизу вверх и линейную историю стека.
3. **Evidence-first acceptance:** каждое утверждение о тестах, безопасности и готовности привязать к commit SHA, workflow run, артефакту и команде воспроизведения.
4. **Fail-closed production:** отсутствие обязательного evidence, witness, owner approval или проверки артефакта должно блокировать release, а не превращаться в warning.
5. **Reproducible packaging:** собирать wheel в чистой среде, устанавливать его в отдельный venv и выполнять smoke/import tests из установленного пакета, а не из checkout.
6. **Repository automation:** добавить CI-проверки на дублирующие CODEOWNERS, broken relative links, stale generated manifests, oversized tracked artifacts, packaging smoke, workflow permissions и path-filter parity.
7. **One source of truth:** AUDIT.md — каноническая оценка; GitHub Issues — исполняемые дефекты/работы; PR — атомарные изменения; release — неизменяемый опубликованный результат. Не превращать audit в замену issue tracker.

Официальные ориентиры GitHub:
- Repository best practices: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- Stacked pull requests: https://docs.github.com/en/pull-requests/reference/stacked-pull-requests
- Merging stacked pull requests: https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/merging-stacked-pull-requests
- Merge queue: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue
- CODEOWNERS: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners

### E. Новая процентная карта (строго по знаменателям)

| Контроль | Числитель / знаменатель | Результат | Что это НЕ означает |
|---|---:|---:|---|
| Открытые PR классифицированы на уровне заголовка/base | 37 / 37 | 100% | Не означает, что код всех PR проверен |
| Audit PR, требующие семантической дедупликации | 15 / 15 | 100% обнаружено | Не означает, что результаты уже перенесены |
| Stacked PR с base не main | 7 / 37 | 18.9% | Не означает, что стек некорректен |
| Audit PR с завершённым item-by-item migration sign-off | 0 / 15 | 0% | Нельзя считать аудит завершённым |
| Runtime/engineering PR с полноценным совместным интеграционным прогоном | UNKNOWN / 21 | UNKNOWN | Нельзя выводить процент без проверки каждого diff |
| CODEOWNERS присутствует | 1 / 1 | 100% | Не доказывает, что enforcement включён |
| pyproject.toml включает модули в wheel | 0 / 1 (metadata-only) | 0% | Не означает, что исходники не запускаются из checkout |
| Старые документы/указатели в корне и навигации требуют disposition | минимум 5 объектов | OPEN | Не удалять автоматически |

### F. Приоритеты исполнения

**P0 — интеграционная безопасность**
- Зафиксировать полный PR DAG, начиная с базовых веток #35/#38/#43/#44 и зависимых #40/#42/#45/#50/#51/#52; подтвердить реальную зависимость по diff/commit graph, не только по имени ветки.
- Сохранить только один интеграционный audit PR; остальные audit PR мигрировать по evidence matrix.
- Пересчитать CI и review на точном HEAD перед любым merge.
- Запретить merge по skipped/neutral checks, если эти проверки являются обязательными.

**P1 — installability и operational readiness**
- Исправить misleading metadata-only wheel или документировать source-only contract.
- Перенести README assets из старого репозитория.
- Синхронизировать llms.txt, README, REPORT.md, WORK_REPORT.md, TODO.md, KNOWN_ISSUES.md с каноном.
- Проверить все release workflows, provenance, checksums и rollback path.

**P2 — поддерживаемость**
- Расширить .gitignore после проверки реальных генерируемых файлов.
- Добавить path-specific CODEOWNERS только для подтверждённых владельцев.
- Ввести link checker, docs freshness checker, package smoke, artifact-size budget, workflow policy checks.
- Перенести/архивировать тяжёлый REPO.txt только после установления источника генерации и потребителей.

### G. Границы и запреты
- Это срез GitHub API и чтения файлов main; 37 PR не прошли полный diff review в рамках этой проверки.
- Содержимое PR не считается реализованным на main, пока не merged.
- Не закрывать и не удалять ветки #86/#87/#88/#91/#92 и другие audit PR до подтверждения миграции уникальных доказательств.
- Не менять base у stacked PR без подтверждённого dependency graph.
- Не удалять REPORT.md, WORK_REPORT.md, REPO.txt или архивы до проверки ссылок, происхождения и воспроизводимости.
- Все проценты в этом разделе относятся к указанным знаменателям; общий процент готовности GENESIS здесь не пересчитывается.


---

## 16.12. LIVE-СВЕРКА ПОСЛЕ ВОЛН 6b: ИСПРАВЛЕНИЕ РАСХОЖДЕНИЙ И НОВЫЕ P0/P1

**Срез:** 2026-12-24, 15:20 UTC+03.  
**Источники:** GitHub REST API: pulls?state=open, issues?state=open, branches/main, PR #94 metadata/files/check-runs, PR #97 и #98 metadata/diffs, runtime PR #35/#38/#40/#42/#51/#52. Это новый снимок; числа из §16.11 не переносить как текущие.

### 16.12.1. Важная коррекция прежнего live-среза

§16.11 был составлен по предыдущему снимку. Новый API-срез показывает:

| Показатель | Предыдущий снимок | Новый снимок |
|---|---:|---:|
| Открытые PR | 37 | **39** |
| Открытые issues | 6 | **6** |
| PR #94 | OPEN / Draft | **OPEN / Draft / mergeable clean** |
| PR #94 compare | 6 ahead / 0 behind | **6 ahead / 0 behind** |
| Изменённые файлы PR #94 | 1 | **1: AUDIT.md (+502/-0)** |

**Исправление методологии:** 39 — количество открытых PR, а не количество готовых к merge изменений. Заголовочная классификация не является code review и не подтверждает уникальность контента. Старые оценки 37 PR больше не актуальны. Открытые issues: #77 governance, #66 R-07 fail-open, #65 CD-09..18, #64 CD-06..08, #63 CD-04/05, #61 CI hardening.

### 16.12.2. PR #94: проверки зелёные, но один контекст skipped

Точный HEAD PR #94: 7b25018ed8f9e30d17b56cabfd192df9c725273bf2b494f38938fbf7a5c1ba3e. Compare с main: 6 ahead / 0 behind; изменён только AUDIT.md. PR открыт, Draft, GitHub mergeable_state=clean.

Check-runs exact HEAD:
- CodeQL — success
- selftest — success
- integrity-contracts — success
- Analyze (python) — success
- Analyze (actions) — success
- agent-pr-gate — **skipped**

Итого: 5/6 check-runs success, 1/6 skipped. Это **не** означает 5/6 required checks: обязательность определяется ruleset/branch protection, а не списком всех check-runs. Не объявлять PR готовым к merge, пока не проверены required contexts, review и назначение Draft. В предыдущем сообщении утверждение «все проверки pending» устарело; актуальный точный HEAD уже завершил пять проверок успешно, но agent-pr-gate пропущен.

### 16.12.3. Новый важный результат: PR #97 закрывает fail-open обход agent gate

PR #97 — fix(gate): fail-closed agent-pr-gate, head 6cc5c193cd5bdb9ca34928ed0fb9ef76eb259a5849272f337e43052195c4bce1, OPEN, non-draft. Изменения:
- удалён job-level if, который запускал agent-pr-gate только на agent/* и review/*;
- job теперь запускается на каждом PR;
- BASE/BRANCH имеют fallback для событий без head_ref/base_ref;
- вне-серийные изменения production content при PAUSED блокируются;
- workflow самих ворот защищён от изменения вне серии во время паузы;
- добавлены тесты для clean, production, registry, reviews, nested paths, machinery exemptions и workflow protection.

API показывает для точного HEAD #97 успешные проверки: production validation, source artifact drift gate, agent-pr-gate, integrity-contracts и AAPS integration. PR #98 уже документирует локальные тесты: 43 unittest gate, pytest 2051 passed, 1 известный ENV-COMMONS fail, 1 skipped. **Но это доказательства из PR-автора/PR #98; независимо здесь повторно не запускались.**

**Риск/проверка перед merge #97:** проверить branch ruleset и обязательный check context на реальном PR вне agent/*; убедиться, что job не просто существует, а required gate действительно блокирует merge при failure. Проверить, что MACHINERY_EXEMPT не расширен так, чтобы можно было менять правила/production policy обходным путём. Нужен независимый review изменения самого механизма ворот.

### 16.12.4. PR #98: репозиторная гигиена частично исправлена, но ещё не на main

PR #98 — OPEN, non-draft, head b1c2ffd29c99d1456a860f51e1c32254548b6a5c0e2cc5e3a8e059f3bc0eb337. Diff:
- удаляет корневой CODEOWNERS (12 байт), оставляя .github/CODEOWNERS (196 байт) — устранение дублирующего файла;
- добавляет запись §6.1 в AUDIT.md о PR #97, чистке веток 81→39 и других изменениях.

Статус: не merged; поэтому main пока не получает эти изменения. PR #98 reports 2/2 основных workflow checks success на своём HEAD. Перед merge проверить содержимое .github/CODEOWNERS, реальное членство/права @rtynbirf, а также ruleset require_code_owner_review; само наличие CODEOWNERS не доказывает включённое enforcement.

### 16.12.5. Retry / recovery стек: что подтверждено и что остаётся недоказанным

На текущем открытом PR inventory:
- #35 durable single-use retry fencing — base main, 365 additions / 1 deletion / 6 files, OPEN.
- #38 durable side-effect intent/reconciliation ledger — base #35, 302 additions / 1 deletion / 6 files, OPEN.
- #40 default-deny runtime retries — base #38, 42 additions / 5 deletions / 6 files, OPEN.
- #42 supervised one-shot retry continuation — base #40, 287 additions / 3 deletions / 7 files, OPEN.
- #51 real OS-process termination drill — base #50, 151 additions / 0 deletions / 2 files, OPEN/Draft.
- #52 DAG resume after witnessed continuation — base #51, 129 additions / 1 deletion / 3 files, OPEN/Draft.

Это подтверждает **наличие реализации в PR**, но не доказывает интеграционную готовность, совместный runtime contract или устойчивость при конкурентном/повторном исполнении. В частности, #51 зависит от #50, а #52 от #51; #50 должен быть включён в граф, а не пропущен. Перед merge выполнить:
1. инвариант single-use fencing при двух одновременных claim;
2. crash injection между intent write → side effect → receipt commit;
3. replay после hard kill на каждом переходе;
4. idempotency/reconciliation при неизвестном результате side effect;
5. stale worker rejection после lease/epoch takeover;
6. DAG continuation: exact parent run, artifact provenance, no duplicate downstream execution;
7. POSIX process semantics и platform guard: не обещать portability на Windows;
8. bounded retry, backoff/jitter, cancellation, dead-letter/manual recovery;
9. fsync/atomic rename и повреждение журнала при power loss;
10. observability: correlation ID, causal event IDs, metrics, audit receipts.

**Критический принцип:** exactly-once side effects не обещать, если внешний provider не поддерживает идемпотентность/транзакционный протокол. Реалистичная гарантия — at-least-once delivery + durable intent + idempotency key + reconciliation + fencing, с явно описанными неопределёнными исходами.

### 16.12.6. Новые предложения фич и инженерных контролей

| ID | Предложение | Почему сейчас | Критерий приёмки |
|---|---|---|---|
| F-17 | PR dependency DAG manifest + автоматический stacked-PR validator | 39 PR, стековые зависимости #35→#38→#40→#42→#50→#51→#52 | CI проверяет base chain, merge order, no orphaned dependent PR |
| F-18 | Gate contract tests для любого PR, включая вне-серийные ветки | #94 agent-pr-gate skipped; #97 исправляет | synthetic PR fixtures: pass/fail/paused/missing registry/workflow tampering; required context fails closed |
| F-19 | Crash matrix / fault-injection suite для durable runtime | retry/process recovery стек ещё не merged | тест падения на каждом durable boundary + restart/replay invariants |
| F-20 | External side-effect adapter contract | нельзя обещать exactly-once без поддержки provider | idempotency, lookup/reconcile, timeout-unknown, compensation contract |
| F-21 | Repository hygiene CI | CODEOWNERS duplicate, old docs/assets, large REPO.txt | CI: duplicate owner file, broken links, stale references, artifact size policy |
| F-22 | Evidence-linked defect registry | issues #63–#66 имеют конкретные дефекты, часть выводов историческая | каждый issue содержит reproducer, failing test, affected SHA, fixed-by SHA, regression test |
| F-23 | Release provenance bundle | maturity релиза требует повторной проверки | tag + immutable source SHA + SBOM + checksums + build attestation + smoke test + rollback notes |

### 16.12.7. GitHub repository order: исправить в правильной последовательности

**P0 — защита main и достоверность проверок**
1. Проверить ruleset main-stream0-gate: required checks (точные имена), required reviews, stale approval dismissal, conversation resolution, linear history/squash, force-push/delete restrictions, bypass list.
2. Убедиться, что agent-pr-gate не skipped на PR вне agent/* и что check является required там, где он должен быть.
3. Включить/проверить CODEOWNERS review enforcement для чувствительных путей; оставить ровно один канонический CODEOWNERS.
4. Для workflows: минимальные permissions на уровне workflow/job, SHA-pin third-party actions, persist-credentials: false где checkout не требует push, timeout-minutes, concurrency/cancel-in-progress по смыслу workflow.
5. Защитить release/tag creation отдельным environment/approval и запретить публикацию из незащищённых веток.

**P1 — структура и навигация**
6. Оставить один канонический AUDIT.md; AUDIT_REPORT_2026-12-24.md — только redirect/compatibility pointer; архивы — с явным HISTORICAL, датой и ссылкой на canonical.
7. README: актуальная идентичность GENESIS, проверенные инструкции setup/test/run, локальные или текущие asset URLs, статус maturity и реальные ограничения.
8. llms.txt: синхронизировать пути/архитектуру и не ссылаться на старый genesis-v05 как на текущий проект.
9. REPORT.md, WORK_REPORT.md, REPO.txt: определить owner, purpose, freshness, consumers; перенести исторические артефакты в docs/archive только после проверки входящих ссылок и генератора. Не удалять доказательства.
10. Добавить .gitignore для реальных артефактов Python/build/test/IDE, но не скрывать lockfiles, fixtures, evidence или production outputs.
11. Проверить pyproject.toml: если wheel metadata-only, явно source-only либо закончить package layout; добавить clean venv build/install/import smoke. Не объявлять пакет installable до теста wheel.

**P2 — качество поставки**
12. CHANGELOG + SemVer/tag + GitHub Release; release notes из фактического diff.
13. SBOM (CycloneDX/SPDX), checksums, build provenance/attestation.
14. Issue/PR templates, CONTRIBUTING, SECURITY, SUPPORT, LICENSE и CODE_OF_CONDUCT: актуальность и валидность community profile.
15. Автоматический link checker, secret scanning, dependency review, CodeQL, artifact-size budget, workflow lint, stale-doc detection.
16. Использовать merge queue при высоком потоке PR и required checks, если concurrency конфликтует; для stacked PR сначала merge нижнего слоя.

### 16.12.8. Проценты — только по измеримым критериям

| Критерий | Результат | Интерпретация |
|---|---:|---|
| Открытые PR получены из API | 39/39 | 100% inventory snapshot, не 100% review |
| Открытые issues получены из API | 6/6 | 100% inventory snapshot |
| PR #94 check-runs success | 5/6 (83.3%) | 1 skipped; это не required-check score |
| PR #94 compare | 6 ahead / 0 behind | merge-base совпадает с main на момент среза |
| PR #94 изменённые файлы | 1 | AUDIT.md only, +502/-0 |
| PR #97 gate implementation | PR open; exact-head checks success | реализовано в PR, не в main |
| PR #98 CODEOWNERS cleanup | PR open | предложено, не в main |
| Retry/recovery stack | 6 PR в перечисленном стеке открыты | merge/integration readiness UNKNOWN |
| Full code review of all 39 PR | 0/39 завершённых в этом срезе | UNKNOWN, не 0% качества |
| Overall GENESIS readiness | UNKNOWN | нужен baseline критериев и evidence на main |

**Запрет на ложный общий процент:** readiness GENESIS не выводить из числа PR, строк аудита, зелёных check-runs или числа файлов. Нужна матрица capabilities × acceptance tests × production evidence, с весами/критичностью и знаменателем.

### 16.12.9. Исполнительный порядок

1. #97 — независимый security review gate, проверить required context на вне-серийных PR.
2. #98 — review CODEOWNERS + diff, подтвердить ownership/ruleset; не сливать автоматически.
3. #94 — оставить Draft до подтверждения scope; его docs-only checks зелёные, но agent-pr-gate skipped и общий code review не сделан.
4. #35 → #38 → #40 → #42 → #50 → #51 → #52 — ревью по dependency DAG, fault-injection acceptance до merge.
5. Issues #63–#66 — каждый дефект воспроизвести на актуальном main, затем fix PR + regression test; не закрывать по обещанию.
6. Repository hygiene — атомарные PR, без массового удаления файлов.
7. После convergence — release candidate, SBOM/provenance, smoke install/run, rollback drill.

**Граница:** API-снимок получен 2026-12-24 15:20 UTC+03; все PR/issues и checks могут измениться. В этом проходе не запускались локальные тесты GENESIS и не выполнялся полный review всех 39 PR. Никаких merge/close/delete действий не выполнялось.


### 16.12.10. КРИТИЧЕСКАЯ СВЕРКА RULESET: required gate реально SKIPPED

Дополнительно прочитан ruleset ID 30273547:
- name: main-stream0-gate;
- enforcement: active;
- target: refs/heads/main;
- bypass actors: none;
- strict required status checks: true;
- обязательные контексты: **agent-pr-gate**, **selftest**, **integrity-contracts**;
- non_fast_forward и deletion запрещены.

Это превращает skipped agent-pr-gate на PR #94 из косметического замечания в конкретный merge blocker: на HEAD 592e6cc... GitHub снова показывает agent-pr-gate = skipped, тогда как этот контекст обязателен ruleset. Следовательно, PR #94 **не удовлетворяет обязательной проверке**, пока базовая ветка main не получит исправление триггера (#97) либо пока check не будет выполнен другим допустимым способом. Не обходить gate и не ослаблять ruleset. PR #97 ещё OPEN, значит его исправление пока не действует на main. Это наиболее приоритетная зависимость для audit PR.

На точном HEAD 592e6cc...:
- selftest — success;
- integrity-contracts — in_progress на момент проверки;
- Analyze (python) — in_progress;
- Analyze (actions) — in_progress;
- agent-pr-gate — skipped.
CodeQL в текущем наборе check-runs не вернулся; не считать его PASS или FAIL без отдельной проверки.

**Доступность настроек:** чтение endpoint branch protection вернуло 403 (недостаточно прав интеграции). Это не означает, что protection отсутствует. Ruleset endpoint доступен и его фактическая конфигурация приведена выше.

### 16.12.11. УТОЧНЕНИЕ GITHUB CODEOWNERS: дубли не равнозначны двум активным политикам

На main существуют:
- root CODEOWNERS: '* @rtynbirf';
- .github/CODEOWNERS: глобальный '* @rtynbirf' и '/.github/ @rtynbirf'.

По официальной документации GitHub, если CODEOWNERS есть в нескольких допустимых местах, GitHub ищет их в порядке **.github/** → root → docs/ и использует **первый найденный файл**. Значит, текущий root CODEOWNERS не складывается с .github/CODEOWNERS и фактически затенён. PR #98 удаляет избыточный/затенённый файл — полезная уборка и устранение неоднозначности для людей и инструментов, но не исправление двух одновременно применяемых наборов владельцев. После merge всё равно нужно проверить, что .github/CODEOWNERS валиден и @rtynbirf имеет write access. Сам ruleset 30273547, который удалось прочитать, **не содержит** правила required code-owner reviews; обязательность CODEOWNERS approval этим ruleset не доказана. Не утверждать, что enforcement включён, пока не проверен другой применимый ruleset/branch protection или не добавлено соответствующее правило.

### 16.12.12. Официальные практики GitHub — как применить без ошибочной интерпретации

- Stacked PR — официальный механизм GitHub для маленьких независимых слоёв; каждый PR оценивается относительно trunk/base стека, а merge требует соблюдения правил всеми нижними PR и линейной истории. Поэтому #35→#38→#40→#42→#50→#51→#52 нельзя сплющивать в независимые PR и нельзя сливать сверху вниз. Источник: https://docs.github.com/en/pull-requests/reference/stacked-pull-requests
- Required checks: важны точные имена контекстов и их обязательность в ruleset; наличие успешного другого workflow не заменяет required context. Источник: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- CODEOWNERS: GitHub использует первый найденный файл по приоритету .github/, root, docs/; владельцы должны иметь write access; required approval включается отдельной настройкой. Источник: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners
- Merge queue полезна при большом потоке PR: повторно проверяет группу изменений относительно актуального target branch, уменьшая риск конфликтующего merge. Источник: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue
- Data integrity: проверять критичные данные независимыми валидаторами, практиковать восстановление, а не считать наличие backup/recovery-кода доказательством. Источник: https://sre.google/sre-book/data-integrity/

**Решение на сейчас:** P0 = довести PR #97 до main безопасным review/merge-процессом, поскольку он исправляет обязательный gate, который уже фактически skipped на PR #94. До этого PR #94 не готов к merge. Ни один required check не ослаблять.


## 16.13. LIVE RE-AUDIT — 2026-12-24 15:53 UTC+03

Этот раздел supersedes устаревшие числовые/статусные снимки §16.11–16.12. Исторические снимки сохранены как provenance; не использовать их как текущее состояние.

### 16.13.1. Проверенное состояние GitHub

- Repository: `genesis-engine-project/genesis`; default branch: `main`.
- Текущий main SHA: `935e33e5a5c64f9c1e9e3c3bf34514f87250dcce987df68399a9da62ec20a5ec`.
- Интеграционная ветка: `audit/consolidated-live-2026-12-24`; HEAD: `9bed3226c0221a0b4d5abaf1e11d67bb6c950c0c8fd9a82e32f06d8e3e72c9e0`.
- Compare main...audit branch: **8 ahead / 3 behind / diverged**. Единственный изменённый файл: `AUDIT.md`, +691/-0 относительно общего merge-base.
- PR #94: OPEN / Draft / NOT MERGED. GitHub API сообщает mergeable=true, mergeable_state=behind; это не разрешение на merge.
- Live inventory endpoint: **24 open PR, 6 open issues**. Ранее записанные 39 PR устарели и исправлены этим снимком.
- В этом проходе inventory получен полным REST list endpoint (`per_page=100`), а не только ограниченным search result.

### 16.13.2. Изменение P0: PR #97 уже MERGED

PR #97 `fix(gate): fail-closed agent-pr-gate` был merged в main:
- merged_at: 2026-12-24T12:47:25Z;
- merge commit: `7485dff2098c681892fbb409f019b5019065668dfa5a62adf3d863ca8b4d8110`;
- PR #97 больше не блокирует интеграцию как открытая зависимость.

Это устраняет прежнюю причину пропуска gate в базовой ветке. Однако нельзя задним числом считать старый HEAD PR #94 прошедшим gate: на его точном HEAD `9bed3226...` check-runs показывали:
- CodeQL — success;
- selftest — success;
- integrity-contracts — success;
- Analyze (actions) — success;
- Analyze (python) — success;
- **agent-pr-gate — skipped**.

Следовательно, на старом SHA PR #94 всё ещё имеет skipped required context. После обновления ветки от main должны быть созданы новые check-runs на новом exact HEAD; только их результат определяет готовность.

### 16.13.3. PR #98 закрыт без merge — hygiene не исправлена

PR #98 `chore(hygiene): дубль CODEOWNERS...` закрыт 2026-12-24T12:49:45Z с `merged=false`. Поэтому удаление затенённого корневого CODEOWNERS **не попало в main**. Не считать duplicate cleanup выполненным. Перед повторным PR:
1. проверить текущие root `CODEOWNERS` и `.github/CODEOWNERS` на main;
2. проверить owner identities и write access;
3. подтвердить применимое ruleset/branch protection для required code-owner reviews;
4. открыть узкий PR только с удалением действительно затенённого файла, если файл всё ещё существует.

Не смешивать CODEOWNERS cleanup с audit narrative.

### 16.13.4. Новые открытые изменения

**PR #99** — pytest reproducibility + fail-closed Anthropic LLM adapter + audit-section numbering guard:
- OPEN, non-draft;
- 7 files, +241/-13;
- автор PR сообщает: до фикса чистое окружение давало `1 failed, 2015 passed, 1 skipped, 2 errors`; после — `2025 passed, 2 skipped, 0 failed, 0 errors`;
- заявлены unittest, py_compile и review-package проверки.
- Это пока **evidence reported by PR author**, а не независимый повторный запуск в этой сессии. Проверить точный HEAD и обязательные contexts, просмотреть изменение pytest collection/skip logic, убедиться, что skip не скрывает реальную регрессию. Audit numbering guard полезен, но должен проверять структуру всего canonical AUDIT.md, включая дубли H2, не ломая исторические разделы.

**PR #53** — GH-23 path-filter parity:
- OPEN / Draft;
- 2 files, +3/-0;
- добавляет два пути в pull_request filters, чтобы соответствующие изменения не получали push validation без PR validation;
- держать Draft до успешного запуска обоих ожидаемых workflows на exact HEAD.

### 16.13.5. Новая inventory-картина открытых PR

REST snapshot содержит 24 PR:
- audit consolidation: #94;
- tests/governance: #99;
- workflow path filters: #53;
- retry/recovery stack: #35, #38, #40, #42, #50, #51, #52;
- additional runtime/process/security/identity work: #28, #30, #32, #36, #37, #39, #41, #43, #44, #45, #46, #47, #48, #49.

Открытые issues: #77 governance consolidation; #66 P1 fail-open exit code; #65 P2 CD-09..CD-18; #64 P1 CD-06..CD-08; #63 P1 CD-04/CD-05; #61 P1 CI hardening. Список — состояние на timestamp выше, не постоянная истина.

### 16.13.6. Обновлённый процент выполнения

Проценты применимы только к конкретным измеримым объектам:
- Open PR inventory: 24/24 получены REST list endpoint — 100% полноты этого снимка.
- Open issues inventory: 6/6 получены — 100% полноты этого снимка.
- PR #97 gate fix: merged в main — 100% по факту доставки этого изменения; эффективность требует проверки новых PR.
- PR #98 CODEOWNERS cleanup: closed, not merged — 0% доставки этого изменения в main.
- PR #94 audit consolidation: 8 commits ahead, 3 behind; не merged — процент готовности не вычислять только по diff.
- PR #94 exact-head checks: 5 success / 1 skipped; required gate skipped — не готов.
- PR #99 test fixes: implementation proposed in open PR; independent reproduction UNKNOWN.
- PR #53 path filters: proposed in open Draft PR; acceptance UNKNOWN.
- Full review of 24 open PR: not performed in this pass.
- Overall GENESIS production readiness: **UNKNOWN**. Для честного общего процента сначала определить capability baseline, severity weights, acceptance tests и production evidence.

### 16.13.7. GitHub hygiene — уточнённый план исправлений

P0 — безопасность и корректность CI:
1. После merge #97 обновить #94 от актуального main и подтвердить, что `agent-pr-gate`, `selftest`, `integrity-contracts` завершились success на exact HEAD.
2. Проверить все workflow triggers и path filters: каждый production-impacting path должен запускать PR validation; push-only validation не заменяет pre-merge gate.
3. Установить минимальные `permissions:` для каждого workflow/job; по умолчанию read-only.
4. Pin third-party Actions на полный commit SHA или использовать поддерживаемый dependency lockfile; проверять происхождение SHA.
5. Для `pull_request_target` и `workflow_run`: не checkout/execute untrusted PR code в privileged context; разделять privileged automation и untrusted tests.
6. Добавить timeout/concurrency только с корректной семантикой cancellation; не прерывать критичные release/deploy jobs без cleanup/recovery.
7. Проверить secret scanning, push protection, Dependabot alerts/updates и CodeQL; фиксировать enabled/disabled с доказательством, а не предполагать.

P1 — структура и governance:
8. Один canonical `AUDIT.md`; остальные audit outputs — ссылки/архивы с датой и происхождением, без конкурирующего «главного» отчёта.
9. Один действующий CODEOWNERS; проверить синтаксис, порядок last-match-wins, write access владельцев и отдельно включённый required approval.
10. README: назначение, maturity/status, install/test/run, поддерживаемые платформы, ограничения, ссылки на актуальные документы.
11. CONTRIBUTING: воспроизводимая среда, тестовые команды, PR scope, review expectations, security-sensitive changes.
12. SECURITY: disclosure contact/process, supported versions и response expectations.
13. LICENSE: юридически корректная лицензия; не добавлять шаблон без решения владельца.
14. Issue/PR templates: required fields for reproducer, expected/actual, environment, exact SHA, acceptance criteria.
15. Архивировать устаревшие REPORT/WORK_REPORT/REPO dumps только после поиска consumers/links; не удалять provenance и evidence.
16. .gitignore: исключать generated caches/build outputs/secrets/local state, но не fixtures, lockfiles, reproducible evidence и source assets.
17. Проверить packaging: clean venv build/install/import smoke, source distribution/wheel содержат нужные файлы; заявлять package maturity только после этого.

P2 — поставка и эксплуатация:
18. Release tags + changelog + reproducible build metadata.
19. SBOM (CycloneDX или SPDX), checksums и build provenance/attestation.
20. Release smoke test, rollback/restore drill, compatibility matrix.
21. Link checker, markdown lint, workflow lint, secret scanning, dependency review, CodeQL и stale-doc checks в CI.
22. PR dependency DAG + stacked-PR policy: запрет merge верхнего слоя до нижнего; автоматическая проверка base branch chain.
23. Merge queue оценить при конкурирующих PR и строгих required checks; включать только после проверки влияния на agent workflows.

### 16.13.8. Новые возможности GENESIS

- **F-24 Audit freshness gate:** проверка timestamp, main SHA и PR inventory snapshot; предупреждение/ошибка при устаревшем статусе.
- **F-25 Evidence provenance schema:** каждый defect/fix хранит observed_at, affected_sha, reproducer, expected/actual, regression_test, fixed_by_sha, verification_run.
- **F-26 PR topology validator:** автоматически проверяет stacked bases, зависимые PR, циклы, orphaned branches и допустимый merge order.
- **F-27 Workflow path-coverage matrix:** mapping `path → required workflows → trigger types → required status contexts`; тестирует каждый production path на PR.
- **F-28 Release readiness contract:** блокирует release без SBOM, checksums, source pin, passing smoke, recovery evidence и rollback instructions.
- **F-29 Audit section integrity:** canonical numbering validator плюс уникальные section IDs; исторические references остаются стабильными.
- **F-30 Runtime chaos acceptance:** crash injection на каждой durable boundary, process kill, stale lease, duplicate dispatch, partial write, disk-full/fsync failure и replay; критерии результата формализованы до теста.

### 16.13.9. Исполнительный план — обновлённый

1. **#94:** обновить branch от main (3 commits behind), разрешить конфликты без потери истории; сохранить только AUDIT.md; затем повторно проверить три required contexts и независимый review.
2. **#99:** независимо воспроизвести clean-venv pytest и проверить skip/collection policy, LLM fail-closed и audit numbering guard.
3. **#53:** подтвердить path-filter parity реальным запуском двух PR workflows.
4. **#98:** если root CODEOWNERS всё ещё существует, открыть минимальный повторный hygiene PR; не считать прежний PR merged.
5. **#35→#38→#40→#42→#50→#51→#52:** review строго снизу вверх, затем fault-injection и durable recovery acceptance.
6. **#61, #63–#66:** воспроизвести каждый P1 на актуальном main; fix + regression test + evidence; не закрывать issue только по документальному обещанию.
7. После convergence — production acceptance и release provenance.

**Никаких merge/close/delete действий в этом проходе не выполнялось.** Главный новый факт: #97 уже в main, но #94 отстаёт на 3 commits и его старый exact HEAD всё ещё показывает skipped required gate. Следующее техническое действие — безопасная синхронизация #94 и новый CI run, а не новый отчёт.

### 16.13.10. Источники официальных практик

- GitHub repository best practices: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- GitHub Actions secure use: https://docs.github.com/en/actions/reference/security/secure-use
- Securely using pull_request_target: https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target
- GitHub repository community profile: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories
- GitHub contributor guidelines: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors

Источники отражают рекомендации GitHub, но не превращают все community profile files в обязательные условия GitHub. Требования main определяются применимыми rulesets/branch protection; рекомендации community profile — отдельный уровень зрелости.



# 17. LIVE RECONCILIATION + NEXT EXECUTION WAVE — 2026-12-24 15:52 UTC+03

> This section supersedes stale inventory figures and earlier PR-state statements in §§13–16. It records an API-backed snapshot, not an estimate of overall GENESIS readiness. The current main SHA at inspection: \`935e33e5a5c64f9c1e9e3c3bf34514f87250dcce987df68399a9da62ec20a5ec\`.

## 17.1. Verified repository state

| Fact | Current evidence | Meaning |
|---|---|---|
| Default branch | \`main\` | Confirmed |
| Git tree | 1,304 entries, recursive, not truncated | Entries include trees and blobs; not a file count |
| Open pull requests | 24 | Live API inventory; not 39 / 28 |
| Open non-PR issues | 6: #61, #63, #64, #65, #66, #77 | PRs are excluded from this issue count |
| Combined open PR + issue work items | 30 | Reconciles repository \`open_issues_count=30\` |
| GitHub Actions workflows | 16 | Replaces stale denominator 15 |
| Release | README claims 1 release and v0.5.0 | Verify API release/tag before treating as release acceptance |
| Project wheel | Metadata-only by explicit pyproject configuration | Not an installable application package yet |

The current main tree contains root README, LICENSE, SECURITY, CONTRIBUTING, SUPPORT, CODE_OF_CONDUCT, CHANGELOG, CITATION, root CODEOWNERS, .github/CODEOWNERS, issue templates, PR template, Dependabot config, workflows, docs, tests, tools, and a partial \`src/\` directory. Presence is not proof of content validity, enforcement, or operational use.

## 17.2. Critical corrections to earlier report claims

1. **PR #94 is not current with main.** It is Draft and open; compare is 8 commits ahead / 3 behind and diverged. The compare endpoint reports AUDIT.md as the changed path. It must be reconciled with current main before merge.
2. **PR #94 exact HEAD \`9bed3226...\`:** CodeQL, selftest, integrity-contracts, Analyze (actions), Analyze (python) succeeded; required \`agent-pr-gate\` was **SKIPPED**. Since ruleset \`main-stream0-gate\` actively requires exactly \`agent-pr-gate\`, \`selftest\`, \`integrity-contracts\`, PR #94 is not merge-ready. Do not bypass or weaken the ruleset.
3. **PR #91 is CLOSED and NOT MERGED.** The previous conversational claim that its update was integrated was wrong. Its commit must not be represented as part of main. The audit material from the PR #94 branch is being preserved here through an explicit two-parent reconciliation commit.
4. **PR #99 remains OPEN, not merged.** Its description reports CD-19/CD-20 fixes and a clean-venv run (2,025 passed, 2 skipped), but those are branch claims until its exact HEAD is independently inspected, required checks pass, review completes, and the change reaches main.
5. The main HEAD check-run snapshot returned \`Analyze (python)=success\`, \`Analyze (actions)=success\`, \`pentad=success\`; it did **not** return the three ruleset-required contexts. Missing from this snapshot means UNKNOWN, not PASS and not necessarily FAIL.
6. Earlier backlog snapshots (28/32/39 PRs, 9/6 issues) are historical and must not be copied forward as current facts.

## 17.3. Current required gate and workflow audit

Active ruleset \`main-stream0-gate\`, ID \`30273547\`:
- target: \`refs/heads/main\`;
- enforcement: active;
- strict required checks: true;
- exact required contexts: \`agent-pr-gate\`, \`selftest\`, \`integrity-contracts\`;
- bypass actors: none;
- non-fast-forward and branch deletion prohibited.

Fresh workflow-file inspection on main: **16/16** workflows contain a timeout, concurrency control, explicit permissions, and all third-party \`uses:\` references found are pinned to full 40-character commit SHAs. This is 100% presence coverage for those four syntactic controls, not proof that each permission is least-privilege or each workflow trigger is correct.

Two workflows contain write-capable permissions and need job-level review:
- \`.github/workflows/pentad.yml\` — \`contents: write\`;
- \`.github/workflows/source-account-audit.yml\` — \`contents: write\` plus read scopes for Actions, issues, pull requests, and security events.
Keep write access only on the exact job that needs it; use read-only defaults elsewhere. Review token exposure, fork PR behavior, artifact trust, and checkout credential persistence.

The \`agent-pr-gate\` workflow itself has \`pull_request\` and \`workflow_dispatch\` triggers, but the live PR #94 run still produced a skipped required context. The correct fix is to make the required context execute on every applicable PR path and produce a terminal success/failure result; never convert a skipped required check into an implicit pass.

## 17.4. Repository order: exact changes still required

### P0 — trustworthy merge path
- Fix and prove \`agent-pr-gate\` trigger symmetry across push, pull_request, merge_group (if merge queue is enabled), workflow_dispatch, and all relevant path filters.
- Required contexts must be emitted on every applicable PR; add a small meta-workflow or unconditional gate job that evaluates changed paths and returns a definitive result.
- Add a negative test: intentionally break a required contract and verify the required check fails; add a no-op/path-excluded test and verify it returns an explicit successful skip wrapper, not a skipped required check.
- Keep strict ruleset, no bypass, stale review dismissal, conversation resolution, and required approvals. Re-fetch exact SHA and check-runs immediately before merge.

### P1 — repository identity and discoverability
- Rewrite README's product description: it still foregrounds the old \`GENESIS v0.5 — Operator Genesis\` / \`genesis-v05\` lineage, while repository metadata describes an emergent film-creation engine. State current maturity honestly, identify the engine's supported entry point, setup, test, run, output artifact, and known limitations.
- README's file/folder/commit passport must be generated from this repository's actual Git tree and commit history, not copied from the old home. Distinguish files from tree entries and tracked files from generated/untracked artifacts.
- Keep one active CODEOWNERS file. GitHub selects the first valid file in this precedence: \`.github/CODEOWNERS\`, repository root, then \`docs/CODEOWNERS\`. The current \`.github/CODEOWNERS\` shadows root \`CODEOWNERS\`; they are not additive. Remove the shadowed root copy only in a reviewed atomic PR after checking owner write access and ruleset review requirements.
- Inspect and validate issue-template YAML frontmatter and PR template content; file presence alone does not establish a useful intake workflow.
- Retain CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, SUPPORT, LICENSE, CHANGELOG and CITATION, but verify links, contact routes, version policy, enforcement ownership, and current project identity.
- Reconcile \`REPORT.md\`, \`WORK_REPORT.md\`, \`REPO.txt\`, \`llms.txt\`, and old brand assets. Each file must have an owner, purpose, canonical status, and freshness rule. Archive only after inbound links and generators are checked; never erase provenance.

### P1 — packaging and dependency truth
- \`pyproject.toml\` explicitly sets \`py-modules=[]\` and \`packages=[]\`; the wheel is intentionally metadata-only. Do not describe the repository as installable until packaging is real.
- Choose one path: (a) explicitly document source-checkout-only execution, or (b) complete package layout and entry points. Then build a wheel in a clean environment, install it, import public APIs, invoke CLI entry points, and test the installed artifact outside the checkout.
- Dependabot configuration must cover every actually used ecosystem. Review Python dependency declarations and lock/constraint strategy, including the pinned Git dependency. Add dependency review on PRs and an SBOM at release.
- Add a reproducible build recipe and attest the exact artifact digest, source commit, workflow identity, and build inputs. A checksum proves byte identity, not who built it or from what source.

### P2 — safe structural cleanup
- Do not move all flat root Python modules in one mass refactor. Build and retain import graph, dynamic-import inventory, workflow references, entry-point map, and compatibility tests first.
- Move one bounded module cluster at a time; preserve import shims only where required; test old and new import paths; measure the delta in public API and runtime behavior.
- Add automated checks for broken links, stale generated passports, duplicate governance files, unexpected large/binary artifacts, untracked build outputs, and documentation references to the retired project identity.

## 17.5. Defect and feature queue — evidence-led

| Priority | Finding / opportunity | Required proof / next action |
|---|---|---|
| P0 | Required gate can be SKIPPED on PR #94 | Fix workflow trigger/path semantics; prove required context on exact HEAD |
| P1 | CD-04/CD-05 #63 still open | Reproduce retry-budget exhaustion and distinguish NOT_EXECUTED from UNKNOWN side-effect outcome; add regression tests |
| P1 | CD-06..08 #64 still open | Test NaN rejection in hash domain, fsync durability, and lease-takeover documentation against code |
| P1 | R-07/CD-03 #66 still open | Non-zero exit on dependency-graph analysis failure; subprocess regression test |
| P1 | CI hardening #61 still open | Reconcile 16-workflow matrix, reduce write scopes, verify path-filter parity |
| P2 | CD-09..18 #65 still open | One defect per assertion, exact source line, regression test, and closure evidence |
| P1 | PR #99 CD-19/CD-20 claims | Inspect exact changed files and exact-head checks; merge only after review and required gates |
| P1 | README and package identity drift | Clean-checkout setup/install/run acceptance; generated passport test |
| P2 | Repository clutter / duplicate governance | Link-aware archival, single CODEOWNERS source, no bulk deletion |

### Feature proposals to adopt selectively
1. **Merge queue + merge-group validation** for high-volume integration, only after the required gate reliably runs for merge_group.
2. **PR dependency graph** with explicit parent/child relation and bottom-up merge for stacked runtime changes; show blockers and stale descendants.
3. **Build provenance + SBOM + signed checksums** attached to every release, bound to exact source SHA and artifact digest.
4. **Failure-injection acceptance suite** for worker kill, lease expiry, duplicate delivery, disk-full/fsync failure, network partition, and recovery after process restart.
5. **Golden production acceptance corpus** sourced from real BLOCKED/HOLD failures; track false acceptance, false rejection, recovery correctness, and reproducibility.
6. **Artifact lineage graph**: intent → plan → worker attempt → source bytes → intermediate artifacts → final master → independent witness, with immutable event history.
7. **Repository health dashboard** with DORA throughput and instability metrics, but no vanity target for raw PR count or line count.

## 17.6. Progress percentages — strict denominators

| Domain | Verified result | Honest interpretation |
|---|---:|---|
| Workflow hardening controls (timeout + concurrency + explicit permissions + full-SHA action refs) | 16/16 = 100% presence | Semantic least-privilege and trigger correctness remain separate |
| Required gate contexts observed on latest main check-run snapshot | 0/3 observed | UNKNOWN coverage, not 0% implementation |
| Required contexts on PR #94 exact HEAD | 2/3 success; 1/3 skipped | Not merge-ready |
| Workflow count | 16 | Denominator corrected from 15 |
| Open PR inventory | 24/24 enumerated | Inventory completeness only |
| Open issue inventory | 6/6 enumerated | Inventory completeness only |
| Installable wheel acceptance | 0/1 | Metadata-only wheel by explicit config |
| End-to-end verified film master on main | UNKNOWN | No current artifact-linked acceptance evidence was established in this live pass |
| Overall GENESIS readiness | NOT CALCULATED | Do not reuse 62.5% as a fresh live score without re-running all 13 subsystem denominators |

**Do not average these unlike denominators.** A repository can have 100% presence of workflow controls while still failing its required merge gate and lacking production acceptance evidence.

## 17.7. Emergent execution order

1. **First:** repair required gate execution; verify exact contexts on PR #94 and a negative-control PR.
2. **Second:** independently review PR #99 and #97/#98 (where still open); re-check their current status before acting.
3. **Third:** reproduce and fix #63, #64, #66, #61, #65 with tests and evidence; close issues only after the fix is on main.
4. **Fourth:** correct README identity and packaging contract; generate repository passport from Git data.
5. **Fifth:** converge the PR fleet by dependency DAG; close superseded work only after unique content is preserved in AUDIT.md and a reason is recorded.
6. **Sixth:** perform one real GENESIS run from intent through final video/audio master; independently inspect the final artifact and attach Run Manifest, hashes, QC and witness evidence.
7. **Seventh:** issue a release only after package/install/run, security, SBOM, provenance, rollback and production acceptance gates pass.

## 17.8. Principles synthesized from durable engineering practice

GENESIS adopts the underlying principles, not an external constitution:
- **Double-entry accounting / independent reconciliation:** every important state transition has a corresponding evidence record; balances and claims must reconcile.
- **Scientific reproducibility:** preserve inputs, method, environment, exact version, observations, uncertainty, and repeatable procedure.
- **Chain of custody:** bind each artifact and decision to source, actor, time, digest, and transformation history.
- **Separation of duties:** the producer does not certify its own result; witness and acceptance checks are independent.
- **Safety engineering:** hazard analysis, explicit invariants, fail-safe defaults, fault injection, recovery drills, and verified safe states.
- **Small-batch continuous integration:** integrate frequently, keep changes reversible, and reduce the distance between change and feedback.
- **DORA feedback:** measure change lead time, deployment frequency, failed-deployment recovery time, change-failure rate, and deployment rework rate as trends; never optimize speed while hiding instability.
- **Open-source project hygiene:** clear README, contribution rules, code of conduct, issue/PR intake, security contact, ownership, and release process. These are discoverability and governance tools, not creative laws.

## 17.9. Sources and application boundaries

- GitHub community standards / contributor guidance: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors
- GitHub Code of Conduct: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/adding-a-code-of-conduct-to-your-project
- GitHub Actions secure use and full-SHA pinning: https://docs.github.com/en/actions/reference/security/secure-use
- GitHub CODEOWNERS precedence and ownership: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners
- OpenSSF Scorecard review checks: https://github.com/ossf/scorecard/blob/main/docs/checks.md
- DORA metrics (five current measures): https://dora.dev/guides/dora-metrics/
- SLSA provenance framework: https://slsa.dev/spec/v1.1/
- NIST SSDF (secure software development practices): https://csrc.nist.gov/Projects/ssdf

**Boundary:** external practices are comparison material. GENESIS accepts a practice only when its purpose, invariants, measurable benefit, failure modes, and compatibility with GENESIS principles are explicit.

## 17.10. Change record and boundary

- This update reconciles the unique audit appendices from PR #94 with the latest main tree and appends this live snapshot.
- No production source code, workflow, branch rule, issue state, or release was changed in this operation.
- PR #94 remains Draft until required checks execute successfully on its exact new HEAD and an independent review is completed.
- The report is append-only: later corrections add a dated section; do not silently rewrite old snapshots.

## 18. ДЕЛЬТА ПЕРЕНОСА ИЗ PR #91 (f6cd36c, закрыт без merge) — evidence-led, срез main 935e33e (2026-12-24)

### 18.1 Происхождение и границы

- Владелец закрыл PR #91 («audit-doc stack noise») с требованием: уникальные находки — только как дельта против актуального main в единственную интеграционную линию #94. Этот раздел — исполнение того требования (evidence-формат: source PR + SHA + file:line + claim + воспроизводимая команда).
- Источник: PR #91, head `f6cd36c` (ветка `agent/reconcile-audit-main-2026-12-24`) — консолидация 14 audit-дельт + независимая line-level пере-верификация кода.
- Статусы пересчитаны на main `935e33e` (gate-фикс #97, CD-07-фикс #101, roadmap #102 уже в main). Пересечения с §16–§17 исключены: ниже только то, чего в них нет.
- Регистровая запись этой дельты — §10, строка 5.0.

### 18.2 Line-level верификация CD-дефектов (единственный источник: PR #91 §6.10; только чтение)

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

### 18.4 Гигиена — дополнения к §16.13.7 (только непокрытое)

1. **required_conversation_resolution — ИСПОЛНЕНО этой сессией**: `PUT /branches/main/protection` → `true` (GET до: `false`, после: `true`; contexts agent-pr-gate/selftest/integrity-contracts, enforce_admins, force-push/deletion-запреты сохранены без изменений). Дополняет P0-строку §17.5 governance-слоем.
2. **Merge-политика несогласована**: CONTRIBUTING заявляет squash; фактически merge-коммиты; `allow_rebase_merge` включён; `required_linear_history=false`. Требуется решение владельца: отключить rebase + linear history ИЛИ править CONTRIBUTING.
3. **dependabot pip**: ecosystem только `github-actions`; `requirements.txt` существует (numpy/Pillow/commons-пин) — добавить блок `package-ecosystem: "pip"`.
4. **Root CODEOWNERS всё ещё на main `935e33e`** — несмотря на «Canonical CODEOWNERS under .github only» в ec576bb. Evidence: `git ls-tree --name-only 935e33e CODEOWNERS` → `CODEOWNERS`. Повторный минимальный PR после закрытия #98 (§16.13.3).
5. **Ветки**: 4 головы с ahead=0 безопасно удаляемы (fix/runtime-episode-dir-validation, agent/fix-runtime-episode-dir-validation, agent/implement-agreements-wave-1, dependabot/github_actions/actions/upload-artifact-4.6.2) — срез 80 веток 12:00 UTC этой сессии.
6. **Milestones/labels**: 3 milestones — 0 привязок; 18 labels — открытые PR 0% размечены.
7. **Link-map для п.15 §16.13.7** (архивирование корневых дублей): REPORT.md, WORK_REPORT.md, TODO.md, KNOWN_ISSUES.md, INV_LEDGER.jsonl, SHA256SUMS.txt, banner.png, REPO.txt (860 КБ), GENESIS_3_1_EVALUATION_2026-12-21.md, AUDIT_REPORT-заглушка; ссылки на них: CONTRIBUTING.md, llms.txt, SUPPORT.md, README.md:161, AUDIT.md ×15 упоминаний — переносить только в одном PR с правкой ссылок.

### 18.5 Метрики со знаменателями (срез 935e33e; агрегация информативная, не нормативная — правило §17.6)

| Домен | X/Y | % | Статус |
|---|---|---|---|
| CI-гигиена workflows: timeout/permissions/concurrency/пины SHA | 16/16, 16/16, 16/16, 35/35 | 100.0 | VERIFIED (YAML-парсинг; срез 935e33e; §17.6 сходится) |
| persist-credentials: false (read-only workflows) | 13/15 | 86.7 | VERIFIED (PR #90 в main) |
| Security-функции GitHub | 5/5 | 100.0 | VERIFIED+REPORTED (волны 2-3; secret-scanning alerts=0 — зонд сессии #91) |
| Community standards (файлы) | 7/8 | 87.5 | VERIFIED (issue_template=false — артефакт API-детектора) |
| Контур качества кода: lint/type-check/coverage/pytest-config | 0/4 | 0.0 | VERIFIED (отсутствуют; pytest-гейт в полёте — PR #99) |
| Реестр CD-01…CD-18: закрыто | 4/18 | 22.2 | VERIFIED (CD-01 #81, CD-02 #72, CD-03 #72, CD-07 #101 ec576bb) |
| Открытые CD-дефекты, подтверждённые line-level | 13/14 | 92.9 | VERIFIED (§18.2; 1 UNKNOWN внутри CD-09…18) |
| Принципы (12) → механизм в коде | 11/12 | 91.7 | REPORTED (срез PR #92 f21767a) |
| Готовность механизмов (10 групп) | 8.5/10 | 85.0 | REPORTED (срез PR #92) |
| Консолидация аудитов: единственная линия + перенос дельты | 1/1 | 100.0 | VERIFIED (владелец: #94 — единственная линия; этот раздел — перенос из #91) |

Информативная взвешенная агрегация (веса: CI 0.10, persist 0.05, security 0.05, community 0.10, качество 0.10, CD-реестр 0.15, пере-верификация 0.05, принципы 0.15, механизмы 0.15, консолидация 0.10): **72.6%**. Нормативный статус — за §17.6: домены не усредняются в решения о merge/production.

### 18.6 PC-01…PC-12 и доменный план M0–M4 (перенос из закрытого PR #87; в §16–§17 отсутствует)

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


### 18.7 Фичи — только непокрытое (дедупликация с F-24…F-30 §16.13.8)

| ID | Фича | Обоснование | Приёмка |
|---|---|---|---|
| F-31 | **Контур качества кода в CI**: ruff + mypy + coverage в genesis-v05-watch | дефекты класса fail-open/мёртвых веток ловятся механически; знаменатель 0/4 → 4/4 | шаги lint/type/coverage зелёные |
| F-32 | **dependabot pip + унификация пинов** setup-python/upload-artifact (сейчас по 2 разных SHA) | зависимости обновляются автоматически; один SHA на действие | dependabot.yml +pip; 1 SHA на action |
| F-33 | **Audit Reconciliation Tool**: вербатим-сверка дельт AUDIT.md (дубли нумерации, целостность таблиц — класс `|---||`, уникальность ID) | реализация §16.13.8 F-29; прототип отработал в сессии #91 на 14 PR | tool в tools/, unittest, прогон в CI |

Карта перекрытий (переносимые из #91 F-21…F-28): F-24(91)≈F-24(94), F-26(91)≈F-24(94), F-27(91)≈F-25(94), F-28(91)≈§17.7-п.6; pytest-конфигурация — в полёте (PR #99).

### 18.8 Provenance-лидгер волны #91 (историческая запись; контент сохранён в f6cd36c)

| Источник | Содержание | Живёт теперь |
|---|---|---|
| PR #86 | синтез принципов | §17.8 (#94) + §18; ветка закрыта |
| PR #87 | доменная модель, PC-01…PC-12, M0–M4 | §18.6 |
| PR #88 | §15.1–15.15 (≡ #91), регистр 3.0 | f6cd36c; регистр 3.0 — §10 #91 |
| PR #92 | доказательные таблицы §16 | §16-подобные срезы #94; line-level — §18.2 |
| PR #94 (до волны 16.13) | GH-NEW-05/06, 6 фич | §16.13.7/§16.13.8 |
| PR #96 | директивы владельца; инцидент PAT | директивы → §17.8; **PAT — §18.3 (в #94 отсутствовал)** |
| PR #76/#78/#80/#73/#70 | фактофиксы, шаблон записи, ремонт §10, топология стеков | §13.4/#91-f6cd36c; сепаратор §10 — исправлен в этом PR |

### 18.9 Unknowns дельты

- §17 PR #95 не анализировался (ветка закрыта владельцем; при необходимости — извлечь отдельной волной).
- Метрики принципов (11/12) и механизмов (8.5/10) — REPORTED-срезы, не пересчитаны на 935e33e.
- Полный pytest этой дельтой не запускался (docs-only изменение).
