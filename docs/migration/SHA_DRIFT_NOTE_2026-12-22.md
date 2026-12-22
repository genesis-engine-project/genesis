# SHA DRIFT NOTE — 2026-12-22

**Type:** append-only observation  
**Does not rewrite:** `docs/migration/SOURCE_BASELINE.md`  
**Author context:** session audit against REPO systematization + live `rtynbirf` HEADs

## Layers

| Layer | Meaning |
|-------|---------|
| L0 REPO-sys | 10 priority SHAs recorded in the REPO systematization document (earlier freeze) |
| L1 SOURCE_BASELINE | 92-row freeze in this repository (`docs/migration/SOURCE_BASELINE.md`, moment 2026-12-22 18:51 UTC) |
| L2 live | Current default-branch HEAD on `rtynbirf/*` at audit time |

**Rule:** L1 is the authoritative migration freeze. L0 is historical context. L2 drift is expected and must not silently update L1.

## L0 → L1 (10 priority): all mismatch

| repository | L0 (REPO-sys) | L1 (SOURCE_BASELINE) |
|------------|---------------|----------------------|
| polymath-os | aadacbd29a04509e71194c76288daac963c61029 | 19d9530faf1f… |
| singulyar | 6adf289315330004cfcb8ddd2b022d869f95553d | 9aee4e116d8b0497e16d70a4c924dacc26cbee51 |
| commons | 5f0d1ebb1c3128fa9327c9fc98da3d55b58e87a8 | d3d5793de44cd19c13b1137465239102b4b814b8 |
| genesis-v05 | fa064e74d168beecfed1614256a07dd1f926143d | 3e8b99b89b499916337eedcd8e88d0e4cbcffb37 |
| nemoy-svidetel | 895cce12e09a31d99a92e71ad951a8e59c8d7f0b | 8d2283dcf710… |
| nous | 02bf56f43149a8305015e9bd7866d8da410daa22 | 9bc2144d262c… |
| runtime-protocol | 4e8ad4ff11f77fc5d962353e956d510af1d144d6 | 11c8c428504a49067ab93cd6900261cfaa3afa3f |
| cell-swarm | 7d1e082d512d6d3a30fa8a37ff6dfda07e34525f | 15652a21cc5d… |
| agryp | d42fc3111f35f2286ac9118d551f36c5ab8982d5 | 0a3bf9e1d624… |
| cell-rs | 343ca2b39e676820ecc15e1e15b71bdf933fabca | 57021171eb40… |

## L1 → L2 live sample (all DRIFT at audit)

Observed live default-branch SHAs differed from L1 for: genesis-v05, polymath-os, singulyar, commons, nemoy-svidetel, nous, runtime-protocol, cell-swarm, agryp, cell-rs, phoenix-engine, index, karta, meta.

Interpretation: source account continues to move; target freeze remains L1 until a new baseline version is deliberately published.

## Non-actions

- No rewrite of SOURCE_BASELINE rows
- No modification of `rtynbirf/*`
- No claim that L2 equals migrated content
