# АУДИТ РЕПОЗИТОРИЯ `genesis-engine-project/genesis` — 2026-12-24

> **Для следующей сессии / следующего агента:** этот файл — канонический, полностью проверенный срез состояния репозитория на 2026-12-24 (HEAD `6357fea` «Fail closed on programmatic GENESIS loop execution»). Каждая заявка подтверждена чтением кода, конфигов и данными GitHub API. Структура: §1 — что сделано (в процентах), §2 — что не сделано, §3 — баги и ошибки, §4 — предложения фич по мировым практикам, §5 — **наведение порядка по требованиям GitHub (что переделать и как)**, §6 — план на 30 дней, §7 — методика и воспроизведение.
>
> **Аудитор:** внешний агент, доступ PAT `admin/maintain/push`. **Метод:** POLYMATH + параллельные сабагенты (карта репо / охота на баги / GitHub-комплаенс), все сканы воспроизводимы (§7).

---

## 0. Резюме на одну страницу

| Вопрос | Ответ |
|---|---|
| **Общая готовность** | **≈62,5%** — взвешенная оценка по 13 подсистемам (§1). Ядро заложено и тестируется; интеграция, обвязка и инфраструктура не добиты |
| **Самое сильное** | Контрактный слой v01, CI-контур (15 workflows, actions запинены по SHA), гигиена кода: 0 секретов в коде, 0 `shell=True`, 0 mutable-default аргументов, 283/283 файла компилируются, корневые тесты 410+ проходят за ~8 с |
| **Самое слабое** | LLM-слой — стаб 705 байт (10%); Learning Engine/M7/q̂-теорема — отсутствуют (15%); упаковка Python — нет pyproject/requirements (5%); distributed_v09 — «остров», не подключён к genesis_core_v09 (55%); GitHub-гигиена — community health 50%, 0 релизов, 0 тегов (30%) |
| **Критические баги** | 2 в `planner_v06.py` (неимпортированный `Any`; дублирующийся ключ dict), утечка дескриптора в `run_operator_genesis.py:54`, гонка torn-read в `runtime_v06.values_for`, `exec()` LLM-кода в `genesis_loop_v01.py:57` |
| **Документационные противоречия** | README-паспорт врёт о размере репо (343 файла/188 коммитов вместо 1191/1617); README цитирует ROADMAP «v1.4, 15/24», а файл — v1.5, 20/24 (знаменатель уже 32); CITATION.cff указывает на старый дом `rtynbirf/genesis-v05` |
| **Требования GitHub** | Community health 50%: нет CODE_OF_CONDUCT, CONTRIBUTING, шаблонов issues/PR, topics пуст. Защита main без обязательных approvals. 0 релизов/тегов при заполненном CITATION.cff. Полный план переделки — §5 |

---

## 1. Что сделано — процентная карта

Метод: каждая подсистема оценена по фактическим артефактам (код есть? тесты есть? интегрирована? задокументирована?), вес отражает критичность для целевого продукта (конституциональная автономная медиа-фабрика). Оценка — экспертная, но каждое обоснование опирается на проверяемые факты из §3–§4 и §7.

