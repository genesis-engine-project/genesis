# GENESIS · Capability Evidence Matrix v0.1

| Параметр | Значение |
|---|---|
| Срез | `main` @ `d99910d3d1e2d6e14ee70ac3bc9399d13b643489df697bfa212d5daf04bfe7b4` (2026-12-31T13:58:12Z, «fix(core): pass seeded artifacts into planner») |
| Дата матрицы | 2027-01-01 |
| Метод | Свежие прогоны каждого зарегистрированного тест-набора реестра на точном HEAD; два независимых полных прогона pytest; карта импортов целевых модулей; инспекция кода с якорями file:line; классификация тестов по именам |
| Среда | Python 3.12.16, pytest 9.0.2, numpy 2.1.3, изолированная среда (`python3 -I`) |
| Правило статусов | Матрица — доказательственный слой. Статусы `docs/architecture/CAPABILITY_REGISTRY.json` не изменялись: реестр описательный, ACCEPTED требует exact-SHA runtime evidence и независимой проверки (assessment_contract 1.0.0) |
| Лестница | `IMPLEMENTED ≠ INTEGRATED ≠ TESTED ≠ INDEPENDENTLY VERIFIED ≠ ACCEPTED` — каждый столбец матрицы оценивается отдельно |

## 0. Сводка

| ID | Возможность | Модуль схемы | Реализация | Интеграция | Тестирование | Незав. вериф. | Приёмка | Ядро blocker |
|---|---|---|---|---|---|---|---|---|
| CAP-INTENT-001 | Intent parsing/validation | М1 | PARTIAL | PARTIAL | 42p | НЕТ | UNKNOWN | адаптер не проведён через все входы |
| CAP-AUTH-001 | Authority and Decree | М2 | PARTIAL | ДА | 47p | НЕТ | UNKNOWN | ключевая инфраструктура |
| CAP-RUNTIME-001 | Runtime and recovery | М4 | PARTIAL | ЧАСТИЧНО | 97p | НЕТ | UNKNOWN | Core↔DistributedStore |
| CAP-MEMORY-001 | Journal and memory | М5 | PARTIAL | ДА | 102p | ЧАСТИЧНО | UNKNOWN | внешний checkpoint |
| CAP-ORCH-001 | DAG и оркестрация | М3 | PARTIAL | ДА | 63p+1s | НЕТ | UNKNOWN | синтез операций; допущенные workers |
| CAP-PROD-001 | Производственный мост | мост | PARTIAL | ЧАСТИЧНО | 43p (HOLD) | НЕТ | UNKNOWN | РШ-027 |
| CAP-WITNESS-001 | Witness и evidence | М7 | PARTIAL | ДА | 156p | ЧАСТИЧНО | UNKNOWN | раздельный trust domain |
| CAP-EPISTEMIC-001 | Semantic Core | М1/М7 | PARTIAL | ДА | 23p | НЕТ | UNKNOWN | производственный независимый оценщик |
| CAP-SUPERVISOR-001 | Supervisor и изоляция | М4 | PARTIAL | ЧАСТИЧНО | 46p | НЕТ | UNKNOWN | реальная среда исполнения |
| CAP-EVOLUTION-001 | Evolution / admission | эволюция | PARTIAL | ЧАСТИЧНО | 41p | НЕТ | UNKNOWN | полный цикл не доказан |
| CAP-CORE-001 | Core / Release Gate | М8 | PARTIAL | ЧАСТИЧНО | 26p+e2e | ЧАСТИЧНО | UNKNOWN | выпуск (РШ-027) + distributed-мост |

**Np = passed (свежий прогон на d99910d3), s = skipped.** Все 11 зарегистрированных наборов зелёные: 686 passed + 1 skipped; негативных/adversarial-тестов 261, надёжностных 160 (классификация по именам тест-функций). Полный pytest: **2301 passed, 2 skipped, 568 subtests, 0 failed** — два независимых прогона (102.53 с; 103.61 с), exit 0.

