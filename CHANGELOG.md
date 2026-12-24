# CHANGELOG тела «genesis-v05»
# Формат: Keep a Changelog, даты UTC, каждое изменение = факт (SHA), не намерение.
# Генерируется из релизной базы (М-27); релизы дома уже стоят — база не пустая.

## [Unreleased]
### Added
- УЧРЕЖДЕНИЕ ДОМА: механизм GENESIS перенесён в `genesis-engine-project/genesis`
  (единственный целевой репозиторий, фиксация владельца) — полная история
  (1617 коммитов) пересобрана в формат SHA-256 приёмника с сохранением графа,
  сообщений, авторства и дат; дерево верифицировано байт-в-байт
  (SHA-1 `402c0145…` до пересборки формата). Протокол:
  `docs/migration/HOME_ESTABLISHMENT.md`.
- `REPO.txt` — план переноса сохранён в корне дома как часть истории решений
  (без изменений, скан секретов чист).
- `docs/decisions/GENESIS_DECISIONS.md` — фиксация согласованных решений:
  ONE INTENT → ONE VERIFIED FILM; единственный целевой репозиторий; автономный
  режим; порядок 061→062..066→067→068→069→070→NAR-022; canon v1.0 «Дом Знаний»;
  зелёный CI; Протокол сохраняемой целостности; гигиена эпистемики.
- `docs/migration/SOURCE_BASELINE.md` — заморозка исходного состояния: все
  92 репозитория дома-источника с веткой, HEAD SHA, датой push (Этап 0 плана).
- GENESIS v0.9 — распределённый слой исполнения: `distributed_v09.py` (очередь на SQLite WAL,
  атомарный claim с lease TTL и захватом просроченных аренд, exactly-once завершение,
  ограниченные повторные постановки, fail-closed release gate с пересчётом хэшей),
  CLI воркера (`python3 distributed_v09.py --store … --owner … --module …`),
  `distributed_fixtures_v09.py`, `test_distributed_v09.py` (10 тестов).
- GENESIS v0.9 — независимый визуальный Witness: `visual_qa_v09.py` — пиксельная
  статистика кадров (ffmpeg → PPM P6 → stdlib-парсер): чёрные/плоские кадры,
  попиксельное движение между соседними кадрами, привязка вердикта к SHA-256 артефакта;
  capability `media.qa.visual`, `test_distributed_v09.py` (ffmpeg-кейсы пропускаются
  явно, если ffmpeg отсутствует).
- GENESIS v0.10 — Creative Discovery: `creative_discovery_v10.py` — порождение и
  отбор принципиально разных художественных гипотез из одного намерения
  (оси вариации как данные, исполняемые гейты: структура фаз, покрытие
  выражений, бюджет длительности, must-not-say, совместимость осей;
  различимость — Хэмминг по осям; fail-closed отбор по весам критериев;
  компиляция выбранного в IntentSpec v0.6/0.8). `test_creative_discovery_v10.py`
  (19 тестов); первый живой прогон на EP004 — `demo/creative_discovery_ep004/`.
- GEN-PROD-061 — Парето-сравнение концепций: `item_061_concept_comparison.py` —
  четыре измерения (originality, expressiveness, feasibility, potential), порядок
  0-5, пары доминирования, фронт Парето; никакой агрегации в скалярный score
  (запрет ТЗ 3.1 §6.1.3); `test_item_061.py` (23 теста).
- GEN-PROD-062..066 — пять проверочных врат концепций: аудитория (062, повторение
  declared_audience дословно), драматургия (063, conflict_grounding ∈
  {necessity, probability} по Аристотелю — h_Causality ТЗ), визуал (064,
  адресация visual promise и distinctive mechanism), выразительность анимации
  (065, ≥2 сцены-кандидата с техниками), серия/франшиза (066, условное врато:
  WAIVED только с причиной и полномочным лицом, никогда не PASS). WAIVED в
  062-065 запрещён. 17-19 тестов на модуль.
- GEN-PROD-067 — выбор основной концепции: человек решает, механизм доказывает
  согласованность — выбранная концепция обязана лежать на фронте Парето 061,
  врата 062-065 только PASS, 066 PASS либо WAIVED; decided_by отличен от автора
  и проверяющих; `test_item_067.py` (19 тестов).
- GEN-PROD-068 — Concept Package: полная SHA-256 lineage 059→060→061→врата→067,
  заморозка Acceptance Contract ДО производства (frozen_before_production=true;
  жёсткие значения среза V1: 60-120 с, 3840x2160, права чисты, ретраи шота ≤3;
  врата L0-L3; судейская коллегия min_distinct_model_families=3,
  self_preference_bias_elimination=true); `test_item_068.py` (20 тестов).
