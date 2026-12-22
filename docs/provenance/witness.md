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

## Second source comparison batch (2026-12-22)

- `rtynbirf/nous@9bc2144d262ca291e53c082365397af53ae8f2b7` provides a full SHA-256 canonical-JSON evidence ledger and tests for tampering/deletion. The ledger states that Git history is its external anchor and signature is deferred.
- Decision: use as an independent-format differential test candidate; do not treat it as a trusted external checkpoint service or a complete semantic Witness.
- Full pins: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-LEDGER-NOUS-001`.


## Target-native independent Witness v0.1 (Core v0.9)

- Implementation: `independent_witness_v01.py`; integration: `genesis_core_v09.py`.
- It does not import the runtime's event-chain verifier. It recomputes canonical event hashes, validates sequence/previous-hash/run bindings, recomputes artifact record/content hashes and binds Evidence to the exact artifact.
- Media verification independently reads the exact final file, computes SHA-256 and invokes ffprobe to verify video/audio stream presence and duration. It does not reuse the producer's QA verdict.
- Tests: `test_genesis_core_v09.py`, `test_genesis_core_media_v09.py`; CI [51164260858](https://github.com/genesis-engine-project/genesis/actions/runs/51164260858) — SUCCESS.
- Status: PARTIAL. The verifier is a separate implementation but executes in the same process and trust domain. External checkpoint custody is an injected interface, not a deployed service. It verifies technical structure, not semantics, aesthetics, rights or editorial truth.

## Fourth source comparison batch (2026-12-22)

- `rtynbirf/factum@5c32ee69bdf30a92348491143008161dd9f9a91b`: `witness.py` blob `4c48f68d564ad76d2bf290941167df4c3ed84fe5`; tests blob `5419a81041bc617dcfe15575ae8aa30a98abe279`; scheduled workflow blob `26303f3378146d46814ed1112e125b34c815858b`. It observes repository/account health through GitHub APIs, but its chain is explicitly 12 hex characters and it does not verify media artifacts.
- `polymath-multiagent` USE witness ledger blob `1b09a727d108f1ded2b5c6a2ac1173d557029b16` mirrors the 12-hex Nemoy chain; it is not an independent release Witness.
- `lex-domus` ledger blob `a9a106f7e168f91257ca6f2dab790155159f8aaa` uses SHA-256 over data only; sequence/time/type/note/source metadata are not hashed, so metadata mutation is not detected by the chain.
- Decision: Factum is monitoring only; Lex-Domus is a claim-FSM candidate after full-record hashing; neither is admitted as release Witness.
- Full pins: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-WITNESS-FACTUM-001`, `#SRC-ORCH-POLYMATH-MULTIAGENT-001`, `#SRC-EVIDENCE-LEX-DOMUS-001`.


## Exact artifact identity in final-release Witness

`independent_witness_v01.py` now indexes PASS attestations by `artifact_id`, not only by content digest. Final release verification requires each manifest artifact to have one unique PASS evidence record binding the exact artifact ID, `artifact-integrity:<artifact_id>` claim, SHA-256, producer/verifier separation and the expected evidence identifier recomputed from run ID + artifact ID + digest + verifier ID. A matching digest from a different artifact identity is rejected. Input containers and manifest artifact references are validated before use.

Regression coverage: `test_independent_witness_v01.py` exercises artifact substitution, digest/claim mutation, self-verification and missing identity fields. This is still an in-process verifier; it does not create independent host custody or an external checkpoint service.


## Bounded visual evidence parsing

`visual_qa_v09.parse_ppm` bounds input bytes and pixel geometry, handles LF/CRLF header separators, and requires the exact RGB payload length. Sampling parameters reject booleans, non-finite rates and invalid frame counts before invoking FFmpeg. Frame luminance statistics use streaming moments rather than allocating a Python float per pixel. This is a resource-safety improvement, not semantic or aesthetic QA.


- The visual QA verifier hashes a private byte-for-byte snapshot and runs ffprobe/ffmpeg against that same snapshot. A source path replaced during verification cannot make the report hash one file while decoding another. A regression test mutates the original path between structural inspection and frame extraction and confirms the snapshot remains stable.

- Exact artifact-ID indexing applies specifically to `artifact-integrity:<artifact_id>` PASS attestations. Independent semantic-review evidence remains a separate claim class and is validated through its own intent/artifact binding; it is not incorrectly required to carry the artifact-integrity record shape.


## Integrity-law Witness gate alignment — 2026-12-23

The shared `.github/workflows/integrity-contracts.yml` gate now includes the independent Witness implementation and its regression suite in addition to the integrity model, criteria registry, execution-claim ledger, normative law and Constitution checks. Changes to `independent_witness_v01.py`, `test_independent_witness_v01.py` and this document trigger both push and pull-request verification.

Trust-boundary qualification: `verify_final_release` accepts a `checkpoint_verifier` callback. The callback is an integration seam, not proof by itself that the verifier runs in an independent host, holds an independently controlled key, or obtains the receipt from an independent service. A production deployment must bind that callback to an independently administered trust domain and externally held checkpoint receipt. If that custody cannot be demonstrated, the outcome remains PARTIAL/UNKNOWN; an in-process callback returning true must not be described as independent custody.

The CI wiring and its structural regression test establish that relevant source changes request these checks. They do not establish an independent infrastructure boundary or a successful hosted run.
