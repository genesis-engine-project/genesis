# Provenance — Authority and Decree capability

- Capability: CAP-AUTH-001
- Target implementation: approval checks in `runtime_v06.py`, production requirements in `real_video_runtime_v08.py`, fail-closed boundary in `genesis_contracts_v01.py`.
- Source candidates: `polymath-os`, `commons`, `nous`.
- Observed behavior: runtime checks required approval identifiers; production intent requires screenplay and production authorization markers.
- Tests: `test_genesis_contracts_v01.py` covers scope, expiry, policy and verifier callback behavior with a test-only verifier.
- Status: PARTIAL. Legacy approval strings are not cryptographically authenticated. The v0.1 module intentionally requires an external policy and signature-verifier callback; it does not provide key management or signature cryptography.
- Next: compare source Decree contracts, implement a reviewed signature/key lifecycle, revocation and adversarial tests before enabling production use.