- GEN-PROD-069 — HUMAN_GATE утверждения концепции: пять фиксированных вопросов
  приёмки (все true — иначе REJECTED с причиной), привязка решения к точному хешу
  пакета, запрет повторного утверждения, unlock GEN-PROD-070;
  `test_item_069.py` (19 тестов).
- NAR-022 — Narrative Event Ledger (исполнимый слой Film State Graph,
  ТЗ 3.1 §3.4): `nar_022_narrative_event_graph.py` — события с
  PRECONDITION ∧ ACTION ⟹ POSTCONDITION, типизированные связи с доказательствами
  (причинные связи без evidence запрещены), ацикличность причинности/порядка,
  orphan-предупреждения, человек-подпись; `test_nar_022.py` (19 тестов).
  Реализует досье AAPS/research/NAR-022.

### Added (волна 3, 2026-12-22 — намерение ARK-001)
- GEN-PROD-070 — «Формирование общей структуры истории» (пункт 70 реестра):
  существующий модуль `item_070_story_structure.py` расширен АДДИТИВНО
  (обратная совместимость: прежние 18 тестов проходят без изменений):
  привязка approval_record (GEN-PROD-069, APPROVED, точный хеш), объявленные
  семейства структур (Story Spine / Harmon Circle / кишотэнку — S5-S8 волны 2;
  requires_causal_chain=false у кишотэнку; предупреждение, если объявлены
  только причинные семейства), покрытие фаз семейства битами family_phase в
  каноническом порядке, причинные звенья (только вперёд по order, без петель
  и дублей, производитель у каждого бита — GOAP Orkin 2005), поворотные точки
  (>=2, в >=2 фазах) и арки персонажей. `test_item_070.py` (27 тестов);
  всего по 070 — 45 тестов; реестр пополнен позицией 70 (next_item 71).
- ARK-001 — намерение «Протокол сохраняемой целостности» проведено сквозь
  цепочку: `demo/creative_discovery_ark001/` (DISC-ARK-001: 64 гипотезы,
  56 eligible, 14 shortlist; must_not_say: памятник / вечный сервер / культ
  автора) и `demo/ark001_concept_cycle/` — полный концепт-цикл 061→069
  (фронт Парето {V1,V3,V4}, V2 доминирован; врата 062-066 PASS; выбор V1
  «Паспорт ветхой книги» мандатом РШ-028/РШ-029; Concept Package
  P-ARK-001-CONCEPT-V1 с замороженным контрактом; APPROVED 069) и далее 070
  (READY_FOR_HANDOFF) + NAR-022 (8 событий, 9 связей, разрывов непрерывности
  состояний нет).
- Волна 3 реестра практик: S11 OAIS (ISO 14721), S12 OCFL, S13 LOCKSS,
  S14 SWHID (Software Heritage), S15 BagIt (RFC 8493) + PREMIS — источники
  с URL; отражены в содержании концепций ARK-001 и SPEC 070 (см.
  RESEARCH_BEST_PRACTICES_2026-12-22.md, раздел «Волна 3»).

### Changed
- pentad — наблюдение переведено на СВОЙ дом: `--observe` в
  `.github/workflows/pentad.yml` теперь `genesis-engine-project/genesis`
  (приватный /repos/ API читается встроенным GITHUB_TOKEN; поля
  pushed_at/default_branch/archived/size). Верифицировано локально: selftest
  ВСЕ ИСПЫТАНИЯ ПРОЙДЕНЫ; пробный тик на копии журнала дал корректную
  переходную запись наблюдения (src сменился, hash-chain ok, state РАЗЛИЧИТЬ).
  До этого автомат нового дома наблюдал дом-источник rtynbirf/genesis-v05.
- CI `production-cycle-212`: py_compile всего каталога glob-ом вместо ручного
  списка (устранён дублирующийся item_041 и класс дрейфа списка); добавлен
  integrity-check реестра — 69 числовых позиций 001-069, целостность
  next_item-цепочки 60→70, регистрация NAR-022.

### Fixed
- CI нового дома `genesis-engine-project/genesis` (SHA-256 репозиторий):
  7 workflow-файлов переведены с пина `actions/checkout@11d5960a…` на
  `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` — прежний пин
  фетчит по SHA-хексу и несовместим с SHA-256-приёмником («couldn't find
  remote ref», прогон pentad @3577ddf8/ec13bed0). Совместимость пина
  верифицирована зелёным прогоном genesis-v05-watch в новом доме.
