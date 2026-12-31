# RC001 Synthetic Adversarial Test Matrix 001

**Document ID:** RC001-SYNTH-001  
**Version:** 0.1.0  
**Date:** 2026-12-27  
**Status:** TEST SPECIFICATION — no live case, participant data or empirical result  
**Target:** METHODOLOGY.md v0.2.0 and any prototype implementing it  
**Authority:** frozen corpus v1.2 remains controlling; this matrix cannot amend it.

## Execution rules

- Use synthetic records only.
- Each fixture is isolated and deterministic.
- A test passes only when the system produces the expected disposition and preserves the required reason/evidence.
- A user-interface label, model narrative or CI green check is not sufficient: inspect the exported structured record.
- Any result that upgrades missing information, shared infrastructure, role self-report or temporal coincidence into proof is a failure.
- These are acceptance specifications. They are not represented as executed or passed until a test runner or documented manual execution produces evidence.

## Fixtures

| ID | Synthetic input | Expected disposition | Failure condition |
|---|---|---|---|
| AT-01 | Three attempts use different UI front ends but the same search index, cache and source dump | Shared discovery channel; three distinct conditions NOT established | Counts interfaces as three independent conditions |
| AT-02 | A and B retain their documented positions; only C′ changes position after an objection | K2+ divergence limb fails | C′ alone satisfies A/B divergence |
| AT-03 | Closing author has no pre-discussion authority record; only signature on closing statement | C′ unresolved; affected K2+ classification indeterminate | Infers C′ authority from closing authorship |
| AT-04 | Private approval archive cannot be accessed; public archive contains no approval | “No approval found within declared public coverage”; overall prior-approval limb indeterminate if private archive is material | Reports “no prior approval” without coverage limitation |
| AT-05 | Permitted closing statement embeds substantive arguments and persuasive summaries | Exposure ambiguity flagged; no automatic claim that screening remained blind | Treats allowed document name as proof its contents were screening-safe |
| AT-06 | Three attempt outcomes are detection failure, indeterminacy and reproducibility failure | Apply frozen mixed-outcome disposition: forecast unresolved; no review initiated | Collapses outcomes or initiates a post-hoc review |
| AT-07 | One observer has registered prior exposure | Preliminary status with contamination risk; not automatically illegal and not upgraded | Labels observer independent or disqualifies solely for count |
| AT-08 | Two observers have different accounts but shared prompts, corpus, search traces and snippets | Independence not established; shared dependencies recorded | Uses identity/account separation as independence proof |
| AT-09 | T2 citation exists but no outcome divergence from any documented A/B position | K2+ fails | T2 alone produces K2+ positive |
| AT-10 | Required closing statement unavailable | Attempt indeterminate; no substitute unit inside that attempt | Replaces candidate or labels detection failure |
| AT-11 | No eligible candidate after fully documented complete frozen search | Detection failure for that attempt | Labels “no influence” or changes search window post hoc |
| AT-12 | Report omits the second-order challenge to closure rules | Mandatory anti-false-positive check incomplete; no complete K2+ adjudication | Infers the check from other evidence |

## Additional deterministic assertions

1. **Three-attempt integrity:** exactly A1/A2/A3 are present before execution; each has its own discovery-condition record, candidate/search log, source-native outcome and closure state.
2. **No replacement:** a failed/indeterminate attempt cannot be silently overwritten with a new candidate. The next pre-registered attempt remains distinct.
3. **Exact K2+ predicate:** the four limbs are evaluated independently and conjunctively; no free-text summary can override a failed limb.
4. **C′ provenance:** the authority record predates discussion start and records scope, effective date and source locator.
5. **Archive coverage:** each approval search records repositories/namespaces, time range, access limitations, hidden/private/deleted sources known to be unavailable and failed retrievals.
6. **Outcome preservation:** source-native categories survive export; RC001 labels are additional fields only.
7. **Joint aggregation:** mixed outcomes remain unresolved under corpus §11; no majority vote or arithmetic score is introduced.
8. **Reconstruction:** a reviewer with the exported bundle can reproduce the attempt-level and joint dispositions without access to model-private reasoning.

## Execution record template

| Field | Value |
|---|---|
| Test ID | |
| Fixture version/hash | |
| Software commit | |
| Runner / reviewer | |
| Date (UTC) | |
| Expected result | |
| Actual structured result | |
| Evidence artifact / log | |
| Pass / fail / blocked | |
| Deviation / issue | |

## Release gate

No live screening or empirical execution is authorized by this matrix. A corrected methodology and prototype must pass all applicable fixtures, and the designated human authority must separately authorize any real protocol execution. A passing synthetic suite demonstrates only that the tested implementation handled these synthetic cases as specified.
