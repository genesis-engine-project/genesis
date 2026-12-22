# Provenance — Authority and Decree capability

- Capability: CAP-AUTH-001
- Target implementation: approval checks in `runtime_v06.py`, production requirements in `real_video_runtime_v08.py`, fail-closed boundary in `genesis_contracts_v01.py`.
- Source candidates: `polymath-os`, `commons`, `nous`.
- Observed behavior: runtime checks required approval identifiers; production intent requires screenplay and production authorization markers.
- Tests: `test_genesis_contracts_v01.py` covers scope, expiry, policy and verifier callback behavior with a test-only verifier.
- Status: PARTIAL. Legacy approval strings are not cryptographically authenticated. The v0.1 module intentionally requires an external policy and signature-verifier callback; it does not provide key management or signature cryptography.
- Next: compare source Decree contracts, implement a reviewed signature/key lifecycle, revocation and adversarial tests before enabling production use.

## Source comparison — exact observed candidate (2026-12-22)

- Source: `rtynbirf/polymath-os@19d9530faf1f89b2eeb0136f479d9845c3d5e7f8` (MIT; license blob `ae8a1a3ad283001bed28abc9682f0ede30bf8577`).
- Code: `runtime/src/decree_log.py` blob `a509466e1189590df91c77bd023e11d7d750c622`; `runtime/src/singulyar_runtime.py` blob `d367f627fb7021f5d5c82d9198af28528559796d`; integration test blob `43a993101c55bd052e0f50343f8717bdbf4ba32d`.
- Finding: Decree is checked before policy only when a log is attached. The source explicitly permits `set_decree_log(None)`; its test expects execution to CONFIRMED with no DecreeLog. This contradicts mandatory Decree verification in the target contract.
- Decision: candidate retained for comparison; direct adoption is BLOCKED until an adapter makes absent Decree state fail closed and negative tests prove the invariant.
- Full pin and evidence: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-DECREE-RUNTIME-001`.


## Core v0.9 execution and release enforcement

- `genesis_core_v09.execute_genesis` verifies Decree and Authority before planning or worker execution. Missing Decree and invalid Authority signature block before a worker can run.
- Decree scope covers `action:release` and every required output. Authority policy and decision must separately authorize `execute` and `release`; execution may finish while release remains HOLD if release scope is absent.
- Signature verification remains injected. Test fixtures use test-only verifier callbacks; no production key manager or signer trust root is claimed.
- Negative evidence: `test_genesis_core_v09.py` absent Decree, invalid signature and missing release-scope tests; CI [51164260858](https://github.com/genesis-engine-project/genesis/actions/runs/51164260858) — SUCCESS.
- Status: PARTIAL; production key lifecycle and external signer attestation remain ABSENT.


## Immutable verifier input boundary

`genesis_contracts_v01.authorize_intent` now detaches and canonically validates the authority decision before policy evaluation. The injected signature verifier receives a deep copy; if it mutates any signed decision field or extension field, authorization returns FAIL rather than accepting a verdict over a changed object. This protects the decision snapshot at the callback boundary; cryptographic key lifecycle and production signature verification remain external and explicitly incomplete.