- `AAPS/integrations/test_singulyar_intent_adapter.py` — унаследованный дефект
  (красный и в доме-источнике: 3 последних push-прогона failure): импорт
  адаптера приведён к каноническому пакетному виду
  `from AAPS.integrations.singulyar_intent_adapter import …` (как в проходящем
  commons-тесте); локально 7 тестов OK.

<!--
Шаблон записи:
## [x.y.z] - 2026-12-DD
### Added
- что добавлено (SHA коммита, issue)
-->

- Волна 2 (мировая практика, проверено в вебе 2026-12-22) — см.
  `GENESIS/production/cycle-212/RESEARCH_BEST_PRACTICES_2026-12-22.md`:
  MCDA-вето (ELECTRE discordance), гомогенизация креатива (Doshi & Hauser,
  Science Advances 2024), GOAP-непрерывность состояний (Orkin 2005),
  классическая драматургия (Аристотель, Story Spine, Harmon Circle,
  кишотэнку), C2PA 2.5 (2026-10-09), VBench-2.0 (первоисточник подтверждён).

### Changed
- GEN-PROD-061 v1.1.0 — необязательный `critical_thresholds`: вето
  критического порога исключает вариант с фронта Парето с записью причины
  (`vetoed_variants`); пороги объявляются до сравнения (AS-RV-8/AS-RV-9);
  `test_item_061.py` — 29 тестов.
- GEN-PROD-067 v1.1.0 — защита от гомогенизации перед записью выбора:
  >=2 различных central_conflict и protagonist, Жаккар логлайнов <= 0.8,
  иначе ошибка HOMOGENIZATION (Doshi & Hauser 2024); полномочие решения
  приведено к мандату РШ-028/РШ-029; `test_item_067.py` — 21 тест.
- GEN-PROD-069 v1.1.0 — полномочие по мандату: authority_role
  `polymath_agent_mandate_rsh029` требует mandate_ref + per-question
  evidence и встраивает signoff-строку AS-RV-7; утверждение сценария
  остаётся у пользователя (РШ-027); `test_item_069.py` — 24 теста.
- NAR-022 v1.1.0 — `initial_states` + проверка непрерывности пространства
  состояний: каждое пред-условие = начальное состояние либо пост-условие
  связанного более раннего события (GOAP, Orkin 2005); непокрытые —
  предупреждение `state continuity gaps`; `test_nar_022.py` — 24 теста.
- CI: восстановлены повреждённые триггеры push (`branches:` терял префикс
  `[m` — GitHub видел ветку-несуществующую, CI не запускался на push в
  main) в `production-cycle-212` и `apo-chemu-production-validation`;
  исправление доставлено коммитом 6235baf8 и merge f6ef55bb.


## [Unreleased]

## [0.5.0] — 2026-12-24 · первый релиз нового дома (tag v0.5.0 на main `8aa128fcd025`, release id 495894129)

