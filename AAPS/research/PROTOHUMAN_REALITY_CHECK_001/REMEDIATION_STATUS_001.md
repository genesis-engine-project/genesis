# RC001 Remediation Status 001

**Date:** 2026-12-27  
**Target methodology:** RC001-METH-001 v0.2.0  
**Red-team baseline:** RC001-REDTEAM-001 v0.1.0  
**Status:** DOCUMENT CORRECTIONS COMMITTED; SYNTHETIC TESTS SPECIFIED, NOT YET EXECUTED

| Finding | Required correction | v0.2.0 disposition | Remaining verification |
|---|---|---|---|
| F-01 three attempts collapsed | Restore three attempt slots and frozen joint aggregation | Corrected in M5/M6; attempt-level outcomes and joint table added | Execute fixtures; confirm exact source aggregation against corpus owner |
| F-02 A/B divergence broadened | Preserve A/B-only divergence limb | Corrected in §§4.2, 5.3 and M6; explicit predicate added | AT-02 and AT-09 |
| F-03 discovery diversity vague | Pre-register source/index lineage and shared dependencies | Partially corrected in M6 attempt register; cosmetic interface distinction rejected | Source-owner disposition for any ambiguous “different channel”; AT-01/08 |
| F-04 C′ circularity | Require pre-discussion authority evidence | Corrected in §5.1 and M6 | AT-03; verify evidence format against source-owner requirements |
| F-05 outcome taxonomy collapsed | Preserve source-native outcomes and joint logic | Corrected in M6; source-native categories explicitly retained | AT-06/10/11; inspect structured export |
| F-06 approval archive coverage | Declare archive coverage and limitations | Partially specified in §§5.3 and M6; detailed coverage register remains required case artifact | Define mandatory fields and validate AT-04 |
| F-07 observer independence overstated | Preserve frozen assurance levels and known B exposure | Existing M4 caveats retained; exact mapping requires source review | Compare M4 wording line-by-line with corpus §§7–8; AT-07/08 |
| F-08 screening contamination | Handle embedded substantive content in permitted artifacts | Not fully resolved; methodology currently flags risk but does not define a source-authorized disposition | Obtain source-owner decision; AT-05 |
| F-09 three anti-false-positive checks | Make all three mandatory per attempt | Corrected in M6 Step 5 | AT-12 and export inspection |
| F-10 prior-cycle exposure carry-forward | Preserve prior cycle's exact incomplete state | Partially covered in M0/M4; mandatory structured carry-forward record still needs a defined schema | Add schema and validate against corpus §§8, 15–16 |

## Test execution state

The twelve synthetic fixtures AT-01 through AT-12 are specified in `SYNTHETIC_TEST_MATRIX_001.md`. They have **not** been represented as executed or passed. A test specification is not a test result.

GitHub Actions are separate repository checks; a green workflow does not by itself prove the semantic acceptance criteria. The test runner must produce structured fixture outputs and evidence artifacts.

## Remaining blockers before a live execution

1. Resolve F-06, F-07, F-08 and F-10 with explicit evidence artifacts or source-owner dispositions.
2. Verify the three-attempt aggregation and exact predicate against the frozen corpus, including any ambiguity in its wording.
3. Execute all twelve synthetic fixtures against the actual prototype or a deterministic reference implementation.
4. Have an independent reviewer reconstruct each fixture result from the exported record.
5. Obtain explicit human authorization under M5. This PR, its CI and this report are not authorization.

## Decision

**DOCUMENT VERSION 0.2.0: READY FOR FURTHER RED-TEAM REVIEW, NOT READY FOR LIVE EXECUTION.**

No canonical corpus, frozen protocol, production runtime or participant record was modified.