Приёмка у всех 11 возможностей — UNKNOWN: `acceptance_evidence` реестра не заполнено; по контракту реестра ACCEPTED требует `production_path_execution`, `downstream_integration`, `positive_negative_boundary_tests`, `failure_retry_recovery_tests_when_applicable`, `authority_security_verification`, `exact_commit_run_artifact_digest`, `independent_verification`. Производственный путь стоит на РШ-027.

## 1. CAP-INTENT-001 · Модуль 1 «Смысл и намерение»

- **Реализация:** `genesis_contracts_v01.py` (blob `75c2f07d6494`; `validate_intent` :91), `planner_v06.py` (`39812459f36d`), `intent_runtime_v08.py` (`820ddbb15683`). Формализованный Intent: критерии, ограничения, требуемые результаты, провенанс.
- **Тестирование (fresh):** 42 passed, 0.21 с — `test_planner_v06.py`, `test_intent_runtime_v08.py`, `test_genesis_contracts_v01.py`; негативных 17, надёжностных 1.
- **Интеграция:** ЧАСТИЧНО. `intent_runtime_v08.py` импортирует `planner_v06`+`runtime_v06`, но Core v0.9 строит свой вход через `genesis_contracts_v01.validate_intent` и `IntentSpec.from_mapping` (genesis_core_v09.py:488, :503) — адаптер `intent_runtime_v08` остаётся параллельным входом, не сквозным.
- **Blocker (реестр):** «canonical contract adapter not yet wired through all runtime entry points». **Следующее действие:** провести канонический Intent через каждый вход runtime и доказать один exact-SHA end-to-end прогон (next_step реестра).

## 2. CAP-AUTH-001 · Модуль 2 «Декрет и полномочия»

- **Реализация:** `decree_verification_v01.py` (blob `96988df18a12`; `verify_decree` :48 — субъект, область, срок, политика, подпись), `genesis_contracts_v01.py` (`authorize_intent` :154).
- **Тестирование (fresh):** 47 passed, 0.23 с; негативных 18, надёжностных 10 (включая отзывающие сценарии).
- **Интеграция:** ДА — оба вызова в сквозной цепочке Core (genesis_core_v09.py:508-524); отказ до любого исполнения воркера (тест `test_missing_decree_blocks_before_any_worker_execution`, test_genesis_core_v09.py:359).
- **Граница:** подпись проверяется внешним verifier-callback; реестра доверенных ключей, жизненного цикла и криптографического отзыва нет (отзыв мандатов — список имён в `tools/check_accountability.py:45`, не ключей). Это приоритет 1 плана.
- **Blocker (реестр):** keys/signatures/revocation. **Следующее действие:** доверенная ключевая инфраструктура как отдельный слой с собственными контракт-тестами.

## 3. CAP-RUNTIME-001 · Модуль 4 «Runtime»

- **Реализация:** `runtime_v06.py` (blob `b9269379ae5e`; `ExecutionEngine.execute` :327, `ArtifactRegistry` :79, content-addressed persist :124-136), `distributed_v09.py` (`d9fcb23d7136`; `DistributedStore` :134, leases+fencing, `clock_skew_tolerance` :137-144 — фикс CD-14), `execution_supervisor_v01.py` (`cc9726cdbb80`).
- **Тестирование (fresh):** 97 passed + 18 subtests, 4.16 с; негативных 34, надёжностных 39 — плотнейшее надёжностное покрытие после MEMORY (leases, fencing, retry-бюджеты, idempotency).
- **Интеграция:** ЧАСТИЧНО — критический разрыв. Core исполняет через in-memory `ExecutionEngine`; `distributed_v09` не импортируется НИ ОДНИМ модулем вне собственных тестов (остров, grep по дереву). Автоповторы в Core требуют интегрированного доказательства NOT_EXECUTED от supervisor (тест `test_automatic_retries_are_blocked_without_NOT_EXECUTED_supervisor_proof`, :404 — fail-closed соблюдён).
- **Blocker:** Core↔DistributedStore, recovery производственного процесса. **Следующее действие:** минимальный мост Core→DistributedStore за существующими контрактами `DistributedStore` (без нового слоя).