### Fixed
- **CD-01**: RELEASE-гейт в тупике на мультартефактных прогонах — `required_outputs` из канонического intent в `RUN_STARTED`, per-output PASS-evidence в реплее, fail-closed (PR #81, issue #57); полный pytest 2039 passed.
- **CD-02**: CLI exit-коды `distributed_v09.py` по терминальным состояниям (`TERMINAL_EXIT_CODES`), JSON на всех путях; 5 регрессионных тестов (PR #72, issue #58); полный pytest 2034 passed.

### Added
- `pyproject.toml` (genesis-engine 0.5.0, MIT, Python >= 3.10; единый COMMONS-пин с requirements.txt) — metadata-сборка wheel верифицирована контракт-тестом (PR #81).
- `requirements.txt` (numpy, Pillow, pinned COMMONS) (PR #72).
- `CONTRIBUTING.md`, `SUPPORT.md`, `.github/ISSUE_TEMPLATE/*` (bug_report.yml, feature_request.yml), `.github/PULL_REQUEST_TEMPLATE.md` (PR #72).
- CODE_OF_CONDUCT.md (Contributor Covenant 2.1, русская адаптация) — волна 3.
- Security-функции GitHub **5/5**: Dependabot alerts, Dependabot security updates, secret scanning, push protection (волна 2, PR #81), CodeQL default setup [actions, python] (волна 3).
- AUDIT.md §14 — сингулярный эмерджентный план v2 из веб-исследования мировых практик: КОНВЕРГЕНЦИЯ → РЕЛИЗ → ЖЁСТКОСТЬ → ДОСТОВЕРНОСТЬ → ПРОДУКТ (PR #83).
- Первый GitHub Release v0.5.0 с ассетом SHA256SUMS.txt (волна 3).

### Changed
- README-паспорт — фактическими числами этого репозитория (1205 файлов / 137 папок / 2176 коммитов / 2026-12-24 / 1 релиз); прежние 343/29/188/2026-12-16/1 были числами старого дома genesis-v05 (волна 3).
- CITATION.cff — repository-code → genesis-engine-project/genesis, date-released → 2026-12-24 (D-4); CONTRIBUTING — блок «Release и бинарная политика» (issue #62).

### Removed
- Буквальный дубликат блока «Added structural validators…» в этом CHANGELOG (D-6, волна 3).

## Unreleased — agreement implementation wave 1

- Added GENESIS Constitution and a requirement-by-requirement implementation matrix derived from `REPO.txt` v1.0.
- Added account atlas, lineage, dependency graph, capability registry, canonical contract documentation, threat model, migration log/acceptance, limitations and rollback records.
- Added per-mechanism provenance records.
- Added canonical contract primitives v0.1 with explicit non-boolean states, fail-closed authority callback, evidence-to-subject hash binding and event-chain verification.
- Added regression tests and wired them into the main CI workflow.
- Clarified that the episode-specific GEN-PROD sequence is local to that production domain, not a universal GENESIS chronology.
- Clarified that technical autonomy does not replace human sign-off, rights or publication authority.

- Added structural validators for the 92-repository source baseline and capability registry.
- Added a fail-closed worker admission contract with regression tests; full self-expansion remains PARTIAL.
- CI now keeps only the latest run per branch to avoid redundant queued runs.

- Preserved the canonical attached `РЕПО(1).txt` plan v1.0 in `docs/migration/GENESIS_MIGRATION_PLAN_v1.0.md`, recording the exact source SHA-256 and size; historical root `REPO.txt` remains untouched.
- Added a read-only GitHub source-account audit tool and workflow to capture branches, tags, releases, workflows, recent Actions runs, recursive trees, dependency-manifest paths, submodules and Git LFS markers for all 92 repositories.
- Expanded canonical contracts v0.1 to cover Plan DAG, Execution, State, Capability, Run Manifest and Release, and bound deterministic event IDs into event hashes.
- Captured and committed a read-only 92-repository source audit snapshot: 918 branches, 448 tags, 394 releases, 1,428 workflows, 920 recent Actions runs and 22,957 tree entries; 0 truncated trees. Full compressed repository/tree ledgers are preserved with SHA-256 checksums; overall Gate A remains PARTIAL for uncollected dependency, secret, license and historical dimensions.

- Gate D v0.1 increment: added fail-closed Decree verification, deterministic event-to-state reconstruction, and safe failover decision contracts with independent evidence requirements; added dedicated regression suites and CI steps. These are contract-level mechanisms; runtime/process integration remains PARTIAL.

- Hardened independent media verification: reject non-finite/negative duration policy and non-finite probe durations; stream SHA-256 over large master files. Added exact-binding and numeric-boundary tests to `genesis-v05-watch`.
- Fixed isolated-worker bind-mount identity defaults: non-root host runner UID/GID are used unless explicitly overridden, avoiding owner-only temp workspace/output permission failures; added default/override tests.

- Hardened episode contract preflight against audio/jingle symlinks resolving outside the production root; added regression coverage. Existing production-validation workflow discovers the full `test_real_video_engine_*.py` suite.

- Added the independent media Witness and isolated-worker adapter regression suites to the PR-triggered production-validation workflow so these cross-cutting media boundaries receive exact-head CI coverage even when the broad watch workflow is queued/cancelled.

- Added GENESIS recovery replay/checkpoint/symlink regression tests to the PR-triggered production-validation workflow, alongside the independent media Witness and sandbox adapter tests.

- Hardened Planner v0.6 plan serialization: READY and BLOCKED DAG results now retain the exact sorted initial-artifact set, including the project brief.
- Hardened distributed release binding: binary QA attestations bind to the media descriptor's content identity while the release manifest separately records the enclosing registry record ID. Fixed heartbeat regression fixture and expanded PR CI to run the distributed media QA/release suite.

- Prevented the long-running GENESIS watch audit from being cancelled by every new same-branch commit; active exact-SHA verification now finishes while only pending work is superseded.

- Tightened criteria-ledger replay diagnostics so non-increasing versions are rejected before duplicate-revision classification; added a separate rehashed downgrade test using an unseen older version.
