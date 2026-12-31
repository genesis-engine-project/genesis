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


## Cross-artifact consistency audit (follow-up)

The v0.2.0 methodology correction exposed a second-order defect: the original README, prototype specification and roadmap still described a one-case/one-pilot lifecycle. That framing contradicted corpus §10.1 and the corrected METHODOLOGY.md.

**Correction committed in this follow-up:** README, PROTOTYPE_SPEC and ROADMAP now describe one three-attempt cycle, preserve A1–A3 as distinct attempt records, prohibit replacement, and require a separate joint disposition. PROTOTYPE_SPEC now defines Attempt and CycleDisposition records and 21 synthetic acceptance requirements. TEST_TRACEABILITY_MATRIX_001 maps the 12 adversarial fixtures to those requirements. This is a document alignment, not evidence that a prototype implements it.

**Additional blocker retained:** corpus §8.1–8.2 records B's prior exposure and explicitly states that B must not search, suggest domains or identify candidate discussions before A freezes selection. The upper assurance row involving B is unavailable. The prototype must preserve this known limitation and must not claim independent discovery or complete isnad from B. Human source-owner review remains required.

**Test mapping gap:** the 12 adversarial fixtures and the 14 original prototype acceptance tests are not yet a unified executable suite. A requirement-to-fixture traceability matrix and an actual deterministic runner are still absent. Synthetic tests remain NOT_RUN.


## Implementation follow-up — 2026-12-27

The synthetic reference module and unittest suite are now present in the PR branch. AT-10 and AT-11 were narrowed to avoid claims the implementation did not establish:

- AT-10 now tests retention of the declared source-native indeterminate outcome and rejection of replacement. It does not claim that a missing candidate identifier is itself the protocol's indeterminacy rule.
- AT-11 now tests only the frozen §11 mapping from three homogeneous detection-failure labels to selection-criterion review. It does not claim that a complete frozen search occurred. Search-boundary and exhaustion evidence remain a separate unresolved evidence/provenance requirement.
- A deterministic JSON serialize/deserialize round-trip test was added for the three-attempt synthetic aggregation result. This is a narrow synthetic replay test, not the complete M3/M7 reconstruction gate.

The full repository test workflow is running against the exact PR head after these changes. Until it completes successfully, fixture execution is not reported as passed. Even after CI success, the following remain unresolved and cannot be self-certified by the implementation author: source-owner interpretation of discovery-condition comparison; authentic source provenance and chronology; the correct decision boundary for mandatory anti-false-positive checks and screening; independent reconstruction by a reviewer outside the implementation chain; and explicit human authorization under M5.

**Current decision remains HOLD / NOT AUTHORIZED for live execution.**
