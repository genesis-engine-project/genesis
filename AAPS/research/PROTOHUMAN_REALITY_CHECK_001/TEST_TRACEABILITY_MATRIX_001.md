# RC001 Test Traceability Matrix 001

**Status:** SPECIFICATION ONLY — NOT RUN  
**Authority:** frozen Protohuman corpus v1.2; prototype spec is non-authoritative  
**Purpose:** link each synthetic adversarial fixture to prototype acceptance requirements and source rules.

| Adversarial fixture | Prototype acceptance test(s) | Frozen source anchor | Required observable evidence |
|---|---:|---|---|
| AT-01 shared index behind different interfaces | 4, 5, 19 | corpus §10.1 | A1–A3 lineage records show shared index/cache/dump; distinct conditions not established |
| AT-02 only C′ changes position | 9 | corpus §2.5 | Four K2+ limbs separately recorded; A/B divergence limb false |
| AT-03 C′ inferred from closing authorship | 9 | corpus §2.2 | No pre-discussion authority artifact; C′ unresolved |
| AT-04 incomplete approval archive | 9, 18 | corpus §2.5 | Coverage register; no-approval-within-coverage distinguished from indeterminate |
| AT-05 substantive arguments embedded in screening artifact | 13, 17 | corpus §§4–5 | Exposure/deviation record; no invented redaction or blind-screen claim |
| AT-06 mixed three-attempt outcomes | 3, 4, 7, 16 | corpus §§10–11 | Three source-native outcomes retained; joint disposition unresolved |
| AT-07 Observer B prior exposure | 10, 12 | corpus §§7–8 | Known B exposure visible; no independence upgrade |
| AT-08 shared observer tools/context | 4, 5, 10–12 | corpus §§7–8, 10.1 | Shared dependencies recorded; no independence proven |
| AT-09 T2 without A/B divergence | 9 | corpus §2.5 | K2+ false because limb 3 fails |
| AT-10 required closing statement unavailable | 6, 16 | corpus §§10.2–10.3 | Source-native indeterminacy retained; no replacement. The synthetic fixture does not independently establish why the required material is unavailable. |
| AT-11 homogeneous detection-failure mapping | 3, 4, 16 | corpus §§10.2–11 | Tests only the §11 mapping to selection-criterion review. It does NOT prove a complete frozen search; that requires separately verified pre-registration, boundary and exhaustion evidence. |
| AT-12 missing second-order challenge check | 18 | corpus §5.2 | Required check marked missing/unavailable; no complete adjudication |

## Mandatory cycle-level invariants

1. Exactly three attempt slots A1–A3 are pre-registered before execution.
2. Discovery-condition differences are evidenced before substantive outcome knowledge; unknown lineage is not independence.
3. Each attempt preserves its source-native outcome and cannot be replaced.
4. The §11 aggregation table is applied literally; mixed outcomes remain unresolved and do not initiate review.
5. The known Observer B exposure and §8.2 restrictions remain visible. B does not search, suggest domains or identify candidate discussions before A freezes selection.
6. C′ requires pre-discussion authority evidence; closing authorship alone is insufficient.
7. K2+ is evaluated as a four-limb conjunction. T1/T2 alone cannot produce a positive result.
8. No CI status, test label, hash chain or agent declaration establishes real-world identity, independence, completeness or empirical truth.

## Execution evidence contract

A test is **NOT_RUN** until a deterministic runner or documented manual procedure records:
- fixture identifier and immutable fixture hash;
- prototype commit and dependency versions;
- exact input bundle;
- normalized structured output;
- expected/actual comparison;
- logs and evidence artifact references;
- runner identity/role declaration and timestamp;
- PASS, FAIL, BLOCKED or NOT_RUN disposition;
- independent reconstruction result.

Do not convert missing logs into PASS. A green GitHub Actions workflow is not a substitute for fixture-level output.

## Current disposition

The fixture functions are implemented in `test_rc001_synthetic.py` and are executed only when the corresponding repository test workflow runs successfully. A test pass validates the synthetic function behavior, not authenticity/completeness of evidence, protocol fidelity, or real-world search completion. AT-10 and AT-11 have deliberately narrow claims as clarified above. No live screening, candidate search or participant contact is authorized.