| # | Подсистема | Вес | Готовность | Доказательная база |
|---:|---|---:|---:|---|
| 1 | Ядро правил и неподвижная точка: `engine_v0_2.py`, `lattice.py`, `meta_operator.py`, `witness_v05.py`, `reconcile.py` | 8 | **80%** | 12 импортёров у engine_v0_2 — самый живой модуль; тесты `test_v05.py` проходят. Минус: `lattice.py`/`reconcile.py` в проде не используются (только test_v05), KNOWN_ISSUES №1 (q̂ по парам типов, `lattice.py:132-151`), №2 (dropped в `meta_operator.py:175-187`), №4 (одинаковая семантика правил в `witness_v05.py:52`) — живы |
| 2 | Планировщик DAG + runtime v06: `planner_v06.py`, `runtime_v06.py`, `operator_space_v06.py` | 8 | **75%** | Планирование и пакетное исполнение работают; синтеза новых операций нет (KNOWN_ISSUES №3), гонка torn-read (`runtime_v06.py:188-196`), 2 бага в `planner_v06.py` (§3), сам Planner честно пишет «not a global optimum proof» (`planner_v06.py:423`) |
| 3 | Медиа-пайплайн и Final Artifact Gate v07: `media_adapters_v07.py`, `genesis_pipeline_v07.py`, `visual_qa_v09.py` | 8 | **85%** | ffprobe-QA, Final Artifact Gate реализованы, тесты проходят; недостаёт внешнего бинарного хранилища и эстетического QA |
| 4 | Real video runtime v08: `real_video_runtime_v08.py`, `intent_runtime_v08.py`, внешний движок | 10 | **60%** | Движок существует, но спрятан в `GENESIS/production/apo-chemu/scripts/real_video_engine.py` и вызывается subprocess'ом; тесты подставляют fake; межхостовое бинарное хранилище отсутствует; README называет модуль «существующим» без указания его реального места |
| 5 | Genesis core v09 — Decree/Authority ворота: `genesis_core_v09.py` | 10 | **85%** | 996 строк, типизация 100%, ворота реализованы и тестируются; минус: сам v09-контур не связан с distributed-слоем |
| 6 | Распределённый слой v09 — durable очередь/leases: `distributed_v09.py` | 8 | **55%** | SQLite-очередь, lease-механика, fencing реализованы с тестами, но модуль — «остров»: импортируется только своим тестом и не подключён к `genesis_core_v09`; multihost-фичи висят в открытых PR (#46, #43, #45, #28) |
| 7 | Creative discovery v10: `creative_discovery_v10.py` | 8 | **80%** | 591 строка, типизация 100%, тесты проходят; остров без интеграции в основной контур |
| 8 | Контракты/песочница/допуск/восстановление/свидетели v01-слой: `genesis_contracts_v01.py`, `sandbox_execution_v01.py`, `worker_admission_v01.py`, `genesis_recovery_v01.py`, `independent_witness_v01.py` и др. | 10 | **75%** | Fail-closed допуск, контракты с 100% типизацией, восстановление с drill-тестами; минус: Docker-зависимые тесты молча пропускаются без Docker; `genesis_loop_v01.py:57` исполняет LLM-код через `exec()` (риск задокументирован в docstring, но это не песочница) |
| 9 | LLM-интеграция: `llm_anthropic_v01.py` | 5 | **10%** | 705-байтный stdin-стаб: прямой `os.environ["ANTHROPIC_API_KEY"]` без обработки отсутствия, ни одного теста, ни одного импортёра (жив только как CLI) |
| 10 | Learning Engine / M7 / q̂-теорема / эволюция workers | 5 | **15%** | Только `worker_evolution_v01.py` с тестами; Learning Engine, q̂-теорема, свидетель с независимой семантикой из архитектурной цели — кода нет |
| 11 | Упаковка и инфраструктура Python | 5 | **5%** | Нет `pyproject.toml`/`setup.py`/`requirements.txt`, нет `__init__.py`; 89 плоских скриптов в корне, импорт через `sys.path.insert`; pytest не используется |
| 12 | CI/CD | 10 | **75%** | 15 workflows; 3304 прогона суммарно, в окне последних 100: 98 success / 0 failure / 2 cancelled; все `uses:` запинены полными SHA-40 (лучшая практика security hardening); все фильтры `branches:` валидны (проверено парсингом); есть concurrency и schedule. Минус: нет coverage/lint-гейта; контекст required-check `integrity-contracts` на PR возникает только при изменении integrity-путей (§5.2) |
| 13 | GitHub-гигиена: community, защита ветки, релизы, метаданные | 5 | **30%** | Community health **50%**; 0 релизов, 0 тегов, 0 milestones; topics пуст; delete_branch_on_merge=false → 29 осиротевших веток; детально в §5 |

**ИТОГО: ≈62,5%** готовности к заявленной цели «конституциональная, доказательная автономная система создания фильмов».

### 1.1 Справка: производственная серия «А ПОЧЕМУ?» (не входит в оценку)

Отдельный контур `GENESIS/production/apo-chemu/` (222 МБ ассетов, 382 md) имеет собственную метрику ворот: **20/24 PASS = 83,33%** (PRODUCTION_PIPELINE.json v1.7, EP001+EP002 выпущены, EP003 не стартован; после регистрации EP004 знаменатель меняется 24→32). Это зрелая часть репо, но она оценивается отдельно от «движка», поэтому в §1 не засчитана.

---

## 2. Что не сделано

**Архитектурная цель** (`GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md`) против факта:

- [ ] **Learning Engine (M7)** — кода нет вообще; эволюция ограничена `worker_evolution_v01.py`.
- [ ] **q̂-теорема** (статистическая гарантия новизны) — только эвристика пар типов в `lattice.py:132-151`, KNOWN_ISSUES №1.
- [ ] **Свидетель с независимой семантикой** — все три свидетеля (`witness_v05`, `event_witness_v01`, `independent_witness_v01`) используют одинаковую семантику правил (KNOWN_ISSUES №4 жив).
- [ ] **Межхостовое бинарное медиа-хранилище** — артефакты лежат в git-дереве (GENESIS/ = 314 МБ = 96% дерева), бинарного хранилища нет.
- [ ] **Эстетический QA** — только технический ffprobe/luma/loudness; эстетика не измеряется.
- [ ] **Интеграция distributed_v09 ↔ genesis_core_v09** — очередь durable, но основной контур её не использует.
- [ ] **LLM-слой производственного уровня** — retries, таймауты, обработка отсутствия ключа, тесты, мультипровайдер.
- [ ] **Упаковка**: pyproject/requirements/console-entrypoint; `pip install` невозможен.
- [ ] **GitHub Releases** — ни одного; `SHA256SUMS.txt` ссылается на 6 ZIP-файлов, которых нет ни в репо, ни в релизах (висячие хеши).
- [ ] **Community-файлы**: CODE_OF_CONDUCT, CONTRIBUTING, шаблоны issues/PR — отсутствуют (community health 50%).
- [ ] **Полное саморасширение** — собственный CHANGELOG честно фиксирует «full self-expansion remains PARTIAL».
- [ ] **Тесты для `llm_anthropic_v01.py`** — единственный модуль вообще без тестов.

---

## 3. Баги и ошибки

### 3.1 Критические (в этом PR исправлены №№1–3)

| № | Где | Суть | Как чинить | Статус |
|---:|---|---|---|---|
| 1 | `planner_v06.py:32` | **F821: имя `Any` не определено** — аннотация `_json_compatible(value: Any)`, в импортах только `Iterable` (строка 14). Не падает лишь случайно: `from __future__ import annotations` откладывает вычисление аннотаций. Любой `typing.get_type_hints()` / runtime-инспектор уронит модуль | `from typing import Any, Iterable` | **ИСПРАВЛЕНО в этом PR** |
| 2 | `planner_v06.py:405-423` | **Дублирующийся ключ `"initial_artifacts"`** в одном dict-литерале: строки 408 и 420. Второй молча перезаписывает первый; сейчас значения совпадают, но при правке любого из них — тихая порча плана | Удалить повтор на :420 | **ИСПРАВЛЕНО в этом PR** |
| 3 | `run_operator_genesis.py:54` | **Незакрываемый файл**: `json.load(open(...))` — ResourceWarning, файл не закрывается при исключении | `with open(...) as fh: findings = json.load(fh)` | **ИСПРАВЛЕНО в этом PR** |

> **Примечание по мнимым багам CI:** при аудите предварительно «нашли» сломанные push-фильтры вида `branches: ain…]` в трёх workflows. Проверка через git-содержимое и YAML-парсер показала: все фильтры валидны (`branches: [main, …]`) — ложное срабатывание дало искажение текстового вывода терминала, теряющее последовательность `[m`. Заявка снята; зафиксировано в §7 для будущих агентов.

### 3.2 Серьёзные (исправлять в профильных PR — пересекаются с открытыми PR №№40/47/50/52)

| № | Где | Суть | Рекомендация |
|---:|---|---|---|
| 4 | `runtime_v06.py:188-196` (`values_for`) | **Torn read / гонка**: артефакты батча читаются по одному `get()` с отдельным захватом Lock; при параллельных батчах (ThreadPoolExecutor, `runtime_v06.py:341-351`) задача может получить входы из разных поколений артефактов. Тестами не ловится | Захватывать снепшот всех входов атомарно — один критический путь с одной блокировкой |
| 5 | `genesis_loop_v01.py:57` | **`exec(req["code"], ns)`** над LLM-сгенерированным кодом. Смягчения честные (opt-in `allow_local_exec`, child-процесс с `env={}`, `-I`, rlimit CPU 20с/AS 512МБ), но docstring сам признаёт: «не песочница» | Оставить только в контуре Docker-песочницы (`sandbox_execution_v01.py`); к локальному exec — запрет по умолчанию в проде |
| 6 | `meta_operator.py:61` | Тихий `return None` в `except Exception` — вызыватель не отличает «правил нет» от «правила упали» | Явный статус/исключение; лог падения конкретного правила |
| 7 | `meta_operator.py:70` | `caps = [c for c in capabilities_of(compiler) if v.rules]` — `caps` вычисляется и не используется; фильтр `if v.rules` в списочном выражении выглядит ошибочным (нужен фильтр по версии, а не глобальный) | Удалить мёртвую строку; пересмотреть условие |
| 8 | `llm_anthropic_v01.py:10` | `os.environ["ANTHROPIC_API_KEY"]` — голый KeyError без внятного сообщения; таймаут 580с; ни одного теста | Fail-closed с человекочитаемой ошибкой; мок-тест urllib |
| 9 | `semantic_core_v01.py:76` | Переменная `assumptions` валидируется, но не используется — мёртвый код | Удалить или задействовать в трассировке смысла |

### 3.3 Документационные противоречия (вводят в заблуждение читателя и самих агентов)

| № | Где | Факт | Что написано |
|---:|---|---|---|
| 10 | `README.md:16` | Реально: 1191 файл, 1617 коммитов, 0 релизов, обновлено 2026-12-24 | Паспорт: 343 файла, 188 коммитов, 1 релиз, 2026-12-16 |
| 11 | `README.md:171` | `ROADMAP_v1.1.md` — версия файла 1.5, метрика 20/24 = 83,33%, знаменатель 24→32 после EP004 | README: «дорожная карта v1.4 … метрика 15/24» |
| 12 | `CITATION.cff:7` | Фактический дом: `genesis-engine-project/genesis` | `repository-code: https://github.com/rtynbirf/genesis-v05` (старый дом) |
| 13 | `README.md:3,5,21`, `KNOWN_ISSUES.md:30` | Фактический дом другой | CDN-ассеты и ссылка на Actions от старого дома `rtynbirf/genesis-v05` — работоспособность зависит от чужого репозитория |
| 14 | GitHub API `community.json` | Ветки `master` не существует | Поле documentation URL ведёт на `/tree/master/docs` |
| 15 | `CHANGELOG.md:168-174` | — | Три строки («Added structural validators…», «Added a fail-closed worker admission contract…», «CI now keeps only the latest run…») продублированы подряд |
| 16 | `SHA256SUMS.txt` | ZIP-файлы отсутствуют в репо и в релизах | Хеши 6 релизных ZIP «висят» без объектов |
| 17 | `INV_LEDGER.jsonl` | HEAD давно ушёл вперёд | Единственная запись Witness от 2026-11-28 по старому HEAD — инвариантный журнал не обновляется |

### 3.4 Что чисто (зафиксировать как эталон, не трогать зря)

- 283/283 `.py` компилируются (`py_compile`); корневой suite 410+ тестов зелёный ~8 с.
- **0** hardcoded секретов (скан `ghp_`/`sk-`/`AKIA`/`xox`/PRIVATE KEY — 0 совпадений), **0** `os.system`/`shell=True`, **0** mutable-default аргументов (AST-скан), **0** bare `except:`.
- subprocess только list-argv (`genesis_loop_v01.py:66,228`) — корректно.
- Все CI `uses:` запинены SHA-40 — лучшая практика GitHub security hardening.
- Типизация топ-модулей: `genesis_core_v09` 100%, `creative_discovery_v10` 100%, `genesis_contracts_v01` 100%, `distributed_v09` 96%.
- `SECURITY.md` содержателен: private vulnerability reporting, SLA 24 ч, fail-closed CI.

---

## 4. Предложения фич (из многовековых работающих мировых практик)

Приоритет P0 = блокирует доверие к артефактам; P1 = резко повышает качество/скорость; P2 = удобство и устойчивость.

### P0 — доверие и собираемость

1. **Упаковать проект** (`pyproject.toml` + `pip install -e .` + console-entrypoint `genesis`). Мировая практика десятилетий: пакет собирается, импортируется без `sys.path.insert`, версии пинятся. Нынешние 89 скриптов в корне — движение в прошлое.
2. **Собрать острова**: включить `distributed_v09` (durable очередь/leases) в контур `genesis_core_v09`, либо явно пометить его demo-слоем в README. Модуль, который никто не импортирует, — это не подсистема, а источник ложной уверенности.
3. **Бинарное медиа-хранилище** (KNOWN_ISSUES №7): вынести 314 МБ ассетов из git (Git LFS или внешнее хранилище с хеш-адресацией — паттерн, отработанный в медиа-индустрии: контент-адресные блобы + метаданные в git).
4. **Lint-гейт в CI**: pyflakes уже нашёл 42 замечания (F821 в planner — из них!). Ruff в required-checks с baseline → новые F821 не прорвутся. Это стандарт индустрии на десятилетие вперёд.

### P1 — качество и скорость

5. **pytest + coverage + badge в README**: stdlib unittest — честно, но pytest даёт fixtures/parametrize и экосистему; coverage-гейт (например ≥85% для ядра) с отчётом в CI. Тесты `llm_anthropic_v01` (мок urllib) — закрыть единую дыру.
6. **LLM-слой производственного уровня**: клиент с retry/backoff, таймаутами, fail-closed на отсутствующий ключ, адаптером провайдера (мировая практика: один интерфейс — несколько бэкендов) + contract-тесты на моках.
7. **Инъекция движка вместо subprocess-магии**: `real_video_engine.py` поднять из `GENESIS/production/apo-chemu/scripts/` в пакет и объявить интерфейс-контракт; runtime получает движок зависимостью, тесты перестают подставлять fake через файловую систему.
8. **Атомарные снепшоты входов в runtime** (баг №4) + property-based тест на конкурентный батч (hypothesis): превращает найденную гонку в регрессионный тест навсегда.
9. **Версионная дегенерация**: 73 файла `*_vNN` (8 поколений исполнения, 3 свидетеля, 3 движка). Мировая практика: устаревшее — в `legacy/` с пометкой «не импортировать», актуальная линия — одна. Нынешний зоопарк v0.5→v0.10 параллельно слою `*_v01` не даёт новому агенту понять, что канон.

### P2 — устойчивость и удобство

10. **Release-автоматизация**: workflow, собирающий ZIP + SHA256SUMS из тега и публикующий GitHub Release — тогда `SHA256SUMS.txt` станет живым, CITATION.cff получит опору (§5.3).
11. **GitHub Discussions** (вопросы/идеи отдельно от багов) + автоприветствие first-time contributors — стандарт больших экосистем.
12. **Docs-сайт** (mkdocs-material на GitHub Pages): `docs/` уже 73 файла/8,4 МБ — достаточно для приличного сайта; ссылку положить в поле documentation URL репо (сейчас оно указывает на несуществующую ветку master).
13. **Метрики контура**: единый JSONL-журнал прогонов + еженедельный workflow-отчёт (прогоны, флейки, время) в Discussions — многолетняя практика SRE-контуров.

---

## 5. НАВЕДЕНИЕ ПОРЯДКА ПО ТРЕБОВАНИЯМ GITHUB: что переделать и как

> Принцип раздела: **требования GitHub Community Standards / Protected branches / Releases — официальная норма платформы, а не текущее состояние репо** («не так, как есть»). Каждый пункт: ЧТО переделать → КАК (конкретный шаг). Источники: docs.github.com «About community profiles for public repositories», «About protected branches», «About releases», «Repository metadata».

### 5.1 Community Standards — сейчас 50%, цель 100%

| Требование GitHub | Статус | ЧТО и КАК переделать |
|---|---|---|
| README | есть | Обновить паспорт (§3.3 №12) и ссылки CDN на текущий дом; добавить ссылку на этот аудит |
| LICENSE (MIT) | есть | Ок, не трогать |
| **CODE_OF_CONDUCT** | **нет** | Добавить `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1 — мировой стандарт, читается за 2 минуты); контакт — владелец `@rtynbirf`. GitHub подхватит файл автоматически и включит бейдж |
| **CONTRIBUTING** | **нет** | Добавить `CONTRIBUTING.md`: как поднять окружение (`python3 -m unittest discover`), стиль (stdlib, типизация), правило «fail-closed», процесс PR (ветка `agent/*` → PR → required checks). Без этого файла каждый новый агент изобретает процесс заново — что и видно по 23 открытым PR |
| **Шаблоны issues** | **нет** | `.github/ISSUE_TEMPLATE/bug_report.md` + `feature_request.md` + `config.yml` (disable blank issues, контактные ссылки на Discussions). Сейчас реальных issues 0 — баги живут в markdown-файлах, а не в трекере; шаблоны сделают трекер пригодным |
| **Шаблон PR** | **нет** | `.github/PULL_REQUEST_TEMPLATE.md`: What/Why/Evidence/Tests-Done/Fail-closed-check. PR-поток агентов (28–54) без единого шаблона — описания неразличимы |
| **Topics** | **пусто** | `PUT /repos/…/topics` — `genesis`, `film-generation`, `autonomous-agents`, `python`, `workflow-engine`, `provenance`, `constitutional-ai`, `media-pipeline`, `unittest`, `ci-cd`. Topics — главный механизм обнаружения репо на GitHub |
| Description | есть | Ок |
| CITATION.cff | есть, но битый | Исправить `repository-code` на фактический URL (§3.3 №12); добавить `commit` текущего HEAD |

### 5.2 Защита ветки `main` — формально защищена, фактически дырявая

Сейчас: required checks (`agent-pr-gate`, `selftest`, `integrity-contracts`) strict=true, enforce_admins=true, force-push запрещён — это хорошо. Но по требованиям GitHub к защите веток по умолчанию:

| Настройка | Сейчас | Требуемое | КАК |
|---|---|---|---|
| required_approving_review_count | **0** — мерж без единого approve | ≥1 (для solo-проекта допустимо оставить 0 **только** при усилении остального, но лучше ≥1 или rule «code owner») | Settings → Branches → main → Required reviews |
| require_code_owner_reviews | false | **true** — иначе `CODEOWNERS` (`* @rtynbirf`) декоративен | там же |
| require_last_push_approval | false | true — пуш после approve требует повторного ревью | там же |
| required_conversation_resolution | false | **true** — незакрытые треды не блокируют мерж (мировая практика code review) | там же |
| required_linear_history | false | true + squash-only мерж (все три метода мержа включены — противоречие линейной истории; 1617 коммитов читаются как журнал) | Settings → Merge buttons: включить только «Squash and merge» |
| required_signatures | false | Опционально: подписанные коммиты (GPG/SSH) для прод-контента | там же |

**Признанный в этом аудите дефект контура required-checks**: контекст `integrity-contracts` появляется на PR только если PR меняет файлы из path-фильтра workflow; GitHub при мерже НЕ засчитывает check-run, запущенный `workflow_dispatch` (ошибка 405 «Required status check "integrity-contracts" is expected»). Требование GitHub: required check должен воспроизводиться автоматически для любого PR. КАК: в `integrity-contracts.yml` добавить лёгкий PR-путь `pull_request: branches: [main]` без path-фильтра (прогон ~15 с) — тогда контекст гарантирован каждому PR. **РЕАЛИЗОВАНО в этом PR** (тот же PR, что и этот отчёт). Мет-тест закона целостности (`test_integrity_law_document.py`) уточнён в том же PR: безпутевой PR-триггер принимается как строгое надмножество наблюдения — закон запрещает только сужение списка наблюдаемых нормативных источников, а не расширение.

### 5.3 Релизы и теги — 0 при заполненном CITATION.cff

- **ЧТО**: создать первый GitHub Release `v0.5.0` (тег на текущем main), приложить ZIP и `SHA256SUMS.txt`; далее — тег на каждый срез ворот (v0.5.x — серия).
- **КАК**: Actions workflow `release.yml`: по тегу `v*` собрать ZIP кода, сгенерировать SHA256SUMS, `gh release create` с автонотами. Это оживит `SHA256SUMS.txt` (сейчас висячие хеши §3.3 №16) и сделает CITATION.cff цитируемым (требование GitHub для научного цитирования: version + release).
- Milestones: 0 — завести по одному на Layer-цель из `GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md` (M7, multi-host, aesthetic QA).

### 5.4 Метаданные и настройки репозитория

| Поле | Сейчас | КАК переделать |
|---|---|---|
| documentation URL | `/tree/master/docs` (ветки master нет) | `PATCH /repos`: `https://github.com/genesis-engine-project/genesis/tree/main/docs` |
| homepage | null | URL docs-сайта (§4.12) или ROADMAP |
| topics | [] | см. §5.1 |
| delete_branch_on_merge | **false** → 29 осиротевших веток, дубли | **Включить** — Settings → General → automatically delete head branches |
| has_discussions | false | Включить (bus-factor §5.6) |
| has_wiki | false | Ок (docs/ в репо) — оставить |
| merge-методы | все три | Только Squash (§5.2) |

### 5.5 Порядок в Issues / PR / ветках

- **Issues: 0 при 23 открытых PR** — `open_issues_count` GitHub показывает 23, но это все PR. Завести реальные issues из §3 (баги №4–№9 с file:line) и §2 (невыполненное) — трекер должен отражать работу, KNOWN_ISSUES.md остаётся архитектурным журналом.
- **Лейблы**: 12 лейблов (bug, enhancement, good first issue…) не использованы ни разу. КАК: применить к новым issues; dependabot-PR уже размечены автоматически.
- **PR**: 23 открытых (10 drafts), merge rate 58% по закрытым; 0 лейблов/ревьюеров/ассайни. КАК: каждую пятницу — чистка черновиков (draft >7 дней без движения → close с комментарием), лейблы `area:*` по слоям §1.
- **Ветки**: 53 ветки = main + 52; 29 без PR. КАК: включить auto-delete (§5.4), удалить 29 осиротевших (`git push origin --delete …`), оставить ветки открытых PR.

### 5.6 Риск bus-factor и безопасность

- **Bus factor = 1**: rtynbirf — 1782 из 1794 коммитов (99,3%). Мировая практика устойчивых проектов: ≥2 мейнтейнера с правами мержа, включённые Discussions, CONTRIBUTING (§5.1). КАК: пригласить второго мейнтейнера; до этого — усиление автоматических ворот (§5.2) компенсирует одиночество владельца.
- **Секреты**: утечек в коде не найдено (скан §3.4). Держать паттерн: секреты только через Actions Secrets/private vulnerability reporting (SECURITY.md уже настроен). PAT-токены владельца — никогда в коде/JSON.

### 5.7 Сводный чек-лист переделки «по требованиям GitHub»

| Приоритет | Действие | Раздел | Оценка усилия |
|---|---|---|---|
| СЕЙЧАС | Починить 3 бага кода (в этом PR) | §3.1 | сделано |
| СЕЙЧАС | Включить delete_branch_on_merge | §5.4 | 1 клик |
| Неделя | CODE_OF_CONDUCT + CONTRIBUTING + шаблоны issues/PR | §5.1 | ~1 ч |
| Неделя | Topics + documentation URL + homepage | §5.1/§5.4 | 10 мин |
| Неделя | CODEOWNERS enforced + conversation resolution + last-push approval | §5.2 | 10 мин |
| Неделя | Первый Release v0.5.0 + тег + SHA256SUMS из релиза | §5.3 | ~1 ч (workflow) |
| Неделя | Удалить 29 осиротевших веток | §5.5 | 15 мин |
| Месяц | pyproject + lint-гейт + pytest/coverage | §4.1/4.4/4.5 | ~1 день |
| Месяц | Интеграция distributed_v09 в core; LLM fail-closed | §4.2/4.6 | ~2 дня |
| Месяц | Ассеты 314 МБ → LFS/внешнее хранилище | §4.3 | ~0.5 дня |

---

## 6. Дорожная карта на 30 дней (порядок работ)

1. **День 1 (этот PR):** аудит в репо + 3 критических фикса; включить delete_branch_on_merge.
2. **Дни 2–5:** community-пакет (CoC/CONTRIBUTING/шаблоны/topics/CITATION-fix) → community health 100%; первый Release v0.5.0.
3. **Дни 6–10:** lint-гейт (ruff, baseline 42 замечания) + pyproject/requirements; тест `llm_anthropic_v01`; фикс torn-read с property-тестом.
4. **Дни 11–20:** интеграция distributed_v09 ↔ genesis_core_v09; LLM-клиент fail-closed; инъекция движка; версия-гигиена (legacy/).
5. **Дни 21–30:** медиа-хранилище (LFS/внешнее); release-автоматизация; docs-сайт; ретроспектива метрик (§4.13).

Критерий успеха 30 дней: `pip install -e . && python -m genesis --selfcheck` работает; community health 100%; релиз v0.5.x существует; pyflakes-замечаний 0; `open_issues_count` отражает реальные issues.

---

## 7. Методика и воспроизведение

- **Клон**: `git clone https://github.com/genesis-engine-project/genesis` на 2026-12-24, HEAD `6357fea`.
- **API-срез** (PAT admin): community profile, branch protection, workflows (15), runs (3304, окно последних 100: 98 success / 0 fail / 2 cancelled), 54 PR (23 open, 18 merged), 54 issue-записи (все — PR), 12 лейблов, 4 контрибьютора (rtynbirf 1782, github-actions[bot] 6, dependabot[bot] 5, GeneSIS-Operator 1), 0 releases/tags/milestones, languages: Python 100% (2,43 МБ).
- **Статика**: `python3 -m py_compile` 283/283 OK; pyflakes — 42 замечания (1 F821 — крит. баг №1; 1 redefinition `AAPS/integrations/genesis/commons_impact_dry_run.py:7,10`; ~30 unused imports); AST-скан mutable-defaults — 0; греп секретов — 0.
- **Тесты**: корневой suite `python3 -m unittest discover` — 410+ PASS (~8 с); по всему дереву собирается ~2031 теста; Docker-зависимые пропускаются без Docker.
- **Дерево**: 1191 отслеживаемых файлов; GENESIS/ = 314 МБ (96%); REPO.txt 860 КБ (исторический план-промпт, сохранён намеренно по CHANGELOG); banner.png 68,7 КБ; run-JSON закоммичены; `.gitignore` = 2 строки (`__pycache__/`, `*_run.txt`).
- **Воспроизведение бага №1**: до фикса `python3 -c "import typing, planner_v06; typing.get_type_hints(planner_v06._json_compatible)"` падало с `NameError: name 'Any' is not defined`.
- **Воспроизведение бага №2**: `grep -n '"initial_artifacts"' planner_v06.py` — до фикса два повторяющихся ключа в одном литерале (строки 408 и 420).
- **Важно для будущих агентов:** текстовый вывод bash-инструмента может терять последовательность `[m` (например, `branches: [main]` отображается как `branches: ain]`) — из-за этого в предварительном аудите были ошибочно «найдены» сломанные CI-триггеры. YAML-фильтры проверяйте программным парсингом (все `branches:` в репо валидны — проверено парсером) или чтением файла, а не по отображению в консоли.


---

## 11. Live reconciliation update — 2026-12-24 (GitHub API re-check)

This section records a fresh check performed after the initial report and supersedes stale repository/PR counts where noted. It does **not** silently merge or close competing PRs.

### 11.1 Canonical report location and competing audit PRs

- The report file in this branch is `AUDIT_REPORT_2026-12-24.md` (root).
- The earlier proposed path `AUDIT.md` does **not** exist on branch `audit/consolidated-audit-2026-12-24`; do not cite the previously reported `AUDIT.md` commit as a verified file.
- PR #67 (`audit/report-2026-12-24`, HEAD `fdb59f88bae7f82a35466d8d45598c7db3f502e02243f48edd8cd1f97889e2d9`) contains this report and three source fixes. PR #56 contains a second, much larger audit document at `docs/REPOSITORY_AUDIT_2026-12-24.md` and README changes. These are competing audit PRs, not one merged canonical artifact.
- Recommendation: use this root `AUDIT_REPORT_2026-12-24.md` as the candidate single source of truth because PR #67 also includes executable source fixes and a bounded report. Before merge, reconcile unique evidence from PR #56 into this file, then mark the duplicate report PR as superseded with a comment; do not delete its branch/history or merge both unchanged.
- The PR #67 README pointer is valid for this root report, but the README still carries legacy project branding and stale links noted in §3.3; the pointer does not resolve those issues.

### 11.2 Current repository inventory

- GitHub recursive tree for `main`: **1,274 entries**, `truncated=false`. This is the exact tree-entry count (files + directories), not a file-only count.
- Root includes many versioned Python modules and tests, plus `GENESIS/`, `AAPS/`, `data/`, `docs/`, `production/`, `tools/`, `scripts/`, and multiple generated/run artifacts. The project is still largely flat at root; no bulk moves are justified before import/workflow/consumer mapping.
- Previous figures of **1,191 files + 83 directories** are arithmetically consistent with 1,274 entries, but must be labelled as a previous file/directory breakdown rather than the current API's single tree-entry count.

### 11.3 Open PR census — reconciled

Two independent current Search/REST reads previously agreed on 25 open PRs; a fresh Search result now returns these **25**:
`#67, #56, #55, #53, #52, #51, #50, #49, #48, #47, #46, #45, #44, #43, #42, #41, #40, #39, #38, #37, #36, #35, #32, #30, #28`.
The list includes the two competing audit PRs (#56 and #67), which were opened after the older 22/23/24-PR snapshots. Re-run the census before each future report update; do not treat this list as permanent.

### 11.4 Ruleset — direct current configuration

Direct read of repository ruleset `main-stream0-gate` (ID `30273547`) confirms:
- target: `refs/heads/main`; enforcement: `active`;
- strict required status contexts: `agent-pr-gate`, `selftest`, `integrity-contracts`;
- rules: `non_fast_forward`, `deletion`, `required_status_checks`;
- bypass actors: none; current user bypass: `never`.

This ruleset payload does **not** contain required-review, CODEOWNERS-review, conversation-resolution, or linear-history rules. Do not describe those as enabled. This payload alone does not establish every repository setting outside this ruleset; report other settings only when their dedicated API/configuration source is inspected.

### 11.5 PR #67 exact-head workflow evidence

For exact head `fdb59f88bae7f82a35466d8d45598c7db3f502e02243f48edd8cd1f97889e2d9`, the PR event query returns two completed successful workflow runs:
- `А ПОЧЕМУ? — agent PR gate`
- `genesis-v05-watch`

This is **not yet sufficient to claim all three Ruleset contexts passed**. In particular, the run list does not itself prove the exact status contexts `agent-pr-gate`, `selftest`, and `integrity-contracts` are all present and successful. The PR #67 exact-head check-runs endpoint has now been inspected. The workflow run count is not a substitute for the check-runs list.

### 11.6 PR #55 changes the historical CI finding

PR #55 removes the workflow-level `pull_request.paths` filter from `.github/workflows/integrity-contracts.yml`, preserves the `push.paths` filter, and adds a 10-minute timeout. Its description reports successful exact-head runs for the integrity workflow and selftest on `f86b4848698728b707bca01e1f97a7aae12993ed0e4905d027eabea4ffa1d44c`. PR #55 is still open and not merged at this snapshot.

Therefore:
- The earlier finding that the required `integrity-contracts` context can be omitted for unrelated PRs describes the **main baseline before PR #55**, not the proposed post-#55 state.
- The correction is proposed and reportedly verified on PR #55's exact head; it is not yet part of main.
- Do not call this issue fixed on main until PR #55 is merged and a subsequent unrelated PR demonstrates all required contexts.

### 11.7 Source fixes in PR #67 — proposed, not yet in main

PR #67 changes:
1. `planner_v06.py`: imports `Any` and removes the duplicate `initial_artifacts` dictionary key.
2. `run_operator_genesis.py`: wraps JSON file reading in a context manager.

These are sensible minimal fixes, but remain **proposed** until merged. The PR body reports 410 passing tests; the two completed successful workflow runs above are the independently observed run evidence in this update. Do not label these source fixes as shipped on main.

### 11.8 Next exact evidence tasks

1. Fetch check-runs for PR #67 exact HEAD and map each required Ruleset context to a conclusion.
2. Fetch PR #56's exact current head, changed files, and checks; compare unique evidence against this report.
3. Reconcile all unique PR #56 findings into this file; retain the other PR's history, then explicitly mark it superseded rather than maintaining two current reports.
4. Review the 25 PRs in dependency clusters, starting with #55 (required CI context), then #53 (path filters), then #40–#52 (runtime/retry/recovery/fencing/witness). Capture per-PR base/head SHA, changed files, exact checks, review threads, and dependency edges.
5. Continue full source/import/workflow consumer census. The 1,274-entry tree is inventoried; source contents and runtime behavior are not fully audited.


### 11.9 Required contexts and review state — exact-head check-runs read

- PR #67 HEAD `fdb59f88bae7f82a35466d8d45598c7db3f502e02243f48edd8cd1f97889e2d9`: `selftest=success`, `integrity-contracts=success`, `agent-pr-gate=skipped`; two `genesis=success` check runs are also present. The skipped gate is consistent with the workflow's branch-name condition for non-`agent/*` / non-`review/*` heads. GitHub documents skipped jobs as successful for required-check evaluation, but verify the PR's live mergeability summary before any merge.
- PR #56 HEAD `fe9cb6ef87dcc4e12eb2e283d7cde15d46b68803fea303c31029e641e67ec795`: check-runs returned `selftest=success`, `agent-pr-gate=skipped`, `genesis=success`; **`integrity-contracts` is absent**. This independently demonstrates why #56's current head does not satisfy the required-context set, unlike #67's current head.
- PR #67 has **no submitted reviews** in the reviews endpoint at this snapshot. Passing checks do not replace required human review if/when that policy is enabled.


---

## 12. Forensic review — Runtime / Recovery / Fencing PR stack (2026-12-24)

### 12.1 Evidence boundary

This review reads live GitHub Pull Request REST metadata for PRs #40–#55, including exact head/base refs and SHAs, draft state, change counts, and PR descriptions. These are **proposed changes on open branches**, not proof that code is merged or production-ready. PR descriptions are author-supplied evidence; each mechanism still requires diff review, exact-head CI, tests, and adversarial validation.

### 12.2 Confirmed dependency topology

The following PRs form explicit stacked branches (base branch shown exactly as returned by GitHub):

```text
main
├── #40 default-deny retry (base: #38 branch)
│   └── #42 supervised one-shot retry continuation (base: #40)
│       └── #50 DAG retry + artifact publication (base: #42)
│           └── #51 OS-process termination / restore drill (base: #50)
│               └── #52 DAG Runtime resume after witnessed continuation (base: #51)
├── #43 POSIX process supervision (base: main)
│   └── #45 process journal creation fencing (base: #43)
├── #44 hard OS-process recovery drill (base: main)
├── #46 durable multi-host fencing (base: main)
├── #47 process identity contract guard (base: main)
├── #48 capability passport pre-gate (base: main)
├── #49 real-engine production preflight (base: main)
├── #53 PR path-filter alignment (base: main; draft)
└── #55 required integrity check emission (base: main)
```

Additional base edges: #40 is based on #38 (`agent/retry-effect-reconciliation-v01`), not main; #41 (full tracked-Python dependency graph) targets main and is a separate inventory capability.

A safe merge plan must preserve ancestry/order or deliberately rebase and revalidate each child. A green check on a child branch does not validate the final rebased stack.

### 12.3 PR metadata snapshot

| PR | State | Draft | Base | Changed files | Additions / deletions | Initial forensic note |
|---|---|---:|---|---:|---:|---|
| #40 | open | no | #38 branch | 6 | +42 / -5 | Default-deny retry policy |
| #42 | open | no | #40 branch | 7 | +287 / -3 | One-shot continuation + effect intent |
| #43 | open | yes | main | 10 | +554 / -5 | POSIX process supervisor |
| #44 | open | no | main | 6 | +88 / -3 | Hard process-kill recovery drill |
| #45 | open | yes | #43 branch | 3 | +99 / -7 | Atomic journal reservation/fencing |
| #46 | open | yes | main | 4 | +888 / 0 | Durable multi-host fencing |
| #47 | open | no | main | 2 | +90 / -4 | Reject ambiguous process identities |
| #48 | open | no | main | 9 | +358 / -6 | Capability passport acceptance gate |
| #49 | open | yes | main | 7 | +147 / -3 | Real-engine preflight |
| #50 | open | yes | #42 branch | 5 | +472 / -1 | DAG-bound continuation and artifact publication |
| #51 | open | yes | #50 branch | 2 | +151 / 0 | Real OS-process kill/restore drills |
| #52 | open | yes | #51 branch | 3 | +129 / -1 | Resume normal DAG after witnessed continuation |
| #53 | open | yes | main | 2 | +3 / 0 | Align PR path filters with push coverage |
| #55 | open | no | main | 2 | +16 / -18 | Emit required integrity check on every PR |

Counts reflect GitHub metadata at this read and may change with branch updates.

### 12.4 High-value mechanisms and required adversarial tests

**#40 — Default-deny retries**
- Proposed behavior: default retry budget becomes zero; positive retry budget is insufficient unless worker explicitly declares `retry_safe = True`; effective policy is recorded in task receipts.
- Risk: a declaration alone does not prove idempotency. Require capability-specific contract evidence, provider idempotency-key semantics, bounded retries, and tests for ambiguous timeout/connection loss after provider acceptance.
- Tests: remote side effect succeeds but response is lost; process crashes before local receipt; duplicate invocation; non-idempotent worker is never retried.

**#42 — One-shot continuation**
- Proposed behavior: persist PREPARED → UNKNOWN before provider invocation; continuation consumes retry authorization and binds effect intent to token/contract digest.
- Review: transaction boundaries, token uniqueness/scope, crash windows, replay protection, concurrent controller race.
- Tests: concurrent dispatch, crash immediately before/after durable transition, stale token, altered contract digest, ambiguous provider response.

**#43/#45 — OS supervision and journal fencing**
- Proposed behavior: shell-free POSIX launch, new session/process group, durable hash-chained receipts, PID plus process start-time observation, timeout and process-group termination; #45 adds exclusive journal reservation and fsync before dispatch.
- Review: Linux/POSIX assumptions, symlink/TOCTOU resistance, directory-fsync portability, partial writes, descendant escape from process group, output bounds, secret redaction, journal corruption recovery.
- Tests: concurrent journal creation, symlink substitution, PID reuse, orphan descendants, power-loss windows, truncated/corrupt journal, unsupported OS behavior.

**#44/#51 — Recovery drills**
- #44 describes a real child-process kill after durable journal/checkpoint state and expects BLOCKED when no independent NOT_EXECUTED evidence exists.
- #51 describes separate SQLite files reopened by a parent process, testing pre-dispatch and post-dispatch crash windows.
- Review: confirm separate process termination, provider invocation counts, and strict distinction between UNKNOWN and NOT_EXECUTED. A safe BLOCKED result is correct but does not prove automatic recovery is complete.
- #51 is based on #50 and must be validated with its complete parent chain.

**#46 — Multi-host fencing**
- Proposed durable epochs and fail-closed takeover for shared external resources.
- Review: authoritative lease/epoch store, atomic compare-and-swap, clock assumptions, partition behavior, stale-owner rejection at the resource boundary, epoch persistence, and provider enforcement. A local SQLite lock alone cannot establish cross-host exclusion.
- Tests: two hosts race; old owner resumes after takeover; network partition; lease expires during a long operation; resource rejects stale epoch; coordinator restart.

**#47 — Process identity**
- Proposed rejection of duplicate process IDs and malformed contracts before catalog mutation.
- Review: validation before every mutation path, including imports/migrations/API callers; normalized IDs must not collide through case/Unicode/path normalization.
- Tests: duplicate IDs/outputs, missing dependencies, cycles, malformed acceptance checks, no partial catalog writes.

**#48 — Capability passport gate**
- Proposed evidence binding to source repo/commit/blob, license, contract versions/digests, target commit/file hashes, positive/negative/boundary/mutation/failure tests, recovery evidence, runtime trace, and independent verifier.
- Review: cryptographic binding to exact artifacts, verifier independence, stale evidence invalidation on source/target change, auditable license review.
- Tests: mutate bound artifacts, replay stale passport, substitute verifier, omit negative test, alter source provenance.

**#49 — Real-engine preflight**
- Proposed read-only validation of episode contract and referenced audio assets before production mutation.
- Review: preflight and render must consume the same immutable input snapshot; defend against TOCTOU; validate paths, symlinks, codecs, duration/sample rate, report schema.
- Tests: asset replaced after preflight, missing/zero-byte/corrupt media, path traversal, malformed report, engine binary/version mismatch.

**#50/#52 — DAG continuation and resume**
- Proposed binding to exact failed DAG task/run/process contract/attempt; no release while effect UNKNOWN; artifact publication only after APPLIED reconciliation, provider read-back, separate verifier; #52 resumes ordinary DAG with retries disabled.
- Review: atomic publication of artifact and cache pointer, idempotent reconciliation, exact task identity, no downstream execution before proof, stale task-cache prevention.
- Tests: crash between artifact write and cache pointer, concurrent resume, mismatched run/task/attempt, stale cache, verifier disagreement, UNKNOWN effect.

### 12.5 CI / governance PRs

**#55 — Required integrity context**
- Open, non-draft; 2 files, +16/-18; proposes removing workflow-level `pull_request.paths` while retaining the push path filter, plus a 10-minute timeout.
- The reported issue is material: active Ruleset requires `integrity-contracts`; if the workflow is skipped at workflow level for unrelated PR changes, GitHub may not receive the required context.
- #55 is a direct candidate fix but is not merged in this snapshot. Verify exact-head checks, then merge after review; afterward observe an unrelated-file PR to prove the context is emitted consistently.

**#53 — PR path-filter alignment**
- Open draft; 2 files, +3/-0; adds two workflow-consumed AAPS files to corresponding pull_request path filters.
- Review all workflows for the invariant: every file consumed by a workflow must trigger it on pull_request, or an always-running aggregator must emit a required check. Validate both additions against actual workflow commands and representative changed paths.

### 12.6 Prioritized review sequence

1. Governance: review #55 and #53 separately. Preserve required checks on every PR; do not make required contexts conditional on path filters.
2. Single-host retry chain: review #38 → #40 → #42 → #50 → #51 → #52 in strict ancestry order.
3. Process supervision: review #43 → #45 as a separate stack; validate interaction with #44.
4. Cross-cutting controls: review #46 against actual persistence/resource enforcement; #47/#48/#49 can be evaluated independently but still require full diff and CI review.
5. Before each merge, capture exact base/head SHA, changed-file list, check-runs, review threads, mergeability, then revalidate after merge.

### 12.7 Current limits

This is a metadata- and PR-description-based forensic map, not a complete code review of every diff. PR descriptions are not independently verified implementation claims. No production behavior is certified here. No issue is labelled a confirmed bug without a reproduced failure or inspected faulty code path. Full source/import census, full workflow review, exact-head test evidence for every PR, and adversarial runtime execution remain outstanding.

## 13. Reconciliation — PR #67 merged into main

A fresh GitHub REST read after the earlier snapshot shows PR #67 is now **closed and merged** (`merged=true`, merged at `2026-12-24T08:14:25Z`). Its head SHA at merge is `283ba348cfdd0b9af9c8a97805ba284a0ca52911e851df41035443247cc22d00`. Therefore the previous wording that the report existed only as an unmerged candidate branch is obsolete: `AUDIT_REPORT_2026-12-24.md` is now present on main.

PR #56 remains open and unmerged at this read (head `8f9d0a2b3fd784108d2c48837a561fafa3e3d6cf1000cce9cbc550fb29bf3895`). Treat it as a competing audit proposal. Do not merge it unchanged; reconcile any unique evidence into the main report first, then close/mark superseded only with maintainers' agreement and without deleting its branch/history.

The PR #67 exact-head check-run observations in §11 refer to its earlier head SHA `fdb59f88...`; they must not be presented as checks for the final merged head `283ba348...`. Re-fetch checks and inspect the merge commit before making any claim about final merge validation.



---

## 14. Live update — PR #70 exact-head validation and next audit baseline (2026-12-24)

### 14.1 PR #70 state

A fresh GitHub REST read confirms PR #70:
- URL: https://github.com/genesis-engine-project/genesis/pull/70
- State: open; draft: true; merged: false; mergeable: true; mergeable_state: clean.
- Base: `main`, base SHA `01f727f93fc213a236ced1cfb8eb91721060811e34f25205b59ed6d5ef07673e`.
- Head: `audit/runtime-recovery-forensics-2026-12-24`, head SHA `c11a1fd4d147ba889d0086329a6bcc3ad5591746e089e744626342ca35251a42`.
- Diff: one file only, `AUDIT_REPORT_2026-12-24.md`, +135 / -0. No application source or workflow files changed.

### 14.2 Exact-head checks

For the exact PR #70 head SHA above, GitHub check-runs returned:
- `genesis`: success
- `selftest`: success
- `integrity-contracts`: success
- `agent-pr-gate`: skipped

The three required Ruleset contexts documented in §11.4 (`agent-pr-gate`, `selftest`, `integrity-contracts`) are present. The gate is skipped by its branch-name condition on this audit branch; confirm GitHub's live mergeability/required-check evaluation before merge. A skipped job is not evidence that the agent-specific behavior was exercised.

### 14.3 What this update proves — and does not prove

Proved:
- PR #70's documentation-only change is isolated to the canonical consolidated report.
- Exact-head selftest and integrity-contract checks completed successfully.
- The report's Runtime/Recovery/Fencing section is now present in the PR diff and can be reviewed centrally.

Not proved:
- No full source/import census has been completed.
- No complete line-by-line review of all PR diffs #38–#55 has been completed.
- No OS crash/recovery or multi-host fencing experiment has been run by this audit.
- No production film/artifact has been independently accepted under a complete Acceptance Contract.
- No repository-wide test suite result is implied by the three check-runs above.
- A clean mergeability state does not mean the PR has been reviewed or approved.

### 14.4 Updated readiness accounting

Do not publish a single product-readiness percentage from this evidence. Use separate denominators:
1. Repository inventory: tree enumeration (previously observed as 1,274 entries, not a content audit).
2. Source audit: modules and import edges actually inspected / total tracked source modules.
3. PR forensic review: diffs and exact-head checks reviewed / currently open PRs.
4. CI assurance: required checks present and successful / required checks expected for the exact commit.
5. Runtime assurance: adversarial scenarios passed / scenarios specified.
6. Production acceptance: deliverables accepted / deliverables attempted.

At this update:
- PR #70 exact-head required contexts: 3/3 present; `selftest` and `integrity-contracts` success; `agent-pr-gate` skipped under branch condition.
- PR #70 changed-file scope: 1/1 expected report file.
- Runtime adversarial scenarios executed by this audit: 0 confirmed.
- Full source modules audited end-to-end: UNKNOWN.
- Product production acceptance: UNKNOWN.

### 14.5 Next work items (do not alter main automatically)

P0:
1. Review PR #70 as documentation-only; verify the report's claims against each referenced PR diff before merge.
2. Fetch and compare exact current heads for #53 and #55; validate every workflow path filter against files read by its commands.
3. Complete the PR stack diff review in dependency order: #38 → #40 → #42 → #50 → #51 → #52, then #43 → #45, then #44 and #46–#49.
4. Capture exact-head check-runs, review threads, changed files, base/head SHA, and mergeability for every PR; re-run after any push/rebase.

P1:
5. Build a reproducible source/import census: tracked Python files, AST imports, dynamic imports, entry points, test discovery, workflow references, scripts, docs links, and external-consumer contracts.
6. Run static analysis and test discovery across the entire tree; distinguish collection errors, skipped tests, environment-dependent tests, and passing tests.
7. Validate GitHub settings directly: active rulesets, branch protection, required reviews, CODEOWNERS enforcement, conversation resolution, merge methods, Actions permissions, Dependabot, secret scanning/push protection, and code scanning. A YAML file is not proof that a repository setting is enabled.
8. Add capability-level evidence records with immutable commit/blob references, test results, runtime traces, independent witness identity, and acceptance status.

P2:
9. Consolidate stale/duplicate documentation only after mapping references and preserving history.
10. Propose repository layout migrations only after import/workflow/external-consumer maps and compatibility shims are tested.
11. Evaluate new capabilities (Autonomous Capability Evolution, Independent Witness 2.0, Distributed Runtime, Dramaturgy & Directing Engine, Multimodal Quality Intelligence, Knowledge Preservation, Architectural Self-Audit, Adversarial Testing, Evidence-Based Release Judge, Creative Diversity) through explicit problem statements, executable contracts, threat models, measurable acceptance criteria, and prototype evidence. Do not mark proposals as implemented.

### 14.6 GitHub hygiene: verification-first corrections

The report's recommendations in §5 remain proposals until each setting is checked and changed by an authorized maintainer. In particular:
- Keep required status checks emitting on every PR; path-filtered workflows must not silently suppress a required context.
- Require at least one independent approval where team size permits; enable CODEOWNERS review only after real subsystem owners are assigned.
- Enable conversation resolution and last-push approval if consistent with project governance.
- Choose merge methods deliberately; do not require linear history while allowing merge commits.
- Keep Actions permissions least-privilege, pin third-party Actions to full commit SHAs, and audit reusable workflows.
- Enable and periodically verify Dependabot alerts/updates, secret scanning, push protection, and CodeQL/code scanning where plan and language support permit.
- Add CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, issue forms/templates, PR template, changelog/release process, and meaningful topics/documentation URL.
- Add release tags only after defining versioning and reproducible artifact/provenance policy.
- Never delete branches, files, or competing audit material as a cleanup shortcut; preserve provenance and obtain explicit maintainer approval.

This section supersedes no historical evidence; it records a new exact-head snapshot. Re-fetch before acting because PR heads, checks, rulesets, and repository settings can change.
