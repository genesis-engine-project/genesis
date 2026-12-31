# GENESIS canonical contracts v0.1

**Implementation:** `genesis_contracts_v01.py`  
**Tests:** `test_genesis_contracts_v01.py`  
**Status:** foundational contracts are exercised by GENESIS Core v0.9 generic and media integration paths; full cross-subsystem contract freeze remains open.

## Canonical causal chain

`Intent → Authority → Planning → Execution → Events → Artifacts → Evidence → Independent Verification → Release`

This is a traceability model, not a mandatory temporal conveyor. Execution plans may branch and run in parallel; creative discovery and revision may loop.

## Explicit statuses

`PASS | FAIL | UNKNOWN | ABSENT | UNAVAILABLE | NOT_RUN | INCONCLUSIVE | BLOCKED | PARTIAL`

They are distinct epistemic/operational outcomes. They must not be collapsed into booleans or inferred from missing fields.

## Contract records

| Record | Required semantics |
|---|---|
| Intent | Versioned objective, required outputs, constraints, acceptance criteria and preferences |
| Authority Decision | Principal, role, decision, exact intent/action scope, validity interval, signature metadata and evidence |
| Plan | Selected capabilities, dependency graph, resource/risk envelope, assumptions and blocked gaps; execution DAG must be acyclic |
| Event | Run ID, contiguous sequence, actor, event type, timestamp, payload, previous hash and event hash |
| Execution | Execution/run IDs, intent and plan binding, status, time interval, attempts, worker invocations and event references |
| State | Snapshot ID, run, sequence, state hash, event-head hash and restore reference |
| Capability | Versioned worker capability, source and contract references, test evidence, independent verifier and admission decision |
| Run Manifest | Intent/plan/execution binding, event head, artifact hashes, evidence and authority references |
| Artifact | Stable ID, media/type, SHA-256, producer, input references, provenance and creation time |
| Evidence | Claim, subject reference and hash, method, verifier, observation time, raw evidence references, tool versions and status |
| Release | Exact artifact set, run and intent references, current independent evidence, valid authority and release verdict |
| Worker Candidate / Admission | Source and contract pins, test evidence, sandbox profile, independent verifier, scoped authority and admission verdict |

## Authority semantics

The v0.1 library now provides structural validators for Intent, Authority Decision, Plan DAG, Execution, State, Capability, Artifact, Evidence, Event, Run Manifest and Release, plus a fail-closed `authorize_intent` boundary. It requires an external authority policy and signature-verifier callback. It does **not** implement key management or a cryptographic signature algorithm. Without a verifier or policy, execution authorization is `UNAVAILABLE` or `BLOCKED`, never PASS.

A human approval string is not a signed authority decision. Existing runtime approval tokens are compatibility inputs, not canonical proof of authority.

## Decree semantics

`decree_verification_v01.py` separates a normative Decree from the identity/authority decision. It binds the exact intent, action, required scopes, issuer, policy version and validity interval. A trusted issuer policy and external signature-verifier callback are mandatory. DENY/PENDING, missing policy, stale scope, unavailable verifier and invalid signatures never produce PASS. The module verifies a decision; it does not execute the authorized action.

## Trusted key registry v0.1

**Implementation:** `trusted_keys_v01.py`
**Tests:** `test_trusted_keys_v01.py` (real Ed25519 end-to-end with a generated keypair; openssl-dependent tests skip when the binary is absent, the missing-tool path itself is fail-closed and always tested)

The registry is an append-only, hash-chained JSONL journal of key lifecycle events (`KEY_ADMITTED`, `KEY_REVOKED`); every load re-verifies the chain and a tampered registry is unusable. Admission validates that the key material parses and is Ed25519; expiry is a record property, revocation is an event, and both are checked at verification time. `signed_decree_bytes` defines the exact signed payload: `canonical_json` of the decree record without the `signature` field. Signature verification is real Ed25519 through the openssl command-line tool (external tool contract, the same dependency class as ffprobe for the witness); `decree_signature_verifier(registry)` is the drop-in `signature_verifier` for the Decree path above. Unknown, revoked or expired keys, a missing tool and failing verification never produce PASS. Honest boundary: this makes forged authority signatures cryptographically infeasible and the lifecycle tamper-evident; it does not establish who admits the first key (root-of-trust admission stays a human act recorded with provenance) and does not separate the verification domain from the execution domain — those remain open items of CAP-AUTH-001 and CAP-WITNESS-001.

## State reconstruction

