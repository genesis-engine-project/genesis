# Coverage map: Law of Integrity Preservation ↔ GENESIS target

**Date:** 2026-12-22  
**Target:** `genesis-engine-project/genesis`  
**Law text:** `docs/principles/LAW_OF_INTEGRITY_PRESERVATION_v1.0.md`  
**Status vocabulary:** separate Integrity / Identity / Continuity (never collapsed)

## Already present (partial operationalization)

| Law requirement | Existing artifact | Status |
|-----------------|-------------------|--------|
| Integrity ≠ immobility | Constitution §4; MCR §4 | PRESENT (summary) |
| Three independent outcomes | MCR v0.3.0 §4.1 | PRESENT |
| Fail-closed authority | Constitution §5; `genesis_contracts_v01.py` | PRESENT |
| Evidence binds exact hash | contracts, witness, admission | PRESENT |
| Criteria timeline / no retroactive rewrite | MCR §4.2 | PRESENT (stated) |
| Independent verifier ≠ producer | contracts, worker admission | PRESENT |
| Source baseline freeze | `SOURCE_BASELINE.md` | PRESENT (92-row freeze) |
| Review of the review | MCR domains 12; REVIEW_PACKAGE | PARTIAL |
| Explicit UNKNOWN/BLOCKED/PARTIAL | status vocabulary in contracts/registry | PRESENT |
| No circular self-certification | MCR methodological rules | PRESENT (stated) |

## Gaps relative to full law text (this session)

| Gap | Meaning | Disposition |
|-----|---------|-------------|
| Full formal law text not in-repo as versioned principle | Only short Constitution/MCR summaries | **ADDRESSED** by LAW_OF_INTEGRITY_PRESERVATION_v1.0.md |
| Explicit \(\mathcal{C}_J\), robust vs controlled invariance | Not machine-checked as math objects | OPEN — documentation only until model class chosen |
| Barrier certificates | Not used in runtime gates | OPEN — optional tool, not required |
| Hybrid continuous+discrete integrity proofs | Runtime is discrete/event-sourced | OPEN — event-chain checks cover discrete side only |
| Open-system boundary accounting | Environment I/O partially modeled | PARTIAL / UNKNOWN |
| Identity criterion for GENESIS-as-system | Not fully operationalized beyond lineage+baseline | OPEN |
| Continuity criterion separate from identity | Lineage docs exist; formal L criterion thin | PARTIAL |
| Distributed release QA subject binding | `test_distributed_v09` can REJECT on subject mismatch | OPEN bug/gap (observed FAIL) |
| Branch protection on private free plan | Platform limit | BLOCKED (GitHub Pro/Team) |

## Assessment rule for this repository

When assessing a GENESIS transformation under LAW-INTEGRITY-1.0.0, report the tuple:

`(Integrity, Identity, Continuity, interval, criteria_timeline, evidence_sufficiency, assessor, challenge_state)`

Do **not** emit a single aggregate PASS that hides a LOST identity or NOT_ESTABLISHED continuity.

## Session application (example)

| Object | Integrity | Identity | Continuity | Notes |
|--------|-----------|----------|------------|-------|
| SOURCE_BASELINE rows | PRESERVED (freeze) | PRESERVED (row ids) | ESTABLISHED (to rtynbirf snapshot moment) | Live rtynbirf HEAD drift does not rewrite baseline |
| PR #7 governance package | PARTIAL/UNKNOWN until human review + green required checks on final head | same repo identity intended | ESTABLISHED to plan v1.0 text | Not production release authority |
| Merge of audit PR #8 to main | PRESERVED (docs-only) | PRESERVED | ESTABLISHED | Explicit non-claims retained |



## Implementation update — 2026-12-23

| Law requirement | Target implementation / evidence | Status after this increment |
|---|---|---|
| Identity loss is not the same status as integrity violation | `integrity_model_v01.py`: `Finding.IDENTITY_LOST`; identity is evaluated over ordered history | IMPLEMENTED in finite-trace evaluator |
| Continuity failure is independent of identity | `Finding.CONTINUITY_NOT_ESTABLISHED`; regression tests allow identity PRESERVED while continuity is NOT_ESTABLISHED | IMPLEMENTED in finite-trace evaluator |
| Robust vs controlled invariance | `robustly_invariant` checks all enumerated disturbances/successors; `controlled_invariant` computes a finite-horizon winning set with control chosen from current state before disturbance | IMPLEMENTED for finite explicit-state models; infinite-horizon/general strategy proofs remain OPEN |
| All three dimensions must be regression-tested independently | `test_integrity_model_v01.py`: integrity violation with identity/continuity retained; identity loss with integrity retained; continuity failure with identity retained | IMPLEMENTED |
| Normative law, constitution and coverage map must trigger the same CI gate as executable checks | `.github/workflows/integrity-contracts.yml` now watches the law, coverage map, Constitution and document test; executes `test_integrity_law_document` | IMPLEMENTED; exact-head Actions result required |

### Remaining boundaries — explicitly not claimed complete

- The finite-trace evaluator does not prove unobserved trajectories, infinite-horizon invariance, or every possible environment disturbance.
- GENESIS's system-level identity criterion is not yet a complete operational specification. The evaluator's callback is a mechanism, not proof that the chosen GENESIS identity rule is correct.
- Continuity is evaluated by a separate endpoint relation; lineage evidence still needs complete source→target mapping and an independently reviewable criterion.
- Open-system boundary accounting, hybrid continuous/discrete proof coverage, external Witness custody and independent trust-domain separation remain PARTIAL / UNKNOWN as appropriate.
- The current implementation does not instantiate a general barrier-certificate solver. Such methods remain optional and model-dependent.
- No single aggregate PASS may override a failed or unknown dimension. This increment grants no production/release authority.

This update is additive. Earlier assessments and their criteria timelines are not rewritten.


## CI integrity correction — 2026-12-23

A review of the workflow found a real coverage asymmetry: normative law/coverage/Constitution changes triggered the pull-request workflow, but did not all trigger the push workflow. The push filter now watches the same four normative sources as the pull-request filter, and the workflow explicitly executes `test_integrity_law_document` after the executable model/registry tests.

A regression test in `test_integrity_law_document.py` now checks both trigger filters and the document-test command. This closes a configuration-drift gap; it does not establish that the hosted runner is currently healthy or that the exact-head run has passed.

**Verification status remains UNVERIFIED** until an exact-HEAD Actions run exposes completed steps and test results.


## Continuity-only predicate correction — 2026-12-23

Review of the executable evaluator found that conditions classified as `continuity_only` were being skipped in the transition loop and therefore never evaluated. They are now evaluated on each observed transition and recorded in separate `failed_continuity_conditions` / `unknown_continuity_conditions` evidence fields. Their failure cannot contaminate the Integrity status. A transition outside the declared model marks Continuity NOT ESTABLISHED when that scope is not covered.

Regression tests cover both a known continuity-only failure with Integrity still CONFIRMED and an unknown continuity-only predicate with Integrity still CONFIRMED. The separate endpoint continuity rule remains in force. This closes a specific implementation gap; it does not prove completeness of the GENESIS lineage criterion.
