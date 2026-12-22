# Provenance — Autonomous capability evolution

- Capability: CAP-EVOLUTION-001
- Target implementation: `operator_space_v06.py`, `creative_discovery_v10.py`, `worker_admission_v01.py`.
- Source candidates: `polymath-gen`, `polymath-multiagent`, plus future worker-generation mechanisms.
- Observed behavior: rule-space candidates and creative hypotheses can be generated and evaluated against explicit tests/criteria.
- Tests: `test_v06.py`, `test_creative_discovery_v10.py`, `test_worker_admission_v01.py`.
- Status: PARTIAL. A fail-closed admission contract now validates candidate provenance, test evidence, sandbox profile, independent verifier and scoped authority. It does not discover gaps, build workers, execute a sandbox, manage real signing keys or autonomously write a trusted registry.
- Next: connect gap discovery to candidate generation, implement an actual restricted sandbox and trusted signature/key lifecycle, then exercise a complete self-discovered worker cycle.

## Fourth source comparison batch (2026-12-22)

- `polymath-multiagent` provides persistent memory, lesson consolidation and a daemon task queue; `pid1.py` supervises coroutine workers with bounded restarts/quarantine. This is a useful agent-learning/orchestration candidate.
- It does not demonstrate autonomous discovery → specification → build → isolated test → independent admission of new worker capabilities. The USE evidence gate is also bypassable while `strict_evidence=False`.
- Decision: retain as a learning/orchestration candidate, not an accepted self-expanding capability-admission mechanism.
- Full pin: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-ORCH-POLYMATH-MULTIAGENT-001`.
