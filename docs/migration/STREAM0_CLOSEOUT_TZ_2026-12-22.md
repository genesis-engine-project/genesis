# STREAM-0 CLOSEOUT TZ — горящий первый поток

**Дата:** 2026-12-22  
**Target only:** `genesis-engine-project/genesis`  
**Цель потока:** закрыть открытый контур `merge #7 → CI → protection → ratification → release-policy` так, чтобы не осталось двусмысленных «висяков».  
**Не цель потока:** bulk-миграция всех 92 donor-репо; изменение `rtynbirf/*`; объявление production-успеха без evidence.

---

## 0. Непереговорные правила

1. **Integrity / Identity / Continuity** оцениваются раздельно (LAW-INTEGRITY-1.0.0). Один PASS не маскирует провал другого.
2. **Fail-closed:** нет evidence / нет check / нет authority → BLOCKED/UNKNOWN, не «почти ок».
3. **SOURCE_BASELINE** не переписывается молча; drift — только append-only note.
4. **`rtynbirf/*` read-only** до отдельного явного решения.
5. Merge governance **≠** production release authorization.
6. Human review обязателен на merge #7 и на ratification; агент не подменяет ратификацию.

---

## 1. Критический путь (порядок жёсткий)

```
S0. Diagnose and unlock CI
 → S1. Exact-head green evidence on wave-1
 → S2. Human review package for PR #7
 → S3. Merge PR #7 → main
 → S4. Post-merge verification on main
 → S5. Protection / required checks (или documented BLOCKED)
 → S6. Ratification decision record
 → S7. Release policy lock (pause remains until explicit unpause)
 → S8. Open-questions register = empty or explicitly DEFERRED with owner/date
```

Нарушать порядок нельзя: merge без CI-evidence или ratification «задним числом» запрещены.

---

## 2. Work packages (первый поток)

### S0 — CI failure diagnosis and unlock (owner: engineering + account admin if billing evidence confirms)

| ID | Задача | Done when | Evidence |
|----|--------|-----------|----------|
| S0.1 | Установить точную причину, по которой GitHub Actions jobs завершаются до первого шага; исправить billing только если это подтверждено | причина подтверждена артефактом/annotation; после исправления exact-head job доходит до шагов | screenshot Billing + successful workflow run URL |
| S0.2 | Re-run failed checks на head PR #7 | все required jobs `completed` (success или явно skipped по правилу) | Actions run links на exact SHA |
| S0.3 | Зафиксировать SHA head, на котором получен green | `PR7_GREEN_SHA=<40hex>` в closeout note | commit SHA + run IDs |

**Статус причины на 2026-12-23: BLOCKED_EXTERNAL — BILLING/SPENDING LIMIT.** Существующий операторский комментарий PR #7 (`issuecomment-7970724292`) приводит точное сообщение GitHub: `The job was not started because recent account payments have failed or your spending limit needs to be increased.` Exact-head run `51192194647` завершился `failure`; job-steps endpoint вернул пустой список, а скачивание job log — `BlobNotFound`, что согласуется с отказом запуска до выполнения шагов. Это внешний блокер Actions, а не свидетельство провала тестовых assertions. Операторский комментарий также сообщает о локальном прогоне 367+ тестов на wave-1 tip и 371 на более ранней ветке PR #16; без сохранённого exact-head transcript эти числа не закрывают S1.1.

### S1 — Exact-head verification (инженерный)

| ID | Задача | Done when | Evidence |
|----|--------|-----------|----------|
| S1.1 | На green SHA: full unittest discover | exit 0 | log artifact / local + CI |
| S1.2 | Integrity contracts subset | exit 0 | CI job integrity-contracts |
| S1.3 | Review package digests PASS | `validate_review_package` → PASS | test_review_package_manifest |
| S1.4 | Source baseline validator PASS (structural) | 92 unique heads | test_source_baseline_validator |
| S1.5 | Запрет silent digest drift | при FAIL — PR fix digests, не «игнор» | PR links |

