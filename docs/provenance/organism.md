# Provenance — Event journal and organism memory

- Capability: CAP-MEMORY-001
- Target implementation: JSONL journal and artifact snapshots in `runtime_v06.py`; SQLite WAL journal in `distributed_v09.py`; canonical event primitives in `genesis_contracts_v01.py`.
- Source candidates: `commons`, `nemoy-svidetel`.
- Observed behavior: append-style event recording and recovery metadata exist in the target.
- Tests: `test_runtime_v06.py`, `test_distributed_v09.py`, `test_genesis_contracts_v01.py`.
- Status: PARTIAL. There is no independent external checkpoint and no unified memory/event contract across all domains.
- Next: compare COMMONS blood/memory/resume semantics, prove replay after process interruption, add independently stored checkpoint and tamper/rewrite tests.
