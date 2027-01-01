# GENESIS Trust Chain Red-Team Review v0.1

**Review basis:** repository state at PR #195 head `7675ac5ed4798e41dada12d7b41fd37c1327a5c9b60287be66075b4396569418`, with follow-up verifier hardening at `55e19c9e033abe41e29bf72e32bf60d6c0cc130d7364c108640fdaf06c4d83a1` and regression test at `1027e3d7d4fff49b8f1f18a41db0b1c25021ceb1b89a30ae43313e75a74d03b3`.

**Purpose:** determine whether attacks 1–7 can cause a false PASS. This is a source-level and targeted local reproduction review, not a third-party cryptographic certification or proof of production deployment.

## Executive result

**The trust chain is not ready to issue an assurance PASS.** The Ed25519 implementation contained a malformed-point acceptance bug. A targeted forgery was reproduced against the code at `7675ac5`; the point decoder was hardened and a regression test added in the follow-up commits. Separately, the signed root-policy verifier is not wired into the timestamp-authority/anchor verification path. The current timestamp interface still delegates receipt authenticity to an injected boolean callback.

The follow-up verifier fix was checked locally against the RFC 8032 known-answer vector, wrong-message rejection, and the reproduced malformed-identity forgery. Those checks are not a substitute for the pending exact-HEAD CI run or a full independent Ed25519 audit.

## Attack matrix

| # | Attack | Result on inspected implementation | Evidence / boundary |
|---|---|---|---|
| 1 | Root-key substitution | **Not prevented by this API alone** | `verify_signed_trust_policy` accepts the root key and its purported out-of-band SHA-256 pin as call arguments. It compares them correctly, but does not provision or authenticate the pin. A caller able to replace both values can choose a new root. The pin must be fixed by a separate trusted configuration channel. |
| 2 | Signed TrustPolicy substitution | **Not end-to-end prevented** | The Ed25519 manifest verifier is a standalone function. `TimestampAuthority`, `anchor_commitment`, and `verify_anchor` do not invoke it. Anchor verification compares a supplied `TrustPolicy` object and digest, then delegates receipt validation to a callback. |
| 3 | Policy downgrade | **Not prevented** | The root-manifest function verifies a signature but has no minimum accepted version, monotonic sequence, expiry, or rollback state. A previously valid, older signed policy can be accepted if supplied with its valid signature and matching pin. |
| 4 | Old TSA certificate / receipt reuse | **Not comprehensively prevented** | Fingerprints are listed in policy, but the current module does not itself validate certificate validity, revocation, EKU, TSA policy OID, or authenticated generation time. The callback owns those decisions. Digest binding rejects a receipt for a different commitment only if the callback checks it. No durable one-time-use/replay registry is implemented; same-context replay is not independently ruled out. |
| 5 | TSA receipt substitution | **Can produce a false PASS with a permissive callback** | `verify_receipt` is an injected callable returning literal `True`; no RFC 3161/CMS token parser or cryptographic validator is implemented in this module. Synthetic receipts remain synthetic. |
| 6 | Commitment mutation after fixation | **Content binding exists, but depends on callback trust** | `verify_anchor` recomputes the canonical commitment digest and compares it with the anchor. A changed commitment is rejected when receipt verification genuinely authenticates that digest. The current callback contract does not itself guarantee that property. |
| 7 | Reveal without confirmation | **Control-flow gate exists; authenticity gate does not** | The experiment runner blocks when no timestamp authority is supplied and blocks when the callback rejects. A permissive or compromised callback can still approve a fabricated receipt, so this is not proof of an external timestamp. |

## Ed25519 defect found and follow-up

At `7675ac5`, point decoding accepted the non-canonical encoding `01 00…00 80` (the identity point with the sign bit set). The implementation represented its x-coordinate as `q`, which arithmetic then reduced modulo `q`. This bypassed the direct identity-point comparison. A forged signature using that malformed identity key and a zero scalar was accepted by `ed25519_verify`.

Follow-up changes:
- `55e19c9`: reject the non-canonical zero-x/sign-bit encoding and reject identity R as well as identity A.
- `1027e3d`: add a regression test for the exact forged-identity case.

