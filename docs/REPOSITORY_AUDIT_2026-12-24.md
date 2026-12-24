# GENESIS Engine — Repository Audit 2026-12-24

**Версия отчёта:** 0.3.0 (GitHub hygiene и структура репозитория)  
**Состояние:** IN PROGRESS — это не финальный аудит всех 1,274 объектов репозитория и не приёмка продукта.  
**Проверяемая ветка:** `main`  
**Проверенный HEAD:** `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`  
**Метод:** GitHub API: метаданные репозитория, recursive tree, содержимое ключевых файлов, active repository ruleset, открытые PR, PR checks и review metadata. Внешние практики используются как сравнительный ориентир, не как норматив GENESIS.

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


---

## 11. Evidence update 0.2 — CI gate root cause and exact-head verification (2026-12-24)

This section supersedes any earlier wording that described the missing `integrity-contracts` check as unexplained. The active repository ruleset and workflow trigger were inspected directly.

### 11.1 Active main ruleset — confirmed

Readable ruleset: `main-stream0-gate` (ID `30273547`), enforcement `active`, applies to `refs/heads/main`.

Required status contexts:
- `agent-pr-gate`
- `selftest`
- `integrity-contracts`

Strict required-check policy is enabled. No bypass actors are configured. The dedicated branch-protection endpoint returned 403 to this integration, so the finding is based on the directly readable active repository ruleset, not an assumed branch-protection response.

### 11.2 R-02 root cause — confirmed path-filter omission

The workflow `.github/workflows/integrity-contracts.yml` exists and defines the job `integrity-contracts`. Its `pull_request.paths` list is restricted to integrity-related source, tests, constitution/law documents, witness files, and the workflow itself.

The changed files in PR #41 are:
- `.github/workflows/source-python-dependency-graph.yml`
- `docs/migration/SOURCE_REPOSITORY_LIST.json`
- `source_dependency_graph_v01.py`
- `test_source_dependency_graph_v01.py`

None match the `integrity-contracts.yml` pull-request path list. Therefore the workflow is not created for PR #41, so the globally required `integrity-contracts` context is absent. This explains the missing context and is consistent with PR #41 remaining `mergeable_state=blocked`.

The same structural issue affects PR #53 (two CI workflow files) and PR #54 (the audit document): neither change set matches the integrity workflow's path filter. Both PRs also report `mergeable_state=blocked`.

**Recommended correction — do not weaken the ruleset:** ensure the required `integrity-contracts` check is emitted for every pull request. The simplest robust option is to remove the workflow-level `pull_request.paths` restriction and run the integrity contract suite on all PRs. If runtime cost requires conditional execution, retain an always-created required job/check and make its no-relevant-change path explicit and successful; do not omit the workflow/check entirely. Keep push path filtering if useful. Add a regression test that compares required check contexts with workflow triggers.

### 11.3 PR #41 exact-head checks — confirmed

HEAD: `8a41d508de5e2c1b108a047bf49891e2b5d00c47f1c0ce0b0299fad7ed230228`.

Observed check runs:
- `agent-pr-gate`: success
- `selftest`: success
- source graph `discover`: success
- `genesis`: success
- `integrity-contracts`: absent

The full owner-wide static scan is separately reported in the PR body as run `51262584612`, SUCCESS, with 92/92 repositories PASS. This closes only the bounded tracked-Python scan described in the PR; it does not establish a full runtime dependency graph.

### 11.4 PR #53 exact-head checks — confirmed

HEAD: `c6a1b4cc9e13db4990ec10b87ba7b4afd1e69a61b065fa113f0dfd6d5799c4e3`.

Both intended workflow changes are present in the diff:
- `aaps-genesis-integration.yml`: adds the commons adapter and requirements file to `pull_request.paths`.
- `aaps-cycle-registry.yml`: adds `AAPS/architecture/cycle_artifact_coverage.v0.1.0.json` to `pull_request.paths`.

Exact-head PR workflow runs:
- `AAPS reconstructed cycle registry validation` — SUCCESS (run `51426428158`)
- `AAPS GENESIS read-only integration` — SUCCESS (run `51426428165`)
- agent gate workflow run `51426428164` — workflow SUCCESS; `selftest` SUCCESS; `agent-pr-gate` SKIPPED.

