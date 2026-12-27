# GENESIS Provenance Envelope v1 — Design Record

**Status:** design proposal; implementation not authorized by this document alone.
**Workstream:** GE-001d.1
**Execution scope:** synthetic validation only. No production workers, release action, freeze change, or `main` modification.

## 1. Problem statement

The current Discovery report computes a SHA-256 digest for the request and identifies the selected hypothesis. The current IntentSpec adapter carries Discovery and hypothesis identifiers, but not the request digest or a digest of the selected candidate. The canonical Intent contract validates the shape of `preferences`; it does not authenticate those identifiers or prove their relationship to a Discovery report.

A set of self-asserted hashes is not an authenticity mechanism. An actor able to rewrite every object can recompute every unkeyed digest. The envelope therefore separates **content integrity**, **relationship validation**, and **trust anchoring**.

## 2. Design principles

1. **No silent provenance:** if an Intent declares Discovery provenance, Core must validate it or fail closed. Legacy non-Discovery Intents remain governed by their existing contract.
2. **Content-addressed, not ID-trusting:** IDs are labels; immutable object digests establish exact content identity.
3. **Canonical bytes are specified:** hashes are computed over UTF-8 canonical JSON, recursively sorted keys, compact separators, Unicode preserved, and non-finite numbers rejected. The implementation must use one shared canonicalization function; no module-local variants.
4. **No self-reference:** the report digest excludes its own envelope/digest field. The envelope references a report-core digest; the envelope digest is computed over the envelope body with its digest/signature fields omitted.
5. **Explicit trust boundary:** SHA-256 detects accidental or partial mutation only when the expected digest is itself trusted. Authenticity requires a verified signature or an independently controlled immutable checkpoint.
6. **Fail closed:** missing, malformed, mismatched, stale, or unverifiable provenance yields BLOCKED/FAIL/HOLD; never a synthetic PASS.
7. **Independent witness:** evidence binds both the exact artifact digest and the provenance-envelope digest. A producer cannot self-issue independent verification.
8. **Versioned evolution:** schema and canonicalization versions are explicit. Unknown major versions are rejected.

## 3. Envelope v1 conceptual structure

```json
{
  "schema": "genesis.provenance-envelope",
  "schema_version": "1.0.0",
  "canonicalization": "GENESIS-CJSON-1",
  "envelope_id": "PE-<stable-id>",
  "run_id": "<core-run-id>",
  "created_at": "<RFC3339 timestamp>",
  "discovery": {
    "discovery_id": "<id>",
    "engine": "creative_discovery_v10",
    "request_sha256": "<64 lowercase hex>",
    "report_core_sha256": "<64 lowercase hex>",
    "selected_hypothesis_id": "<id>",
    "selected_hypothesis_sha256": "<64 lowercase hex>"
  },
  "intent": {
    "intent_id": "<id>",
    "intent_sha256": "<64 lowercase hex>"
  },
  "links": [
    {"from": "request", "to": "report", "relation": "input_to"},
    {"from": "report", "to": "hypothesis", "relation": "selected"},
    {"from": "hypothesis", "to": "intent", "relation": "compiled_as"}
  ],
  "trust": {
    "anchor_type": "signature | external_checkpoint",
    "key_id": "<trusted key identifier or checkpoint authority>",
    "signature_ref": "<detached signature reference>",
    "checkpoint_ref": "<independently retrievable checkpoint reference>"
  },
  "envelope_sha256": "<digest of canonical envelope body>"
}
```

This is a conceptual contract, not yet a committed JSON Schema. Fields that are mutually exclusive under `anchor_type` must be enforced by the eventual validator. Empty or placeholder trust references are not acceptable in an authenticated production envelope.

## 4. Hash domains and construction order

Define a single canonical serialization function `C(x)` and `H(domain, x) = SHA256(UTF8(domain || 0x00 || C(x)))`. Domain separation prevents a byte-identical object in one role from being confused with another role.

Construction order:

