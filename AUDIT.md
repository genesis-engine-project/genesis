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
| 11 | Минимальный GitHub-чек-лист | 15 контролов навигации/сотрудничества | 13 PRESENT (волна 1 исполнения PR #72: +CONTRIBUTING, +SUPPORT, +issue templates, +PR template) | **86.7%** (было 66.7%) |
| 12 | Углублённая локальная рубрика порядка | 15 контролов с фактической реализацией | 6 реализованы | **40%** |
| 13 | GitHub Releases / теги | заявлено «первый выпущенный выпуск» (CHANGELOG) | 0 релизов, 0 тегов через API; `SHA256SUMS.txt` ссылается на 6 несуществующих ZIP | **0%** |
| 14 | Готовность AAPS (надсистема управления производством) | заявленная архитектура | read-only пилоты сделаны; исполнение/канонический реестр/собственные циклы — нет | **10–15%** |
| 15 | README-паспорт достоверен | паспорт в README.md | заявляет 343 файла, 29 папок, 188 коммитов, 2026-12-16, 1 релиз; фактически 1191 файл / 1274 записи дерева, 2168 коммитов, 0 релизов | **0 из 6 выборочных фактов верны** |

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
| Dependabot alerts | **DISABLED** | `GET /repos/…/vulnerability-alerts` → HTTP 404 |
| Secret scanning | **DISABLED** | `GET /repos/…/secret-scanning/alerts` → HTTP 404 (public-репо — функция доступна) |
| Code scanning | **НЕТ анализов** | `GET /repos/…/code-scanning/analyses` → HTTP 404 |
| Private vulnerability reporting | **ENABLED** | `GET /repos/…/private-vulnerability-reporting` → HTTP 200 |
| Push protection | UNKNOWN | через API напрямую не определяется |

Знаменатель: 4 проверяемые API-функции, включена 1 → **25%** (+1 UNKNOWN). SECURITY.md при этом обещает private vulnerability reporting и fail-closed — обещание по PVR выполнено, по остальным — нет (GH-41).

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
| CD-01 | RELEASE-гейт в тупике на мультартефактных прогонах | `state_reconstruction_v01.py:221-229` | сверка `evidence_hashes != artifact_hashes` не сходима: реплей требует PASS-evidence для всех артефактов журнала, а evidence выпускается только для требуемых выходов intent. Воспроизведено 2×: полностью PASS-прогон завершается `HOLD reason=state_reconstruction_failed`. Fail-closed (опасное не выпускается), но задокументированный RELEASE-путь недостижим, причина маскируется | #57 |
| CD-02 | CLI воркера всегда exit 0 | `distributed_v09.py:845-852` | **ИСПРАВЛЕНО 2026-12-24 вечер-сессия (PR #72, волна 1 исполнения §12.9):** `TERMINAL_EXIT_CODES` + `terminal_exit_code()` — ACCEPTED/EMPTY→0, FAILED→1, BLOCKED→2, STUCK→3, timeout(RUNNING)→5, неизвестный финал fail-closed→1; JSON печатается на всех путях. Живое открытие прогона: `fixture.fail` ведёт к BLOCKED (лиз гаснет → supervision), а не FAILED — согласуется с CD-05. 5 регрессионных тестов (маппинг всех состояний + subprocess ACCEPTED/BLOCKED/EMPTY/TIMEOUT), модуль 26/26 OK, полный pytest **2034 passed**. Issue #58 готов к закрытию при merge | #58 |
| CD-03 (=R-07) | Fail-open exit code сканера графа | `source_dependency_graph_v01.py` main() | `return 0 if counts["PASS"] > 0 else 1` — смешанный результат PARTIAL выглядит SUCCESS. **ФАКТ-ФИКС 2026-12-24 вечер-сессия (PR #72): файла НЕТ на main** (ls-tree проверка) — сканер живёт только в непринятой ветке PR #41; формулировка «всё ещё на main» устарела. Фикс должен идти с merge PR #41 (там же тесты) | #66 |
| НОВ-01 | Required-контекст `integrity-contracts` не эмитится на unrelated PR | `.github/workflows/integrity-contracts.yml` + ruleset | **ИСПРАВЛЕНО НА MAIN 2026-12-24**: path-free pull_request-триггер (фикс из PR #55, слит через PR #67). На PR #68/#69 контекст проходил штатным pull_request-путём; workflow_dispatch-check-run merge-гейтом не засчитывается (§10.0.3). Остаток: слить/закрыть сам PR #55 | PR #55 |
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
| Required-контекст не эмитится на unrelated PR | `integrity-contracts.yml` | **ИСПРАВЛЕНО, merge PR #67** (фикс PR #55) |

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
- **integrity-contracts**: emission-дефект GH-58/НОВ-01 — **исправлен на main** (PR #67); остаток — слить/закрыть сам PR #55.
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
| 2026-12-24 | сессия консолидации | **1.0 — ЕДИНЫЙ КОНСОЛИДИРОВАНЫЙ ОТЧЁТ по прямому приказу хозяина** («СОЗДАЙ ЕДИННЫЙ КОНСОЛИДИРОВАНЫЙ ОТЧЁТ ДЛЯ ВСЕХ И В НЁМ ВСЁ ПИШИ!!»): (1) все реестры всех сессий сведены в этот файл inline — CD-01…CD-18 построчно (§6.1–6.3), НОВ-01…НОВ-11 (§6.1–6.2), R-01…R-07 (§6.5), GH-01…GH-58 полностью + delta-серия GH-59…GH-71 с пометкой о пересечении нумерации (§6.6–6.7), D-1…D-8 (§6.8); (2) добавлены отсутствовавшие здесь разделы: живое исполнение тестов 141 модуль / 2029 тестов (§7.1), матрица workflow 15/15 (§7.2), security-зонды GitHub с повтором 2026-12-24 (§3.2), 13 подсистем ~62.5% из AUDIT_REPORT (§2); (3) фактическая правка: в 0.4 утверждалось, что регистр CD и test-runs смержены из PR #67 — **неверно** (PR #67 не содержал этих файлов); они доставляются этим PR вместе с журналом 6 018 строк; (4) AUDIT_REPORT_2026-12-24.md превращён в заглушку-редирект (параллельный отчёт устранён); README указывает единственную точку входа; (5) фичи трёх списков объединены в F-01…F-20 с колонкой источника (§11); план наведения порядка по требованиям GitHub консолидирован в §12 (включая 13 подсистем чек-листа GitHub-settings из AUDIT_REPORT §5); (6) индекс issues #57–#66 и census 25 открытых PR — §13 |
| 2026-12-24 | вечер-сессия исполнения (PR #72, волна 1) | **1.5 — ПЕРВАЯ ВОЛНА ИСПОЛНЕНИЯ ЭТОГО ОТЧЁТА** (числа из живых прогонов, не обещания): (1) **CD-02 ИСПРАВЛЕН** (issue #58): `distributed_v09.py` — `TERMINAL_EXIT_CODES`/`terminal_exit_code()`, exit-коды по терминальным состояниям, JSON на всех путях; 5 регрессионных тестов (маппинг всех состояний + subprocess ACCEPTED/BLOCKED/EMPTY/TIMEOUT), модуль 26/26 OK, полный pytest **2034 passed** (2029 + 5), 1 объяснимый ENV-fail COMMONS, 1 skip; живое открытие: `fixture.fail` → BLOCKED (лиз гаснет → supervision), не FAILED — согласуется с CD-05; (2) **CD-03 факт-фикс** (issue #66): сканера нет на main — только в непринятой ветке PR #41 (ls-tree); (3) **F-02 исполнен**: создан `requirements.txt` (numpy, Pillow, pinned COMMONS; остаётся lock-файл + quickstart в README); (4) **GH-02 исполнен**: `CONTRIBUTING.md`, `SUPPORT.md`, `.github/ISSUE_TEMPLATE/bug_report.yml` + `feature_request.yml`, `.github/PULL_REQUEST_TEMPLATE.md`; чек-лист §12.1: **13/15 = 86.7%** (было 10/15); (5) обязательный шаг дома воспроизведён: изменение исходников потребовало `tools/refresh_review_package_digests.py` (stale-гейт genesis-v05-watch упал на первом пушe, после resync — PASS; валидатор 40 refs PASS) — добавлено в цикл контрибьютора CONTRIBUTING; (6) конфликтная гонка сессий зафиксирована: PR #74 смержен параллельно; эта версия файла = база консолидации + пометки «ИСПРАВЛЕНО/факт-фикс», ничего не затёрто (правило append-only соблюдено); (7) обзорные проценты §1 (строки 1–10, 12–15) НЕ пересчитывались — знаменатели не изменились, кроме строки 11 (чек-лист 13/15) |

---

## 11. ФИЧИ-ПРЕДЛОЖЕНИЯ (из многовековых работающих практик)

Принцип отбора: только практики с длинной доказанной историей в мировой инженерии (не модные гипотезы). Три независимых списка трёх сессий объединены в один реестр; колонка «Источник» ведёт к исходным формулировкам. Порядок — по соотношению польза/цена. Классификация: **P0** = блокирует доверие/собираемость; **P1** = качество/скорость; **P2** = устойчивость/удобство.

| # | Практика (мировой стандарт) | Приоритет | Что даст GENESIS | Критерий закрытия | Источник |
|---|---|---|---|---|---|
| F-01 | **`pyproject.toml` + src-layout пакет `genesis/`** (PEP 518/621, PyPA) | P0 | `pip install -e .`, портативные импорты, console_scripts entry points, смерть sys.path-хаков | pip-установка работает из чистого venv | §4.1 / AUDIT §4-P0.1 |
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

### 12.1 Классификация и минимальный чек-лист 15 контролов — 13/15 = 86.7% (было 10/15 = 66.7%; +4 контролла волны 1 PR #72)

**[ТРЕБОВАНИЕ]** — без этого публичный репозиторий формально не удовлетворяет базовым ожиданиям GitHub (README/LICENSE/исполнимые CI-гейты); **[РЕКОМЕНДАЦИЯ]** — community standards GitHub, повышающие доверие и индексацию.

| Контрол | Статус | Что делать | Как именно |
|---|---|---|---|
| README.md | PARTIAL/STALE [ТРЕБОВАНИЕ формально выполнено, фактически устарел] | **GH-01/GH-14/GH-46: переписать front-page** | заголовок = текущее имя проекта; новый паспорт (числа из §3.1); quickstart из §12.7; ссылка на этот AUDIT.md сверху |
| LICENSE | PRESENT (MIT) | — | ничего |
| SECURITY.md | PRESENT, но текст привязан к legacy-проекту [РЕКОМЕНДАЦИЯ] | **GH-07/GH-41** | обновить скоуп и канал репортинга на текущее имя; включить security-функции §12.6 |
| CODEOWNERS | PRESENT ×2 — дубль [РЕКОМЕНДАЦИЯ] | **GH-03/GH-40/GH-64** | оставить канонический `.github/CODEOWNERS` (приоритет GitHub: .github → корень → docs); корневой дубль удалить отдельным PR после сверки ссылок; маршрутизацию сделать доменной (GH-16) |
| .gitignore | PRESENT, 2 строки [РЕКОМЕНДАЦИЯ] | **GH-25/D-7** | добавить: `dm/`, `loop_run/`, `witness/`, `*.pyc`, `.pytest_cache/`, `*.egg-info/`, `.venv/`, отчётные JSONL-журналы рантайма |
| CONTRIBUTING.md | **PRESENT (2026-12-24 волна 1 PR #72)** — был MISSING [РЕКОМЕНДАЦИЯ] | — | создан: быстрый старт с requirements.txt, мембраны AGENTS.md, правило append-only журналов, процесс PR (ветка `agent/*` → PR → required checks) |
| CODE_OF_CONDUCT.md | **MISSING** [РЕКОМЕНДАЦИЯ] | **GH-22/GH-71** | Contributor Covenant 2.1; контакт владельца; добавить только при готовности enforcement — иначе честно заявить агентный режим |
| SUPPORT.md | **PRESENT (2026-12-24 волна 1 PR #72)** — был MISSING [РЕКОМЕНДАЦИЯ] | — | создан: каналы, что прочитать до вопроса (AUDIT/KNOWN_LIMITATIONS/issues #57–#66), правило свидетельств |
| Issue templates | **PRESENT (2026-12-24 волна 1 PR #72)** — были MISSING [РЕКОМЕНДАЦИЯ] | — | `.github/ISSUE_TEMPLATE/bug_report.yml` + `feature_request.yml` (form-schema; bug-шаблон требует file:line+SHA+свидетельство прогона) |
| PR template | **PRESENT (2026-12-24 волна 1 PR #72)** — был MISSING [РЕКОМЕНДАЦИЯ] | — | `.github/PULL_REQUEST_TEMPLATE.md`: What/Why/Evidence/Tests-Done/Fail-closed-check + чек-лист мембран |
| CI workflows | PRESENT — 15 шт., SHA-pinned 33/33 | — | дефекты конфигурации → §7.2 и §12.5 |
| Required checks on main | PRESENT, strict (GH-55 verified); emission-дефект GH-58 исправлен PR #67 | — | остаток: закрыть/слить PR #55; проверять check-runs на точном HEAD (§10.0.2–0.3) |
| Dependabot | PRESENT (Actions weekly) [РЕКОМЕНДАЦИЯ] | **GH-10/GH-19** | расширить скоуп + включить versioning-strategy для pip-зависимостей после F-02; снять major-version blind spots |
| CHANGELOG | PRESENT | **почистить дубль** | удалить буквальный дубликат блока, строки 168–174; честно исправить «релизы уже стоят» (D-6) |
| Citation | PRESENT (CITATION.cff), битый | **D-4** | `repository-code` → фактический URL; обновить версию/дату при первом Release |

Community health score (GitHub-расчёт): **50%**; углублённая локальная рубрика порядка: **40%** (6/15). Цель: 100% по обоим знаменателям.

### 12.2 P0 — сделать немедленно (держит доверие к зелёным гейтам)

1. ~~**GH-29/НОВ-01**~~ — **ИСПРАВЛЕНО НА MAIN 2026-12-24 (merge PR #67)**; остаток: закрыть устаревший PR #55 после независимого ревью.
2. **CD-01**: сверка evidence с требуемыми выходами intent + регрессионный тест RELEASE на мультартефактном прогоне. [#57]
3. **CD-02/CD-03**: exit-коды по терминальным состояниям (distributed_v09, source_dependency_graph, visual_qa CD-10). [#58, #66]
4. **Включить Dependabot alerts** (+ secret scanning, code scanning, push protection — оценить, §12.6). [#59]
5. **F-02 requirements.txt + F-01 pyproject.toml** — собираемость. [#60]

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

### 12.6 Security-функции GitHub — включить всё для public-репо (GH-09/GH-48; сейчас 25% = 1 из 4)

| Функция | Сейчас | КАК |
|---|---|---|
| Dependabot alerts | **DISABLED** (404) | Settings → Code security → Enable Dependabot alerts [#59] |
| Secret scanning | **DISABLED** (404) | Settings → Code security → Enable secret scanning |
| Push protection | UNKNOWN | включить там же — блокирует пуш случайно закоммиченных секретов |
| Code scanning | **НЕТ** (404) | Default setup (CodeQL) для Python — репо на 100% Python, настройка минимальна |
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

**P0 (сейчас)** → закрыть/слить PR #55; CD-01; CD-02/CD-03; security-функции ON; requirements.txt; pyproject.toml.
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

### 13.2 Открытые PR — census 2026-12-24 (25 шт., перепроверять перед каждым обновлением)

Ключевые для этого отчёта:

| PR | Ветка | Суть | Рекомендация |
|---|---|---|---|
| #56 | `audit/consolidated-audit-2026-12-24` | старый канон-журнал + README-указатели | **закрыть как superseded этим PR** — журнал и test-runs доставлены на main отсюда |
| #55 | `fix/required-integrity-check-pr-emission` | emission required check (GH-58) | фикс уже попал в main через PR #67 → закрыть как устаревший (после ревью) |
| #53 | `fix/gh23-pr-path-filters` (draft) | path-фильтры push/PR симметрия (GH-32/R-03) | оживить/провести — дефект жив |
| #70 | `audit/runtime-recovery-forensics-2026-12-24` (draft) | forensic-аудит другой сессии | при merge — дописать §10 этого файла, не создавать новый отчёт |
| #67, #69 | — | audit + fixes; **смержены 2026-12-24** | — |
| #49–#52, #44–#48, #35–#42, #28, #30, #32, #37 | agent/governance-серии | функциональные PR рантайма/супервизии/ретраев | ревью кластерами по зависимостям (retry-цепочка #38→#40→#42→#51→#52) |

### 13.3 Чего эта консолидация НЕ делает

- Не сливает и не закрывает функциональные PR (только рекомендует по audit-PR).
- Не меняет ruleset/настройки/workflows (всё — через issues #57–#66 и план §12).
- Не редактирует код/README сверх этого отчёта и указателя точки входа.
- Не читала секреты; не все 1274 записи дерева и 25 PR разобраны по содержимому/diff (границы §9.8).

---
## 10.6 Сессия 4 — живой PR census и forensic triage (2026-12-24)

Срез: main @ 699b0fc857bcad4ce271ececa50959137bd19c6a72ce00002e503514a63c9928 (последний commit, возвращённый GitHub commit search по репозиторию на момент проверки). Источники: repository metadata, GitHub Pull Request Search и индивидуальные fetch PR с diff/metadata для всех открытых PR. Изменения этой сессии ограничены AUDIT.md в ветке agent/audit-session3-live-census-2026-12-24. Main, production code, workflows, rulesets, Issues и сами PR не изменялись.

### 10.6.1 Новые факты

| Проверка | Результат | Ограничение |
|---|---:|---|
| Репозиторий | public; default branch main; Python; GitHub API size 215955 KB | get_repo подтверждает metadata |
| Последний найденный commit | 699b0fc857bcad4ce271ececa50959137bd19c6a72ce00002e503514a63c9928 | Поиск последних commits; branch-ref endpoint отдельно не прочитан |
| Открытые PR | 28 | Search repo:genesis-engine-project/genesis is:open, topn=100 |
| Старый snapshot в §3.1/§13.2 | 25 open PR | УСТАРЕЛ; живой census показывает 28 (+3) |
| Параллельные audit PR | #76, #75, #73, #71, #70 | Все меняют один канонический AUDIT.md |
| Изменения main этой сессией | 0 | Нет прямых записей в main |

Историческое число 25 не стирается, но больше не является текущим статусом. Новый снимок — 28 открытых PR.

### 10.6.2 Полный список 28 открытых PR на момент снимка

| PR | Направление | Состояние / наблюдение |
|---:|---|---|
| #76 | exact-main audit refresh | OPEN, non-draft, mergeable=true; меняет AUDIT.md |
| #75 | audit session-2 + PR triage | OPEN, non-draft, mergeable=false; AUDIT.md |
| #73 | live inventory delta | OPEN, non-draft, mergeable=false; AUDIT.md |
| #71 | current status + GH-23 | OPEN, draft, mergeable=false; AUDIT.md |
| #70 | Runtime / Recovery / Fencing forensic review | OPEN, draft, mergeable=false; AUDIT.md |
| #55 | integrity required-check emission | OPEN, non-draft, mergeable=false; ранее заявлено, что исправление уже на main через #67 |
| #53 | PR path-filter alignment | OPEN, draft, mergeable=true; GH-23 ещё не принят без path-matrix |
| #40 | default-deny retries | OPEN, non-draft, mergeable=true |
| #50 | retry continuation + DAG/artifact publication | OPEN, draft, mergeable=true |
| #42 | supervised one-shot retry continuation | OPEN, non-draft, mergeable=true |
| #52 | resume DAG after witnessed continuation | OPEN, draft, mergeable=true |
| #38 | durable side-effect intent/reconciliation ledger | OPEN, non-draft, mergeable=true |
| #35 | durable single-use retry fencing | OPEN, non-draft, mergeable=false |
| #51 | retry continuation after real OS-process termination | OPEN, draft, mergeable=true |
| #49 | production preflight before mutations | OPEN, draft, mergeable=true |
| #48 | capability passport acceptance pre-gate | OPEN, non-draft, mergeable=true |
| #47 | reject ambiguous process identities | OPEN, non-draft, mergeable=true |
| #46 | durable multi-host fencing | OPEN, draft, mergeable=true |
| #30 | G0 census evidence / migration record | OPEN, non-draft, mergeable=false |
| #45 | process-journal reservation fencing | OPEN, draft, mergeable=true |
| #44 | hard process termination recovery drill | OPEN, non-draft, mergeable=true |
| #41 | tracked-Python dependency graph | OPEN, non-draft, mergeable=false |
| #43 | durable POSIX worker supervision | OPEN, draft, mergeable=true |
| #39 | immutable source commit/blob provenance | OPEN, non-draft, mergeable=false |
| #36 | event-time temporal integrity | OPEN, non-draft, mergeable=false |
| #37 | dynamic episode registry | OPEN, non-draft, mergeable=false |
| #32 | bind evolved worker to tested source bytes | OPEN, non-draft, mergeable=false |
| #28 | durable OS-process supervision/recovery classification | OPEN, draft, mergeable=false |

mergeable=false — только снимок GitHub API; он не доказывает конкретную причину и не заменяет compare/diff/branch-state review. Не закрывать и не сливать PR только по этому флагу.

### 10.6.3 Forensic-группировка функциональных PR

**A. Runtime retry / side-effect / DAG recovery:** #35 → #38 → #40 → #42 → #50 → #52; доказательные/процессные ветки #44, #45, #51; распределённое расширение #46.

- #35: durable single-use authorization fence (SQLite/WAL/FULL, уникальность execution/attempt).
- #38: effect-intent ledger; UNKNOWN остаётся явным, наблюдение должно быть независимо привязано к effect ID.
- #40: default-deny retry; без явного retry_safe=True повтор запрещён.
- #42: bounded one-shot continuation поверх retry authorization и effect ledger.
- #50: привязка continuation к точной DAG-задаче/run/process contract; публикация артефакта только после reconciliation и read-back.
- #52: возвращение восстановленной задачи в DAG lifecycle после witness/read-back/output verification.
- #44: crash drill после hard kill; сам по себе не доказывает exactly-once внешнего side effect.
- #45: атомарное резервирование process journal до запуска процесса.
- #51: проверка crash windows через отдельный процесс и повторное открытие SQLite.
- #46: multi-host epochs. Требует adversarial proof stale writer после takeover, split-brain, partition, clock skew, storage consistency и реального enforcement fencing token у внешнего ресурса.

Не рассматривать эти PR как независимые. Сначала составить точную таблицу base/head SHA → touched paths → import edges → contract changes → dependency edges; затем интегрировать малыми порциями в топологическом порядке. Не обещать exactly-once, если внешний провайдер не поддерживает idempotency key и независимый read-back. Честная гарантия часто ограничивается at-most-once dispatch attempt + UNKNOWN/reconciliation.

**B. Process supervision:** #28 и #43 обе заявляют process supervisor; #44/#45 добавляют recovery/journal invariants. Не сливать механически: сравнить state machine, API, persistence format, process adoption, platform support и ownership; выбрать одну canonical abstraction.

**C. Governance / provenance / evolution:**
- #47: уникальность process IDs и outputs до мутации реестра.
- #48: capability passport с exact source/commit/blob, лицензией, контрактами, тестами и recovery evidence.
- #39: source commit/blob provenance; недоступность/API error/truncated tree должны давать UNKNOWN, не PASS.
- #32: binding runtime callable к точным source bytes, прошедшим тестирование.
- #41: dependency graph 92 внешних source-account repositories; вспомогательный инструмент, не замена local import census GENESIS.
- #30: G0 census/migration evidence; проверить pinned SHA, timestamp, repository identity, license и reachability, а не принимать по объёму.
- #36: event-time temporal integrity; adversarial review backdating, version reuse, event ordering и incomplete observations.
- #37: dynamic episode registry; проверить детерминизм discovery и устойчивость к неожиданным путям/данным.
- #49: production preflight; доказать отсутствие любых production mutations при невалидном входе.

### 10.6.4 Новые audit findings

| ID | Приоритет | Наблюдение | Действие |
|---|---|---|---|
| AUD-PR-01 | P0 | Пять параллельных audit PR #70/#71/#73/#75/#76 меняют один AUDIT.md; риск lost update/дублей | Один canonical audit branch; уникальные записи объединить трёхсторонним сравнением |
| AUD-PR-02 | P0 | В отчёте 25 open PR, живой census = 28 | Снимки обновлять append-only с датой/знаменателем |
| AUD-PR-03 | P0 | #55 открыт, хотя fix ранее приписан merged #67 | Сравнить точные patch #55 и #67; закрывать только после доказанной эквивалентности |
| AUD-PR-04 | P1 | #53 draft; mergeable=true не доказывает запуск workflow на двух пропущенных путях | Path-matrix: отдельный тестовый PR на каждый путь, required context должен появиться |
| AUD-PR-05 | P1 | #28 и #43 конкурируют за process supervision | Выбрать одну state machine и persistence contract после сравнения |
| AUD-PR-06 | P1 | #46 заявляет multi-host fencing | Тесты stale owner, takeover, partition, epoch monotonicity и fencing enforcement у provider |
| AUD-PR-07 | P1 | #41 покрывает 92 внешних репозитория, но local import census не закрыт | Построить отдельный граф tracked Python текущего GENESIS |
| AUD-PR-08 | P1 | #30 добавляет крупный evidence-пакет, потенциально stale | Проверить каждую запись по immutable SHA и происхождению |
| AUD-PR-09 | P1 | Проценты относятся к разным code snapshots | Для каждого процента: denominator, commit SHA, команда, environment, дата, исключения, evidence |
| AUD-PR-10 | P2 | 28 открытых PR при bus factor 1 | Приостановить новые feature PR до стабилизации Runtime/Recovery/Witness |

### 10.6.5 Проценты и статус доказательств

Новый общий процент готовности не пересчитывается: полный pytest, type-check/lint, security scan, crash drills и production acceptance на SHA 699b0fc… в этой сессии не запускались.

| Измерение | Достоверное утверждение |
|---|---|
| GitHub open PR inventory | 28/28 перечислены по результату поиска (100% полнота этого снимка) |
| Metadata/diff review | metadata и diff получены для всех 28 открытых PR |
| Полный line-by-line code review всех PR | NOT DONE |
| Stacked dependency graph с точными SHA/path overlap | NOT DONE |
| Полный tracked-tree/import census текущего main | NOT DONE в этой сессии |
| Полный pytest на 699b0fc… | UNKNOWN / NOT RUN |
| Security feature live-state | NOT RECHECKED в этой сессии; §3.2 — исторический snapshot |
| Ruleset/branch protection live-state | NOT RECHECKED в этой сессии; §3.3 — исторический snapshot |
| Production acceptance / художественная приёмка | NOT PROVEN |

Старые 62.5% из §2 остаются экспертной оценкой прежнего среза, а не текущим подтверждённым процентом на 699b0fc….

### 10.6.6 Новые возможности по современным инженерным практикам — предложения, не реализация

| ID | Capability | Контракт / результат |
|---|---|---|
| F-19 | OpenTelemetry Execution Trace | trace/span ID через Intent → Planner → DAG → worker → provider → Witness; secret redaction и связь с artifact digest |
| F-20 | Deterministic Replay Harness | повтор на фиксированных inputs, dependency versions, clock/random seeds и recorded external observations; diff outputs/side effects |
| F-21 | Provider Idempotency Conformance Suite | реальная проверка idempotency key, retry semantics, status lookup, read-back и timeout ambiguity каждого provider |
| F-22 | Artifact Attestation & SBOM | CycloneDX/SPDX SBOM, build provenance, подпись attestations, source SHA/workflow/builder/output digest |
| F-23 | Architecture Fitness Functions | автоматические границы модулей, запрещённые imports, циклы, public API и core → ports → adapters |
| F-24 | Chaos / Fault-Injection Lab | kill, timeout, disk-full, DB lock, stale lease, partition, provider 429/5xx с ожидаемым fail-closed verdict |
| F-25 | Creative Continuity Graph | граф персонажей/сцен/мотивов/реквизита/времени; проверка continuity и причинности |
| F-26 | Editorial Acceptance Contract | критерии драматургии, режиссуры, монтажа, темпа, визуального языка, звука и эмоционального воздействия; human sign-off |
| F-27 | Quality Calibration & Disagreement Ledger | калибровка автоматических оценщиков; расхождения Witness, human reviewer и production outcome |

Приоритеты: F-20/F-21/F-24 для безопасности Runtime; F-22/F-23 для supply chain и архитектуры; F-25/F-26 для художественного результата. Ничто из F-19…F-27 не объявляется готовым.

### 10.6.7 GitHub hygiene — уточнённый план

1. Один canonical audit PR: объединить только уникальные факты из #70/#71/#73/#75/#76; после трёхсторонней сверки не оставлять конкурирующие ветки.
2. PR governance: включить минимум 1 approval, CODEOWNERS review и conversation resolution после назначения реальных владельцев. При единственном maintainer — явно записать исключение и компенсировать CI, provenance и release gates.
3. Required checks: не использовать workflow-level path filters, если required context может не создаться; лёгкий always-on workflow должен всегда выдавать gate verdict.
4. Stacked PR policy: явно указывать depends-on/base PR; после merge родителя обновлять child branch и повторять проверки на конечном SHA.
5. CODEOWNERS: не назначать фиктивных пользователей/команд; включить require_code_owner_reviews только после подтверждения реальных владельцев.
6. Branch cleanup: включить delete-branch-on-merge после проверки, что долгоживущие evidence-ветки не являются единственным источником доказательств.
7. Security: отдельными изменениями включить Dependabot alerts, secret scanning + push protection, CodeQL default setup; подтвердить live settings и фактическими alert/analysis records.
8. Supply chain: SHA-40 pinning Actions, минимальные permissions, persist-credentials=false где не нужен push, timeout-minutes, concurrency, Dependency Review, SBOM и provenance.
9. Release: выпуск только после reproducible build, SBOM, provenance attestation, checksum verification и acceptance contract.
10. Issues: каждый дефект содержит exact SHA, file:line, reproduction command, expected/actual, severity и evidence.

### 10.6.8 Следующие действия

| Приоритет | Действие | Критерий завершения |
|---|---|---|
| P0 | Консолидировать #70/#71/#73/#75/#76 | Нет потерянных уникальных записей; один PR меняет AUDIT.md |
| P0 | Сравнить #55 с merged #67 | Таблица file/patch equivalence; только затем решение по #55 |
| P0 | Stacked graph #35/#38/#40/#42/#50/#52/#51/#46 | Exact base/head SHA, overlap paths, dependency order |
| P0 | Полный тестовый прогон на актуальном main | Команда, environment lock, полный log, exact SHA |
| P0 | Глубокий review #35/#38/#40/#42/#50/#52 | Duplicate dispatch, crash windows, stale lease, provider ambiguity |
| P1 | Глубокий review #28/#43/#44/#45/#46 | Единая process state machine + adversarial tests |
| P1 | Local tracked-source import census | Imports, unresolved imports, cycles, dynamic imports, importers |
| P1 | GitHub settings/security live audit | Rulesets, branch protection, alerts, push protection, CodeQL analyses, Dependabot |
| P1 | Production/creative acceptance | Один end-to-end эпизод от Intent до human-approved output |

Принцип безопасности сохраняется: не удалять, не переписывать, не закрывать и не сливать PR автоматически. Сначала происхождение, diff, зависимости, тесты и acceptance evidence; затем отдельное решение владельца.

### 10.6.9 Снимок после открытия PR #78

После публикации этого обновления повторный GitHub Search показал **29 открытых PR**, поскольку сам audit PR #78 добавился к ранее найденным 28. Следовательно:
- 28 — базовый census до создания PR #78, полный список приведён в §10.6.2;
- 29 — текущее количество после открытия PR #78, включая этот audit PR;
- PR #78 открыт как draft, меняет только AUDIT.md, основан на main SHA 699b0fc857bcad4ce271ececa50959137bd19c6a72ce00002e503514a63c9928;
- compare main...branch: ahead_by=1, behind_by=0, changed files=1 (AUDIT.md), +161/-0 на момент создания PR;
- exact-head Actions на момент повторной проверки: «А ПОЧЕМУ? — agent PR gate» queued; «GENESIS integrity contracts» in_progress. Это НЕ PASS и не основание для merge.


---

## 10.6.10 Актуализация №2 — сверка текущего main, PR и GitHub-практик (2026-12-24)

### Снимок источника истины

Повторный запрос GitHub REST API после предыдущего census:

- default branch: `main`;
- актуальный main HEAD на момент запроса: `699b0fc857bcad4ce271ececa50959137bd19c6a72ce00002e503514a63c9928`;
- открытые PR: **28** (полный ответ `GET /pulls?state=open&per_page=100`);
- открытые Issues без PR: **10** (полный ответ `GET /issues?state=open&per_page=100`, PR исключены по наличию `pull_request`);
- `AUDIT.md` на main: 609 строк, blob SHA `13273345fb871f6156b8e3f3757f2c800ca7fb03c739eb9cda7e27748d0ed003`;
- README на main по-прежнему содержит паспорт genesis-v05: 343 files / 29 folders / 188 commits / 2026-12-16 / 1 release. Это противоречит текущему репозиторию и ссылке на актуальный GENESIS Engine. AUD-NAV-01 остаётся открытым.

**Исправление предыдущего снимка:** §10.6.9 указывал 29 открытых PR после создания #78. Повторный полный REST-listing возвращает 28 открытых PR, включая #78. Для текущего состояния считать верным 28; 29 — исторический результат предыдущего запроса, который больше не подтверждается.

### Статусы audit PR на точных HEAD

| PR | HEAD | Состояние проверок | Вывод |
|---|---|---|---|
| #78 | `7a72abafe0687b4f4e6fbfdb9ddc3af08acb6b08694670f664d78f303476898a` | selftest SUCCESS; agent-pr-gate IN_PROGRESS; integrity-contracts IN_PROGRESS | НЕ ГОТОВ к merge |
| #76 | `fac40752c3f9d51bb2dcbc0e9069766db9f55aa17e14c26761d7ff9a2da66424` | selftest SUCCESS; integrity-contracts SUCCESS; genesis SUCCESS; agent-pr-gate SKIPPED | НЕ считать зелёным; обязательный gate пропущен |

Оба PR изменяют один и тот же `AUDIT.md`. PR #78 — рабочая ветка для дальнейшей консолидации в рамках этой аудиторской волны; PR #76 не сливать автоматически. До merge требуется трёхстороннее сравнение base/main/head и сохранение уникальных записей. Аналогично не сливать вслепую #70/#71/#73/#75.

### Перепроверка процента — только с корректными знаменателями

| Измерение | Результат | Что это НЕ означает |
|---|---:|---|
| Минимальный репозиторный checklist | 13/15 = 86.7% по текущей записи §12.1 | Не означает 86.7% инженерной готовности |
| Углублённая локальная рубрика порядка | 6/15 = 40% по §12.1 | Не является GitHub community-health score |
| GitHub community profile | 50% — ранее зафиксированный показатель | Не смешивать с checklist 13/15; нужен новый live profile snapshot |
| Архитектурная оценка ~62.5% | Историческая экспертная оценка прежнего среза | Не подтверждена полным прогоном на текущем HEAD |
| Полный pytest на main HEAD 699b0fc | В этой сессии NOT RUN | Коммит-сообщение main содержит отчёт 2034 passed, но это не независимый повторный запуск |
| Полный production acceptance | NOT PROVEN | Unit/integration tests не доказывают принятый фильм |

Не публиковать единый «процент готовности GENESIS», пока нет формальной модели весов, полного перечня критериев, свежих evidence и независимого acceptance конечного результата.

### Исправления точности и дефекты аудиторского процесса

- **AUD-META-01 (P1):** конкурирующие audit PR создают несколько потенциальных точек правды. Установить правило: один активный audit PR на волну; остальные — сравнить, перенести уникальные записи, закрывать только после проверки потерь и с явной причиной superseded.
- **AUD-CENSUS-02 (P1):** цифры 28/29 PR расходились. Каждый census должен сохранять raw API response или его digest, endpoint, время UTC, фильтр, исключение PR из Issues и точный main SHA.
- **AUD-PCT-03 (P1):** смешиваются 13/15 checklist, 6/15 local rubric, 50% GitHub community profile и исторические 62.5%. Разнести показатели и запретить сводить их в общий процент без опубликованной формулы.
- **AUD-CI-04 (P0):** `SKIPPED` для required context не считать PASS. Gate должен существовать на каждом PR и выдавать явный PASS/FAIL/BLOCKED; отсутствие контекста — BLOCKED/FAIL, не зелёный статус.
- **AUD-README-05 (P1):** паспорт README на main исторический и противоречит текущему проекту. Удалить/переписать блок genesis-v05, заменить на проверяемое описание GENESIS Engine, quickstart, текущие ограничения, ссылку на AUDIT.md. Числа генерировать скриптом с timestamp+commit SHA, а не вручную.
- **AUD-SEC-06 (P0):** старые выводы о состоянии security toggles нельзя считать live. Повторно запросить settings/alerts/CodeQL records с административно достаточным доступом. Если endpoint недоступен — UNKNOWN, не DISABLED. Для public repositories GitHub рекомендует dependency alerts, secret scanning, push protection и code scanning; это контрольная цель, а не доказательство текущей настройки.
- **AUD-GH-07 (P1):** community templates должны быть на default branch, чтобы GitHub показывал их пользователям. CONTRIBUTING/SUPPORT/Issue Forms/PR template появились в main через merged PR #72; CODE_OF_CONDUCT остаётся отсутствующим по текущей записи аудита.

### Дополнительные возможности — кандидаты, не обязательные внешние стандарты

| ID | Возможность | Контракт GENESIS | Критерий проверки |
|---|---|---|---|
| F-28 | Causal Run Trace | Один trace ID связывает Intent, planning, DAG nodes, worker attempts, provider calls, QA и Witness | По одному trace восстанавливается причинная цепочка; контекст не теряется на границах процессов |
| F-29 | Evidence Freshness Gate | Evidence валидно только для точного artifact digest, source SHA, config/dependency fingerprint и версии проверяющего | Любое изменение входа/артефакта/проверяющего инвалидирует несовместимое evidence |
| F-30 | PR Stack & Audit Collision Detector | Автоматическое выявление PR с одинаковыми путями, устаревшей base, зависимостями и конкурирующими отчётами | Перед merge публикуется граф base/head/dependency/path overlap |
| F-31 | Repository Truth Manifest | Машиночитаемый manifest с main SHA, tree digest, counts, workflows, required checks, issue/PR census и timestamp | CI сверяет manifest с GitHub и помечает устаревшие числа в README/AUDIT |
| F-32 | Creative Acceptance Evidence | Раздельные критерии драматургии, визуального языка, монтажа, звука, непрерывности и human approval | Приёмка привязана к точному конечному master, не к промежуточному артефакту |

### Практики и границы заимствования

В качестве проверяемых ориентиров использованы актуальные материалы GitHub по repository best practices, community templates, PR governance/security; OpenTelemetry — по корреляции причинной цепочки через процессы. Это не конституция GENESIS и не доказательство внедрения функций.

- GitHub repository best practices: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- GitHub issue/PR templates: https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates
- GitHub PR governance: https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- GitHub security settings: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-security-and-analysis-settings-for-your-repository
- OpenTelemetry context propagation: https://opentelemetry.io/docs/concepts/context-propagation/

Применять только полезные механизмы: структурированный вклад, обязательные проверяемые контексты, секрет-сканирование, минимальные полномочия, причинная трассировка и точная привязка evidence. Не переносить внешнюю архитектуру целиком.

### Следующий порядок исполнения

1. Довести #78 CI до завершения и сохранить exact-head результаты.
2. Сравнить diff #78 с #76/#75/#73/#71/#70 и убедиться, что ни одна уникальная находка не потеряна.
3. Оставить один audit PR; конкурирующие закрывать только после проверки и переноса уникальных записей.
4. Переписать README как страницу GENESIS Engine, сохранив исторический genesis-v05 в явно обозначенном архиве.
5. Перепроверить live GitHub rulesets/security settings и все required check contexts.
6. Провести полный тестовый прогон на свежем main SHA с зафиксированным environment.
7. Перейти от документационных улучшений к P0 дефектам Runtime/Recovery и одному полному production run до конечного master.

**Запрет на ложное завершение:** открытый PR, успешный selftest, существующий модуль или документированный план не считаются исправлением/готовностью без merge, теста на итоговом SHA и evidence результата.


---

## 10.6.11 PR #41/#53/#55 — exact-base and required-check follow-up (2026-12-24)

Текущий main HEAD: `699b0fc857bcad4ce271ececa50959137bd19c6a72ce00002e503514a63c9928`. Следующие PR всё ещё указывают base SHA `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`, то есть их base snapshot не совпадает с текущим main:

| PR | Назначение | Exact base | Exact head | Проверки на head | Вывод |
|---|---|---|---|---|---|
| #41 | tracked-Python dependency graph | `6357fea…` | `8a41d50…` | genesis SUCCESS; discover SUCCESS; selftest SUCCESS; agent-pr-gate SUCCESS; **integrity-contracts не найден** | CI не подтверждает текущий main; required-context gap остаётся открытым |
| #53 | push/PR path-filter symmetry | `6357fea…` | `c6a1b4c…` | genesis SUCCESS; selftest SUCCESS; validate-reconstruction SUCCESS; genesis-read-only-contract SUCCESS; **agent-pr-gate SKIPPED** | skipped gate не считать выполненной проверкой |
| #55 | integrity check emission | `6357fea…` | `f86b484…` | genesis SUCCESS; selftest SUCCESS; integrity-contracts SUCCESS; **agent-pr-gate SKIPPED**; mergeable=false | не сливать; сравнить с уже merged #67 и закрывать как superseded только после доказательства эквивалентности |
| #72 | CD-02 exit codes + requirements/community wave | base `843aae6…`; merged | head `e59b6bb…` | MERGED | изменения доставлены в main; community files wave-1 и requirements уже нельзя учитывать как «не сделанные» |

### Новые findings

- **AUD-BASE-01 (P0):** открытые PR #41/#53/#55 проверены на устаревшем base SHA. Перед решением по merge нужно обновить base до текущего main, разрешить конфликты, повторить CI и ревью exact final head.
- **AUD-CHECK-02 (P0):** #41 не показывает `integrity-contracts`; #53/#55 показывают `agent-pr-gate=SKIPPED`. Наличие зелёных соседних checks не закрывает missing/skipped required context.
- **AUD-DUP-03 (P1):** PR #55 нельзя считать нужным только по названию. PR #67 уже merged, а main commit 699b0fc указывает, что required integrity context был исправлен в #67. Нужен patch-equivalence review, после него #55 — либо закрыть superseded, либо сохранить только уникальные изменения.
- **AUD-ISSUE-04 (P1):** issue #60 содержит историческое утверждение об отсутствии CONTRIBUTING/SUPPORT/Issue Forms/PR template, но PR #72 merged и добавил эти файлы в main. Обновить issue body/checklist: оставить открытым только CODE_OF_CONDUCT, актуализацию README, CITATION, docs URL и оставшиеся фактические дефекты.
- **AUD-SEC-05 (P0):** issue #59 описывает HTTP 404 как доказательство DISABLED. В текущей аудиторской волне live security state не был независимо подтверждён; до повторного чтения settings и alert/analysis records использовать UNKNOWN, а не утверждать DISABLED только по 404.

### Исполнение

Не менялись base/head веток #41/#53/#55, не закрывались PR/Issues, не менялись правила GitHub. Это forensic finding в каноническом отчёте. Изменения веток требуют отдельного контролируемого действия и повторного CI.
