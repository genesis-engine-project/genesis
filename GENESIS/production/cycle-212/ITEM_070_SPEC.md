# GEN-PROD-070 — Формирование общей структуры истории.

- Source: `SOURCE_ITEMS_001_1585.md`, item 70 (exact source title retained).
- WP owner: WP01; stage 4, items 70–98.
- Applicability: CORE. Priority: P0. Human creative ownership remains mandatory.

## Purpose and trigger
Compile a versioned story spine after concept approval and before detailed dramaturgy (items 71–98). Trigger: approved concept package is available.

## Typed input
`project_id`, `concept_id`, `concept_package_ref`, `version`, `prepared_by`, `prepared_on`, positive integer `target_duration_seconds`, four phase objects, ordered `beats`, `human_review`; optional `source_refs`.
Each phase (beginning/development/climax/resolution) has summary, dramatic_function, entry_state, exit_state, evidence_refs. Each beat has unique beat_id, phase, increasing order, title, description, dramatic_function, owner_id, duration_seconds, character_ids, evidence_refs.

## Deterministic rules
- Exactly four named phases; at least one beat in every phase.
- Beat order is strictly increasing; IDs unique; durations non-negative and total cannot exceed target runtime.
- Missing runtime allocation is a warning, not silently padded.
- Human review states: not_reviewed/revise/approved. APPROVED requires reviewer_id, decision_ref, reviewed_at.
- No creative text is generated or rewritten by this validator. Output SHA-256 is over canonical JSON.

## Dependencies and outputs
Depends on approved item 69 Concept Package. Output: validated story structure JSON with source ID/title, algorithm version, phase/beat data, warnings/errors and output hash. Pure adapter, no external side effects; idempotent. Upstream retry budget 2; validation itself does not retry or mutate input.

## Failure/recovery and acceptance
Malformed input => BLOCKED_WITH_EVIDENCE with field-specific errors. Correct source data and rerun. Human review absent => HUMAN_APPROVAL_REQUIRED. Acceptance tests cover schema, phases, ordering, durations, evidence, approval boundary, deterministic hash and adversarial inputs.

## Status boundary
This implementation can validate and compile a candidate outline. It cannot mark item ACCEPTED; independent QA and evidence tied to exact source/output hashes are required.

## Волна 3 (2026-12-22) — аддитивные проверки мировых практик

Все новые поля опциональны; входы прежнего контракта остаются валидными
(старые тесты `test_item_070_story_structure.py` проходят без изменений).

### 1. Привязка к утверждению концепции
- `approval_record` (опционально): при наличии — обязана быть записью
  GEN-PROD-069 с decision=APPROVED и совпадающим `concept_package_ref`;
  ошибка иначе. При отсутствии — предупреждение (честная незакреплённость).

### 2. Семейства структур (волна 2: S5-S8, AS-RV-9)
- `structure_families.declared` — не менее двух семейств
  `{id, phases[], requires_causal_chain}`; дубликаты id запрещены.
- `structure_families.selected_family_id` — обязано быть среди объявленных.
- Биты могут нести `family_phase`: все фазы выбранного семейства должны быть
  покрыты, первые вхождения следуют каноническому порядку фаз.
- Если все объявленные семейства причинные — предупреждение о разнообразии
  (кишотэнку как семейство без конфликта, S8; противовес гомогенизации S2).

### 3. Причинные звенья (GOAP, Orkin 2005)
- `causal_links[].{from_beat_id, to_beat_id, causal_explanation}`: биты
  существуют, причина предшествует следствию по `order`, без self-loop и
  дублей.
- Для семейств с `requires_causal_chain=true` у каждого бита после первого
  обязателен производитель (входящее звено) — автоматическая канарейка
  «потеря предмета».

### 4. Поворотные точки и арки
- `turning_points` — не менее двух существующих битов, в не менее чем двух
  фазах из REQUIRED_PHASES.
- `character_arcs[].beat_refs` — ссылки на существующие биты; предупреждение,
  если ни одна арка не проходит через поворотную точку.

Аддитивные поля при наличии попадают в `result.structure`; hash записи
остаётся детерминированным. Статусы прежние: BLOCKED_WITH_EVIDENCE /
HUMAN_APPROVAL_REQUIRED / IMPLEMENTED.
