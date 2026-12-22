# GENESIS Release Policy v1.0

**Status:** BINDING operational policy for `genesis-engine-project/genesis`  
**Default:** **DENY release**  
**Principle:** one intention → one independently verified result; release is a separate authority act, not a side effect of merge or green CI.

## 1. What “release” means

Release = publication or activation of a GENESIS result outside the controlled workspace such that external consumers may treat it as authorized output (binary, media, model weights, API endpoint, production config, or signed attestation).

## 2. Default posture

| Action | Default |
|--------|---------|
| Merge to `main` | does **not** authorize release |
| Green CI | does **not** authorize release |
| Passing unit tests | do **not** authorize release |
| Presence of Constitution/MCR on branch | does **not** authorize release |
| Agent recommendation | does **not** authorize release |

**Only** an explicit release decision with scope, evidence, and authority may authorize release.

## 3. Mandatory preconditions (all required)

1. **Authority:** named principal + scoped decision + verifiable attestation; non-expired.
2. **Subject binding:** exact artifact digests (and provenance) listed in the decision.
3. **Independent verification:** PASS from a verifier distinct from the producer; binds same digests.
4. **Integrity assessment:** Integrity / Identity / Continuity reported **separately** under an adopted criteria version (see LAW-INTEGRITY-1.0.0); no single aggregate PASS may hide LOST identity or NOT_ESTABLISHED continuity.
5. **Rights / safety constraints:** any domain-specific gates (media rights, human sign-off) satisfied or explicitly waived by an authorized principal with recorded scope.
6. **Unpause:** if project/production status is PAUSED, a recorded unpause decision exists.

If any precondition is missing → status **BLOCKED** (fail-closed).

## 4. Forbidden paths

- Silent promotion of CI success to production
- Self-attestation by producer as sole evidence
- Retroactive authority after publication
- Rewriting SOURCE_BASELINE to invent provenance for a release

## 5. Unpause / authorize procedure

1. Open decision record under `docs/decisions/` with schema `genesis.release-decision.v1`.
2. Attach evidence digests and verifier IDs.
3. Record Integrity/Identity/Continuity tuple for the release subject interval.
4. Obtain required human authority sign-off.
5. Only then flip release status from DENY to scoped ALLOW for listed digests.

## 6. Document control

| Field | Value |
|-------|--------|
| Policy ID | REL-POL-1.0.0 |
| Amendment | new version + decision; no silent mid-flight change |
