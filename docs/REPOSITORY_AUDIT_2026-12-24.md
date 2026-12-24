# GENESIS Engine — Repository Audit 2026-12-24

**Версия отчёта:** 0.1.0 (первичный доказательный срез)  
**Состояние:** IN PROGRESS — это не финальный аудит всех 1,274 объектов репозитория и не приёмка продукта.  
**Проверяемая ветка:** `main`  
**Проверенный HEAD:** `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`  
**Метод:** GitHub API: метаданные репозитория, recursive tree, содержимое ключевых файлов, branch protection, открытые PR, PR checks и review metadata. Внешние практики используются как сравнительный ориентир, не как норматив GENESIS.

## 1. Краткое резюме

Репозиторий уже содержит значительную инженерную основу: архитектурный baseline, конституцию с явным статусом гипотез, runtime/planner/worker/evidence модули, тесты, workflow, Dependabot, SECURITY, LICENSE, CODEOWNERS и обязательные проверки для main.

При этом репозиторий находится в переходном состоянии: актуальная архитектура GENESIS Engine соседствует с исторической оболочкой genesis-v05. Главная проблема первого среза — не отсутствие инженерных механизмов, а разрыв между фактическим масштабом и структурой проекта и его главным README/отчётной навигацией, а также неполная стандартизация вклада и неполное совпадение обязательных CI-гейтов с фактически запускаемыми проверками.

**Нельзя честно вывести единый процент готовности GENESIS** из количества файлов, тестов или PR. Нужна взвешенная карта возможностей с проверкой реального исполнения и финального артефакта. В этом отчёте проценты применяются только к явно определённому контрольному списку.

## 2. Снимок GitHub

