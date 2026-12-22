# Provenance — Runtime and recovery capability

- Capability: CAP-RUNTIME-001
- Target implementation: `runtime_v06.py`, `distributed_v09.py`.
- Source candidates: `polymath-os`, `singulyar`, `runtime-protocol`.
- Observed behavior: worker registry, DAG execution, artifact registration, retries, local persistence and shared-filesystem leases.
- Tests: `test_runtime_v06.py`, `test_distributed_v09.py`.
- Status: PARTIAL. Distributed module explicitly scopes coordination to multiple OS processes sharing one filesystem; multi-host deployment is not demonstrated.
- Next: source-level comparison, process-kill recovery, duplicate side-effect and fencing tests, then multi-host transport/store evaluation.
