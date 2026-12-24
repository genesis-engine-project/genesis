# ТЗ / дорожная карта — после P0 аудита 2026-12-24

**Репозиторий:** `genesis-engine-project/genesis`  
**Дата:** 2026-12-24  
**Статус документа:** BINDING operational roadmap (не production release)  
**Связь:** `AUDIT.md` (канон на `main`), STREAM-0 closeout, evidence kernel, PR #97/#101

---

## 0. Цель

Одно намерение → **проверяемый механизм** на выходе.  
Не конвейер PR ради PR. Не снятие production freeze без evidence.

**Целевое состояние (Definition of Done всей карты):**

1. Required checks на `main` всегда **EXECUTED** (не skipped) и fail-closed.
2. HIGH-дефекты аудита §6 закрыты regression-тестами.
3. Один канонический `AUDIT.md`; audit-doc PR не копятся.
4. Retry/durable stack влит **только** после fault-injection PASS.
5. F-15 (src-layout) завершён без поломки CI/импортов **или** явно DEFERRED с owner/date.
6. Production release по-прежнему **DENY**, пока нет scoped ALLOW decision.

---

## 1. Что уже закрыто (не переоткрывать)

| ID | Результат | Evidence |
|----|-----------|----------|
| G-97 | Fail-closed `agent-pr-gate` на каждом PR | PR **#97** merged |
| G-CD07 | `canonical(..., allow_nan=False)` | PR **#101** + `test_canonical_nan_failclosed` |
| G-LLM | Нет KeyError на `ANTHROPIC_API_KEY`; exit ≠ 0 | PR **#101** + `test_llm_anthropic_v01` |
| G-CD02/05 | CLI terminal exit codes (FAILED/BLOCKED/…) | `DistributedCLIExitCodeTests` на main |
| G-STREAM0 | merge #7, protection, operational adoption | main history + `DEC-RAT-20261223-01` |
| G-DOC-NOISE | Массовое закрытие устаревших docs(audit) PR | closed #70–#92, #95–#96, #98, #100 и др. |

---

## 2. Жёсткие правила исполнения

1. **Fail-closed:** нет evidence → BLOCKED, не «почти зелёный».
2. **Production freeze** держится, пока R-stack не пройдёт F-INJECT.
3. **Не ослаблять** ruleset `main-stream0-gate` и branch protection ради merge.
4. **Один** канонический `AUDIT.md` на `main`. Новые аудиты = delta-PR к main, не параллельные «полные переписки».
5. **Merge ≠ release.** `RELEASE_POLICY_v1.0` default DENY.
6. Stacked PR: merge **только снизу вверх** по DAG; запрет force-merge середины стека.
7. Любой agent-PR именуется `agent/<topic>-<date>` и несёт тесты.

---

## 3. Потоки работ (streams)

```
STREAM-A  Gates & hygiene        (короткий, параллельно)
STREAM-B  Audit discipline       (короткий)
STREAM-C  HIGH residual defects  (средний)
STREAM-D  Fault-injection + retry stack  (критический путь к unfreeze)
STREAM-E  F-15 package layout    (эпик, изолированно)
STREAM-F  Release readiness      (только после D+E policy)
```

Порядок **критического пути к возможности снять freeze:**

```
A (gates stable) → D0 design F-INJECT → D1 implement → D2 run drills
  → D3 merge retry stack bottom-up → freeze review → (optional) F later
```

---

## 4. STREAM-A — Gates & GitHub hygiene

| ID | Задача | Done when | Owner |
|----|--------|-----------|-------|
| A1 | Проверить, что `agent-pr-gate` **EXECUTED** на обычном PR (не skipped) | 3 подряд PR с conclusion success/failure, не skipped | agent+admin |
| A2 | Ruleset `main-stream0-gate` + branch protection: contexts `agent-pr-gate`, `selftest`, `integrity-contracts` | API/UI snapshot в `docs/migration/evidence/` | agent |
| A3 | Workflows: `permissions:` минимальные, `persist-credentials: false`, timeout, concurrency | diff merged | agent |
| A4 | Path filters PR/push aligned (GH-23) | #53 merged или supersede | agent |
| A5 | Один CODEOWNERS (`.github/CODEOWNERS`) | нет root/docs дублей | done-ish |