## 4. CAP-MEMORY-001 · Модуль 5 «События и состояние»

- **Реализация:** `HashChainedJournal` (genesis_core_v09.py:48; append с хеш-цепочкой и fsync :81-100), `state_reconstruction_v01.py` (blob `8f82f67a61d8`; `reconstruct_state`, StateProjector — фикс CD-12: единая логика с batch-replay, O(1) append + resync-страж).
- **Тестирование (fresh):** 102 passed + 18 subtests, 4.02 с; негативных 38, надёжностных 31 (stale evidence, invalid declarations, self-verified evidence, digest mismatch — test_state_reconstruction_v01.py:113-179).
- **Интеграция:** ДА — журнал и реконструкция в сквозной цепочке Core; e2e подтверждает `verify_event_chain PASS` на реальном журнале.
- **Независимая верификация:** ЧАСТИЧНО — witness пересчитывает цепочку событий и хеши артефактов (`inspect_run`), но внешний доверенный checkpoint — внедряемый адаптер (в e2e — заглушка в памяти).
- **Blocker:** внешний checkpoint-узел хранения. **Следующее действие:** один реальный внешний checkpoint-адаптер + crash/restart-прогон реконструкции от него.

## 5. CAP-ORCH-001 · Модуль 3 «Планировщик и компоновщик»

- **Реализация:** `planner_v06.py` (blob `39812459f36d`; `DAGPlanner.plan_intent` :426, seeded `initial_artifacts` :351-373 — фикс HEAD), ProcessCatalog; выбор по стоимости/риску, честное «not a global optimum proof» (:423).
- **Тестирование (fresh):** 63 passed, 1 skipped + 15 subtests, 3.83 с; негативных 27 (циклы, неисполнимые capabilities, бюджет).
- **Интеграция:** ДА — планирование в цепочке Core (:550-551); seeded-артефакты передаются (фикс `d99910d3`).
- **Граница:** автоматический синтез новых операций не реализован (KNOWN_ISSUES №3); сквозное подключение допущенных воркеров admission→planner не доказано.
- **Blocker:** новый тип операций + допущенные workers. **Следующее действие:** мост admitted_worker_registry → ProcessCatalog для одного воркера.

## 6. CAP-PROD-001 · Производственный мост

- **Реализация:** `genesis_pipeline_v07.py` (blob `c532b04df4e9`), media-адаптеры, `real_video_engine` (инварианты защитной мембраны не тронуты).
- **Тестирование (fresh):** 43 passed, 2.33 с; негативных 15, надёжностных 6.
- **Интеграция:** ЧАСТИЧНО — технический мост (media→Core) есть (`execute_genesis_media` :933), производственный выпуск стоит на РШ-027: все 4 эпизода BLOCKED/SUSPENDED (AUDIT §1 п.10).
- **Blocker:** РШ-027 + независимая QA в коде (LATEST.json next). **Следующее действие:** не поднимать выпуск до независимой QA — сначала CAP-CORE-001/приёмочный контур.

## 7. CAP-WITNESS-001 · Модуль 7 «Доказательства и Witness»

- **Реализация:** `independent_witness_v01.py` (blob `c596b9703c91`; `inspect_run` :209, `verify_final_release` :361).
- **Тестирование (fresh):** 156 passed + 39 subtests, 5.39 с — крупнейший набор; негативных 63 (same-hash substitution, wrong digest, self-verification, missing/fake checkpoint, tampered evidence binding).
- **Независимость:** ЧАСТИЧНО. Зависимости — только stdlib (datetime, hashlib, json, math, pathlib, subprocess, typing — локальных импортов нет), свидетель независим от утверждений генератора. Но исполняется в том же процессе, что исполнитель (импорт функцией в genesis_core_v09.py:29), и раздельный trust domain не установлен.
- **Blocker:** общий корень отказа исполнитель/проверяющий. **Следующее действие:** отдельная среда проверки (процесс/хост) для существующего witness — без второго witness.

