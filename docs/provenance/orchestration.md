# Provenance — Orchestration and worker graph

- Capability: CAP-ORCH-001
- Target implementation: `planner_v06.py`, `distributed_v09.py`, read-only adapter `AAPS/integrations/commons_taskgraph_adapter.py`.
- Source candidates: `commons`, `task-graph-propagator`, `cell-swarm`.
- Observed behavior: planner builds a dependency DAG and schedules compatible tasks; distributed store leases tasks across processes; COMMONS adapter constructs a graph but does not execute it.
- Tests: `test_planner_v06.py`, `test_distributed_v09.py`, `AAPS/integrations/test_commons_taskgraph_adapter.py`.
- Status: PARTIAL. Worker discovery/admission and remote multi-host orchestration are not implemented.
- Next: compare graph semantics and resource locks under canonical contracts; preserve alternatives until differential tests settle them.

## Fourth source comparison batch (2026-12-22)

- `rtynbirf/polymath-multiagent@3420f225354d46ad7cdd1cc4ee6e08e528218e3f`: orchestrator blob `c4e3ba59d457136285b8157765dea2c386a51d66`; PID1 blob `000f7f1698e570ab620425aac67bdf2102b945c4`; tests `f0ffd5f98287949bc4b0aa795492ad7a915aaa56`.
- Orchestrator dispatches concurrently with `asyncio.gather`; an unhandled child exception can fail the aggregate. PID1 supervises coroutines with bounded one-for-one restart/backoff and quarantine, but does not supervise OS processes.
- The USE integration provides a useful evidence-promotion gate, but strict evidence mode defaults off; protected promotion can be bypassed unless strict mode is explicitly enabled.
- Decision: candidate for agent orchestration and evidence-store patterns; not accepted as autonomous worker admission or production runtime.
- Full pin: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-ORCH-POLYMATH-MULTIAGENT-001`.


## Worker evolution source-binding increment — v0.1

`worker_evolution_v01.py` now requires the trusted builder adapter to return `worker_source_sha256` equal to SHA-256 of the exact `source_bytes` independently tested and admitted. Missing or mismatched binding blocks activation before admission or registry mutation. The candidate-built journal event records both digests. Regression tests cover missing and mismatched bindings.

This is an explicit builder attestation boundary, not a proof that arbitrary Python callables are semantically equivalent to source bytes. The trusted builder must construct the runtime callable from those exact bytes (or produce a separately verifiable sandbox adapter); generated code remains subject to the existing isolated-worker boundary. Durable deployment and production authority remain absent.
