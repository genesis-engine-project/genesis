# External Commitment Protocol v0.1 — Adversarial Audit

Status: audit findings; not a certification of RFC 3161 conformance.

## Scope

This audit covers `external_commitment_v01.py` and its integration in
`genesis_blinded_experiment_v01.py`. It distinguishes:
- digest/content binding;
- receipt authenticity;
- timestamp accuracy and TSA policy;
- durable independent custody.

## Findings

### F-01 — Trust-policy substitution (HIGH)

`TimestampAuthority` accepts an arbitrary `verify_receipt` callable. The
anchor stores neither a stable trust-policy identifier nor a digest of the
trust configuration. Verification accepts a caller-supplied authority again.
A different verifier can therefore be supplied later and may accept a receipt
that the original verifier would reject.

Required correction: define a versioned trust-policy object, pin its identifier
and configuration digest in the anchor, and require the verifier to match them.
The policy must identify trusted TSA certificate roots, allowed policy OIDs,
algorithm constraints, revocation behavior, and validation time semantics.
A caller-provided boolean callback alone is not an auditable trust policy.

### F-02 — No intrinsic RFC 3161 token validation (HIGH)

The module does not parse or validate an RFC 3161 TimeStampResp / CMS
SignedData token. It only delegates receipt acceptance to a callback returning
literal `True`. The current test fixture's `gen_time` string is synthetic
metadata, not cryptographic proof of time.

Required correction: implement or integrate a standards-conformant RFC 3161
validator that verifies CMS signature, message imprint algorithm and digest,
TSA certificate chain and EKU, policy OID, nonce when used, accuracy fields,
certificate validity and revocation according to an explicit policy.

### F-03 — Timestamp value is not checked by the protocol (HIGH)

The orchestrator records its own `external_anchor_recorded_at` after the
callback returns. It does not derive or validate event time from the signed
TSA token, nor check the token's signed generation time against protocol
constraints. Local wall-clock order is not external timestamp proof.

Required correction: extract the authenticated `genTime` from the verified
token; store it separately from local observation time; validate ordering and
allowed clock/accuracy bounds.

### F-04 — Receipt custody and transparency are not independent (MEDIUM)

The complete receipt is embedded in the same experiment package whose
hash-chain it protects. No independent append-only log, witness, or separately
retained root is required. An attacker able to replace the package can replace
the embedded receipt unless an external party retains and exposes the original
token or commitment.

Required correction: publish the commitment/root to independently controlled
durable storage or transparency log; retain retrieval locator, inclusion proof,
and independent witness evidence.

### F-05 — Replay and cross-context binding require explicit policy (MEDIUM)

The current commitment binds experiment ID, reviewer ID, blind assessment
digest, protocol digest and case digest. It does not itself specify a unique
nonce, environment/tenant, TSA policy identifier, or one-time experiment
lifecycle. Reuse and cross-environment semantics must be explicit.

Required correction: bind a cryptographically random experiment nonce,
environment/tenant identifier, schema version, TSA policy identifier and
commitment purpose/domain separator; enforce uniqueness where the deployment
requires one-time use.

## Security boundary that remains valid

The orchestration can fail closed when no authority is supplied or the
configured callback rejects the receipt. This is a useful control-flow
property. It does not, by itself, prove that the callback is honest, that the
TSA token is standards-valid, that the TSA clock is trustworthy, or that
independent custody exists.

## Acceptance gates before claiming external timestamp assurance

1. Stable, pinned and auditable TSA trust policy.
2. Real RFC 3161 response/token parsing and cryptographic verification.
3. Verified signed `genTime` and policy/accuracy checks.
4. Negative tests for wrong imprint, wrong nonce, wrong policy OID,
   untrusted/expired/revoked TSA certificate, invalid CMS signature,
   timestamp alteration, policy substitution and receipt replay.
5. Independent retention/transparency evidence and retrieval verification.
6. Integration tests prove reveal is blocked on every validation failure.
7. CI passes on the exact PR head.

Until these gates pass, describe the feature as **fail-closed integration with
an injected receipt validator**, not as a verified RFC 3161 timestamp service.