## 8. CAP-EPISTEMIC-001 · Semantic Core

- **Реализация:** `semantic_core_v01.py` (blob `0d908b9da58f`; `validate_semantic_assessment`) — локальных импортов нет (независимость зависимостей).
- **Тестирование (fresh):** 23 passed, 0.06 с; негативных 10.
- **Интеграция:** ДА — условный обязательный гейт в Core: `semantic_required` из `acceptance_criteria.semantic_review_required` (genesis_core_v09.py:578-580); без независимого оценщика → BLOCKED `independent_semantic_assessor_unavailable` (:641-642); событие `SEMANTIC_ASSESSMENT_REGISTERED` (:699-714). Покрыто: test_genesis_core_v09.py:238 (обязательность), :249 (привязка к точному артефакту), :308 (контрпример блокирует технически валидный артефакт).
- **Граница:** валидатор свидетельств ≠ производственный независимый семантический оценщик; истинность и художественное качество не сертифицируются (заявлено самим модулем).
- **Blocker:** допуск независимого оценщика производственного уровня. **Следующее действие:** допуск одного внешнего оценщика через существующий контракт callback + фиксация его независимости.

## 9. CAP-SUPERVISOR-001 · Модуль 4 «Supervisor и изоляция»

- **Реализация:** `execution_supervisor_v01.py` (blob `cc9726cdbb80`), `sandbox_worker_adapter_v01.py` (импортирует `runtime_v06`).
- **Тестирование (fresh):** 46 passed, 1.40 с; негативных 14, надёжностных 17.
- **Интеграция:** ЧАСТИЧНО — supervisor подключён к distributed-слою (`distributed_v09` импортирует `execution_supervisor_v01`), но реальная изолированная среда исполнения (не CI-процесс) не доказана.
- **Blocker:** реальная среда. **Следующее действие:** один прогон воркера в реальной изоляции с supervisor-доказательством NOT_EXECUTED.

## 10. CAP-EVOLUTION-001 · Эволюция и допуск воркеров

- **Реализация:** `worker_admission_v01.py` (blob `efc8598e67dc`; импортирует genesis_contracts — контракты проверяются), `capability_gap_v01.py`, `capability_acceptance_v01.py`, `admitted_worker_registry_v01.py`.
- **Тестирование (fresh):** 41 passed, 0.19 с; негативных 17.
- **Интеграция:** ЧАСТИЧНО — элементы допуска есть (исходные байты, контракты, позитивные/негативные тесты, verifier), но полный цикл «обнаружить пробел → создать способность → изолированно исполнить → независимо испытать → допустить → подключить к Planner → использовать» не показан сквозным прогоном.
- **Blocker:** замыкание цикла. **Следующее действие:** один полный цикл на минимальной способности с фиксацией каждого перехода журнальным событием.

## 11. CAP-CORE-001 · Модуль 8 «Release Gate»

- **Реализация:** `genesis_core_v09.py` (blob `046c36ff00d0`; оркестратор `execute_genesis` :455).
- **Тестирование (fresh):** 26 passed, 1.62 с; негативных 8, надёжностных 11 — плюс сквозной e2e (ниже).
- **Интеграция:** ЧАСТИЧНО — Core импортирует 7 модулей (contracts, decree, planner, runtime, semantic_core, state_reconstruction, independent_witness) и соединяет их в одну цепочку; НЕ подключён к `distributed_v09` (см. §3); производственный мост — на HOLD.
- **Приёмка:** UNKNOWN — выпуск эпизодов стоит на РШ-027; синтетические CI-испытания ≠ производственная приёмка.
- **Blocker:** производственный прогон под мостом. **Следующее действие:** зафиксировать полный зелёный pytest HEAD как evidence и повторить в CI (исполнено этим PR), затем — минимальный distributed-мост.

