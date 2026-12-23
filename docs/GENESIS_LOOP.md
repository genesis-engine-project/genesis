# GENESIS loop v0.1
Запуск из корня репозитория.

    export ANTHROPIC_API_KEY=...        # свой ключ; другая LLM: --llm "команда" (stdin -> stdout)
    python3 genesis_loop_v01.py "смета ремонта кухни 3x4 м: пол, стены, бюджет до 3000 EUR" --allow-local-exec

Критерий: Закон сохранения целостности (integrity_model_v01). В loop_run/:
contract.json (замороженные проверки), criteria.jsonl, worker_*.py, journal.jsonl, report.json.
Свои проверки вместо сгенерированных: --contract файл.json

Границы: с настоящей LLM не прогонялось; проверки пишет модель, их надо читать;
код исполнителей НЕ в песочнице (только лимиты времени и памяти).