**Выход A:** машинно доказуемые required checks + гигиена Actions.

---

## 5. STREAM-B — Audit discipline

| ID | Задача | Done when |
|----|--------|-----------|
| B1 | Канон: только `AUDIT.md` на `main` | любой новый audit-PR = patch to this file |
| B2 | #94: rebase на main **или** close как superseded | один исход |
| B3 | Запрет новых «session census» PR без unique delta table | зафиксировано в этом ТЗ |
| B4 | Реестр дефектов evidence-linked (`docs/assurance/DEFECT_REGISTRY.json`) | schema + CD/F ids |

**Выход B:** один источник истины по аудиту, ноль doc-pile.

---

## 6. STREAM-C — Остаток HIGH из §6

| ID | Дефект | Задача | Done when |
|----|--------|--------|-----------|
| C1 | CD-03 | Сканеры: любой необработанный сбой → exit ≠ 0 | regression test |
| C2 | CD-02/05 residual | Если есть путь CLI exit 0 при FAILED — закрыть | test forces FAILED + exit 1 |
| C3 | Emission required-checks (НОВ-01) | required check не skip | workflow + test |
| C4 | Прочие HIGH из актуального AUDIT §6 | построчно в DEFECT_REGISTRY | status CLOSED+PR |

**Выход C:** §6 HIGH = CLOSED или DEFERRED(owner, date, backlog).

---

## 7. STREAM-D — Fault-injection и retry/durable stack

**Стек (bottom → top, не переставлять):**

```
#35 fencing → #38 effect ledger → #40 default-deny → #42 continuation
 → #50 DAG bind → #51 process-kill drill → #52 DAG resume
```

Параллельные supervision: #28, #43, #45, #46 — только после общего fencing model.

| ID | Задача | Done when |
|----|--------|-----------|
| D0 | ТЗ fault-injection drills (этот раздел + `docs/assurance/FAULT_INJECTION_PLAN_v1.md`) | файл на main |
| D1 | Drill suite: kill -9 worker, clock skew, double-lease, disk full на journal, replay duplicate intent | unittest/integration exit 0 only on correct fail-closed behaviour |
| D2 | Каждый PR стека: evidence «drill PASS на head SHA» | артефакт/log + SHA |
| D3 | Merge bottom-up только при green required checks + drill | merge commits |
| D4 | Freeze review checklist signed | production episodes remain BLOCKED until explicit unfreeze decision |

**Запрещено:** merge #52 «потому что тесты зелёные» без D1–D2.

**Выход D:** стек на main **или** formal REJECT; freeze снят только decision-файлом.

---

## 8. STREAM-E — F-15 src-layout (эпик)

| Фаза | Задача | Done when |
|------|--------|-----------|
| E0 | Инвентарь: 89 root modules, граф импортов (`#41` useful) | report JSON |
| E1 | `src/genesis/` пакет: перенос **без** удаления root (shim re-export) | pyproject packages non-empty |
| E2 | CI: `pip install -e .` + unittest/pytest без `sys.path.insert` в новых файлах | gate |
| E3 | Миграция test imports | green |
| E4 | Удаление shims / root scripts по списку | controlled PRs ≤ 15 files |
| E5 | Запрет новых root-level modules (CODEOWNERS + CI grep) | gate |

**Не делать E4 до E2 green.**

**Выход E:** installable package **или** DEFERRED в open-questions с owner/date.

---

## 9. STREAM-F — Release readiness (не unfreeze автоматически)

