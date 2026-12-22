# Provenance — Orchestration and worker graph

- Capability: CAP-ORCH-001
- Target implementation: `planner_v06.py`, `distributed_v09.py`, read-only adapter `AAPS/integrations/commons_taskgraph_adapter.py`.
- Source candidates: `commons`, `task-graph-propagator`, `cell-swarm`.
- Observed behavior: planner builds a dependency DAG and schedules compatible tasks; distributed store leases tasks across processes; COMMONS adapter constructs a graph but does not execute it.
- Tests: `test_planner_v06.py`, `test_distributed_v09.py`, `AAPS/integrations/test_commons_taskgraph_adapter.py`.
- Status: PARTIAL. Worker discovery/admission and remote multi-host orchestration are not implemented.
- Next: compare graph semantics and resource locks under canonical contracts; preserve alternatives until differential tests settle them.