The skipped `agent-pr-gate` job is explained by its explicit workflow condition: it runs only for head branches beginning `agent/` or `review/`. PR #53 uses `fix/gh23-pr-path-filters`. This is not evidence that the path-filter changes failed. The skipped job still needs to be considered against required-check semantics, but it is distinct from the missing `integrity-contracts` workflow context.

### 11.5 PR #54 exact-head checks — confirmed

HEAD: `e0814efb9900b0fe1ae8a1ea930b8de530551b17df7bd690c1dc5394bbcf9ca2`.

- `genesis`: SUCCESS
- `selftest`: SUCCESS
- `agent-pr-gate`: SKIPPED because the branch is `audit/repository-assessment-2026-12-24`, outside the workflow's `agent/*` and `review/*` condition.
- `integrity-contracts`: absent because the audit document is outside its pull-request path filter.

PR #54 remains Draft. No merge or change to `main` was performed during this evidence update.

### 11.6 New finding R-07 — fail-open exit code in the static graph scanner (HIGH)

In `source_dependency_graph_v01.py`, `run_discovery()` correctly reports overall status `PARTIAL` if any repository is PARTIAL, UNKNOWN, or FAIL. However, `main()` currently returns exit code 0 whenever at least one repository is PASS:

```python
return 0 if result["repository_status_counts"].get("PASS", 0) > 0 else 1
```

Consequently, a future mixed result such as 91 PASS + 1 UNKNOWN (or any combination containing at least one PASS and one non-PASS) can produce overall `PARTIAL` while the process exits successfully. A workflow invoking this command may therefore display SUCCESS despite incomplete source coverage.

