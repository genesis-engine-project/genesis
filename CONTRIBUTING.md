# CONTRIBUTING — как вносить вклад в GENESIS

> Канонический аудит и текущие приоритеты: [AUDIT.md](AUDIT.md) · детальный срез: [AUDIT_REPORT_2026-12-24.md](AUDIT_REPORT_2026-12-24.md)

Спасибо за интерес к GENESIS — конституциональной, доказательной системе автономного производства (intent → verified result). Этот документ — единственный вход для контрибьюторов; он дополняет [AGENTS.md](AGENTS.md) (закон дома для автономных агентов).

## Быстрый старт (воспроизводимое окружение)

```bash
python3 -m pip install -r requirements.txt   # numpy, Pillow, pinned COMMONS
python3 -m pytest -q                          # полный прогон: 2029+ тестов
python3 test_v05.py                           # быстрый смоук корня (33 OK)
```

Единственный ожидаемый локальный «red»: `AAPS/integrations/genesis/test_commons_live_smoke.py` требует pinned COMMONS из `AAPS/integrations/commons-requirements.txt` (ставится `requirements.txt`); в CI он живёт в отдельном workflow `aaps-commons-integration.yml`.

## Release и бинарная политика (issue #62, волна 3)

- Версия — из `pyproject.toml` (единственный источник номера); тег `v0.N.0` ставится на main HEAD; GitHub Release создаётся с notes из секции `CHANGELOG.md` (Keep a Changelog), ассет `SHA256SUMS.txt` прилагается.
- Медиа-мастера и любые бинарники **> 5 МБ в git не хранить**: они публикуются как Release assets (или Git LFS, если нужно версионирование внутри git). Цель — клон ≤ единиц МБ.
- `SHA256SUMS.txt` / digest-ы review-пакета обновляются при каждом изменении исходников: `tools/refresh_review_package_digests.py` → `tools/validate_review_package.py` (обязательный шаг дома).

## Правила дома (критично — нарушение = откат правки)

Полный закон: [AGENTS.md](AGENTS.md). Кратко для контрибьюторов:

1. **`engine_v0_2.py` не трогать ни строкой** — движок скопирован как есть для совместимости с флотом; правки только новыми слоями.
2. **`witness_v05.py` и его 6 вердиктов неприкосновенны** — красный CI = стоп волны, не «правка ассерта».
3. **Журналы append-only по смыслу** — события в `operator_genesis_run.json` не редактировать задним числом; новая правда = новое событие с провенансом.
4. **Budget(24) не растёт** без явного приказа хозяина.
5. **Числа только из прогонов** — REPORT/README берут цифры из JSON (`*_run.json`); пересчитал — записал.
6. **stdlib-only** в исполняемом ядре; новые зависимости — только в обвязке/скриптах и через `requirements.txt`.
7. **Проценты только со знаменателем** — см. правило §0 в [AUDIT.md](AUDIT.md).

## Процесс изменений

1. **Ветка** — серия `agent/<тема>-vNN` для исполнителей, `fix/<тема>` для точечных исправлений (это же условие обязательного гейта `agent-pr-gate`: `agent/*` или `review/*`).
2. **PR в main** — правила защиты main: обязательные проверки `agent-pr-gate`, `selftest`, `integrity-contracts`; squash-merge; PR должен быть актуален с main.
3. **Тесты обязательны** — новый код/фикс идёт с регрессионным тестом в том же PR; `python -m unittest discover -s . -p "test_*.py"` и/или `pytest -q` зелёные.
4. **Если менял исходники из реестра проверки** (`docs/assurance/REVIEW_PACKAGE.json`) — обязательно `python3 tools/refresh_review_package_digests.py` (гейт `genesis-v05-watch` падает «stale digests» иначе; урок волны 1, 2026-12-24).
5. **Коммиты** — стиль репо: `type(scope): краткое описание` (примеры: `docs(audit): …`, `ci: …`, `feat: …`); числа и свидетельства — из прогонов, с SHA.
6. **Fail-closed** — при смешанном результате (PASS+PARTIAL) код выхода и статус НЕ должны выглядеть успехом (уроки CD-02/CD-03).
7. **Не дублируй** — прежде чем править, проверь открытые issues/PR; реестры багов: issues #57–#66, регистры в `docs/REPOSITORY_AUDIT_2026-12-24.md`.

## Что куда

| Хочешь | Куда |
|---|---|
| Баг-репорт | Issues → шаблон «Bug report» (обязательно file:line и воспроизведение) |
| Предложение фичи | Issues → шаблон «Feature request» (обязательна привязка к мировым практикам) |
| Аудит/ревью | Придерживайся правила знаменателя и прикладывай живые прогоны (SHA, число тестов) |
| Вопрос | См. [SUPPORT.md](SUPPORT.md) |

## Лицензия

Внося вклад, ты соглашаешься, что изменения распространяются под [MIT LICENSE](LICENSE) проекта.
