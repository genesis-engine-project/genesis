# Provenance — Runtime and recovery capability

- Capability: CAP-RUNTIME-001
- Target implementation: `runtime_v06.py`, `distributed_v09.py`.
- Source candidates: `polymath-os`, `singulyar`, `runtime-protocol`.
- Observed behavior: worker registry, DAG execution, artifact registration, retries, local persistence and shared-filesystem leases.
- Tests: `test_runtime_v06.py`, `test_distributed_v09.py`.
- Status: PARTIAL. Distributed module explicitly scopes coordination to multiple OS processes sharing one filesystem; multi-host deployment is not demonstrated.
- Next: source-level comparison, process-kill recovery, duplicate side-effect and fencing tests, then multi-host transport/store evaluation.

## Source comparison — exact observed candidate (2026-12-22)

- `rtynbirf/polymath-os@19d9530faf1f89b2eeb0136f479d9845c3d5e7f8`: runtime source blob `d367f627fb7021f5d5c82d9198af28528559796d`.
- The source runtime's state algebra and adapter semantics are valuable comparison points: UNKNOWN is distinct from ABSENT/UNAVAILABLE; CONFIRMED requires independent postcondition PASS; adapter failover is restricted to NotExecuted.
- The same source runtime's Decree gate is optional when no log is attached; therefore these runtime properties cannot be transplanted without preserving the target's mandatory authority/Decree invariant.
- The target production/runtime source `rtynbirf/genesis-v05@3e8b99b89b499916337eedcd8e88d0e4cbcffb37` is already represented by imported history; source files `intent_runtime_v08.py`, `runtime_v06.py`, and `genesis_pipeline_v07.py` are pinned in the source evidence register. Imported history does not itself close property acceptance.
- Full pins and evidence: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json`.
