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


## Per-capability migration passport pre-gate (2026-12-23)

- Added `capability_acceptance_v01.py` and `test_capability_acceptance_v01.py`.
- The evaluator requires exact source repository/commit/path and source blob pins; reviewed license evidence; original/target contract versions, digests and compatibility evidence; target commit and file digests; positive, negative, boundary, mutation and failure-injection test evidence; recovery evidence; exact runtime-use trace; independent verifier identity and exact target-digest binding; threat-model review; rollback evidence; and explicit known limitations.
- It returns `READY_FOR_INDEPENDENT_ACCEPTANCE` or `BLOCKED`. It never returns PASS/ADMITTED, never grants execution authority and never substitutes for signature verification or an independent acceptance decision.
- Eight regression tests cover complete passport readiness, missing recovery evidence, self-verification, digest mismatch, missing license/rollback review, attempted admission escalation, malformed/duplicate source pins and input immutability.
- CI runs this suite on relevant pull requests and pushes.
- Status: IMPLEMENTED IN BRANCH; exact-head CI pending. Existing capability statuses remain unchanged.
