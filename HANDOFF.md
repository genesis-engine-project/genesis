# HANDOFF — точка входа для любого агента

**Правило:** новый агент читает этот файл и `accountability/LATEST.json`, а не историю чата.

## Организм

| Репозиторий | Роль |
|-------------|------|
| `genesis-engine-project/genesis` | **производство** фильма: сценарий → мастер, provenance, gates |
| `rtynbirf/revo` | принцип layout → render (зоны, не промпт-лотерея) |
| `rtynbirf/voice-atlas-llm` | реестр/пломбы голоса, качество TTS |
| `rtynbirf/ruvson-lyrics` / музыкальные клетки | минус, текст, пломбы |
| `rtynbirf/cell-swarm` | рой клеток, указатели, не импорты |
| `rtynbirf/edinyy-svod` | конституция дома |
| `rtynbirf/meta` | мета-карта флота (CI на подделку) |
| `rtynbirf/khozyain` | аккаунт-уровень: зелёные main, ноль открытых состояний |
| прочие `rtynbirf/*` | dormant / principle-only — **не трогать без мандата** |

## Конвейер GENESIS (канон)

```
сценарий.txt → scenario_to_contract → produce_episode
  → image (singular_offline_art + model sheets)
  → voice (local_tts + seals)
  → real_video_engine master
  → provenance.json + preference gate
```

Команда:

```bash
python tools/produce_episode.py scenario.txt --config providers_singular.json --work /tmp/work
```

- `test_only: true` → статус `TEST_ONLY`, **без 4K upscale** (быстрый путь CI).
- Без эталона героя производство не стартует.
- РШ-027: выпуск эпизодов на паузе; механизм можно развивать.

## Сейчас (handoff)

См. `accountability/LATEST.json` → `done` / `next` / `blocked_by`.

## Законы дома (кратко)

1. Критерии решают, не индивид.
2. Нет вендоров как авторитета — только принципы; своё эмерджентное.
3. Доказательство в репозитории, не на чужом диске.
4. Accountability v1 на каждое изменение в мандатных путях.
5. Не перекладывать на других то, что способен сделать сам.

## Следующий агент

1. Прочитай LATEST.
2. Не начинай заново закрытое в `done`.
3. Не снимай РШ-027 без независимой QA в коде.
4. CI: full pytest + accountability; smoke produce — отдельный workflow.
