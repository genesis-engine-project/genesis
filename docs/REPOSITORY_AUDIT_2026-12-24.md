# GENESIS Engine — Repository Audit 2026-12-24

**Версия отчёта:** 0.8.0 (evidence updates 0.3–0.8; governance scope и repository organization)  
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


---

## 14. Evidence update 0.5 — full workflow pass and GitHub repository order plan (2026-12-24)

### 14.1 Scope and evidence boundary

This pass re-read all 15 workflow files currently on `main`, the complete `.github/dependabot.yml`, the active repository ruleset and the current audit PR metadata. It did not execute workflows or change `main`.

- Workflow files inspected: **15/15**.
- `uses:` references: all inspected references are full 40-character commit SHAs. This verifies pin format, not that every SHA was independently checked against the publisher's canonical repository or that transitive dependencies are locked.
- Dangerous privileged triggers: no `pull_request_target` or `workflow_run` trigger was found in the 15 workflow files.
- Current active ruleset: `main-stream0-gate`, ID `30273547`, applies to `refs/heads/main`, active, no bypass actor, strict required checks; required contexts are `agent-pr-gate`, `selftest`, `integrity-contracts`. Non-fast-forward updates and branch deletion are blocked.
- The ruleset does not currently declare a merge-queue rule. Therefore absence of `merge_group` events is not recorded as a defect in the current configuration.
- The GitHub API surface available to this audit did not expose repository-level Actions/security settings. Dependabot alerts, secret scanning, push protection, code scanning, private vulnerability reporting, allowed Actions policy and default token permissions remain **UNKNOWN**, not PASS or FAIL.

### 14.2 GH-09 — repository security-feature enablement is not evidenced

The presence of `SECURITY.md`, `.github/dependabot.yml` and workflow files does not prove that GitHub security features are enabled. GitHub's current repository guidance recommends, at minimum for public repositories, Dependabot alerts, secret scanning, push protection and code scanning; it also recommends considering private vulnerability reporting.

**Required verification in repository Settings → Security / Code security and analysis:**
1. Record enabled/disabled/unavailable state for Dependabot alerts.
2. Record secret scanning and push protection state, including any exclusions.
3. Record code scanning configuration and the latest completed scan result.
4. Verify whether private vulnerability reporting is enabled and test that the documented reporting route is real.
5. Record Actions allowed-policy and default `GITHUB_TOKEN` permission settings.
6. Store a dated, redacted settings evidence record; never put secret values or sensitive tokens in the audit.

Until those settings are observed, the report must not claim that these protections are active.

### 14.3 GH-10 — workflow dependency update policy has deliberate major-version blind spots

The Dependabot file currently configures only the `github-actions` ecosystem, weekly. It explicitly ignores major-version updates for `actions/checkout`, `actions/upload-artifact` and `actions/setup-python`. The current inspected Python dependency file is `AAPS/integrations/commons-requirements.txt`, containing one direct Git dependency pinned to a commit. No root `requirements.txt` or `pyproject.toml` was found in the inspected paths.

This is not a defect merely because no pip ecosystem is configured: the current dependency manifest is narrow and Git-pinned. The risk is that ignored major updates can remain frozen indefinitely unless a separate compatibility review exists.

**Required remediation:**
- Keep full-SHA action pinning.
- Add a documented periodic compatibility lane for ignored major updates; test candidates on a non-protected branch and record the reason for accept/defer/reject.
- Consider a workflow dependency lockfile where supported and practical.
- Add a Dependabot `pip` update entry only when a maintained pip requirements/pyproject manifest with index-resolved packages exists; do not create a meaningless ecosystem entry.
- Add a dependency inventory with direct/transitive status, source URL, immutable version/commit, license, update owner and last verification date.

### 14.4 GH-11 — job time limits are not consistently declared

Only a small subset of the inspected workflows declares an explicit job-level `timeout-minutes`; several long test/validation workflows rely on GitHub-hosted runner defaults. A default timeout prevents infinite execution, but it can still allow a stuck or unexpectedly slow job to consume far more time than its intended role.

**Required remediation:** assign explicit, evidence-based `timeout-minutes` to every job. Use shorter bounds for syntax/unit/contract checks and separately justified bounds for integration/media tests. A timeout must not be used to hide flaky or slow tests: record the expected runtime distribution and surface timeout as a failure.

This is a reliability/cost hygiene gap, not a confirmed exploitable vulnerability.

### 14.5 GH-12 — checkout credential persistence should be explicit

Most inspected `actions/checkout` steps do not set `persist-credentials: false`; at least one production workflow already does. By default, checkout configures the token for subsequent Git operations in the workspace. Read-only token scopes reduce the impact, but steps that do not need authenticated Git operations should not retain credentials unnecessarily.

**Required remediation:** set `persist-credentials: false` on read-only jobs unless a later step demonstrably needs authenticated Git access. For jobs that do need writes, isolate the write operation and use a narrowly scoped token only at that step. This is hardening guidance, not evidence that a token was leaked.

### 14.6 Workflow trigger coverage and event behavior — verified distinctions

The 15 workflows have different purposes and should not all be forced into identical triggers:
- Some domain-specific workflows use `pull_request.paths` intentionally to avoid irrelevant test runs.
- The globally required `integrity-contracts` check is different: its path filter can prevent the required context from being created for unrelated PRs. That remains P0 and must be fixed with an always-emitted required check or an always-running wrapper job.
- `agent-pr-gate` contains a branch-prefix condition for `agent/*` and `review/*`; its conditional job may be skipped on other branches. Keep the distinction between the unconditional `selftest` and conditional `agent-pr-gate` explicit in ruleset/check-name testing.
- `source-account-audit.yml` has workflow-level `contents: write`, a manual dispatch trigger without a branch restriction, and a publication step that writes generated audit output back to the triggering branch. This sharpens GH-06: manual dispatch can target a ref other than the intended dedicated audit branch. Restrict publication to a dedicated branch/PR and move write permission to the publication job only.
- `pentad.yml` has workflow-level `contents: write` and is designed to append the canonical `dm/` journal on `main`. Its append-only semantics, overlap behavior, retry/idempotency and interaction with the active ruleset require a documented operational test; do not assume the write token can bypass branch governance.
- No `pull_request_target` or `workflow_run` event was found in the inspected set, so the specific privileged-untrusted-checkout failure mode was not observed.

### 14.7 New repository order plan — what to change and where

The goal is not to force GENESIS into a vendor's source tree. It is to make the repository legible and operable through GitHub's own discovery and collaboration surfaces while preserving the project's existing domain boundaries.

**Target repository entry points (recommended layout):**

```text
/
├── README.md
├── LICENSE
├── CITATION.cff
├── SECURITY.md
├── CONTRIBUTING.md
├── SUPPORT.md
├── CODE_OF_CONDUCT.md        # only if an enforceable process is adopted
├── CODEOWNERS                # optional only if chosen as the sole canonical location;
│                             # current canonical location remains .github/CODEOWNERS
├── .github/
│   ├── CODEOWNERS            # retain this as the one effective ownership file
│   ├── PULL_REQUEST_TEMPLATE.md
│   ├── ISSUE_TEMPLATE/
│   │   ├── config.yml
│   │   ├── bug_report.yml
│   │   ├── feature_request.yml
│   │   ├── production_qa_failure.yml
│   │   └── documentation_architecture.yml
│   └── workflows/
├── docs/
│   ├── README.md             # navigation map, not a duplicate manual
│   ├── architecture/
│   ├── assurance/
│   ├── decisions/
│   ├── engineering/
│   ├── governance/
│   ├── migration/
│   ├── principles/
│   ├── provenance/
│   └── security/
└── [existing source, tests, production assets and domain directories]
```

This is a target for contributor-facing documentation and navigation, not an authorization to relocate all current root-level code. The optional CODE_OF_CONDUCT file is not a universal technical GitHub requirement; adopt it only with a real response/enforcement owner. The root CODEOWNERS alternative above is shown only as a supported location; for this repository, retain `.github/CODEOWNERS` and remove the ignored root duplicate only in a dedicated reviewed PR.

**Concrete remediation order:**

1. **P0 — required check liveness:** repair `integrity-contracts` and add a governance test that reads the active ruleset and verifies all required contexts are emitted for representative PR paths/branches.
2. **P0 — fail-closed scanner:** change the discovery scanner's process exit condition to reflect overall PASS only; add regressions for mixed PASS/PARTIAL/UNKNOWN/FAIL while preserving its JSON evidence output.
3. **P1 — write-capable workflows:** split read and publish jobs in `source-account-audit.yml`; constrain the publishing ref; reduce token scopes. Test `pentad` concurrency, append idempotency and ruleset interaction.
4. **P1 — security settings evidence:** verify the GitHub security features listed in §14.2 and align `SECURITY.md` with the actual private reporting channel.
5. **P1 — public project identity:** rewrite the first screen of README around current GENESIS Engine identity, purpose, status, quickstart and navigation. Keep legacy v0.5 material as clearly labelled history/migration content.
6. **P1 — reproducible contributor path:** add `CONTRIBUTING.md` with clean clone/setup/smoke/full-test commands and evidence rules; verify every command in a clean environment before publishing.
7. **P1 — GitHub interaction templates:** add issue forms and PR template with reproduction, expected/actual result, commit/run IDs, evidence, impact, acceptance criteria, test status and rollback/security impact.
8. **P1 — support and security policy:** add `SUPPORT.md`; refresh `SECURITY.md`; adopt a Code of Conduct only with enforceable ownership.
9. **P1 — documentation navigation and ownership:** add `docs/README.md`; keep one effective `.github/CODEOWNERS`; validate patterns and owner permissions.
10. **P2 — automation hardening:** add explicit job timeouts, disable checkout credential persistence where unnecessary, periodically review ignored action major versions and retain provenance for pins.
11. **P2 — repository map before cleanup:** generate a machine-readable inventory for all tracked paths: kind, domain, lifecycle, owner, imports/references, workflow references, tests, generated/source-of-truth status, binary size/license/provenance and retention rationale.
12. **P2 — controlled restructuring:** only after the inventory, propose one bounded move at a time with import/path/link checks, compatibility shims where needed, before/after tree evidence and rollback plan. Do not bulk-move files or delete historical artifacts.
13. **P2 — production acceptance:** keep repository hygiene separate from the real-film gate; prove a reproducible run and independently inspect the final audio/video master.

### 14.8 What is done / not done — updated measurable status

- Workflow inspection: **15/15 files reviewed** in this pass.
- Full-SHA pin format: **all inspected `uses:` references satisfy the 40-character SHA format**; publisher provenance and transitive lock remain not fully established.
- Active ruleset: **1/1 current main ruleset verified** with three required contexts and no bypass.
- Privileged trigger scan: **0 occurrences** of `pull_request_target` and `workflow_run` in the 15 inspected workflows.
- Repository security feature enablement: **UNKNOWN** because repository Settings evidence was not available through the inspected API surface.
- Dependabot: Actions ecosystem configured; major updates for three core actions explicitly ignored; Python ecosystem not configured. No unsupported claim of active alerts/security updates is made.
- Workflow timeouts and checkout credential persistence: not consistently hardened; see GH-11/GH-12.
- Repository-facing hygiene baseline remains **6/15 = 40.0%** under the same local 15-control rubric from §12.7. No score increase is claimed because this pass added evidence and remediation detail, not the missing repository files or fixes.
- Current audit PR #54 is open and Draft. Before this update, the audit branch was 5 commits ahead and 0 behind `main`, with exactly one changed file (`docs/REPOSITORY_AUDIT_2026-12-24.md`). Latest exact-head workflow lookup returned only `А ПОЧЕМУ? — agent PR gate` SUCCESS; the other required contexts are not evidenced as passing for that exact SHA.
- `main` was not modified. No source code, workflow, settings, or repository structure was changed by this audit update.

**Updated verdict 0.5:** the repository has a real baseline of GitHub governance and automation, but it is not yet orderly enough at its public entry points, contributor workflow, security-settings evidence, required-check liveness and automation privilege boundaries. The right remediation is staged: repair merge gates and write scopes first, then improve discoverability and contributor interfaces, then inventory and selectively reorganize. Do not treat the repository tree as a cosmetic cleanup project; every move must preserve dependency, provenance and production continuity.

### 14.9 Current external orientation sources

- GitHub repository best practices (README, repository security features, branching, LFS): https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- GitHub contribution guidelines and supported locations: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors
- GitHub secure use of Actions (least privilege, untrusted code, action pinning): https://docs.github.com/en/actions/reference/security/secure-use
- GitHub `pull_request_target` threat model: https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target

These sources orient the GitHub-facing repository controls only; they do not prescribe GENESIS creative or production architecture.


---

## 15. Evidence update 0.6 — main-branch governance gap and concrete repository layout findings (2026-12-24)

### 15.1 GH-13 — active main ruleset does not require pull requests or reviews

A fresh read of ruleset `30273547` confirms its complete rule list:
- block non-fast-forward updates;
- block branch deletion;
- require status checks `agent-pr-gate`, `selftest`, `integrity-contracts`, with strict checks enabled.

The ruleset does **not** contain a pull-request requirement, required approving-review count, required code-owner review, required conversation resolution, signed-commit requirement or linear-history requirement. The previously confirmed no-bypass setting does not compensate for absent rules.

**Impact:** the configuration requires checks when GitHub evaluates the protected branch update, but it does not itself enforce the repository's stated PR-only governance. Direct fast-forward updates may remain possible for actors with write access, subject to any other settings not exposed by this ruleset. This is a governance gap, not evidence that an unauthorized push occurred.

**Recommended decision and remediation:**
1. Decide and document whether all changes to `main` must enter through a PR. Given the existing audit and agent/reviewer model, recommended answer is yes.
2. Add the ruleset pull-request rule and set a deliberate minimum approving-review count. Do not require code-owner review until ownership is meaningful and owners are available; alternatively start with one independent approval and add CODEOWNERS enforcement for high-risk paths.
3. Require conversation resolution if review threads are part of the accepted workflow.
4. Evaluate signed commits and linear history as separate controls; do not enable them blindly if current automation or commit provenance cannot satisfy them.
5. Test with a disposable branch and a non-production test repository before enforcing changes on `main`; verify legitimate bot and release workflows remain operable.
6. Keep bypass actors empty unless a documented, audited emergency process requires a narrowly scoped bypass.

### 15.2 GH-14 — README front matter describes a different/legacy project identity

The current README begins with legacy FORGE/REVO branding and external images hosted under `rtynbirf/genesis-v05`. Its opening title is `GENESIS v0.5 — Operator Genesis + неподвижная точка`. The passport table reports 343 files, 29 folders, 188 commits and an update date of 2026-12-16. The live main tree at the audit point has 1,191 files and 83 directories, and the repository identity is `genesis-engine-project/genesis`.

Later in the same README, current GENESIS Engine architecture, Runtime v0.8, Core v0.9 and migration governance are described. The document therefore contains both current and inherited identity without a clear hierarchy. This is more serious than merely an old heading: the first screen, image host, status snapshot and current project narrative disagree.

**Required remediation:** rewrite the first screen to identify GENESIS Engine as the current repository; describe the one-intent-to-verified-result goal; state the actual production HOLD/PAUSED boundary; link to current architecture, status, quickstart, security, contribution and production acceptance records. Move legacy genesis-v05 narrative into a clearly marked history/migration section or a dedicated historical document. Replace external image references only after checking ownership, availability, license and whether the assets belong in this repository. Remove the manually maintained file/folder/commit passport or generate it from the exact commit during release; never leave an unverified snapshot as current metadata.

### 15.3 GH-15 — root-level inventory confirms discoverability debt, but not permission for mass relocation

A fresh root contents query reports **129 root entries: 116 files and 13 directories**. The recursive tree is complete (not truncated): **1,274 entries total, comprising 1,191 files and 83 directories**.

Notable top-level concentration:
- production/core modules and their tests are mixed with governance documents, run reports, generated inventories, media assets, legacy materials and operational journals;
- root `REPO.txt` is 860,816 bytes and its role/lifecycle/refresh policy is not obvious from the root name;
- `WORK_REPORT.md`, `REPORT.md`, `TODO.md`, `KNOWN_ISSUES.md`, `CHANGELOG.md`, `GENESIS_3_1_EVALUATION_2026-12-21.md`, `GENESIS_CONSTITUTION.md` and `GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md` are all at root, with no single root-level navigation contract explaining their precedence and status.

The `docs/` directory already has meaningful domain folders (`architecture`, `assurance`, `decisions`, `engineering`, `governance`, `migration`, `principles`, `provenance`, `security`) and `GENESIS_LOOP.md`, but no `docs/README.md` or equivalent landing index was found. The correct action is to add navigation and classify existing files first, not to move everything into a generic structure.

**Required remediation:** create a root repository map and a `docs/README.md` index that labels each document as canonical/current, supporting, historical, generated, operational, draft or superseded. Identify the source of truth, owner, update trigger and validation method for each. For large `REPO.txt`, determine whether it is generated evidence, a required source artifact or obsolete snapshot; add generator, timestamp, source commit, schema and regeneration check if it is retained as generated output.

### 15.4 GH-16 — CODEOWNERS is syntactically present but ownership is not domain-specific

The effective file is `.github/CODEOWNERS`, because GitHub searches `.github/` before root and uses the first match. It currently assigns `* @rtynbirf` and `/.github/ @rtynbirf`. The root `CODEOWNERS` contains only `* @rtynbirf` and is ignored by GitHub while the higher-precedence file exists.

This is not two conflicting active policies. The effective file provides blanket ownership by one account, but it does not route specialist review by domain (runtime, media, security, production, governance, workflows). The current ruleset also does not require code-owner approval.

**Required remediation:** keep exactly one effective file at `.github/CODEOWNERS`; protect that file explicitly; verify every owner has write access; use teams or named maintainers only when they are real and accountable. Introduce domain ownership only after the project has confirmed maintainers. Add required owner review selectively for high-risk areas after the main PR-review rule is established. Remove the ignored root duplicate only in a dedicated PR after checking references.

### 15.5 Updated GitHub repository order score

The local hygiene rubric remains **6/15 = 40%**. The new findings GH-13 to GH-16 refine the gap analysis but do not change the denominator or earn points because no repository controls/files were implemented in this audit pass.

The score must not be interpreted as a GitHub compliance certification. GitHub does not provide a universal mandatory file checklist that maps to this score. It is a local, transparent measure of the selected public-facing controls.

### 15.6 Additional feature proposals

- **Repository Map Generator:** derive a current root/domain map from the Git tree, classify paths, and detect unindexed top-level files.
- **Documentation Status Registry:** machine-readable records with `path`, `status`, `owner`, `source_of_truth`, `supersedes`, `last_verified`, `validation_command`.
- **README Passport Generator:** replace manually typed file/folder/commit counters with data generated from the audited commit; fail when stale.
- **Ruleset Contract Test:** fetch active rulesets and compare actual settings to an explicit repository governance contract; flag missing PR/review rules and required contexts that have no always-emitted workflow.
- **CODEOWNERS Validator:** verify syntax, path coverage, owner permissions and self-protection of governance files.
- **Root Sprawl Detector:** warn when new unclassified files appear at repository root; allow documented exceptions.
- **Artifact Lifecycle Registry:** classify generated reports, snapshots, binary media and operational journals with provenance, retention and regeneration policy.
- **GitHub Community Health Check:** verify README, contributing guidelines, license, security policy, issue/PR templates and support path from actual repository state.

### 15.7 External GitHub orientation used for this update

GitHub's repository guidance recommends a discoverable README and repository security features; GitHub also documents PR templates, CODEOWNERS and rulesets as tools for consistent review and branch governance. GitHub's CODEOWNERS precedence is `.github/CODEOWNERS`, then root, then `docs/CODEOWNERS`; the first existing file wins. GitHub's Actions security guidance recommends least privilege, careful treatment of untrusted code, and full-SHA action pinning or workflow dependency lockfiles.

These are GitHub platform practices and security controls. They do not determine GENESIS's creative ontology, production stages or artistic decisions.

### 15.8 Scope and non-actions

- No source code or production assets were moved.
- No workflow or ruleset settings were changed.
- No repository security settings were changed.
- `main` was not modified.
- All new changes in this audit remain confined to `docs/REPOSITORY_AUDIT_2026-12-24.md` on the existing audit branch.


---

## 16. Evidence update 0.7 — GitHub repository organization, community standards and workflow consistency (2026-12-24)

This update answers the repository-order request against the live `main` tree and the active ruleset. It distinguishes (a) GitHub platform requirements/behavior, (b) GitHub-recommended community and security practices, and (c) repository-specific policy decisions. A missing recommended file is not automatically a merge-blocking GitHub violation.

### 16.1 GH-17 — required status-check design is inconsistent with path-filtered workflow triggers

The active ruleset `main-stream0-gate` (ID `30273547`) requires the contexts `agent-pr-gate`, `selftest` and `integrity-contracts`, with strict status checks. The current `.github/workflows/integrity-contracts.yml` defines a `pull_request` trigger with a restrictive `paths:` list. A fresh scan of all 15 workflow files found that 11 use path filters on pull requests.

**Failure mode:** a PR that changes files outside the integrity workflow's path list may not start that workflow, while the ruleset still expects its status context. GitHub documents that a required check skipped because of workflow-level path/branch filtering can remain Pending and block merge. The workflow currently has no always-running wrapper job that emits a deterministic success/no-op result when integrity-relevant files did not change.

**Priority: P0.** Required check liveness is part of branch governance, not optional CI polish.

**Remediation:**
1. Remove workflow-level path filtering from any workflow that emits a required context; let an always-running job decide whether relevant tests need to run.
2. Alternatively create an always-triggered wrapper workflow with one stable required job. The job must explicitly report a successful no-op when its scope is unaffected, and run the real validation when relevant files change.
3. Keep optional, non-required workflows path-filtered if useful.
4. Test at least three PR classes: relevant source change, unrelated documentation-only change, and workflow/configuration change.
5. Verify the exact required context names in the ruleset match the emitted job/check names after the change. Never mark a skipped/missing required context as PASS.

### 16.2 GH-18 — workflow execution controls are inconsistently specified

All 15 workflow files were fetched and scanned. The observed configuration counts are:

| Control | Observed | Coverage |
|---|---:|---:|
| Workflows with `timeout-minutes` | 3/15 | 20.0% |
| Workflows with top-level `concurrency` | 5/15 | 33.3% |
| Workflows with workflow_dispatch | 14/15 | 93.3% |
| Workflows declaring `contents: write` | 2/15 | 13.3% |
| `uses:` references pinned to full 40-character SHAs | 33/33 | 100% |

These are configuration-presence counts, not a proof that every job has an appropriate timeout or that concurrency groups are correct. In particular, a top-level concurrency declaration may not protect every shared resource or external side effect.

**Remediation:**
- Add explicit, evidence-based job timeouts to all jobs, with longer budgets only for measured media/production tasks.
- Add concurrency groups to workflows that mutate shared state, publish artifacts, or append journals. Define whether a newer run cancels an older run; do not cancel a writer halfway through a non-transactional update.
- For read-only validation workflows, use concurrency only where it reduces waste without hiding useful evidence.
- Keep the 40-character SHA pinning practice. The 33/33 result verifies pin format only; it does not independently verify every SHA's canonical upstream origin or transitive dependency closure. Evaluate GitHub workflow dependency lockfiles where supported.

### 16.3 GH-19 — Dependabot coverage is narrow and major updates are excluded

The current `.github/dependabot.yml` contains one update entry: `github-actions`, directory `/`, weekly schedule. It explicitly ignores major-version updates for:
- `actions/checkout`;
- `actions/upload-artifact`;
- `actions/setup-python`.

No `pip`, `npm`, `docker` or other ecosystem entry is present in this configuration. The repository has Python code and at least one separately inspected Git-pinned Python dependency declaration; the present Dependabot file does not create a Python package update stream for it.

The comments explain that major bumps were excluded due to a reported SHA-256 compatibility issue with a checkout major release and assert that current pins were verified by green runs. This comment is rationale, not a permanent compatibility test or a substitute for periodic review.

**Impact:** this does not prove a vulnerable dependency exists. It means major action upgrades and Python dependency updates are not covered by the current Dependabot update schedule.

**Remediation:**
1. Keep major updates excluded only while a documented compatibility blocker exists; add owner, date, exact failing evidence and a re-evaluation trigger.
2. Add a Python ecosystem entry for the actual dependency manifests/lockfiles that are authoritative. Do not invent a root requirements file just to satisfy Dependabot.
3. Decide whether Git dependencies should be replaced by published/versioned packages or monitored through a documented update process.
4. Enable and separately verify Dependabot security alerts and security updates in repository settings; a version-update YAML file does not prove either setting is enabled.
5. Test each proposed action update on a branch before accepting it; do not auto-merge major updates without validation.

### 16.4 GH-20 — two workflows have elevated write permissions and need explicit write-boundary contracts

The 15-workflow scan reconfirmed two workflow-level write declarations:
- `.github/workflows/pentad.yml`: `contents: write`; job is gated to `refs/heads/main` and writes the `dm/` journal.
- `.github/workflows/source-account-audit.yml`: `contents: write`, plus `actions: read`, `issues: read`, `pull-requests: read`, `security-events: read`; it performs source-account discovery and publishes generated output back to the triggering branch. Manual dispatch is enabled.

These are not confirmed vulnerabilities. They are privileged automation paths that need a threat model and explicit publication policy.

**Remediation:**
- Split source discovery (read-only) from publication (write-enabled) into separate jobs with job-level permissions.
- Prefer uploading audit output as a workflow artifact or opening a dedicated publication PR rather than committing to an arbitrary triggering branch.
- Restrict publication to a dedicated branch and validate the event/ref before any write.
- For `pentad.yml`, document append-only semantics, idempotency key, concurrency/locking, retry behavior, recovery from partial writes and how the workflow interacts with required checks/ruleset enforcement.
- Set `persist-credentials: false` on checkout steps that do not need authenticated Git operations; use a narrowly scoped token only in the step that publishes.
- Keep `contents: read` as the default and grant write only to the smallest job/step that needs it.

### 16.5 GH-21 — repository entry structure does not yet meet a maintainable navigation contract

Current evidence:
- Root: 129 entries (116 files, 13 directories).
- Recursive tree: 1,274 entries (1,191 files, 83 directories), complete and not truncated.
- `docs/` already has domain folders for architecture, assurance, decisions, engineering, governance, migration, principles, provenance and security.
- No `docs/README.md` landing index was found.
- The root README begins with legacy GENESIS v0.5/FORGE/REVO branding and an old manually stated passport (343 files, 29 folders, 188 commits, updated 2026-12-16), while later sections describe GENESIS Engine Runtime/Core generations.
- `REPO.txt` at root is 860,816 bytes; its current canonical role, owner, generation method and freshness contract are not established by its filename.
- Root also mixes code, tests, current architecture, historical reports, operational journals, generated inventories and media.

This is a repository discoverability and lifecycle-governance problem. It is not evidence that GitHub imposes a particular directory tree. GitHub does not require all source files to be placed under `src/` or all documentation under one prescribed hierarchy.

**Target organization — proposed, not yet implemented:**

| Location | Intended content | Rule |
|---|---|---|
| `README.md` | Current project identity, purpose, status, quickstart and navigation | Short entry point; no stale passport |
| `LICENSE`, `CITATION.cff`, `SECURITY.md` | Legal, citation and vulnerability-reporting entry points | Keep at recognized root locations |
| `CONTRIBUTING.md` | Contribution, branch, PR, test and evidence rules | Add and link from README |
| `.github/` | Workflows, one CODEOWNERS, issue forms, PR template, Dependabot | GitHub-specific governance only |
| `docs/README.md` | Documentation index and status map | Link every canonical document |
| `docs/architecture/` | Current architecture and interfaces | Mark one canonical current target |
| `docs/decisions/` | Accepted/rejected decisions and rationale | Append decision records; no silent overwrite |
| `docs/assurance/` and `docs/provenance/` | Verification contracts, evidence and provenance | Link claims to artifacts and exact revisions |
| `docs/migration/` and history area | Legacy and superseded material | Preserve history; label status |
| Existing source directories | Runtime, workers, tests, registries and production assets | Do not move until dependency map and compatibility plan exist |
| Generated output area | Reproducible reports and inventories | Include generator, schema, source commit, timestamp and retention policy |

### 16.6 GH-22 — community standards are incomplete, but must not be misrepresented as hard GitHub merge requirements

GitHub's public-repository community profile uses recommended contribution and community files to communicate expectations. Current audit evidence shows:
- Present: `README.md`, `LICENSE`, `CITATION.cff`, `SECURITY.md`, `.github/dependabot.yml`, workflows and effective `.github/CODEOWNERS`.
- Missing in the inspected repository tree: `CONTRIBUTING.md`, `SUPPORT.md`, `CODE_OF_CONDUCT.md`, `.github/ISSUE_TEMPLATE/`, a PR template and `docs/README.md`.
- A Code of Conduct should be adopted only if the project is willing and able to enforce it; GitHub's own guidance explicitly recommends considering enforcement capacity before adoption.
- CONTRIBUTING improves discoverability and can live at root, `.github/` or `docs/`; root is recommended here for obvious access.
- SUPPORT is useful if a maintained support channel exists. Do not create a dead contact promise.
- Issue forms should be added for bug reports, feature proposals and evidence/production blockers, with fields that collect reproducible steps, expected/actual result, environment, logs/artifact references and severity.
- A PR template should require intent, scope, changed contracts, tests run, evidence links, risk/rollback, migration notes and explicit status of UNKNOWN/BLOCKED items.

**Important distinction:** these files are GitHub community-health recommendations and repository process choices, not universal technical prerequisites for GitHub to host or merge code. Required status checks and branch rules are the actual configured merge controls in this repository.

### 16.7 GitHub-alignment score and denominator discipline

The existing local repository-hygiene rubric remains **6/15 = 40.0%**. The new observations do not earn points because this audit pass inspected and documented issues but did not implement repository changes.

The workflow scan has separate measurable coverage:
- SHA pin format: 33/33 = 100.0%.
- Explicit timeout declarations: 3/15 = 20.0%.
- Concurrency declarations: 5/15 = 33.3%.
- Workflows with pull-request path filters: 11/15 = 73.3%.
- Elevated workflow-level `contents: write`: 2/15 = 13.3%.

Do not combine these denominators into a single global percentage. The 6/15 score is a local selected-controls rubric, not a GitHub certification and not a GENESIS production-readiness score.

### 16.8 Prioritized repository-order plan

**P0 — protect the ability to merge safely**
1. Make every required status context emit on every PR (or provide an always-running wrapper).
2. Add an explicit PR requirement and independent review to the main ruleset, if PR-only governance is confirmed as policy.
3. Test required-check names and behavior on relevant, unrelated and workflow-only PRs.
4. Fix the scanner fail-open exit code documented earlier; a partial/unknown scan must not exit successfully.

**P1 — reduce privileged automation and supply-chain risk**
5. Split read-only discovery from write/publish jobs; minimize token permissions.
6. Add measured timeouts and correct concurrency policies.
7. Keep action SHA pins and independently verify their canonical upstream origins; evaluate workflow dependency lockfiles.
8. Add/update Dependabot ecosystems for real manifests; review major-update exclusions periodically.
9. Verify repository security settings (Dependabot alerts, secret scanning, push protection, code scanning, private vulnerability reporting, Actions policy and default token permissions). If the API does not expose a setting, record UNKNOWN rather than infer it.

**P1 — make the repository understandable**
10. Rewrite README front matter and remove stale manually maintained statistics.
11. Add a clean-checkout quickstart and execute it in a clean environment.
12. Add `CONTRIBUTING.md`, a PR template and issue forms; add SUPPORT only with an active support route.
13. Decide whether a Code of Conduct is appropriate and enforceable before adopting one.
14. Add `docs/README.md` and a machine-readable document-status registry.
15. Confirm one canonical CODEOWNERS file and introduce domain owners only when accountable maintainers exist.

**P2 — orderly source-tree evolution**
16. Inventory every root-level file by type, purpose, owner, lifecycle, source-of-truth status, imports/references and generated/source classification.
17. Decide the role of `REPO.txt`; if generated, create a deterministic generator and stale-output test.
18. Move only bounded groups through reversible PRs with import shims/reference updates and rollback instructions.
19. Define binary/media artifact policies: source vs generated, license, provenance, LFS/external storage threshold, retention and reproducibility.

**P0/P1 for GENESIS outcome — production proof remains separate from repository hygiene**
20. Run one real production route from one Intent through Runtime/Media Workers to final video+audio master.
21. Attach Run Manifest, worker versions, artifact hashes, independent QA verdict, duration, audio/voice/music/SFX and continuity evidence.
22. Do not count synthetic fixtures, storyboard, animatic or structural ffprobe checks as a finished film.

### 16.9 External GitHub orientation

- Repository best practices and security features: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- PR templates, CODEOWNERS, protected branches and rulesets: https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- CONTRIBUTING file locations and discoverability: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors
- Code of Conduct adoption and enforcement considerations: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/adding-a-code-of-conduct-to-your-project
- Secure use of GitHub Actions, SHA pinning and workflow dependency lockfiles: https://docs.github.com/en/actions/reference/security/secure-use

These references describe GitHub platform behavior and recommended repository practices. They are not adopted as GENESIS's creative constitution.

### 16.10 Scope and non-actions

- This update changes only this audit report on the audit branch.
- No source code, production assets or directory paths were moved.
- No workflow, Dependabot, ruleset or repository security setting was changed.
- No GitHub issue/PR template, CONTRIBUTING or docs index was created in this audit-only update.
- `main` remains untouched.


## 17. Evidence update 0.8 — governance scope, repository role and organization (2026-12-24)

### 17.1 GH-23 — repository role is not registered in the account initiative map (HIGH / GOVERNANCE)

**Observed source evidence:**
- This repository's root `AGENTS.md` directs the operator to read account-wide `rtynbirf/rtynbirf/INITIATIVES.md`, compare the current repository with initiative orbits, and not intervene where no matching orbit exists; it also identifies this body's role as “Operator Genesis, lattice and fixed-point experiments”.
- The fetched `INITIATIVES.md` defines `INIT-GEN-001` as the GENESIS production initiative and names `rtynbirf/genesis-v05` as its primary orbit. It lists `rtynbirf/rtynbirf`, `rtynbirf/index`, `rtynbirf/polimat-hub` and `rtynbirf/H-PE11-PHOENIX` as related orbits with limited functions. `genesis-engine-project/genesis` is not named in that initiative's orbit list.
- The fetched role matrix contains row 86 for `genesis-v05` (“RUNTIME / research”, “Operator Genesis, lattice and fixed-point experiments”, “KEEP; experimental line with explicit scope”). No row for `genesis-engine-project/genesis` was found in the fetched 91-repository matrix.
- The account initiative describes a direct production mandate for GENESIS and identifies `genesis-v05` as its canonical production contour. This is relevant context, but does not prove that this separate repository is a mirror, successor, dependency or authorized production body.

**Interpretation:** repository identity and authority are inconsistent across local instructions, account initiative registry and role matrix. This is a governance/orbit-registration gap, not a demonstrated application-code defect. The repository name alone is not proof of equivalence to `genesis-v05`.

**Operational disposition:** the present audit continues on `genesis-engine-project/genesis` under the explicit task instruction to audit this repository. This task authorization is recorded as the scope for this audit only; it does not silently amend the account-wide initiative registry, role matrix or canonical production orbit.

**Required resolution:**
1. Establish whether this repository is an independent experimental body, a mirror, a successor, a fork, or a separately governed project. Record the relationship with evidence (repository metadata, fork/network status, source commit mapping, remotes or explicit decision record).
2. If it is an active account body, register its exact role and permitted scope in the canonical role matrix and link the relevant initiative/decision from `INITIATIVES.md`; do not create a competing local registry.
3. Reconcile `AGENTS.md` so its “do not intervene without orbit match” rule and the repository's actual authorized work model do not contradict each other.
4. Until that is done, classify cross-repository production dependencies as `UNKNOWN`; do not claim that this repository is the canonical GENESIS production engine.

### 17.2 GH-24 — root directory and documentation navigation need a controlled information architecture (MEDIUM)

Evidence carried forward from the tree inventory:
- Root: 129 entries (116 files, 13 directories).
- Recursive tree: 1,274 entries (1,191 files, 83 directories), with no truncation reported by GitHub.
- `docs/` already has domain folders for architecture, assurance, decisions, engineering, governance, migration, principles, provenance and security, but no `docs/README.md` landing page was found.
- The root README mixes legacy GENESIS v0.5/FORGE/REVO identity and stale manually maintained inventory figures with later GENESIS Engine Runtime/Core descriptions.
- `REPO.txt` is 860,816 bytes; its authoritative purpose, generator, schema, owner and freshness contract have not been established.
- Root mixes source code, tests, current architecture, historical reports, operational journals, generated inventories and media.

**Remediation — proposed target, not a mandate to move everything at once:**
1. Rewrite the first screen of `README.md`: current identity, one-sentence purpose, maturity/status, supported use, clean-checkout quickstart, tested commands, architecture map, contribution/security links, and explicit production acceptance status.
2. Add `docs/README.md` as the documentation map. Each canonical document should carry lifecycle (`CURRENT`, `EXPERIMENTAL`, `HISTORICAL`, `SUPERSEDED`), owner/role, last verified commit, and links to successors.
3. Add a machine-readable document registry only if it can be generated/validated and has one source of truth; do not create a second manual index that drifts.
4. Classify every root entry before relocation: source, test, config, canonical spec, decision, report, journal, generated output, binary/media asset, or historical artifact. Record inbound references/imports, owner, lifecycle, licensing and rollback.
5. Establish the role of `REPO.txt`. If generated, document the exact generator, input SHA, schema/version, deterministic command and stale-output test. If canonical source, identify its consumers and validation rules.
6. Move files only in small reversible PRs after dependency/reference mapping; preserve history, add compatibility shims where needed, and prove tests/links/packaging still work. Do not flatten or reorganize solely to imitate a conventional `src/` layout.

### 17.3 GH-25 — `.gitignore` does not express a complete generated/local-artifact lifecycle policy (LOW/MEDIUM)

Observed `.gitignore` content at the inspected revision:
```
__pycache__/
*_run.txt
```

This is not proof that generated files are currently being committed incorrectly. A tree scan and tracked/untracked/ignored-state inspection are still required before asserting actual leakage.

**Remediation:**
- Inventory real project outputs and local caches first: Python bytecode/cache, virtual environments, pytest/mypy/ruff caches, coverage, build/dist, temporary logs, local secrets/config, generated reports, media renders, model caches and runtime artifacts.
- Add only patterns for confirmed local/transient outputs. Do not blanket-ignore evidence bundles, run manifests, production outputs, lockfiles, fixtures or canonical registries.
- Separate policy by lifecycle: local-only (ignored), reproducible generated (tracked only if canonical and freshness-checked), large binary/media (LFS or artifact storage when justified), production deliverables (explicitly versioned and provenance-linked), secrets (never committed; secret scanning and push protection).
- Add a test or CI check that detects accidentally tracked local artifacts and validates required deliverables are not ignored.

### 17.4 GH-26 — no single discoverable path from repository entry to verified contribution and production acceptance (MEDIUM)

**Required navigation contract:**
`README → Quickstart → Architecture/Interfaces → Decisions → Contributing → Tests/CI → Runtime/Production Acceptance → Security/Support`.

Each link must resolve on the default branch. The quickstart must be executed from a clean checkout in a documented environment. The production acceptance page must distinguish unit/integration checks, simulated fixtures, runtime execution and accepted final media artifacts. A docs index without verified links and current status labels is not sufficient.

### 17.5 GH-27 — two hygiene scores use different denominators; keep them separate and make the distinction visible (REPORT QUALITY)

The report contains two deliberately different checklists:
- §3.1: **10/15 = 66.7%**, a broad minimal repository checklist. Its table includes basic files and repository capabilities such as `README`, `LICENSE`, `SECURITY`, `CODEOWNERS`, `.gitignore`, workflows, required checks, Dependabot, changelog and citation metadata.
- §12.7 and §16.7: **6/15 = 40.0%**, a narrower GitHub-facing hygiene rubric focused on current README accuracy, contribution/community files, single CODEOWNERS, issue/PR templates, Dependabot, workflows, main ruleset, required-check trigger coverage and docs landing index.

These numbers are not mathematically interchangeable and must not be presented as one score changing over time. The 10/15 checklist also counts README as present despite its PARTIAL/STALE quality; the 6/15 rubric scores current README accuracy as FAIL. This explains part of the difference and must remain explicit.

**Reporting correction for future updates:** publish the two values with their full rubric names and denominator; do not headline either as a universal “GitHub compliance” score. Prefer a status vector (`PASS/PARTIAL/FAIL/UNKNOWN`) alongside each checklist. If a single summary is needed, report the two scores separately and state that neither measures code quality, security feature enablement or production readiness. Do not change historic counts without a new, versioned rubric and a documented re-baseline.

### 17.6 Updated remediation sequence

**P0 — scope and truth of gates**
1. Resolve the repository's role/orbit in canonical account records; meanwhile preserve this audit-only scope and mark cross-repo dependencies UNKNOWN.
2. Ensure every required status context is emitted for every PR class, including unrelated paths and workflow-only changes; test exact SHA behavior.
3. Correct the fail-open scanner exit semantics already recorded in earlier findings; add regression tests for mixed PASS/PARTIAL/UNKNOWN/FAIL results.

**P1 — GitHub repository experience and governance**
4. Rewrite README and add `docs/README.md` with tested navigation and clean-checkout quickstart.
5. Add `CONTRIBUTING.md`, PR template and issue forms; add `SUPPORT.md` only if a real maintained support channel exists.
6. Decide whether a Code of Conduct can be enforced before adopting one.
7. Keep one effective `.github/CODEOWNERS`; define path-specific owners only where accountable write-enabled maintainers exist; separately decide whether code-owner approval is required.
8. Add document lifecycle metadata and generated-inventory freshness checks.
9. Define and test ignore/artifact lifecycle policies after inventorying actual files.

**P1 — workflow and security controls**
10. Narrow write permissions to the smallest job/step; split read-only discovery from publication.
11. Add measured timeouts and concurrency/locking where workflows mutate shared state.
12. Verify action SHAs against canonical upstream repositories; evaluate workflow dependency lockfiles for transitive action provenance.
13. Configure Dependabot for real dependency ecosystems and verify security alerts, secret scanning, push protection, code scanning, private vulnerability reporting and Actions policy through settings/API; record inaccessible settings as UNKNOWN.

**P2 — structural changes**
14. Build a root-file/domain inventory with source-of-truth, owner, lifecycle, references and generated/source classification.
15. Define `REPO.txt` and media/binary artifact policy.
16. Relocate only dependency-mapped groups through reversible PRs, preserving compatibility and provenance.

**Separate product outcome gate — not a repository-hygiene percentage**
17. Execute one genuine production route from one Intent through Runtime and real media workers to final video+audio master.
18. Attach Run Manifest, worker/provider versions, hashes, independent QA, duration, audio/voice/music/SFX, continuity and release evidence.
19. Keep the final film status `NOT ESTABLISHED` until the actual final master is independently verified.

### 17.7 Scope and non-actions

- This update changes only `docs/REPOSITORY_AUDIT_2026-12-24.md` on `audit/repository-assessment-2026-12-24`.
- No application source, workflow, production asset, branch protection, ruleset, secret, repository setting or directory path was changed.
- No account-wide initiative or role-matrix record was changed.
- `main` remains untouched.

### 17.8 External GitHub orientation

GitHub documentation supports the use of clear README/contribution/security guidance and repository security features; pull request templates, CODEOWNERS, protected branches and rulesets help standardize review and governance. GitHub Actions guidance recommends least-privilege token permissions and verifying full-length action SHAs against the canonical source repository. These are repository/platform practices, not a mandate to copy another studio's creative pipeline or GENESIS architecture:
- https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- https://docs.github.com/en/actions/reference/security/secure-use
- https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners



### 17.9 GH-28 — exact-HEAD audit PR checks are not yet green (P0 / LIVE EVIDENCE)

At the time of this update, the audit branch head is `75f5be1cf9b6b65b549e517c1295c50eafd0529b8cfebc9ab2c4dfe2e57b4059` and PR #54 remains open/Draft against main `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`.

The exact-commit check-runs API returned three contexts:
- `agent-pr-gate`: `completed / skipped`
- `selftest`: `queued`
- `genesis`: `in_progress`

The exact-commit workflow-run lookup returned one PR-event workflow entry, `А ПОЧЕМУ? — agent PR gate`, with `queued` state. The API surfaces are not fully synchronized at observation time; preserve the observed values and re-check after completion rather than infer a final result.

The repository ruleset's required contexts recorded earlier are `agent-pr-gate`, `selftest` and `integrity-contracts`. `integrity-contracts` is absent from the three check-runs returned for this exact SHA. Therefore the required-check set is not demonstrated green on this audit commit. This reinforces GH-17: required contexts must be guaranteed to publish on every relevant PR, including documentation-only changes.

**Disposition:** CI = `PENDING / NOT VERIFIED`; do not mark PR checks PASS, do not merge, and do not reuse results from earlier SHAs. Re-query check-runs and workflow runs for this exact SHA; if `integrity-contracts` remains absent after all workflows settle, inspect workflow triggers/path filters and fix the publication contract in a separate implementation PR.



## 18. Evidence update 0.9 — complete workflow control review and newly reproduced gate defects (2026-12-24)

### 18.1 Scope and method

Re-read all 15 workflow files from `main` and checked the current repository tree and active ruleset through GitHub API. The recursive tree still reports 1,274 entries and is not truncated; `.github/workflows/` contains exactly 15 workflow files. Workflow review covered triggers, path filters, job-level conditions, permissions, action references, timeout declarations, concurrency groups and write/publish behavior. This is static source inspection plus exact-SHA check-run inspection; it is not a full execution of every workflow or a complete security audit of transitive action code.

### 18.2 Updated workflow control inventory

| Control | Observed | Assessment |
|---|---:|---|
| Workflow files present | 15/15 | Inventory complete for current tree |
| Third-party `uses:` references pinned to 40-char SHA | 33/33 | PASS for immutable pin format only; canonical origin and transitive closure not yet verified |
| Workflows with any explicit timeout | 3/15 = 20.0% | LOW COVERAGE; only 2 have job-level timeout, 1 has a step-level timeout |
| Workflows with concurrency control | 5/15 = 33.3% | LOW COVERAGE; shared-state writer `pentad` has none |
| Workflows with `workflow_dispatch` | 14/15 = 93.3% | Capability presence only; dispatch authorization/ref scope must be assessed separately |
| Workflows with PR path filters | 11/15 = 73.3% | Requires push/PR path parity review |
| Workflows with workflow-level `contents: write` | 2/15 = 13.3% | Elevated write boundary in `pentad` and `source-account-audit` |
| Workflows with explicit `persist-credentials: false` | 1/15 observed | Most checkouts retain default credentials; reduce token persistence where later steps do not need GitHub write/authenticated Git |

Counts are a repository snapshot, not an industry benchmark. A percentage is not a security grade: the severity and placement of each control matter more than the raw count.

### 18.3 GH-29 — required `integrity-contracts` context is not emitted for unrelated PRs (P0 / CONFIRMED CONFIGURATION DEFECT)

The active ruleset `main-stream0-gate` requires exactly:
- `agent-pr-gate`
- `selftest`
- `integrity-contracts`

The workflow `.github/workflows/integrity-contracts.yml` defines `pull_request.paths` and `push.paths` for a narrow list of integrity-related files. There is no unconditional PR event path that publishes a result for changes outside that list.

The exact PR #54 head `36b00599fe977e287f5f54751e681366375c158a875395d3a1715db7de217ab3` produced these check runs:
- `genesis`: completed / success
- `selftest`: completed / success
- `agent-pr-gate`: completed / skipped
- `integrity-contracts`: absent

This exact-head observation proves that the required context is not present in the returned check-run set for this documentation-only PR. The workflow path filter is the source-level explanation. GitHub required checks can remain pending when their workflow is skipped by path/branch filtering; this is a merge-liveness defect, not evidence that the integrity tests failed.

**Remediation:** make the required context unconditional on every PR (run a small always-on wrapper that reports explicit PASS/SKIP-with-reason and invokes the expensive integrity suite conditionally), or stop requiring a path-filtered workflow as a global required context and replace it with an always-emitted aggregate gate. Test at least: docs-only PR, unrelated source PR, integrity-code PR, workflow-only PR, rename/delete PR and merge-queue event if merge queue is enabled. Required context names must be stable and exact.

### 18.4 GH-30 — `source-account-audit` is named read-only but has write authority and publishes to Git (HIGH / CONFIRMED POLICY MISMATCH)

Evidence in `.github/workflows/source-account-audit.yml`:
- Workflow name: `GENESIS read-only source-account audit`.
- Top-level permissions include `contents: write`, plus read permissions for Actions, issues, pull requests and security events.
- It runs on `workflow_dispatch` (without a branch restriction) and on a specific push branch.
- The “Preserve compressed source snapshot” step copies generated output into `docs/migration/source-audit/2026-12-22`, commits it and pushes to `$GITHUB_REF_NAME`.
- That publication step has `continue-on-error: true`, so a failed preservation/push step does not fail the job.
- The final artifact upload is a separate step.

This is not a read-only workflow end-to-end. Its discovery phase may be read-only, but the workflow as a whole mutates the triggering branch. The label can mislead operators about its actual authority. The workflow-level write permission is broader than needed for discovery.

**Remediation:**
1. Rename the discovery workflow to make the read-only phase explicit and keep it at `contents: read`.
2. Run discovery and artifact upload in a read-only job. Publish persistent snapshots in a separate dependent job with `contents: write` only at job/step scope, only on an explicit protected target branch, and only after validation.
3. Prefer artifact upload or a dedicated publication PR over direct push to the triggering branch.
4. Remove `continue-on-error: true` from required publication, or explicitly surface a separate `PUBLISH=FAILED` output and fail the publication gate. Do not let a green overall run imply the snapshot was preserved.
5. Constrain manual dispatch to an approved ref or require a reviewed publication path; verify the ref before writing.
6. Make snapshot path/version derive from run metadata or an explicit input, avoid overwriting a dated canonical snapshot without a freshness policy, and generate the embedded repository count rather than hardcoding it.

### 18.5 GH-31 — `pentad` can report success after failed journal push and has no concurrency lock (HIGH / CONFIRMED CODE PATH)

Evidence in `.github/workflows/pentad.yml`:
- Workflow-level `contents: write`.
- Triggers include push to `main`, a weekly schedule and manual dispatch.
- The job is restricted to `refs/heads/main`, but no concurrency group or job-level timeout is defined.
- It writes to the append-only `dm/` journal, commits and attempts push up to three times.
- `git pull --rebase origin "$GITHUB_REF_NAME" || true` suppresses rebase failure.
- On push failure, the loop executes `echo ... && sleep 3`; after the last failed attempt, the shell's final command can still exit 0. There is no explicit terminal `exit 1` after exhausted retries.

**Impact:** a failed append/push can be reported as a successful workflow; overlapping push/schedule/manual runs can race on the same journal and branch. This violates the intended append-only evidence reliability contract.

**Remediation:**
1. Add a concurrency group keyed to the canonical journal/branch, with `cancel-in-progress: false`.
2. Give the job a measured timeout.
3. Fail immediately or enter an explicit recoverable conflict path when `git pull --rebase` fails; do not suppress it.
4. Track a `pushed=false` flag; set true only after successful push; after retries, explicitly `exit 1` if false.
5. Add an idempotency key (event/run identity plus source SHA) and verify that retries cannot append duplicate journal events.
6. Test two simultaneous dispatches, push-vs-schedule collision, remote advancement, conflict, permission denial and exhausted retries. Assert that failed persistence never produces a green run.

### 18.6 GH-32 — push and pull-request path filters are inconsistent in two integration workflows (MEDIUM / CONFIRMED)

Two exact differences were found:
- `aaps-genesis-integration.yml`: push paths include `AAPS/integrations/commons-requirements.txt`; pull_request paths do not. A PR changing only the pinned COMMONS requirements file can avoid this integration workflow.
- `aaps-cycle-registry.yml`: push paths include `AAPS/architecture/cycle_artifact_coverage.v0.1.0.json`; pull_request paths do not. A PR changing only the coverage contract can avoid its validator.

**Remediation:** use one shared path list per workflow (or generate both event lists from the same manifest) and add a contract test comparing normalized push and PR path filters. Test additions, deletions and renames. The intended difference, if any, must be documented and tested rather than accidental.

### 18.7 GH-33 — production validation can be green while production gates remain incomplete (HIGH / SEMANTIC ACCEPTANCE RISK)

In `.github/workflows/apo-chemu-production-validation.yml`, the pipeline validator is run with custom shell handling:
- exit status 2 (invalid configuration) fails;
- a log with non-zero violations fails;
- exit status 1 is explicitly described as expected work-in-progress when one or more production gates are not PASS, then the step continues successfully.

This may be valid as a configuration/evidence-integrity check, but the workflow name “production validation” and a green check can be mistaken for production acceptance. The workflow deliberately does not require release completion.

**Remediation:** split the concepts into separate check contexts:
- `production-config-integrity`: validates schema, evidence references, invariants and absence of configuration violations; can pass while production is in progress.
- `production-release-acceptance`: fail-closed; requires all applicable G0–G7 evidence, human sign-off where required, actual final video+audio master, duration/codec/audio/voice/music/SFX/continuity QC, hashes and release record.
Never let the first context stand in for the second. Publish a machine-readable `NOT_READY / READY / ACCEPTED` result with explicit reason codes.

### 18.8 GH-34 — media CI tests do not prove a real production release (PRODUCT EVIDENCE GAP)

`genesis-v05-watch.yml` includes ffmpeg/ffprobe installation and tests described as sandbox media verification, real-media one-run tests, runtime adapter tests and intent-to-artifact tests. These are valuable automated checks, but the inspected workflow uploads `*_run.json` evidence and does not itself establish that a real episode final master was created, independently reviewed and accepted as a production deliverable.

**Remediation:** maintain two distinct evidence classes:
- `CI_TEST_ARTIFACT`: synthetic/sandbox fixtures, test media and test manifests.
- `PRODUCTION_MASTER`: real production master, source assets/rights, Run Manifest, worker/provider versions, hashes, measured duration, audio/voice/music/SFX QC, continuity review, independent witness and release sign-off.
A CI green badge cannot promote a sandbox fixture into a production master.

### 18.9 GH-35 — timeout and concurrency coverage is insufficient for the workflows' actual work profiles (MEDIUM)

Only 3 of 15 workflows define any timeout; only 2 of 15 set a job-level timeout. Only 5 of 15 define concurrency. The most important gap is not uniform absence:
- `pentad` mutates a shared append-only journal and has neither concurrency nor timeout.
- `genesis-v05-watch` runs a long sequence of tests, dependency installation and media-tool setup; the inspected file has a 5-minute timeout only on the media-install step, not a job-level deadline.
- `source-account-audit` has a 30-minute job timeout and concurrency, but its write/publish semantics are covered by GH-30.
- `full-cycle-1585-validation.yml` has a 10-minute timeout and concurrency.

**Remediation:** define timeouts from measured p95 runtime plus bounded margin for every job; define concurrency by shared mutable resource, not mechanically on every workflow. Read-only independent test jobs may safely run in parallel. Journal writers, release publishers and artifact registries require serialization or explicit fencing. Avoid canceling an in-progress writer unless its transaction is safely resumable.

### 18.10 GH-36 — pinned action references are not yet proven to originate from their declared upstream repositories (MEDIUM / UNKNOWN)

The inventory confirms 33/33 action references use 40-character SHAs. This proves immutable reference syntax, not that every SHA belongs to the expected upstream repository or that nested/transitive actions are pinned. GitHub's current secure-use guidance recommends verifying that a SHA comes from the action's own repository and describes workflow dependency lockfiles as the stronger control for transitive action provenance.

**Remediation:** create a machine-checked action inventory (declared owner/repo, SHA, resolved commit, canonical repository identity, release/tag relation, nested uses); verify each SHA against the canonical source repository; add a workflow dependency lockfile where supported; automate updates through reviewed PRs. Until checked, provenance = `UNKNOWN`, not PASS.

### 18.11 Corrected exact-HEAD status for PR #54

The exact SHA `36b00599fe977e287f5f54751e681366375c158a875395d3a1715db7de217ab3` ultimately settled with:
- `genesis`: SUCCESS
- `selftest`: SUCCESS
- `agent-pr-gate`: SKIPPED
- `integrity-contracts`: no check run returned

The workflow run `А ПОЧЕМУ? — agent PR gate` completed SUCCESS because its `selftest` job passed; its separate `agent-pr-gate` job was skipped by the explicit branch-prefix condition (only `agent/*` or `review/*`). Thus a successful workflow conclusion does not mean the branch-specific agent PR gate executed. This is expected for the audit branch but must be visible in the required-check semantics. GH-28's statement that CI was pending is superseded by this settled exact-SHA observation; the corrected status is **PARTIAL / NOT ALL REQUIRED CONTEXTS DEMONSTRATED**.

### 18.12 Revised priority

**P0**
1. Repair unconditional publication of the required `integrity-contracts` check context.
2. Fix `pentad` false-success retry behavior and serialize journal writes.
3. Separate source-account discovery (read-only) from snapshot publication (write-enabled).
4. Add exact-SHA check contract tests covering docs-only, unrelated, workflow-only and integrity-related PRs.

**P1**
5. Make push/PR path filters symmetric for AAPS integration workflows.
6. Split production configuration validation from actual release acceptance.
7. Add timeouts/concurrency according to measured runtime and shared-state risk.
8. Verify canonical provenance and transitive dependencies for all pinned Actions.

**P2**
9. Add CI test-artifact versus production-master evidence types and a real final-master acceptance record.
10. Publish a workflow inventory generated from parsed workflow files and validate policy drift on every PR.

### 18.13 Scope and non-actions

This update changes only the audit report on `audit/repository-assessment-2026-12-24`. It does not modify workflow source, application code, repository rulesets, permissions, secrets, production artifacts or `main`. Findings are recorded for review; remediation must be implemented in separate, narrowly scoped PRs with exact-SHA checks and evidence.


---

## 19. Evidence update 1.0 — GitHub repository hygiene, tracked inventory and production-state reconciliation (2026-12-24)

This update extends the audit with a fresh recursive-tree inventory, selected production source records, repository-root and GitHub-community checks, and a reconciliation of conflicting historical production statements. It does not change application code or production assets.

### 19.1 Snapshot and measurable repository inventory

Snapshot source: Git tree for `main`, tree SHA `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`. Recursive response was not truncated.

- 1,274 tree entries: 1,191 files + 83 directories.
- File extensions: 487 Markdown, 283 Python, 240 JSON, 16 YAML, 10 TXT, 29 PNG, 88 WAV, 10 MP4, 6 JPG, 5 CSV, 3 JSONL, 2 SRT, 2 GZ, 3 SVG, 1 CFF, plus 4 extensionless files and the .gitignore entry.
- 141 files match the filename pattern `test_*.py`. This is a filename inventory only; it is not a test execution count, coverage percentage, or proof that all production paths are exercised.
- 133 tracked media files across WAV/MP4/PNG/JPG occupy 308,968,938 bytes (~294.7 MiB) according to Git tree sizes.
- 15 tracked files exceed 10,000,000 bytes. Largest observed: EP002 animatic scratch MP4 39,554,604 bytes; EP002 release master MP4 38,673,813 bytes; EP002 vertical full MP4 28,100,807 bytes. No file above 100 MB was found in the returned tree.
- Root `REPO.txt` is 860,816 bytes. Its canonical role, source generator, update policy, and whether it is authoritative or a generated snapshot remain unspecified in the inspected root metadata.

These facts do not justify deleting media or applying blanket ignore rules. Existing audio/video files include release masters, stems, animatic materials and demos. They must first be classified by lifecycle and authority.

### 19.2 GH-37 — tracked media and generated artifacts lack a demonstrated lifecycle/storage policy (HIGH)

The repository tracks 133 WAV/MP4/PNG/JPG files (~294.7 MiB) and 15 files above 10 MB. The inventory includes both production deliverables and intermediate/test-like materials. The current `.gitignore` is only 23 bytes and contains:
```
__pycache__/
*_run.txt
```

This is not enough to determine whether generated files are intentionally tracked, accidentally committed, or stored in the right place. It also does not prove that ignored build/cache files are leaking.

**Required remediation:**
1. Build a media/artifact registry with fields: path, episode/run, artifact class (source / working / cache / fixture / candidate / accepted master / release derivative), owner, source inputs, generator/version, rights/license, checksum, retention, storage backend, and authoritative status.
2. Keep small text/source/spec/test fixtures in Git. Evaluate Git LFS for large binary assets that must remain versioned; evaluate external object storage for generated intermediates and immutable release bundles. Do not migrate existing media until dependency references, history, CI download behavior, backup and rollback are tested.
3. Add narrowly scoped ignore patterns only after comparing tracked files, untracked files, generated outputs and required evidence. Never ignore Run Manifests, QA reports, release manifests or source assets merely because they are generated.
4. Define retention and cleanup as an explicit, reviewable operation. No automatic deletion based only on extension, size or directory name.
5. Make CI verify that each release manifest resolves to the exact bytes stored and that referenced artifacts remain retrievable.

### 19.3 GH-38 — dependency declaration and reproducible environment are incomplete at repository root (HIGH / UNKNOWN)

The root tree has no `pyproject.toml`, root `requirements.txt`, `Pipfile`, `poetry.lock`, `uv.lock`, `package.json`, or Dockerfile detected by the inspected filename inventory. The only requirements-like file found is `AAPS/integrations/commons-requirements.txt`, containing a Git dependency pinned to commit `7e2020a686d4e167aefd5b1be296558574d8091d`.

This does not prove that the entire Python codebase is standard-library-only. The absence of a central manifest means a clean environment cannot be assumed reproducible from the root repository instructions alone.

**Required remediation:**
1. Inventory imports and runtime entry points by deployable component (core, media workers, AAPS adapters, validators, CI tools); distinguish stdlib, first-party, optional and third-party dependencies.
2. Establish one authoritative packaging/environment definition per independently runnable component; avoid inventing a monolithic dependency set if components have different runtime needs.
3. Pin supported Python versions and tested ffmpeg/ffprobe capabilities; define optional media extras separately from core-only tests.
4. Add a lock or fully pinned constraints with hashes where appropriate; document the supported installation path and clean-room test.
5. Add CI that creates a clean environment from the declared manifests and runs the component's required test suite.
6. Add dependency review / vulnerability monitoring for declared ecosystems. Until the complete dependency graph and alerts are inspected, vulnerability posture remains UNKNOWN.

### 19.4 GH-39 — repository navigation and GitHub community standards are incomplete (HIGH)

The inspected root contains `README.md`, `LICENSE`, `CITATION.cff`, `SECURITY.md`, and `.github/CODEOWNERS`. The following expected collaboration/navigation artifacts were not found in the recursive tree:
- `CONTRIBUTING.md`
- `CODE_OF_CONDUCT.md`
- `SUPPORT.md`
- `.github/ISSUE_TEMPLATE/`
- `.github/PULL_REQUEST_TEMPLATE.md`
- `docs/README.md` (documentation landing/index)

The README is 25,930 bytes and includes multiple generations of product identity and technical descriptions. It has useful architecture detail, but a first-time contributor still needs a short current entry route: what the repository is, what is currently runnable, how to install, how to run tests, what is paused, what is a sandbox demonstration, and how to contribute safely.

**Required remediation:**
1. Rewrite the README opening as a concise current project contract: purpose, current state, non-goals, supported entry point, quickstart, test command, production-vs-sandbox distinction, and links to canonical docs.
2. Create a docs landing page with a stable route: README → Quickstart → Architecture / Contracts → Decisions / Provenance → Development & Tests → Runtime / Production Acceptance → Security / Support.
3. Add CONTRIBUTING with environment setup, dependency installation, test selection, style/lint rules, evidence expectations, PR scope, branch conventions and review flow.
4. Add a Code of Conduct with a real reporting/contact route and moderation process; add SUPPORT with supported scope and response expectations.
5. Add issue forms/templates for bug reports, feature proposals, security-safe reporting guidance and evidence gaps; add a PR template requiring intent, scope, risks, tests, artifact impact, rollback and evidence.
6. Add a changelog/release policy linking releases to tags, manifests, checksums and accepted artifacts. Do not present draft or sandbox runs as releases.

GitHub's repository guidance explicitly recommends README and repository security features, and identifies contribution guidelines, code of conduct and license as collaboration expectations. Its PR standardization guidance describes templates, code owners, protected branches and rulesets as mechanisms to make review consistent. See references in the audit bibliography: GitHub Docs “Best practices for repositories”, “Managing and standardizing pull requests”, and “Contributing to open source”.

### 19.5 GH-40 — duplicate CODEOWNERS and broad single-owner routing weaken review structure (MEDIUM)

Both root `CODEOWNERS` and `.github/CODEOWNERS` exist. GitHub precedence makes `.github/CODEOWNERS` the effective file; it currently assigns all files and `/.github/` to `@rtynbirf`. The root duplicate is ignored by GitHub's lookup order and creates maintenance ambiguity.

**Required remediation:**
1. Keep one canonical `.github/CODEOWNERS`; remove the redundant root copy only in a dedicated cleanup PR after checking branch-specific copies and references.
2. Define ownership by sensitive domain (workflows/security, runtime/core, media pipeline, production assets, contracts/schemas, docs) only where actual qualified reviewers with write access exist.
3. Protect the CODEOWNERS file itself.
4. If owner approval is part of the desired control, configure the branch ruleset to require code-owner review; a CODEOWNERS file alone does not enforce approval.
5. Do not invent teams or reviewers that do not exist or lack write access. Until reviewer permissions and the effective ruleset are confirmed, domain review coverage is UNKNOWN.

### 19.6 GH-41 — SECURITY.md promises are not matched by verified repository settings (HIGH / UNKNOWN)

The current `SECURITY.md` directs reporters to Private Vulnerability Reporting and states a 24-hour acknowledgement target. It also refers to legacy genesis-v05-specific witness and ledger paths. The available repository API checks did not establish that Private Vulnerability Reporting, secret scanning, push protection, Dependabot alerts, or code scanning are enabled. The file's statement that artifacts are JSON-only and contain no secrets is not an adequate substitute for scanning and access controls.

**Required remediation:**
1. Verify and record the actual status of Dependabot alerts, secret scanning, push protection, code scanning, dependency graph, private vulnerability reporting and Actions permissions in repository settings.
2. If a capability is unavailable on the current plan or not enabled, state that accurately and provide a safe alternative contact path.
3. Update SECURITY.md with supported branches/versions, exact reporting path, response commitment owner/timezone, disclosure policy, secret revocation procedure, evidence preservation, escalation and remediation/release process.
4. Remove or clearly label legacy component-specific procedures that no longer describe the supported repository.
5. Add secret scanning and dependency scanning checks where available; ensure test logs and uploaded artifacts are also covered by secret-handling policy.
6. Do not claim a 24-hour SLA or enabled private channel until both have been verified operationally.

### 19.7 GH-42 — dependency and Python environment inventory remains incomplete (MEDIUM / UNKNOWN)

The root codebase contains 283 Python files and 141 `test_*.py` files, but no root dependency manifest or environment lock was found. A filename count does not establish test quality, runtime import closure, or production readiness.

**Required remediation:** build an import-to-component matrix, map every runnable entry point to its environment, run clean-environment import smoke tests, identify optional integrations, and maintain a supported Python/ffmpeg/ffprobe compatibility matrix. Generate SBOMs for releaseable components and attach them to release evidence. No global dependency-security percentage is assigned until the graph and alert state are available.

### 19.8 GH-43 — production status records require explicit precedence and machine consistency (HIGH)

The production roadmap contains historical entries describing EP001/EP002 releases and older percentages, while its latest v1.9 section (2026-12-21) says:
- EP001: G0–G7 PASS (8/8);
- EP002: G0–G7 PASS (8/8);
- EP003: G0–G3 PASS, G4–G7 NOT_STARTED (4/8);
- EP004: all gates NOT_STARTED (0/8);
- total 20/32 PASS = 62.50% gate coverage;
- project status PAUSED;
- all four episodes have `production_status: BLOCKED` and `release_authorization: SUSPENDED`;
- the two earlier releases remain historical records and do not authorize resuming production.

The roadmap itself states that 20/32 is gate coverage, not a finished-film percentage. Earlier v1.3 conceptual readiness (~60%) and v1.5 statements must not be used as current product-completion measures.

**Required remediation:**
1. Make `PRODUCTION_PIPELINE.json` the sole machine-readable current status source; generate the roadmap status table and summary metrics from it.
2. Mark all historical status tables and release events with explicit as-of timestamps and superseded/current labels.
3. Add a validator that rejects contradictions between global pause, per-episode production status, release authorization and gate statuses.
4. Separate `gate_coverage`, `artifact_completion`, `production_acceptance`, `release_authorization` and `publication_status`; never collapse them into one percent.
5. Require a signed/authorized resume event with exact scope and provenance before any production workflow can execute. A historical G7 PASS is not a current authorization.
6. Add a regression test that confirms a PAUSED/SUSPENDED project cannot start production or publish, even if historical gate evidence is PASS.

### 19.9 GH-44 — sandbox media proof, production episode evidence and release acceptance must remain separate (HIGH)

The inspected `test_one_run_real_media_v07.py` creates synthetic color-source imagery and a synthetic H.264/AAC clip with ffmpeg, then checks the generated file with ffprobe and verifies manifest/hash linkage. This is a valuable end-to-end technical test, but its own docstring explicitly says the files are synthetic test media and do not touch paused production materials.

The inspected `test_genesis_core_media_v09.py` also asserts that sandbox execution returns a HOLD release decision and that production mode is blocked by the active pause. This is correct fail-closed behavior, not a production release.

**Required remediation / feature proposals:**
- Keep separate typed records for `CI_TEST_ARTIFACT`, `SANDBOX_MASTER`, `PRODUCTION_CANDIDATE`, `PRODUCTION_MASTER`, and `RELEASE_PACKAGE`.
- Make artifact promotion explicit and gated; never promote based only on file extension, successful ffprobe, or CI green.
- Add a production acceptance bundle with source/rights provenance, screenplay and creative approvals, character continuity, scene coverage, voice/ADR inventory, music/SFX, final mix, duration, frame rate/resolution/codecs, loudness, subtitle QC, visual review, independent QA, master hash and human sign-offs.
- Add an immutable run manifest linking Intent, process ontology, DAG, worker/provider versions, input hashes, outputs, QA evidence and release decision.
- Preserve the existing production pause: test and sandbox work may continue only within authorized non-production scope; no render/record/edit/release/publication of paused production material.

### 19.10 Current PR #54 check observation

PR #54 remains OPEN and DRAFT, with 11 commits and one changed file. At the inspected head `0af0bbf33e3615f39f26e4880e924de4dce8b238cf964cce45c1c5cf55f3c9`, the workflow-runs query returned one completed run, `А ПОЧЕМУ? — agent PR gate`, conclusion SUCCESS. It does not establish that all required check contexts ran; the earlier exact-head evidence in §18.11 remains applicable until the required contexts are independently observed. A green result for this single workflow is not a blanket PR pass.

### 19.11 Updated GitHub hygiene scorecard (explicit scope)

This is a presence/structure checklist, not a GitHub certification or product-completion score. A positive item means the artifact exists, not that it is high quality or configured correctly.

| Check | Result | Status |
|---|---:|---|
| README exists | 1/1 | PARTIAL (stale/mixed first-screen narrative) |
| LICENSE exists | 1/1 | PASS (presence only; legal compatibility not audited) |
| CITATION.cff exists | 1/1 | PASS (presence only) |
| SECURITY.md exists | 1/1 | PARTIAL (legacy references/settings unverified) |
| CONTRIBUTING.md | 0/1 | FAIL |
| CODE_OF_CONDUCT.md | 0/1 | FAIL |
| SUPPORT.md | 0/1 | FAIL |
| Issue templates | 0/1 | FAIL |
| PR template | 0/1 | FAIL |
| Single unambiguous CODEOWNERS | 0/1 | FAIL (two files; one effective) |
| Docs landing index | 0/1 | FAIL |
| Dependabot config exists | 1/1 | PARTIAL (Actions only; alert state unknown) |
| Main ruleset exists | 1/1 | PARTIAL (required-check semantics gap already GH-29) |
| Workflow inventory | 15/15 | PASS (inspection coverage only; GH-29–GH-36 defects remain) |
| Root dependency manifest/lock | 0/1 | FAIL / UNKNOWN (component-local dependency file exists) |

Presence score: **7/15 = 46.7%** when partial items count as present (README, LICENSE, CITATION, SECURITY, Dependabot config, main ruleset, workflow inventory). This is a structural presence score only; partial-quality items are not treated as fully compliant. This checklist differs from earlier 10/15 and 6/15 rubrics (§3.1, §12.7, §16.7, GH-27); do not merge them. The 15/15 workflow figure measures file-inspection coverage, not workflow correctness.

### 19.12 Prioritized repository remediation plan

**P0 — protect truth, release state and required checks**
1. Required `integrity-contracts` context must be emitted for every relevant PR; prove with exact-SHA tests for docs-only, unrelated, workflow-only, integrity-code, rename/delete and merge-queue cases where enabled.
2. Enforce global production pause and suspended authorization at the actual production entry point, not only in documentation.
3. Make the production pipeline summary generated from the machine-readable registry and reject contradictory state.
4. Fix previously recorded fail-open scanner behavior (PR #41): overall PASS must be required for exit 0; any PARTIAL/UNKNOWN/FAIL must remain non-zero while still writing the diagnostic report.
5. Repair `pentad` journal concurrency/retry false-success and split source-account read-only discovery from write-enabled publication (GH-30/GH-31).

**P1 — make the repository maintainable and reproducible**
6. Add README quickstart/navigation, docs index, CONTRIBUTING, CODE_OF_CONDUCT, SUPPORT, issue forms and PR template.
7. Establish component dependency manifests, lock/constraints and clean-environment CI.
8. Add artifact/media registry, LFS/external storage decision and narrowly scoped ignore rules.
9. Consolidate CODEOWNERS and require appropriate review for critical paths.
10. Verify SECURITY.md reporting channel and repository security settings; add secret/dependency scanning where available.
11. Separate configuration validation from production release acceptance (GH-33), and CI synthetic media from accepted production masters (GH-34).

**P2 — stronger long-term engineering capability**
12. Generate SBOMs and dependency/action provenance inventories; verify canonical upstream SHA identity and transitive action dependencies (GH-36).
13. Add artifact lifecycle/retention, immutable release bundles and restore drills.
14. Add machine-readable test coverage by capability and production path; report tests run, skipped, flaky and untested separately.
15. Generate docs/workflow/repository inventories from source rather than hand-maintained counts; detect stale snapshots and link rot.

### 19.13 Sources and scope

GitHub official guidance consulted:
- Best practices for repositories: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- Managing and standardizing pull requests: https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- About code owners: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners
- Quickstart for securing your repository: https://docs.github.com/en/code-security/getting-started/quickstart-for-securing-your-repository
- Dependency review: https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-review

External guidance is used as an orientation and verification checklist, not as a substitute for GENESIS's own design decisions.

This update modifies only `docs/REPOSITORY_AUDIT_2026-12-24.md` on the audit branch. It does not change `main`, application code, production files, media assets, workflows, repository settings, secrets, rulesets or production authorization.


---

## 20. Evidence update 1.1 — exact current PR #54 checks and README drift (2026-12-24)

### 20.1 Current repository snapshot

- Repository API reports default branch `main`, `pushed_at=2026-12-24T06:13:08Z`, and `open_issues_count=23`. GitHub's `open_issues_count` includes open pull requests; it must not be reported as 23 standalone Issues.
- Current `main` tree SHA remains `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`, with 1,274 entries. The audit PR has not changed `main`.
- PR #54 remains OPEN, DRAFT, base `main`, 13 commits, one changed file, latest head `f974fbefcdc1ca4979aad8f917f22d450d7266ef41e553d9e285505a413f1bb7`. The PR is mergeable according to its metadata, but remains draft and has no merge authorization.

### 20.2 GH-45 — PR #54 has a skipped gate; previous broad “CI success” wording is insufficient (HIGH)

Exact check-runs API for PR #54 HEAD `f974fbef...` returned three check runs:

| Check | Conclusion | Interpretation |
|---|---|---|
| `genesis` | SUCCESS | `genesis-v05-watch.yml` push workflow |
| `selftest` | SUCCESS | `apo-chemu-agent-pr-gate.yml` selftest job |
| `agent-pr-gate` | SKIPPED | conditional job did not run |

The `agent-pr-gate` job has this condition:
`github.event_name == 'pull_request' && (startsWith(github.head_ref, 'agent/') || startsWith(github.head_ref, 'review/'))`.
PR #54 branch is `audit/repository-assessment-2026-12-24`, so this job is skipped by design. This does not imply the audit PR should run the agent-specific policy checker; it does mean the check context must not be treated as a successful completed check if the branch ruleset requires it.

The `integrity-contracts.yml` workflow itself is path-filtered to integrity-specific source/tests/docs and is not expected to run for a documentation-only audit report. Therefore the exact check list alone does not prove whether the repository's required check configuration is correct. The effective branch ruleset and exact required contexts must be inspected and matched to workflow behavior.

**Correction to earlier report wording:** “the gate succeeded” is not an adequate description of PR #54. The selftest succeeded, the separate `genesis` workflow succeeded, and the conditional `agent-pr-gate` job was SKIPPED. No `integrity-contracts` check run is present for this docs-only change.

**Remediation:**
1. Decide whether agent policy gate is required for every PR or only `agent/*` and `review/*`. If only those branches, do not require its job as a universal required check; if universal, redesign the workflow so it emits a meaningful PASS/SKIP-with-neutral semantics or a separate always-run aggregate gate.
2. Required checks must correspond to stable job-level check names, not an ambiguous workflow label.
3. For path-filtered workflows, add an always-run aggregate gate that explicitly reports NOT_APPLICABLE only when no relevant files changed, and make the required check itself complete successfully under a documented policy.
4. Test docs-only, audit-branch, ordinary feature, agent, review, integrity-source, workflow-only and merge-queue PR cases against exact HEAD SHAs.
5. Read the actual main ruleset and required-check source-app restrictions before changing settings. Do not remove required checks merely to make PR #54 green.

### 20.3 GH-46 — README's embedded repository passport is materially stale (HIGH)

The current README still displays a generated passport with:
- 343 files;
- 29 folders;
- 188 commits;
- updated 2026-12-16;
- one release.

The current main tree inventory in this audit has 1,191 files and 83 directories (1,274 total tree entries), so the visible README passport is stale by a factor of about 3.47 for file count and 2.86 for directory count. The README's opening product identity also foregrounds GENESIS v0.5 and references older project lineage, while the repository contains later engine/runtime/production systems and an explicit production HOLD state in its current production documents.

This is not just cosmetic: it misleads visitors about the scope, current entry point and supported status.

**Remediation:**
1. Replace manually maintained counts with a deterministic generator driven by the exact Git tree SHA; include generation timestamp and source SHA.
2. Make the first screen explain current GENESIS Engine identity and status, distinguish sandbox capability from production authorization, and link to current architecture, quickstart and production-state manifest.
3. Move historical v0.5 narrative into a clearly marked history section or historical document; retain attribution and traceability rather than deleting it.
4. Add a CI freshness test that regenerates the passport and fails on a diff.
5. Do not generate “release count” from tags alone without a release policy defining what counts as an authorized product release.

### 20.4 Correction to current CI evidence

At the exact PR #54 head `f974fbef...`, GitHub Actions reported:
- `genesis-v05-watch` push run: SUCCESS;
- `А ПОЧЕМУ? — agent PR gate` pull_request run: workflow SUCCESS, but within it `selftest=SUCCESS` and `agent-pr-gate=SKIPPED`.

Thus “two workflows successful” must not be conflated with “all required checks passed.” The exact job-level conclusions above are authoritative for this snapshot. No evidence is supplied here that all other required checks were emitted or satisfied.

### 20.5 New next-step order

**P0**
1. Inspect current main ruleset and required-check names; reconcile with job-level checks from all path-filtered workflows.
2. Determine expected policy for the agent-only gate and prevent a skipped required job from silently blocking unrelated PR classes.
3. Fix README passport generation and stale first-screen identity.

**P1**
4. Add the repository collaboration files and docs index from GH-39.
5. Build dependency manifests and clean-environment tests from GH-38/GH-42.
6. Establish the media/artifact lifecycle registry from GH-37.
7. Verify repository security feature settings against the public-repository feature matrix; do not assume every Advanced Security feature has the same plan requirements.

**P2**
8. Add capability-level evidence coverage, SBOM, artifact attestations and release provenance where available.
9. Add end-to-end production acceptance only after the production pause is explicitly and validly lifted; until then, preserve fail-closed HOLD behavior.

This section is an evidence correction and extension only. It does not modify `main`, application code, workflow definitions, branch rulesets, security settings, secrets, production artifacts or production authorization.


---

## 21. Evidence correction — GitHub skipped-job semantics and exact ruleset (2026-12-24)

### 21.1 Active main ruleset confirmed

Direct read of repository ruleset `main-stream0-gate` (ID `30273547`) confirms active enforcement on `refs/heads/main`, with strict required status checks:
- `agent-pr-gate`
- `selftest`
- `integrity-contracts`

The ruleset also denies non-fast-forward updates and branch deletion. The separate branch-protection endpoint returned 403 (resource not accessible to this integration); the ruleset endpoint was readable. Therefore the exact active ruleset is confirmed, while other branch-protection settings outside this ruleset remain UNKNOWN.

### 21.2 Correction to §20.2 — skipped job is not automatically a failed required check

GitHub's official status-check documentation states that a skipped job reports `Success` and is treated as success for dependent checks. Therefore the earlier wording that a skipped `agent-pr-gate` must not be treated as a successful completed check was too strong and is corrected here.

At exact PR #54 HEAD `a1a6b18b69d6549744bc6a60829613a0639a19d75cbc959d05b85af0d2e09ffd`, observed check-runs are:
- `selftest`: SUCCESS
- `genesis`: SUCCESS
- `agent-pr-gate`: SKIPPED (the workflow condition limits this job to `agent/*` and `review/*` branches)
- `integrity-contracts`: no check-run observed

Interpretation:
1. `agent-pr-gate=SKIPPED` is a successful GitHub job conclusion, not a failing check. The policy question remains whether a globally required context whose substantive job only runs on two branch prefixes expresses the intended admission policy.
2. `integrity-contracts` is a separate unresolved required-check concern. Its workflow has path filters, and no check-run was observed for this documentation-only PR. GitHub documents that a workflow skipped by path filtering can leave its associated required check pending. Exact merge-blocking state must be read from the PR's merge/check UI or status API; absence from the check-runs list alone is not proof of a failure or success.
3. Do not “fix” this by weakening the ruleset. Prefer a stable always-on required aggregator that reports PASS or an explicit successful NOT_APPLICABLE after evaluating changed paths, while the expensive domain-specific test job runs conditionally. Test docs-only, feature, agent, review, integrity-source, workflow-only and merge-queue cases.

### 21.3 PR #53 exact-head checks

PR #53 (`fix/gh23-pr-path-filters`) remains OPEN and DRAFT at head `c6a1b4cc9e13db4990ec10b87ba7b4afd1e69a61b065fa113f0dfd6d5799c4e3`. Its exact-head check-runs include successful `selftest`, `genesis-read-only-contract`, and `validate-reconstruction` runs; `agent-pr-gate` is SKIPPED by its branch condition. The two workflow path-filter additions are present in the PR diff. The two relevant workflow checks have not yet been demonstrated as successful on the exact PR head in the returned check-run snapshot; keep the PR draft until exact-head evidence confirms both intended workflows ran.

### 21.4 Current topology and scope guard

The live open-PR collection currently contains 23 open PRs (not 21). The repository metadata's `open_issues_count=23` includes PRs and must not be described as 23 standalone issues. The main branch still points to `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`; the audit PR remains separate and has not changed main.

The production pipeline manifest remains version 1.9 (updated 2026-12-21) and declares project status PAUSED, an ACTIVE project-wide operational freeze, and release authorization SUSPENDED for the four listed episodes. The freeze explicitly permits read-only audit and work on the enforcement mechanism, but prohibits creative/production execution, media generation, recording, editing, QC as a production stage, packaging, release and publication until the specified user approval and resume decision are recorded. Gate coverage (20/32 = 62.5%) and historical released-episode records must not be presented as current production authorization or as a completed-production percentage.

### 21.5 Required follow-up

- Inspect the merge-box state and exact required contexts on PR #53 and #54; do not infer from workflow-level green alone.
- Build an always-on required-check aggregator for the three required contexts, with explicit domain applicability and merge-queue coverage.
- Retain the production freeze; continue read-only repository, workflow, runtime and artifact-provenance audits only.
- Treat every status as evidence with source SHA, observation time, scope and freshness; regenerate counts rather than copying stale snapshots.


---

## 21. Evidence update 1.2 — fresh repository tree and GitHub community/security baseline

Snapshot retrieved during this audit continuation (2026-12-24):

- Repository: `genesis-engine-project/genesis`
- Default branch: `main`
- Last push: `2026-12-24T06:17:46Z`
- Repository updated: `2026-12-22T23:26:01Z`
- Open issue counter reported by repository API: `23` (GitHub's repository counter can include open PRs; do not present this as a standalone issue count).
- Current main tree SHA: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`
- Current tree entries: `1274` (includes directories and files).
- Current PR #54: `open`, draft=`true`, head=`undefined`, commits=`15`, changed_files=`1`.

### GH-47 — Community-health baseline must be checked at exact expected paths (MEDIUM)

Current main tree check:
- Present at repository root: README.md, LICENSE, SECURITY.md, CODEOWNERS, CITATION.cff, CHANGELOG.md.
- Missing at repository root: CONTRIBUTING.md, CODE_OF_CONDUCT.md, SUPPORT.md.
- `.github/ISSUE_TEMPLATE/` directory present: false.
- `.github/PULL_REQUEST_TEMPLATE.md` present: false.
- `.github/dependabot.yml` present: true.

These are GitHub discoverability conventions, not universal legal requirements. GitHub supports contribution guidelines in root, `docs`, or `.github`; CODE_OF_CONDUCT and templates are useful for healthy collaboration. The audit must record path, contents, last update and operational use, not merely a boolean existence check.

**Remediation:** create concise project-specific CONTRIBUTING, SUPPORT and Code of Conduct documents; add issue forms for bug, feature, production incident and evidence correction; add PR template requiring intent, scope, changed contracts, risk, tests, rollback, artifact/evidence references and whether the change affects production authorization. Do not copy generic templates blindly.

### GH-48 — security posture is not proven by a configuration file (HIGH)

A Dependabot YAML file alone does not establish:
- dependency graph enabled;
- Dependabot alerts enabled;
- version updates enabled for every ecosystem in use;
- secret scanning and push protection effective;
- code scanning/CodeQL actually producing fresh alerts;
- private vulnerability reporting enabled;
- artifact attestations generated and verified for releases.

GitHub documents dependency graph/SBOM, Dependabot, repository rulesets and artifact attestations as distinct capabilities. Some advanced features have plan or public-repository eligibility constraints.

**Remediation:** create a security capability matrix with columns: feature, eligibility, setting state, last successful execution, alert state, owner, evidence URL, exception/expiry. Verify settings through repository Security/Settings APIs and UI where API access is unavailable. Never label a feature ENABLED from workflow presence alone.

### GH-49 — README and generated passport need a single source of truth (HIGH)

The previous GH-46 finding remains open until the README content is actually updated and CI verifies regeneration from the exact tree SHA. A generated metric must identify its source commit, generation method, timestamp and scope. File count and directory count must be defined (tracked blobs vs all tree entries; exclude git submodules or count explicitly). Historical product descriptions must be preserved but clearly marked as historical.

### GH-50 — score methodology must separate existence, quality, execution and evidence (HIGH)

The earlier 7/15 (46.7%) metric is only a narrow structural-presence count and must not be used as “GitHub compliance” or “repository readiness.” The audit should maintain four independent scores:
1. **Presence** — expected artifact/config exists at a defined path.
2. **Conformance** — content and configuration meet a stated acceptance criterion.
3. **Operation** — the mechanism ran successfully on a representative event.
4. **Evidence freshness** — the proof refers to the current commit/config and has not expired.

For any weighted score, publish numerator, denominator, item weights, partial-credit rules, exclusions, evidence refs and UNKNOWN count. UNKNOWN must not be silently counted as PASS. Avoid one aggregate percentage for unrelated dimensions.

### GH-51 — repository cleanup must be migration-safe (HIGH)

Before moving files:
1. Produce path inventory and file ownership map.
2. Build Python import graph and entry-point map.
3. Scan workflow references, docs links, scripts, packaging config, Docker/build files and external consumers.
4. Detect duplicate content by hash, but classify generated/vendor/fixtures/assets before deletion.
5. Define canonical path and compatibility window.
6. Move in small batches; preserve history where possible; add temporary compatibility shims where required.
7. Run tests and path-reference scans after each batch; provide rollback commit.
8. Remove obsolete paths only after usage evidence and deprecation window.

### New acceptance features

- **Community Health Gate:** exact-path and content validation for project guidance and templates.
- **Security Posture Evidence:** API-backed state plus last-run proof, not config-file inference.
- **Repository Passport Generator:** deterministic inventory generated from the audited commit.
- **Audit Scorecard v2:** four-axis scoring (presence/conformance/operation/freshness) and explicit UNKNOWN accounting.
- **Safe Migration Planner:** dependency-aware moves, path rewrite plan, compatibility shims, rollback and post-move verification.
- **Issue-to-evidence trace:** every defect has reproduction, expected/actual, severity rationale, owner, fix PR, regression test and closure evidence.

This update does not modify `main`, source code, workflow definitions, repository settings, rulesets or production authorization.


---

## 22. Evidence update 1.3 — correction of CI interpretation and GitHub requirements (2026-12-24)

### 22.1 Critical correction: skipped GitHub Actions jobs do not necessarily block a PR (GH-45 clarification)

The previous GH-45 text correctly observed that `agent-pr-gate` was skipped because the audit branch does not match the workflow's `agent/*` or `review/*` condition. However, the earlier statement that a skipped job may itself remain an unsatisfied required check and block the PR was too broad and must be corrected.

GitHub's current documentation states:
- a job skipped by a job-level condition reports **Success** and does not prevent merging, even if required;
- a workflow skipped by branch/path filtering can leave an associated required check Pending and block merging;
- required-check behavior must be assessed at the exact check context, event, source app and ruleset configuration.

Therefore GH-45 is not yet a confirmed merge blocker. It is a **policy clarity / coverage issue** until the exact ruleset and check contexts prove otherwise. Do not change the workflow or ruleset on the basis of the SKIPPED label alone.

**Required verification:**
1. Read the effective ruleset/branch-protection configuration for `main`.
2. Record every required check's exact context/name and expected source app.
3. Inspect the check suite and check-run conclusions on representative PR HEAD SHAs for docs-only, normal feature, agent, review, integrity-source, workflow-only and merge-queue changes.
4. Distinguish skipped job conclusions from workflows that never ran due to path/branch filters.
5. Keep the existing protection until evidence demonstrates a mismatch and a reviewed fix is ready.

Official references: GitHub Docs, “Status checks” and “Troubleshooting required status checks” (checked 2026-12-24).

### 22.2 GH-52 — repository standards should be expressed as a tested repository contract (HIGH)

The report should not treat the GitHub recommended file list as a universal mandatory checklist. GitHub recommends a README, license, contribution guidelines, citation information and code of conduct to communicate project expectations; community-health files can be in supported locations, and issue/PR templates must be on the default branch to be offered automatically.

Create a repository contract with:
- required vs recommended vs project-specific items;
- supported GitHub discovery locations;
- content acceptance criteria;
- owner and review cadence;
- machine validation where practical;
- exception rationale and expiry.

Do not mark a repository “non-compliant” solely because an optional community file is absent. Conversely, do not mark it healthy merely because a file exists: validate content and actual use.

### 22.3 GH-53 — security feature inventory must be based on eligibility and live state

For this public repository, GitHub documents availability of several baseline security capabilities for public repositories, including dependency graph, Dependabot alerts, secret scanning and code scanning; advanced features and private-repository entitlements vary by plan. SBOM export and artifact attestations are separately documented capabilities.

**Remediation:** inventory each feature as one of:
- ELIGIBLE_AND_ENABLED (setting/API evidence),
- ELIGIBLE_BUT_DISABLED,
- NOT_ELIGIBLE (documented plan/repository limitation),
- UNKNOWN (no settings evidence),
- ENABLED_BUT_UNVERIFIED (configuration exists, execution not proved).

Do not report CodeQL/secret scanning as enabled from workflow files alone. Capture current alert state, latest successful scan timestamp and branch coverage.

### 22.4 GH-54 — workflow path-filtering requires a non-skippable contract check

Where a required workflow uses `paths` or `paths-ignore`, a PR outside the path set may not create the expected check, leaving it pending. The recommended design is to have a stable required workflow/job always start on `pull_request`, calculate whether specialized validation is applicable, and finish with an explicit result:
- PASS — required applicable validation passed;
- NOT_APPLICABLE — change is outside the specialized scope, with machine-verifiable reason;
- FAIL — applicable validation failed;
- ERROR — evaluator could not determine applicability.

The stable aggregator itself must always complete; specialized jobs may be conditionally skipped. This avoids conflating “workflow never ran” with “job ran and was skipped.”

### 22.5 Updated percentage policy

The previous 46.7% is retained only as a historical score for the old 15-item structural checklist. It is not a current GitHub compliance percentage. Recompute only after publishing the itemized checklist and evidence.

New scorecard columns:
- existence (0/1/UNKNOWN),
- content conformance (0/1/UNKNOWN),
- event execution (0/1/UNKNOWN),
- evidence freshness (timestamp + source SHA),
- scope applicability,
- weight and rationale.

A valid report must show both completion among applicable items and evidence coverage among all items. UNKNOWN must remain visible and cannot be counted as success.

### 22.6 Next audit batch

**P0:** obtain and inspect main's effective ruleset/branch protection and required check contexts; verify exact PR #41/#53/#54 check suites; establish always-run aggregate CI design only if evidence confirms path-filter gaps.

**P1:** finish community-health files/templates on a review branch; build generated README passport; validate security settings and latest scans; inventory workflow permissions and third-party action pinning.

**P2:** dependency-aware migration map; package/install reproducibility; SBOM and artifact provenance; end-to-end media acceptance with evidence bound to final master hash.

This section corrects the interpretation; it does not alter workflow YAML, main, branch rulesets, security settings or production authorization.


---

## 23. Evidence update 1.4 — actual main ruleset retrieved (2026-12-24)

### GH-55 — active ruleset requires three exact check contexts (HIGH; directly verified)

The repository rulesets API returned one active repository ruleset targeting only `refs/heads/main`:

- Name: `main-stream0-gate`
- Enforcement: `active`
- Strict required status checks: `true`
- Required contexts:
  1. `agent-pr-gate`
  2. `selftest`
  3. `integrity-contracts`
- Deletion and non-fast-forward restrictions are enabled.
- Bypass actors: none; current user bypass: never.

This is stronger evidence than the earlier inference from a PR's mergeable state. The ruleset is real and active.

**Interpretation with GitHub check semantics:**
- `agent-pr-gate` may be skipped by its job-level branch condition; GitHub documents skipped jobs as Success for required-check evaluation. This alone is not a defect.
- `selftest` must report a completed successful check for the exact proposed merge SHA.
- `integrity-contracts` is the highest-risk context to validate against path filtering. If the workflow itself is skipped because the PR does not touch its watched paths, GitHub may leave the required check Pending and block the PR. If a job inside an invoked workflow is conditionally skipped, that is a different case.
- The API currently exposes PR #54 as mergeable, but this metadata does not substitute for inspecting the exact check suite and ruleset evaluation at merge time.

### GH-56 — direct branch-protection endpoint is not readable with current integration permissions (UNKNOWN)

The branch protection endpoint returned HTTP 403 `Resource not accessible by integration`. The repository rulesets endpoint was readable and confirms the active ruleset above. Therefore:
- Do not claim that classic branch protection settings have been fully audited.
- Continue to treat effective protection as “ruleset confirmed; classic branch protection unknown.”
- Do not weaken rulesets or required contexts to work around an API permission gap.

### GH-57 — latest audit commit has no PR workflow run visible yet (OBSERVATION)

For audit commit `4f28cf6d37eb454567766a8d3384914e0fc344cb3d0a406501530282224a18a2`, the GitHub workflow-runs query filtered to `pull_request` returned no runs at retrieval time. This is not a CI pass and not proof of failure; status is **NO RUN FOUND / UNKNOWN**. Recheck after GitHub has had time to enqueue workflows and inspect the commit's check-runs/statuses directly.

### P0 action

1. Inspect `integrity-contracts.yml` trigger and path filters, then test a docs-only PR to establish whether `integrity-contracts` is emitted.
2. Inspect exact check-runs and commit statuses for PR #41, #53, #54 and a PR touching integrity paths.
3. Confirm whether each required context is generated by the intended GitHub App/source.
4. Add an always-triggered stable aggregate check only if tests prove path-filtered required contexts can remain Pending.
5. Preserve strict mode, no-bypass policy, deletion protection and non-fast-forward protection.

This update is based on the live rulesets API response. Classic branch protection remains inaccessible through the current integration and is explicitly UNKNOWN. No repository settings or workflow files were changed.


---

## 13. Evidence update 0.9 — production catalogue status and source provenance (2026-12-24)

### 13.1 The 1,585-item catalogue is structurally registered, not implemented

Checked directly on `main`:
- Source catalogue: `GENESIS/production/full-cycle-1585/SOURCE_ITEMS_001_1585.md`.
- Machine registry: `GENESIS/production/full-cycle-1585/full_cycle_registry_1585.json`.
- Validator: `validate_full_cycle_registry.py`.
- Mutation tests: `test_validate_full_cycle_registry.py`.
- CI: `.github/workflows/full-cycle-1585-validation.yml`.

The machine registry contains exactly **1,585 item rows**, **71 stages**, **17 work packages**, and **25 cross-cutting systems**. However, the current status distribution is:

| Registry status | Items |
|---|---:|
| NOT_STARTED | 1,585 |
| SPECIFIED | 0 |
| IMPLEMENTED | 0 |
| TESTED | 0 |
| ACCEPTED | 0 |

Therefore, **0/1,585 catalogue operations are currently marked as specified, implemented, tested or accepted in the registry**. This is a catalogue-status metric only; it is not a claim that GENESIS has no working engine code. The repository separately contains runtime, planner, real-video adapter, visual-QA and creative-discovery modules with tests.

### 13.2 What the existing 1,585 validation actually proves

The validator checks source numbering, 71 stage ranges, item-title parity, registry coverage, 17 work-package ownership, cross-cutting ownership and QA-independence safeguards. Its mutation suite currently contains 17 test methods.

The workflow runs this catalogue validator and its mutation tests. It does **not** execute the 1,585 production operations, create a film, or certify their completion. Passing this workflow must be described as **catalogue integrity PASS**, never as **production cycle 100% complete**.

### 13.3 Source-provenance drift — investigation required (MEDIUM)

The repository's `SOURCE_ITEMS_001_1585.md` identifies its source as Library file `ПРОИЗВОДСТВО(3).txt`, version 1. The current conversation now contains `ПРОИЗВОДСТВО(4).txt`, which includes review/correction material and expanded critique. The semantic delta between these versions has not yet been exhaustively reconciled.

Required action:
1. Compare the numbered 1,585 source items and all 71 stage boundaries in versions (3) and (4).
2. Produce a machine-readable delta: added, removed, renamed, moved, split/merged, and commentary-only changes.
3. Preserve the original source and its hash; do not silently overwrite the canonical baseline.
4. Decide which version is authoritative, record the decision and source hash, then regenerate the catalogue registry only through a reviewed change.
5. Add a CI check that the canonical source version/hash and registry metadata agree.

Until reconciliation, mark source authority for the latest user-provided version as **UNKNOWN**, not as a confirmed defect in the current catalogue.

### 13.4 New reporting rule

Every future progress report must keep these metrics separate:
- **Catalogue integrity:** source and registry consistency.
- **Process specification coverage:** items with approved executable contracts.
- **Implementation coverage:** items with code/automation or an assigned human procedure.
- **Test coverage:** items with passing tests on an exact commit.
- **Acceptance coverage:** items with accepted evidence and required human approvals.
- **Production outcome:** real final media artifact, independently checked and accepted.

No single percentage may combine these layers without published weights and evidence.

### 13.5 Immediate production-system priorities

1. Reconcile source versions (3) and (4) before treating the 1,585 catalogue as frozen.
2. Convert 71 stages into addressable process specifications and 17 owned work packages; retain micro-operations as nested steps, not 1,585 flat equal-priority tasks.
3. Establish Core / Standard / Full applicability so a short educational video does not inherit every feature-film operation.
4. Bind every executable process to inputs, outputs, artifact hashes, owner, dependencies, acceptance criteria, retry/rework policy and evidence.
5. Add runtime tests that execute representative end-to-end slices, then expand coverage by risk and reuse; do not bulk-mark registry rows as implemented.
6. Keep the final-media gate separate: actual master, exact duration/FPS, all audio streams, independent media QC, manifest, approvals and release decision.


---

## 14. Live recheck 3 — workflow reliability and GitHub repository hygiene

**Snapshot basis:** `main` tree SHA `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`; audit branch updated separately. This section supplements earlier findings and does not change `main`.

### 14.1 Exact PR #54 required-check state

At exact head `dd15b1bef68c8b1948ba204cb681c9300cd6eec39bb6d2b4219dda9df0d7a178`, the commit check-runs endpoint returned:
- `selftest`: SUCCESS.
- `genesis`: SUCCESS.
- `agent-pr-gate`: SKIPPED.
- `integrity-contracts`: no check run emitted.

The active `main-stream0-gate` ruleset requires `agent-pr-gate`, `selftest`, and `integrity-contracts`. A skipped job inside a workflow that did run is not the same as a workflow skipped by top-level path filtering; confirm the final ruleset evaluation in GitHub's PR merge gate. The absent `integrity-contracts` check remains the confirmed required-context emission defect GH-58.

### 14.2 Workflow structure findings

All 15 workflow files were enumerated. 13/15 use `paths` or `paths-ignore` in at least one event. The required contexts are supplied by workflows with differing trigger and conditional behavior: `agent-pr-gate` is branch-prefix conditional, `selftest` is a job in that workflow, and `integrity-contracts` is path-filtered at workflow level.

**GH-59 — required-check topology is distributed across conditional workflows (HIGH).**
This makes check availability depend on branch naming and finite path lists. Keep the existing ruleset and exact context names, but create one always-triggered PR gate workflow with stable jobs for the required contexts. Evaluate path relevance inside jobs; use an explicit successful `NOT_APPLICABLE` outcome when a check is genuinely irrelevant. Add tests against the live ruleset and branch/path matrix. Never solve this by weakening protection.

**GH-60 — source-account audit can mutate the repository and silently fail to persist its snapshot (MEDIUM/HIGH).**
`.github/workflows/source-account-audit.yml` declares `contents: write` and commits generated audit output to the branch, despite being named/described as a read-only source-account audit. Its snapshot-persistence step has `continue-on-error: true`, so the workflow can finish without durable snapshot publication. Split collection (read-only permissions) from publication (separate narrowly scoped writer); make persistence failure explicit or mark the output `NOT_PERSISTED`. Bind snapshots to source SHA, run ID, schema version, timestamp and SHA-256 manifest.

**GH-61 — Pentad self-write path conflicts conceptually with protected-main governance (DESIGN RISK; runtime UNKNOWN).**
`.github/workflows/pentad.yml` has `contents: write`, commits under `dm/`, and attempts to push directly to the triggering branch. Main is protected by an active ruleset with no bypass actors. The actual push outcome was not tested here; do not report a runtime failure as fact. Prefer immutable run artifacts and a bot PR for durable journal changes. Do not introduce a protection bypass just to make the workflow push.

**GH-62 — GENESIS watch suite has asymmetric PR coverage (MEDIUM).**
`.github/workflows/genesis-v05-watch.yml` runs on every push but restricts PR runs to a finite path list, while the suite includes many runtime, worker, media, semantic-core and final-master tests. Changes outside the PR list may not receive this suite on the PR. This is a confirmed trigger configuration; the full set of omitted source dependencies still requires mapping. Build a test-to-source impact map and validate that every production-critical module receives a PR-time check.

### 14.3 GitHub repository organization

The inspected `.github/` directory contains `.github/CODEOWNERS`, `.github/dependabot.yml`, `.github/social-preview.png`, and `.github/workflows/`. No contributor guide, code of conduct, support page, issue forms, or PR template was found in the checked GitHub-supported root, `.github/`, and `docs/` locations.

**GH-63 — missing contributor/community entry points (MEDIUM; recommendation, not a GitHub hard requirement).**
Add:
- `CONTRIBUTING.md`: supported setup, tests, coding rules, PR workflow, evidence requirements, generated-file and media-fixture policy.
- `CODE_OF_CONDUCT.md`: an enforceable policy with a real reporting route.
- `SUPPORT.md`: support channels, defect/feature intake, and links to private security reporting.
- `.github/ISSUE_TEMPLATE/config.yml` and structured bug, feature, and production/evidence-failure issue forms.
- `.github/pull_request_template.md`: intent, scope, changed artifacts, tests, evidence, risk, rollback, and PASS/FAIL/UNKNOWN/BLOCKED status.

GitHub supports CONTRIBUTING files in root, `docs/`, or `.github/`; issue forms belong in `.github/ISSUE_TEMPLATE/` on the default branch; PR templates can be in root, `docs/`, or `.github/`. Treat these as discoverability and community-quality recommendations, not platform hard requirements.

**GH-64 — duplicate CODEOWNERS files can diverge (LOW/MEDIUM).**
Root `CODEOWNERS` contains `* @rtynbirf`; `.github/CODEOWNERS` contains a wildcard owner and a specific `/.github/` rule. Keep one canonical file, merge intended ownership rules, validate coverage of critical paths, then remove the duplicate in a dedicated reviewed PR. Do not assume comments prove effective ownership.

**Positive controls:** Dependabot is configured for weekly GitHub Actions updates; major bumps are intentionally ignored for checkout, upload-artifact and setup-python. Inspected workflows generally pin common actions to full commit SHAs and declare explicit permissions. Preserve these controls and verify update PRs rather than removing pins.

### 14.4 New feature proposals

1. **Ruleset-to-workflow contract auditor:** parse live rulesets, workflow triggers, job IDs, branch conditions, path filters and status-check source Apps.
2. **PR check-emission matrix:** prove all required contexts appear exactly once for docs-only, workflow-only, source-only, test-only and mixed changes across agent/review/fix/audit branch classes.
3. **Workflow privilege budget:** compare declared token permissions with actual API operations; flag write scopes, persistent credentials and cross-branch pushes.
4. **Artifact publication contract:** distinguish generated, uploaded, committed, attested and independently verified outputs.
5. **Test-to-source impact map:** link production modules to test suites and trigger paths; fail if critical modules lack PR-time validation.
6. **Repository layout linter:** enforce canonical locations for workflows, ownership, community files, templates, docs, generated outputs, media and production artifacts.
7. **One-Run film acceptance record:** bind one intent ID to one Run Manifest, causal graph, worker receipts, media hashes, final master, independent video/audio/continuity/loudness/duration QC and final verdict.

### 14.5 Percentage and completion boundaries

- Recursive tree enumeration: 1,274/1,274 entries = 100% enumeration for the recorded snapshot only.
- Workflow enumeration: 15/15 = 100% inventory; first-pass trigger/permission inspection is not a full workflow runtime/security audit.
- 13/15 workflows have path/path-ignore filters in at least one event.
- 1,585/1,585 production-catalogue rows are currently marked `NOT_STARTED` in the registry (see §13.1); therefore registry-recorded specification/implementation/test/acceptance coverage is 0% for that catalogue. This does not imply 0% of the separate engine codebase is implemented.
- PR #54 exact-head required-context emission: `integrity-contracts` absent.
- Semantic review of all 1,191 blobs: incomplete.
- Full test-to-source mapping: incomplete.
- Full workflow permission/runtime audit: incomplete.
- Real final-film acceptance: UNKNOWN / NOT ESTABLISHED.

No single overall GENESIS completion percentage is defensible until a weighted, evidence-backed scorecard exists. Catalogue status, implementation coverage, test coverage, acceptance evidence and production output must remain separate measures.


---

## 15. Live recheck 4 — corrected required-check semantics and exact PR merge state

**Evidence snapshot:** PR #54 head `27e3fcbce335ffea7d109c31bb15eea05d7a8573e30841cd7d45b907ad7e62b5`; base `main` SHA `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`; active ruleset ID `30273547`.

### 15.1 Exact current facts

- PR #54 is OPEN, Draft, and has two changed files.
- GitHub PR API reports `mergeable=true` but `mergeable_state=blocked`.
- Exact-head check runs:
  - `genesis`: completed / SUCCESS.
  - `selftest`: completed / SUCCESS.
  - `agent-pr-gate`: completed / SKIPPED.
  - `integrity-contracts`: no check run exists at this SHA.
- Active ruleset `main-stream0-gate` targets `refs/heads/main`, is enforced, has no bypass actors, and requires exactly `agent-pr-gate`, `selftest`, `integrity-contracts`.

### 15.2 Important correction to earlier wording

GitHub's current status-check documentation explicitly states that a **skipped job reports Success and does not block merging even when required**. Therefore `agent-pr-gate = SKIPPED` is not, by itself, the reason the PR is blocked. Do not describe that skipped job as a failed or missing required check.

The concrete mismatch is `integrity-contracts`: it is required by the active ruleset but no check run is emitted for the exact PR head. This aligns with GitHub's observed `mergeable_state=blocked`. The precise cause still needs workflow-level tracing (workflow trigger/path filter, job condition, workflow enablement, or event/permission failure); do not claim a root cause until the run/event evidence is inspected.

**GH-58 — required context `integrity-contracts` is absent on PR #54 exact head (HIGH, confirmed).**
Required context: present in active ruleset. Actual exact-head check: absent. PR merge state: blocked. Remediation: ensure an always-triggered workflow emits the stable required context on every PR, then move applicability checks inside jobs. When not applicable, emit a deliberate successful result with a recorded `NOT_APPLICABLE` reason. Preserve the active ruleset and all required contexts.

**GH-65 — audit reports must distinguish skipped jobs from absent required contexts (MEDIUM, audit-quality correction).**
A skipped GitHub Actions job is treated as Success for required-check evaluation. Future reports must classify checks as `SUCCESS`, `FAILURE`, `SKIPPED_SUCCESS`, `PENDING/EXPECTED`, or `ABSENT_REQUIRED_CONTEXT`; these states are not interchangeable. Add a regression test for the audit's status-check parser using real GitHub API fixtures.

### 15.3 Required next diagnostic

Inspect the exact workflow run/event corresponding to this PR head and determine why `integrity-contracts` did not emit. Compare:
1. workflow-level `on.pull_request.paths` / `paths-ignore`;
2. job-level `if:` and changed-file predicates;
3. workflow enabled/disabled state;
4. run conclusion and skipped jobs;
5. exact ruleset status-check source and check name.

Only after that trace should a workflow change be proposed. No ruleset relaxation or bypass is acceptable.


### 15.4 Root cause confirmed for PR #54: path-filter exclusion

The PR files endpoint confirms PR #54 changes only:
- `docs/REPOSITORY_AUDIT_2026-12-24.md`
- `docs/REPOSITORY_AUDIT_DELTA_2026-12-24_LIVE.md`

The active `.github/workflows/integrity-contracts.yml` has a `pull_request.paths` allowlist containing integrity-specific Python modules/tests, two integrity principle/provenance documents, the constitution, and the workflow itself. Neither audit document is in that list. Therefore the workflow is skipped at the workflow-trigger level for this documentation-only PR, so GitHub emits no `integrity-contracts` check run. This explains the absent required context and the blocked merge state; the earlier statement that the root cause was still unknown is superseded.

**GH-58 root cause:** confirmed path-filter mismatch between a required status check and the set of PR files. This is not a failing integrity test. It is a required-check emission/configuration defect.

**Required remediation:** do not add arbitrary audit-document paths to the integrity test allowlist merely to force execution. Prefer an always-triggered required-check aggregator on every PR. It should always emit stable required contexts and call the integrity suite conditionally based on changed paths; for unrelated docs, publish an explicit successful `NOT_APPLICABLE` outcome. Alternatively, split the ruleset-required lightweight context from the path-filtered expensive integrity suite, preserving protection and clear provenance. Test docs-only, integrity-source, workflow-only and mixed PRs.

---

# ЖИВОЙ РЕЕСТР АУДИТА И ЭВОЛЮЦИИ GENESIS ENGINE
**Обновление: 2026-12-24 · Единый канонический документ · Источник истины для последующих сессий**

> **Правило ведения:** вся дальнейшая работа по аудиту этого репозитория, проценты, дефекты, решения, предложения функций, GitHub hygiene, эксперименты и доказательства добавляются в этот файл. Не создавать параллельные отчёты, delta-файлы, PDF, DOCX или отдельные сводки. Код, тесты, схемы и реальные производственные артефакты, разумеется, хранятся в соответствующих каталогах проекта. Этот документ — единый индекс выводов и доказательств, а не замена исходным артефактам.

## A. Фактический снимок репозитория и PR #54

Снимок получен через GitHub API; все выводы ниже привязаны к указанным SHA и времени проверки.

- Репозиторий: `genesis-engine-project/genesis`.
- Основная ветка: `main`.
- Рекурсивное дерево `main`: 1 274 объекта; ответ GitHub `truncated=false`.
- README на `main` всё ещё идентифицирует проект как `GENESIS v0.5 — Operator Genesis`, паспорт в нём показывает 343 файла, 29 папок и дату 2026-12-16. Это явное устаревание относительно снимка дерева 1 274 объектов; необходимо обновить фактическое описание и способ генерации метаданных. Само по себе число tree entries не равно числу файлов: Git tree включает также записи каталогов.
- PR #54: OPEN, Draft, не merged; base `main`; head `audit/repository-assessment-2026-12-24`; 31 коммит; 2 изменённых файла до консолидации; последний проверенный HEAD `76af6b77c6a639c6268e969ffc93587621310acf741fd542a36cc642cdbb828b`.
- На точном HEAD PR #54: `selftest=SUCCESS`, `genesis=SUCCESS`, `agent-pr-gate=SKIPPED`; `integrity-contracts` отсутствует в check-runs.
- Workflow runs для этого HEAD: `А ПОЧЕМУ? — agent PR gate` (pull_request, completed/success) и `genesis-v05-watch` (push, completed/success). Успех workflow run не означает, что одноимённая обязательная проверка была emitted и удовлетворила ruleset.
- Ранее прочитанный ruleset `main-stream0-gate` (ID `30273547`) enforced для `refs/heads/main`, strict; требует `agent-pr-gate`, `selftest`, `integrity-contracts`; bypass actors отсутствуют.
- Текущий вывод по CI относится к точному SHA выше. После каждого нового коммита статус должен проверяться заново; нельзя переносить PASS/SKIPPED с предыдущего SHA.

### A1. Подтверждённая проблема обязательного CI-контекста

`integrity-contracts` — обязательный контекст ruleset, но на проверенном HEAD PR #54 он не появился. `agent-pr-gate` отображается как SKIPPED, а не как отсутствующий workflow run. Эти состояния нельзя смешивать.

Рабочая гипотеза о path-filter mismatch подтверждается предыдущим анализом workflow и фактом отсутствующего check-run на docs-only PR, но окончательное причинное доказательство должно включать конкретную конфигурацию workflow, событие, список изменённых путей и поведение GitHub на тестовых PR. Не объявлять root cause окончательно закрытым до четырёх тестовых классов: docs-only, integrity-source-only, workflow-only, mixed.

**Предпочтительное исправление:** обязательный стабильный aggregator запускается на каждом PR и всегда выдаёт требуемый check context. Он вызывает дорогие suites условно, а для действительно неприменимого набора формирует явный `NOT_APPLICABLE` с указанием правила и изменённых путей. Нельзя просто ослаблять ruleset, удалять обязательный check или маскировать отсутствие проверки.

## B. Что сделано / не сделано / проценты

### B1. Что подтверждено

| Область | Фактическое подтверждение | Статус |
|---|---|---|
| GitHub repository access | Репозиторий читается; PR #54 и ветка доступны | CONFIRMED |
| Main tree inventory | 1 274 tree entries, не truncated | CONFIRMED |
| README drift | README содержит старое имя/паспорт v0.5 и 343/29 snapshot | CONFIRMED |
| Main ruleset | Требуемые контексты прочитаны из ruleset | CONFIRMED |
| PR #54 selftest/genesis | SUCCESS на SHA `76af6b77...` | CONFIRMED |
| PR #54 agent-pr-gate | SKIPPED на SHA `76af6b77...` | CONFIRMED |
| PR #54 integrity-contracts | Check-run отсутствует на SHA `76af6b77...` | CONFIRMED |
| Полный аудит кода | Не выполнен | OPEN |
| Полный security posture | Не подтверждён | UNKNOWN |
| Полная архитектурная карта | Не завершена | OPEN |
| Сквозной production run до конечного фильма | Не доказан | NOT_PROVEN |

### B2. Проценты — только с корректным знаменателем

Ранее в первичном отчёте зафиксировано **10/15 = 66,7%** для узкого контрольного списка repository hygiene. Это не процент готовности GENESIS, не процент исправленных дефектов и не процент соответствия всем требованиям GitHub. Список из 15 пунктов должен быть повторно проверен на текущем `main` и расширен критериями применимости.

На данный момент:
- Узкий исторический repository-hygiene checklist: **66,7% (10/15), предварительный снимок**.
- Полная готовность GENESIS: **UNKNOWN** — нет полного реестра применимых критериев с доказательствами.
- Полнота исправления дефектов: **UNKNOWN** — нет дедуплицированного реестра дефектов со статусами и повторными тестами.
- Готовность к реальному кинопроизводству: **NOT PROVEN** — не предъявлен один независимо принятый конечный video+audio master.

Не вычислять общий процент средним арифметическим несопоставимых областей. Для каждого домена вести отдельный знаменатель: PASS / PARTIAL / FAIL / NOT_STARTED / UNKNOWN / NOT_APPLICABLE. Процент рассчитывать только по применимым критериям и публиковать вместе с количеством, формулой, commit SHA и доказательствами.

## C. Дефекты и ошибки — текущий реестр

Идентификаторы ниже — аудиторские ключи данного документа, а не утверждение, что GitHub Issues с такими номерами уже созданы.

| ID | Приоритет | Наблюдение | Следующее доказательное действие |
|---|---|---|---|
| GH-58 | HIGH | Required `integrity-contracts` не emitted на проверенном docs-only PR HEAD | Воспроизвести на 4 классах PR; исправить стабильным aggregator |
| GH-59 | HIGH | README и паспорт не соответствуют текущему содержимому репозитория | Сформировать README из проверяемых метаданных и обновить описание продукта |
| GH-60 | HIGH | Не доказано, что обязательные checks всегда создаются для всех типов PR | Матрица event/path/filter/required-context и тестовые PR |
| GH-61 | HIGH | Полная карта зависимостей/runtime-взаимодействий отсутствует | Статический импорт-граф + динамические наблюдения + явные границы покрытия |
| GH-62 | HIGH | Security features и их реальное состояние не подтверждены полным аудитом | Проверить настройки и результаты security endpoints/alerts |
| GH-63 | MEDIUM | Полный перечень файлов не классифицирован по назначению, владельцу и жизненному циклу | Инвентаризировать 1 274 tree entries; различать blobs и directories |
| GH-64 | MEDIUM | Нет единого доказанного процесса актуализации документации | Проверка README/docs drift в CI |
| GH-65 | MEDIUM | PR #53 и его path-filter изменения требуют повторной проверки на точных SHA и сценариях | Проверить исходный и исправленный workflow на push и pull_request |
| GH-66 | HIGH | Нет полного реестра требований/критериев с трассировкой к тестам и артефактам | Создать машиночитаемый acceptance ledger в репозитории после определения схемы |
| GH-67 | HIGH | Независимость Witness и границы доверия не доказаны end-to-end | Отдельный verifier, независимые входы/политики, проверка tamper cases |
| GH-68 | HIGH | Сквозная приёмка конечного фильма не предъявлена | Реальный Intent→Runtime→Workers→QA→final video+audio master |
| GH-69 | MEDIUM | CODEOWNERS и review-routing нуждаются в проверке фактических путей и команд | Проверить правила, порядок, существование команд и обязательность review |
| GH-70 | MEDIUM | Структурированные Issue Forms и PR template не подтверждены | Добавить и проверить создание обращений и PR |
| GH-71 | MEDIUM | CONTRIBUTING/SUPPORT/CODE_OF_CONDUCT и процесс применения нуждаются в проверке | Добавлять документы только вместе с действующими процессами и контактами |

При обнаружении новых дефектов добавлять строку сюда, не плодить новый отчёт. При закрытии указывать PR, commit SHA, тест, результат и ссылку на артефакт. Не удалять историю статусов.

## D. GitHub repository hygiene — что должно быть и как привести в порядок

GitHub не предписывает универсальное дерево каталогов и не делает все community files обязательными для каждого репозитория. Нужно разделять: (1) функции платформы GitHub, (2) рекомендуемые community standards, (3) собственные инженерные правила GENESIS.

### D1. Корень репозитория

- `README.md`: краткое назначение актуального GENESIS Engine; реальный quick start; поддерживаемые платформы/версии; архитектурная карта; команды test/run; статус и ограничения; ссылки на документацию, безопасность и поддержку. Удалить/переписать утверждения о v0.5 там, где они уже не описывают текущий продукт. Не терять историческую линию — перенести её в историю/архив с явной датой.
- `LICENSE`: проверить, что лицензия соответствует фактическому праву на все включённые компоненты и assets; наличие файла не доказывает чистоту лицензий зависимостей.
- `CHANGELOG.md`: поддерживать пользовательски значимые изменения, несовместимости и миграции.
- `CITATION.cff`: проверить метаданные, URL, авторство и версию цитирования.
- `CONTRIBUTING.md`: setup, тесты, стиль, PR, ветки, критерии готовности, архитектурные решения.
- `SECURITY.md`: поддерживаемые версии, private disclosure, ожидаемый процесс ответа; не раскрывать уязвимости через публичные Issue.
- `SUPPORT.md`: реальные каналы помощи, границы поддержки и сроки/ожидания без ложных обещаний.
- `CODE_OF_CONDUCT.md`: добавлять только с реальным процессом рассмотрения сообщений и ответственными контактами.
- `CODEOWNERS`: проверить корректность GitHub handles/teams, соответствие путей, порядок правил, отсутствие неработающих владельцев; для критичных областей включить обязательный review владельца, если это соответствует модели управления.

### D2. Каталог .github

Предлагается:
- `.github/ISSUE_TEMPLATE/config.yml`;
- отдельные формы bug report, feature request и documentation issue;
- `.github/PULL_REQUEST_TEMPLATE.md`;
- `.github/workflows/` — workflows с понятными именами, минимальными permissions и стабильными required contexts;
- `.github/dependabot.yml` — только после проверки реальных ecosystem и package manifests.

Issue Form для security vulnerability не должен собирать чувствительные детали публично; направлять в приватный канал SECURITY.md.

PR template должен требовать: цель/связанный Issue, область влияния, риск, тесты, фактические результаты, доказательства, изменение схем/миграций, обратимость/rollback, документацию и влияние на конечный продукт.

### D3. Безопасность

Проверить реальное включение и результаты, а не наличие конфигурационных файлов:
- Dependabot alerts и security updates;
- Secret Scanning и Push Protection;
- Code Scanning / CodeQL;
- Dependency Review для PR;
- private vulnerability reporting;
- минимальные `GITHUB_TOKEN` permissions;
- pinning сторонних Actions на commit SHA там, где это оправдано;
- отсутствие секретов в логах, artifacts, test fixtures и истории;
- срок хранения и доступ к CI artifacts;
- доверие к fork PR и использование `pull_request_target`.

GitHub отдельно указывает, что настройка code-scanning merge protection не включает сам анализ автоматически: scanner должен быть настроен и выдавать результаты.

### D4. CI / rulesets

- Все обязательные check contexts должны быть стабильными и создаваться для каждого PR.
- Не использовать workflow-level `paths`/`paths-ignore` для workflow, чей check context непосредственно требуется ruleset, если из-за этого workflow может не запуститься.
- Использовать always-running aggregator; условные suites вызывать внутри него.
- `NOT_APPLICABLE` допустим только с объяснимым условием и успешным aggregator; это не синоним SKIPPED/отсутствующего check.
- Проверить `pull_request`, `push`, `merge_group` (если используется merge queue), ручной запуск и schedule.
- Тестовая матрица: docs-only; source-only; integrity-only; workflow-only; dependency-only; mixed; fork PR; merge queue.
- Сохранить строгий ruleset; не удалять обязательные проверки ради зелёного статуса.
- Для каждого результата фиксировать SHA, event, workflow run ID, check name, conclusion и изменённые пути.

### D5. Структура исходников — только после карты зависимостей

Возможная целевая структура (не команда немедленно переместить всё):
```text
/
  README.md
  LICENSE
  CHANGELOG.md
  CITATION.cff
  CONTRIBUTING.md
  SECURITY.md
  SUPPORT.md
  CODE_OF_CONDUCT.md
  CODEOWNERS
  .github/
    ISSUE_TEMPLATE/
    workflows/
    PULL_REQUEST_TEMPLATE.md
    dependabot.yml
  src/                 # только если совместимо с реальной package/import моделью
  tests/
    unit/
    integration/
    recovery/
    acceptance/
  docs/
    architecture/
    principles/
    decisions/
    engineering/
    security/
    provenance/
    audits/
    history/
  schemas/
  configs/
  tools/
  evidence/
```

Перед любым перемещением:
1. Построить import/reference graph и найти динамические импорты, entry points, plugins, scripts и CI references.
2. Зафиксировать публичные import/API contracts.
3. Различить source, generated, vendored, fixtures, media, binaries и архивы.
4. Добавить тесты совместимости и воспроизводимый rollback.
5. Перемещать малыми PR, не совмещая реорганизацию с логическими изменениями.

## E. Синтез работающих практик — исследовательские линзы, не внешняя конституция GENESIS

Собирать не бренды и лозунги, а проверяемые механизмы, выдержавшие применение в разных областях. Историческая глубина практики не делает её автоматически правильной; каждая практика проверяется на применимость, цену, ограничения и побочные эффекты.

| Область практики | Устойчивый механизм | Как применить/переосмыслить в GENESIS |
|---|---|---|
| Бухгалтерский учёт и контрольные книги | Двойная запись, сверка независимых представлений | Сверять Intent, события исполнения, ресурсы, артефакты и итоговый manifest |
| Научный метод | Гипотеза, наблюдение, повторение, опровержимость | Каждое архитектурное утверждение имеет проверку, границы и условия пересмотра |
| Метрология | Калибровка, прослеживаемость, неопределённость | Хранить единицы, метод измерения, допуск, confidence и калибровку QA |
| Инженерия безопасности | Hazard analysis, барьеры, fail-safe, анализ отказов | Моделировать опасные состояния, точки отказа и безопасные режимы Runtime |
| Надёжность систем | Идемпотентность, повтор, checkpoint, recovery | Повторный запуск без порчи состояния и с доказанной точкой восстановления |
| Теория управления | Наблюдаемость, обратная связь, устойчивость | Сопоставлять ожидаемое и фактическое состояние, ограничивать корректирующие воздействия |
| Управление версиями | История изменений, review, branch/merge/revert | Сохранять причинность решений и возможность обратимого изменения |
| Кинопроизводство | Continuity, editorial lock, звук/изображение, master QC | Проверять не отдельные промежуточные кадры, а связный финальный аудиовизуальный мастер |
| Происхождение данных | Provenance, цепочка преобразований, подписи/хеши | Привязывать каждое доказательство к точным входам, инструменту, версии и выходу |
| Качество ПО | Unit/integration/acceptance, mutation и regression testing | Проверять свойства на разных уровнях, включая реальные пользовательские сценарии |
| Управление знаниями | Индексы, классификация, история решений | Делать знания обнаружимыми, но не путать каталог с самим знанием |

Для каждой заимствуемой практики фиксировать: источник/исторический контекст, что реально работает, на каких условиях, известные провалы, стоимость, риск догматизации, эксперимент GENESIS, измеримый результат и решение ADOPT / ADAPT / REJECT / DEFER. Никакой стандарт не получает автоматического права диктовать архитектуру проекта.

## F. Предлагаемые новые возможности GENESIS

| Feature ID | Возможность | Проверяемый результат |
|---|---|---|
| FEAT-01 | Living Repository Model | Текущая карта компонентов, связей, владельцев, контрактов и происхождения |
| FEAT-02 | Change Impact Engine | До изменения показывает затрагиваемые компоненты, тесты, workflow и артефакты |
| FEAT-03 | Evidence-linked Acceptance Ledger | Требование → критерий → запуск → артефакт → независимый verdict |
| FEAT-04 | Stable CI Gate Aggregator | Обязательные статусы всегда emitted; причины NOT_APPLICABLE явны |
| FEAT-05 | Documentation Drift Detector | Выявляет устаревшие версии, команды, counts и ссылки в README/docs |
| FEAT-06 | Reproducible Run Manifest | Входы, версии Workers, параметры, окружение, события, хеши и выходы |
| FEAT-07 | Independent Witness | Отдельный verifier проверяет результат и устойчив к подмене producer evidence |
| FEAT-08 | Recovery/Replay Engine | Повторяет безопасные операции, восстанавливает checkpoint, сохраняет историю |
| FEAT-09 | Artifact Integrity Chain | Каждое преобразование связывает input/output hashes и provenance |
| FEAT-10 | Creative Branch/Compare/Merge | Альтернативные творческие варианты можно исследовать, сравнивать и возвращать без потери истории |
| FEAT-11 | Runtime Observability | События, latency, ресурсы, причины отказа, трассировка и состояние исполнения |
| FEAT-12 | Final Film Acceptance | Проверяет конечный video+audio master, длительность, кодек, звук, continuity и комплектность |

Все FEAT — предложения для исследования и проектирования, не подтверждённые реализованные функции.

## G. Приоритетный порядок исполнения

**P0 — защита достоверности и CI**
1. Перепроверить текущий HEAD PR #54 и required checks.
2. Воспроизвести GH-58 на матрице PR.
3. Исправить aggregator, не ослабляя ruleset.
4. Проверить PR #53 и триггеры push/pull_request на точных SHA.

**P1 — понятный и безопасный репозиторий**
5. Обновить README на основании фактической структуры и поддерживаемого запуска.
6. Завершить inventory всех tree entries: файлы/папки, назначение, владелец, ссылки, generated/vendor, тесты.
7. Проверить security settings и workflow permissions.
8. Проверить CODEOWNERS, community health files, Issue Forms и PR template.
9. Подготовить малые обратимые структурные изменения.

**P2 — инженерное доказательство**
10. Завершить карту импортов, контрактов, runtime-взаимодействий и динамических путей.
11. Проверить Artifact Registry, Worker Admission, Recovery и Witness.
12. Сделать воспроизводимый Run Manifest и независимую проверку.

**P3 — доказательство конечного продукта**
13. Один реальный запуск от Intent до конечного файла.
14. Подтвердить, что результат — видео со звуком, а не storyboard/animatic/набор промежуточных кадров.
15. Проверить длительность, видео/аудио master, голоса/ADR, музыку, SFX, громкость и continuity персонажей.
16. Повторить запуск или доказать воспроизводимость по manifest.

## H. Протокол обновления этого документа в следующих сессиях

Каждое обновление добавляет датированную запись в этот же файл:
- время проверки и commit SHA;
- объект проверки (ветка, PR, workflow, файл, артефакт);
- метод и точный результат;
- PASS / PARTIAL / FAIL / UNKNOWN / NOT_APPLICABLE;
- дефект/feature ID;
- принятое решение и причина;
- следующий проверяемый шаг.

Не переписывать старые наблюдения так, чтобы исчезала история. Исправления оформлять новой записью со ссылкой на предыдущую. Не утверждать, что действие выполнено, пока GitHub/API или тест не подтвердили его. Не выдавать наличие файла/модуля за работоспособность всей функции.

**Главный критерий GENESIS:** одно намерение на входе → готовый независимо проверенный результат на выходе. Творческая жизнь может ветвиться и возвращаться; исполнение должно быть наблюдаемым и воспроизводимым; доказательства должны относиться к конкретным артефактам.


---

# Журнал продолжения аудита — запись 2026-12-24T07:28:32.054Z

## Запрос пользователя: repository-first workflow

Все результаты аудита, новые находки, исправления, планы и проценты вести непосредственно в этом репозитории. Не создавать параллельные отчёты в PDF/DOCX/XLSX и иных форматах. Этот файл остаётся основным долговременным журналом; PR #54 — видимая точка обсуждения и проверки. В следующих сессиях продолжать этот журнал, а не создавать конкурирующие документы.

## Текущие проверенные сведения

- Репозиторий: `genesis-engine-project/genesis`.
- Основная ветка: `main`.
- Main ref, прочитанный в текущем сеансе: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`.
- Аудит продолжается в существующем PR #54, ветка `audit/repository-assessment-2026-12-24`; PR остаётся открытым.
- Текущий PR #54 head при последнем чтении PR API: `5c7d65125303b8500c268e3464d0e4fc0cc2b181affff5ff4aee4fd144957605`.
- PR files API при последнем чтении показывает один файл: `docs/REPOSITORY_AUDIT_2026-12-24.md`. Предыдущие наблюдения о втором delta-файле не являются текущей структурой PR и не должны повторяться как актуальный факт.

## Повторно подтверждённая конфигурация required checks

Активный repository Ruleset:
- Имя: `main-stream0-gate`.
- ID: `30273547`.
- Target: `refs/heads/main`.
- Enforcement: `active`.
- Strict required status checks: включены.
- Bypass actors: отсутствуют.
- Требуемые контексты: `agent-pr-gate`, `selftest`, `integrity-contracts`.

Файл `.github/workflows/integrity-contracts.yml` на `main` повторно прочитан. В нём workflow-level `paths:` присутствует для `pull_request`, а job называется `integrity-contracts`. Это подтверждённый структурный риск для PR, чьи файлы не входят в allowlist: workflow не стартует, следовательно, обязательный check context может не появиться. Ruleset ослаблять нельзя.

Точный check-run снимок в этом сеансе показал SHA несогласованным между отдельным PR API ответом и вложенными PR-данными check-runs. Поэтому статус конкретного PR head нельзя объявлять окончательным на основании смешанных ответов. Перед каждым выводом о required checks получить PR head SHA и check-runs для этого же SHA; если SHA не совпадает — повторить запрос, не смешивать данные.

## Исправление архитектуры CI — рекомендуемая реализация

1. Создать всегда запускаемый PR gate (и `merge_group`, если включена merge queue).
2. Вынести path relevance из workflow-level trigger в шаги/job logic.
3. Обеспечить стабильные контексты `agent-pr-gate`, `selftest`, `integrity-contracts` для каждого PR.
4. Для неприменимых дорогих проверок возвращать явный успешный результат `NOT_APPLICABLE` через always-created aggregator/job, с причиной и списком проверенных путей.
5. Сохранить строгий Ruleset и точные имена обязательных checks.
6. Добавить тестовую матрицу: docs-only, workflow-only, source-only, tests-only, mixed; ветки `agent/*`, `review/*`, `fix/*`, `audit/*`.
7. Проверить source App каждого required context и merge-queue событие.
8. Не объявлять исправление завершённым до появления всех требуемых контекстов на тестовом PR и проверки merge gate в GitHub UI/API.

## Что сделано в текущем сеансе

| Работа | Результат |
|---|---|
| Повторное чтение repository metadata и main ref | Выполнено |
| Повторное чтение PR #54 и его файлов | Выполнено |
| Чтение активного Ruleset #30273547 | Выполнено |
| Чтение workflow `integrity-contracts.yml` с main | Выполнено |
| Сопоставление required contexts с workflow trigger | Конфигурационный риск подтверждён |
| Проверка точного SHA check-runs | Частично: ответы содержали разные SHA; требуется повторная атомарная сверка |
| Изменение main / workflows / Rulesets / production code | Не выполнялось |
| Запуск тестов проекта | Не выполнялся |
| Полный разбор PR diff и импортов | Не выполнялся |

## Проценты и статус

Не использовать единый общий процент GENESIS без полного acceptance register с весами и проверяемыми критериями.

| Направление | Измерение | Статус |
|---|---:|---|
| Git tree inventory | 1,274 объектов в ранее полученном непрерывном дереве | 100% перечисление только для того snapshot |
| Workflow inventory | 15/15 ранее перечислены | 100% перечисление; глубокий аудит не завершён |
| Open PR inventory | 23 в предыдущем live snapshot | 100% только для того snapshot; пересчитать перед новым отчётом |
| Ruleset read | Ruleset #30273547 прочитан | Выполнено для найденного repository ruleset |
| Required-check design | 3 required contexts; integrity workflow имеет PR path filter | Риск конфигурации подтверждён |
| Semantic review всех файлов | Не завершён | UNKNOWN |
| Import/reference graph | Не построен полностью | UNKNOWN |
| Полный аудит diff всех PR | Не завершён | UNKNOWN |
| Все тесты на актуальном main | В этом сеансе не запускались | UNKNOWN |
| Runtime / recovery / distributed chaos | Не испытаны в этом сеансе | UNKNOWN |
| Production film acceptance | Независимые доказательства конечного master не проверялись | UNKNOWN |

Проценты инвентаризации не равны процентам готовности продукта. Предыдущий показатель 66,7% относится только к ограниченному внутреннему hygiene checklist и не является сертификацией GitHub.

## Новые требования к качеству аудита

Каждая находка должна содержать:
- ID и severity;
- точный путь/строку или GitHub API объект;
- commit SHA, к которому относится наблюдение;
- метод проверки и воспроизводимый сценарий;
- влияние и confidence;
- исправление с минимальным diff;
- тест, который предотвращает регрессию;
- фактический результат проверки;
- статус: `CONFIRMED`, `LIKELY`, `UNKNOWN`, `NOT_APPLICABLE`.

Для статусов CI различать `SUCCESS`, `FAILURE`, `SKIPPED_SUCCESS`, `QUEUED/PENDING`, `ABSENT_REQUIRED_CONTEXT`. Пропущенный job внутри запущенного workflow нельзя смешивать с workflow, который не запустился из-за фильтра. Отсутствие check-run нельзя называть проваленным тестом.

## Следующая последовательность работ

1. Повторно получить PR #54 head и check-runs, убедиться в совпадении SHA.
2. Построить trigger/permission/context matrix всех 15 workflows.
3. Получить актуальный список открытых PR и changed-files каждого PR; построить overlap/dependency matrix.
4. Построить импортно-ссылочный граф Python, YAML, JSON, shell, workflow expressions, entry points, dynamic imports, subprocess, config refs и внешних контрактов.
5. Запустить выборочные тесты только в изолированном контексте; фиксировать команду, SHA, exit code и артефакты.
6. Подготовить минимальные отдельные PR для подтверждённых дефектов; автоматическое слияние запрещено.
7. Только после карты совместимости проектировать перемещение файлов и изменение импортов.

**Граница доказательств:** запись фиксирует чтение GitHub API и файлов конфигурации. Она не заявляет, что исправление уже внесено, что все PR разобраны, что тесты прошли или что GENESIS готов к production.


---

# Журнал продолжения аудита — 2026-12-24: PR #55 и актуализация CI-находки

## Новые факты, проверенные в GitHub

Проверка текущего списка открытых PR показала **23 открытых PR**, включая ранее не отражённый в исходном перечне PR **#55**:

- PR #55: https://github.com/genesis-engine-project/genesis/pull/55
- Заголовок: `ci: emit required integrity check on every pull request`
- Ветка: `fix/required-integrity-check-pr-emission`
- Head SHA: `f86b4848698728b707bca01e1f97a7aae12993ed0e4905d027eabea4ffa1d44c`
- Base SHA: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`
- Изменено два файла: `.github/workflows/integrity-contracts.yml`, `test_integrity_law_document.py`.

## Уточнение R-02 / CI required context

На `main` в `.github/workflows/integrity-contracts.yml` всё ещё присутствует workflow-level `pull_request.paths`. Workflow требует статус `integrity-contracts` согласно ранее прочитанному Ruleset `main-stream0-gate`. Это конфигурационный риск: при несовпадении изменённых путей workflow может не стартовать и требуемый check context не появится.

**Новый PR #55 предлагает прямое безопасное исправление:** удалить path filter именно у `pull_request`, оставить push path filter, запускать требуемую integrity suite на каждом PR и добавить timeout 10 минут. Тест в `test_integrity_law_document.py` допускает два варианта: полное покрытие required paths либо отсутствие PR-level paths filter.

На точном PR #55 head SHA GitHub Actions вернули:
- `GENESIS integrity contracts`: completed / success;
- `А ПОЧЕМУ? — agent PR gate`: completed / success.

Это подтверждает успешность указанных workflow runs на PR #55 head. Это **не подтверждает**, что PR #55 уже слит, что исправление присутствует на `main`, или что все три required contexts проверены на этом SHA. PR #55 на момент проверки оставался open.

**Изменение статуса находки:** исправление предложено и проверено частично в открытом PR; дефект на `main` остаётся до merge и последующей проверки. Не создавать дублирующий PR на ту же проблему. Следующий шаг — проверить полный набор required contexts и mergeability на точном head SHA, затем дождаться независимого review и решения владельца репозитория.

## PR #54 — текущая точка долговременного аудита

Этот журнал обновляется в ветке `audit/repository-assessment-2026-12-24` и существующем PR #54. Не создавать отдельные PDF/DOCX/XLSX или конкурирующие отчёты. Следующие сессии должны продолжать этот же Markdown-файл и PR.

## Уточнение процентов

- Открытые PR: **23** на момент текущего запроса (перечислены через GitHub search; список меняется).
- PR inventory: 23/23 перечислены в этом срезе; содержательный аудит всех 23 diff не завершён.
- CI finding: 1 подтверждённая конфигурационная проблема на main; 1 открытый PR #55 предлагает исправление; merge не подтверждён.
- Готовность GENESIS: **UNKNOWN**. Ни процент инвентаризации, ни число открытых PR, ни успешные workflow одного PR не являются процентом производственной готовности.

## Практическое уточнение к рекомендациям GitHub

Не следует вводить в отчёт формулировку «GitHub требует CONTRIBUTING.md / CODE_OF_CONDUCT.md / SUPPORT.md». Это полезные community-health документы и элементы зрелого репозитория, но не универсальные обязательные требования для каждого репозитория. Требования merge governance задаются фактическими Rulesets/branch protection, а не наличием этих файлов.

Также не добавлять фиктивных CODEOWNERS. Владельцами могут быть только существующие GitHub users/teams с необходимыми правами. Текущий `CODEOWNERS` на main содержит единственную запись `* @rtynbirf`; отдельные владельцы подсистем должны появляться только после подтверждения реальных ответственных.

## Источники GitHub Docs, сверенные для этой записи

- Required checks и пропущенные workflow: https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks
- Workflow path filters: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- Ruleset PR reviews / required checks: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- CODEOWNERS: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners

## Что выполнено именно в этой сессии

| Действие | Результат |
|---|---|
| Повторный live-поиск открытых PR | 23 PR обнаружены |
| Чтение README.md на main | Устаревший заголовок GENESIS v0.5 и паспорт 343 файла подтверждены |
| Чтение integrity-contracts.yml на main | PR-level paths filter подтверждён |
| Чтение CODEOWNERS на main | `* @rtynbirf` подтверждено |
| Чтение SECURITY.md на main | Документ есть; содержание ориентировано на историческую идентичность v05 |
| Анализ PR #55 diff | Два файла; proposed fix изучен |
| Проверка Actions на точном PR #55 head | Два перечисленных workflow завершились success |
| Изменение main / merge PR / изменение Rulesets | Не выполнялось |
| Полный анализ всех PR / всех workflows / всех исходников | Не выполнен; UNKNOWN |

**Следующий технический шаг:** не дублировать PR #55; дождаться/проверить его review и полный набор required checks, затем продолжить матрицу всех 15 workflows и аудит PR в цепочке Runtime → Recovery → Retry → Fencing → Witness.

---

## Журнал продолжения аудита — повторная проверка GitHub и CI (2026-12-24)

### Снимок PR #54 и дерева main

Повторное чтение GitHub API исправляет более раннюю неточность в этом отчёте: текущий PR #54 имеет **35 коммитов**, **1 изменённый файл**, **2 339 additions**, **0 deletions**; HEAD на момент этой проверки:
`4458e400d64d7d57dfd9d90505255d3baff836563dbe847c3583c61ed7d6cb04`.
PR остаётся OPEN, Draft, base `main`, не merged. Следовательно, изменения отчёта ещё не находятся в `main`.

Рекурсивное дерево `main` содержит 1 274 entries и `truncated=false`. Это число включает tree entries и не должно обозначаться как точное количество файлов.

На точном HEAD PR #54:
- `selftest`: SUCCESS;
- `genesis`: SUCCESS;
- `agent-pr-gate`: SKIPPED;
- `integrity-contracts`: check-run отсутствует.

У PR #54 сохраняется CI-блокер в его собственном HEAD. Нельзя описывать PR #54 как полностью прошедший обязательные проверки.

### Новый результат: PR #55 исправляет root cause required check

Обнаружен и изучен PR #55: [ci: emit required integrity check on every pull request](https://github.com/genesis-engine-project/genesis/pull/55).

Его HEAD:
`f86b4848698728b707bca01e1f97a7aae12993ed0e4905d027eabea4ffa1d44c`.

Изменение:
- убран только workflow-level `pull_request.paths` filter, из-за которого docs-only PR не запускал обязательный workflow;
- сохранён `push.paths` filter;
- сохранены тестовые команды и SHA-pinned Actions;
- добавлен timeout 10 минут;
- обновлён structural contract test, чтобы принимать unfiltered PR trigger.

Независимо прочитанные check-runs точного HEAD PR #55:
- `integrity-contracts`: SUCCESS (PR event);
- `selftest`: SUCCESS;
- `genesis`: SUCCESS;
- `agent-pr-gate`: SKIPPED;
- дополнительный push `integrity-contracts`: SUCCESS.

Это подтверждает, что исправление действительно заставляет обязательный `integrity-contracts` check появляться на PR, включая документационные изменения. PR #55 открыт, не merged; следовательно, исправление ещё не стало частью `main`. Для PR #54 проверка должна быть повторена после попадания исправления в его базовую ветку либо после актуального тестового прогона на соответствующем SHA.

**Обновлённый статус GH-58:** ROOT CAUSE IDENTIFIED; FIX PROPOSED AND EXACT-HEAD CHECKS PASS ON PR #55; MERGE/MAIN INTEGRATION NOT YET VERIFIED. Не закрывать дефект как полностью устранённый до merge и проверки на PR #54/main.

### README: уточнение прежнего вывода

README на `main` действительно всё ещё начинается с `GENESIS v0.5 — Operator Genesis` и показывает паспорт `343 files / 29 folders / 188 commits / 2026-12-16`. Но README не является пустым или исключительно старым: далее он описывает развитие до v0.9 и Creative Discovery v0.10, тестовые команды и ограничения реализации.

Поэтому точная формулировка дефекта GH-59: **несогласованность идентичности/паспорта и актуального технического содержания**, а не «README целиком устарел». Требуется:
1. привести заголовок и краткое позиционирование в соответствие с текущим состоянием Engine;
2. пересчитать паспорт из фактического `main` автоматическим скриптом либо убрать недостоверные счётчики;
3. сохранить исторические сведения о v0.5 как lineage, не выдавая их за актуальную версию всего проекта;
4. проверить команды запуска и тесты в чистом окружении;
5. явно маркировать экспериментальные, fixture-only и production-proven возможности.

README описывает реальные тесты и демо, включая real-media fixture pipeline и визуальный QA v0.9. Это существенно больше, чем просто архитектурный эскиз. Однако fixture/test прогон не равен доказательству принятого production film master с реальными творческими материалами, голосами, музыкой, SFX и continuity. Этот критерий остаётся NOT PROVEN до предъявления конкретного конечного master и независимого acceptance evidence.

### Уточнение процентов

Не менять 66,7% (10/15) на общий процент. Это только ранее посчитанный ограниченный hygiene checklist; в текущей проверке его знаменатель и все 15 критериев заново не пересчитывались.

Текущая доказательная картина по направлениям:
- Required integrity check root cause: **причина установлена**; fix на PR #55 проходит exact-head checks, но ещё не интегрирован в main.
- README: проблема подтверждена; содержимое частично актуально, паспорт/идентичность расходятся.
- Runtime/media pipeline: в README описаны реализованные версии и тестовые механизмы v0.6–v0.10; production acceptance конечного фильма не подтверждён.
- Полный аудит всех исходников, workflows, security settings, dependency graph и всех PR: **не завершён**.
- Полная готовность GENESIS: **UNKNOWN**; процент не рассчитывать до инвентаризации применимых критериев и evidence.

### Новая очередь проверок

1. PR #55: независимый review, required review/CODEOWNERS и merge readiness; не менять ruleset.
2. После merge PR #55: проверить PR #54 и docs-only контрольный PR на появление всех required contexts.
3. Проверить PR #53 и всю матрицу событий: docs-only, source-only, integrity-only, workflow-only, dependency-only, mixed, fork PR, merge queue (если включена).
4. Актуализировать README и паспорт с автоматической проверкой drift.
5. Инвентаризировать все workflows, их триггеры, permissions, secrets exposure, pinned actions и обязательные contexts.
6. Сопоставить README claims с тестами/кодом/реальными артефактами, отдельно отмечая fixture, demo и production evidence.
7. Продолжить архитектурный аудит цепочки Runtime → Recovery → Retry → Fencing → Witness и конечной приёмки фильма.

**Правило точности:** GitHub показывает несколько состояний на разных SHA и событиях. SUCCESS на PR #55 не означает, что PR #54 прошёл тот же check; SKIPPED не приравнивается к PASS; mergeability API не доказывает удовлетворение всех правил review.


---

# Журнал продолжения аудита — повторная live-проверка GitHub

Дата среза: 2026-12-24. Проверки выполнены через GitHub connector по API; изменения внесены только в audit branch.

## 1. Репозиторий и PR inventory

- Репозиторий: `genesis-engine-project/genesis`, публичный, default branch `main`.
- Подключённая GitHub identity имеет repository permissions: admin/maintain/push/pull = true. Это подтверждает доступ текущей интеграции, но не является аудитом прав всех участников.
- Повторный поиск `is:open` вернул **23 открытых PR**.
- PR #54 остаётся open, base `main`, head `4458e400d64d7d57dfd9d90505255d3baff836563dbe847c3583c61ed7d6cb04`, GitHub сообщает `mergeable=true`.
- PR #54 меняет только `docs/REPOSITORY_AUDIT_2026-12-24.md`.
- Список review submissions PR #54 пуст на момент запроса. Это означает, что review submission не найден; не следует подменять этим утверждение об отсутствии всех возможных обсуждений или проверок.
- На head SHA PR #54 найден один workflow run: `А ПОЧЕМУ? — agent PR gate`, completed/success. Это не полный набор required checks и не доказывает прохождение всех проверок Ruleset.

## 2. PR #55 — подтверждение состояния и точных доказательств

PR #55 всё ещё open, base `main`, head SHA:
`f86b4848698728b707bca01e1f97a7aae12993ed0e4905d027eabea4ffa1d44c`.

Изменены ровно два файла:
- `.github/workflows/integrity-contracts.yml`
- `test_integrity_law_document.py`

На точном head SHA через Actions API найдены два workflow runs:
- `GENESIS integrity contracts`: completed / success;
- `А ПОЧЕМУ? — agent PR gate`: completed / success.

Это проверяет предлагаемый PR change на двух видимых workflow. Это не подтверждает merge, полный набор Ruleset contexts или прохождение тестов на `main`.

## 3. PR #53 — уточнение, чтобы не спутать с PR #55

PR #53 остаётся open; head SHA:
`c6a1b4cc9e13db4990ec10b87ba7b4afd1e69a61b065fa113f0dfd6d5799c4e3`.

Изменены:
- `.github/workflows/aaps-cycle-registry.yml`
- `.github/workflows/aaps-genesis-integration.yml`

Patch добавляет недостающие пути в PR-фильтры этих двух AAPS workflows:
- `AAPS/architecture/cycle_artifact_coverage.v0.1.0.json`;
- `AAPS/integrations/commons_taskgraph_adapter.py`;
- `AAPS/integrations/commons-requirements.txt`.

PR #53 и PR #55 решают **разные** path-filter issues. #53 дополняет coverage отдельных workflow; #55 убирает PR-level path filter у required `integrity-contracts` workflow. Не закрывать и не объединять их как дубликаты без отдельного анализа.

## 4. Подтверждённые замечания и уровень доказательств

| ID | Наблюдение | Статус | Приоритет |
|---|---|---|---|
| GH-CI-01 | На main `integrity-contracts` workflow имеет PR-level `paths`, способный не эмитировать required check для нерелевантных по фильтру PR | CONFIRMED (конфигурация); влияние зависит от реального Ruleset context | P0 |
| GH-CI-02 | PR #55 предлагает запускать required integrity workflow на каждом PR; два runs на его head успешны | CONFIRMED (предложение и runs), NOT MERGED | P0 |
| GH-CI-03 | PR #53 добавляет пути в два AAPS workflow filters | CONFIRMED (diff), фактическая достаточность path coverage ещё не проверена | P1 |
| GH-GOV-01 | PR #54 не имеет review submissions в ответе API; на его head виден только один успешный workflow run | CONFIRMED (ответы API на момент среза) | P1 |
| DOC-01 | README на main по-прежнему идентифицирует проект как GENESIS v0.5, ссылается на genesis-v05 и содержит snapshot 343 files / 29 dirs / 188 commits | CONFIRMED (содержимое файла); актуальность snapshot относительно текущего дерева не пересчитывалась в этом шаге | P1 |

## 5. README / документация: конкретное предложение

Не переписывать README целиком до сверки фактических entry points. Минимальный план:
1. В верхней части README обозначить canonical repository `genesis-engine-project/genesis` и текущий release/version только если он подтверждён tag/release metadata.
2. Устаревший паспорт `343 files / 29 dirs / 188 commits` либо удалить, либо явно пометить как исторический snapshot с датой и ссылкой на архив/источник.
3. Разделить историю `genesis-v05` и актуальный GENESIS Engine: исторические ссылки оставить в разделе lineage/migration, не выдавать их за текущий canonical source.
4. Переписать quickstart только после запуска инструкций на чистом окружении и фиксации точных команд, Python version и lock/dependency source.
5. Добавить таблицу «capability → implementation → tests → latest evidence SHA → maturity»; неизвестное помечать UNKNOWN.

## 6. Ограничения этой проверки

- Поиск PR перечислил 23 открытых PR, но не выполнен полный diff audit каждого из 23.
- Не получен полный перечень 15 workflow файлов в этом шаге; поэтому матрица workflow triggers/permissions/secrets остаётся незавершённой.
- GitHub Ruleset configuration не подтверждена прямым чтением настроек в этом шаге. Ссылка/упоминание Ruleset в предыдущей записи не заменяет свежего read-back.
- Не выполнялся полный исходный код census, импортный граф, тестовый прогон на локальном checkout, SBOM, CodeQL или secret scan.
- Production readiness и общий процент готовности остаются **UNKNOWN**.

## 7. Методика процентов

Не выводить «готовность GENESIS» из количества PR или файлов. В текущем аудите допустимо показывать только измеряемые доли с явным знаменателем:
- PR inventory: 23/23 найдено в текущем search result; содержательный аудит PR — не 23/23.
- PR #53/#55 diff: 2/2 рассмотрены в рамках текущего узкого CI follow-up.
- PR #54 head: 1 workflow run найден; required-check coverage UNKNOWN.
- Workflow inventory: 0/15 полностью проверены в рамках этой сессии; отдельные workflow прочитаны, но полная матрица не создана.
- Полный code/import census: UNKNOWN.
- Tests on current main HEAD: UNKNOWN.
- Production acceptance: UNKNOWN.

## 8. GitHub Docs: применённые правила

Официальная документация подтверждает:
- workflow, пропущенный из-за `paths` фильтра, может оставить check в Pending и блокировать merge;
- required status checks должны быть успешно пройдены до merge;
- job, пропущенный через условие внутри уже запущенного workflow, имеет иное поведение, чем workflow, который не запустился из-за trigger filter.

Источники:
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets

## 9. Следующий шаг

1. Получить актуальный полный набор required contexts из фактического Ruleset/branch protection UI/API, а не из YAML.
2. Для PR #55 сопоставить все required contexts с runs на одном и том же head SHA; проверить review/approval requirements.
3. Получить полный список workflow YAML с default branch и построить матрицу event → filters → permissions → secrets → required context.
4. Разобрать изменённые пути и diff PR #28, #35, #38–#52; построить overlap/dependency matrix.
5. Продолжить source/import census через checkout или tree/blob API; в текущей интеграции нет подтверждённого полного рекурсивного tree результата в этой сессии.

**Не выполнены:** merge PR, изменение main, изменение Rulesets, удаление файлов, массовое перемещение, автоматическое закрытие PR.


---

# Live continuation — 2026-12-24: exact-head CI evidence refresh

This entry supersedes earlier ambiguous summaries where the workflow-run display name was treated as if it were the job name. The job-level evidence below was fetched directly from GitHub Actions for the exact PR head SHAs.

## PR #53 — GH-23 path-filter correction

- State: OPEN / Draft / not merged.
- Branch: `fix/gh23-pr-path-filters`.
- Exact head: `c6a1b4cc9e13db4990ec10b87ba7b4afd1e69a61b065fa113f0dfd6d5799c4e3`.
- Changed files: `.github/workflows/aaps-genesis-integration.yml`, `.github/workflows/aaps-cycle-registry.yml`.
- Exact-head runs:
  - Run [51426428158](https://github.com/genesis-engine-project/genesis/actions/runs/51426428158): job `validate-reconstruction` — SUCCESS; registry identity/fingerprint checks, registry regression tests, EP001–EP003 coverage validation and coverage regression tests all passed.
  - Run [51426428165](https://github.com/genesis-engine-project/genesis/actions/runs/51426428165): job `genesis-read-only-contract` — SUCCESS; integration tests, pinned COMMONS adapter smoke test, manifest normalization/evidence verification, AAPS snapshot build and artifact publication all passed.
  - Run [51426428164](https://github.com/genesis-engine-project/genesis/actions/runs/51426428164): `agent-pr-gate` — SUCCESS.
- Conclusion: the two intended path-filter workflows and the agent gate ran successfully on the exact head. GH-23 is **validated in the PR**, but not present on `main` until the PR is merged. No merge performed.

## PR #55 — GH-58 required-check emission correction

- State: OPEN / Ready for review / not merged.
- Branch: `fix/required-integrity-check-pr-emission`.
- Exact head: `f86b4848698728b707bca01e1f97a7aae12993ed0e4905d027eabea4ffa1d44c`.
- Changed files: `.github/workflows/integrity-contracts.yml`, `test_integrity_law_document.py`.
- Exact-head jobs:
  - Run [51536473785](https://github.com/genesis-engine-project/genesis/actions/runs/51536473785): `integrity-contracts` — SUCCESS; compile, executable integrity/criteria registry tests, normative law/constitution tests, independent Witness regression tests and GENESIS-loop integrity test all passed.
  - Run [51536473720](https://github.com/genesis-engine-project/genesis/actions/runs/51536473720): `selftest` — SUCCESS; agent-gate unit tests, docs validator tests and C1–C6 acceptance tests passed. The same workflow run also contains job `agent-pr-gate` — SKIPPED by its existing branch condition for `fix/*`.
- Correction to prior wording: run 51536473720 is named as the agent PR gate workflow, but its successful job is `selftest`; its separate `agent-pr-gate` job is skipped. Do not describe the whole workflow run as a successful `agent-pr-gate` job.
- The skipped required job is treated as successful by GitHub's required-check semantics, but it is not evidence that the gate's substantive job executed on this branch. Retain this distinction in all future reports.
- Conclusion: integrity-contracts and selftest pass on the exact PR head; agent-pr-gate is skipped by branch condition. PR #55 remains unmerged, so the defect on `main` is not yet closed. Do not weaken rulesets or bypass review.

## PR #41 — tracked-Python dependency graph: scope correction

- Exact PR head: `8a41d508de5e2c1b108a047bf49891e2b5d00c47f1c0ce0b0299fad7ed230228`.
- PR-triggered run [51265348504](https://github.com/genesis-engine-project/genesis/actions/runs/51265348504): job `discover` — SUCCESS for unit tests of the static dependency analyzer; the full owner-wide scan and artifact upload steps were SKIPPED on the PR event.
- PR-triggered run [51265348646](https://github.com/genesis-engine-project/genesis/actions/runs/51265348646): `agent-pr-gate` — SUCCESS and `selftest` — SUCCESS.
- The full owner-wide scan evidence cited by PR #41 is a separate dedicated run [51262584612](https://github.com/genesis-engine-project/genesis/actions/runs/51262584612) on code SHA `f9a238597aa6343df3bfe6ed86cb4e8e25f023fabb0525a0033696b47f9a8b77`, not the PR-triggered run above. Keep those evidence identities separate.
- Conclusion: PR-triggered tests and gate pass; the PR-event job did not repeat the 92-repository scan. The bounded static Python scan has separate exact-code evidence. This does not constitute a complete runtime dependency graph or a full audit of all PR #41 changes.

## Current implementation state

| Work item | Current evidence | Status on `main` |
|---|---|---|
| GH-23 path-filter fixes | Both targeted workflows + agent gate pass on PR #53 exact head | NOT MERGED |
| GH-58 required integrity context emission | integrity-contracts + selftest pass on PR #55 exact head; agent-pr-gate job skipped by branch condition | NOT MERGED |
| PR #41 tracked-Python graph | PR tests/gates pass; separate full scan evidence exists | NOT MERGED |
| Repository-wide semantic/runtime audit | Not established by these checks | UNKNOWN |
| Production master acceptance | Not established by these checks | UNKNOWN |

## Next execution order

1. Reconcile PR #53 and #55 with the active ruleset's exact required contexts and independent review state; do not merge automatically.
2. Continue the 15-workflow matrix: triggers × changed paths × required contexts × permissions × timeout × concurrency × cancellation safety.
3. For each missing timeout/concurrency policy, classify job semantics before changing it; never apply blanket cancellation to non-idempotent or publication steps.
4. Review PR #41 changed-file diff and its source graph boundaries; keep static graph, runtime graph, and full capability review as separate claims.
5. Keep all findings, corrections, evidence links and implementation decisions in this same repository journal and existing PR #54. Do not create a parallel report or export.

---

# Дополнение: подробный технический аудит и журнал доказательств

Ниже интегрирован материал ранее созданного аудита. Это часть единого документа, не отдельный параллельный отчёт.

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

---

# Дополнение: история первоначального аудита и последующих проверок

Ниже сохранён первоначальный аудиторский материал и журнал последующих проверок PR/CI. Исторические снимки помечены датой и SHA; при расхождении приоритет имеет более новый exact-HEAD evidence.

# GENESIS Engine — Repository Audit 2026-12-24

**Версия отчёта:** 0.8.0 (evidence updates 0.3–0.8; governance scope и repository organization)  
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


---

## 14. Evidence update 0.5 — full workflow pass and GitHub repository order plan (2026-12-24)

### 14.1 Scope and evidence boundary

This pass re-read all 15 workflow files currently on `main`, the complete `.github/dependabot.yml`, the active repository ruleset and the current audit PR metadata. It did not execute workflows or change `main`.

- Workflow files inspected: **15/15**.
- `uses:` references: all inspected references are full 40-character commit SHAs. This verifies pin format, not that every SHA was independently checked against the publisher's canonical repository or that transitive dependencies are locked.
- Dangerous privileged triggers: no `pull_request_target` or `workflow_run` trigger was found in the 15 workflow files.
- Current active ruleset: `main-stream0-gate`, ID `30273547`, applies to `refs/heads/main`, active, no bypass actor, strict required checks; required contexts are `agent-pr-gate`, `selftest`, `integrity-contracts`. Non-fast-forward updates and branch deletion are blocked.
- The ruleset does not currently declare a merge-queue rule. Therefore absence of `merge_group` events is not recorded as a defect in the current configuration.
- The GitHub API surface available to this audit did not expose repository-level Actions/security settings. Dependabot alerts, secret scanning, push protection, code scanning, private vulnerability reporting, allowed Actions policy and default token permissions remain **UNKNOWN**, not PASS or FAIL.

### 14.2 GH-09 — repository security-feature enablement is not evidenced

The presence of `SECURITY.md`, `.github/dependabot.yml` and workflow files does not prove that GitHub security features are enabled. GitHub's current repository guidance recommends, at minimum for public repositories, Dependabot alerts, secret scanning, push protection and code scanning; it also recommends considering private vulnerability reporting.

**Required verification in repository Settings → Security / Code security and analysis:**
1. Record enabled/disabled/unavailable state for Dependabot alerts.
2. Record secret scanning and push protection state, including any exclusions.
3. Record code scanning configuration and the latest completed scan result.
4. Verify whether private vulnerability reporting is enabled and test that the documented reporting route is real.
5. Record Actions allowed-policy and default `GITHUB_TOKEN` permission settings.
6. Store a dated, redacted settings evidence record; never put secret values or sensitive tokens in the audit.

Until those settings are observed, the report must not claim that these protections are active.

### 14.3 GH-10 — workflow dependency update policy has deliberate major-version blind spots

The Dependabot file currently configures only the `github-actions` ecosystem, weekly. It explicitly ignores major-version updates for `actions/checkout`, `actions/upload-artifact` and `actions/setup-python`. The current inspected Python dependency file is `AAPS/integrations/commons-requirements.txt`, containing one direct Git dependency pinned to a commit. No root `requirements.txt` or `pyproject.toml` was found in the inspected paths.

This is not a defect merely because no pip ecosystem is configured: the current dependency manifest is narrow and Git-pinned. The risk is that ignored major updates can remain frozen indefinitely unless a separate compatibility review exists.

**Required remediation:**
- Keep full-SHA action pinning.
- Add a documented periodic compatibility lane for ignored major updates; test candidates on a non-protected branch and record the reason for accept/defer/reject.
- Consider a workflow dependency lockfile where supported and practical.
- Add a Dependabot `pip` update entry only when a maintained pip requirements/pyproject manifest with index-resolved packages exists; do not create a meaningless ecosystem entry.
- Add a dependency inventory with direct/transitive status, source URL, immutable version/commit, license, update owner and last verification date.

### 14.4 GH-11 — job time limits are not consistently declared

Only a small subset of the inspected workflows declares an explicit job-level `timeout-minutes`; several long test/validation workflows rely on GitHub-hosted runner defaults. A default timeout prevents infinite execution, but it can still allow a stuck or unexpectedly slow job to consume far more time than its intended role.

**Required remediation:** assign explicit, evidence-based `timeout-minutes` to every job. Use shorter bounds for syntax/unit/contract checks and separately justified bounds for integration/media tests. A timeout must not be used to hide flaky or slow tests: record the expected runtime distribution and surface timeout as a failure.

This is a reliability/cost hygiene gap, not a confirmed exploitable vulnerability.

### 14.5 GH-12 — checkout credential persistence should be explicit

Most inspected `actions/checkout` steps do not set `persist-credentials: false`; at least one production workflow already does. By default, checkout configures the token for subsequent Git operations in the workspace. Read-only token scopes reduce the impact, but steps that do not need authenticated Git operations should not retain credentials unnecessarily.

**Required remediation:** set `persist-credentials: false` on read-only jobs unless a later step demonstrably needs authenticated Git access. For jobs that do need writes, isolate the write operation and use a narrowly scoped token only at that step. This is hardening guidance, not evidence that a token was leaked.

### 14.6 Workflow trigger coverage and event behavior — verified distinctions

The 15 workflows have different purposes and should not all be forced into identical triggers:
- Some domain-specific workflows use `pull_request.paths` intentionally to avoid irrelevant test runs.
- The globally required `integrity-contracts` check is different: its path filter can prevent the required context from being created for unrelated PRs. That remains P0 and must be fixed with an always-emitted required check or an always-running wrapper job.
- `agent-pr-gate` contains a branch-prefix condition for `agent/*` and `review/*`; its conditional job may be skipped on other branches. Keep the distinction between the unconditional `selftest` and conditional `agent-pr-gate` explicit in ruleset/check-name testing.
- `source-account-audit.yml` has workflow-level `contents: write`, a manual dispatch trigger without a branch restriction, and a publication step that writes generated audit output back to the triggering branch. This sharpens GH-06: manual dispatch can target a ref other than the intended dedicated audit branch. Restrict publication to a dedicated branch/PR and move write permission to the publication job only.
- `pentad.yml` has workflow-level `contents: write` and is designed to append the canonical `dm/` journal on `main`. Its append-only semantics, overlap behavior, retry/idempotency and interaction with the active ruleset require a documented operational test; do not assume the write token can bypass branch governance.
- No `pull_request_target` or `workflow_run` event was found in the inspected set, so the specific privileged-untrusted-checkout failure mode was not observed.

### 14.7 New repository order plan — what to change and where

The goal is not to force GENESIS into a vendor's source tree. It is to make the repository legible and operable through GitHub's own discovery and collaboration surfaces while preserving the project's existing domain boundaries.

**Target repository entry points (recommended layout):**

```text
/
├── README.md
├── LICENSE
├── CITATION.cff
├── SECURITY.md
├── CONTRIBUTING.md
├── SUPPORT.md
├── CODE_OF_CONDUCT.md        # only if an enforceable process is adopted
├── CODEOWNERS                # optional only if chosen as the sole canonical location;
│                             # current canonical location remains .github/CODEOWNERS
├── .github/
│   ├── CODEOWNERS            # retain this as the one effective ownership file
│   ├── PULL_REQUEST_TEMPLATE.md
│   ├── ISSUE_TEMPLATE/
│   │   ├── config.yml
│   │   ├── bug_report.yml
│   │   ├── feature_request.yml
│   │   ├── production_qa_failure.yml
│   │   └── documentation_architecture.yml
│   └── workflows/
├── docs/
│   ├── README.md             # navigation map, not a duplicate manual
│   ├── architecture/
│   ├── assurance/
│   ├── decisions/
│   ├── engineering/
│   ├── governance/
│   ├── migration/
│   ├── principles/
│   ├── provenance/
│   └── security/
└── [existing source, tests, production assets and domain directories]
```

This is a target for contributor-facing documentation and navigation, not an authorization to relocate all current root-level code. The optional CODE_OF_CONDUCT file is not a universal technical GitHub requirement; adopt it only with a real response/enforcement owner. The root CODEOWNERS alternative above is shown only as a supported location; for this repository, retain `.github/CODEOWNERS` and remove the ignored root duplicate only in a dedicated reviewed PR.

**Concrete remediation order:**

1. **P0 — required check liveness:** repair `integrity-contracts` and add a governance test that reads the active ruleset and verifies all required contexts are emitted for representative PR paths/branches.
2. **P0 — fail-closed scanner:** change the discovery scanner's process exit condition to reflect overall PASS only; add regressions for mixed PASS/PARTIAL/UNKNOWN/FAIL while preserving its JSON evidence output.
3. **P1 — write-capable workflows:** split read and publish jobs in `source-account-audit.yml`; constrain the publishing ref; reduce token scopes. Test `pentad` concurrency, append idempotency and ruleset interaction.
4. **P1 — security settings evidence:** verify the GitHub security features listed in §14.2 and align `SECURITY.md` with the actual private reporting channel.
5. **P1 — public project identity:** rewrite the first screen of README around current GENESIS Engine identity, purpose, status, quickstart and navigation. Keep legacy v0.5 material as clearly labelled history/migration content.
6. **P1 — reproducible contributor path:** add `CONTRIBUTING.md` with clean clone/setup/smoke/full-test commands and evidence rules; verify every command in a clean environment before publishing.
7. **P1 — GitHub interaction templates:** add issue forms and PR template with reproduction, expected/actual result, commit/run IDs, evidence, impact, acceptance criteria, test status and rollback/security impact.
8. **P1 — support and security policy:** add `SUPPORT.md`; refresh `SECURITY.md`; adopt a Code of Conduct only with enforceable ownership.
9. **P1 — documentation navigation and ownership:** add `docs/README.md`; keep one effective `.github/CODEOWNERS`; validate patterns and owner permissions.
10. **P2 — automation hardening:** add explicit job timeouts, disable checkout credential persistence where unnecessary, periodically review ignored action major versions and retain provenance for pins.
11. **P2 — repository map before cleanup:** generate a machine-readable inventory for all tracked paths: kind, domain, lifecycle, owner, imports/references, workflow references, tests, generated/source-of-truth status, binary size/license/provenance and retention rationale.
12. **P2 — controlled restructuring:** only after the inventory, propose one bounded move at a time with import/path/link checks, compatibility shims where needed, before/after tree evidence and rollback plan. Do not bulk-move files or delete historical artifacts.
13. **P2 — production acceptance:** keep repository hygiene separate from the real-film gate; prove a reproducible run and independently inspect the final audio/video master.

### 14.8 What is done / not done — updated measurable status

- Workflow inspection: **15/15 files reviewed** in this pass.
- Full-SHA pin format: **all inspected `uses:` references satisfy the 40-character SHA format**; publisher provenance and transitive lock remain not fully established.
- Active ruleset: **1/1 current main ruleset verified** with three required contexts and no bypass.
- Privileged trigger scan: **0 occurrences** of `pull_request_target` and `workflow_run` in the 15 inspected workflows.
- Repository security feature enablement: **UNKNOWN** because repository Settings evidence was not available through the inspected API surface.
- Dependabot: Actions ecosystem configured; major updates for three core actions explicitly ignored; Python ecosystem not configured. No unsupported claim of active alerts/security updates is made.
- Workflow timeouts and checkout credential persistence: not consistently hardened; see GH-11/GH-12.
- Repository-facing hygiene baseline remains **6/15 = 40.0%** under the same local 15-control rubric from §12.7. No score increase is claimed because this pass added evidence and remediation detail, not the missing repository files or fixes.
- Current audit PR #54 is open and Draft. Before this update, the audit branch was 5 commits ahead and 0 behind `main`, with exactly one changed file (`docs/REPOSITORY_AUDIT_2026-12-24.md`). Latest exact-head workflow lookup returned only `А ПОЧЕМУ? — agent PR gate` SUCCESS; the other required contexts are not evidenced as passing for that exact SHA.
- `main` was not modified. No source code, workflow, settings, or repository structure was changed by this audit update.

**Updated verdict 0.5:** the repository has a real baseline of GitHub governance and automation, but it is not yet orderly enough at its public entry points, contributor workflow, security-settings evidence, required-check liveness and automation privilege boundaries. The right remediation is staged: repair merge gates and write scopes first, then improve discoverability and contributor interfaces, then inventory and selectively reorganize. Do not treat the repository tree as a cosmetic cleanup project; every move must preserve dependency, provenance and production continuity.

### 14.9 Current external orientation sources

- GitHub repository best practices (README, repository security features, branching, LFS): https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- GitHub contribution guidelines and supported locations: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors
- GitHub secure use of Actions (least privilege, untrusted code, action pinning): https://docs.github.com/en/actions/reference/security/secure-use
- GitHub `pull_request_target` threat model: https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target

These sources orient the GitHub-facing repository controls only; they do not prescribe GENESIS creative or production architecture.


---

## 15. Evidence update 0.6 — main-branch governance gap and concrete repository layout findings (2026-12-24)

### 15.1 GH-13 — active main ruleset does not require pull requests or reviews

A fresh read of ruleset `30273547` confirms its complete rule list:
- block non-fast-forward updates;
- block branch deletion;
- require status checks `agent-pr-gate`, `selftest`, `integrity-contracts`, with strict checks enabled.

The ruleset does **not** contain a pull-request requirement, required approving-review count, required code-owner review, required conversation resolution, signed-commit requirement or linear-history requirement. The previously confirmed no-bypass setting does not compensate for absent rules.

**Impact:** the configuration requires checks when GitHub evaluates the protected branch update, but it does not itself enforce the repository's stated PR-only governance. Direct fast-forward updates may remain possible for actors with write access, subject to any other settings not exposed by this ruleset. This is a governance gap, not evidence that an unauthorized push occurred.

**Recommended decision and remediation:**
1. Decide and document whether all changes to `main` must enter through a PR. Given the existing audit and agent/reviewer model, recommended answer is yes.
2. Add the ruleset pull-request rule and set a deliberate minimum approving-review count. Do not require code-owner review until ownership is meaningful and owners are available; alternatively start with one independent approval and add CODEOWNERS enforcement for high-risk paths.
3. Require conversation resolution if review threads are part of the accepted workflow.
4. Evaluate signed commits and linear history as separate controls; do not enable them blindly if current automation or commit provenance cannot satisfy them.
5. Test with a disposable branch and a non-production test repository before enforcing changes on `main`; verify legitimate bot and release workflows remain operable.
6. Keep bypass actors empty unless a documented, audited emergency process requires a narrowly scoped bypass.

### 15.2 GH-14 — README front matter describes a different/legacy project identity

The current README begins with legacy FORGE/REVO branding and external images hosted under `rtynbirf/genesis-v05`. Its opening title is `GENESIS v0.5 — Operator Genesis + неподвижная точка`. The passport table reports 343 files, 29 folders, 188 commits and an update date of 2026-12-16. The live main tree at the audit point has 1,191 files and 83 directories, and the repository identity is `genesis-engine-project/genesis`.

Later in the same README, current GENESIS Engine architecture, Runtime v0.8, Core v0.9 and migration governance are described. The document therefore contains both current and inherited identity without a clear hierarchy. This is more serious than merely an old heading: the first screen, image host, status snapshot and current project narrative disagree.

**Required remediation:** rewrite the first screen to identify GENESIS Engine as the current repository; describe the one-intent-to-verified-result goal; state the actual production HOLD/PAUSED boundary; link to current architecture, status, quickstart, security, contribution and production acceptance records. Move legacy genesis-v05 narrative into a clearly marked history/migration section or a dedicated historical document. Replace external image references only after checking ownership, availability, license and whether the assets belong in this repository. Remove the manually maintained file/folder/commit passport or generate it from the exact commit during release; never leave an unverified snapshot as current metadata.

### 15.3 GH-15 — root-level inventory confirms discoverability debt, but not permission for mass relocation

A fresh root contents query reports **129 root entries: 116 files and 13 directories**. The recursive tree is complete (not truncated): **1,274 entries total, comprising 1,191 files and 83 directories**.

Notable top-level concentration:
- production/core modules and their tests are mixed with governance documents, run reports, generated inventories, media assets, legacy materials and operational journals;
- root `REPO.txt` is 860,816 bytes and its role/lifecycle/refresh policy is not obvious from the root name;
- `WORK_REPORT.md`, `REPORT.md`, `TODO.md`, `KNOWN_ISSUES.md`, `CHANGELOG.md`, `GENESIS_3_1_EVALUATION_2026-12-21.md`, `GENESIS_CONSTITUTION.md` and `GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md` are all at root, with no single root-level navigation contract explaining their precedence and status.

The `docs/` directory already has meaningful domain folders (`architecture`, `assurance`, `decisions`, `engineering`, `governance`, `migration`, `principles`, `provenance`, `security`) and `GENESIS_LOOP.md`, but no `docs/README.md` or equivalent landing index was found. The correct action is to add navigation and classify existing files first, not to move everything into a generic structure.

**Required remediation:** create a root repository map and a `docs/README.md` index that labels each document as canonical/current, supporting, historical, generated, operational, draft or superseded. Identify the source of truth, owner, update trigger and validation method for each. For large `REPO.txt`, determine whether it is generated evidence, a required source artifact or obsolete snapshot; add generator, timestamp, source commit, schema and regeneration check if it is retained as generated output.

### 15.4 GH-16 — CODEOWNERS is syntactically present but ownership is not domain-specific

The effective file is `.github/CODEOWNERS`, because GitHub searches `.github/` before root and uses the first match. It currently assigns `* @rtynbirf` and `/.github/ @rtynbirf`. The root `CODEOWNERS` contains only `* @rtynbirf` and is ignored by GitHub while the higher-precedence file exists.

This is not two conflicting active policies. The effective file provides blanket ownership by one account, but it does not route specialist review by domain (runtime, media, security, production, governance, workflows). The current ruleset also does not require code-owner approval.

**Required remediation:** keep exactly one effective file at `.github/CODEOWNERS`; protect that file explicitly; verify every owner has write access; use teams or named maintainers only when they are real and accountable. Introduce domain ownership only after the project has confirmed maintainers. Add required owner review selectively for high-risk areas after the main PR-review rule is established. Remove the ignored root duplicate only in a dedicated PR after checking references.

### 15.5 Updated GitHub repository order score

The local hygiene rubric remains **6/15 = 40%**. The new findings GH-13 to GH-16 refine the gap analysis but do not change the denominator or earn points because no repository controls/files were implemented in this audit pass.

The score must not be interpreted as a GitHub compliance certification. GitHub does not provide a universal mandatory file checklist that maps to this score. It is a local, transparent measure of the selected public-facing controls.

### 15.6 Additional feature proposals

- **Repository Map Generator:** derive a current root/domain map from the Git tree, classify paths, and detect unindexed top-level files.
- **Documentation Status Registry:** machine-readable records with `path`, `status`, `owner`, `source_of_truth`, `supersedes`, `last_verified`, `validation_command`.
- **README Passport Generator:** replace manually typed file/folder/commit counters with data generated from the audited commit; fail when stale.
- **Ruleset Contract Test:** fetch active rulesets and compare actual settings to an explicit repository governance contract; flag missing PR/review rules and required contexts that have no always-emitted workflow.
- **CODEOWNERS Validator:** verify syntax, path coverage, owner permissions and self-protection of governance files.
- **Root Sprawl Detector:** warn when new unclassified files appear at repository root; allow documented exceptions.
- **Artifact Lifecycle Registry:** classify generated reports, snapshots, binary media and operational journals with provenance, retention and regeneration policy.
- **GitHub Community Health Check:** verify README, contributing guidelines, license, security policy, issue/PR templates and support path from actual repository state.

### 15.7 External GitHub orientation used for this update

GitHub's repository guidance recommends a discoverable README and repository security features; GitHub also documents PR templates, CODEOWNERS and rulesets as tools for consistent review and branch governance. GitHub's CODEOWNERS precedence is `.github/CODEOWNERS`, then root, then `docs/CODEOWNERS`; the first existing file wins. GitHub's Actions security guidance recommends least privilege, careful treatment of untrusted code, and full-SHA action pinning or workflow dependency lockfiles.

These are GitHub platform practices and security controls. They do not determine GENESIS's creative ontology, production stages or artistic decisions.

### 15.8 Scope and non-actions

- No source code or production assets were moved.
- No workflow or ruleset settings were changed.
- No repository security settings were changed.
- `main` was not modified.
- All new changes in this audit remain confined to `docs/REPOSITORY_AUDIT_2026-12-24.md` on the existing audit branch.


---

## 16. Evidence update 0.7 — GitHub repository organization, community standards and workflow consistency (2026-12-24)

This update answers the repository-order request against the live `main` tree and the active ruleset. It distinguishes (a) GitHub platform requirements/behavior, (b) GitHub-recommended community and security practices, and (c) repository-specific policy decisions. A missing recommended file is not automatically a merge-blocking GitHub violation.

### 16.1 GH-17 — required status-check design is inconsistent with path-filtered workflow triggers

The active ruleset `main-stream0-gate` (ID `30273547`) requires the contexts `agent-pr-gate`, `selftest` and `integrity-contracts`, with strict status checks. The current `.github/workflows/integrity-contracts.yml` defines a `pull_request` trigger with a restrictive `paths:` list. A fresh scan of all 15 workflow files found that 11 use path filters on pull requests.

**Failure mode:** a PR that changes files outside the integrity workflow's path list may not start that workflow, while the ruleset still expects its status context. GitHub documents that a required check skipped because of workflow-level path/branch filtering can remain Pending and block merge. The workflow currently has no always-running wrapper job that emits a deterministic success/no-op result when integrity-relevant files did not change.

**Priority: P0.** Required check liveness is part of branch governance, not optional CI polish.

**Remediation:**
1. Remove workflow-level path filtering from any workflow that emits a required context; let an always-running job decide whether relevant tests need to run.
2. Alternatively create an always-triggered wrapper workflow with one stable required job. The job must explicitly report a successful no-op when its scope is unaffected, and run the real validation when relevant files change.
3. Keep optional, non-required workflows path-filtered if useful.
4. Test at least three PR classes: relevant source change, unrelated documentation-only change, and workflow/configuration change.
5. Verify the exact required context names in the ruleset match the emitted job/check names after the change. Never mark a skipped/missing required context as PASS.

### 16.2 GH-18 — workflow execution controls are inconsistently specified

All 15 workflow files were fetched and scanned. The observed configuration counts are:

| Control | Observed | Coverage |
|---|---:|---:|
| Workflows with `timeout-minutes` | 3/15 | 20.0% |
| Workflows with top-level `concurrency` | 5/15 | 33.3% |
| Workflows with workflow_dispatch | 14/15 | 93.3% |
| Workflows declaring `contents: write` | 2/15 | 13.3% |
| `uses:` references pinned to full 40-character SHAs | 33/33 | 100% |

These are configuration-presence counts, not a proof that every job has an appropriate timeout or that concurrency groups are correct. In particular, a top-level concurrency declaration may not protect every shared resource or external side effect.

**Remediation:**
- Add explicit, evidence-based job timeouts to all jobs, with longer budgets only for measured media/production tasks.
- Add concurrency groups to workflows that mutate shared state, publish artifacts, or append journals. Define whether a newer run cancels an older run; do not cancel a writer halfway through a non-transactional update.
- For read-only validation workflows, use concurrency only where it reduces waste without hiding useful evidence.
- Keep the 40-character SHA pinning practice. The 33/33 result verifies pin format only; it does not independently verify every SHA's canonical upstream origin or transitive dependency closure. Evaluate GitHub workflow dependency lockfiles where supported.

### 16.3 GH-19 — Dependabot coverage is narrow and major updates are excluded

The current `.github/dependabot.yml` contains one update entry: `github-actions`, directory `/`, weekly schedule. It explicitly ignores major-version updates for:
- `actions/checkout`;
- `actions/upload-artifact`;
- `actions/setup-python`.

No `pip`, `npm`, `docker` or other ecosystem entry is present in this configuration. The repository has Python code and at least one separately inspected Git-pinned Python dependency declaration; the present Dependabot file does not create a Python package update stream for it.

The comments explain that major bumps were excluded due to a reported SHA-256 compatibility issue with a checkout major release and assert that current pins were verified by green runs. This comment is rationale, not a permanent compatibility test or a substitute for periodic review.

**Impact:** this does not prove a vulnerable dependency exists. It means major action upgrades and Python dependency updates are not covered by the current Dependabot update schedule.

**Remediation:**
1. Keep major updates excluded only while a documented compatibility blocker exists; add owner, date, exact failing evidence and a re-evaluation trigger.
2. Add a Python ecosystem entry for the actual dependency manifests/lockfiles that are authoritative. Do not invent a root requirements file just to satisfy Dependabot.
3. Decide whether Git dependencies should be replaced by published/versioned packages or monitored through a documented update process.
4. Enable and separately verify Dependabot security alerts and security updates in repository settings; a version-update YAML file does not prove either setting is enabled.
5. Test each proposed action update on a branch before accepting it; do not auto-merge major updates without validation.

### 16.4 GH-20 — two workflows have elevated write permissions and need explicit write-boundary contracts

The 15-workflow scan reconfirmed two workflow-level write declarations:
- `.github/workflows/pentad.yml`: `contents: write`; job is gated to `refs/heads/main` and writes the `dm/` journal.
- `.github/workflows/source-account-audit.yml`: `contents: write`, plus `actions: read`, `issues: read`, `pull-requests: read`, `security-events: read`; it performs source-account discovery and publishes generated output back to the triggering branch. Manual dispatch is enabled.

These are not confirmed vulnerabilities. They are privileged automation paths that need a threat model and explicit publication policy.

**Remediation:**
- Split source discovery (read-only) from publication (write-enabled) into separate jobs with job-level permissions.
- Prefer uploading audit output as a workflow artifact or opening a dedicated publication PR rather than committing to an arbitrary triggering branch.
- Restrict publication to a dedicated branch and validate the event/ref before any write.
- For `pentad.yml`, document append-only semantics, idempotency key, concurrency/locking, retry behavior, recovery from partial writes and how the workflow interacts with required checks/ruleset enforcement.
- Set `persist-credentials: false` on checkout steps that do not need authenticated Git operations; use a narrowly scoped token only in the step that publishes.
- Keep `contents: read` as the default and grant write only to the smallest job/step that needs it.

### 16.5 GH-21 — repository entry structure does not yet meet a maintainable navigation contract

Current evidence:
- Root: 129 entries (116 files, 13 directories).
- Recursive tree: 1,274 entries (1,191 files, 83 directories), complete and not truncated.
- `docs/` already has domain folders for architecture, assurance, decisions, engineering, governance, migration, principles, provenance and security.
- No `docs/README.md` landing index was found.
- The root README begins with legacy GENESIS v0.5/FORGE/REVO branding and an old manually stated passport (343 files, 29 folders, 188 commits, updated 2026-12-16), while later sections describe GENESIS Engine Runtime/Core generations.
- `REPO.txt` at root is 860,816 bytes; its current canonical role, owner, generation method and freshness contract are not established by its filename.
- Root also mixes code, tests, current architecture, historical reports, operational journals, generated inventories and media.

This is a repository discoverability and lifecycle-governance problem. It is not evidence that GitHub imposes a particular directory tree. GitHub does not require all source files to be placed under `src/` or all documentation under one prescribed hierarchy.

**Target organization — proposed, not yet implemented:**

| Location | Intended content | Rule |
|---|---|---|
| `README.md` | Current project identity, purpose, status, quickstart and navigation | Short entry point; no stale passport |
| `LICENSE`, `CITATION.cff`, `SECURITY.md` | Legal, citation and vulnerability-reporting entry points | Keep at recognized root locations |
| `CONTRIBUTING.md` | Contribution, branch, PR, test and evidence rules | Add and link from README |
| `.github/` | Workflows, one CODEOWNERS, issue forms, PR template, Dependabot | GitHub-specific governance only |
| `docs/README.md` | Documentation index and status map | Link every canonical document |
| `docs/architecture/` | Current architecture and interfaces | Mark one canonical current target |
| `docs/decisions/` | Accepted/rejected decisions and rationale | Append decision records; no silent overwrite |
| `docs/assurance/` and `docs/provenance/` | Verification contracts, evidence and provenance | Link claims to artifacts and exact revisions |
| `docs/migration/` and history area | Legacy and superseded material | Preserve history; label status |
| Existing source directories | Runtime, workers, tests, registries and production assets | Do not move until dependency map and compatibility plan exist |
| Generated output area | Reproducible reports and inventories | Include generator, schema, source commit, timestamp and retention policy |

### 16.6 GH-22 — community standards are incomplete, but must not be misrepresented as hard GitHub merge requirements

GitHub's public-repository community profile uses recommended contribution and community files to communicate expectations. Current audit evidence shows:
- Present: `README.md`, `LICENSE`, `CITATION.cff`, `SECURITY.md`, `.github/dependabot.yml`, workflows and effective `.github/CODEOWNERS`.
- Missing in the inspected repository tree: `CONTRIBUTING.md`, `SUPPORT.md`, `CODE_OF_CONDUCT.md`, `.github/ISSUE_TEMPLATE/`, a PR template and `docs/README.md`.
- A Code of Conduct should be adopted only if the project is willing and able to enforce it; GitHub's own guidance explicitly recommends considering enforcement capacity before adoption.
- CONTRIBUTING improves discoverability and can live at root, `.github/` or `docs/`; root is recommended here for obvious access.
- SUPPORT is useful if a maintained support channel exists. Do not create a dead contact promise.
- Issue forms should be added for bug reports, feature proposals and evidence/production blockers, with fields that collect reproducible steps, expected/actual result, environment, logs/artifact references and severity.
- A PR template should require intent, scope, changed contracts, tests run, evidence links, risk/rollback, migration notes and explicit status of UNKNOWN/BLOCKED items.

**Important distinction:** these files are GitHub community-health recommendations and repository process choices, not universal technical prerequisites for GitHub to host or merge code. Required status checks and branch rules are the actual configured merge controls in this repository.

### 16.7 GitHub-alignment score and denominator discipline

The existing local repository-hygiene rubric remains **6/15 = 40.0%**. The new observations do not earn points because this audit pass inspected and documented issues but did not implement repository changes.

The workflow scan has separate measurable coverage:
- SHA pin format: 33/33 = 100.0%.
- Explicit timeout declarations: 3/15 = 20.0%.
- Concurrency declarations: 5/15 = 33.3%.
- Workflows with pull-request path filters: 11/15 = 73.3%.
- Elevated workflow-level `contents: write`: 2/15 = 13.3%.

Do not combine these denominators into a single global percentage. The 6/15 score is a local selected-controls rubric, not a GitHub certification and not a GENESIS production-readiness score.

### 16.8 Prioritized repository-order plan

**P0 — protect the ability to merge safely**
1. Make every required status context emit on every PR (or provide an always-running wrapper).
2. Add an explicit PR requirement and independent review to the main ruleset, if PR-only governance is confirmed as policy.
3. Test required-check names and behavior on relevant, unrelated and workflow-only PRs.
4. Fix the scanner fail-open exit code documented earlier; a partial/unknown scan must not exit successfully.

**P1 — reduce privileged automation and supply-chain risk**
5. Split read-only discovery from write/publish jobs; minimize token permissions.
6. Add measured timeouts and correct concurrency policies.
7. Keep action SHA pins and independently verify their canonical upstream origins; evaluate workflow dependency lockfiles.
8. Add/update Dependabot ecosystems for real manifests; review major-update exclusions periodically.
9. Verify repository security settings (Dependabot alerts, secret scanning, push protection, code scanning, private vulnerability reporting, Actions policy and default token permissions). If the API does not expose a setting, record UNKNOWN rather than infer it.

**P1 — make the repository understandable**
10. Rewrite README front matter and remove stale manually maintained statistics.
11. Add a clean-checkout quickstart and execute it in a clean environment.
12. Add `CONTRIBUTING.md`, a PR template and issue forms; add SUPPORT only with an active support route.
13. Decide whether a Code of Conduct is appropriate and enforceable before adopting one.
14. Add `docs/README.md` and a machine-readable document-status registry.
15. Confirm one canonical CODEOWNERS file and introduce domain owners only when accountable maintainers exist.

**P2 — orderly source-tree evolution**
16. Inventory every root-level file by type, purpose, owner, lifecycle, source-of-truth status, imports/references and generated/source classification.
17. Decide the role of `REPO.txt`; if generated, create a deterministic generator and stale-output test.
18. Move only bounded groups through reversible PRs with import shims/reference updates and rollback instructions.
19. Define binary/media artifact policies: source vs generated, license, provenance, LFS/external storage threshold, retention and reproducibility.

**P0/P1 for GENESIS outcome — production proof remains separate from repository hygiene**
20. Run one real production route from one Intent through Runtime/Media Workers to final video+audio master.
21. Attach Run Manifest, worker versions, artifact hashes, independent QA verdict, duration, audio/voice/music/SFX and continuity evidence.
22. Do not count synthetic fixtures, storyboard, animatic or structural ffprobe checks as a finished film.

### 16.9 External GitHub orientation

- Repository best practices and security features: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- PR templates, CODEOWNERS, protected branches and rulesets: https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- CONTRIBUTING file locations and discoverability: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors
- Code of Conduct adoption and enforcement considerations: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/adding-a-code-of-conduct-to-your-project
- Secure use of GitHub Actions, SHA pinning and workflow dependency lockfiles: https://docs.github.com/en/actions/reference/security/secure-use

These references describe GitHub platform behavior and recommended repository practices. They are not adopted as GENESIS's creative constitution.

### 16.10 Scope and non-actions

- This update changes only this audit report on the audit branch.
- No source code, production assets or directory paths were moved.
- No workflow, Dependabot, ruleset or repository security setting was changed.
- No GitHub issue/PR template, CONTRIBUTING or docs index was created in this audit-only update.
- `main` remains untouched.


## 17. Evidence update 0.8 — governance scope, repository role and organization (2026-12-24)

### 17.1 GH-23 — repository role is not registered in the account initiative map (HIGH / GOVERNANCE)

**Observed source evidence:**
- This repository's root `AGENTS.md` directs the operator to read account-wide `rtynbirf/rtynbirf/INITIATIVES.md`, compare the current repository with initiative orbits, and not intervene where no matching orbit exists; it also identifies this body's role as “Operator Genesis, lattice and fixed-point experiments”.
- The fetched `INITIATIVES.md` defines `INIT-GEN-001` as the GENESIS production initiative and names `rtynbirf/genesis-v05` as its primary orbit. It lists `rtynbirf/rtynbirf`, `rtynbirf/index`, `rtynbirf/polimat-hub` and `rtynbirf/H-PE11-PHOENIX` as related orbits with limited functions. `genesis-engine-project/genesis` is not named in that initiative's orbit list.
- The fetched role matrix contains row 86 for `genesis-v05` (“RUNTIME / research”, “Operator Genesis, lattice and fixed-point experiments”, “KEEP; experimental line with explicit scope”). No row for `genesis-engine-project/genesis` was found in the fetched 91-repository matrix.
- The account initiative describes a direct production mandate for GENESIS and identifies `genesis-v05` as its canonical production contour. This is relevant context, but does not prove that this separate repository is a mirror, successor, dependency or authorized production body.

**Interpretation:** repository identity and authority are inconsistent across local instructions, account initiative registry and role matrix. This is a governance/orbit-registration gap, not a demonstrated application-code defect. The repository name alone is not proof of equivalence to `genesis-v05`.

**Operational disposition:** the present audit continues on `genesis-engine-project/genesis` under the explicit task instruction to audit this repository. This task authorization is recorded as the scope for this audit only; it does not silently amend the account-wide initiative registry, role matrix or canonical production orbit.

**Required resolution:**
1. Establish whether this repository is an independent experimental body, a mirror, a successor, a fork, or a separately governed project. Record the relationship with evidence (repository metadata, fork/network status, source commit mapping, remotes or explicit decision record).
2. If it is an active account body, register its exact role and permitted scope in the canonical role matrix and link the relevant initiative/decision from `INITIATIVES.md`; do not create a competing local registry.
3. Reconcile `AGENTS.md` so its “do not intervene without orbit match” rule and the repository's actual authorized work model do not contradict each other.
4. Until that is done, classify cross-repository production dependencies as `UNKNOWN`; do not claim that this repository is the canonical GENESIS production engine.

### 17.2 GH-24 — root directory and documentation navigation need a controlled information architecture (MEDIUM)

Evidence carried forward from the tree inventory:
- Root: 129 entries (116 files, 13 directories).
- Recursive tree: 1,274 entries (1,191 files, 83 directories), with no truncation reported by GitHub.
- `docs/` already has domain folders for architecture, assurance, decisions, engineering, governance, migration, principles, provenance and security, but no `docs/README.md` landing page was found.
- The root README mixes legacy GENESIS v0.5/FORGE/REVO identity and stale manually maintained inventory figures with later GENESIS Engine Runtime/Core descriptions.
- `REPO.txt` is 860,816 bytes; its authoritative purpose, generator, schema, owner and freshness contract have not been established.
- Root mixes source code, tests, current architecture, historical reports, operational journals, generated inventories and media.

**Remediation — proposed target, not a mandate to move everything at once:**
1. Rewrite the first screen of `README.md`: current identity, one-sentence purpose, maturity/status, supported use, clean-checkout quickstart, tested commands, architecture map, contribution/security links, and explicit production acceptance status.
2. Add `docs/README.md` as the documentation map. Each canonical document should carry lifecycle (`CURRENT`, `EXPERIMENTAL`, `HISTORICAL`, `SUPERSEDED`), owner/role, last verified commit, and links to successors.
3. Add a machine-readable document registry only if it can be generated/validated and has one source of truth; do not create a second manual index that drifts.
4. Classify every root entry before relocation: source, test, config, canonical spec, decision, report, journal, generated output, binary/media asset, or historical artifact. Record inbound references/imports, owner, lifecycle, licensing and rollback.
5. Establish the role of `REPO.txt`. If generated, document the exact generator, input SHA, schema/version, deterministic command and stale-output test. If canonical source, identify its consumers and validation rules.
6. Move files only in small reversible PRs after dependency/reference mapping; preserve history, add compatibility shims where needed, and prove tests/links/packaging still work. Do not flatten or reorganize solely to imitate a conventional `src/` layout.

### 17.3 GH-25 — `.gitignore` does not express a complete generated/local-artifact lifecycle policy (LOW/MEDIUM)

Observed `.gitignore` content at the inspected revision:
```
__pycache__/
*_run.txt
```

This is not proof that generated files are currently being committed incorrectly. A tree scan and tracked/untracked/ignored-state inspection are still required before asserting actual leakage.

**Remediation:**
- Inventory real project outputs and local caches first: Python bytecode/cache, virtual environments, pytest/mypy/ruff caches, coverage, build/dist, temporary logs, local secrets/config, generated reports, media renders, model caches and runtime artifacts.
- Add only patterns for confirmed local/transient outputs. Do not blanket-ignore evidence bundles, run manifests, production outputs, lockfiles, fixtures or canonical registries.
- Separate policy by lifecycle: local-only (ignored), reproducible generated (tracked only if canonical and freshness-checked), large binary/media (LFS or artifact storage when justified), production deliverables (explicitly versioned and provenance-linked), secrets (never committed; secret scanning and push protection).
- Add a test or CI check that detects accidentally tracked local artifacts and validates required deliverables are not ignored.

### 17.4 GH-26 — no single discoverable path from repository entry to verified contribution and production acceptance (MEDIUM)

**Required navigation contract:**
`README → Quickstart → Architecture/Interfaces → Decisions → Contributing → Tests/CI → Runtime/Production Acceptance → Security/Support`.

Each link must resolve on the default branch. The quickstart must be executed from a clean checkout in a documented environment. The production acceptance page must distinguish unit/integration checks, simulated fixtures, runtime execution and accepted final media artifacts. A docs index without verified links and current status labels is not sufficient.

### 17.5 GH-27 — two hygiene scores use different denominators; keep them separate and make the distinction visible (REPORT QUALITY)

The report contains two deliberately different checklists:
- §3.1: **10/15 = 66.7%**, a broad minimal repository checklist. Its table includes basic files and repository capabilities such as `README`, `LICENSE`, `SECURITY`, `CODEOWNERS`, `.gitignore`, workflows, required checks, Dependabot, changelog and citation metadata.
- §12.7 and §16.7: **6/15 = 40.0%**, a narrower GitHub-facing hygiene rubric focused on current README accuracy, contribution/community files, single CODEOWNERS, issue/PR templates, Dependabot, workflows, main ruleset, required-check trigger coverage and docs landing index.

These numbers are not mathematically interchangeable and must not be presented as one score changing over time. The 10/15 checklist also counts README as present despite its PARTIAL/STALE quality; the 6/15 rubric scores current README accuracy as FAIL. This explains part of the difference and must remain explicit.

**Reporting correction for future updates:** publish the two values with their full rubric names and denominator; do not headline either as a universal “GitHub compliance” score. Prefer a status vector (`PASS/PARTIAL/FAIL/UNKNOWN`) alongside each checklist. If a single summary is needed, report the two scores separately and state that neither measures code quality, security feature enablement or production readiness. Do not change historic counts without a new, versioned rubric and a documented re-baseline.

### 17.6 Updated remediation sequence

**P0 — scope and truth of gates**
1. Resolve the repository's role/orbit in canonical account records; meanwhile preserve this audit-only scope and mark cross-repo dependencies UNKNOWN.
2. Ensure every required status context is emitted for every PR class, including unrelated paths and workflow-only changes; test exact SHA behavior.
3. Correct the fail-open scanner exit semantics already recorded in earlier findings; add regression tests for mixed PASS/PARTIAL/UNKNOWN/FAIL results.

**P1 — GitHub repository experience and governance**
4. Rewrite README and add `docs/README.md` with tested navigation and clean-checkout quickstart.
5. Add `CONTRIBUTING.md`, PR template and issue forms; add `SUPPORT.md` only if a real maintained support channel exists.
6. Decide whether a Code of Conduct can be enforced before adopting one.
7. Keep one effective `.github/CODEOWNERS`; define path-specific owners only where accountable write-enabled maintainers exist; separately decide whether code-owner approval is required.
8. Add document lifecycle metadata and generated-inventory freshness checks.
9. Define and test ignore/artifact lifecycle policies after inventorying actual files.

**P1 — workflow and security controls**
10. Narrow write permissions to the smallest job/step; split read-only discovery from publication.
11. Add measured timeouts and concurrency/locking where workflows mutate shared state.
12. Verify action SHAs against canonical upstream repositories; evaluate workflow dependency lockfiles for transitive action provenance.
13. Configure Dependabot for real dependency ecosystems and verify security alerts, secret scanning, push protection, code scanning, private vulnerability reporting and Actions policy through settings/API; record inaccessible settings as UNKNOWN.

**P2 — structural changes**
14. Build a root-file/domain inventory with source-of-truth, owner, lifecycle, references and generated/source classification.
15. Define `REPO.txt` and media/binary artifact policy.
16. Relocate only dependency-mapped groups through reversible PRs, preserving compatibility and provenance.

**Separate product outcome gate — not a repository-hygiene percentage**
17. Execute one genuine production route from one Intent through Runtime and real media workers to final video+audio master.
18. Attach Run Manifest, worker/provider versions, hashes, independent QA, duration, audio/voice/music/SFX, continuity and release evidence.
19. Keep the final film status `NOT ESTABLISHED` until the actual final master is independently verified.

### 17.7 Scope and non-actions

- This update changes only `docs/REPOSITORY_AUDIT_2026-12-24.md` on `audit/repository-assessment-2026-12-24`.
- No application source, workflow, production asset, branch protection, ruleset, secret, repository setting or directory path was changed.
- No account-wide initiative or role-matrix record was changed.
- `main` remains untouched.

### 17.8 External GitHub orientation

GitHub documentation supports the use of clear README/contribution/security guidance and repository security features; pull request templates, CODEOWNERS, protected branches and rulesets help standardize review and governance. GitHub Actions guidance recommends least-privilege token permissions and verifying full-length action SHAs against the canonical source repository. These are repository/platform practices, not a mandate to copy another studio's creative pipeline or GENESIS architecture:
- https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- https://docs.github.com/en/actions/reference/security/secure-use
- https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners



### 17.9 GH-28 — exact-HEAD audit PR checks are not yet green (P0 / LIVE EVIDENCE)

At the time of this update, the audit branch head is `75f5be1cf9b6b65b549e517c1295c50eafd0529b8cfebc9ab2c4dfe2e57b4059` and PR #54 remains open/Draft against main `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`.

The exact-commit check-runs API returned three contexts:
- `agent-pr-gate`: `completed / skipped`
- `selftest`: `queued`
- `genesis`: `in_progress`

The exact-commit workflow-run lookup returned one PR-event workflow entry, `А ПОЧЕМУ? — agent PR gate`, with `queued` state. The API surfaces are not fully synchronized at observation time; preserve the observed values and re-check after completion rather than infer a final result.

The repository ruleset's required contexts recorded earlier are `agent-pr-gate`, `selftest` and `integrity-contracts`. `integrity-contracts` is absent from the three check-runs returned for this exact SHA. Therefore the required-check set is not demonstrated green on this audit commit. This reinforces GH-17: required contexts must be guaranteed to publish on every relevant PR, including documentation-only changes.

**Disposition:** CI = `PENDING / NOT VERIFIED`; do not mark PR checks PASS, do not merge, and do not reuse results from earlier SHAs. Re-query check-runs and workflow runs for this exact SHA; if `integrity-contracts` remains absent after all workflows settle, inspect workflow triggers/path filters and fix the publication contract in a separate implementation PR.



## 18. Evidence update 0.9 — complete workflow control review and newly reproduced gate defects (2026-12-24)

### 18.1 Scope and method

Re-read all 15 workflow files from `main` and checked the current repository tree and active ruleset through GitHub API. The recursive tree still reports 1,274 entries and is not truncated; `.github/workflows/` contains exactly 15 workflow files. Workflow review covered triggers, path filters, job-level conditions, permissions, action references, timeout declarations, concurrency groups and write/publish behavior. This is static source inspection plus exact-SHA check-run inspection; it is not a full execution of every workflow or a complete security audit of transitive action code.

### 18.2 Updated workflow control inventory

| Control | Observed | Assessment |
|---|---:|---|
| Workflow files present | 15/15 | Inventory complete for current tree |
| Third-party `uses:` references pinned to 40-char SHA | 33/33 | PASS for immutable pin format only; canonical origin and transitive closure not yet verified |
| Workflows with any explicit timeout | 3/15 = 20.0% | LOW COVERAGE; only 2 have job-level timeout, 1 has a step-level timeout |
| Workflows with concurrency control | 5/15 = 33.3% | LOW COVERAGE; shared-state writer `pentad` has none |
| Workflows with `workflow_dispatch` | 14/15 = 93.3% | Capability presence only; dispatch authorization/ref scope must be assessed separately |
| Workflows with PR path filters | 11/15 = 73.3% | Requires push/PR path parity review |
| Workflows with workflow-level `contents: write` | 2/15 = 13.3% | Elevated write boundary in `pentad` and `source-account-audit` |
| Workflows with explicit `persist-credentials: false` | 1/15 observed | Most checkouts retain default credentials; reduce token persistence where later steps do not need GitHub write/authenticated Git |

Counts are a repository snapshot, not an industry benchmark. A percentage is not a security grade: the severity and placement of each control matter more than the raw count.

### 18.3 GH-29 — required `integrity-contracts` context is not emitted for unrelated PRs (P0 / CONFIRMED CONFIGURATION DEFECT)

The active ruleset `main-stream0-gate` requires exactly:
- `agent-pr-gate`
- `selftest`
- `integrity-contracts`

The workflow `.github/workflows/integrity-contracts.yml` defines `pull_request.paths` and `push.paths` for a narrow list of integrity-related files. There is no unconditional PR event path that publishes a result for changes outside that list.

The exact PR #54 head `36b00599fe977e287f5f54751e681366375c158a875395d3a1715db7de217ab3` produced these check runs:
- `genesis`: completed / success
- `selftest`: completed / success
- `agent-pr-gate`: completed / skipped
- `integrity-contracts`: absent

This exact-head observation proves that the required context is not present in the returned check-run set for this documentation-only PR. The workflow path filter is the source-level explanation. GitHub required checks can remain pending when their workflow is skipped by path/branch filtering; this is a merge-liveness defect, not evidence that the integrity tests failed.

**Remediation:** make the required context unconditional on every PR (run a small always-on wrapper that reports explicit PASS/SKIP-with-reason and invokes the expensive integrity suite conditionally), or stop requiring a path-filtered workflow as a global required context and replace it with an always-emitted aggregate gate. Test at least: docs-only PR, unrelated source PR, integrity-code PR, workflow-only PR, rename/delete PR and merge-queue event if merge queue is enabled. Required context names must be stable and exact.

### 18.4 GH-30 — `source-account-audit` is named read-only but has write authority and publishes to Git (HIGH / CONFIRMED POLICY MISMATCH)

Evidence in `.github/workflows/source-account-audit.yml`:
- Workflow name: `GENESIS read-only source-account audit`.
- Top-level permissions include `contents: write`, plus read permissions for Actions, issues, pull requests and security events.
- It runs on `workflow_dispatch` (without a branch restriction) and on a specific push branch.
- The “Preserve compressed source snapshot” step copies generated output into `docs/migration/source-audit/2026-12-22`, commits it and pushes to `$GITHUB_REF_NAME`.
- That publication step has `continue-on-error: true`, so a failed preservation/push step does not fail the job.
- The final artifact upload is a separate step.

This is not a read-only workflow end-to-end. Its discovery phase may be read-only, but the workflow as a whole mutates the triggering branch. The label can mislead operators about its actual authority. The workflow-level write permission is broader than needed for discovery.

**Remediation:**
1. Rename the discovery workflow to make the read-only phase explicit and keep it at `contents: read`.
2. Run discovery and artifact upload in a read-only job. Publish persistent snapshots in a separate dependent job with `contents: write` only at job/step scope, only on an explicit protected target branch, and only after validation.
3. Prefer artifact upload or a dedicated publication PR over direct push to the triggering branch.
4. Remove `continue-on-error: true` from required publication, or explicitly surface a separate `PUBLISH=FAILED` output and fail the publication gate. Do not let a green overall run imply the snapshot was preserved.
5. Constrain manual dispatch to an approved ref or require a reviewed publication path; verify the ref before writing.
6. Make snapshot path/version derive from run metadata or an explicit input, avoid overwriting a dated canonical snapshot without a freshness policy, and generate the embedded repository count rather than hardcoding it.

### 18.5 GH-31 — `pentad` can report success after failed journal push and has no concurrency lock (HIGH / CONFIRMED CODE PATH)

Evidence in `.github/workflows/pentad.yml`:
- Workflow-level `contents: write`.
- Triggers include push to `main`, a weekly schedule and manual dispatch.
- The job is restricted to `refs/heads/main`, but no concurrency group or job-level timeout is defined.
- It writes to the append-only `dm/` journal, commits and attempts push up to three times.
- `git pull --rebase origin "$GITHUB_REF_NAME" || true` suppresses rebase failure.
- On push failure, the loop executes `echo ... && sleep 3`; after the last failed attempt, the shell's final command can still exit 0. There is no explicit terminal `exit 1` after exhausted retries.

**Impact:** a failed append/push can be reported as a successful workflow; overlapping push/schedule/manual runs can race on the same journal and branch. This violates the intended append-only evidence reliability contract.

**Remediation:**
1. Add a concurrency group keyed to the canonical journal/branch, with `cancel-in-progress: false`.
2. Give the job a measured timeout.
3. Fail immediately or enter an explicit recoverable conflict path when `git pull --rebase` fails; do not suppress it.
4. Track a `pushed=false` flag; set true only after successful push; after retries, explicitly `exit 1` if false.
5. Add an idempotency key (event/run identity plus source SHA) and verify that retries cannot append duplicate journal events.
6. Test two simultaneous dispatches, push-vs-schedule collision, remote advancement, conflict, permission denial and exhausted retries. Assert that failed persistence never produces a green run.

### 18.6 GH-32 — push and pull-request path filters are inconsistent in two integration workflows (MEDIUM / CONFIRMED)

Two exact differences were found:
- `aaps-genesis-integration.yml`: push paths include `AAPS/integrations/commons-requirements.txt`; pull_request paths do not. A PR changing only the pinned COMMONS requirements file can avoid this integration workflow.
- `aaps-cycle-registry.yml`: push paths include `AAPS/architecture/cycle_artifact_coverage.v0.1.0.json`; pull_request paths do not. A PR changing only the coverage contract can avoid its validator.

**Remediation:** use one shared path list per workflow (or generate both event lists from the same manifest) and add a contract test comparing normalized push and PR path filters. Test additions, deletions and renames. The intended difference, if any, must be documented and tested rather than accidental.

### 18.7 GH-33 — production validation can be green while production gates remain incomplete (HIGH / SEMANTIC ACCEPTANCE RISK)

In `.github/workflows/apo-chemu-production-validation.yml`, the pipeline validator is run with custom shell handling:
- exit status 2 (invalid configuration) fails;
- a log with non-zero violations fails;
- exit status 1 is explicitly described as expected work-in-progress when one or more production gates are not PASS, then the step continues successfully.

This may be valid as a configuration/evidence-integrity check, but the workflow name “production validation” and a green check can be mistaken for production acceptance. The workflow deliberately does not require release completion.

**Remediation:** split the concepts into separate check contexts:
- `production-config-integrity`: validates schema, evidence references, invariants and absence of configuration violations; can pass while production is in progress.
- `production-release-acceptance`: fail-closed; requires all applicable G0–G7 evidence, human sign-off where required, actual final video+audio master, duration/codec/audio/voice/music/SFX/continuity QC, hashes and release record.
Never let the first context stand in for the second. Publish a machine-readable `NOT_READY / READY / ACCEPTED` result with explicit reason codes.

### 18.8 GH-34 — media CI tests do not prove a real production release (PRODUCT EVIDENCE GAP)

`genesis-v05-watch.yml` includes ffmpeg/ffprobe installation and tests described as sandbox media verification, real-media one-run tests, runtime adapter tests and intent-to-artifact tests. These are valuable automated checks, but the inspected workflow uploads `*_run.json` evidence and does not itself establish that a real episode final master was created, independently reviewed and accepted as a production deliverable.

**Remediation:** maintain two distinct evidence classes:
- `CI_TEST_ARTIFACT`: synthetic/sandbox fixtures, test media and test manifests.
- `PRODUCTION_MASTER`: real production master, source assets/rights, Run Manifest, worker/provider versions, hashes, measured duration, audio/voice/music/SFX QC, continuity review, independent witness and release sign-off.
A CI green badge cannot promote a sandbox fixture into a production master.

### 18.9 GH-35 — timeout and concurrency coverage is insufficient for the workflows' actual work profiles (MEDIUM)

Only 3 of 15 workflows define any timeout; only 2 of 15 set a job-level timeout. Only 5 of 15 define concurrency. The most important gap is not uniform absence:
- `pentad` mutates a shared append-only journal and has neither concurrency nor timeout.
- `genesis-v05-watch` runs a long sequence of tests, dependency installation and media-tool setup; the inspected file has a 5-minute timeout only on the media-install step, not a job-level deadline.
- `source-account-audit` has a 30-minute job timeout and concurrency, but its write/publish semantics are covered by GH-30.
- `full-cycle-1585-validation.yml` has a 10-minute timeout and concurrency.

**Remediation:** define timeouts from measured p95 runtime plus bounded margin for every job; define concurrency by shared mutable resource, not mechanically on every workflow. Read-only independent test jobs may safely run in parallel. Journal writers, release publishers and artifact registries require serialization or explicit fencing. Avoid canceling an in-progress writer unless its transaction is safely resumable.

### 18.10 GH-36 — pinned action references are not yet proven to originate from their declared upstream repositories (MEDIUM / UNKNOWN)

The inventory confirms 33/33 action references use 40-character SHAs. This proves immutable reference syntax, not that every SHA belongs to the expected upstream repository or that nested/transitive actions are pinned. GitHub's current secure-use guidance recommends verifying that a SHA comes from the action's own repository and describes workflow dependency lockfiles as the stronger control for transitive action provenance.

**Remediation:** create a machine-checked action inventory (declared owner/repo, SHA, resolved commit, canonical repository identity, release/tag relation, nested uses); verify each SHA against the canonical source repository; add a workflow dependency lockfile where supported; automate updates through reviewed PRs. Until checked, provenance = `UNKNOWN`, not PASS.

### 18.11 Corrected exact-HEAD status for PR #54

The exact SHA `36b00599fe977e287f5f54751e681366375c158a875395d3a1715db7de217ab3` ultimately settled with:
- `genesis`: SUCCESS
- `selftest`: SUCCESS
- `agent-pr-gate`: SKIPPED
- `integrity-contracts`: no check run returned

The workflow run `А ПОЧЕМУ? — agent PR gate` completed SUCCESS because its `selftest` job passed; its separate `agent-pr-gate` job was skipped by the explicit branch-prefix condition (only `agent/*` or `review/*`). Thus a successful workflow conclusion does not mean the branch-specific agent PR gate executed. This is expected for the audit branch but must be visible in the required-check semantics. GH-28's statement that CI was pending is superseded by this settled exact-SHA observation; the corrected status is **PARTIAL / NOT ALL REQUIRED CONTEXTS DEMONSTRATED**.

### 18.12 Revised priority

**P0**
1. Repair unconditional publication of the required `integrity-contracts` check context.
2. Fix `pentad` false-success retry behavior and serialize journal writes.
3. Separate source-account discovery (read-only) from snapshot publication (write-enabled).
4. Add exact-SHA check contract tests covering docs-only, unrelated, workflow-only and integrity-related PRs.

**P1**
5. Make push/PR path filters symmetric for AAPS integration workflows.
6. Split production configuration validation from actual release acceptance.
7. Add timeouts/concurrency according to measured runtime and shared-state risk.
8. Verify canonical provenance and transitive dependencies for all pinned Actions.

**P2**
9. Add CI test-artifact versus production-master evidence types and a real final-master acceptance record.
10. Publish a workflow inventory generated from parsed workflow files and validate policy drift on every PR.

### 18.13 Scope and non-actions

This update changes only the audit report on `audit/repository-assessment-2026-12-24`. It does not modify workflow source, application code, repository rulesets, permissions, secrets, production artifacts or `main`. Findings are recorded for review; remediation must be implemented in separate, narrowly scoped PRs with exact-SHA checks and evidence.


---

## 19. Evidence update 1.0 — GitHub repository hygiene, tracked inventory and production-state reconciliation (2026-12-24)

This update extends the audit with a fresh recursive-tree inventory, selected production source records, repository-root and GitHub-community checks, and a reconciliation of conflicting historical production statements. It does not change application code or production assets.

### 19.1 Snapshot and measurable repository inventory

Snapshot source: Git tree for `main`, tree SHA `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`. Recursive response was not truncated.

- 1,274 tree entries: 1,191 files + 83 directories.
- File extensions: 487 Markdown, 283 Python, 240 JSON, 16 YAML, 10 TXT, 29 PNG, 88 WAV, 10 MP4, 6 JPG, 5 CSV, 3 JSONL, 2 SRT, 2 GZ, 3 SVG, 1 CFF, plus 4 extensionless files and the .gitignore entry.
- 141 files match the filename pattern `test_*.py`. This is a filename inventory only; it is not a test execution count, coverage percentage, or proof that all production paths are exercised.
- 133 tracked media files across WAV/MP4/PNG/JPG occupy 308,968,938 bytes (~294.7 MiB) according to Git tree sizes.
- 15 tracked files exceed 10,000,000 bytes. Largest observed: EP002 animatic scratch MP4 39,554,604 bytes; EP002 release master MP4 38,673,813 bytes; EP002 vertical full MP4 28,100,807 bytes. No file above 100 MB was found in the returned tree.
- Root `REPO.txt` is 860,816 bytes. Its canonical role, source generator, update policy, and whether it is authoritative or a generated snapshot remain unspecified in the inspected root metadata.

These facts do not justify deleting media or applying blanket ignore rules. Existing audio/video files include release masters, stems, animatic materials and demos. They must first be classified by lifecycle and authority.

### 19.2 GH-37 — tracked media and generated artifacts lack a demonstrated lifecycle/storage policy (HIGH)

The repository tracks 133 WAV/MP4/PNG/JPG files (~294.7 MiB) and 15 files above 10 MB. The inventory includes both production deliverables and intermediate/test-like materials. The current `.gitignore` is only 23 bytes and contains:
```
__pycache__/
*_run.txt
```

This is not enough to determine whether generated files are intentionally tracked, accidentally committed, or stored in the right place. It also does not prove that ignored build/cache files are leaking.

**Required remediation:**
1. Build a media/artifact registry with fields: path, episode/run, artifact class (source / working / cache / fixture / candidate / accepted master / release derivative), owner, source inputs, generator/version, rights/license, checksum, retention, storage backend, and authoritative status.
2. Keep small text/source/spec/test fixtures in Git. Evaluate Git LFS for large binary assets that must remain versioned; evaluate external object storage for generated intermediates and immutable release bundles. Do not migrate existing media until dependency references, history, CI download behavior, backup and rollback are tested.
3. Add narrowly scoped ignore patterns only after comparing tracked files, untracked files, generated outputs and required evidence. Never ignore Run Manifests, QA reports, release manifests or source assets merely because they are generated.
4. Define retention and cleanup as an explicit, reviewable operation. No automatic deletion based only on extension, size or directory name.
5. Make CI verify that each release manifest resolves to the exact bytes stored and that referenced artifacts remain retrievable.

### 19.3 GH-38 — dependency declaration and reproducible environment are incomplete at repository root (HIGH / UNKNOWN)

The root tree has no `pyproject.toml`, root `requirements.txt`, `Pipfile`, `poetry.lock`, `uv.lock`, `package.json`, or Dockerfile detected by the inspected filename inventory. The only requirements-like file found is `AAPS/integrations/commons-requirements.txt`, containing a Git dependency pinned to commit `7e2020a686d4e167aefd5b1be296558574d8091d`.

This does not prove that the entire Python codebase is standard-library-only. The absence of a central manifest means a clean environment cannot be assumed reproducible from the root repository instructions alone.

**Required remediation:**
1. Inventory imports and runtime entry points by deployable component (core, media workers, AAPS adapters, validators, CI tools); distinguish stdlib, first-party, optional and third-party dependencies.
2. Establish one authoritative packaging/environment definition per independently runnable component; avoid inventing a monolithic dependency set if components have different runtime needs.
3. Pin supported Python versions and tested ffmpeg/ffprobe capabilities; define optional media extras separately from core-only tests.
4. Add a lock or fully pinned constraints with hashes where appropriate; document the supported installation path and clean-room test.
5. Add CI that creates a clean environment from the declared manifests and runs the component's required test suite.
6. Add dependency review / vulnerability monitoring for declared ecosystems. Until the complete dependency graph and alerts are inspected, vulnerability posture remains UNKNOWN.

### 19.4 GH-39 — repository navigation and GitHub community standards are incomplete (HIGH)

The inspected root contains `README.md`, `LICENSE`, `CITATION.cff`, `SECURITY.md`, and `.github/CODEOWNERS`. The following expected collaboration/navigation artifacts were not found in the recursive tree:
- `CONTRIBUTING.md`
- `CODE_OF_CONDUCT.md`
- `SUPPORT.md`
- `.github/ISSUE_TEMPLATE/`
- `.github/PULL_REQUEST_TEMPLATE.md`
- `docs/README.md` (documentation landing/index)

The README is 25,930 bytes and includes multiple generations of product identity and technical descriptions. It has useful architecture detail, but a first-time contributor still needs a short current entry route: what the repository is, what is currently runnable, how to install, how to run tests, what is paused, what is a sandbox demonstration, and how to contribute safely.

**Required remediation:**
1. Rewrite the README opening as a concise current project contract: purpose, current state, non-goals, supported entry point, quickstart, test command, production-vs-sandbox distinction, and links to canonical docs.
2. Create a docs landing page with a stable route: README → Quickstart → Architecture / Contracts → Decisions / Provenance → Development & Tests → Runtime / Production Acceptance → Security / Support.
3. Add CONTRIBUTING with environment setup, dependency installation, test selection, style/lint rules, evidence expectations, PR scope, branch conventions and review flow.
4. Add a Code of Conduct with a real reporting/contact route and moderation process; add SUPPORT with supported scope and response expectations.
5. Add issue forms/templates for bug reports, feature proposals, security-safe reporting guidance and evidence gaps; add a PR template requiring intent, scope, risks, tests, artifact impact, rollback and evidence.
6. Add a changelog/release policy linking releases to tags, manifests, checksums and accepted artifacts. Do not present draft or sandbox runs as releases.

GitHub's repository guidance explicitly recommends README and repository security features, and identifies contribution guidelines, code of conduct and license as collaboration expectations. Its PR standardization guidance describes templates, code owners, protected branches and rulesets as mechanisms to make review consistent. See references in the audit bibliography: GitHub Docs “Best practices for repositories”, “Managing and standardizing pull requests”, and “Contributing to open source”.

### 19.5 GH-40 — duplicate CODEOWNERS and broad single-owner routing weaken review structure (MEDIUM)

Both root `CODEOWNERS` and `.github/CODEOWNERS` exist. GitHub precedence makes `.github/CODEOWNERS` the effective file; it currently assigns all files and `/.github/` to `@rtynbirf`. The root duplicate is ignored by GitHub's lookup order and creates maintenance ambiguity.

**Required remediation:**
1. Keep one canonical `.github/CODEOWNERS`; remove the redundant root copy only in a dedicated cleanup PR after checking branch-specific copies and references.
2. Define ownership by sensitive domain (workflows/security, runtime/core, media pipeline, production assets, contracts/schemas, docs) only where actual qualified reviewers with write access exist.
3. Protect the CODEOWNERS file itself.
4. If owner approval is part of the desired control, configure the branch ruleset to require code-owner review; a CODEOWNERS file alone does not enforce approval.
5. Do not invent teams or reviewers that do not exist or lack write access. Until reviewer permissions and the effective ruleset are confirmed, domain review coverage is UNKNOWN.

### 19.6 GH-41 — SECURITY.md promises are not matched by verified repository settings (HIGH / UNKNOWN)

The current `SECURITY.md` directs reporters to Private Vulnerability Reporting and states a 24-hour acknowledgement target. It also refers to legacy genesis-v05-specific witness and ledger paths. The available repository API checks did not establish that Private Vulnerability Reporting, secret scanning, push protection, Dependabot alerts, or code scanning are enabled. The file's statement that artifacts are JSON-only and contain no secrets is not an adequate substitute for scanning and access controls.

**Required remediation:**
1. Verify and record the actual status of Dependabot alerts, secret scanning, push protection, code scanning, dependency graph, private vulnerability reporting and Actions permissions in repository settings.
2. If a capability is unavailable on the current plan or not enabled, state that accurately and provide a safe alternative contact path.
3. Update SECURITY.md with supported branches/versions, exact reporting path, response commitment owner/timezone, disclosure policy, secret revocation procedure, evidence preservation, escalation and remediation/release process.
4. Remove or clearly label legacy component-specific procedures that no longer describe the supported repository.
5. Add secret scanning and dependency scanning checks where available; ensure test logs and uploaded artifacts are also covered by secret-handling policy.
6. Do not claim a 24-hour SLA or enabled private channel until both have been verified operationally.

### 19.7 GH-42 — dependency and Python environment inventory remains incomplete (MEDIUM / UNKNOWN)

The root codebase contains 283 Python files and 141 `test_*.py` files, but no root dependency manifest or environment lock was found. A filename count does not establish test quality, runtime import closure, or production readiness.

**Required remediation:** build an import-to-component matrix, map every runnable entry point to its environment, run clean-environment import smoke tests, identify optional integrations, and maintain a supported Python/ffmpeg/ffprobe compatibility matrix. Generate SBOMs for releaseable components and attach them to release evidence. No global dependency-security percentage is assigned until the graph and alert state are available.

### 19.8 GH-43 — production status records require explicit precedence and machine consistency (HIGH)

The production roadmap contains historical entries describing EP001/EP002 releases and older percentages, while its latest v1.9 section (2026-12-21) says:
- EP001: G0–G7 PASS (8/8);
- EP002: G0–G7 PASS (8/8);
- EP003: G0–G3 PASS, G4–G7 NOT_STARTED (4/8);
- EP004: all gates NOT_STARTED (0/8);
- total 20/32 PASS = 62.50% gate coverage;
- project status PAUSED;
- all four episodes have `production_status: BLOCKED` and `release_authorization: SUSPENDED`;
- the two earlier releases remain historical records and do not authorize resuming production.

The roadmap itself states that 20/32 is gate coverage, not a finished-film percentage. Earlier v1.3 conceptual readiness (~60%) and v1.5 statements must not be used as current product-completion measures.

**Required remediation:**
1. Make `PRODUCTION_PIPELINE.json` the sole machine-readable current status source; generate the roadmap status table and summary metrics from it.
2. Mark all historical status tables and release events with explicit as-of timestamps and superseded/current labels.
3. Add a validator that rejects contradictions between global pause, per-episode production status, release authorization and gate statuses.
4. Separate `gate_coverage`, `artifact_completion`, `production_acceptance`, `release_authorization` and `publication_status`; never collapse them into one percent.
5. Require a signed/authorized resume event with exact scope and provenance before any production workflow can execute. A historical G7 PASS is not a current authorization.
6. Add a regression test that confirms a PAUSED/SUSPENDED project cannot start production or publish, even if historical gate evidence is PASS.

### 19.9 GH-44 — sandbox media proof, production episode evidence and release acceptance must remain separate (HIGH)

The inspected `test_one_run_real_media_v07.py` creates synthetic color-source imagery and a synthetic H.264/AAC clip with ffmpeg, then checks the generated file with ffprobe and verifies manifest/hash linkage. This is a valuable end-to-end technical test, but its own docstring explicitly says the files are synthetic test media and do not touch paused production materials.

The inspected `test_genesis_core_media_v09.py` also asserts that sandbox execution returns a HOLD release decision and that production mode is blocked by the active pause. This is correct fail-closed behavior, not a production release.

**Required remediation / feature proposals:**
- Keep separate typed records for `CI_TEST_ARTIFACT`, `SANDBOX_MASTER`, `PRODUCTION_CANDIDATE`, `PRODUCTION_MASTER`, and `RELEASE_PACKAGE`.
- Make artifact promotion explicit and gated; never promote based only on file extension, successful ffprobe, or CI green.
- Add a production acceptance bundle with source/rights provenance, screenplay and creative approvals, character continuity, scene coverage, voice/ADR inventory, music/SFX, final mix, duration, frame rate/resolution/codecs, loudness, subtitle QC, visual review, independent QA, master hash and human sign-offs.
- Add an immutable run manifest linking Intent, process ontology, DAG, worker/provider versions, input hashes, outputs, QA evidence and release decision.
- Preserve the existing production pause: test and sandbox work may continue only within authorized non-production scope; no render/record/edit/release/publication of paused production material.

### 19.10 Current PR #54 check observation

PR #54 remains OPEN and DRAFT, with 11 commits and one changed file. At the inspected head `0af0bbf33e3615f39f26e4880e924de4dce8b238cf964cce45c1c5cf55f3c9`, the workflow-runs query returned one completed run, `А ПОЧЕМУ? — agent PR gate`, conclusion SUCCESS. It does not establish that all required check contexts ran; the earlier exact-head evidence in §18.11 remains applicable until the required contexts are independently observed. A green result for this single workflow is not a blanket PR pass.

### 19.11 Updated GitHub hygiene scorecard (explicit scope)

This is a presence/structure checklist, not a GitHub certification or product-completion score. A positive item means the artifact exists, not that it is high quality or configured correctly.

| Check | Result | Status |
|---|---:|---|
| README exists | 1/1 | PARTIAL (stale/mixed first-screen narrative) |
| LICENSE exists | 1/1 | PASS (presence only; legal compatibility not audited) |
| CITATION.cff exists | 1/1 | PASS (presence only) |
| SECURITY.md exists | 1/1 | PARTIAL (legacy references/settings unverified) |
| CONTRIBUTING.md | 0/1 | FAIL |
| CODE_OF_CONDUCT.md | 0/1 | FAIL |
| SUPPORT.md | 0/1 | FAIL |
| Issue templates | 0/1 | FAIL |
| PR template | 0/1 | FAIL |
| Single unambiguous CODEOWNERS | 0/1 | FAIL (two files; one effective) |
| Docs landing index | 0/1 | FAIL |
| Dependabot config exists | 1/1 | PARTIAL (Actions only; alert state unknown) |
| Main ruleset exists | 1/1 | PARTIAL (required-check semantics gap already GH-29) |
| Workflow inventory | 15/15 | PASS (inspection coverage only; GH-29–GH-36 defects remain) |
| Root dependency manifest/lock | 0/1 | FAIL / UNKNOWN (component-local dependency file exists) |

Presence score: **7/15 = 46.7%** when partial items count as present (README, LICENSE, CITATION, SECURITY, Dependabot config, main ruleset, workflow inventory). This is a structural presence score only; partial-quality items are not treated as fully compliant. This checklist differs from earlier 10/15 and 6/15 rubrics (§3.1, §12.7, §16.7, GH-27); do not merge them. The 15/15 workflow figure measures file-inspection coverage, not workflow correctness.

### 19.12 Prioritized repository remediation plan

**P0 — protect truth, release state and required checks**
1. Required `integrity-contracts` context must be emitted for every relevant PR; prove with exact-SHA tests for docs-only, unrelated, workflow-only, integrity-code, rename/delete and merge-queue cases where enabled.
2. Enforce global production pause and suspended authorization at the actual production entry point, not only in documentation.
3. Make the production pipeline summary generated from the machine-readable registry and reject contradictory state.
4. Fix previously recorded fail-open scanner behavior (PR #41): overall PASS must be required for exit 0; any PARTIAL/UNKNOWN/FAIL must remain non-zero while still writing the diagnostic report.
5. Repair `pentad` journal concurrency/retry false-success and split source-account read-only discovery from write-enabled publication (GH-30/GH-31).

**P1 — make the repository maintainable and reproducible**
6. Add README quickstart/navigation, docs index, CONTRIBUTING, CODE_OF_CONDUCT, SUPPORT, issue forms and PR template.
7. Establish component dependency manifests, lock/constraints and clean-environment CI.
8. Add artifact/media registry, LFS/external storage decision and narrowly scoped ignore rules.
9. Consolidate CODEOWNERS and require appropriate review for critical paths.
10. Verify SECURITY.md reporting channel and repository security settings; add secret/dependency scanning where available.
11. Separate configuration validation from production release acceptance (GH-33), and CI synthetic media from accepted production masters (GH-34).

**P2 — stronger long-term engineering capability**
12. Generate SBOMs and dependency/action provenance inventories; verify canonical upstream SHA identity and transitive action dependencies (GH-36).
13. Add artifact lifecycle/retention, immutable release bundles and restore drills.
14. Add machine-readable test coverage by capability and production path; report tests run, skipped, flaky and untested separately.
15. Generate docs/workflow/repository inventories from source rather than hand-maintained counts; detect stale snapshots and link rot.

### 19.13 Sources and scope

GitHub official guidance consulted:
- Best practices for repositories: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- Managing and standardizing pull requests: https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- About code owners: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners
- Quickstart for securing your repository: https://docs.github.com/en/code-security/getting-started/quickstart-for-securing-your-repository
- Dependency review: https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-review

External guidance is used as an orientation and verification checklist, not as a substitute for GENESIS's own design decisions.

This update modifies only `docs/REPOSITORY_AUDIT_2026-12-24.md` on the audit branch. It does not change `main`, application code, production files, media assets, workflows, repository settings, secrets, rulesets or production authorization.


---

## 20. Evidence update 1.1 — exact current PR #54 checks and README drift (2026-12-24)

### 20.1 Current repository snapshot

- Repository API reports default branch `main`, `pushed_at=2026-12-24T06:13:08Z`, and `open_issues_count=23`. GitHub's `open_issues_count` includes open pull requests; it must not be reported as 23 standalone Issues.
- Current `main` tree SHA remains `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`, with 1,274 entries. The audit PR has not changed `main`.
- PR #54 remains OPEN, DRAFT, base `main`, 13 commits, one changed file, latest head `f974fbefcdc1ca4979aad8f917f22d450d7266ef41e553d9e285505a413f1bb7`. The PR is mergeable according to its metadata, but remains draft and has no merge authorization.

### 20.2 GH-45 — PR #54 has a skipped gate; previous broad “CI success” wording is insufficient (HIGH)

Exact check-runs API for PR #54 HEAD `f974fbef...` returned three check runs:

| Check | Conclusion | Interpretation |
|---|---|---|
| `genesis` | SUCCESS | `genesis-v05-watch.yml` push workflow |
| `selftest` | SUCCESS | `apo-chemu-agent-pr-gate.yml` selftest job |
| `agent-pr-gate` | SKIPPED | conditional job did not run |

The `agent-pr-gate` job has this condition:
`github.event_name == 'pull_request' && (startsWith(github.head_ref, 'agent/') || startsWith(github.head_ref, 'review/'))`.
PR #54 branch is `audit/repository-assessment-2026-12-24`, so this job is skipped by design. This does not imply the audit PR should run the agent-specific policy checker; it does mean the check context must not be treated as a successful completed check if the branch ruleset requires it.

The `integrity-contracts.yml` workflow itself is path-filtered to integrity-specific source/tests/docs and is not expected to run for a documentation-only audit report. Therefore the exact check list alone does not prove whether the repository's required check configuration is correct. The effective branch ruleset and exact required contexts must be inspected and matched to workflow behavior.

**Correction to earlier report wording:** “the gate succeeded” is not an adequate description of PR #54. The selftest succeeded, the separate `genesis` workflow succeeded, and the conditional `agent-pr-gate` job was SKIPPED. No `integrity-contracts` check run is present for this docs-only change.

**Remediation:**
1. Decide whether agent policy gate is required for every PR or only `agent/*` and `review/*`. If only those branches, do not require its job as a universal required check; if universal, redesign the workflow so it emits a meaningful PASS/SKIP-with-neutral semantics or a separate always-run aggregate gate.
2. Required checks must correspond to stable job-level check names, not an ambiguous workflow label.
3. For path-filtered workflows, add an always-run aggregate gate that explicitly reports NOT_APPLICABLE only when no relevant files changed, and make the required check itself complete successfully under a documented policy.
4. Test docs-only, audit-branch, ordinary feature, agent, review, integrity-source, workflow-only and merge-queue PR cases against exact HEAD SHAs.
5. Read the actual main ruleset and required-check source-app restrictions before changing settings. Do not remove required checks merely to make PR #54 green.

### 20.3 GH-46 — README's embedded repository passport is materially stale (HIGH)

The current README still displays a generated passport with:
- 343 files;
- 29 folders;
- 188 commits;
- updated 2026-12-16;
- one release.

The current main tree inventory in this audit has 1,191 files and 83 directories (1,274 total tree entries), so the visible README passport is stale by a factor of about 3.47 for file count and 2.86 for directory count. The README's opening product identity also foregrounds GENESIS v0.5 and references older project lineage, while the repository contains later engine/runtime/production systems and an explicit production HOLD state in its current production documents.

This is not just cosmetic: it misleads visitors about the scope, current entry point and supported status.

**Remediation:**
1. Replace manually maintained counts with a deterministic generator driven by the exact Git tree SHA; include generation timestamp and source SHA.
2. Make the first screen explain current GENESIS Engine identity and status, distinguish sandbox capability from production authorization, and link to current architecture, quickstart and production-state manifest.
3. Move historical v0.5 narrative into a clearly marked history section or historical document; retain attribution and traceability rather than deleting it.
4. Add a CI freshness test that regenerates the passport and fails on a diff.
5. Do not generate “release count” from tags alone without a release policy defining what counts as an authorized product release.

### 20.4 Correction to current CI evidence

At the exact PR #54 head `f974fbef...`, GitHub Actions reported:
- `genesis-v05-watch` push run: SUCCESS;
- `А ПОЧЕМУ? — agent PR gate` pull_request run: workflow SUCCESS, but within it `selftest=SUCCESS` and `agent-pr-gate=SKIPPED`.

Thus “two workflows successful” must not be conflated with “all required checks passed.” The exact job-level conclusions above are authoritative for this snapshot. No evidence is supplied here that all other required checks were emitted or satisfied.

### 20.5 New next-step order

**P0**
1. Inspect current main ruleset and required-check names; reconcile with job-level checks from all path-filtered workflows.
2. Determine expected policy for the agent-only gate and prevent a skipped required job from silently blocking unrelated PR classes.
3. Fix README passport generation and stale first-screen identity.

**P1**
4. Add the repository collaboration files and docs index from GH-39.
5. Build dependency manifests and clean-environment tests from GH-38/GH-42.
6. Establish the media/artifact lifecycle registry from GH-37.
7. Verify repository security feature settings against the public-repository feature matrix; do not assume every Advanced Security feature has the same plan requirements.

**P2**
8. Add capability-level evidence coverage, SBOM, artifact attestations and release provenance where available.
9. Add end-to-end production acceptance only after the production pause is explicitly and validly lifted; until then, preserve fail-closed HOLD behavior.

This section is an evidence correction and extension only. It does not modify `main`, application code, workflow definitions, branch rulesets, security settings, secrets, production artifacts or production authorization.


---

## 21. Evidence correction — GitHub skipped-job semantics and exact ruleset (2026-12-24)

### 21.1 Active main ruleset confirmed

Direct read of repository ruleset `main-stream0-gate` (ID `30273547`) confirms active enforcement on `refs/heads/main`, with strict required status checks:
- `agent-pr-gate`
- `selftest`
- `integrity-contracts`

The ruleset also denies non-fast-forward updates and branch deletion. The separate branch-protection endpoint returned 403 (resource not accessible to this integration); the ruleset endpoint was readable. Therefore the exact active ruleset is confirmed, while other branch-protection settings outside this ruleset remain UNKNOWN.

### 21.2 Correction to §20.2 — skipped job is not automatically a failed required check

GitHub's official status-check documentation states that a skipped job reports `Success` and is treated as success for dependent checks. Therefore the earlier wording that a skipped `agent-pr-gate` must not be treated as a successful completed check was too strong and is corrected here.

At exact PR #54 HEAD `a1a6b18b69d6549744bc6a60829613a0639a19d75cbc959d05b85af0d2e09ffd`, observed check-runs are:
- `selftest`: SUCCESS
- `genesis`: SUCCESS
- `agent-pr-gate`: SKIPPED (the workflow condition limits this job to `agent/*` and `review/*` branches)
- `integrity-contracts`: no check-run observed

Interpretation:
1. `agent-pr-gate=SKIPPED` is a successful GitHub job conclusion, not a failing check. The policy question remains whether a globally required context whose substantive job only runs on two branch prefixes expresses the intended admission policy.
2. `integrity-contracts` is a separate unresolved required-check concern. Its workflow has path filters, and no check-run was observed for this documentation-only PR. GitHub documents that a workflow skipped by path filtering can leave its associated required check pending. Exact merge-blocking state must be read from the PR's merge/check UI or status API; absence from the check-runs list alone is not proof of a failure or success.
3. Do not “fix” this by weakening the ruleset. Prefer a stable always-on required aggregator that reports PASS or an explicit successful NOT_APPLICABLE after evaluating changed paths, while the expensive domain-specific test job runs conditionally. Test docs-only, feature, agent, review, integrity-source, workflow-only and merge-queue cases.

### 21.3 PR #53 exact-head checks

PR #53 (`fix/gh23-pr-path-filters`) remains OPEN and DRAFT at head `c6a1b4cc9e13db4990ec10b87ba7b4afd1e69a61b065fa113f0dfd6d5799c4e3`. Its exact-head check-runs include successful `selftest`, `genesis-read-only-contract`, and `validate-reconstruction` runs; `agent-pr-gate` is SKIPPED by its branch condition. The two workflow path-filter additions are present in the PR diff. The two relevant workflow checks have not yet been demonstrated as successful on the exact PR head in the returned check-run snapshot; keep the PR draft until exact-head evidence confirms both intended workflows ran.

### 21.4 Current topology and scope guard

The live open-PR collection currently contains 23 open PRs (not 21). The repository metadata's `open_issues_count=23` includes PRs and must not be described as 23 standalone issues. The main branch still points to `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`; the audit PR remains separate and has not changed main.

The production pipeline manifest remains version 1.9 (updated 2026-12-21) and declares project status PAUSED, an ACTIVE project-wide operational freeze, and release authorization SUSPENDED for the four listed episodes. The freeze explicitly permits read-only audit and work on the enforcement mechanism, but prohibits creative/production execution, media generation, recording, editing, QC as a production stage, packaging, release and publication until the specified user approval and resume decision are recorded. Gate coverage (20/32 = 62.5%) and historical released-episode records must not be presented as current production authorization or as a completed-production percentage.

### 21.5 Required follow-up

- Inspect the merge-box state and exact required contexts on PR #53 and #54; do not infer from workflow-level green alone.
- Build an always-on required-check aggregator for the three required contexts, with explicit domain applicability and merge-queue coverage.
- Retain the production freeze; continue read-only repository, workflow, runtime and artifact-provenance audits only.
- Treat every status as evidence with source SHA, observation time, scope and freshness; regenerate counts rather than copying stale snapshots.


---

## 21. Evidence update 1.2 — fresh repository tree and GitHub community/security baseline

Snapshot retrieved during this audit continuation (2026-12-24):

- Repository: `genesis-engine-project/genesis`
- Default branch: `main`
- Last push: `2026-12-24T06:17:46Z`
- Repository updated: `2026-12-22T23:26:01Z`
- Open issue counter reported by repository API: `23` (GitHub's repository counter can include open PRs; do not present this as a standalone issue count).
- Current main tree SHA: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`
- Current tree entries: `1274` (includes directories and files).
- Current PR #54: `open`, draft=`true`, head=`undefined`, commits=`15`, changed_files=`1`.

### GH-47 — Community-health baseline must be checked at exact expected paths (MEDIUM)

Current main tree check:
- Present at repository root: README.md, LICENSE, SECURITY.md, CODEOWNERS, CITATION.cff, CHANGELOG.md.
- Missing at repository root: CONTRIBUTING.md, CODE_OF_CONDUCT.md, SUPPORT.md.
- `.github/ISSUE_TEMPLATE/` directory present: false.
- `.github/PULL_REQUEST_TEMPLATE.md` present: false.
- `.github/dependabot.yml` present: true.

These are GitHub discoverability conventions, not universal legal requirements. GitHub supports contribution guidelines in root, `docs`, or `.github`; CODE_OF_CONDUCT and templates are useful for healthy collaboration. The audit must record path, contents, last update and operational use, not merely a boolean existence check.

**Remediation:** create concise project-specific CONTRIBUTING, SUPPORT and Code of Conduct documents; add issue forms for bug, feature, production incident and evidence correction; add PR template requiring intent, scope, changed contracts, risk, tests, rollback, artifact/evidence references and whether the change affects production authorization. Do not copy generic templates blindly.

### GH-48 — security posture is not proven by a configuration file (HIGH)

A Dependabot YAML file alone does not establish:
- dependency graph enabled;
- Dependabot alerts enabled;
- version updates enabled for every ecosystem in use;
- secret scanning and push protection effective;
- code scanning/CodeQL actually producing fresh alerts;
- private vulnerability reporting enabled;
- artifact attestations generated and verified for releases.

GitHub documents dependency graph/SBOM, Dependabot, repository rulesets and artifact attestations as distinct capabilities. Some advanced features have plan or public-repository eligibility constraints.

**Remediation:** create a security capability matrix with columns: feature, eligibility, setting state, last successful execution, alert state, owner, evidence URL, exception/expiry. Verify settings through repository Security/Settings APIs and UI where API access is unavailable. Never label a feature ENABLED from workflow presence alone.

### GH-49 — README and generated passport need a single source of truth (HIGH)

The previous GH-46 finding remains open until the README content is actually updated and CI verifies regeneration from the exact tree SHA. A generated metric must identify its source commit, generation method, timestamp and scope. File count and directory count must be defined (tracked blobs vs all tree entries; exclude git submodules or count explicitly). Historical product descriptions must be preserved but clearly marked as historical.

### GH-50 — score methodology must separate existence, quality, execution and evidence (HIGH)

The earlier 7/15 (46.7%) metric is only a narrow structural-presence count and must not be used as “GitHub compliance” or “repository readiness.” The audit should maintain four independent scores:
1. **Presence** — expected artifact/config exists at a defined path.
2. **Conformance** — content and configuration meet a stated acceptance criterion.
3. **Operation** — the mechanism ran successfully on a representative event.
4. **Evidence freshness** — the proof refers to the current commit/config and has not expired.

For any weighted score, publish numerator, denominator, item weights, partial-credit rules, exclusions, evidence refs and UNKNOWN count. UNKNOWN must not be silently counted as PASS. Avoid one aggregate percentage for unrelated dimensions.

### GH-51 — repository cleanup must be migration-safe (HIGH)

Before moving files:
1. Produce path inventory and file ownership map.
2. Build Python import graph and entry-point map.
3. Scan workflow references, docs links, scripts, packaging config, Docker/build files and external consumers.
4. Detect duplicate content by hash, but classify generated/vendor/fixtures/assets before deletion.
5. Define canonical path and compatibility window.
6. Move in small batches; preserve history where possible; add temporary compatibility shims where required.
7. Run tests and path-reference scans after each batch; provide rollback commit.
8. Remove obsolete paths only after usage evidence and deprecation window.

### New acceptance features

- **Community Health Gate:** exact-path and content validation for project guidance and templates.
- **Security Posture Evidence:** API-backed state plus last-run proof, not config-file inference.
- **Repository Passport Generator:** deterministic inventory generated from the audited commit.
- **Audit Scorecard v2:** four-axis scoring (presence/conformance/operation/freshness) and explicit UNKNOWN accounting.
- **Safe Migration Planner:** dependency-aware moves, path rewrite plan, compatibility shims, rollback and post-move verification.
- **Issue-to-evidence trace:** every defect has reproduction, expected/actual, severity rationale, owner, fix PR, regression test and closure evidence.

This update does not modify `main`, source code, workflow definitions, repository settings, rulesets or production authorization.


---

## 22. Evidence update 1.3 — correction of CI interpretation and GitHub requirements (2026-12-24)

### 22.1 Critical correction: skipped GitHub Actions jobs do not necessarily block a PR (GH-45 clarification)

The previous GH-45 text correctly observed that `agent-pr-gate` was skipped because the audit branch does not match the workflow's `agent/*` or `review/*` condition. However, the earlier statement that a skipped job may itself remain an unsatisfied required check and block the PR was too broad and must be corrected.

GitHub's current documentation states:
- a job skipped by a job-level condition reports **Success** and does not prevent merging, even if required;
- a workflow skipped by branch/path filtering can leave an associated required check Pending and block merging;
- required-check behavior must be assessed at the exact check context, event, source app and ruleset configuration.

Therefore GH-45 is not yet a confirmed merge blocker. It is a **policy clarity / coverage issue** until the exact ruleset and check contexts prove otherwise. Do not change the workflow or ruleset on the basis of the SKIPPED label alone.

**Required verification:**
1. Read the effective ruleset/branch-protection configuration for `main`.
2. Record every required check's exact context/name and expected source app.
3. Inspect the check suite and check-run conclusions on representative PR HEAD SHAs for docs-only, normal feature, agent, review, integrity-source, workflow-only and merge-queue changes.
4. Distinguish skipped job conclusions from workflows that never ran due to path/branch filters.
5. Keep the existing protection until evidence demonstrates a mismatch and a reviewed fix is ready.

Official references: GitHub Docs, “Status checks” and “Troubleshooting required status checks” (checked 2026-12-24).

### 22.2 GH-52 — repository standards should be expressed as a tested repository contract (HIGH)

The report should not treat the GitHub recommended file list as a universal mandatory checklist. GitHub recommends a README, license, contribution guidelines, citation information and code of conduct to communicate project expectations; community-health files can be in supported locations, and issue/PR templates must be on the default branch to be offered automatically.

Create a repository contract with:
- required vs recommended vs project-specific items;
- supported GitHub discovery locations;
- content acceptance criteria;
- owner and review cadence;
- machine validation where practical;
- exception rationale and expiry.

Do not mark a repository “non-compliant” solely because an optional community file is absent. Conversely, do not mark it healthy merely because a file exists: validate content and actual use.

### 22.3 GH-53 — security feature inventory must be based on eligibility and live state

For this public repository, GitHub documents availability of several baseline security capabilities for public repositories, including dependency graph, Dependabot alerts, secret scanning and code scanning; advanced features and private-repository entitlements vary by plan. SBOM export and artifact attestations are separately documented capabilities.

**Remediation:** inventory each feature as one of:
- ELIGIBLE_AND_ENABLED (setting/API evidence),
- ELIGIBLE_BUT_DISABLED,
- NOT_ELIGIBLE (documented plan/repository limitation),
- UNKNOWN (no settings evidence),
- ENABLED_BUT_UNVERIFIED (configuration exists, execution not proved).

Do not report CodeQL/secret scanning as enabled from workflow files alone. Capture current alert state, latest successful scan timestamp and branch coverage.

### 22.4 GH-54 — workflow path-filtering requires a non-skippable contract check

Where a required workflow uses `paths` or `paths-ignore`, a PR outside the path set may not create the expected check, leaving it pending. The recommended design is to have a stable required workflow/job always start on `pull_request`, calculate whether specialized validation is applicable, and finish with an explicit result:
- PASS — required applicable validation passed;
- NOT_APPLICABLE — change is outside the specialized scope, with machine-verifiable reason;
- FAIL — applicable validation failed;
- ERROR — evaluator could not determine applicability.

The stable aggregator itself must always complete; specialized jobs may be conditionally skipped. This avoids conflating “workflow never ran” with “job ran and was skipped.”

### 22.5 Updated percentage policy

The previous 46.7% is retained only as a historical score for the old 15-item structural checklist. It is not a current GitHub compliance percentage. Recompute only after publishing the itemized checklist and evidence.

New scorecard columns:
- existence (0/1/UNKNOWN),
- content conformance (0/1/UNKNOWN),
- event execution (0/1/UNKNOWN),
- evidence freshness (timestamp + source SHA),
- scope applicability,
- weight and rationale.

A valid report must show both completion among applicable items and evidence coverage among all items. UNKNOWN must remain visible and cannot be counted as success.

### 22.6 Next audit batch

**P0:** obtain and inspect main's effective ruleset/branch protection and required check contexts; verify exact PR #41/#53/#54 check suites; establish always-run aggregate CI design only if evidence confirms path-filter gaps.

**P1:** finish community-health files/templates on a review branch; build generated README passport; validate security settings and latest scans; inventory workflow permissions and third-party action pinning.

**P2:** dependency-aware migration map; package/install reproducibility; SBOM and artifact provenance; end-to-end media acceptance with evidence bound to final master hash.

This section corrects the interpretation; it does not alter workflow YAML, main, branch rulesets, security settings or production authorization.


---

## 23. Evidence update 1.4 — actual main ruleset retrieved (2026-12-24)

### GH-55 — active ruleset requires three exact check contexts (HIGH; directly verified)

The repository rulesets API returned one active repository ruleset targeting only `refs/heads/main`:

- Name: `main-stream0-gate`
- Enforcement: `active`
- Strict required status checks: `true`
- Required contexts:
  1. `agent-pr-gate`
  2. `selftest`
  3. `integrity-contracts`
- Deletion and non-fast-forward restrictions are enabled.
- Bypass actors: none; current user bypass: never.

This is stronger evidence than the earlier inference from a PR's mergeable state. The ruleset is real and active.

**Interpretation with GitHub check semantics:**
- `agent-pr-gate` may be skipped by its job-level branch condition; GitHub documents skipped jobs as Success for required-check evaluation. This alone is not a defect.
- `selftest` must report a completed successful check for the exact proposed merge SHA.
- `integrity-contracts` is the highest-risk context to validate against path filtering. If the workflow itself is skipped because the PR does not touch its watched paths, GitHub may leave the required check Pending and block the PR. If a job inside an invoked workflow is conditionally skipped, that is a different case.
- The API currently exposes PR #54 as mergeable, but this metadata does not substitute for inspecting the exact check suite and ruleset evaluation at merge time.

### GH-56 — direct branch-protection endpoint is not readable with current integration permissions (UNKNOWN)

The branch protection endpoint returned HTTP 403 `Resource not accessible by integration`. The repository rulesets endpoint was readable and confirms the active ruleset above. Therefore:
- Do not claim that classic branch protection settings have been fully audited.
- Continue to treat effective protection as “ruleset confirmed; classic branch protection unknown.”
- Do not weaken rulesets or required contexts to work around an API permission gap.

### GH-57 — latest audit commit has no PR workflow run visible yet (OBSERVATION)

For audit commit `4f28cf6d37eb454567766a8d3384914e0fc344cb3d0a406501530282224a18a2`, the GitHub workflow-runs query filtered to `pull_request` returned no runs at retrieval time. This is not a CI pass and not proof of failure; status is **NO RUN FOUND / UNKNOWN**. Recheck after GitHub has had time to enqueue workflows and inspect the commit's check-runs/statuses directly.

### P0 action

1. Inspect `integrity-contracts.yml` trigger and path filters, then test a docs-only PR to establish whether `integrity-contracts` is emitted.
2. Inspect exact check-runs and commit statuses for PR #41, #53, #54 and a PR touching integrity paths.
3. Confirm whether each required context is generated by the intended GitHub App/source.
4. Add an always-triggered stable aggregate check only if tests prove path-filtered required contexts can remain Pending.
5. Preserve strict mode, no-bypass policy, deletion protection and non-fast-forward protection.

This update is based on the live rulesets API response. Classic branch protection remains inaccessible through the current integration and is explicitly UNKNOWN. No repository settings or workflow files were changed.


---

## 13. Evidence update 0.9 — production catalogue status and source provenance (2026-12-24)

### 13.1 The 1,585-item catalogue is structurally registered, not implemented

Checked directly on `main`:
- Source catalogue: `GENESIS/production/full-cycle-1585/SOURCE_ITEMS_001_1585.md`.
- Machine registry: `GENESIS/production/full-cycle-1585/full_cycle_registry_1585.json`.
- Validator: `validate_full_cycle_registry.py`.
- Mutation tests: `test_validate_full_cycle_registry.py`.
- CI: `.github/workflows/full-cycle-1585-validation.yml`.

The machine registry contains exactly **1,585 item rows**, **71 stages**, **17 work packages**, and **25 cross-cutting systems**. However, the current status distribution is:

| Registry status | Items |
|---|---:|
| NOT_STARTED | 1,585 |
| SPECIFIED | 0 |
| IMPLEMENTED | 0 |
| TESTED | 0 |
| ACCEPTED | 0 |

Therefore, **0/1,585 catalogue operations are currently marked as specified, implemented, tested or accepted in the registry**. This is a catalogue-status metric only; it is not a claim that GENESIS has no working engine code. The repository separately contains runtime, planner, real-video adapter, visual-QA and creative-discovery modules with tests.

### 13.2 What the existing 1,585 validation actually proves

The validator checks source numbering, 71 stage ranges, item-title parity, registry coverage, 17 work-package ownership, cross-cutting ownership and QA-independence safeguards. Its mutation suite currently contains 17 test methods.

The workflow runs this catalogue validator and its mutation tests. It does **not** execute the 1,585 production operations, create a film, or certify their completion. Passing this workflow must be described as **catalogue integrity PASS**, never as **production cycle 100% complete**.

### 13.3 Source-provenance drift — investigation required (MEDIUM)

The repository's `SOURCE_ITEMS_001_1585.md` identifies its source as Library file `ПРОИЗВОДСТВО(3).txt`, version 1. The current conversation now contains `ПРОИЗВОДСТВО(4).txt`, which includes review/correction material and expanded critique. The semantic delta between these versions has not yet been exhaustively reconciled.

Required action:
1. Compare the numbered 1,585 source items and all 71 stage boundaries in versions (3) and (4).
2. Produce a machine-readable delta: added, removed, renamed, moved, split/merged, and commentary-only changes.
3. Preserve the original source and its hash; do not silently overwrite the canonical baseline.
4. Decide which version is authoritative, record the decision and source hash, then regenerate the catalogue registry only through a reviewed change.
5. Add a CI check that the canonical source version/hash and registry metadata agree.

Until reconciliation, mark source authority for the latest user-provided version as **UNKNOWN**, not as a confirmed defect in the current catalogue.

### 13.4 New reporting rule

Every future progress report must keep these metrics separate:
- **Catalogue integrity:** source and registry consistency.
- **Process specification coverage:** items with approved executable contracts.
- **Implementation coverage:** items with code/automation or an assigned human procedure.
- **Test coverage:** items with passing tests on an exact commit.
- **Acceptance coverage:** items with accepted evidence and required human approvals.
- **Production outcome:** real final media artifact, independently checked and accepted.

No single percentage may combine these layers without published weights and evidence.

### 13.5 Immediate production-system priorities

1. Reconcile source versions (3) and (4) before treating the 1,585 catalogue as frozen.
2. Convert 71 stages into addressable process specifications and 17 owned work packages; retain micro-operations as nested steps, not 1,585 flat equal-priority tasks.
3. Establish Core / Standard / Full applicability so a short educational video does not inherit every feature-film operation.
4. Bind every executable process to inputs, outputs, artifact hashes, owner, dependencies, acceptance criteria, retry/rework policy and evidence.
5. Add runtime tests that execute representative end-to-end slices, then expand coverage by risk and reuse; do not bulk-mark registry rows as implemented.
6. Keep the final-media gate separate: actual master, exact duration/FPS, all audio streams, independent media QC, manifest, approvals and release decision.


---

## 14. Live recheck 3 — workflow reliability and GitHub repository hygiene

**Snapshot basis:** `main` tree SHA `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`; audit branch updated separately. This section supplements earlier findings and does not change `main`.

### 14.1 Exact PR #54 required-check state

At exact head `dd15b1bef68c8b1948ba204cb681c9300cd6eec39bb6d2b4219dda9df0d7a178`, the commit check-runs endpoint returned:
- `selftest`: SUCCESS.
- `genesis`: SUCCESS.
- `agent-pr-gate`: SKIPPED.
- `integrity-contracts`: no check run emitted.

The active `main-stream0-gate` ruleset requires `agent-pr-gate`, `selftest`, and `integrity-contracts`. A skipped job inside a workflow that did run is not the same as a workflow skipped by top-level path filtering; confirm the final ruleset evaluation in GitHub's PR merge gate. The absent `integrity-contracts` check remains the confirmed required-context emission defect GH-58.

### 14.2 Workflow structure findings

All 15 workflow files were enumerated. 13/15 use `paths` or `paths-ignore` in at least one event. The required contexts are supplied by workflows with differing trigger and conditional behavior: `agent-pr-gate` is branch-prefix conditional, `selftest` is a job in that workflow, and `integrity-contracts` is path-filtered at workflow level.

**GH-59 — required-check topology is distributed across conditional workflows (HIGH).**
This makes check availability depend on branch naming and finite path lists. Keep the existing ruleset and exact context names, but create one always-triggered PR gate workflow with stable jobs for the required contexts. Evaluate path relevance inside jobs; use an explicit successful `NOT_APPLICABLE` outcome when a check is genuinely irrelevant. Add tests against the live ruleset and branch/path matrix. Never solve this by weakening protection.

**GH-60 — source-account audit can mutate the repository and silently fail to persist its snapshot (MEDIUM/HIGH).**
`.github/workflows/source-account-audit.yml` declares `contents: write` and commits generated audit output to the branch, despite being named/described as a read-only source-account audit. Its snapshot-persistence step has `continue-on-error: true`, so the workflow can finish without durable snapshot publication. Split collection (read-only permissions) from publication (separate narrowly scoped writer); make persistence failure explicit or mark the output `NOT_PERSISTED`. Bind snapshots to source SHA, run ID, schema version, timestamp and SHA-256 manifest.

**GH-61 — Pentad self-write path conflicts conceptually with protected-main governance (DESIGN RISK; runtime UNKNOWN).**
`.github/workflows/pentad.yml` has `contents: write`, commits under `dm/`, and attempts to push directly to the triggering branch. Main is protected by an active ruleset with no bypass actors. The actual push outcome was not tested here; do not report a runtime failure as fact. Prefer immutable run artifacts and a bot PR for durable journal changes. Do not introduce a protection bypass just to make the workflow push.

**GH-62 — GENESIS watch suite has asymmetric PR coverage (MEDIUM).**
`.github/workflows/genesis-v05-watch.yml` runs on every push but restricts PR runs to a finite path list, while the suite includes many runtime, worker, media, semantic-core and final-master tests. Changes outside the PR list may not receive this suite on the PR. This is a confirmed trigger configuration; the full set of omitted source dependencies still requires mapping. Build a test-to-source impact map and validate that every production-critical module receives a PR-time check.

### 14.3 GitHub repository organization

The inspected `.github/` directory contains `.github/CODEOWNERS`, `.github/dependabot.yml`, `.github/social-preview.png`, and `.github/workflows/`. No contributor guide, code of conduct, support page, issue forms, or PR template was found in the checked GitHub-supported root, `.github/`, and `docs/` locations.

**GH-63 — missing contributor/community entry points (MEDIUM; recommendation, not a GitHub hard requirement).**
Add:
- `CONTRIBUTING.md`: supported setup, tests, coding rules, PR workflow, evidence requirements, generated-file and media-fixture policy.
- `CODE_OF_CONDUCT.md`: an enforceable policy with a real reporting route.
- `SUPPORT.md`: support channels, defect/feature intake, and links to private security reporting.
- `.github/ISSUE_TEMPLATE/config.yml` and structured bug, feature, and production/evidence-failure issue forms.
- `.github/pull_request_template.md`: intent, scope, changed artifacts, tests, evidence, risk, rollback, and PASS/FAIL/UNKNOWN/BLOCKED status.

GitHub supports CONTRIBUTING files in root, `docs/`, or `.github/`; issue forms belong in `.github/ISSUE_TEMPLATE/` on the default branch; PR templates can be in root, `docs/`, or `.github/`. Treat these as discoverability and community-quality recommendations, not platform hard requirements.

**GH-64 — duplicate CODEOWNERS files can diverge (LOW/MEDIUM).**
Root `CODEOWNERS` contains `* @rtynbirf`; `.github/CODEOWNERS` contains a wildcard owner and a specific `/.github/` rule. Keep one canonical file, merge intended ownership rules, validate coverage of critical paths, then remove the duplicate in a dedicated reviewed PR. Do not assume comments prove effective ownership.

**Positive controls:** Dependabot is configured for weekly GitHub Actions updates; major bumps are intentionally ignored for checkout, upload-artifact and setup-python. Inspected workflows generally pin common actions to full commit SHAs and declare explicit permissions. Preserve these controls and verify update PRs rather than removing pins.

### 14.4 New feature proposals

1. **Ruleset-to-workflow contract auditor:** parse live rulesets, workflow triggers, job IDs, branch conditions, path filters and status-check source Apps.
2. **PR check-emission matrix:** prove all required contexts appear exactly once for docs-only, workflow-only, source-only, test-only and mixed changes across agent/review/fix/audit branch classes.
3. **Workflow privilege budget:** compare declared token permissions with actual API operations; flag write scopes, persistent credentials and cross-branch pushes.
4. **Artifact publication contract:** distinguish generated, uploaded, committed, attested and independently verified outputs.
5. **Test-to-source impact map:** link production modules to test suites and trigger paths; fail if critical modules lack PR-time validation.
6. **Repository layout linter:** enforce canonical locations for workflows, ownership, community files, templates, docs, generated outputs, media and production artifacts.
7. **One-Run film acceptance record:** bind one intent ID to one Run Manifest, causal graph, worker receipts, media hashes, final master, independent video/audio/continuity/loudness/duration QC and final verdict.

### 14.5 Percentage and completion boundaries

- Recursive tree enumeration: 1,274/1,274 entries = 100% enumeration for the recorded snapshot only.
- Workflow enumeration: 15/15 = 100% inventory; first-pass trigger/permission inspection is not a full workflow runtime/security audit.
- 13/15 workflows have path/path-ignore filters in at least one event.
- 1,585/1,585 production-catalogue rows are currently marked `NOT_STARTED` in the registry (see §13.1); therefore registry-recorded specification/implementation/test/acceptance coverage is 0% for that catalogue. This does not imply 0% of the separate engine codebase is implemented.
- PR #54 exact-head required-context emission: `integrity-contracts` absent.
- Semantic review of all 1,191 blobs: incomplete.
- Full test-to-source mapping: incomplete.
- Full workflow permission/runtime audit: incomplete.
- Real final-film acceptance: UNKNOWN / NOT ESTABLISHED.

No single overall GENESIS completion percentage is defensible until a weighted, evidence-backed scorecard exists. Catalogue status, implementation coverage, test coverage, acceptance evidence and production output must remain separate measures.


---

## 15. Live recheck 4 — corrected required-check semantics and exact PR merge state

**Evidence snapshot:** PR #54 head `27e3fcbce335ffea7d109c31bb15eea05d7a8573e30841cd7d45b907ad7e62b5`; base `main` SHA `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`; active ruleset ID `30273547`.

### 15.1 Exact current facts

- PR #54 is OPEN, Draft, and has two changed files.
- GitHub PR API reports `mergeable=true` but `mergeable_state=blocked`.
- Exact-head check runs:
  - `genesis`: completed / SUCCESS.
  - `selftest`: completed / SUCCESS.
  - `agent-pr-gate`: completed / SKIPPED.
  - `integrity-contracts`: no check run exists at this SHA.
- Active ruleset `main-stream0-gate` targets `refs/heads/main`, is enforced, has no bypass actors, and requires exactly `agent-pr-gate`, `selftest`, `integrity-contracts`.

### 15.2 Important correction to earlier wording

GitHub's current status-check documentation explicitly states that a **skipped job reports Success and does not block merging even when required**. Therefore `agent-pr-gate = SKIPPED` is not, by itself, the reason the PR is blocked. Do not describe that skipped job as a failed or missing required check.

The concrete mismatch is `integrity-contracts`: it is required by the active ruleset but no check run is emitted for the exact PR head. This aligns with GitHub's observed `mergeable_state=blocked`. The precise cause still needs workflow-level tracing (workflow trigger/path filter, job condition, workflow enablement, or event/permission failure); do not claim a root cause until the run/event evidence is inspected.

**GH-58 — required context `integrity-contracts` is absent on PR #54 exact head (HIGH, confirmed).**
Required context: present in active ruleset. Actual exact-head check: absent. PR merge state: blocked. Remediation: ensure an always-triggered workflow emits the stable required context on every PR, then move applicability checks inside jobs. When not applicable, emit a deliberate successful result with a recorded `NOT_APPLICABLE` reason. Preserve the active ruleset and all required contexts.

**GH-65 — audit reports must distinguish skipped jobs from absent required contexts (MEDIUM, audit-quality correction).**
A skipped GitHub Actions job is treated as Success for required-check evaluation. Future reports must classify checks as `SUCCESS`, `FAILURE`, `SKIPPED_SUCCESS`, `PENDING/EXPECTED`, or `ABSENT_REQUIRED_CONTEXT`; these states are not interchangeable. Add a regression test for the audit's status-check parser using real GitHub API fixtures.

### 15.3 Required next diagnostic

Inspect the exact workflow run/event corresponding to this PR head and determine why `integrity-contracts` did not emit. Compare:
1. workflow-level `on.pull_request.paths` / `paths-ignore`;
2. job-level `if:` and changed-file predicates;
3. workflow enabled/disabled state;
4. run conclusion and skipped jobs;
5. exact ruleset status-check source and check name.

Only after that trace should a workflow change be proposed. No ruleset relaxation or bypass is acceptable.


### 15.4 Root cause confirmed for PR #54: path-filter exclusion

The PR files endpoint confirms PR #54 changes only:
- `docs/REPOSITORY_AUDIT_2026-12-24.md`
- `docs/REPOSITORY_AUDIT_DELTA_2026-12-24_LIVE.md`

The active `.github/workflows/integrity-contracts.yml` has a `pull_request.paths` allowlist containing integrity-specific Python modules/tests, two integrity principle/provenance documents, the constitution, and the workflow itself. Neither audit document is in that list. Therefore the workflow is skipped at the workflow-trigger level for this documentation-only PR, so GitHub emits no `integrity-contracts` check run. This explains the absent required context and the blocked merge state; the earlier statement that the root cause was still unknown is superseded.

**GH-58 root cause:** confirmed path-filter mismatch between a required status check and the set of PR files. This is not a failing integrity test. It is a required-check emission/configuration defect.

**Required remediation:** do not add arbitrary audit-document paths to the integrity test allowlist merely to force execution. Prefer an always-triggered required-check aggregator on every PR. It should always emit stable required contexts and call the integrity suite conditionally based on changed paths; for unrelated docs, publish an explicit successful `NOT_APPLICABLE` outcome. Alternatively, split the ruleset-required lightweight context from the path-filtered expensive integrity suite, preserving protection and clear provenance. Test docs-only, integrity-source, workflow-only and mixed PRs.

---

# ЖИВОЙ РЕЕСТР АУДИТА И ЭВОЛЮЦИИ GENESIS ENGINE
**Обновление: 2026-12-24 · Единый канонический документ · Источник истины для последующих сессий**

> **Правило ведения:** вся дальнейшая работа по аудиту этого репозитория, проценты, дефекты, решения, предложения функций, GitHub hygiene, эксперименты и доказательства добавляются в этот файл. Не создавать параллельные отчёты, delta-файлы, PDF, DOCX или отдельные сводки. Код, тесты, схемы и реальные производственные артефакты, разумеется, хранятся в соответствующих каталогах проекта. Этот документ — единый индекс выводов и доказательств, а не замена исходным артефактам.

## A. Фактический снимок репозитория и PR #54

Снимок получен через GitHub API; все выводы ниже привязаны к указанным SHA и времени проверки.

- Репозиторий: `genesis-engine-project/genesis`.
- Основная ветка: `main`.
- Рекурсивное дерево `main`: 1 274 объекта; ответ GitHub `truncated=false`.
- README на `main` всё ещё идентифицирует проект как `GENESIS v0.5 — Operator Genesis`, паспорт в нём показывает 343 файла, 29 папок и дату 2026-12-16. Это явное устаревание относительно снимка дерева 1 274 объектов; необходимо обновить фактическое описание и способ генерации метаданных. Само по себе число tree entries не равно числу файлов: Git tree включает также записи каталогов.
- PR #54: OPEN, Draft, не merged; base `main`; head `audit/repository-assessment-2026-12-24`; 31 коммит; 2 изменённых файла до консолидации; последний проверенный HEAD `76af6b77c6a639c6268e969ffc93587621310acf741fd542a36cc642cdbb828b`.
- На точном HEAD PR #54: `selftest=SUCCESS`, `genesis=SUCCESS`, `agent-pr-gate=SKIPPED`; `integrity-contracts` отсутствует в check-runs.
- Workflow runs для этого HEAD: `А ПОЧЕМУ? — agent PR gate` (pull_request, completed/success) и `genesis-v05-watch` (push, completed/success). Успех workflow run не означает, что одноимённая обязательная проверка была emitted и удовлетворила ruleset.
- Ранее прочитанный ruleset `main-stream0-gate` (ID `30273547`) enforced для `refs/heads/main`, strict; требует `agent-pr-gate`, `selftest`, `integrity-contracts`; bypass actors отсутствуют.
- Текущий вывод по CI относится к точному SHA выше. После каждого нового коммита статус должен проверяться заново; нельзя переносить PASS/SKIPPED с предыдущего SHA.

### A1. Подтверждённая проблема обязательного CI-контекста

`integrity-contracts` — обязательный контекст ruleset, но на проверенном HEAD PR #54 он не появился. `agent-pr-gate` отображается как SKIPPED, а не как отсутствующий workflow run. Эти состояния нельзя смешивать.

Рабочая гипотеза о path-filter mismatch подтверждается предыдущим анализом workflow и фактом отсутствующего check-run на docs-only PR, но окончательное причинное доказательство должно включать конкретную конфигурацию workflow, событие, список изменённых путей и поведение GitHub на тестовых PR. Не объявлять root cause окончательно закрытым до четырёх тестовых классов: docs-only, integrity-source-only, workflow-only, mixed.

**Предпочтительное исправление:** обязательный стабильный aggregator запускается на каждом PR и всегда выдаёт требуемый check context. Он вызывает дорогие suites условно, а для действительно неприменимого набора формирует явный `NOT_APPLICABLE` с указанием правила и изменённых путей. Нельзя просто ослаблять ruleset, удалять обязательный check или маскировать отсутствие проверки.

## B. Что сделано / не сделано / проценты

### B1. Что подтверждено

| Область | Фактическое подтверждение | Статус |
|---|---|---|
| GitHub repository access | Репозиторий читается; PR #54 и ветка доступны | CONFIRMED |
| Main tree inventory | 1 274 tree entries, не truncated | CONFIRMED |
| README drift | README содержит старое имя/паспорт v0.5 и 343/29 snapshot | CONFIRMED |
| Main ruleset | Требуемые контексты прочитаны из ruleset | CONFIRMED |
| PR #54 selftest/genesis | SUCCESS на SHA `76af6b77...` | CONFIRMED |
| PR #54 agent-pr-gate | SKIPPED на SHA `76af6b77...` | CONFIRMED |
| PR #54 integrity-contracts | Check-run отсутствует на SHA `76af6b77...` | CONFIRMED |
| Полный аудит кода | Не выполнен | OPEN |
| Полный security posture | Не подтверждён | UNKNOWN |
| Полная архитектурная карта | Не завершена | OPEN |
| Сквозной production run до конечного фильма | Не доказан | NOT_PROVEN |

### B2. Проценты — только с корректным знаменателем

Ранее в первичном отчёте зафиксировано **10/15 = 66,7%** для узкого контрольного списка repository hygiene. Это не процент готовности GENESIS, не процент исправленных дефектов и не процент соответствия всем требованиям GitHub. Список из 15 пунктов должен быть повторно проверен на текущем `main` и расширен критериями применимости.

На данный момент:
- Узкий исторический repository-hygiene checklist: **66,7% (10/15), предварительный снимок**.
- Полная готовность GENESIS: **UNKNOWN** — нет полного реестра применимых критериев с доказательствами.
- Полнота исправления дефектов: **UNKNOWN** — нет дедуплицированного реестра дефектов со статусами и повторными тестами.
- Готовность к реальному кинопроизводству: **NOT PROVEN** — не предъявлен один независимо принятый конечный video+audio master.

Не вычислять общий процент средним арифметическим несопоставимых областей. Для каждого домена вести отдельный знаменатель: PASS / PARTIAL / FAIL / NOT_STARTED / UNKNOWN / NOT_APPLICABLE. Процент рассчитывать только по применимым критериям и публиковать вместе с количеством, формулой, commit SHA и доказательствами.

## C. Дефекты и ошибки — текущий реестр

Идентификаторы ниже — аудиторские ключи данного документа, а не утверждение, что GitHub Issues с такими номерами уже созданы.

| ID | Приоритет | Наблюдение | Следующее доказательное действие |
|---|---|---|---|
| GH-58 | HIGH | Required `integrity-contracts` не emitted на проверенном docs-only PR HEAD | Воспроизвести на 4 классах PR; исправить стабильным aggregator |
| GH-59 | HIGH | README и паспорт не соответствуют текущему содержимому репозитория | Сформировать README из проверяемых метаданных и обновить описание продукта |
| GH-60 | HIGH | Не доказано, что обязательные checks всегда создаются для всех типов PR | Матрица event/path/filter/required-context и тестовые PR |
| GH-61 | HIGH | Полная карта зависимостей/runtime-взаимодействий отсутствует | Статический импорт-граф + динамические наблюдения + явные границы покрытия |
| GH-62 | HIGH | Security features и их реальное состояние не подтверждены полным аудитом | Проверить настройки и результаты security endpoints/alerts |
| GH-63 | MEDIUM | Полный перечень файлов не классифицирован по назначению, владельцу и жизненному циклу | Инвентаризировать 1 274 tree entries; различать blobs и directories |
| GH-64 | MEDIUM | Нет единого доказанного процесса актуализации документации | Проверка README/docs drift в CI |
| GH-65 | MEDIUM | PR #53 и его path-filter изменения требуют повторной проверки на точных SHA и сценариях | Проверить исходный и исправленный workflow на push и pull_request |
| GH-66 | HIGH | Нет полного реестра требований/критериев с трассировкой к тестам и артефактам | Создать машиночитаемый acceptance ledger в репозитории после определения схемы |
| GH-67 | HIGH | Независимость Witness и границы доверия не доказаны end-to-end | Отдельный verifier, независимые входы/политики, проверка tamper cases |
| GH-68 | HIGH | Сквозная приёмка конечного фильма не предъявлена | Реальный Intent→Runtime→Workers→QA→final video+audio master |
| GH-69 | MEDIUM | CODEOWNERS и review-routing нуждаются в проверке фактических путей и команд | Проверить правила, порядок, существование команд и обязательность review |
| GH-70 | MEDIUM | Структурированные Issue Forms и PR template не подтверждены | Добавить и проверить создание обращений и PR |
| GH-71 | MEDIUM | CONTRIBUTING/SUPPORT/CODE_OF_CONDUCT и процесс применения нуждаются в проверке | Добавлять документы только вместе с действующими процессами и контактами |
| CD-01 | P0/HIGH | RELEASE-гейт в тупике на мультартефактных прогонах: `state_reconstruction_v01.py:221-229` требует PASS-evidence для ВСЕХ артефактов журнала, но evidence выпускается только для требуемых выходов intent; воспроизведён дважды (полностью PASS-прогон → `HOLD reason=state_reconstruction_failed`) | Issue #57: сверять evidence с требуемыми выходами + регресс-тест RELEASE на мультартефактном прогоне |
| CD-02 | P0/HIGH | CLI воркера `distributed_v09.py:845-852` всегда exit 0, включая FAILED/BLOCKED/STUCK | Issue #58: exit-код по терминальному состоянию + тесты |
| CD-03 (=R-07) | P1/HIGH | Fail-open exit code `source_dependency_graph_v01.py main()`: PARTIAL при ≥1 PASS завершается кодом 0; всё ещё на main | Issue #66: exit 0 только при общем PASS + регресс-тесты |
| CD-04 | P1/MEDIUM | `distributed_v09.py:291-349,570-592`: `max_attempts` не enforced в `claim()`; claim→abandon сжигает бюджет неограниченно | Issue #63 |
| CD-05 | P1/MEDIUM | `distributed_v09.py:623-631`: статус задачи FAILED никогда не записывается; ветки run_state недостижимы | Issue #63 |
| CD-06 | P1/MEDIUM | README:113 описывает захват просроченной lease другим воркером; код (`distributed_v09.py:307-311`) сознательно запрещает — контракт ≠ реализация | Issue #64: исправить README или реализовать захват с fencing |
| CD-07 | P1/MEDIUM | `engine_v0_2.py:26-31`: `canonical()` без `allow_nan=False` → NaN попадает в хеш-домен registry/журнала; witness/manifest канонайзеры падают uncaught ValueError без evidence bundle | Issue #64: `allow_nan=False` + тест NaN-выхода воркера |
| CD-08 | P1/MEDIUM | Durable-записи rename-атомарны без fsync файла/каталога + фиксированное имя `.tmp` (`runtime_v06.py:131-134`, `genesis_pipeline_v07.py:63-66,371-374`, `integrity_criteria_registry_v01.py:177-179`, `real_video_runtime_v08.py:272-277`) | Issue #64: fsync + уникальные temp-имена |
| CD-09…CD-18 | P2/LOW | Сводный реестр 10 LOW: кэш-fingerprint без acceptance-критериев; CLI visual_qa exit 0 при FAIL; enqueue_plan молча теряет строки (INSERT OR IGNORE); O(N²) replay + глотание ошибок checkpoint; потеря выходов с неизвестными артефактами; wall-clock lease без skew-запаса; сырой FileExistsError при повторном прогоне; вакуумный CONFIRMED witness при стабилизации на последнем шаге; утечка SQLite-соединений; обрезка конфликтов до 8 (`reconcile.py:79`) + Final Artifact Gate читает last-inserted вместо `latest` (`genesis_pipeline_v07.py:289`) | Issue #65 (полные цитаты и line refs в записи сессии 3) |
| CI-W1 | P1 | `genesis-v05-watch.yml`: `on: push` без branches/paths → 45-шаговый набор (apt+ffmpeg) на КАЖДЫЙ push в ЛЮБУЮ ветку; PR-allowlist ~17 файлов против ~45 тестируемых модулей | Issue #61: scope push на main + лёгкий ci.yml как required check |
| CI-W2 | P1 | `source-account-audit.yml`: 4 неиспользуемых read-разрешения; `continue-on-error` маскирует провал push; перезапись неизменяемого снапшота `docs/migration/source-audit/2026-12-22/`; push-триггер на устаревшую ветку | Issue #61 |
| CI-W3 | P1 | timeouts 3/15 (GitHub default 360 мин), concurrency 5/15, `persist-credentials: false` 1/15 | Issue #61: матрица значений по типу job |
| DOC-D1..D8 | P1 | README 0/6 проверенных фактов (343 файла/188 коммитов/1 релиз vs ≥1274/2168/0); CITATION.cff → старый дом `rtynbirf/genesis-v05`; About docs URL → `/tree/master/docs`; jsdelivr CDN от старого репо; CHANGELOG утверждает существующие релизы (ложь); `.gitignore` 2 строки; llms.txt «Тестов 31» (факт: 2029) | Issues #60, #62 |
| SEC-P1 | P0 | Живые зонды GitHub API (admin token, 2026-12-24): Dependabot alerts **DISABLED** (404), code scanning **НЕТ анализов** (404), secret scanning **DISABLED** (404), private vulnerability reporting **ENABLED** (200), push protection UNKNOWN | Issue #59: включить функции, зафиксировать состояния |

При обнаружении новых дефектов добавлять строку сюда, не плодить новый отчёт. При закрытии указывать PR, commit SHA, тест, результат и ссылку на артефакт. Не удалять историю статусов.

## D. GitHub repository hygiene — что должно быть и как привести в порядок

GitHub не предписывает универсальное дерево каталогов и не делает все community files обязательными для каждого репозитория. Нужно разделять: (1) функции платформы GitHub, (2) рекомендуемые community standards, (3) собственные инженерные правила GENESIS.

### D1. Корень репозитория

- `README.md`: краткое назначение актуального GENESIS Engine; реальный quick start; поддерживаемые платформы/версии; архитектурная карта; команды test/run; статус и ограничения; ссылки на документацию, безопасность и поддержку. Удалить/переписать утверждения о v0.5 там, где они уже не описывают текущий продукт. Не терять историческую линию — перенести её в историю/архив с явной датой.
- `LICENSE`: проверить, что лицензия соответствует фактическому праву на все включённые компоненты и assets; наличие файла не доказывает чистоту лицензий зависимостей.
- `CHANGELOG.md`: поддерживать пользовательски значимые изменения, несовместимости и миграции.
- `CITATION.cff`: проверить метаданные, URL, авторство и версию цитирования.
- `CONTRIBUTING.md`: setup, тесты, стиль, PR, ветки, критерии готовности, архитектурные решения.
- `SECURITY.md`: поддерживаемые версии, private disclosure, ожидаемый процесс ответа; не раскрывать уязвимости через публичные Issue.
- `SUPPORT.md`: реальные каналы помощи, границы поддержки и сроки/ожидания без ложных обещаний.
- `CODE_OF_CONDUCT.md`: добавлять только с реальным процессом рассмотрения сообщений и ответственными контактами.
- `CODEOWNERS`: проверить корректность GitHub handles/teams, соответствие путей, порядок правил, отсутствие неработающих владельцев; для критичных областей включить обязательный review владельца, если это соответствует модели управления.

### D2. Каталог .github

Предлагается:
- `.github/ISSUE_TEMPLATE/config.yml`;
- отдельные формы bug report, feature request и documentation issue;
- `.github/PULL_REQUEST_TEMPLATE.md`;
- `.github/workflows/` — workflows с понятными именами, минимальными permissions и стабильными required contexts;
- `.github/dependabot.yml` — только после проверки реальных ecosystem и package manifests.

Issue Form для security vulnerability не должен собирать чувствительные детали публично; направлять в приватный канал SECURITY.md.

PR template должен требовать: цель/связанный Issue, область влияния, риск, тесты, фактические результаты, доказательства, изменение схем/миграций, обратимость/rollback, документацию и влияние на конечный продукт.

### D3. Безопасность

Проверить реальное включение и результаты, а не наличие конфигурационных файлов:
- Dependabot alerts и security updates;
- Secret Scanning и Push Protection;
- Code Scanning / CodeQL;
- Dependency Review для PR;
- private vulnerability reporting;
- минимальные `GITHUB_TOKEN` permissions;
- pinning сторонних Actions на commit SHA там, где это оправдано;
- отсутствие секретов в логах, artifacts, test fixtures и истории;
- срок хранения и доступ к CI artifacts;
- доверие к fork PR и использование `pull_request_target`.

GitHub отдельно указывает, что настройка code-scanning merge protection не включает сам анализ автоматически: scanner должен быть настроен и выдавать результаты.

### D4. CI / rulesets

- Все обязательные check contexts должны быть стабильными и создаваться для каждого PR.
- Не использовать workflow-level `paths`/`paths-ignore` для workflow, чей check context непосредственно требуется ruleset, если из-за этого workflow может не запуститься.
- Использовать always-running aggregator; условные suites вызывать внутри него.
- `NOT_APPLICABLE` допустим только с объяснимым условием и успешным aggregator; это не синоним SKIPPED/отсутствующего check.
- Проверить `pull_request`, `push`, `merge_group` (если используется merge queue), ручной запуск и schedule.
- Тестовая матрица: docs-only; source-only; integrity-only; workflow-only; dependency-only; mixed; fork PR; merge queue.
- Сохранить строгий ruleset; не удалять обязательные проверки ради зелёного статуса.
- Для каждого результата фиксировать SHA, event, workflow run ID, check name, conclusion и изменённые пути.

### D5. Структура исходников — только после карты зависимостей

Возможная целевая структура (не команда немедленно переместить всё):
```text
/
  README.md
  LICENSE
  CHANGELOG.md
  CITATION.cff
  CONTRIBUTING.md
  SECURITY.md
  SUPPORT.md
  CODE_OF_CONDUCT.md
  CODEOWNERS
  .github/
    ISSUE_TEMPLATE/
    workflows/
    PULL_REQUEST_TEMPLATE.md
    dependabot.yml
  src/                 # только если совместимо с реальной package/import моделью
  tests/
    unit/
    integration/
    recovery/
    acceptance/
  docs/
    architecture/
    principles/
    decisions/
    engineering/
    security/
    provenance/
    audits/
    history/
  schemas/
  configs/
  tools/
  evidence/
```

Перед любым перемещением:
1. Построить import/reference graph и найти динамические импорты, entry points, plugins, scripts и CI references.
2. Зафиксировать публичные import/API contracts.
3. Различить source, generated, vendored, fixtures, media, binaries и архивы.
4. Добавить тесты совместимости и воспроизводимый rollback.
5. Перемещать малыми PR, не совмещая реорганизацию с логическими изменениями.

## E. Синтез работающих практик — исследовательские линзы, не внешняя конституция GENESIS

Собирать не бренды и лозунги, а проверяемые механизмы, выдержавшие применение в разных областях. Историческая глубина практики не делает её автоматически правильной; каждая практика проверяется на применимость, цену, ограничения и побочные эффекты.

| Область практики | Устойчивый механизм | Как применить/переосмыслить в GENESIS |
|---|---|---|
| Бухгалтерский учёт и контрольные книги | Двойная запись, сверка независимых представлений | Сверять Intent, события исполнения, ресурсы, артефакты и итоговый manifest |
| Научный метод | Гипотеза, наблюдение, повторение, опровержимость | Каждое архитектурное утверждение имеет проверку, границы и условия пересмотра |
| Метрология | Калибровка, прослеживаемость, неопределённость | Хранить единицы, метод измерения, допуск, confidence и калибровку QA |
| Инженерия безопасности | Hazard analysis, барьеры, fail-safe, анализ отказов | Моделировать опасные состояния, точки отказа и безопасные режимы Runtime |
| Надёжность систем | Идемпотентность, повтор, checkpoint, recovery | Повторный запуск без порчи состояния и с доказанной точкой восстановления |
| Теория управления | Наблюдаемость, обратная связь, устойчивость | Сопоставлять ожидаемое и фактическое состояние, ограничивать корректирующие воздействия |
| Управление версиями | История изменений, review, branch/merge/revert | Сохранять причинность решений и возможность обратимого изменения |
| Кинопроизводство | Continuity, editorial lock, звук/изображение, master QC | Проверять не отдельные промежуточные кадры, а связный финальный аудиовизуальный мастер |
| Происхождение данных | Provenance, цепочка преобразований, подписи/хеши | Привязывать каждое доказательство к точным входам, инструменту, версии и выходу |
| Качество ПО | Unit/integration/acceptance, mutation и regression testing | Проверять свойства на разных уровнях, включая реальные пользовательские сценарии |
| Управление знаниями | Индексы, классификация, история решений | Делать знания обнаружимыми, но не путать каталог с самим знанием |

Для каждой заимствуемой практики фиксировать: источник/исторический контекст, что реально работает, на каких условиях, известные провалы, стоимость, риск догматизации, эксперимент GENESIS, измеримый результат и решение ADOPT / ADAPT / REJECT / DEFER. Никакой стандарт не получает автоматического права диктовать архитектуру проекта.

## F. Предлагаемые новые возможности GENESIS

| Feature ID | Возможность | Проверяемый результат |
|---|---|---|
| FEAT-01 | Living Repository Model | Текущая карта компонентов, связей, владельцев, контрактов и происхождения |
| FEAT-02 | Change Impact Engine | До изменения показывает затрагиваемые компоненты, тесты, workflow и артефакты |
| FEAT-03 | Evidence-linked Acceptance Ledger | Требование → критерий → запуск → артефакт → независимый verdict |
| FEAT-04 | Stable CI Gate Aggregator | Обязательные статусы всегда emitted; причины NOT_APPLICABLE явны |
| FEAT-05 | Documentation Drift Detector | Выявляет устаревшие версии, команды, counts и ссылки в README/docs |
| FEAT-06 | Reproducible Run Manifest | Входы, версии Workers, параметры, окружение, события, хеши и выходы |
| FEAT-07 | Independent Witness | Отдельный verifier проверяет результат и устойчив к подмене producer evidence |
| FEAT-08 | Recovery/Replay Engine | Повторяет безопасные операции, восстанавливает checkpoint, сохраняет историю |
| FEAT-09 | Artifact Integrity Chain | Каждое преобразование связывает input/output hashes и provenance |
| FEAT-10 | Creative Branch/Compare/Merge | Альтернативные творческие варианты можно исследовать, сравнивать и возвращать без потери истории |
| FEAT-11 | Runtime Observability | События, latency, ресурсы, причины отказа, трассировка и состояние исполнения |
| FEAT-12 | Final Film Acceptance | Проверяет конечный video+audio master, длительность, кодек, звук, continuity и комплектность |

Все FEAT — предложения для исследования и проектирования, не подтверждённые реализованные функции.

## G. Приоритетный порядок исполнения

**P0 — защита достоверности и CI**
1. Перепроверить текущий HEAD PR #54 и required checks.
2. Воспроизвести GH-58 на матрице PR.
3. Исправить aggregator, не ослабляя ruleset.
4. Проверить PR #53 и триггеры push/pull_request на точных SHA.

**P1 — понятный и безопасный репозиторий**
5. Обновить README на основании фактической структуры и поддерживаемого запуска.
6. Завершить inventory всех tree entries: файлы/папки, назначение, владелец, ссылки, generated/vendor, тесты.
7. Проверить security settings и workflow permissions.
8. Проверить CODEOWNERS, community health files, Issue Forms и PR template.
9. Подготовить малые обратимые структурные изменения.

**P2 — инженерное доказательство**
10. Завершить карту импортов, контрактов, runtime-взаимодействий и динамических путей.
11. Проверить Artifact Registry, Worker Admission, Recovery и Witness.
12. Сделать воспроизводимый Run Manifest и независимую проверку.

**P3 — доказательство конечного продукта**
13. Один реальный запуск от Intent до конечного файла.
14. Подтвердить, что результат — видео со звуком, а не storyboard/animatic/набор промежуточных кадров.
15. Проверить длительность, видео/аудио master, голоса/ADR, музыку, SFX, громкость и continuity персонажей.
16. Повторить запуск или доказать воспроизводимость по manifest.

## H. Протокол обновления этого документа в следующих сессиях

Каждое обновление добавляет датированную запись в этот же файл:
- время проверки и commit SHA;
- объект проверки (ветка, PR, workflow, файл, артефакт);
- метод и точный результат;
- PASS / PARTIAL / FAIL / UNKNOWN / NOT_APPLICABLE;
- дефект/feature ID;
- принятое решение и причина;
- следующий проверяемый шаг.

Не переписывать старые наблюдения так, чтобы исчезала история. Исправления оформлять новой записью со ссылкой на предыдущую. Не утверждать, что действие выполнено, пока GitHub/API или тест не подтвердили его. Не выдавать наличие файла/модуля за работоспособность всей функции.

**Главный критерий GENESIS:** одно намерение на входе → готовый независимо проверенный результат на выходе. Творческая жизнь может ветвиться и возвращаться; исполнение должно быть наблюдаемым и воспроизводимым; доказательства должны относиться к конкретным артефактам.


---

# Журнал продолжения аудита — запись 2026-12-24T07:28:32.054Z

## Запрос пользователя: repository-first workflow

Все результаты аудита, новые находки, исправления, планы и проценты вести непосредственно в этом репозитории. Не создавать параллельные отчёты в PDF/DOCX/XLSX и иных форматах. Этот файл остаётся основным долговременным журналом; PR #54 — видимая точка обсуждения и проверки. В следующих сессиях продолжать этот журнал, а не создавать конкурирующие документы.

## Текущие проверенные сведения

- Репозиторий: `genesis-engine-project/genesis`.
- Основная ветка: `main`.
- Main ref, прочитанный в текущем сеансе: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`.
- Аудит продолжается в существующем PR #54, ветка `audit/repository-assessment-2026-12-24`; PR остаётся открытым.
- Текущий PR #54 head при последнем чтении PR API: `5c7d65125303b8500c268e3464d0e4fc0cc2b181affff5ff4aee4fd144957605`.
- PR files API при последнем чтении показывает один файл: `docs/REPOSITORY_AUDIT_2026-12-24.md`. Предыдущие наблюдения о втором delta-файле не являются текущей структурой PR и не должны повторяться как актуальный факт.

## Повторно подтверждённая конфигурация required checks

Активный repository Ruleset:
- Имя: `main-stream0-gate`.
- ID: `30273547`.
- Target: `refs/heads/main`.
- Enforcement: `active`.
- Strict required status checks: включены.
- Bypass actors: отсутствуют.
- Требуемые контексты: `agent-pr-gate`, `selftest`, `integrity-contracts`.

Файл `.github/workflows/integrity-contracts.yml` на `main` повторно прочитан. В нём workflow-level `paths:` присутствует для `pull_request`, а job называется `integrity-contracts`. Это подтверждённый структурный риск для PR, чьи файлы не входят в allowlist: workflow не стартует, следовательно, обязательный check context может не появиться. Ruleset ослаблять нельзя.

Точный check-run снимок в этом сеансе показал SHA несогласованным между отдельным PR API ответом и вложенными PR-данными check-runs. Поэтому статус конкретного PR head нельзя объявлять окончательным на основании смешанных ответов. Перед каждым выводом о required checks получить PR head SHA и check-runs для этого же SHA; если SHA не совпадает — повторить запрос, не смешивать данные.

## Исправление архитектуры CI — рекомендуемая реализация

1. Создать всегда запускаемый PR gate (и `merge_group`, если включена merge queue).
2. Вынести path relevance из workflow-level trigger в шаги/job logic.
3. Обеспечить стабильные контексты `agent-pr-gate`, `selftest`, `integrity-contracts` для каждого PR.
4. Для неприменимых дорогих проверок возвращать явный успешный результат `NOT_APPLICABLE` через always-created aggregator/job, с причиной и списком проверенных путей.
5. Сохранить строгий Ruleset и точные имена обязательных checks.
6. Добавить тестовую матрицу: docs-only, workflow-only, source-only, tests-only, mixed; ветки `agent/*`, `review/*`, `fix/*`, `audit/*`.
7. Проверить source App каждого required context и merge-queue событие.
8. Не объявлять исправление завершённым до появления всех требуемых контекстов на тестовом PR и проверки merge gate в GitHub UI/API.

## Что сделано в текущем сеансе

| Работа | Результат |
|---|---|
| Повторное чтение repository metadata и main ref | Выполнено |
| Повторное чтение PR #54 и его файлов | Выполнено |
| Чтение активного Ruleset #30273547 | Выполнено |
| Чтение workflow `integrity-contracts.yml` с main | Выполнено |
| Сопоставление required contexts с workflow trigger | Конфигурационный риск подтверждён |
| Проверка точного SHA check-runs | Частично: ответы содержали разные SHA; требуется повторная атомарная сверка |
| Изменение main / workflows / Rulesets / production code | Не выполнялось |
| Запуск тестов проекта | Не выполнялся |
| Полный разбор PR diff и импортов | Не выполнялся |

## Проценты и статус

Не использовать единый общий процент GENESIS без полного acceptance register с весами и проверяемыми критериями.

| Направление | Измерение | Статус |
|---|---:|---|
| Git tree inventory | 1,274 объектов в ранее полученном непрерывном дереве | 100% перечисление только для того snapshot |
| Workflow inventory | 15/15 ранее перечислены | 100% перечисление; глубокий аудит не завершён |
| Open PR inventory | 23 в предыдущем live snapshot | 100% только для того snapshot; пересчитать перед новым отчётом |
| Ruleset read | Ruleset #30273547 прочитан | Выполнено для найденного repository ruleset |
| Required-check design | 3 required contexts; integrity workflow имеет PR path filter | Риск конфигурации подтверждён |
| Semantic review всех файлов | Не завершён | UNKNOWN |
| Import/reference graph | Не построен полностью | UNKNOWN |
| Полный аудит diff всех PR | Не завершён | UNKNOWN |
| Все тесты на актуальном main | В этом сеансе не запускались | UNKNOWN |
| Runtime / recovery / distributed chaos | Не испытаны в этом сеансе | UNKNOWN |
| Production film acceptance | Независимые доказательства конечного master не проверялись | UNKNOWN |

Проценты инвентаризации не равны процентам готовности продукта. Предыдущий показатель 66,7% относится только к ограниченному внутреннему hygiene checklist и не является сертификацией GitHub.

## Новые требования к качеству аудита

Каждая находка должна содержать:
- ID и severity;
- точный путь/строку или GitHub API объект;
- commit SHA, к которому относится наблюдение;
- метод проверки и воспроизводимый сценарий;
- влияние и confidence;
- исправление с минимальным diff;
- тест, который предотвращает регрессию;
- фактический результат проверки;
- статус: `CONFIRMED`, `LIKELY`, `UNKNOWN`, `NOT_APPLICABLE`.

Для статусов CI различать `SUCCESS`, `FAILURE`, `SKIPPED_SUCCESS`, `QUEUED/PENDING`, `ABSENT_REQUIRED_CONTEXT`. Пропущенный job внутри запущенного workflow нельзя смешивать с workflow, который не запустился из-за фильтра. Отсутствие check-run нельзя называть проваленным тестом.

## Следующая последовательность работ

1. Повторно получить PR #54 head и check-runs, убедиться в совпадении SHA.
2. Построить trigger/permission/context matrix всех 15 workflows.
3. Получить актуальный список открытых PR и changed-files каждого PR; построить overlap/dependency matrix.
4. Построить импортно-ссылочный граф Python, YAML, JSON, shell, workflow expressions, entry points, dynamic imports, subprocess, config refs и внешних контрактов.
5. Запустить выборочные тесты только в изолированном контексте; фиксировать команду, SHA, exit code и артефакты.
6. Подготовить минимальные отдельные PR для подтверждённых дефектов; автоматическое слияние запрещено.
7. Только после карты совместимости проектировать перемещение файлов и изменение импортов.

**Граница доказательств:** запись фиксирует чтение GitHub API и файлов конфигурации. Она не заявляет, что исправление уже внесено, что все PR разобраны, что тесты прошли или что GENESIS готов к production.


---

# Журнал продолжения аудита — 2026-12-24: PR #55 и актуализация CI-находки

## Новые факты, проверенные в GitHub

Проверка текущего списка открытых PR показала **23 открытых PR**, включая ранее не отражённый в исходном перечне PR **#55**:

- PR #55: https://github.com/genesis-engine-project/genesis/pull/55
- Заголовок: `ci: emit required integrity check on every pull request`
- Ветка: `fix/required-integrity-check-pr-emission`
- Head SHA: `f86b4848698728b707bca01e1f97a7aae12993ed0e4905d027eabea4ffa1d44c`
- Base SHA: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`
- Изменено два файла: `.github/workflows/integrity-contracts.yml`, `test_integrity_law_document.py`.

## Уточнение R-02 / CI required context

На `main` в `.github/workflows/integrity-contracts.yml` всё ещё присутствует workflow-level `pull_request.paths`. Workflow требует статус `integrity-contracts` согласно ранее прочитанному Ruleset `main-stream0-gate`. Это конфигурационный риск: при несовпадении изменённых путей workflow может не стартовать и требуемый check context не появится.

**Новый PR #55 предлагает прямое безопасное исправление:** удалить path filter именно у `pull_request`, оставить push path filter, запускать требуемую integrity suite на каждом PR и добавить timeout 10 минут. Тест в `test_integrity_law_document.py` допускает два варианта: полное покрытие required paths либо отсутствие PR-level paths filter.

На точном PR #55 head SHA GitHub Actions вернули:
- `GENESIS integrity contracts`: completed / success;
- `А ПОЧЕМУ? — agent PR gate`: completed / success.

Это подтверждает успешность указанных workflow runs на PR #55 head. Это **не подтверждает**, что PR #55 уже слит, что исправление присутствует на `main`, или что все три required contexts проверены на этом SHA. PR #55 на момент проверки оставался open.

**Изменение статуса находки:** исправление предложено и проверено частично в открытом PR; дефект на `main` остаётся до merge и последующей проверки. Не создавать дублирующий PR на ту же проблему. Следующий шаг — проверить полный набор required contexts и mergeability на точном head SHA, затем дождаться независимого review и решения владельца репозитория.

## PR #54 — текущая точка долговременного аудита

Этот журнал обновляется в ветке `audit/repository-assessment-2026-12-24` и существующем PR #54. Не создавать отдельные PDF/DOCX/XLSX или конкурирующие отчёты. Следующие сессии должны продолжать этот же Markdown-файл и PR.

## Уточнение процентов

- Открытые PR: **23** на момент текущего запроса (перечислены через GitHub search; список меняется).
- PR inventory: 23/23 перечислены в этом срезе; содержательный аудит всех 23 diff не завершён.
- CI finding: 1 подтверждённая конфигурационная проблема на main; 1 открытый PR #55 предлагает исправление; merge не подтверждён.
- Готовность GENESIS: **UNKNOWN**. Ни процент инвентаризации, ни число открытых PR, ни успешные workflow одного PR не являются процентом производственной готовности.

## Практическое уточнение к рекомендациям GitHub

Не следует вводить в отчёт формулировку «GitHub требует CONTRIBUTING.md / CODE_OF_CONDUCT.md / SUPPORT.md». Это полезные community-health документы и элементы зрелого репозитория, но не универсальные обязательные требования для каждого репозитория. Требования merge governance задаются фактическими Rulesets/branch protection, а не наличием этих файлов.

Также не добавлять фиктивных CODEOWNERS. Владельцами могут быть только существующие GitHub users/teams с необходимыми правами. Текущий `CODEOWNERS` на main содержит единственную запись `* @rtynbirf`; отдельные владельцы подсистем должны появляться только после подтверждения реальных ответственных.

## Источники GitHub Docs, сверенные для этой записи

- Required checks и пропущенные workflow: https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks
- Workflow path filters: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- Ruleset PR reviews / required checks: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- CODEOWNERS: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners

## Что выполнено именно в этой сессии

| Действие | Результат |
|---|---|
| Повторный live-поиск открытых PR | 23 PR обнаружены |
| Чтение README.md на main | Устаревший заголовок GENESIS v0.5 и паспорт 343 файла подтверждены |
| Чтение integrity-contracts.yml на main | PR-level paths filter подтверждён |
| Чтение CODEOWNERS на main | `* @rtynbirf` подтверждено |
| Чтение SECURITY.md на main | Документ есть; содержание ориентировано на историческую идентичность v05 |
| Анализ PR #55 diff | Два файла; proposed fix изучен |
| Проверка Actions на точном PR #55 head | Два перечисленных workflow завершились success |
| Изменение main / merge PR / изменение Rulesets | Не выполнялось |
| Полный анализ всех PR / всех workflows / всех исходников | Не выполнен; UNKNOWN |

**Следующий технический шаг:** не дублировать PR #55; дождаться/проверить его review и полный набор required checks, затем продолжить матрицу всех 15 workflows и аудит PR в цепочке Runtime → Recovery → Retry → Fencing → Witness.

---

## Журнал продолжения аудита — повторная проверка GitHub и CI (2026-12-24)

### Снимок PR #54 и дерева main

Повторное чтение GitHub API исправляет более раннюю неточность в этом отчёте: текущий PR #54 имеет **35 коммитов**, **1 изменённый файл**, **2 339 additions**, **0 deletions**; HEAD на момент этой проверки:
`4458e400d64d7d57dfd9d90505255d3baff836563dbe847c3583c61ed7d6cb04`.
PR остаётся OPEN, Draft, base `main`, не merged. Следовательно, изменения отчёта ещё не находятся в `main`.

Рекурсивное дерево `main` содержит 1 274 entries и `truncated=false`. Это число включает tree entries и не должно обозначаться как точное количество файлов.

На точном HEAD PR #54:
- `selftest`: SUCCESS;
- `genesis`: SUCCESS;
- `agent-pr-gate`: SKIPPED;
- `integrity-contracts`: check-run отсутствует.

У PR #54 сохраняется CI-блокер в его собственном HEAD. Нельзя описывать PR #54 как полностью прошедший обязательные проверки.

### Новый результат: PR #55 исправляет root cause required check

Обнаружен и изучен PR #55: [ci: emit required integrity check on every pull request](https://github.com/genesis-engine-project/genesis/pull/55).

Его HEAD:
`f86b4848698728b707bca01e1f97a7aae12993ed0e4905d027eabea4ffa1d44c`.

Изменение:
- убран только workflow-level `pull_request.paths` filter, из-за которого docs-only PR не запускал обязательный workflow;
- сохранён `push.paths` filter;
- сохранены тестовые команды и SHA-pinned Actions;
- добавлен timeout 10 минут;
- обновлён structural contract test, чтобы принимать unfiltered PR trigger.

Независимо прочитанные check-runs точного HEAD PR #55:
- `integrity-contracts`: SUCCESS (PR event);
- `selftest`: SUCCESS;
- `genesis`: SUCCESS;
- `agent-pr-gate`: SKIPPED;
- дополнительный push `integrity-contracts`: SUCCESS.

Это подтверждает, что исправление действительно заставляет обязательный `integrity-contracts` check появляться на PR, включая документационные изменения. PR #55 открыт, не merged; следовательно, исправление ещё не стало частью `main`. Для PR #54 проверка должна быть повторена после попадания исправления в его базовую ветку либо после актуального тестового прогона на соответствующем SHA.

**Обновлённый статус GH-58:** ROOT CAUSE IDENTIFIED; FIX PROPOSED AND EXACT-HEAD CHECKS PASS ON PR #55; MERGE/MAIN INTEGRATION NOT YET VERIFIED. Не закрывать дефект как полностью устранённый до merge и проверки на PR #54/main.

### README: уточнение прежнего вывода

README на `main` действительно всё ещё начинается с `GENESIS v0.5 — Operator Genesis` и показывает паспорт `343 files / 29 folders / 188 commits / 2026-12-16`. Но README не является пустым или исключительно старым: далее он описывает развитие до v0.9 и Creative Discovery v0.10, тестовые команды и ограничения реализации.

Поэтому точная формулировка дефекта GH-59: **несогласованность идентичности/паспорта и актуального технического содержания**, а не «README целиком устарел». Требуется:
1. привести заголовок и краткое позиционирование в соответствие с текущим состоянием Engine;
2. пересчитать паспорт из фактического `main` автоматическим скриптом либо убрать недостоверные счётчики;
3. сохранить исторические сведения о v0.5 как lineage, не выдавая их за актуальную версию всего проекта;
4. проверить команды запуска и тесты в чистом окружении;
5. явно маркировать экспериментальные, fixture-only и production-proven возможности.

README описывает реальные тесты и демо, включая real-media fixture pipeline и визуальный QA v0.9. Это существенно больше, чем просто архитектурный эскиз. Однако fixture/test прогон не равен доказательству принятого production film master с реальными творческими материалами, голосами, музыкой, SFX и continuity. Этот критерий остаётся NOT PROVEN до предъявления конкретного конечного master и независимого acceptance evidence.

### Уточнение процентов

Не менять 66,7% (10/15) на общий процент. Это только ранее посчитанный ограниченный hygiene checklist; в текущей проверке его знаменатель и все 15 критериев заново не пересчитывались.

Текущая доказательная картина по направлениям:
- Required integrity check root cause: **причина установлена**; fix на PR #55 проходит exact-head checks, но ещё не интегрирован в main.
- README: проблема подтверждена; содержимое частично актуально, паспорт/идентичность расходятся.
- Runtime/media pipeline: в README описаны реализованные версии и тестовые механизмы v0.6–v0.10; production acceptance конечного фильма не подтверждён.
- Полный аудит всех исходников, workflows, security settings, dependency graph и всех PR: **не завершён**.
- Полная готовность GENESIS: **UNKNOWN**; процент не рассчитывать до инвентаризации применимых критериев и evidence.

### Новая очередь проверок

1. PR #55: независимый review, required review/CODEOWNERS и merge readiness; не менять ruleset.
2. После merge PR #55: проверить PR #54 и docs-only контрольный PR на появление всех required contexts.
3. Проверить PR #53 и всю матрицу событий: docs-only, source-only, integrity-only, workflow-only, dependency-only, mixed, fork PR, merge queue (если включена).
4. Актуализировать README и паспорт с автоматической проверкой drift.
5. Инвентаризировать все workflows, их триггеры, permissions, secrets exposure, pinned actions и обязательные contexts.
6. Сопоставить README claims с тестами/кодом/реальными артефактами, отдельно отмечая fixture, demo и production evidence.
7. Продолжить архитектурный аудит цепочки Runtime → Recovery → Retry → Fencing → Witness и конечной приёмки фильма.

**Правило точности:** GitHub показывает несколько состояний на разных SHA и событиях. SUCCESS на PR #55 не означает, что PR #54 прошёл тот же check; SKIPPED не приравнивается к PASS; mergeability API не доказывает удовлетворение всех правил review.


---

# Журнал продолжения аудита — повторная live-проверка GitHub

Дата среза: 2026-12-24. Проверки выполнены через GitHub connector по API; изменения внесены только в audit branch.

## 1. Репозиторий и PR inventory

- Репозиторий: `genesis-engine-project/genesis`, публичный, default branch `main`.
- Подключённая GitHub identity имеет repository permissions: admin/maintain/push/pull = true. Это подтверждает доступ текущей интеграции, но не является аудитом прав всех участников.
- Повторный поиск `is:open` вернул **23 открытых PR**.
- PR #54 остаётся open, base `main`, head `4458e400d64d7d57dfd9d90505255d3baff836563dbe847c3583c61ed7d6cb04`, GitHub сообщает `mergeable=true`.
- PR #54 меняет только `docs/REPOSITORY_AUDIT_2026-12-24.md`.
- Список review submissions PR #54 пуст на момент запроса. Это означает, что review submission не найден; не следует подменять этим утверждение об отсутствии всех возможных обсуждений или проверок.
- На head SHA PR #54 найден один workflow run: `А ПОЧЕМУ? — agent PR gate`, completed/success. Это не полный набор required checks и не доказывает прохождение всех проверок Ruleset.

## 2. PR #55 — подтверждение состояния и точных доказательств

PR #55 всё ещё open, base `main`, head SHA:
`f86b4848698728b707bca01e1f97a7aae12993ed0e4905d027eabea4ffa1d44c`.

Изменены ровно два файла:
- `.github/workflows/integrity-contracts.yml`
- `test_integrity_law_document.py`

На точном head SHA через Actions API найдены два workflow runs:
- `GENESIS integrity contracts`: completed / success;
- `А ПОЧЕМУ? — agent PR gate`: completed / success.

Это проверяет предлагаемый PR change на двух видимых workflow. Это не подтверждает merge, полный набор Ruleset contexts или прохождение тестов на `main`.

## 3. PR #53 — уточнение, чтобы не спутать с PR #55

PR #53 остаётся open; head SHA:
`c6a1b4cc9e13db4990ec10b87ba7b4afd1e69a61b065fa113f0dfd6d5799c4e3`.

Изменены:
- `.github/workflows/aaps-cycle-registry.yml`
- `.github/workflows/aaps-genesis-integration.yml`

Patch добавляет недостающие пути в PR-фильтры этих двух AAPS workflows:
- `AAPS/architecture/cycle_artifact_coverage.v0.1.0.json`;
- `AAPS/integrations/commons_taskgraph_adapter.py`;
- `AAPS/integrations/commons-requirements.txt`.

PR #53 и PR #55 решают **разные** path-filter issues. #53 дополняет coverage отдельных workflow; #55 убирает PR-level path filter у required `integrity-contracts` workflow. Не закрывать и не объединять их как дубликаты без отдельного анализа.

## 4. Подтверждённые замечания и уровень доказательств

| ID | Наблюдение | Статус | Приоритет |
|---|---|---|---|
| GH-CI-01 | На main `integrity-contracts` workflow имеет PR-level `paths`, способный не эмитировать required check для нерелевантных по фильтру PR | CONFIRMED (конфигурация); влияние зависит от реального Ruleset context | P0 |
| GH-CI-02 | PR #55 предлагает запускать required integrity workflow на каждом PR; два runs на его head успешны | CONFIRMED (предложение и runs), NOT MERGED | P0 |
| GH-CI-03 | PR #53 добавляет пути в два AAPS workflow filters | CONFIRMED (diff), фактическая достаточность path coverage ещё не проверена | P1 |
| GH-GOV-01 | PR #54 не имеет review submissions в ответе API; на его head виден только один успешный workflow run | CONFIRMED (ответы API на момент среза) | P1 |
| DOC-01 | README на main по-прежнему идентифицирует проект как GENESIS v0.5, ссылается на genesis-v05 и содержит snapshot 343 files / 29 dirs / 188 commits | CONFIRMED (содержимое файла); актуальность snapshot относительно текущего дерева не пересчитывалась в этом шаге | P1 |

## 5. README / документация: конкретное предложение

Не переписывать README целиком до сверки фактических entry points. Минимальный план:
1. В верхней части README обозначить canonical repository `genesis-engine-project/genesis` и текущий release/version только если он подтверждён tag/release metadata.
2. Устаревший паспорт `343 files / 29 dirs / 188 commits` либо удалить, либо явно пометить как исторический snapshot с датой и ссылкой на архив/источник.
3. Разделить историю `genesis-v05` и актуальный GENESIS Engine: исторические ссылки оставить в разделе lineage/migration, не выдавать их за текущий canonical source.
4. Переписать quickstart только после запуска инструкций на чистом окружении и фиксации точных команд, Python version и lock/dependency source.
5. Добавить таблицу «capability → implementation → tests → latest evidence SHA → maturity»; неизвестное помечать UNKNOWN.

## 6. Ограничения этой проверки

- Поиск PR перечислил 23 открытых PR, но не выполнен полный diff audit каждого из 23.
- Не получен полный перечень 15 workflow файлов в этом шаге; поэтому матрица workflow triggers/permissions/secrets остаётся незавершённой.
- GitHub Ruleset configuration не подтверждена прямым чтением настроек в этом шаге. Ссылка/упоминание Ruleset в предыдущей записи не заменяет свежего read-back.
- Не выполнялся полный исходный код census, импортный граф, тестовый прогон на локальном checkout, SBOM, CodeQL или secret scan.
- Production readiness и общий процент готовности остаются **UNKNOWN**.

## 7. Методика процентов

Не выводить «готовность GENESIS» из количества PR или файлов. В текущем аудите допустимо показывать только измеряемые доли с явным знаменателем:
- PR inventory: 23/23 найдено в текущем search result; содержательный аудит PR — не 23/23.
- PR #53/#55 diff: 2/2 рассмотрены в рамках текущего узкого CI follow-up.
- PR #54 head: 1 workflow run найден; required-check coverage UNKNOWN.
- Workflow inventory: 0/15 полностью проверены в рамках этой сессии; отдельные workflow прочитаны, но полная матрица не создана.
- Полный code/import census: UNKNOWN.
- Tests on current main HEAD: UNKNOWN.
- Production acceptance: UNKNOWN.

## 8. GitHub Docs: применённые правила

Официальная документация подтверждает:
- workflow, пропущенный из-за `paths` фильтра, может оставить check в Pending и блокировать merge;
- required status checks должны быть успешно пройдены до merge;
- job, пропущенный через условие внутри уже запущенного workflow, имеет иное поведение, чем workflow, который не запустился из-за trigger filter.

Источники:
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets

## 9. Следующий шаг

1. Получить актуальный полный набор required contexts из фактического Ruleset/branch protection UI/API, а не из YAML.
2. Для PR #55 сопоставить все required contexts с runs на одном и том же head SHA; проверить review/approval requirements.
3. Получить полный список workflow YAML с default branch и построить матрицу event → filters → permissions → secrets → required context.
4. Разобрать изменённые пути и diff PR #28, #35, #38–#52; построить overlap/dependency matrix.
5. Продолжить source/import census через checkout или tree/blob API; в текущей интеграции нет подтверждённого полного рекурсивного tree результата в этой сессии.

**Не выполнены:** merge PR, изменение main, изменение Rulesets, удаление файлов, массовое перемещение, автоматическое закрытие PR.


---

# Live continuation — 2026-12-24: exact-head CI evidence refresh

This entry supersedes earlier ambiguous summaries where the workflow-run display name was treated as if it were the job name. The job-level evidence below was fetched directly from GitHub Actions for the exact PR head SHAs.

## PR #53 — GH-23 path-filter correction

- State: OPEN / Draft / not merged.
- Branch: `fix/gh23-pr-path-filters`.
- Exact head: `c6a1b4cc9e13db4990ec10b87ba7b4afd1e69a61b065fa113f0dfd6d5799c4e3`.
- Changed files: `.github/workflows/aaps-genesis-integration.yml`, `.github/workflows/aaps-cycle-registry.yml`.
- Exact-head runs:
  - Run [51426428158](https://github.com/genesis-engine-project/genesis/actions/runs/51426428158): job `validate-reconstruction` — SUCCESS; registry identity/fingerprint checks, registry regression tests, EP001–EP003 coverage validation and coverage regression tests all passed.
  - Run [51426428165](https://github.com/genesis-engine-project/genesis/actions/runs/51426428165): job `genesis-read-only-contract` — SUCCESS; integration tests, pinned COMMONS adapter smoke test, manifest normalization/evidence verification, AAPS snapshot build and artifact publication all passed.
  - Run [51426428164](https://github.com/genesis-engine-project/genesis/actions/runs/51426428164): `agent-pr-gate` — SUCCESS.
- Conclusion: the two intended path-filter workflows and the agent gate ran successfully on the exact head. GH-23 is **validated in the PR**, but not present on `main` until the PR is merged. No merge performed.

## PR #55 — GH-58 required-check emission correction

- State: OPEN / Ready for review / not merged.
- Branch: `fix/required-integrity-check-pr-emission`.
- Exact head: `f86b4848698728b707bca01e1f97a7aae12993ed0e4905d027eabea4ffa1d44c`.
- Changed files: `.github/workflows/integrity-contracts.yml`, `test_integrity_law_document.py`.
- Exact-head jobs:
  - Run [51536473785](https://github.com/genesis-engine-project/genesis/actions/runs/51536473785): `integrity-contracts` — SUCCESS; compile, executable integrity/criteria registry tests, normative law/constitution tests, independent Witness regression tests and GENESIS-loop integrity test all passed.
  - Run [51536473720](https://github.com/genesis-engine-project/genesis/actions/runs/51536473720): `selftest` — SUCCESS; agent-gate unit tests, docs validator tests and C1–C6 acceptance tests passed. The same workflow run also contains job `agent-pr-gate` — SKIPPED by its existing branch condition for `fix/*`.
- Correction to prior wording: run 51536473720 is named as the agent PR gate workflow, but its successful job is `selftest`; its separate `agent-pr-gate` job is skipped. Do not describe the whole workflow run as a successful `agent-pr-gate` job.
- The skipped required job is treated as successful by GitHub's required-check semantics, but it is not evidence that the gate's substantive job executed on this branch. Retain this distinction in all future reports.
- Conclusion: integrity-contracts and selftest pass on the exact PR head; agent-pr-gate is skipped by branch condition. PR #55 remains unmerged, so the defect on `main` is not yet closed. Do not weaken rulesets or bypass review.

## PR #41 — tracked-Python dependency graph: scope correction

- Exact PR head: `8a41d508de5e2c1b108a047bf49891e2b5d00c47f1c0ce0b0299fad7ed230228`.
- PR-triggered run [51265348504](https://github.com/genesis-engine-project/genesis/actions/runs/51265348504): job `discover` — SUCCESS for unit tests of the static dependency analyzer; the full owner-wide scan and artifact upload steps were SKIPPED on the PR event.
- PR-triggered run [51265348646](https://github.com/genesis-engine-project/genesis/actions/runs/51265348646): `agent-pr-gate` — SUCCESS and `selftest` — SUCCESS.
- The full owner-wide scan evidence cited by PR #41 is a separate dedicated run [51262584612](https://github.com/genesis-engine-project/genesis/actions/runs/51262584612) on code SHA `f9a238597aa6343df3bfe6ed86cb4e8e25f023fabb0525a0033696b47f9a8b77`, not the PR-triggered run above. Keep those evidence identities separate.
- Conclusion: PR-triggered tests and gate pass; the PR-event job did not repeat the 92-repository scan. The bounded static Python scan has separate exact-code evidence. This does not constitute a complete runtime dependency graph or a full audit of all PR #41 changes.

## Current implementation state

| Work item | Current evidence | Status on `main` |
|---|---|---|
| GH-23 path-filter fixes | Both targeted workflows + agent gate pass on PR #53 exact head | NOT MERGED |
| GH-58 required integrity context emission | integrity-contracts + selftest pass on PR #55 exact head; agent-pr-gate job skipped by branch condition | NOT MERGED |
| PR #41 tracked-Python graph | PR tests/gates pass; separate full scan evidence exists | NOT MERGED |
| Repository-wide semantic/runtime audit | Not established by these checks | UNKNOWN |
| Production master acceptance | Not established by these checks | UNKNOWN |

## Next execution order

1. Reconcile PR #53 and #55 with the active ruleset's exact required contexts and independent review state; do not merge automatically.
2. Continue the 15-workflow matrix: triggers × changed paths × required contexts × permissions × timeout × concurrency × cancellation safety.
3. For each missing timeout/concurrency policy, classify job semantics before changing it; never apply blanket cancellation to non-idempotent or publication steps.
4. Review PR #41 changed-file diff and its source graph boundaries; keep static graph, runtime graph, and full capability review as separate claims.
5. Keep all findings, corrections, evidence links and implementation decisions in this same repository journal and existing PR #54. Do not create a parallel report or export.




---

## 23. Canonical consolidated audit record — cross-session handoff (2026-12-24)

### 23.1 Единственная точка правды

- Канонический файл аудита: `docs/REPOSITORY_AUDIT_2026-12-24.md`.
- Рабочая ветка консолидации: `audit/consolidated-audit-2026-12-24`.
- PR консолидации: [#56 — консолидированный аудит репозитория](https://github.com/genesis-engine-project/genesis/pull/56).
- Это продолжение существующего аудита, а не новый независимый отчёт. Все новые находки, исправления, доказательства и изменения статуса добавлять в этот файл; не плодить параллельные отчёты и не экспортировать отдельные форматы.
- На момент этой записи файл отсутствует в `main` (чтение `main:docs/REPOSITORY_AUDIT_2026-12-24.md` вернуло NOT_FOUND). Поэтому он доступен через PR/ветку, но ещё не является частью default branch. Не заявлять, что отчёт уже опубликован в `main`.

### 23.2 Сверка параллельных PR

| PR | Назначение | Текущее известное состояние | Правило дальнейшей работы |
|---|---|---|---|
| [#53](https://github.com/genesis-engine-project/genesis/pull/53) | GH-23: два AAPS path-filter исправления | OPEN / Draft / не слит; точные целевые workflow checks ранее наблюдались успешными на head | Сохранить отдельным implementation PR; не считать исправление применённым к `main` до merge |
| [#54](https://github.com/genesis-engine-project/genesis/pull/54) | Ранний доказательный аудит; тот же путь основного отчёта | OPEN / Draft; параллельная ветка `audit/repository-assessment-2026-12-24` | Источник исторических доказательств и уточнений; не создавать второй постоянный отчёт. Перед закрытием/слиянием сверить уникальные коммиты и evidence с #56 |
| [#55](https://github.com/genesis-engine-project/genesis/pull/55) | GH-58: публикация обязательного `integrity-contracts` check | OPEN / не слит; integrity-contracts и selftest ранее PASS на exact head; agent-pr-gate job был SKIPPED по условию ветки | Отдельный implementation PR; сохранять правила защиты main |
| [#56](https://github.com/genesis-engine-project/genesis/pull/56) | Интеграция аудита и обновление README | OPEN; содержит основной audit document и README | Единственный PR-кандидат для публикации консолидированного отчёта |

Состояния выше — исторически подтверждённые наблюдения из GitHub API и предыдущих записей, а не утверждение о свежем повторном опросе всех PR/checks в момент каждого будущего чтения.

### 23.3 Что уже собрано

- Исторические и live-срезы структуры репозитория, README, дерева файлов и крупных media assets.
- Инвентаризация 15 GitHub Actions workflows и анализ триггеров, path filters, permissions, timeouts, concurrency и action SHA pins.
- Снимки открытых PR и зависимости/последовательности интеграции.
- Проверка активного ruleset `main-stream0-gate`: три обязательных контекста `agent-pr-gate`, `selftest`, `integrity-contracts`; strict mode, без bypass actors.
- Разбор дефектов GH-23 и GH-29–GH-65, включая required-check emission, ошибочные success semantics, журналирование/публикацию, production-vs-sandbox evidence, repo hygiene, security posture, dependency reproducibility и media lifecycle.
- Ревизии процентов с явными знаменателями и оговорками; общий процент готовности GENESIS не объявлять без единого взвешенного реестра требований и свежих доказательств.
- Предложения по CI coverage map, PR dependency graph, workflow contract auditor, evidence freshness, artifact lineage, repository passport generator, safe migration planner и production acceptance bundle.

### 23.4 Обязательные исправления качества самого аудита

1. **Нормализовать идентификаторы находок.** В разных слоях отчёта встречаются повторные/перекрывающиеся номера и алиасы (например, исходный GH-23 и более поздний GH-32 описывают один класс AAPS path-filter gap; GH-29/GH-58 относятся к required `integrity-contracts` emission). Создать один реестр canonical ID → aliases → root cause → evidence → fix PR → closure state. Не перенумеровывать историю молча.
2. **Разделить факт, гипотезу, рекомендацию и закрытие.** Для каждой находки обязательны: severity, confidence, exact path/line or setting, observed SHA, reproduction/evidence URL, impact, owner, remediation PR, regression test, current state и last-verified timestamp.
3. **Устранить временные противоречия.** Старые срезы сохранять как append-only историю, но помечать SUPERSEDED, если более поздняя проверка называет точную причину или исправляет интерпретацию.
4. **Пересчитать только проверяемые метрики.** Раздельно показывать inventory coverage, code review coverage, test execution, conformance, evidence freshness, production acceptance и catalogue status. Не усреднять несопоставимые проценты.
5. **Не считать PR fix закрытием дефекта.** Статусы: OBSERVED → CONFIRMED → FIX_PROPOSED → FIX_IN_PR → VERIFIED_ON_EXACT_HEAD → MERGED_TO_MAIN → VERIFIED_ON_MAIN. Только последний статус закрывает дефект в основной ветке.
6. **Поддерживать компактный актуальный dashboard в начале файла.** Последний проверенный main SHA, audit branch SHA, дата проверки, PR state, P0/P1 открытые пункты, процент по каждому знаменателю и ссылки на подробные разделы.

### 23.5 Текущие границы и следующие действия

- PR #53 и #55 — предложения исправлений, не исправления `main`.
- PR #54 и #56 — параллельные audit PR; не сливать оба отчёта как независимые документы. Сначала сравнить diff/коммиты/evidence, сохранить уникальные материалы в каноническом файле #56, затем решить судьбу #54 отдельным действием.
- README в PR #56 получил обновлённые паспортные числа, но его верхняя идентичность всё ещё начинается с GENESIS v0.5; считать исправление README частичным, пока первый экран, quickstart и текущая точка входа не сверены с реальным Engine.
- Основной код, workflows, ruleset, secrets, production assets и production authorization этим документальным обновлением не менялись.
- Производственная пауза сохраняется: никакой production generation, recording, editing, QC-as-production, packaging, release или publication без предусмотренного явного resume approval.
- Следующий технический приоритет: завершить exact-head матрицу обязательных checks для PR-классов; затем проверить diff/зависимости PR #41 и runtime/recovery цепочки; затем закрывать подтверждённые workflow defects отдельными малыми PR с регрессионными тестами.

### 23.6 Session handoff contract

В следующей сессии начинать с этого файла и PR #56, а не с повторного сбора отчёта с нуля. Сначала обновить live GitHub state (main SHA, audit branch SHA, PR states, exact-head checks, ruleset), затем дописать этот же документ. Любое число без источника/знаменателя/среза помечать UNKNOWN. Не объявлять commit, merge, CI PASS или defect closure без фактического ответа GitHub API.



---

## 24. LIVE DELTA — перепроверка GitHub на 2026-12-24 (после PR #56)

Этот раздел дополняет прежние снимки. При конфликте чисел приоритет у этого раздела и указанного exact SHA. Исторические значения выше не удаляются.

### 24.1 Канонический путь и идентификаторы

- Единственный консолидированный документ: docs/REPOSITORY_AUDIT_2026-12-24.md в ветке audit/consolidated-audit-2026-12-24, доставляется через PR #56.
- Предыдущая ссылка на AUDIT.md в корне и commit SHA 68c9263a... не подтверждены GitHub API: путь AUDIT.md в указанной ветке возвращает 404. Не использовать эти значения как доказательство записи.
- PR #56: head e8c1413ee85f04a1c24514c0a124638bfcd81630e9444037731fdf97215c683a, base main; изменяет README.md и добавляет этот документ.
- Проверенный main HEAD на момент повторного среза: 6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b.
- Recursive tree main: 1,274 entries, truncated=false. Это число объектов дерева, не число исходных файлов и не доказательство содержательного review каждого файла.

### 24.2 Точное число открытых PR — исправление предыдущей ошибки

REST GET /pulls?state=open&per_page=100 вернул 24 открытых PR, номера по убыванию: #56, #55, #53, #52, #51, #50, #49, #48, #47, #46, #45, #44, #43, #42, #41, #40, #39, #38, #37, #36, #35, #32, #30, #28.

Предыдущая запись о 25 открытых PR была ошибочной. Удалённый PR #54 в открытый список не входит. На следующем срезе повторить REST list и Search API и сохранить совпадение.

### 24.3 Exact-head CI для PR #56 — не PASS

На exact head e8c1413... GitHub Check Runs API вернул три проверки:
- agent-pr-gate: completed / skipped;
- selftest: completed / success;
- genesis: in_progress.

Ruleset требует контексты agent-pr-gate, selftest, integrity-contracts со strict required status checks. В этом снимке integrity-contracts отсутствует среди трёх check runs, а agent-pr-gate имеет conclusion skipped. Следовательно, нельзя объявлять PR #56 CI-green или ready-to-merge. Дождаться завершения всех workflows и проверить required contexts через check-runs + combined status на том же SHA. Не считать workflow success эквивалентом required context success.

### 24.4 Активный Ruleset — точное содержимое

Ruleset main-stream0-gate, ID 30273547, enforcement active, target branch refs/heads/main. Включает required status checks agent-pr-gate, selftest, integrity-contracts; strict_required_status_checks_policy=true; non_fast_forward; deletion.

В прочитанном объекте ruleset отсутствуют правила required pull request reviews, CODEOWNERS review и linear history. Это наблюдение только об этом repository ruleset; отдельно проверить legacy branch protection и организационные политики, если доступно.

### 24.5 Фактическое состояние GitHub hygiene на main

- .github/CODEOWNERS: глобальный владелец * @rtynbirf, плюс /.github/ @rtynbirf; subsystem ownership не настроен. Комментарий о владельцах «обязательны к ревью» сам по себе не включает обязательное approval в GitHub.
- .gitignore: только __pycache__/ и *_run.txt. Это узкое покрытие; прежде чем расширять, проверить реально используемые IDE/cache/build/venv/secret paths и не игнорировать важные fixtures.
- README.md на main по-прежнему содержит историческую идентичность GENESIS v0.5, старые паспортные показатели 343 / 29 / 188 / 2026-12-16 / 1. PR #56 предлагает обновлённые числа, но на main исправление ещё не присутствует.
- pyproject.toml в корне отсутствует (GitHub Contents API вернул 404). Наличие/отсутствие других lock-файлов нужно проверять отдельно по полному дереву, не выводить из отсутствия pyproject.
- В recursive tree main обнаружено 15 workflow-файлов: aaps-commons-integration.yml, aaps-cycle-registry.yml, aaps-genesis-integration.yml, aaps-singulyar-integration.yml, aaps-source-drift.yml, apo-chemu-agent-pr-gate.yml, apo-chemu-production-validation.yml, full-cycle-1585-validation.yml, genesis-v05-watch.yml, integrity-contracts.yml, invariant-witness.yml, pentad.yml, production-cycle-212.yml, source-account-audit.yml, stream0-closeout.yml. Их наличие не доказывает актуальную работоспособность или обязательность.

### 24.6 Пересмотр статуса аудита и процентов

- Inventory: 1,274/1,274 объектов дерева перечислено на main SHA 6357fead... — 100% именно inventory tree retrieval, не 100% code review.
- Content review: UNKNOWN — все 1,191 файлов не прочитаны и не классифицированы по импорту/назначению.
- PR review: 0/24 полноценно разобраны в этом live delta. Получен актуальный список; наличие заголовков и веток не равно forensic review diff, tests, dependencies и mergeability.
- Workflow review: 0/15 полностью проверены в этом live delta. Имена перечислены; требуются триггеры, permissions, path filters, secrets exposure, pinned actions, concurrency, artifacts и exact run evidence.
- Production acceptance: UNKNOWN. Ни tree, ни PR list, ни README не подтверждают принятие полного производственного результата.
- Предыдущие проценты 81.1%, 62.5%, 36.7%, 56.7% и 59.2% — исторические оценки с разными знаменателями. Не переносить их в единый рейтинг и не выдавать за свежепересчитанные live метрики. До восстановления точных контрольных списков/знаменателей — current overall readiness = UNKNOWN.

### 24.7 Следующие конкретные действия

1. Дождаться и перепроверить PR #56 exact-head checks; не сливать автоматически.
2. Разобрать PR #55 отдельно как потенциальное исправление обязательного integrity-contracts для docs-only PR; сравнить diff и точный результат на его HEAD.
3. Провести PR forensic review по 24 PR: diff, changed files, base/head ancestry, mergeability, check runs, reviews, dependency edges и overlap matrix. Начать с #55, #53 и runtime/recovery цепочки #40–#52.
4. Прочитать и классифицировать все 15 workflows, затем сопоставить фактические триггеры и emitted contexts с ruleset.
5. Построить import graph из tracked Python source, проверить динамические imports, entrypoints, scripts, tests и external consumers; PR #41 уже заявляет dependency graph, его результат надо проверить против main.
6. Не перемещать, не удалять и не переименовывать файлы до dependency/import census и миграционной карты.
7. GitHub hygiene: предложить отдельный PR для CONTRIBUTING.md, issue/PR templates, subsystem CODEOWNERS (только реальные владельцы), более строгого review gate, dependency review, CodeQL/secret scanning/push protection и release provenance. Сначала проверить доступность функций по плану GitHub и фактические настройки; не заявлять включение по одному YAML.

Статус этого delta: наблюдения GitHub API записаны; никаких изменений в main, Ruleset, workflows или production state не сделано.

---

# Журнал актуализации — повторная проверка PR #56

Дата проверки: 2026-12-24 (снимок GitHub на момент последнего обращения к API).

## Текущее состояние канонического отчёта

- Канонический путь: `docs/REPOSITORY_AUDIT_2026-12-24.md`.
- Ветка: `audit/consolidated-audit-2026-12-24`.
- PR: #56, открыт, не Draft, не merged.
- HEAD PR #56: `c3cd4e726311f7842bd5405a6f660526c076e50f71cf9c7d2923a0a2e3949558`.
- PR содержит 8 коммитов и 2 файла: `README.md`, этот канонический отчёт.
- На момент проверки отчёт содержит 5 746 строк; blob SHA: `4e4220f42820e6b507cd3a6ff8fba57399f8295f1892bb9cc499808e479d62fe`.

## CI на точном HEAD

| Check | Состояние | Интерпретация |
|---|---|---|
| `selftest` | SUCCESS | Проверка завершилась успешно на указанном HEAD |
| `agent-pr-gate` | SKIPPED | Проверка не выполнялась; это не PASS |

Других check-runs в ответе GitHub Checks API на момент запроса не обнаружено. Поэтому нельзя утверждать, что все required checks завершены успешно. Требуется сверить branch protection/ruleset с фактическим списком проверок и выяснить, почему `agent-pr-gate` пропущен.

## Актуальный вывод

1. Консолидация отчёта сохраняется: два файла в PR #56, один из них — единый реестр аудита, второй — README с навигацией.
2. PR #56 не объединён с `main`; изменения ещё не являются состоянием основной ветки.
3. CI нельзя называть полностью зелёным: `selftest` успешен, `agent-pr-gate` пропущен, остальные проверки в текущем API-снимке отсутствуют.
4. Исторические проценты из предыдущих разделов не пересчитываются без повторного получения их исходных знаменателей и проверки критериев. Они не являются общей готовностью GENESIS.
5. Следующий шаг — проверить required status checks/rulesets, workflow triggers и причину SKIPPED, затем запустить/дождаться полный набор проверок на новом точном HEAD.

## Правило обновления этого журнала

Каждый новый цикл аудита добавляется сюда с датой, веткой, точным HEAD, blob SHA, списком изменённых файлов, результатами проверок и ссылками на PR/issues. Исторические снимки не переписываются задним числом; исправления и новые доказательства добавляются отдельными записями.

---

# Актуализация консолидации — PR #67 и устранение дублирующих аудитов

Дата: 2026-12-24. Этот раздел добавлен после обнаружения второго открытого PR #67, содержащего отдельный аудит и три исправления кода. Цель — сохранить **один канонический отчёт** в `docs/REPOSITORY_AUDIT_2026-12-24.md`, не потерять полезные результаты PR #67 и не смешать заявленные результаты с уже принятыми в `main`.

## 1. Канонический источник и дублирование

- Канонический документ: `docs/REPOSITORY_AUDIT_2026-12-24.md` в PR #56.
- PR #56: `audit/consolidated-audit-2026-12-24` → `main`; открыт, не merged.
- PR #67: `audit/report-2026-12-24` → `main`; открыт, не merged; содержит альтернативный `AUDIT_REPORT_2026-12-24.md`, README-изменения и три исправления Python.
- PR #54 — предыдущий черновик аудита; не является каноническим.
- Не создавать третий параллельный отчёт. Материалы PR #67 должны быть либо перенесены в этот документ после проверки, либо оставаться явно помеченными как отдельная ветка/предложение до проверки.

## 2. Что добавляет PR #67

По diff PR #67 (head `fdb59f88bae7f82a35466d8d45598c7db3f502e02243f48edd8cd1f97889e2d9`) предложены следующие исправления:

| Файл | Изменение | Статус относительно main |
|---|---|---|
| `planner_v06.py` | Добавлен импорт `Any`, чтобы runtime-инспекция аннотаций через `typing.get_type_hints()` не завершалась NameError | Есть в PR #67; в main не подтверждено |
| `planner_v06.py` | Удалён дублирующийся ключ `initial_artifacts` в dict literal | Есть в PR #67; в main не подтверждено |
| `run_operator_genesis.py` | Чтение JSON переведено на контекстный менеджер `with open(...)` | Есть в PR #67; в main не подтверждено |

PR #67 описывает 410 успешных тестов. Это **заявление в описании PR**, а не подтверждённый здесь результат exact-head CI: при текущем запросе Combined Status API не вернул check-runs для указанного SHA. До отдельной проверки нельзя маркировать эти исправления как merged, принятые или прошедшие обязательные checks. Изменения не находятся в `main`, пока PR не будет проверен и слит.

## 3. Дополнительные находки PR #67 — очередь независимой перепроверки

Следующие замечания присутствуют в альтернативном отчёте PR #67. Они включаются в единый реестр как **кандидаты на воспроизведение**, а не как автоматически подтверждённые дефекты:

1. `runtime_v06.py:188-196` — возможный torn-read при получении набора входных артефактов под отдельными блокировками; требуется конкурентный regression test.
2. `genesis_loop_v01.py:57` — выполнение LLM-сгенерированного кода через `exec()`; необходимо доказать границу исполнения и исключить трактовку локального subprocess как полноценной sandbox.
3. `meta_operator.py:61` — широкое подавление исключений с возвратом `None`; проверить вызывающие контракты и наблюдаемость ошибки.
4. `meta_operator.py:70` — вычисление неиспользуемого `caps` и подозрительный фильтр; подтвердить статическим анализом и тестом поведения.
5. `llm_anthropic_v01.py` — необработанное отсутствие API key, большой timeout, отсутствие тестов; проверить реальный интерфейс и допустимую политику отказа.
6. `semantic_core_v01.py:76` — проверяемое, но не используемое значение `assumptions`; определить, является ли это мёртвым кодом или пропущенной частью трассировки.

Перед изменением файлов проверить открытые PR и потребителей модулей. В частности, не менять runtime/loop/meta-operator файлы, пересекающиеся с PR #40/#47/#50/#52, пока не построена карта конфликтов и зависимостей.

## 4. Исправление противоречий по CI и GitHub

Ранее в аудиторских материалах были формулировки, что required context `integrity-contracts` может отсутствовать на PR из-за path filters. PR #55 заявляет конкретное исправление: workflow запускается на каждом pull request без workflow-level `pull_request.paths`, при сохранении push-фильтра. Поэтому:

- прежние наблюдения о пропуске required check сохраняются как **исторические**, привязанные к соответствующему SHA до PR #55;
- нельзя повторять их как актуально доказанный дефект после PR #55 без новой проверки точного HEAD и событий;
- PR #55 открыт и не merged на момент этой актуализации; исправление ещё не является состоянием `main`;
- обязательная проверка должна быть подтверждена на конкретных SHA PR #55 и PR #56; пропущенный job (SKIPPED) не следует называть PASS;
- формулировки об ошибках workflow path filters из прежнего снимка 23.12 не являются доказательством ошибок всех текущих триггеров. Для каждого workflow требуется тест-матрица событий и путей.

В PR #67 также отмечено, что предварительное подозрение на повреждённые `branches:` фильтры было ложным срабатыванием текстового вывода. Эту конкретную гипотезу считать снятой; остальные trigger/path-filter риски проверять отдельно.

## 5. Проценты: разные знаменатели, не сводить в один рейтинг

В материалах аудита встречаются разные измерения:

- 1,274/1,274 объектов — полнота получения recursive tree на зафиксированном SHA, не полнота чтения и аудита кода.
- 15/15 workflows — инвентаризация, не доказательство корректности всех workflow.
- 81.1% — экспертная оценка набора из 17 ключевых модулей в одном из прежних снимков.
- 62.5% — экспертная взвешенная оценка 13 подсистем в альтернативном отчёте PR #67; это не равнозначно проценту пройденных production gates.
- 20/32 = 62.5% — отдельная метрика производственных gates, знаменатель которой менялся при добавлении EP004.
- GitHub/community checklist, CI checks и PR inventory — отдельные контрольные списки со своими знаменателями.

**Общая готовность GENESIS к автономному выпуску production-фильма остаётся UNKNOWN**, пока не предъявлены точный финальный master, полная длительность/потоки, provenance, independent QC и явное acceptance evidence. Не усреднять перечисленные проценты.

## 6. Порядок интеграции

1. Сверить diff PR #67 с актуальным `main`, выполнить тесты и статические проверки на exact head; проверить отсутствие конфликтов с открытыми PR.
2. Проверить три исправления отдельно; при подтверждении перенести их в профильный кодовый PR либо согласованно оставить в PR #67. Не переносить код в документационный PR #56.
3. Воспроизвести шесть дополнительных кандидатов из §3 на точном `main` SHA; для каждого записать минимальный тест, результат и владельца/PR.
4. Перепроверить PR #55 и required contexts на точном HEAD; не объявлять CI green по отсутствующему/пропущенному check.
5. После интеграции обновить этот единый отчёт с точным SHA, результатом checks, изменёнными файлами и ссылками на PR.
6. Не закрывать и не сливать PR автоматически; порядок слияния определяется зависимостями, review и required checks.

## 7. Журнал источников этой актуализации

- PR #55 — https://github.com/genesis-engine-project/genesis/pull/55
- PR #56 — https://github.com/genesis-engine-project/genesis/pull/56
- PR #67 — https://github.com/genesis-engine-project/genesis/pull/67
- PR #67 head: `fdb59f88bae7f82a35466d8d45598c7db3f502e02243f48edd8cd1f97889e2d9`
- Базовый main SHA PR #56/#67: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`


---

# Сессия 3 аудита — 2026-12-24: кодовый уровень, живое исполнение тестов, матрица workflow 15/15, зонды security-функций GitHub

Запись оформлена по протоколу раздела H (датированная запись в этот же файл; история не переписывается). Дополнения к разделам A (A2), B (B3), C (строки CD-01…CD-18/CI-W/DOC/SEC вставлены в таблицу реестра) и F (F1) сделаны выше; ниже — полный технический контент сессии. Дубликат этой записи ведётся в append-only журнале PR #54; канонический документ — настоящий.

## 3.1. Метод и границы

- Локальный клон `main` @ `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b` (2168 коммитов). Sparse-checkout без медиа-ассетов (`*.wav`/`*.mp4` под `GENESIS/production/apo-chemu/assets/`); их отсутствие проверено (`git ls-tree`: 98 tracked, 0 на диске; ни один исполнявшийся тест на них не ссылается — все медиа-тесты синтезируют fixtures через `ffmpeg -f lavfi`).
- **Живое исполнение тестов**: 141 модуль (48 в корне + 93 в подкаталогах: production-cycle-212 — 77, apo-chemu/tests — 4, full-cycle-1585 — 1, AAPS/registry — 4, AAPS/integrations/genesis — 5, AAPS/integrations — 2), каждый изолированно: `timeout 180 python3 -m unittest -v <module>` из своего каталога. Python 3.12.16 / ffmpeg 7.1.5 / ffprobe 7.1.5 / Linux. Перед прогоном `compileall`: 0 синтаксических ошибок.
- **Статический ревью кода**: полный разбор 10 приоритетных модулей (core/runtime/distributed/planner/media/witness/supervisor/sandbox/recovery/loop) + обзор остальных; CD-01/CD-02/CD-07 воспроизведены динамически (repro-скрипты выполнены против реального кода).
- **Матрица workflow**: все 15 файлов `.github/workflows/` прочитаны полностью; 6 осей контроля.
- **Зонды GitHub API** (admin token): security-функции, ruleset, PR; ключевые цитаты кода перепроверены вручную.
- Не делались: merge, изменения на main, изменения ruleset/настроек, массовые перемещения файлов.

## 3.2. Тесты на main HEAD — измерено (закрывает «UNKNOWN» из B1)

| Метрика | Значение |
|---|---|
| Модулей исполнено | 141/141 (не импортировались: 0; зависаний >180 c: 0) |
| Тестов исполнено | 2029 |
| PASSED / SKIPPED / FAILED / ERROR | 2027 / 1 / 0 / 1 |
| Модулей с exit 0 | 140/141 |

Единственный ERROR — `AAPS/integrations/genesis/test_commons_live_smoke`: ENV-отсутствие пиннутого внешнего пакета COMMONS (`ModuleNotFoundError: No module named 'taskgraph'`; адаптер намеренно переводит в `TaskGraphAdapterError(...)` — by-design live-smoke; соседний адаптерный тест корректно skipIf). Дефектов кода тестами НЕ обнаружено.

Реальный ffmpeg подтверждён: `test_one_run_real_media_v07` (2), `test_genesis_core_media_v09` (4), `test_real_video_runtime_v08` (14), `test_visual_qa_v09` (5), `test_media_runtime_bridge_v07` (7) — зелёные с реальным кодированием/проверкой H.264/AAC.

Границы: доказано только для Python 3.12.16/Linux/ffmpeg 7.1.5; зелёные тесты не доказывают production-приёмку и не отменяют статические дефекты (CD-*) — статический ревью находит то, что тесты не покрывают.

**Долговременное evidence в репозитории:** `docs/assurance/test-runs/2026-12-24/` — README-сводка + `MODULE_STATUS.tsv` (141 строка: модуль | каталог | exit | wall-сек) + `SHA256SUMS.txt`.

## 3.3. Матрица workflow 15/15 (закрывает ось «триггеры × пути × permissions × timeout × concurrency × pin»)

| Контроль | Значение | Доля |
|---|---|---|
| Actions закреплены полным 40-симв. SHA | 33/33 | 100% |
| `timeout-minutes` объявлен | 3/15 (source-account-audit 30, full-cycle-1585 10, genesis-v05-watch 1 шаг=5) | 20% |
| `concurrency` объявлена | 5/15 | 33.3% |
| Минимальные права (только `contents: read`) | 13/15 | 86.7% |
| `persist-credentials: false` на checkout | 1/15 (production-cycle-212) | 6.7% |
| Симметрия push/PR path-фильтров | 12/15 | 80% |
| Висячие ссылки на файлы в шагах | 0 | 100% |

Дефекты (строки CI-W1…W3 в таблице раздела C): genesis-v05-watch триггер; source-account-audit привилегии + перезапись неизменяемого снапшота + continue-on-error; pentad `contents: write` с прямым push в main (контракт записи должен попасть в threat model); асимметрии путей aaps-genesis-integration / aaps-cycle-registry (PR #53); отсутствие emission required check (GH-58, PR #55). Позитив: 33/33 pinned by SHA; только GITHUB_TOKEN; ни одного dangling-файла.

## 3.4. Кодовые дефекты CD-01…CD-18 — полный реестр

Метод: полный статический разбор + динамическое воспроизведение для CD-01/CD-02/CD-07. Идентификаторы CD-* не пересекаются с GH-* и FEAT-*. Все заведены в Issues #57–#66.

### HIGH

**CD-01 — RELEASE-гейт в тупике на мультартефактных прогонах (Issue #57).** `state_reconstruction_v01.py:221-229`:
```python
artifact_hashes = set(state["artifacts"].values())
evidence_hashes = { item["subject_sha256"] for item in state["evidence"].values()
                    if item["status"] == Status.PASS.value }
if not artifact_hashes or evidence_hashes != artifact_hashes:
    raise ValueError("release requires current PASS evidence for every artifact")
```
Правило реплея требует PASS-evidence для **всех** артефактов журнала (`ARTIFACT_REGISTERED` пишется для каждого выхода каждой задачи), но `genesis_core_v09` выпускает evidence только для требуемых выходов intent. Любой промежуточный артефакт (например `production_verify` в real-video манифесте) или внешний верификатор со своим хешем (хеш медиафайла ≠ хеш JSON-значения) делает множества неравными. Воспроизведено дважды: полностью PASS-прогон (все задачи ACCEPTED, witness PASS, checkpoint verified, release authority выдан) завершается `HOLD reason=state_reconstruction_failed`. Fail-closed — опасное не выпускается, но задокументированный RELEASE-путь недостижим, истинная причина маскируется под «state reconstruction failure». Исправление: сверять evidence с требуемыми выходами intent (или явно помечать промежуточные артефакты и исключать из обязательного покрытия), сохраняя fail-closed семантику; регресс-тест «мультартефактный прогон → RELEASE» + тест «внешний верификатор со своим хешем».

**CD-02 — CLI воркера всегда exit 0 (Issue #58).** `distributed_v09.py:845-852`: `main()` возвращает 0 при любых терминальных состояниях (`state = worker.run_until_terminal(...); print(json.dumps(state)); return 0`). CI/планировщик не может отличить успех от отказа воркера по коду выхода. Исправление: 0 только при DONE/RELEASED; ненулевой для FAILED/BLOCKED/STUCK/timeout; JSON печатается всегда; регресс-тесты на каждый терминальный статус.

**CD-03 = R-07 — fail-open exit code сканера (Issue #66).** `source_dependency_graph_v01.py` `main()`: `return 0 if counts["PASS"] > 0 else 1` — при смешанном результате (91 PASS + 1 UNKNOWN) общий статус PARTIAL, процесс завершается успешно, workflow показывает SUCCESS при неполном покрытии. По состоянию на срез не исправлено на main. Исправление: exit 0 только при общем PASS; JSON сохранять и при ненулевом коде; регресс-тесты на смешанные счётчики.

### MEDIUM

**CD-04 (Issue #63).** `distributed_v09.py:291-349,570-592` — `max_attempts` не enforced в `claim()`: счётчик растёт при захвате, но отказ по достижении лимита проверяется только в supervisor-пути перепостановки; цикл claim→abandon сжигает бюджет неограниченно. Исправление: отказ в `claim()` при `attempts >= max_attempts`; тест на исчерпание.

**CD-05 (Issue #63).** `distributed_v09.py:623-631` — статус задачи FAILED никогда не записывается; ветки `run_state` для FAILED недостижимы (мёртвый код): задача либо перепостановляется, либо остаётся RUNNING. Вместе с CD-02 отказ задачи в распределённом контуре почти невидим снаружи. Исправление: записывать FAILED при исчерпании попыток; тест терминального состояния.

**CD-06 (Issue #64).** `README.md:113` vs `distributed_v09.py:307-311` — README v0.9 обещает «просроченная аренда захватывается другим воркером», код сознательно запрещает захват чужой просроченной lease обычным воркером (перепостановка — только supervisor). Задокументированный контракт ≠ реализация. Исправление: либо поправить README, либо реализовать захват с fencing — выбрать одно осознанно.

**CD-07 (Issue #64).** `engine_v0_2.py:26-31` — `canonical()` = `json.dumps(..., sort_keys=True, separators=(",", ":"))` без `allow_nan=False`: worker вернул `float('nan')` → артефакт публикуется, хеш считается над нестандартным токеном `NaN`, значение попадает в registry.json и JSONL-журнал; witness/manifest канонайзеры используют `allow_nan=False` → `_artifact_integrity` бросает uncaught ValueError, `execute_genesis` умирает traceback'ом БЕЗ evidence bundle; два домена канонизации расходятся на нечисловых float — тихо ослабляя гарантию «независимой перепроверки». Исправление: `allow_nan=False` в `engine_v0_2.canonical()`; тест NaN-выхода воркера (ожидание — структурированный REJECTED, не crash).

**CD-08 (Issue #64).** `runtime_v06.py:131-134`, `genesis_pipeline_v07.py:63-66,371-374`, `integrity_criteria_registry_v01.py:177-179`, `real_video_runtime_v08.py:272-277` — durable-записи атомарны rename'ом, но без fsync файла и каталога: после crash/потери питания файл может оказаться пустым/недописанным ПОСЛЕ переименования — нарушение собственных durability-гарантий; фиксированное имя `.tmp` в параллельных воркерах — коллизии. Исправление: fsync(tmp)+fsync(dir); уникальные temp-имена (pid/uuid).

### LOW (CD-09…CD-18, Issue #65)

- **CD-09** `runtime_v06.py:422-434` — ключ кэша fingerprint задачи не включает acceptance-критерии: устаревший REUSED обходит более строгие ворота.
- **CD-10** `visual_qa_v09.py:289-296` — CLI возвращает 0 при FAIL-вердикте (сиблинги возвращают 1).
- **CD-11** `distributed_v09.py:169-182` — `enqueue_plan` сообщает enqueued:N, хотя `INSERT OR IGNORE` молча пропустил устаревшие строки (изменённый план сохраняет старые правила).
- **CD-12** `genesis_core_v09.py:82-102` — полный replay `reconstruct_state` на каждый append (O(N²)); все ошибки checkpoint глотаются → постоянный UNKNOWN. Ответ практики — F-13 perf-бюджет.
- **CD-13** `genesis_core_v09.py:181-184` — выходы задачи, ссылающиеся на неизвестные артефакты, молча пропадают из журнала (ни события, ни ошибки).
- **CD-14** `distributed_v09.py:297-328,462-490` — wall-clock lease: скачок часов strand'ит живых воркеров / продлевает lease мёртвых; нет skew-запаса.
- **CD-15** `genesis_core_v09.py:58-59,336` — повторный `execute_genesis` на существующем пути журнала бросает сырой FileExistsError вместо структурного BLOCKED.
- **CD-16** `witness_v05.py:99-110` — `verify_fixed_point` подтверждает CONFIRMED вакуумно, когда стабилизация заявлена на последнем шаге (пустой хвост проверки).
- **CD-17** `execution_claim_ledger_v01.py:37,183` — соединения SQLite никогда не закрываются (`__init__`/`get`; context manager не закрывает).
- **CD-18** `reconcile.py:79` — запись конфликта в журнале молча обрезается до 8 (R_ij[:8]); `genesis_pipeline_v07.py:289` — Final Artifact Gate читает last-inserted по имени, а не runtime `latest`-указатель.

### Проверенные сильные механизмы (баланс)

Атомарный fenced claim/complete (`BEGIN IMMEDIATE` + per-claim token + rowcount); failover supervisor (expiry + exact-attempt binding + mutation-detecting verifier + row CAS); BinaryArtifactStore containment (symlink-отказ по компонентам, re-hash перед publish); Docker-песочница (digest-allowlist, no-network/read-only/non-root, UNKNOWN на неподтверждённом завершении); witness с собственной hash-chain реализацией и перепроверкой evidence ID; событийная цепочка exclusive-create + fsync. Это объясняет, почему 2029 тестов зелёные при наличии CD-дефектов: дефекты лежат вне покрытых тестами путей (мультартефактные прогоны, NaN, fsync-окна, смешанные статусы).

## 3.5. Security-функции GitHub — живые зонды (закрывает live-state требование GH-62)

| Функция | Состояние | Доказательство |
|---|---|---|
| Dependabot alerts | **DISABLED** | `GET /repos/…/vulnerability-alerts` → HTTP 404 |
| Code scanning | **НЕТ анализов** | `GET /repos/…/code-scanning/analyses` → HTTP 404 |
| Secret scanning | **DISABLED** | `GET /repos/…/secret-scanning/alerts` → HTTP 404 (public-репозиторий, функция доступна) |
| Private vulnerability reporting | **ENABLED** | `GET /repos/…/private-vulnerability-reporting` → HTTP 200 |
| Push protection | UNKNOWN | через API напрямую не определяется |

Ruleset main переподтверждён: `non_fast_forward` + `deletion` + required checks `agent-pr-gate`, `selftest`, `integrity-contracts` (strict), bypass actors отсутствуют, правило обязательного PR/review по-прежнему отсутствует (GH-13 не изменён). PR #55 (ready, mergeable_state=clean) и PR #53 НЕ слиты — дефекты живы на main. Issue #59.

## 3.6. Документационные дефекты (строки DOC-D1..D8 в таблице раздела C)

README: заголовок «GENESIS v0.5» против слоёв v0.6–v0.10 + Core v0.9; паспорт «343 файла / 29 папок / 188 коммитов / 2026-12-16 / 1 релиз» против фактических ≥1274 записей дерева / 2168 коммитов / 0 релизов; изображения через jsdelivr CDN от `rtynbirf/genesis-v05@main`; ссылки на старый дом (KNOWN_ISSUES.md:30, llms.txt «Тестов 31»). CITATION.cff → `rtynbirf/genesis-v05`, v0.5.0, 2026-11-28. CHANGELOG: только `[Unreleased]` + ложное утверждение о существующих релизах. Community profile docs URL → `/tree/master/docs`. `.gitignore` — 2 строки (`__pycache__/`, `*_run.txt`). Issues #60, #62.

## 3.7. Индекс Issues, созданных сессией 3 (0 → 10 issues)

| Issue | Код | Приоритет | Суть |
|---|---|---|---|
| #57 | CD-01 | P0 | RELEASE-гейт в тупике (state_reconstruction_v01) |
| #58 | CD-02 | P0 | CLI exit 0 при FAILED/BLOCKED/STUCK |
| #59 | SEC-P1 | P0 | Включить Dependabot alerts / secret / code scanning |
| #60 | DOC-D1..D8 | P1 | Community files + README-факты + docs URL |
| #61 | CI-W1..W3 | P1 | CI hardening (timeouts/concurrency/триггеры/права) |
| #62 | D-6 | P1 | Releases/tags + бинарная политика (LFS) |
| #63 | CD-04/05 | P1 | max_attempts + недостижимый FAILED |
| #64 | CD-06/07/08 | P1 | README≠код, NaN-домен, fsync |
| #65 | CD-09…18 | P2 | Сводный LOW-реестр |
| #66 | R-07/CD-03 | P1 | fail-open exit code сканера |

## 3.8. Наведение порядка — сводный план (детализация в D1–D4 и issues)

**P0:** слить PR #55 + PR #53 (после независимого ревью); CD-01/CD-02/CD-03 exit-семантика и RELEASE-гейт; включить Dependabot alerts (+ secret/code scanning, push protection — оценить).
**P1:** community files (CONTRIBUTING/COC/SUPPORT/issue forms/PR template; один CODEOWNERS; About docs URL → main; topics); README-переписывание по фактической структуре; CI hardening (timeouts/concurrency/persist-credentials/триггер-scope/append-only снапшоты/лёгкий ci.yml); releases (политика, backfill-тег v0.5.0, Release из CHANGELOG, CITATION.cff синхронизация).
**P2:** CD-04…CD-18 волнами; .gitignore расширить; REPO.txt — генератор + staleness-тест или docs/history; медиа-политика >5 МБ → Git LFS; docs index + статусы документов (CURRENT/HISTORICAL/SUPERSEDED); Dependabot pip ecosystem.
Без ослабления ruleset, без обхода ревью, без массовых перемещений без плана отката.

## 3.9. Что сессия НЕ делала

Merge, изменения main/ruleset/настроек/workflows, редактирование кода/README (исправления — через issues), чтение секретов, полный разбор всех 1274+ записей дерева и всех открытых PR по diff, тесты на иных стеках.

## 3.10. Источники

GitHub Docs (community standards checklist; best practices for repositories; Actions security hardening; workflow syntax; required status checks; rulesets; Dependabot/security APIs). Локальное evidence: `docs/assurance/test-runs/2026-12-24/`. Живые зонды GitHub API 2026-12-24 (security, ruleset, PR #53/#55, tree/commits/issues снапшоты). Статический ревью с цитатами кода — разделы 3.4 и Issues #57–#66.


---

## 3.11. Session 4 — проверка публикации консолидированного аудита (2026-12-24)

**Канонический документ:** этот файл, `docs/REPOSITORY_AUDIT_2026-12-24.md`. Новые отдельные отчёты не создавались.

### Точный снимок PR #56

- PR: https://github.com/genesis-engine-project/genesis/pull/56
- Branch: `audit/consolidated-audit-2026-12-24`
- Проверенный HEAD: `6f4bfd989e233230a135f7e398848e579c1259f65bf0f17c62c0ef490c58da3d`
- Изменённые файлы PR: `README.md`, этот консолидированный аудит и три файла test-run evidence (README, MODULE_STATUS.tsv, SHA256SUMS.txt).
- PR открыт, не слит; `main` не изменён.
- GitHub metadata на момент проверки: PR #56 `mergeable=true`, но это само по себе не доказывает прохождение required checks или наличие review.

### CI exact-head — что доказано и чего нет

Запрос workflow runs для точного HEAD и события `pull_request` вернул один запуск: workflow «А ПОЧЕМУ? — agent PR gate», run `51540840363`, conclusion `success`. Отдельных запусков/результатов required contexts `selftest` и `integrity-contracts` в этом запросе не получено; combined status endpoint вернул пустой список статусов.

**Вердикт CI PR #56: PARTIAL / NOT ESTABLISHED, не CI-green.** Успех одного workflow не заменяет доказательство всех required checks. Не использовать результаты другого SHA и не считать отсутствие статуса PASS. Перед merge требуется получить на этом exact HEAD все применимые обязательные контексты (`agent-pr-gate`, `selftest`, `integrity-contracts`) в успешном состоянии и проверить обязательный review/merge gate.

### Навигация и единый источник

В PR #56 изменён README для ссылки на консолидированный аудит; при этом его историческая часть GENESIS v0.5 остаётся в README. Это осознанно не исправлялось в рамках документационного PR: полная перестройка публичной точки входа должна быть отдельным ограниченным изменением с сохранением исторических ссылок и проверкой зависимостей. Канонический статус аудита — только этот документ; не плодить конкурирующие `AUDIT.md`, `AUDIT_REPORT_*.md` или отчёты в иных форматах.

### Следующее действие

1. Довести exact-head CI PR #56 до доказанного результата по всем required contexts.
2. Провести независимое review документа и test evidence.
3. После этого — merge только штатным GitHub процессом; до слияния не объявлять содержание состоянием `main`.
4. Продолжить кодовые P0/P1 исправления отдельными PR, связывая каждое с Issues и exact-SHA evidence.

**Ограничение сессии:** этот проход актуализировал только доказательства состояния PR #56; он не менял `main`, ruleset, production-код, workflows или настройки безопасности.

---

# Актуализация аудита — повторная проверка GitHub, CI и качества доказательств

Дата снимка: 2026-12-24. Проверка выполнена по GitHub API и содержимому `main`, PR #55/#56, ruleset и Actions check-runs. Это новая запись; прежние исторические снимки не переписываются.

## A. Фактическое состояние репозитория

| Показатель | Значение на момент снимка |
|---|---:|
| Default branch | `main` |
| Main HEAD | `01f727f93fc213a236ced1cfb8eb91721060811e34f25205b59ed6d5ef07673e` |
| Полное Git tree | 1 276 entries, `truncated=false` |
| Открытые Issues | 34 |
| Открытые PR | 29 (первый API page: `per_page=100`) |
| PR #56 | OPEN, not merged |
| PR #55 | OPEN, not merged |
| PR #53 | OPEN, not merged |

PR #56 HEAD на момент повторного запроса: `6f4bfd989e233230a135f7e398848e579c1259f65bf0f17c62c0ef490c58da3d`; base SHA: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`. В PR #56 — 5 файлов, 6 213 additions, 1 deletion. Изменённые файлы: README, единый аудит, README доказательств тестового прогона, MODULE_STATUS.tsv, SHA256SUMS.txt. Следовательно, PR #56 не ограничивается только двумя файлами: три дополнительных файла — машиночитаемые доказательства, а не самостоятельные отчёты.

## B. Критический дефект CI / branch ruleset — подтверждён точным SHA

Активный ruleset `main-stream0-gate` (ID 30273547) применён к `refs/heads/main`, enforcement ACTIVE, bypass actors отсутствуют, current user bypass = never. Required checks (strict) перечислены буквально:

- `agent-pr-gate`
- `selftest`
- `integrity-contracts`

На точном HEAD PR #56 `6f4bfd9…` GitHub Checks API вернул ровно три check-runs:

| Check | Conclusion | Результат |
|---|---|---|
| `agent-pr-gate` | `skipped` | Не выполнен |
| `selftest` | `success` | PASS |
| `genesis` | `success` | PASS, но не заменяет required `integrity-contracts` |

`integrity-contracts` отсутствует в check-runs этого HEAD. Combined commit status — `pending`. Значит, PR #56 не имеет доказанного полного набора обязательных проверок и не должен называться CI-green.

Причина `agent-pr-gate` подтверждается самим workflow `.github/workflows/apo-chemu-agent-pr-gate.yml`: job имеет условие запуска только для PR из веток `agent/*` или `review/*`. При этом ruleset требует этот job для каждого PR в main. Для обычной ветки `audit/*` job закономерно SKIPPED, но required-check правило всё равно ожидает его. Это системная несогласованность между областью действия workflow и областью действия ruleset, а не случайный flaky-run.

Workflow `.github/workflows/integrity-contracts.yml` в main уже содержит path-free `pull_request: branches: [main]`, однако на указанном HEAD PR #56 соответствующий check-run отсутствует. PR #55 заявляет исправление required integrity context для каждого PR, но он OPEN и не MERGED; это ещё не исправление main. Не считать содержимое PR #55 активным в main до merge и последующей проверки нового HEAD.

**Рекомендация:** выбрать и реализовать одну согласованную модель, не ослабляя защиты:
1. required-check job с постоянным именем, который создаётся на каждом PR и всегда выполняет минимальный безопасный gate; специализированная agent/review-проверка может быть отдельным условным job, не являющимся универсальным required check; или
2. разнести required checks по классам PR через архитектуру workflow, если GitHub ruleset/branch policy действительно позволяет это без дыр в защите.
После изменения проверить обычный docs PR, code PR, agent PR, review PR и PR с изменением integrity-файлов. Для каждого — exact SHA, все required checks present + completed + success. SKIPPED/absent не приравнивать к PASS.

## C. Новый существенный дефект качества тестового evidence

PR #56 добавляет `docs/assurance/test-runs/2026-12-24/README.md` с заявлением VALID и следующими числами:

- 141/141 модуль запускался;
- 2 029 тестов;
- 2 027 PASSED;
- 1 SKIPPED;
- 0 FAILED;
- 1 ERROR;
- 140/141 модулей завершились с кодом 0.

Единственный ERROR описан как отсутствие внешнего пакета COMMONS (`taskgraph`) в live-smoke тесте. Это может быть environmental dependency, а не дефект GENESIS, но статус нельзя сокращать до «все тесты зелёные» или «2029 тестов PASS». Верная формулировка: **2027 PASS, 1 SKIP, 1 ERROR (environmental dependency unresolved), 0 assertion failures; 140/141 modules exit 0**. Для release/acceptance gate ERROR должен оставаться UNKNOWN/BLOCKED, пока зависимость не установлена из закреплённого источника и тест не повторён, либо пока тест явно не классифицирован как optional non-gating smoke с отдельным статусом.

Также evidence описывает изолированный запуск модулей, но сырые логи исполнения сохранены вне репозитория. Для воспроизводимости усилить evidence: команда/версия runner, environment lock, commit SHA, дата, exit code каждого модуля, stdout/stderr digest, полный summary машинно-читаемым форматом, и повторная проверка checksum. Текущий `SHA256SUMS.txt` содержит хэши README и TSV, но не является подписью происхождения сам по себе.

## D. Новые замечания по порядку репозитория и README

Проверка root tree на main показывает одновременно:
- `AUDIT.md`
- `AUDIT_REPORT_2026-12-24.md`
- `docs/REPOSITORY_AUDIT_2026-12-24.md` (в консолидированной ветке PR #56)

Это конкурирующие кандидаты на главный отчёт. На main README также содержит несколько несогласованных входов: ссылка на `AUDIT_REPORT_2026-12-24.md` и ниже ссылка на `AUDIT.md`, причём вторая прямо называет его «единым консолидированным аудитом». PR #56 добавляет корректную ссылку на `docs/REPOSITORY_AUDIT_2026-12-24.md`, но его patch не удаляет прежние конфликтующие абзацы. Следовательно, консолидация содержимого ещё не равна консолидации навигации.

**Рекомендация для README:** оставить ровно один короткий раздел «Repository audit» со ссылкой на `docs/REPOSITORY_AUDIT_2026-12-24.md`; удалить/переписать противоречащие ссылки на `AUDIT.md` и `AUDIT_REPORT_2026-12-24.md` после проверки их уникального исторического материала и переноса его в канонический документ. До завершения сравнения не удалять файлы. Старые документы после миграции либо архивировать как явно `HISTORICAL / SUPERSEDED` с заметкой и ссылкой на канон, либо удалить отдельным reviewed PR после доказательства, что материал сохранён.

README passport в PR #56 обновлён с 343/29/188/2026-12-16/1 на 1191/86/2168/2026-12-23/0. Это улучшение, но числа отличаются от текущего API tree (1 276 entries) и от времени последнего GitHub repo update. До публикации паспорта определить воспроизводимую методику: считать tracked blobs vs directories, исключать/включать submodules, LFS pointers, generated files; коммиты считать через API pagination/GraphQL и указывать SHA/date. Не выдавать число tree entries за число файлов.

## E. Security и GitHub repository settings — статус проверки

Ruleset endpoint доступен и проверен. Branch-protection endpoint вернул HTTP 403 `Resource not accessible by integration`; поэтому отдельные параметры classic branch protection (required reviews, stale dismissal, conversation resolution) в этом цикле UNKNOWN, а не отсутствуют. Community profile и security alert endpoints не были доступны через используемый интерфейс API в этом цикле; прежние статусы security не переутверждать без нового успешного зонда. Следующий аудит должен проверить GitHub Security settings через интерфейс/поддерживаемый API с отдельным evidence для Dependabot alerts, secret scanning, push protection, code scanning, private vulnerability reporting и dependency graph.

## F. Обновлённые проценты и вывод

Не пересчитывать исторические 66,7% (10/15), 62,5% (20/32), 81,1% и другие оценки без повторного выполнения их точных критериев на одном и том же SHA. Текущая проверка подтверждает:
- 1 276 Git tree entries — инвентаризационный показатель, не процент готовности;
- 2 027 PASS / 1 SKIP / 1 ERROR — тестовая выборка по 141 модулю на baseline SHA, не production acceptance;
- PR #56: 2 из 3 check-runs завершились success, 1 skipped; required `integrity-contracts` отсутствует, поэтому набор required checks неполон;
- Production readiness: UNKNOWN; проектный production freeze/authorization следует читать по действующему manifest, а не выводить из unit tests.

**Новый приоритет P0:** исправить несовместимость required-check names/условий запуска; затем устранить противоречивые README audit links и доказательно нормализовать единую точку входа. Не менять main и ruleset напрямую в обход PR/review.

## G. Практики и функции, которые следует добавить в roadmap

1. **Required-check contract test:** тест автоматически сравнивает contexts ruleset с job names и доказывает, что каждый required context создаётся на каждом классе PR.
2. **PR scenario matrix:** docs-only, code, agent, review, workflow/config, integrity-source PR; проверка trigger/path coverage и mergeability.
3. **Evidence status schema:** PASS/SKIP/ERROR/FAIL/UNKNOWN/BLOCKED; ERROR не растворяется в нуле assertion failures.
4. **Reproducible test capsule:** pinned runtime, dependencies, ffmpeg, command, commit, logs digests, environment manifest.
5. **README link integrity test:** единственный канонический audit URL, отсутствие ссылок на superseded отчёты без исторической маркировки.
6. **Repository census generator:** детерминированный подсчёт tree blobs/directories и коммитов с SHA, временем и исключениями.
7. **Security posture snapshot:** машинно-читаемый, датированный snapshot состояния функций GitHub Security с UNKNOWN при недоступности.
8. **Workflow hardening review:** least-privilege permissions, pinned actions, timeouts, concurrency, artifact retention, fork/PR trust boundary, untrusted input handling.

Все предложения — ориентиры для собственной архитектуры GENESIS, а не обязательное копирование внешних стандартов.

---


## 3.12. Correction and live delta — consolidation topology + latest PR head (2026-12-24)

### Correction to §3.11 canonical-source wording

The statement in §3.11 that this detailed document is the only canonical audit file is superseded. PR **#69** was merged into `main` at 2026-12-24 08:22 UTC. The repository now has a two-level, non-duplicating structure:

- **Summary / first entry point:** root `AUDIT.md` on `main`, merged by PR #69. It is the canonical consolidated summary and points to this detailed register.
- **Detailed evidence register:** `docs/REPOSITORY_AUDIT_2026-12-24.md`, currently maintained on PR #56 branch. It contains detailed GH/R findings, code-level defect records, evidence and session history. It is not yet part of `main` while PR #56 remains open.

This is not two competing summaries: root `AUDIT.md` governs the overview and this file governs detailed findings. This correction follows root `AUDIT.md` §8 and its append-only rule §10.

### Latest exact-head snapshot — PR #56

- Current PR head at this check: `8f9d0a2b3fd784108d2c48837a561fafa3e3d6cf1000cce9cbc550fb29bf3895`.
- PR #56 remains OPEN and unmerged; GitHub metadata reports `mergeable=true` (not equivalent to required-check completion).
- For this exact SHA, two pull_request workflow runs were observed: `А ПОЧЕМУ? — agent PR gate` run `51545935677` and `GENESIS integrity contracts` run `51545935840`; both were `in_progress` at query time.
- Combined-status endpoint returned no status entries. No PASS is inferred from in-progress or absent statuses.

**Current verdict:** exact-head CI is RUNNING / NOT YET ESTABLISHED. Re-query this same SHA after completion; if the branch head changes, discard these results and inspect the new exact SHA. Do not merge based on the earlier 6f4bfd9/6d5390d snapshots.

### Mainline integration status

PR #69 (root `AUDIT.md` summary + README navigation link) is MERGED. PR #56 (detailed register) remains OPEN. This session did not modify `main`, rulesets, production code or workflows.


## 3.13. Exact-head refresh after this audit update (2026-12-24)

Предыдущий §3.12 фиксировал снимок SHA `8f9d0a2b...`. После записи §3.12 ветка продвинулась; актуальный HEAD PR #56 теперь `606ca13a6904db0cc018b265611ffccdc4a38ab752c2ee17a48a9240406a9487`.

На этом exact SHA обнаружены:
- `А ПОЧЕМУ? — agent PR gate`, run `51546033752` — IN_PROGRESS;
- `GENESIS integrity contracts`, run `51546033784` — QUEUED;
- combined status endpoint — пустой список.

**Вердикт на SHA 606ca13: RUNNING / NOT ESTABLISHED.** Ни один из этих статусов не является PASS. После завершения требуется повторная проверка exact SHA; при любом новом коммите проверка начинается заново. PR #56 остаётся открытым, не слитым; PR #69 уже merged в main.

---

## 3.14. Новая сверка main, PR #67 и завершившихся CI-проверок PR #56 (2026-12-24)

Эта запись имеет приоритет над более ранними снимками, в которых PR #67 ещё считался открытым, а проверки PR #56 — выполняющимися. Исторические записи сохранены; ниже — исправление по повторному чтению GitHub API.

### 3.14.1. Main и интеграция PR #67

- Default branch: `main`.
- HEAD main при сверке: `01f727f93fc213a236ced1cfb8eb91721060811e34f25205b59ed6d5ef07673e`, commit date `2026-12-24T08:22:05Z`.
- PR **#67** «audit: verified repository assessment 2026-12-24 + 3 critical fixes» — **MERGED**.
- Merge внесены шесть файлов:
  1. `.github/workflows/integrity-contracts.yml`;
  2. `AUDIT_REPORT_2026-12-24.md`;
  3. `README.md`;
  4. `planner_v06.py`;
  5. `run_operator_genesis.py`;
  6. `test_integrity_law_document.py`.

Подтверждённые изменения кода:
- Добавлен импорт `Any` в `planner_v06.py` — устранён NameError при использовании аннотации.
- Удалён повторный ключ `initial_artifacts` из словаря плана — устранена неоднозначность/перезапись значения.
- `run_operator_genesis.py` теперь читает JSON через контекстный менеджер `with open(...)` — дескриптор закрывается детерминированно.
- Workflow `integrity-contracts.yml` лишился workflow-level `pull_request.paths`; теперь PR-trigger действует для `main` без path-фильтра. Push-фильтр сохранён. Это устраняет отсутствие обязательного контекста на PR, меняющих файлы вне старого allowlist.
- Структурный тест обновлён: допускает либо полный allowlist, либо path-free PR trigger, ограниченный `branches: [main]`.

Эти три исправления кода считать **слитыми в main**, но не объявлять автоматически доказанными все соседние дефекты из реестра. Для каждого закрытия нужны тест/репро на текущем main SHA. PR #67 также добавил `AUDIT_REPORT_2026-12-24.md`; это исторически появившийся подробный исходный аудит. Он не должен конкурировать с живым реестром: уникальные выводы сохраняются, а навигация должна указывать на единую актуальную точку входа.

### 3.14.2. PR #56: CI на фактическом HEAD завершился

Повторно полученная метаинформация PR #56:
- state: OPEN; merged: false; draft: false; mergeable: true;
- branch: `audit/consolidated-audit-2026-12-24`;
- exact HEAD: `465760d8b4dc6199e5bf1b086a5be75b539a551bf4a41adf0ff0b9beea8bf7bd`;
- 16 commits, 5 changed files, 6 391 additions, 1 deletion.

Check Runs API для **этого exact HEAD** вернул:

| Check | Status | Conclusion | Интерпретация |
|---|---|---|---|
| `genesis` | completed | success | PASS |
| `agent-pr-gate` | completed | skipped | SKIPPED; не называть выполненным тестом |
| `integrity-contracts` | completed | success | PASS |
| `selftest` | completed | success | PASS |

Важное уточнение: прежние записи 3.12–3.13 со статусами IN_PROGRESS/QUEUED относятся к старым SHA и больше не описывают текущий HEAD. На текущем HEAD все четыре check-runs завершены; три success, один skipped. По правилам GitHub skipped job может считаться успешным при оценке required check, однако он не доказывает выполнение содержимого agent gate. Поэтому:
- CI-контексты `integrity-contracts`, `selftest` и `genesis` на данном SHA имеют PASS;
- `agent-pr-gate` остаётся SKIPPED из-за веточной логики workflow;
- PR #56 mergeable=true, но это не заменяет review, проверку diff и соблюдение branch ruleset;
- не заявлять «все четыре проверки выполнены».

### 3.14.3. PR #55 и PR #68/#69 — состояние и устранение дублирования

- PR #55 («ci: emit required integrity check on every pull request») остаётся OPEN, не merged; mergeable=false на момент сверки. Его изменение больше нельзя описывать как единственное активное исправление: аналогичный path-free PR trigger уже попал в main через PR #67. PR #55 теперь следует рассматривать как потенциально дублирующий/устаревший кандидат; перед закрытием проверить, не содержит ли он уникальных исправлений, и оставить ссылку на интегрированный PR #67.
- PR #68 закрыт, не merged.
- PR #69 закрыт, merged. Он добавил root `AUDIT.md` и README-навигацию.
- Main `AUDIT.md` — краткая точка входа/сводка; данный файл — подробный реестр доказательств, дефектов и истории. Это допустимая двухуровневая навигация, но не два самостоятельных конкурирующих аудита. Root README и AUDIT.md должны ссылаться на этот подробный реестр как на единственный актуальный источник деталей.
- PR #56 остаётся OPEN и не merged; следовательно, подробный реестр, его 6 391 additions и evidence-каталог ещё не являются частью main.

### 3.14.4. Актуальные проценты: что можно и нельзя утверждать

Не пересчитывать интегральную готовность GENESIS из количества строк, PR или тестов. На текущем снимке можно сообщать только независимые измерения:

1. **Архитектурная/подсистемная оценка ~62,5%** — экспертная взвешенная оценка 13 подсистем из исходного аудита PR #67. Это не acceptance score и не объективный процент завершённого фильма.
2. **Production gates: 20/32 = 62,5%** — отдельный чек-лист. Он не эквивалентен оценке 13 подсистем.
3. **Repository hygiene: 10/15 = 66,7%** — только ранее определённый список из 15 пунктов; после PR #67 требуется повторно пройти каждый пункт на main.
4. **Тестовая выборка 2 027 PASS / 1 SKIP / 1 ERROR из 2 029** — статус evidence, описанный в `docs/assurance/test-runs/2026-12-24/` в ветке PR #56. ERROR по COMMONS/`taskgraph` не становится PASS; требуется воспроизвести на закреплённой среде или классифицировать как отдельный non-gating smoke.
5. **Production film acceptance: UNKNOWN / NOT ACCEPTED** до получения финального видео- и аудиомастера, ffprobe/длительности, аудио QC, непрерывности персонажей и независимого Witness по конкретному хэшу мастера.

Проценты не усреднять. Неизвестные/недоступные параметры GitHub Security, protection и внешних зависимостей оставлять UNKNOWN, а не считать выполненными или отсутствующими без подтверждения.

### 3.14.5. Следующие действия, скорректированные по новым фактам

**P0**
- На main проверить, что path-free `integrity-contracts` создаёт required context на обычном docs PR, code PR, agent PR и workflow PR.
- Проверить exact-SHA check-runs после каждого изменения; не считать SKIPPED выполнением gate.
- Разобрать веточное условие `agent-pr-gate`: либо сделать универсальный обязательный aggregator, который всегда создаётся и явно выдаёт PASS/NOT_APPLICABLE/BLOCKED, либо документировать и тестировать модель, при которой skipped-job засчитывается GitHub, но не выдаётся за исполнение agent checks.
- Пересмотреть PR #55 как дублирующий после интеграции исправления в #67; не сливать его вслепую.

**P1**
- Провести повторный пунктовый GitHub Community Profile audit на main после PR #67: CONTRIBUTING, CODE_OF_CONDUCT, SUPPORT, issue forms/templates, PR template, topics, SECURITY policy, CODEOWNERS. Наличие файла проверять отдельно от качества и применимости.
- Проверить README passport: метод подсчёта tracked files/directories, submodules, LFS, commit count и дату/SHA. Не смешивать tree entries с количеством файлов.
- Свести root `AUDIT.md`, `AUDIT_REPORT_2026-12-24.md`, `AUDIT.md` и данный подробный реестр к ясной схеме: одна summary-точка входа и один детальный регистр; исторические артефакты маркировать superseded, уникальные findings не удалять.
- Перепроверить CD-01…CD-18 и связанные NOV/GH/DOC/SEC записи по текущему main, изменяя статус только при наличии exact-SHA теста и доказательства.

**P2**
- Выполнить один настоящий end-to-end запуск Intent → Runtime → Media Workers → Independent QA → Final Artifact.
- Отделить synthetic/sandbox media от production acceptance.
- Сформировать manifest, содержащий source SHA, intent, DAG, версии runtime/workers, artifact hashes, QA evidence и независимый verdict.

**Правило актуализации:** новые данные всегда добавлять с датой, источником, exact SHA, командой/endpoint и выводом; прежние snapshots не стирать. При конфликте snapshots явно указывать, какой из них новее и почему.

---

## Актуализация №4 — сверка текущего PR #56, README и правил GitHub

Дата/время снимка: 2026-12-24, после обновления PR #56. Это отдельная запись; предыдущие снимки не переписываются.

### 1. Точный статус PR #56 и CI

GitHub API вернул для PR #56:

- state: OPEN; merged: false; draft: false; mergeable: true;
- branch: `audit/consolidated-audit-2026-12-24`;
- exact HEAD: `c51f5d3d81c208e4653616a798bdffa8c17cf72e6ea005e7d90818721924f2e2`;
- base: `main` @ `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`;
- 17 commits; 5 changed files; 6 483 additions; 1 deletion.

Check Runs API на exact HEAD:

| Check | Status | Conclusion | Вывод |
|---|---|---|---|
| `agent-pr-gate` | completed | skipped | SKIPPED, содержимое agent gate не выполнялось |
| `selftest` | completed | success | PASS |
| `integrity-contracts` | completed | success | PASS |
| `genesis` | completed | success | PASS |

Три check-run завершились success, один — skipped. Не писать «четыре проверки выполнены». Ruleset `main-stream0-gate` всё ещё требует `agent-pr-gate`, `selftest`, `integrity-contracts` со strict policy. PR API сообщает `mergeable=true`, но это не означает, что agent-specific проверки реально выполнились и не заменяет проверку review/branch policy. GitHub может трактовать skipped job как удовлетворённый required status check, однако для аудиторского доказательства исполнения это остаётся SKIPPED. Требуется отдельный универсальный aggregator либо явная матрица применимости.

### 2. Существенная ошибка навигации подтверждена повторно на main

Текущее содержимое `README.md` на main содержит **две** ссылки, каждая из которых объявляет свой документ «единым/каноническим аудитом»:

1. `AUDIT_REPORT_2026-12-24.md` — «канонический срез состояния репозитория»;
2. `AUDIT.md` — «ЕДИНЫЙ КОНСОЛИДИРОВАННЫЙ АУДИТ… точка входа для всех агентов и сессий».

При этом в PR #56 в README добавлена третья ссылка на `docs/REPOSITORY_AUDIT_2026-12-24.md`. Поэтому формулировка PR description «README.md — только навигационная ссылка; отдельного второго отчёта и сводного процента в README нет» пока **не соответствует фактическому README на main**: в README остаются прежние две конфликтующие декларации, а PR добавляет третью.

Также на main:
- `AUDIT.md`: 263 строки, заявляет себя единственной точкой входа;
- `AUDIT_REPORT_2026-12-24.md`: 323 строки, также заявляет себя каноническим срезом;
- подробный `docs/REPOSITORY_AUDIT_2026-12-24.md` находится в ветке PR #56 и пока не является частью main.

**Дефект GH-DOC-NAV-01 (HIGH): три конкурирующие точки входа.** Это не просто эстетика: агент/контрибьютор может прочитать разные baseline, проценты и статус production freeze.

**Исправление:** в одном reviewed PR определить окончательную схему:
- `README.md`: ровно один короткий раздел Repository audit, одна ссылка на `AUDIT.md`;
- `AUDIT.md`: короткая сводка + ссылка на единственный подробный живой реестр `docs/REPOSITORY_AUDIT_2026-12-24.md`;
- `AUDIT_REPORT_2026-12-24.md`: после сравнения уникального содержания либо перенести его в подробный реестр и заменить файл явной исторической пометкой `SUPERSEDED`, либо удалить отдельным reviewed change, если сохранение истории обеспечено Git;
- удалить противоречивые утверждения «единственный канонический» из всех исторических файлов, кроме выбранной точки входа.
До сравнения содержимого ничего не удалять. Не оставлять в README три ссылки.

### 3. Исправление ошибки в методике подсчёта PR

Предыдущие снимки содержали разные числа additions/строк (6 391, 6 213 и 6 483) для разных моментов обновления PR. Для текущего снимка authoritative metadata PR API: **6 483 additions / 1 deletion / 5 files / 17 commits**. Число строк самого документа (сейчас 6 289 в полученной версии файла) не равно additions PR: PR включает другие файлы. В будущих таблицах обязательно указывать тип измерения, точный HEAD SHA и время запроса.

### 4. Проценты и статус

Не обновлять исторические 62,5% по подсистемам, 20/32 production gates и 10/15 repository checklist без повторного запуска соответствующих рубрик на актуальном baseline. Текущие подтверждённые показатели этого снимка:
- PR #56: 3 check-runs success, 1 skipped;
- required checks из ruleset: 3; все три имени присутствуют в check-runs, но agent gate skipped;
- production film acceptance: UNKNOWN / NOT ACCEPTED;
- навигационная консолидация на main: 0/1 завершена — противоречивые ссылки по-прежнему присутствуют.

### 5. Сверка с действующими рекомендациями GitHub

Актуальная документация GitHub подтверждает следующие практические ориентиры:
- README должен помогать понять и находить проект; README, LICENSE, CONTRIBUTING, CITATION и Code of Conduct формируют базовый контекст проекта;
- для публичного репозитория GitHub рекомендует включать Dependabot alerts, secret scanning, push protection и code scanning; SECURITY.md и private vulnerability reporting повышают готовность к ответственному раскрытию;
- Issue Forms и PR templates должны находиться на default branch, иначе они не будут доступны пользователям при создании issue/PR;
- rulesets и protected branches позволяют централизованно требовать проверки, review и другие условия слияния.

Источники:
- GitHub Docs — Best practices for repositories: https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories
- GitHub Docs — About issue and pull request templates: https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates
- GitHub Docs — Managing and standardizing pull requests: https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- GitHub Docs — Available rules for rulesets: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets

Это рекомендации платформы и устойчивые инженерные ориентиры, а не конституция GENESIS и не основание бездумно перестраивать архитектуру.

### 6. Следующие действия — скорректированный порядок

**P0**
1. Сохранить текущие три успешных результата CI и SKIPPED как раздельные состояния.
2. Исправить контракт `agent-pr-gate`: universal required aggregator с явным `APPLICABLE/PASS`, `NOT_APPLICABLE` и `BLOCKED`, либо отдельные gates без ложного обещания, что agent gate выполняется на каждом PR.
3. Проверить четыре класса PR (docs, code, agent/review, workflow/integrity) на exact SHA и проверить required contexts.

**P1**
4. Свести README → AUDIT.md → подробный реестр к одной однозначной навигации.
5. Сравнить все уникальные findings трёх документов, сохранить историю и устранить конфликтующие заявления.
6. Повторно выполнить GitHub Community Profile и Security posture audit с точным статусом каждого элемента: PRESENT/ABSENT/UNKNOWN/NOT_APPLICABLE.

**P2**
7. Вернуться к runtime и реальному end-to-end video acceptance: final master, audio, duration, continuity, manifest, независимый witness. Документационная консолидация не является производственным результатом.

---
