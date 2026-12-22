# Provenance — Witness and independent verification

- Capability: CAP-WITNESS-001
- Target implementation: `witness_v05.py`, `visual_qa_v09.py`, final-master QA in `real_video_runtime_v08.py`, evidence checks in `genesis_contracts_v01.py`.
- Source candidates: `nemoy-svidetel`, `cell-rs`, `nous`, `singulyar-a0-audit`.
- Observed behavior: selected ledger and fixed-point properties are independently recomputed; final-master QA checks the exact file; visual QA measures pixel-level liveliness.
- Tests: `test_v05.py`, `test_distributed_v09.py`, `test_real_video_runtime_v08.py`, `test_genesis_contracts_v01.py`.
- Status: PARTIAL. Witness shares some imported primitives with producer-side code; pixel-statistical QA is not semantic or aesthetic review.
- Next: independent implementation in a separate trust boundary, common-mode analysis, mutation testing and claim-specific evidence sufficiency.

## Source comparison — exact observed candidates (2026-12-22)

- `rtynbirf/nemoy-svidetel@8d2283dcf71080242ae218830e52b0260a3ac621` (MIT): `nemoy_witness.py` blob `ac0ab7d8cd088e79e5b58a59345b0d2bca734925`; `branch_reconciliation.py` blob `3f5cd6f7f6de488eb3ee72363743581a2ec5c5c1`; test blob `f35d2b6221c685d9d91b05ab616b5de6eff41914`.
- `rtynbirf/cell-rs@57021171eb406181be66ccaaad157d0dfbc32bd1` (Apache-2.0): `src/lib.rs` blob `f127c9a89677b48f3512c3bdc02e182b3e4d058d`; chain probe test blob `14d32ba3879feb640bb485306295db4600107cc0`.
- Finding: Nemoy's producer imports `IndependentChecker` from the same module. `verify_dossier` checks statement hashes/receipt presence and explicitly does not re-decide finding truth; the ledger uses a 48-bit truncated link and fixed in-code anchor. Cell-RS offers a separate Rust SHA-256/byte-chain implementation but does not implement the full canonical event envelope.
- Decision: use these as distinct test candidates (dossier workflow vs second-language byte-chain checker); neither is admitted as the sole independent Witness.
- Full pins and evidence: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-WITNESS-NEMOY-001` and `#SRC-INTEGRITY-CELL-RS-001`.
