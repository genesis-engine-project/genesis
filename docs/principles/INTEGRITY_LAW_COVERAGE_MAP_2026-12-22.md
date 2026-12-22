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