1. `request_sha256 = H("GENESIS:DISCOVERY:REQUEST:v1", request)`.
2. Build the report core without any self-digest or envelope field; `report_core_sha256 = H("GENESIS:DISCOVERY:REPORT:v1", report_core)`.
3. Extract the exact selected candidate from that report; `selected_hypothesis_sha256 = H("GENESIS:DISCOVERY:HYPOTHESIS:v1", candidate)`.
4. Build canonical Intent; `intent_sha256 = H("GENESIS:INTENT:v1", canonical_intent)`.
5. Build the envelope body referencing these four digests and explicit relationship edges.
6. `envelope_sha256 = H("GENESIS:PROVENANCE:ENVELOPE:v1", envelope_body)`.
7. Sign the envelope digest or submit it to an independently administered checkpoint. The signature/checkpoint is outside the hashed envelope body to avoid circularity.

The exact canonicalization implementation must be reconciled with `genesis_contracts_v01.canonical_json` before code is written. Do not silently introduce a second canonical JSON definition.

## 5. Core-boundary validation

The Core boundary must receive the canonical Intent and the envelope as separate inputs. Validation order:

1. Validate envelope schema/version and all required identifiers/digests.
2. Recompute the canonical Intent digest and compare it with `intent.intent_sha256`.
3. Verify that the envelope's intent ID equals the canonical Intent ID.
4. Recompute/verify request, report-core and selected-candidate digests from the supplied immutable provenance objects (or retrieve them by content address).
5. Verify the report actually names the selected candidate and the candidate is present in that report.
6. Verify Discovery IDs and Intent IDs agree across every link.
7. Verify the trust anchor using a configured trusted key/checkpoint verifier; caller-supplied booleans or keys from the same untrusted payload are not trust anchors.
8. Only after provenance validation may Decree and Authority authorize execution. Provenance validation does not replace either control.
9. Record the envelope digest in the run-start event, manifest, artifact provenance references and Witness evidence.
10. Witness independently verifies artifact digest **and** envelope digest before release evaluation.

Missing provenance on a Discovery-derived Intent is a hard failure. A caller must not be able to remove the envelope while retaining Discovery markers and thereby downgrade to a legacy Intent.

## 6. Threat model and mutation matrix

| Mutation | Expected detection |
|---|---|
| Replace discovery_id only | Cross-object ID/link mismatch |
| Replace hypothesis_id only | Selected-candidate mismatch |
| Change request and recompute its hash | Report digest / signed or checkpointed envelope mismatch |
| Swap candidate and recompute candidate hash | Report selection relation and trust-anchor mismatch |
| Change Intent and recompute its hash | Envelope signature/checkpoint mismatch |
| Recompute every unkeyed digest | Trust-anchor verification fails |
| Replay envelope in another run | run_id / nonce / expiry / one-time policy mismatch, as configured |
| Reuse stale Evidence | Artifact and envelope digest plus run identity mismatch |
| Substitute evidence for another artifact | Exact artifact digest mismatch |
| Remove envelope from Discovery Intent | Mandatory-provenance policy blocks downgrade |

## 7. Decisions still required before implementation

- **Trust authority:** identify who controls signing keys or checkpoint custody, key rotation/revocation, and recovery. No trust root is assumed by this design.
- **Replay policy:** define whether envelopes are single-run, time-bounded, or reusable for deterministic re-execution; define nonce/expiry semantics.
- **Object custody:** decide whether source objects are embedded, content-addressed in immutable storage, or both.
- **Canonicalization:** confirm compatibility with the repository's existing `canonical_json` behavior and freeze test vectors.
- **Compatibility:** identify all callers of `execute_genesis` and the migration policy for non-Discovery intents before changing its signature.

Until these decisions are resolved, the envelope may be tested with synthetic fixtures only. A test key controlled by the test itself proves mechanics, not production trust.

## 8. Acceptance criteria for GE-001d.1

- The schema separates content digests from authenticity evidence.
- Every digest has a named domain and deterministic construction order.
- Self-reference and hash-cycle ambiguities are eliminated.
- The Core boundary and fail-closed behavior are explicit.
- The design addresses full-history rewrite, hash recomputation, downgrade and replay.
- No production code, release path, or freeze state is changed by this design step.

**Verdict:** GE-001d.1 design record drafted. GE-001d remains OPEN; no security guarantee is claimed until implementation and adversarial tests pass.
