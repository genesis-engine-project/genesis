# Provenance — Intent and planning capability

- Capability: CAP-INTENT-001
- Target implementation: `planner_v06.py`, `intent_runtime_v08.py`, `genesis_contracts_v01.py`
- Target source revision: initial target base `17f416b3a39b514d9a970da1d962e770670af574ca4d8df2f7d55d4cfb4ace7c`; current changes are recorded in the PR branch.
- Source candidates: `polymath-os`, `singulyar`, `runtime-protocol`; no donor implementation is declared the winner.
- Observed behavior: intent schema is validated, a capability DAG is planned, workers execute, and required artifacts are checked.
- Tests: `test_planner_v06.py`, `test_intent_runtime_v08.py`, `test_genesis_contracts_v01.py`.
- Status: PARTIAL. Canonical contract integration and semantic interpretation are incomplete.
- Evidence boundary: plan construction and execution are distinct from proof that the intent was understood correctly.
- Next: differential contract tests against source candidates and semantic counterexamples.