**Required correction:** exit successfully only when the overall result is `PASS` (all scanned repositories meet the scanner's PASS criteria); return non-zero for PARTIAL/UNKNOWN/FAIL. Add regression tests for mixed status counts and for an all-non-PASS result. Preserve the report JSON even when returning non-zero so evidence remains inspectable.

This is a source-level defect in the PR #41 implementation, separate from the current reported 92/92 successful scan. It should be fixed and tested before treating the scanner as a dependable recurring gate.

### 11.7 Revised P0 actions

1. Correct `integrity-contracts.yml` so its required check exists on every PR; preserve the active ruleset.
2. Add a repository-wide regression test that checks required status contexts against workflow trigger/path coverage.
3. Fix the scanner's fail-open exit-code condition and add mixed-result tests in PR #41.
4. Re-run the affected checks on the resulting exact PR HEAD SHAs; do not reuse evidence from previous SHAs.
5. Keep PR #53's two exact-head path-filter checks as confirmed PASS; separately decide whether the branch-scoped agent gate is intentionally required only for `agent/*` and `review/*`.

**Updated verdict:** the primary cause of the missing `integrity-contracts` check is now identified: the active ruleset requires it globally, while the workflow is filtered to a limited set of paths. PR #53's two target workflows passed on its exact HEAD. PR #41's source graph scan passed its reported 92-repository snapshot, but its CLI exit condition contains a fail-open defect that must be corrected. Product-level film acceptance remains NOT ESTABLISHED.


---

## 12. Evidence update 0.3 — GitHub repository hygiene, discoverability and structural remediation (2026-12-24)

### 12.1 Fresh repository snapshot — confirmed against main

- Repository: public, default branch `main`; current main tree SHA: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`.
- Recursive Git tree: **1,274 entries = 1,191 files + 83 directories**; GitHub response was not truncated.
- Root level: **129 entries**.
- GitHub Actions: **15 workflow files** under `.github/workflows/`.
- Open issue count in current repository metadata: **23** (the earlier section's 22 is a previous snapshot and is superseded).
- Active ruleset `main-stream0-gate` remains enabled for `refs/heads/main`; it blocks deletion and non-fast-forward updates and requires `agent-pr-gate`, `selftest`, `integrity-contracts` with strict checks and no bypass actors.

### 12.2 New finding GH-01 — README is present but materially stale and misidentifies the repository

The root `README.md` exists, but its opening identity is still **“GENESIS v0.5 — Operator Genesis + неподвижная точка”** and its visual assets point to the historical `rtynbirf/genesis-v05` repository. Its embedded repository passport reports **343 files / 29 folders / 188 commits / updated 2026-12-16**, while the current repository tree contains **1,191 files / 83 directories**. It therefore gives visitors materially outdated repository identity and inventory data.

The README later contains current GENESIS Engine architecture, migration and sandbox-runtime sections, but these are appended after the legacy v0.5 narrative. The document is internally mixed: historical project passport and current engine claims coexist without a clear hierarchy or status boundary.

**Required remediation:**
1. Rewrite the first screen of root `README.md` as the current GENESIS Engine entry point: purpose, current state, supported entry points, verified capabilities, explicit limitations, installation/test quickstart, documentation map, contribution and security links.
2. Remove generated/stale numerical passport counters from the README, or generate them from the current tree/commit in CI with a timestamp and source SHA. Never hand-maintain counts.
3. Move historical v0.5 narrative and its old visual identity into a clearly marked history/migration document only after checking inbound links and references. Preserve the material; do not delete or bulk-move production/code assets.
4. Separate capability statements into **implemented**, **tested**, **observed in a real run**, **independently verified**, and **not yet production accepted**. Synthetic H.264/AAC tests must not be presented as a completed film.

### 12.3 New finding GH-02 — community and contribution entry points are incomplete

Direct checks on `main` confirmed:
- Present: `LICENSE`, `CITATION.cff`, `SECURITY.md`, `README.md`, `.github/dependabot.yml`, workflow collection.
- Missing at repository root / supported locations checked: `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SUPPORT.md`, `.github/ISSUE_TEMPLATE/`.
- No pull request template was found in the root, `docs`, or `.github` listing.
- `docs/` contains domain folders (architecture, assurance, decisions, engineering, governance, migration, principles, provenance, security), but no obvious `docs/README.md` landing index was found in its directory listing.

This is not a claim that GitHub requires every optional file for repository operation. These are contributor-discoverability and community-governance gaps. GitHub documents README, license, citation, contribution guidance and code of conduct as useful project communication; it supports issue forms and PR templates for structured submissions.

**Required remediation:**
1. Add `CONTRIBUTING.md` with exact setup, supported Python/runtime versions, test commands, test categories, evidence expectations, branch naming, PR rules, generated-file policy, no-main-direct-commit rule, and rollback expectations.
2. Add a `CODE_OF_CONDUCT.md` only with an explicitly chosen policy and a real enforcement contact/process.
3. Add `SUPPORT.md` explaining where to report usage questions versus defects, production blockers, security issues and urgent incidents.
4. Add GitHub Issue Forms under `.github/ISSUE_TEMPLATE/`: bug report, feature proposal, production/QA failure, documentation/architecture issue. Each must collect reproduction, expected/actual behavior, exact commit/run, evidence links and severity.
5. Add `.github/PULL_REQUEST_TEMPLATE.md` with intent, linked issue/decision, scope, changed artifacts, tests run, evidence SHA, migration/rollback impact, security impact and explicit status (PASS/PARTIAL/UNKNOWN/BLOCKED).
6. Add `docs/README.md` as a navigable map by domain and lifecycle, with canonical links and status labels. Do not duplicate the contents of the underlying documents.

### 12.4 New finding GH-03 — duplicate CODEOWNERS creates avoidable governance ambiguity

Both `CODEOWNERS` at repository root and `.github/CODEOWNERS` exist. The root file contains `* @rtynbirf`; `.github/CODEOWNERS` contains a global owner and an explicit `/.github/` owner. GitHub searches `.github/CODEOWNERS` before the root file, so the two files are not equal-authority sources; the root copy is redundant and can mislead maintainers reviewing ownership policy.

**Required remediation:** retain one canonical `.github/CODEOWNERS`; remove the root duplicate only in a dedicated PR after checking all ownership patterns and confirming that every listed owner has write access. Add an automated check that exactly one canonical CODEOWNERS file is maintained and that all patterns parse. Require CODEOWNERS review for sensitive paths only when the ruleset and actual reviewer availability support it.

### 12.5 New finding GH-04 — documentation structure and root-level sprawl require controlled treatment

The tree has 129 root entries, including many Python implementation and test modules alongside top-level project documents, multiple historical/runtime generations and domain directories. This is a discoverability and maintenance risk, but it does **not** justify mass relocation: root-level imports, scripts, CI path filters, manifests, docs links and historical evidence may depend on current paths.

**Required remediation sequence:**
1. Build a machine-readable inventory: path, type, domain, lifecycle status, owner, importers/references, workflow references, test coverage, generated/source-of-truth classification, last activity and retention reason.
2. Identify canonical entry points and classify files as active core, active adapter/worker, test, generated artifact, historical/compatibility, evidence/ledger, production asset or unresolved.
3. Add a root `README.md` navigation map and domain-level `README.md` files before moving files.
4. For each proposed move, produce a dependency/reference diff (Python imports, dynamic imports, YAML paths, shell scripts, JSON manifests, docs links, workflow filters, artifact paths), then a reversible move PR with compatibility shims where needed.
5. Move only one bounded domain at a time; require tests and link/path validation. Do not reorganize by aesthetic preference or copy a vendor's directory structure.

### 12.6 New finding GH-05 — required-check policy and workflow triggers are not aligned

The ruleset globally requires `integrity-contracts`, but `.github/workflows/integrity-contracts.yml` uses a restricted `pull_request.paths` list. PRs changing unrelated files do not create the required check. The exact root cause and examples are recorded in §11.2. This is a merge-governance defect, not merely a documentation issue.

**Required remediation:** always emit the required check on every PR, or create an always-running wrapper job with a deterministic no-op success path when no relevant files changed. The required job name must remain stable and must not silently skip. Add a regression test that compares active ruleset required contexts to actual workflow event/branch/path coverage for representative changed-file sets.

### 12.7 GitHub-facing repository hygiene score — explicit 15-control denominator

This is a new, narrow control set for repository discoverability/governance. It is **not** GENESIS product completion and does not replace the earlier 10/15 checklist, which used a different rubric.

| # | Control | Current result |
|---:|---|---|
| 1 | Current, accurate root README | FAIL — exists, but identity and embedded inventory are stale |
| 2 | LICENSE | PASS |
| 3 | CITATION.cff | PASS |
| 4 | SECURITY.md | PASS — file exists; live security feature settings not inferred |
| 5 | CONTRIBUTING.md | FAIL — not found |
| 6 | CODE_OF_CONDUCT.md | FAIL — not found |
| 7 | SUPPORT.md | FAIL — not found |
| 8 | Single canonical CODEOWNERS | FAIL — duplicate root and .github copies |
| 9 | Issue templates / forms | FAIL — directory not found |
| 10 | Pull request template | FAIL — not found in checked supported locations |
| 11 | Dependabot configuration | PASS — .github/dependabot.yml exists |
| 12 | GitHub Actions workflows | PASS — 15 workflow files present; quality/gate coverage assessed separately |
| 13 | Active main ruleset | PASS — strict required checks, deletion/non-FF blocked, no bypass |
| 14 | Required-check trigger coverage | FAIL — integrity-contracts can be absent on PRs |
| 15 | Documentation landing index | FAIL — no docs/README.md found |

**Result: 6/15 = 40.0%** for this explicitly defined GitHub-facing repository hygiene control set. This score measures presence/accuracy of these 15 controls only. It does not measure source-code quality, security feature enablement, architecture maturity, runtime reliability or film readiness. A future reassessment must use the same denominator or publish a new rubric and baseline.

### 12.8 Feature proposals grounded in repository operations

- **Repository map generator:** CI-generated file/domain inventory with freshness SHA and ownership metadata; stale maps fail validation.
- **GitHub governance contract test:** parse rulesets/workflows and fail when a required check can be omitted by event, branch or path filters.
- **Issue/PR evidence schema:** every defect/feature carries intent, observed behavior, reproduction, commit/run SHA, evidence, impact, owner, acceptance criteria and closure proof.
- **Docs link and path checker:** validate relative Markdown links, workflow paths, manifest references and code-owner patterns on every PR.
- **Generated-vs-source-of-truth policy:** identify generated files, generator command, deterministic inputs and drift check; do not hand-edit generated output.
- **Large/binary asset policy:** classify media/model assets, define Git LFS or external artifact storage only where file size and collaboration needs justify it; retain checksums, license/provenance and retrieval instructions.
- **Architecture decision records:** record why a structural change is made, alternatives considered, consequences, reversibility and evidence; decisions do not become immutable law merely because they are recorded.
- **Repository readiness dashboard:** separate repository hygiene, code/test health, operational reliability and production artifact acceptance; show UNKNOWN/BLOCKED distinctly.

### 12.9 Current audit PR state

PR #54 remains open and Draft on `audit/repository-assessment-2026-12-24`, head `d2557d723062927ef37b8396ed5ab8c8323603b016673226602969a4457c2661`. Its latest commit is documentation-only; `main` remains unchanged. The latest workflow-run lookup for this exact SHA returned only the agent-gate workflow run; it is not evidence that all three required checks passed. Do not reuse prior-SHA checks as proof for the current HEAD.

### 12.10 External reference boundary

The GitHub documentation used here is an orientation for repository discoverability, contribution workflows, rulesets and security features—not an authority over GENESIS architecture:
- GitHub repository best practices: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- GitHub pull request standardization: https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- GitHub public repository community profile: https://docs.github.com/en/enterprise-cloud@latest/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories
- GitHub issue and PR templates: https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates

**Updated verdict 0.3:** the repository has a substantial code, tests, documentation and CI footprint, but the public-facing entry point is still materially anchored to the old v0.5 identity. Contributor/community files and documentation navigation are incomplete; CODEOWNERS is duplicated; the required-check trigger mismatch remains a merge blocker. The new GitHub-facing hygiene score is 6/15 (40.0%) under the stated 15-control rubric. No code or structural relocation was performed. GENESIS end-to-end production film acceptance remains NOT ESTABLISHED.


---

## 13. Evidence update 0.4 — workflow security and repository policy corrections (2026-12-24)

### 13.1 Important correction: CODEOWNERS precedence

The repository has two copies:
- `/.github/CODEOWNERS`
- `/CODEOWNERS`

GitHub's documented search order gives precedence to `.github/CODEOWNERS`, then root, then `docs/`. Therefore this is not two simultaneously merged ownership maps: the `.github/CODEOWNERS` file is the effective one and the root copy is ignored for CODEOWNERS evaluation while the higher-priority file exists. Finding GH-03 is refined: **redundant/confusing duplicate, not two active policies**. Keep the canonical `.github/CODEOWNERS`; remove the root copy only after reference/history review and in a dedicated PR.

### 13.2 New finding GH-06 — excessive write permissions in automation need threat-model review

A scan of all 15 workflow files found explicit `contents: read` in most workflows, but two workflows declare repository write access:

- `.github/workflows/pentad.yml`: workflow-level `contents: write`; job runs only when `github.ref == 'refs/heads/main'`, then may commit and push changes under `dm/`.
- `.github/workflows/source-account-audit.yml`: workflow-level `contents: write` plus read scopes for Actions, Issues, Pull Requests and Security Events. Its workflow name says “read-only source-account audit”, but the job also preserves the generated snapshot in the target repository and pushes a commit to the triggering branch. The workflow supports `workflow_dispatch` without a branch restriction in the trigger; the write token therefore deserves explicit branch/scope containment.

This is not proof of exploitation or a confirmed vulnerability. It is a privilege-boundary and least-privilege review finding. GitHub recommends setting the minimum `GITHUB_TOKEN` permissions required and pinning third-party Actions to full commit SHAs. The inspected `uses:` references in these 15 workflow files are full 40-character commit SHAs; this is a positive control, but provenance of each SHA and action update process still need verification.

**Required remediation:**
1. Move permissions from workflow scope to individual jobs; declare `permissions: {}` by default where possible.
2. Keep read-only discovery jobs on `contents: read`; isolate snapshot publication into a separate job with only the exact write permission it needs.
3. Restrict snapshot publication to a dedicated non-main branch or use artifact upload / a PR-producing mechanism. Do not let a manually dispatched audit write to an arbitrary ref.
4. For `pentad`, document the append-only journal write contract, concurrency, retry semantics and behavior under active main ruleset. Prefer a dedicated branch + PR or a controlled GitHub App if direct main pushes cannot satisfy the required checks.
5. Add workflow security checks for unexpected write scopes, unpinned action references, untrusted expression interpolation in shell, missing timeouts, missing concurrency where overlapping runs can mutate state, and artifacts with excessive retention.
6. Review whether `security-events: read` and all other source-audit scopes are needed; remove unused scopes.
7. Test actual bot behavior against the active ruleset. Do not assume a configured write permission means the bot push can or should bypass protection.

### 13.3 New finding GH-07 — SECURITY.md is present but its policy text is tied to legacy project identity

`SECURITY.md` exists, which is positive. Its contents, however, refer repeatedly to `genesis-v05`, `witness_v05.py`, `engine_v0_2.py`, `genesis-v05-watch.yml`, a single named “owner/master”, and a project-specific ledger path. The current repository contains later Runtime/Core versions and a broader architecture. The policy therefore needs a scope refresh so that vulnerability reporting, supported versions, response commitments, disclosure rules and secret-handling apply to the current repository and its actual maintained components.

The file states that private vulnerability reporting should be used, but the live enablement/configuration of that GitHub feature was not verified in this audit. Do not present the channel as operational until its repository setting is checked.

**Required remediation:** publish a current security policy with (a) supported/released versions, (b) verified private reporting channel and fallback, (c) acknowledgement/triage targets that the maintainers can meet, (d) coordinated disclosure procedure, (e) secret and credential response, (f) security-relevant artifact/provenance handling, and (g) a clear ownership/escalation process. Remove obsolete v0.5-only instructions or label them as historical compatibility details.

### 13.4 New finding GH-08 — README quickstart and product claims need a reproducible clean-environment path

The README lists many direct test commands and correctly warns that synthetic media is not a production film. However, the current front page does not provide one concise clean-checkout quickstart with declared supported Python version(s), optional external tools (ffmpeg/ffprobe), installation/setup, a minimal smoke test, full test command and expected outputs. The README also refers to multiple historical versions and test generations in a single sequence.

**Required remediation:** create one verified quickstart from a fresh clone in a clean environment. Separate:
- minimal core setup and smoke test;
- full unit/contract test suite;
- integration tests requiring network or external services;
- media tests requiring ffmpeg/ffprobe;
- sandbox-only synthetic media test;
- production execution (currently HOLD / not accepted).

Record exact commands, tool versions, platform assumptions, expected artifacts and known failure modes. Run these instructions in CI or a reproducible container and link the run SHA. Do not claim an install path works until executed from a clean checkout.

### 13.5 GitHub repository requirements versus recommendations — classification clarification

The hygiene checklist is an operational readiness rubric, not a claim that GitHub technically requires all 15 items for every repository. In particular:
- A license and accurate README are fundamental repository communication controls.
- CONTRIBUTING.md improves contribution discoverability; GitHub surfaces it in the repository UI.
- CODE_OF_CONDUCT.md is a community governance choice and should only be adopted with a real enforcement process.
- SUPPORT.md, issue forms and PR templates are useful process controls, not universal merge requirements.
- CODEOWNERS is effective only when placed in a supported location and when owners have suitable repository permissions.
- The active ruleset and required-check semantics are hard merge-governance controls in this repository.

The score **6/15 = 40.0%** remains a locally defined 15-control baseline. It should not be described as a GitHub certification or a mandatory GitHub compliance percentage.

### 13.6 Updated remediation order

1. **P0 — required check liveness:** make `integrity-contracts` emit a check for every PR; test required-context coverage against the active ruleset.
2. **P0 — scanner fail-closed:** fix the mixed-status exit code and add regression tests.
3. **P1 — automation privilege boundaries:** isolate the two write-capable workflows, constrain refs and scopes, verify behavior under the ruleset.
4. **P1 — current repository identity:** rewrite README front page and quickstart; refresh SECURITY.md scope and reporting channel.
5. **P1 — community workflow:** add CONTRIBUTING, issue forms, PR template, support instructions; decide on a CODE_OF_CONDUCT only with enforcement capacity.
6. **P1 — canonical ownership and docs map:** keep one effective CODEOWNERS file and add docs landing navigation.
7. **P2 — structural inventory:** build file/dependency/reference map before moving any code or assets.
8. **P2 — end-to-end production proof:** execute one real production run and independently inspect the final master.

**Updated verdict 0.4:** the repository already has several sound controls: an active strict main ruleset, read-only permissions in most workflows, full-SHA action references in the inspected workflow set, Dependabot configuration, and a substantial automated test suite. These strengths coexist with the required-check liveness defect, two write-capable automation surfaces requiring containment, stale README/SECURITY identity, missing contributor-facing entry points and weak top-level navigation. No production code, workflow, branch protection or main-branch content was changed in this update; this commit updates the audit report only.