### S2 — Human review package для PR #7

| ID | Задача | Done when | Evidence |
|----|--------|-----------|----------|
| S2.1 | Review checklist заполнен (см. `PR7_MERGE_CHECKLIST.md`) | все boxes explicit YES/NO | checked file or PR review comment |
| S2.2 | Constitution language: operational baseline ≠ ratified | reviewer confirms | review comment |
| S2.3 | Non-claims issue #7 body still accurate | reviewer confirms | review comment |
| S2.4 | Минимум 1 human review (COMMENT/APPROVE) | GitHub review exists | review ID |
| S2.5 | Нет unresolved CRITICAL findings | register empty or accepted with owner | INTERNAL_REVIEW / PR thread |

### S3 — Merge PR #7 → main

| ID | Задача | Done when | Evidence |
|----|--------|-----------|----------|
| S3.1 | Merge только green exact-head | PR #7 `merged=true` | merge commit SHA |
| S3.2 | Merge method: squash или merge commit — зафиксировать в log | one method recorded | MIGRATION_LOG entry |
| S3.3 | Post-merge: Constitution, Law, Contracts, MCR present on main | paths exist on `main` | `git ls-tree` / API contents |

### S4 — Post-merge verification on main

| ID | Задача | Done when | Evidence |
|----|--------|-----------|----------|
| S4.1 | CI on main SHA green (after billing fix) | required checks success | Actions URLs |
| S4.2 | Unittest on main tip | exit 0 | log |
| S4.3 | Append MIGRATION_LOG entry «governance wave-1 on main» | line present | file path |

### S5 — Protection

| ID | Задача | Done when | Evidence |
|----|--------|-----------|----------|
| S5.1 | Включить branch protection **или** org ruleset на `main` | API/UI shows active | screenshot/API JSON |
| S5.2 | Required checks: минимум `agent-pr-gate` + `selftest` + `integrity-contracts` (или актуальный набор после rename) | list recorded | protection config |
| S5.3 | Если GitHub API/UI возвращает 403 для настройки protection на данном тарифе: статус **BLOCKED_PLATFORM** | записано в open-questions с owner и option (upgrade / public / external gate) | CLOSEOUT note |
| S5.4 | Запрет force-push на main | enabled or BLOCKED_PLATFORM documented | config |

### S6 — Ratification (human decision)

| ID | Задача | Done when | Evidence |
|----|--------|-----------|----------|
| S6.1 | Decision record: Constitution v0.1.0 **RATIFIED** или **NOT RATIFIED** | explicit status in `docs/decisions/` | decision file + digest |
| S6.2 | Decision record: LAW-INTEGRITY-1.0.0 **ADOPTED as criteria version** or not | explicit | decision file |
| S6.3 | Criteria timeline entry (no retroactive rewrite) | version + content digest | ledger/decision |
| S6.4 | Если NOT RATIFIED: list blocking reasons + next date | non-empty | decision file |

### S7 — Release policy lock

| ID | Задача | Done when | Evidence |
|----|--------|-----------|----------|
| S7.1 | Подтвердить: production pause / no-release default | statement on main | RELEASE_POLICY.md or pipeline status |
| S7.2 | Release requires: authority + independent evidence + human sign-off | checklist exists | file |
| S7.3 | Explicit: merge #7 does not authorize release | sentence in log + policy | MIGRATION_LOG + policy |
| S7.4 | Unpause only via recorded decision | procedure written | decision template |

### S8 — Обнуление открытых вопросов потока

| ID | Вопрос | Закрытие |
|----|--------|----------|
| Q1 | Почему CI red? | S0: billing fixed **или** documented BLOCKED_BILLING with owner |
| Q2 | Где Constitution на main? | S3 merge |
| Q3 | Есть ли protection? | S5 enabled **или** BLOCKED_PLATFORM |
| Q4 | Ратифицировано ли? | S6 explicit RATIFIED/NOT |
| Q5 | Можно ли release? | S7 default NO + procedure |
| Q6 | SHA drift? | append-only notes process confirmed |
| Q7 | Что с 92 donors? | **DEFERRED** out of STREAM-0; owner + backlog ID (не «забыли») |