## 12. Сквозной путь Release Gate (e2e-срез)

Оркестратор: `execute_genesis` (genesis_core_v09.py:455). Цепочка: префлайт эксклюзивности журнала (:483) → валидация Intent (:488) → Decree (:508) → Authority (:519) → планирование (:550) → derivation `semantic_required` (:578) → исполнение с реальным журналом и регистрацией артефактов (:582-597) → независимая инспекция `inspect_run` (:604) → регистрация evidence (:613) → семантический гейт (:627) → решение RELEASE/HOLD (:716) → manifest (:768) → внешний checkpoint (:775) → финальный `verify_final_release` (:840) → bundle (:894).

**E2E-тест:** `test_genesis_core_v09.py:172 :: test_release_reaches_witnessed_decision_on_multi_artifact_run` — РЕАЛЬНЫЕ журнал (хеш-цепочка, fsync, `verify_event_chain PASS`), артефакты (content-addressed записи на диске, воркер реально исполняется) и witness (`verify_final_release` — настоящий); ЗАГЛУШКИ только криптоподписи (lambda) и внешнего checkpoint-адаптера (память). Одиночный артефакт — :134.

**Adversarial-покрытие пути (все assert HOLD/BLOCKED/FAIL):** :359 отсутствие декрета блокирует до исполнения; :378 подделанная подпись authority; :368 пропуск checkpoint держит HOLD при зелёном runtime; :395 провал воркера не чеканит evidence; :421 исполнение без release-scope; :404 автоповтор без NOT_EXECUTED; :445 мутация события ловится цепочкой + повторный журнал невозможен (exclusive-create); :220 подмена evidence_refs расходится с manifest; :72 незарегистрированный выходной артефакт инвертирует вердикт воркера; :308 семантический контрпример.

## 13. Воспроизведение

```bash
git clone https://github.com/genesis-engine-project/genesis && cd genesis
git checkout d99910d3d1e2d6e14ee70ac3bc9399d13b643489df697bfa212d5daf04bfe7b4
python3 -I -m pytest -q                                   # 2301 passed, 2 skipped, 568 subtests
python3 -I -m pytest -q test_genesis_core_v09.py           # CAP-CORE-001: 26 passed
python3 -I -m pytest -q test_independent_witness_v01.py    # CAP-WITNESS-001 (часть): 39 passed
```

Blob-SHA ключевых файлов на срезе: `genesis_core_v09.py 046c36ff00d0`, `independent_witness_v01.py c596b9703c91`, `semantic_core_v01.py 0d908b9da58f`, `distributed_v09.py d9fcb23d7136`, `planner_v06.py 39812459f36d`, `runtime_v06.py b9269379ae5e`, `state_reconstruction_v01.py 8f82f67a61d8`, `decree_verification_v01.py 96988df18a12`, `genesis_contracts_v01.py 75c2f07d6494` (полные SHA — `git ls-tree HEAD <файл>`).

## 14. Незакрытые вопросы матрицы

1. Все 11: `acceptance_evidence` = UNKNOWN; приёмка требует производственного пути (РШ-027).
2. CAP-AUTH-001: нет доверенной ключевой инфраструктуры — приоритет 1 плана работ.
3. CAP-RUNTIME-001/CAP-CORE-001: `distributed_v09` — остров (0 импортёров вне тестов).
4. CAP-WITNESS-001: witness в том же процессе; общий корень отказа с исполнителем.
5. CAP-EPISTEMIC-001: производственный независимый оценщик не допущен.
6. CAP-EVOLUTION-001: полный цикл допуска способности не показан.
7. Реестр инициатив аккаунта (INIT-GEN-001) указывает основной орбитой `rtynbirf/genesis-v05`; фактический канонический репозиторий — `genesis-engine-project/genesis` (HANDOFF.md) — реестру требуется синхронизация орбиты.