| ID | Задача | Done when |
|----|--------|-----------|
| F1 | RELEASE_POLICY default DENY на main | already |
| F2 | Release decision template + authority | `docs/decisions/` |
| F3 | SBOM + checksums + provenance bundle (P2 audit) | pipeline |
| F4 | Scoped ALLOW только с independent evidence | decision file |

---

## 10. Приоритет 7 дней (календарный срез)

| День | Фокус |
|------|--------|
| 1 | A1–A3, B2 (#94), C1 CD-03 |
| 2 | D0 publish FAULT_INJECTION_PLAN, DEFECT_REGISTRY |
| 3–4 | D1 drills MVP (kill -9 + double intent) |
| 5 | D2 evidence on stack heads #35/#38 |
| 6 | Bottom merge #35 если drill PASS |
| 7 | Review freeze; E0 inventory only |

---

## 11. Open PR policy (сейчас)

| Класс | Политика |
|-------|----------|
| docs(audit) append | **Close** unless unique delta vs main AUDIT |
| Retry stack #35…#52 | **Hold** until STREAM-D |
| Supervision #28/#43/… | **Hold** or align after fencing model |
| #53 GH-23 | **Merge candidates** in STREAM-A |
| #99 pytest clean env | Review in STREAM-A/C |
| Production mutation #49 | **Hold** (freeze) |

---

## 12. Definition of Done — этой дорожной карты

Карта **исполнена**, когда:

1. STREAM-A: required checks не skip; hygiene merged.
2. STREAM-B: один AUDIT; doc-pile = 0 open noise.
3. STREAM-C: HIGH §6 закрыты или DEFERRED с metadata.
4. STREAM-D: drill suite на main; stack merged или rejected; freeze decision explicit.
5. STREAM-E: package layout done или DEFERRED.
6. STREAM-F: release всё ещё DENY без scoped ALLOW.

Иначе статус карты = **IN_PROGRESS**.

---

## 13. Не-цели

- Снятие production freeze «для скорости»
- Bulk merge 40 PR
- Тихая перепись SOURCE_BASELINE
- Agent self-release authorization
- Полная миграция 92 donor-репо внутри этой карты (отдельный STREAM-1-DONORS)

---

## 14. Ссылки

- `AUDIT.md` (main)
- `docs/governance/RELEASE_POLICY_v1.0.md`
- `docs/migration/STREAM0_CLOSEOUT_TZ_2026-12-22.md`
- `docs/EVIDENCE_KERNEL.md`
- Ruleset: `main-stream0-gate`

---

## 15. Анти-приоритет (явно запрещено)

Эти действия **не** являются работой по карте. Выполнение любого пункта ниже = нарушение fail-closed дисциплины.

| ID | Запрет |
|----|--------|
| AP-01 | Bulk merge открытых PR «чтобы закрыть очередь» |
| AP-02 | Снятие production freeze без fault-injection PASS + decision file |
| AP-03 | Merge #50/#51/#52/#49 до bottom-up #35…#42 с drill evidence |
| AP-04 | Ослабление ruleset/protection ради зелёного merge |
| AP-05 | Новые docs(audit) session-census PR без unique delta к main `AUDIT.md` |
| AP-06 | Half-done F-15 src-layout (частичный перенос без green editable install) |
| AP-07 | Тихая перепись SOURCE_BASELINE / подмена digests |
| AP-08 | Agent self-authorize production release (RELEASE_POLICY default DENY) |
| AP-09 | Считать skipped required check успехом |
| AP-10 | Force-push на `main` |

**Политика исполнения:** при конфликте между скоростью и AP-* побеждает AP-*.

## 16. Исполнение 2026-12-24 (delta)

| Item | Status |
|------|--------|
| FI-01/02/03 MVP tests | `test_fault_injection_mvp.py` on main path |
| Anti-priority §15 | recorded |
| P0 hygiene merges | #110/#105 attempted same wave |