- Репозиторий: `genesis-engine-project/genesis`, public, default branch `main`.
- Recursive tree: **1,274 entries**, ответ GitHub не помечен как truncated.
- Открытые Issues: **22** по метаданным репозитория.
- На момент среза открытые PR включают #41 и #53, а также серию runtime/recovery/capability PR #32, #35–#52.
- `main` защищена; требуемые status checks: `agent-pr-gate`, `selftest`, `integrity-contracts`.
- Последний проверенный commit main: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b` (2026-12-23T05:30:41Z).

## 3. Оценка по процентам — только с определённым знаменателем

### 3.1 Минимальный репозиторный контрольный список — 10/15 = 66.7%

Это внутренний чек-лист навигации и сотрудничества, а не утверждение, что GitHub требует каждый файл для любого репозитория.

| Проверка | Состояние | Основание |
|---|---|---|
| README.md | PARTIAL / STALE | Файл есть, но заголовок и основной паспорт описывают genesis-v05; паспорт показывает 343 файла, 29 папок и дату 2026-12-16, тогда как текущий tree содержит 1,274 entries. |
| LICENSE | PRESENT | Корневой LICENSE есть; метаданные GitHub указывают MIT. |
| SECURITY.md | PRESENT | Корневой файл существует. |
| CODEOWNERS | PRESENT | Есть корневой и .github варианты; требуется сверить правила и оставить один канонический источник. |
| .gitignore | PRESENT | Корневой файл существует. |
| CONTRIBUTING.md | MISSING | Не обнаружен в корне, docs или .github. |
| CODE_OF_CONDUCT.md | MISSING | Не обнаружен в корне, docs или .github. |
| SUPPORT.md | MISSING | Не обнаружен в корне, docs или .github. |
| Issue forms/templates | MISSING | В .github/ISSUE_TEMPLATE нет шаблонов. |
| Pull request template | MISSING | Не обнаружен .github/PULL_REQUEST_TEMPLATE.md или каталог шаблонов. |
| CI workflows | PRESENT | В .github/workflows существует набор рабочих процессов. |
| Required checks on main | PRESENT | Защита main требует три контекста. |
| Dependency update automation | PRESENT | .github/dependabot.yml настраивает weekly GitHub Actions updates. |
| CHANGELOG | PRESENT | Корневой CHANGELOG.md существует. |
| Citation metadata | PRESENT | CITATION.cff существует. |

**Расчёт:** 10 PRESENT / 15 пунктов = 66.7%. README отмечен PARTIAL, поэтому фактическая полезность навигационного слоя ниже этого числа. Security scanning, private vulnerability reporting и dependency review не засчитаны как PASS: настройки и фактические результаты требуют отдельной проверки.

### 3.2 Готовность реального кинопроизводства

**UNKNOWN / NOT ESTABLISHED по этому срезу.** В коде присутствуют runtime-адаптер видео и тесты структурного/медиа-QA. Однако сам факт наличия адаптера, тестов, workflow или JSON-манифеста не доказывает, что в production credentials/среде создан, проверен и принят финальный master-файл. Требуется отдельный реальный прогон с сохранением master, аудио, длительности, QC и независимого свидетельства.

## 4. Подтверждённые сильные стороны

1. **Архитектурная постановка:** GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md описывает intent → specify → decompose → plan → schedule → execute → verify → accept с replanning/recovery. DAG трактуется как форма исполнения, а не как вся творческая онтология.
2. **Эпистемическая дисциплина:** GENESIS_CONSTITUTION.md не объявляет «СМЫСЛ = ИСТИНА = СЕМАНТИЧЕСКОЕ ЯДРО» самодоказывающейся аксиомой; различает намерение, интерпретацию, факты, доказательства и неопределённость.
3. **Безопасность локального исполнения:** docs/GENESIS_LOOP.md явно говорит, что `--allow-local-exec` — не песочница; программный вызов по умолчанию BLOCKED; недоверенный код должен идти через fail-closed sandbox adapter.
4. **Тестовая и CI-база:** множество модульных и интеграционных тестов, специализированные workflow и обязательные checks на main.
5. **Прозрачные границы:** TODO.md и KNOWN_ISSUES.md фиксируют незакрытые задачи и ограничения (например, эвристический планировщик, неполная независимость семантики Witness, ограниченность статического анализа).

## 5. Подтверждённые проблемы и риски

### R-01 — README и верхний уровень не отражают текущую систему (HIGH)

Корневой README называет проект «GENESIS v0.5», описывает Operator Genesis, паспорт из 343 файлов / 29 папок / дату 2026-12-16 и перечисляет ранние команды запуска. Это расходится с текущей архитектурой Engine и tree на 1,274 entries. REPORT.md датирован 2026-11-28, TODO.md и KNOWN_ISSUES.md также используют исторический заголовок genesis-v05.

**Исправление:** переписать README как актуальную точку входа GENESIS Engine: миссия, границы, quickstart, текущая схема компонентов, проверенные команды, статус production run, карта документации, ссылки на Конституцию/Architecture/Decision Log/Release Policy. Исторический v0.5 перенести в `docs/history/genesis-v05/README.md` или оставить как отдельный исторический документ, не как лицо проекта.

### R-02 — Требуемый CI-контекст не подтверждён на PR #41 (HIGH)

Branch protection main требует `agent-pr-gate`, `selftest`, `integrity-contracts`. На точном HEAD PR #41 (`8a41d508de5e2c1b108a047bf49891e2b5d00c47f1c0ce0b0299fad7ed230228`) check-runs показывают `agent-pr-gate` и `selftest` успешными, а также `genesis` и `discover`; `integrity-contracts` среди check-runs не обнаружен. PR имеет `mergeable=true`, но `mergeable_state=blocked`. Review list пуст.

**Исправление:** выяснить, почему workflow integrity-contracts не запускается на этой ветке/событии; привести триггеры и path filters к единому покрытию; убедиться, что check публикуется на каждом PR, включая изменения workflow/контрактов. Не ослаблять защиту main ради обхода отсутствующего статуса.

### R-03 — Разрыв path-filter покрытия уже выявлен в PR #53 (MEDIUM/HIGH)

PR #53 сообщает о двух подтверждённых разрывах: два набора файлов участвовали в push-фильтрах соответствующих workflow, но не были включены в pull_request.paths. Из-за этого PR-изменения могли не запускать предназначенную проверку до merge.

**Исправление:** проверить diff PR #53 и его exact-head checks; после подтверждения расширить аудит на все workflow: сравнить push/pull_request paths, проверить отсутствие критичных path filters у обязательных merge checks и добавить тест/скрипт, который выявляет несовпадающее покрытие.

### R-04 — Статический граф PR #41 не равен полному графу зависимостей (MEDIUM)

PR #41 корректно ограничивает утверждение: анализирует tracked Python, извлекает module-path imports и консервативные same-file call edges. Он явно не покрывает другие языки, reflection, dynamic imports, plugin loading, dependency injection и generated code.

**Исправление:** сохранить это ограничение в README и evidence; отдельными слоями добавить manifest/dependency graph (pyproject/requirements/lockfiles), workflow/action graph, runtime-observed edges и plugin/provider registry. Не переименовывать статический граф в «полный runtime graph».

### R-05 — Дублирующиеся CODEOWNERS (LOW/MEDIUM)

Есть `/CODEOWNERS` и `.github/CODEOWNERS`. GitHub использует один приоритетный файл; два источника увеличивают риск рассинхронизации.

**Исправление:** проверить содержимое обоих файлов, оставить один канонический (предпочтительно корень для видимости), второй удалить отдельным PR; добавить тест/проверку наличия ровно одного файла.

### R-06 — Отчётность и документация не разделяют текущий статус и историю (MEDIUM)

REPORT.md, TODO.md, KNOWN_ISSUES.md сохранили историческую терминологию и могут давать неверное представление о текущем статусе. В то же время новые документы GENESIS Engine уже существуют.

**Исправление:** ввести единый индекс документов и правила жизненного цикла: CURRENT, HISTORICAL, SUPERSEDED, EXPERIMENTAL. Для каждого статуса — владелец, дата проверки, источник фактов и ссылка на актуальную замену. Не удалять историю без необходимости.

## 6. Предлагаемые улучшения (не обязательные догмы)

- **Intent/Result Contract registry:** единый машиночитаемый контракт входного намерения, критериев приёмки, ограничений, артефактов и authority.
- **Run Manifest vNext:** точные source SHA, worker/provider/version, environment, parameters, inputs/outputs hashes, evidence references, timestamps, retry lineage, approvals и final artifact hash.
- **Evidence freshness/invalidation:** изменение исходника, worker, критериев или среды должно помечать прежнее доказательство как stale, а не молча переиспользовать.
- **Independent Witness diversity:** не только отдельный процесс, но и независимая реализация критичных проверок/оракулов; mutation tests против самоподтверждения.
- **Runtime recovery drills:** kill/restart, duplicate dispatch, stale lease, partial artifact publication, network partition, fencing epoch rollback; результат — воспроизводимые evidence bundles.
- **Media acceptance:** проверка конечного master (а не промежуточного файла): duration, frame rate, frame integrity, audio streams, loudness, black/silent intervals, subtitle sync, character continuity, manifest-to-master hash.
- **GitHub repository hygiene:** CONTRIBUTING, Code of Conduct, SUPPORT, Issue Forms (bug/feature/security contact), PR template, один CODEOWNERS, docs index, release process, labels/milestones, security scanning и private vulnerability reporting — после проверки применимости.
- **Workflow integrity:** автоматический аудит triggers, permissions, action SHA pins, artifact retention, concurrency, fork behavior, secrets exposure, path filters и required check names.

## 7. План следующих работ

| Приоритет | Работа | Критерий закрытия |
|---|---|---|
| P0 | Разобрать блокировку PR #41 | Все три required checks присутствуют и успешны на exact head; review выполнен; merge не делается без требуемого процесса. |
| P0 | Проверить PR #53 | Оба целевых workflow реально отработали на exact head; path coverage regression test добавлен. |
| P1 | Перестроить README и навигацию | Новый README соответствует фактическому tree и актуальному архитектурному baseline. |
| P1 | Нормализовать community health files | Добавлены CONTRIBUTING, CODE_OF_CONDUCT, SUPPORT, issue/PR templates; один CODEOWNERS. |
| P1 | Проверить все workflows и permissions | Матрица событий/путей/permissions/check names + негативные тесты. |
| P1 | Инвентаризировать открытые PR/Issues | Каждый связан с проблемой, доказательством, зависимостями и статусом; stale/duplicate помечены, не удалены молча. |
| P2 | Полный runtime и media acceptance audit | Один реальный production run; master artifact + independent QC + manifest + witness. |

## 8. Что ещё НЕ проверено

- Все 1,274 entries по содержимому; tree инвентаризирован, но не каждый файл прочитан.
- Полный набор open issues, все PR diffs/reviews и все Actions runs.
- Branch/ruleset settings beyond доступные branch metadata; org-level rules and security settings.
- Реальное исполнение всех тестов в свежем окружении (GitHub check evidence проверяется по конкретным SHA, но локальный повтор не выполнялся).
- Секреты, реальные production credentials и провайдеры медиа.
- Финальный production master и его независимая приёмка.
- Полнота и лицензии исходных материалов, моделей, голосов, музыки и внешних зависимостей.

## 9. Правило достоверности процентов

Ни число файлов, ни число тестов, ни число merged PR не являются процентом готовности продукта. Дальнейший общий процент можно рассчитывать только после фиксации реестра требований/возможностей, весов, статусов PASS/PARTIAL/FAIL/UNKNOWN/BLOCKED и доказательств на конкретных SHA. UNKNOWN не переводится в PASS; отсутствие обнаруженного бага не означает отсутствие бага.

## 10. Источники и привязка

- GitHub repository: https://github.com/genesis-engine-project/genesis
- Main HEAD: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`
- PR #41: https://github.com/genesis-engine-project/genesis/pull/41
- PR #53: https://github.com/genesis-engine-project/genesis/pull/53
- Architecture baseline: `GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md`
- Constitution: `GENESIS_CONSTITUTION.md`
- Loop execution boundary: `docs/GENESIS_LOOP.md`
- GitHub repository collaboration guidance: https://docs.github.com/en/enterprise-cloud@latest/repositories/creating-and-managing-repositories/best-practices-for-repositories
- GitHub PR standardization guidance: https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests

---
**Вердикт v0.1:** ENGINE architecture and engineering mechanisms are substantially represented in source and tests; repository-facing documentation/governance is inconsistent; PR gate coverage has at least one concrete unresolved mismatch; actual production film acceptance is not established by this audit.