---

## 3. Definition of Done — STREAM-0

STREAM-0 считается **закрытым** только если одновременно:

1. PR #7 merged в `main` **или** formal REJECT with reasons (не «висит»).
2. На merged/rejected SHA есть воспроизводимый evidence CI **или** BLOCKED_BILLING signed by owner.
3. Protection enabled **или** BLOCKED_PLATFORM signed by owner with upgrade path.
4. Ratification decision file exists with RATIFIED or NOT RATIFIED (не молчание).
5. Release policy: default deny recorded; unpause path recorded.
6. Open-questions table: each row CLOSED or DEFERRED(owner, date, backlog ID).

Иначе поток **OPEN**.

---

## 4. Роли

| Роль | Обязанности |
|------|-------------|
| Account admin | S0 billing, S5 upgrade decision |
| Human reviewer | S2, S6 |
| Implementing agent | S1, S3 prep, S4, docs, tests, PR hygiene |
| Release authority | S7 only (not the implementing agent alone) |

---

## 5. Первый исполняемый чеклист (сегодня/сейчас)

- [ ] **S0.1** Billing/spending limit — HUMAN/ADMIN
- [ ] **S0.2** Re-run checks on PR #7 head — after S0.1
- [ ] **S1.** Local + CI evidence pack on exact SHA
- [ ] **S2.** Human review APPROVE/COMMENT on #7
- [ ] **S3.** Merge #7
- [ ] **S4.** Verify main
- [ ] **S5.** Protection or BLOCKED_PLATFORM record
- [ ] **S6.** Ratification decision file
- [ ] **S7.** Release policy lock on main
- [ ] **S8.** Questions register zeroed

---

## 6. Вне SCOPE потока (не смешивать)

- Массовый import/filter-repo всех 92 donor-репо
- Перепись SOURCE_BASELINE под live HEAD
- Снятие production pause без decision
- «Зелёный CI» ценой отключения fail-closed тестов
- Self-approve ratification агентом

---

## 7. Статус на момент записи TZ

| Элемент | Статус |
|---------|--------|
| Wave-1 content | EXISTS (Constitution, Law, contracts, MCR, provenance, integrity registry) |
| PR #7 | OPEN → main (critical merge) |
| Local unittest | UNVERIFIED (reproducible log/artifact not present in this closeout package) |
| GitHub Actions | BLOCKED_EXTERNAL: billing/spending-limit denial explicitly recorded in PR #7 operator comment `issuecomment-7970724292`; blocked jobs did not execute test assertions |
| Branch protection | UNVERIFIED in this evidence package (403 claim requires API/UI evidence) |
| Ratification | NOT DONE |
| Release auth | NOT GRANTED (correct default) |

**Следующий шаг:** account owner restores billing/spending capacity; then rerun all required workflows on the exact current PR #7 SHA. Do not change workflows or weaken checks to bypass the external block.


## 8. Evidence correction — 2026-12-23

This closeout record is deliberately stricter than the initial draft. The exact-head Actions run `51192194647` targets PR #7 head `36b95e7fef57b86642ea6d304f2cb30729aa4390390d046dd72085a1eda4c5f7`. GitHub reports the `integrity-contracts` job as failed, but the job-steps endpoint returns an empty list and the job-log download is unavailable (`BlobNotFound`). Therefore we know that no usable job execution evidence is currently available; we do **not** know from these responses alone that billing caused the failure. The billing explanation in the earlier draft is retained only as an unverified hypothesis until a GitHub annotation or account billing record substantiates it.

Likewise, the earlier statement that local `unittest discover` passed is not accepted as verified without a reproducible command transcript or retained artifact. The branch-protection 403 claim also remains unverified here until its response or screenshot is attached. This is not a downgrade of actual results; it is correction of evidence classification so that unknowns are not reported as facts.