`state_reconstruction_v01.py` replays the complete supplied event chain deterministically, validates the chain before projection, rejects malformed transitions and returns UNKNOWN for unsupported event kinds. It emits a canonical state hash and snapshot bound to the event head. An optional checkpoint can be compared, but it is a trust anchor only if stored/attested independently. Without one, the result explicitly reports ABSENT; replay alone cannot prove that the entire source history was not rewritten.

## Execution supervision and failover

`execution_supervisor_v01.py` authorizes retry only when the worker lease has expired and an independent verifier confirms NOT_EXECUTED for the exact execution, worker and attempt. The observation must be made after lease expiry and no later than the supervisor's current time. EXECUTED and UNKNOWN never authorize retry. The module evaluates a decision; it does not launch/kill processes and does not claim exactly-once side effects.

## Evidence semantics

A PASS evidence record must identify raw evidence and a verifier distinct from the producer. Evidence binds to the exact subject SHA-256. A changed subject hash makes prior evidence stale.

The validator checks record structure and independence identifiers; it does not prove that the method is sound, the verifier is honest, or the claim is true.

## Event and history semantics

The event hash chain detects accidental or partial modification when the chain head is trusted. The implementation explicitly reports `external_checkpoint: ABSENT`. A full-history rewrite remains possible without an independently held checkpoint.

## GENESIS Core v0.9 integration boundary

`genesis_core_v09.py` connects `Intent → Decree → Authority → Planning/DAG → Runtime → Hash-chained Events → Artifact Store → Independent Evidence → Witness → Release Gate`.

- Decree is mandatory and fail-closed; its scope covers release and every required output.
- Authority is checked separately; release requires explicit `execute` and `release` in the decision and policy.
- Runtime outputs are accepted only after worker state, output contract and artifact registration pass.
- The canonical journal is exclusive-created, append-only and fsyncs each event. State reconstruction requires Decree PASS as well as Authority PASS for RELEASE.
- The Witness independently recomputes event and artifact hashes. For media, it independently hashes the exact final file and runs ffprobe; it does not reuse the producer QA verdict.
- Evidence, Run Manifest, Release and State are persisted in an Evidence Bundle.
- Release requires an external checkpoint writer/verifier binding run ID, event head, state hash and manifest hash.

The media adapter is path-confined to a sandbox root but is not an OS process/network sandbox. Production mode is blocked while the pause is active. Automatic retries are disabled until independently verified `NOT_EXECUTED` evidence is integrated. Signature/key lifecycle and external checkpoint custody remain injected interfaces, not deployed services.

## Compatibility and migration

Worker admission v0.1 evaluates candidate evidence and fails closed without an external policy and signature verifier; it does not create workers or run their sandbox. Existing v0.5–v0.9 runtime records are not silently re-labelled as v0.1. Adapters must preserve source schema/version and map every source state to a canonical state. Unknown or unmappable states remain UNKNOWN/PARTIAL. Property-based and differential tests are required before contract freeze.


## Semantic Core v0.1

**Implementation:** `semantic_core_v01.py`  
**Tests:** `test_semantic_core_v01.py`

The Semantic Core preserves a trace from the exact canonical Intent through interpretation, assumptions, preserved constraints, claims, transformations and per-output artifact reviews. Claim provenance supports branching and merging; it is not forced into a universal production sequence. Provenance edges must still be causally ordered.

A semantic PASS requires an independent reviewer, evidence bound to the exact artifact digest, every required output reviewed, an Intent-rooted claim path, all mandatory constraints represented, and no unresolved contradictions or ambiguities. Changed artifact bytes invalidate the review. Missing assessment returns BLOCKED. The module checks the evidence and trace contract; it does not claim that meaning or truth can be certified by the producer or by this validator alone.

Core v0.9 integration exists as a conditional-mandatory gate (fact-sync 2027-01-01, matrix §8): when the canonical Intent declares `acceptance_criteria.semantic_review_required`, `genesis_core_v09.py` requires an independent semantic assessor and returns BLOCKED when it is unavailable (genesis_core_v09.py:578-580, :641-642; journal event `SEMANTIC_ASSESSMENT_REGISTERED`; tests test_genesis_core_v09.py:238, :249, :308). The module remains not a universal release gate: Intents without the semantic flag release without semantic review, and the validator still does not certify meaning or truth.

## Binary media identity versus registry-record identity

A binary media descriptor uses `artifact_id == sha256` to identify the exact media bytes. The DistributedStore separately assigns an `artifact_id` to the JSON envelope record containing that descriptor. These identifiers are intentionally different. QA evidence must attest the binary descriptor identity and digest; the release manifest records both the media `artifact_id` and the enclosing `record_id`. This prevents a valid media-content attestation from being rejected because it was compared with the wrapper-record identifier, while preserving traceability to the exact registry record.
