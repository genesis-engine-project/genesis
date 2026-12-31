# Implementation Contradiction 003 — Current-HEAD Verification

**Date:** 2026-12-27  
**Target PR:** #206  
**Implementation/tested HEAD:** `4d42ca0f04b4eb35ebb557ead7105b879cee24c50e5d15646f8015369f666a8d`  
**Documentation commit (PR HEAD after this report was added):** `9fe8e05161e818a62cd6125f418a521097ac2b21db3a54b75097e251bc8a2bc4`  
**Status:** CI PASS; static semantic blockers remain; no live protocol execution  
**Supersedes:** the stale target-SHA/CI snapshot in IMPLEMENTATION_CONTRADICTION_002.md. The six substantive findings in that report remain open unless explicitly resolved below.

## 1. Current repository evidence

At the implementation/tested HEAD, GitHub Actions reports all four PR workflows completed successfully. The report itself was then added in a documentation-only commit; no code or test files changed in that commit:

| Workflow | Run ID | Result |
|---|---:|---|
| А ПОЧЕМУ? — agent PR gate | 52113992538 | success |
| GENESIS integrity contracts | 52113992534 | success |
| accountability | 52113992595 | success |
| full test suite | 52113992559 | success |

The full-test-suite job completed its step “Run every test in the repository” successfully, followed by “Fail if the tests modified the repository”. The prior recorded full-suite output was 2,247 passed and 68 subtests passed; that count belongs to the earlier recorded run and is not asserted as the count for this HEAD unless the current run log is separately inspected.

These results establish repository CI success at this SHA. They do not establish that the research harness is a faithful executable translation of every frozen-protocol rule.

## 2. Static findings still open

The following findings from IMPLEMENTATION_CONTRADICTION_002 remain unresolved:

- **IC-02-01 — AT-10 mismatch:** the test title/fixture implies missing required material is evaluated, but the aggregation path does not inspect `candidate_id`. Do not add a candidate requirement unless the frozen source makes it normative; otherwise narrow the test to the behavior it actually verifies.
- **IC-02-02 — disconnected mandatory checks:** `assess_mandatory_checks` is not called by `evaluate_k2_plus` or `aggregate_attempts`. Its correct decision boundary (attempt-level or cycle-level) must be established from the frozen source before wiring it into adjudication.
- **IC-02-03 — caller-asserted evidence:** booleans such as `lineage_known`, `authority_precedes_discussion` and `archive_coverage_complete` do not validate evidence authenticity or temporal ordering. Current functions validate supplied declarations, not underlying sources.
- **IC-02-04 — discovery lineage:** distinct tuple labels do not prove genuinely independent upstream datasets/indexes/caches/selection systems. The harness must call this declared distinction, not verified independence.
- **IC-02-05 — screening gate disconnected:** `assess_screening_material` is not required by the end-to-end K2+ path. The source-owned decision boundary and allowed handling of substantive content in closing artifacts remain unresolved.
- **IC-02-06 — no end-to-end reconstruction:** tests do not yet create a complete three-attempt evidence bundle, apply all authorized gates in sequence, serialize/reload it, and independently reconstruct the result.

## 3. Corrections verified since the prior static review

The current code now:
- requires all three attempt slots A1/A2/A3 and preserves source-native outcome labels;
- rejects replacement attempts;
- requires pairwise-distinct declared discovery-condition signatures;
- treats unknown/missing lineage declarations as inconclusive;
- blocks cycle aggregation when discovery-condition distinction is not established;
- preserves the A/B-only divergence limb in the K2+ evaluator;
- retains the mixed-outcome unresolved disposition.

These are implementation behaviors over caller-supplied synthetic fields. They do not prove source lineage, authority, archive completeness or protocol fidelity.

## 4. Important semantic limit

The source says the three attempts must differ by at least one of domain, access channel or selection system. The implementation currently compares full three-field signatures pairwise. This is a conservative operationalization, not yet a source-owner-approved interpretation of “differ”. It must remain explicitly provisional until the exact pairwise/overall comparison rule is confirmed against the frozen corpus. A green test cannot settle a normative ambiguity.

Similarly, the synthetic harness is restricted by its accountability mandate to pure deterministic synthetic inputs. It must not be extended into real search, participant processing, identity/authority verification, live protocol execution, production runtime changes or CI-policy changes under this mandate.

## 5. Next work, in order

1. Re-read frozen corpus §§2.2, 2.5, 7–12 and 15–16 and produce a line-addressable requirement-to-function/test map.
2. Mark each rule as one of: exact source requirement, conservative implementation guard, unresolved interpretation, or out-of-scope claim.
3. Obtain source-owner disposition for discovery-condition comparison, mandatory anti-false-positive checks, screening clearance, evidence provenance and the exact joint aggregation mapping.
4. Only after those boundaries are settled, add a deterministic end-to-end synthetic bundle and round-trip/reconstruction test.
5. Re-run the full repository suite on the resulting exact HEAD and inspect the corresponding run log.
6. Keep live execution on HOLD until separately authorized by the human authority and all source-owned blockers are resolved.

## Decision

**CI: PASS at the recorded HEAD.**  
**Synthetic harness: useful reference implementation, but not protocol-faithful end-to-end verified.**  
**Live execution: NOT AUTHORIZED.**

No canonical corpus, production runtime, real participant record or live case was changed or processed.


## 6. Follow-up after the current static review

At PR HEAD `c12f4be57ef2ea08dd089cb64de041611c21dc63dce8b1a01863960f2fae1275`:

- AT-10 was corrected to test preservation of an explicitly declared indeterminate source-native outcome and rejection of replacement. The earlier implication that a missing `candidate_id` itself establishes indeterminacy was removed.
- AT-11 was narrowed to test only the §11 mapping from homogeneous detection-failure labels to selection-criterion review. It does not claim that a complete frozen search occurred.
- A deterministic JSON round-trip test was added for the synthetic three-attempt aggregation bundle. This is not a complete M3/M7 reconstruction test and does not apply all protocol gates.
- The traceability matrix and remediation status now state these narrower claims.

The full repository workflow has been triggered by the latest documentation update. Its result must be read from the exact latest HEAD before calling the branch green. No live search, screening, participant processing, or production mutation was performed.

## 7. Closure boundary

The implementation work that can be performed without making protocol-owner decisions has been advanced. The following are not engineering tasks that an implementation author may decide unilaterally: (a) whether the frozen phrase “differ by at least one” requires three pairwise-distinct signatures or another comparison; (b) the source-authorized decision boundary for mandatory anti-false-positive checks and screening clearance; (c) validation of real source authenticity, chronology and completeness; (d) independent reconstruction by a reviewer outside the implementation chain; and (e) named human authorization under M5.

Accordingly, PR #206 remains open and unmerged. **CI status is pending for the latest HEAD at the time of this update. Live protocol execution remains HOLD / NOT AUTHORIZED.**
