# Provenance — Autonomous capability evolution

- Capability: CAP-EVOLUTION-001
- Target implementation: `operator_space_v06.py`, `creative_discovery_v10.py`.
- Source candidates: `polymath-gen`, `polymath-multiagent`, plus future worker-generation mechanisms.
- Observed behavior: rule-space candidates and creative hypotheses can be generated and evaluated against explicit tests/criteria.
- Tests: `test_v06.py`, `test_creative_discovery_v10.py`.
- Status: PARTIAL. This is not yet a full self-expansion cycle that discovers a missing runtime capability, builds a worker, sandboxes it, independently tests it and admits it to a trusted registry.
- Next: define the worker admission contract, sandbox/resource boundary, independent test harness and authority separation.
