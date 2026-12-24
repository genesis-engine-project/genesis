# Fail-closed Evidence Kernel

**Цель:** превратить GENESIS из «сильного кода + слабого верхнего уровня» в систему, где каждое критическое утверждение имеет machine-checkable доказательство.

## 4 инварианта

1. **Evidence or Block**  
   Любое заявление в README, AUDIT, production_status, release_authorization должно иметь проверяемое доказательство (тест, SHA, API-зонд, манифест). Если доказательства нет — статус BLOCKED / UNKNOWN.

2. **Required checks never skip**  
   Path-filter, if-condition или workflow-skip, который делает required status check skipped → считается дефектом. Required check должен либо PASS, либо FAIL, но никогда не исчезать молча.

3. **Side-effects are at-least-once + idempotent**  
   Не обещать exactly-once delivery. Обещать exactly-once *effect* через:
   - durable intent / idempotency key
   - fencing token
   - reconciliation
   - explicit handling of unknown outcomes

4. **FAILED is first-class**  
   Статус FAILED должен быть достижимым, записываемым и видимым в CLI, журнале и наблюдаемости. Exit code 0 при FAIL — запрещён.

## Операционные правила

- Один канонический CODEOWNERS → только `.github/CODEOWNERS`
- Один канонический AUDIT.md
- pyproject.toml + src-layout как целевое состояние
- Все third-party actions — full SHA pin
- permissions: {} по умолчанию, права только по job
- Production freeze остаётся до закрытия CD-02/CD-05 и durable stack

## Применение

См. `scripts/apply-checklist.md` в этом пакете.