Local targeted checks after the fix:
- RFC 8032 known-answer vector: PASS.
- Same signature over a different message: rejected.
- Reproduced non-canonical identity-key forgery: rejected.

**Remaining cryptographic caution:** this is a hand-written Ed25519 verifier. Passing these tests does not establish constant-time behavior, full RFC 8032 conformance, resistance to every malformed/small-order encoding, or suitability for production key custody. A well-reviewed, maintained implementation is preferable where the stdlib-only constraint can be reconsidered; otherwise the custom verifier needs a broader published test corpus and independent review.

## CI evidence and current status

At the original inspected head `7675ac5`, GitHub reported:
- `accountability`: success.
- `Research Case Contract`: failure.
- `full test suite`: failure.
- `GENESIS integrity contracts`, `AAPS GENESIS read-only integration`, and `А ПОЧЕМУ? — agent PR gate`: success.

The failing test was `test_policy_signature_and_external_pin`: the fixture reused the RFC 8032 empty-message signature to verify the canonical JSON payload `{}`. The verifier correctly rejected that signature. The fixture was corrected with a signature for the exact canonical payload in commit `fd33702`.

The verifier hardening and regression test followed in `55e19c9` and `1027e3d`. **No CI run or status was returned for the latest head `1027e3d` at the time this review was written. Do not carry earlier results forward to that head.**

## Required gates before any trust-chain PASS

1. Provision the root pin outside the application-controlled call path; authenticate the provisioning record and its custody.
2. Bind root identity, policy digest, policy version/sequence, expiry, and rollback state into the verifier used by `TimestampAuthority`.
3. Make `anchor_commitment` and `verify_anchor` consume the authenticated policy object rather than an arbitrary callback configuration.
4. Implement or integrate real RFC 3161/CMS validation: message imprint, signature, certificate chain, EKU, policy OID, nonce, validity/revocation, authenticated `genTime`, and accuracy.
5. Define certificate rotation and revocation semantics; reject expired/retired roots and stale policy versions.
6. Add unique nonce/domain/tenant binding and durable replay detection where one-time use is required.
7. Preserve the commitment and timestamp evidence outside the experiment package in independently controlled custody/transparency storage.
8. Add adversarial tests for all seven attacks, including permissive callback, old-policy rollback, certificate revocation/expiry, wrong imprint, wrong nonce, same-context receipt replay, and altered root-pin provisioning.
9. Obtain passing CI results for the exact current PR head; separately review the cryptographic implementation and deployment trust configuration.

Until these gates pass, the accurate claim is: **partial fail-closed orchestration with an injected receipt validator and a separately tested signed-policy verifier**. It is not a root-authenticated RFC 3161 trust chain.


## Implementation delta — root-policy wiring (2026-12-28)

The follow-up implementation now connects the previously standalone signed-policy verifier to the existing `TimestampAuthority` boundary:

- `TimestampAuthority` construction verifies the exact canonical `TrustPolicy` payload with `verify_signed_trust_policy`; an invalid signature or root-pin mismatch prevents authority construction.
- The root public-key fingerprint and policy-signature digest are carried into the external anchor and checked again by `verify_anchor`.
- Receipt metadata must identify a TSA certificate fingerprint listed by the root-signed policy before the configured receipt verifier is consulted.
- Contract tests cover valid policy binding, invalid root-policy signatures, policy substitution, anchor tampering, and an unlisted TSA certificate even when the injected callback returns `True`.

**What this closes:** the signed policy is no longer an unused helper; the timestamp authority and anchor verifier are bound to the policy verified at construction.

**What this does not close:** the root key and its purported out-of-band pin are still supplied by the deployment caller. Secure provisioning and custody of that pin remain external requirements. The receipt callback is still injected; this change does not implement RFC 3161/CMS parsing or independently verify the TSA signature, certificate chain, EKU, policy OID, nonce, authenticated generation time, accuracy, expiry, revocation, or durable replay state. A callback that lies about receipt validation remains a trust boundary. The tests use deterministic synthetic receipts and a test signing key; they are not production timestamp evidence.

Accordingly, the accurate status remains **root-policy-bound orchestration with an injected receipt verifier**, not a complete or independently authenticated RFC 3161 trust chain. Exact-HEAD CI and independent cryptographic review are still required.
