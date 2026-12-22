# Provenance — Witness and independent verification

- Capability: CAP-WITNESS-001
- Target implementation: `witness_v05.py`, `visual_qa_v09.py`, final-master QA in `real_video_runtime_v08.py`, evidence checks in `genesis_contracts_v01.py`.
- Source candidates: `nemoy-svidetel`, `cell-rs`, `nous`, `singulyar-a0-audit`.
- Observed behavior: selected ledger and fixed-point properties are independently recomputed; final-master QA checks the exact file; visual QA measures pixel-level liveliness.
- Tests: `test_v05.py`, `test_distributed_v09.py`, `test_real_video_runtime_v08.py`, `test_genesis_contracts_v01.py`.
- Status: PARTIAL. Witness shares some imported primitives with producer-side code; pixel-statistical QA is not semantic or aesthetic review.
- Next: independent implementation in a separate trust boundary, common-mode analysis, mutation testing and claim-specific evidence sufficiency.
