# Provenance — Event journal and organism memory

- Capability: CAP-MEMORY-001
- Target implementation: JSONL journal and artifact snapshots in `runtime_v06.py`; SQLite WAL journal in `distributed_v09.py`; canonical event primitives in `genesis_contracts_v01.py`.
- Source candidates: `commons`, `nemoy-svidetel`.
- Observed behavior: append-style event recording and recovery metadata exist in the target.
- Tests: `test_runtime_v06.py`, `test_distributed_v09.py`, `test_genesis_contracts_v01.py`.
- Status: PARTIAL. There is no independent external checkpoint and no unified memory/event contract across all domains.
- Next: compare COMMONS blood/memory/resume semantics, prove replay after process interruption, add independently stored checkpoint and tamper/rewrite tests.

## Source comparison — exact observed candidate (2026-12-22)

- Source: `rtynbirf/commons@d3d5793de44cd19c13b1137465239102b4b814b8` (Apache-2.0; license blob `d645695673349e3947e8e5ae42332d0ac3164cd7`).
- Code pins: `blood/envelope.py` `bd0410a21a53188bc81664508767b8f0c987fc00`; `blood/journal.py` `37f7b11077cd88dd102c4760b21f6289222121e6`; `blood/resume.py` `21bfc6d35123cfb5a780b3356034ffca1c93aa4f`; tests `tests/test_blood_resume.py` `1a4f7668ad6d2e72e7b770c4723762e234e45f8b`.
- Finding: journal has idempotency, ordering and content links; optional external seal comparison detects tail truncation when the anchor is independently retained. Resume reports incomplete traces instead of inventing missing events.
- Boundary: old unchained records remain compatible; the external anchor is not held by the journal; envelope validation imports `jsonschema`. `brainstem/sandbox.py` records unverified hypotheses and is not an OS sandbox.
- Decision: candidate for differential tests and adapter design; no code copied and no runtime authority transferred. Existing target COMMONS TaskGraph integration remains read-only.
- Full pin and evidence: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-ORGANISM-COMMONS-001`.

## Second source comparison batch (2026-12-22)

- `rtynbirf/singulyar@9aee4e116d8b0497e16d70a4c924dacc26cbee51` SQLite ledger blob `12a91d3d89162f96e3b618a4e557cf2805cd7fa5`: WAL/FULL synchronous, transactional append and checkpoint comparison. The inspected tests exercise the in-memory ledger but do not import the SQLite implementation; its hash function is shared with the runtime module.
- `rtynbirf/nous@9bc2144d262ca291e53c082365397af53ae8f2b7` ledger blob `3b46af835d29981b89d79ccfc1a3080095e7455c`, tests blob `840ab87432ed3a67339bba51652f9d38b97d9cb6`: shell/Python canonical JSON SHA-256 chain with tamper/deletion tests. Its stated external anchor is Git history; signing is deferred.
- Decision: preserve both as differential candidates. Neither supplies independently trusted checkpoint custody by itself.
- Full pins: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-RUNTIME-SINGULAR-001` and `#SRC-LEDGER-NOUS-001`.

## Fourth source comparison batch (2026-12-22)

- `polymath-multiagent/projects/USE/prototype/use/core.py` blob `2b8691cb1dcb66a77a080f770082e0bb1a2e1ba6` contains a durable evidence/event store and content-addressed records; the associated promotion gate rejects caller-supplied evidence references.
- Boundary: strict evidence is opt-in by default, so the stronger promotion path can be bypassed unless the system configuration forces it.
- `polymath/pid1.py` supervises coroutine workers with bounded restarts and quarantine, but it does not create OS process boundaries.
- Full pin: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-ORCH-POLYMATH-MULTIAGENT-001`.
