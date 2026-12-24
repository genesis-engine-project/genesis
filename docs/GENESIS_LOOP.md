# GENESIS loop v0.1
Запуск из корня репозитория.

    export ANTHROPIC_API_KEY=...        # свой ключ; другая LLM: --llm "команда" (stdin -> stdout)
    python3 genesis_loop_v01.py "смета ремонта кухни 3x4 м: пол, стены, бюджет до 3000 EUR" --allow-local-exec

Критерий: Закон сохранения целостности (integrity_model_v01). В loop_run/:
contract.json (замороженные проверки), criteria.jsonl, worker_*.py, journal.jsonl, report.json.
Свои проверки вместо сгенерированных: --contract файл.json

Границы: с настоящей LLM не прогонялось; проверки пишет модель, их надо читать.
Код исполнителей и проверок НЕ в песочнице (только лимиты времени и памяти).
CLI требует явный `--allow-local-exec`; программный `run_loop()` по умолчанию
возвращает `BLOCKED` до вызова LLM/проверок и требует `allow_local_exec=True`.
Этот флаг — осознанное разрешение локального исполнения, НЕ песочница. Для
недоверенного кода используйте fail-closed `sandbox_worker_adapter_v01.py` с
закреплённым digest образа; отсутствие Docker/образа не разрешает локальный fallback.
