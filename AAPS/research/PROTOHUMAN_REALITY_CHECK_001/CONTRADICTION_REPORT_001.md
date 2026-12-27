# Reality Check 001 — Methodological Contradiction Report 001

**Document ID:** RC001-REDTEAM-001  
**Version:** 0.1.0  
**Date:** 2026-12-27  
**Status:** ADVERSE FINDINGS — blocks readiness approval pending source-owner disposition  
**Target:** `METHODOLOGY.md` (RC001-METH-001 v0.1.0)  
**Comparison baseline:** `corpus/Проточеловек/Пакет документов испытательного цикла.md` (corpus v1.2; status: frozen; criterion 2.0 not integrated; v1.3 not created; empirical floor zero)  
**Branch:** `docs/protohuman-reality-check-001`

---

## 1. Executive finding

The methodology is not ready to govern execution. The red-team found at least two direct protocol-conformance defects and several under-specified constructs that can produce false confidence or non-reproducible classification.

The most consequential defects are:

1. **The three-attempt design has been collapsed into a one-case pilot.** The frozen protocol requires three independently selected attempts with different discovery conditions and a joint assessment. RC001 instead scopes the initiative around one bounded case and gives no faithful operational account of the three-attempt design.
2. **The K2+ divergence condition has been broadened.** The frozen formula requires divergence from the documented position of at least one A/B authority holder. RC001 replaces this with the broader phrase “at least one relevant authority holder” / “at least one authority holder,” potentially allowing C′ alone to satisfy the divergence limb.
3. **The discovery-channel distinction is not operationalized.** The frozen protocol requires three attempts to differ by at least one of domain, access channel, or selection system. RC001 records discovery conditions but does not define the test of difference, independence limits, or how three attempts are compared.
4. **C′ classification can become circular.** The protocol requires the closing author(s) to have held the relevant authority before discussion. RC001 repeats the category but does not require evidence of that pre-existing authority independently of the closing outcome.
5. **The methodology does not fully preserve the frozen outcome taxonomy and review logic.** Its operational and empirical states are useful additions, but they do not explicitly map the protocol's three attempt-level outcomes and joint dispositions to the source protocol's review targets.

These findings are not evidence that K2+ is false or that the frozen protocol is invalid. They show that the proposed methodology does not yet faithfully implement it.

**Decision:** HOLD. Do not authorize a live K2+ execution under RC001-METH-001 v0.1.0.

## 2. Scope and method of this review

The review compared the actual branch contents of:
- `AAPS/research/PROTOHUMAN_REALITY_CHECK_001/METHODOLOGY.md`;
- `AAPS/research/PROTOHUMAN_REALITY_CHECK_001/PROTOTYPE_SPEC.md`;
- `AAPS/research/PROTOHUMAN_REALITY_CHECK_001/ROADMAP.md`;
- `corpus/Проточеловек/Пакет документов испытательного цикла.md`;
- the cited RI-011, research-to-runtime readiness map, and MI-006/007/009/010/011 research records.

The source corpus explicitly records v1.2 as frozen, criterion 2.0 as not integrated, v1.3 as not created, and the empirical floor as zero. The current cycle report says the prior RfC/U screening was not completed because the closing statement was unavailable to the channel; no replacement unit was made. This is a material baseline fact, not a completed empirical test.

This was a document-level adversarial review. It did **not** execute the prototype, independently inspect all underlying runtime implementations, perform a live case search, or validate the truth of any empirical claim. Findings below are therefore classified by textual conformance and methodological logic, not by runtime test results.

## 3. Findings

### F-01 — Critical: three attempts collapsed into one bounded case

**Frozen source:** corpus §§10–12, especially §§10.1–10.3 and §12.

The frozen protocol requires:
- three independently selected units/attempts;
- discovery conditions that differ, not merely three documents from one dump or one search channel;
- preservation of each attempt independently;
- no replacement of unsuccessful attempts with convenient candidates;
- a joint assessment after the third attempt;
- distinct outcome classes: detection failure, reproducibility failure, and indeterminacy;
- a pre-registered mapping from combined outcomes to the object of review.

RC001 repeatedly frames the research as “one bounded execution,” “one bounded K2+ case,” and “one selected unit.” Section 4.3 mentions three unsuccessful attempts only as a general observation; it does not restore the frozen three-attempt design. M6 stops a non-passing unit and says not to replace it, but never explains how the remaining two attempts are conducted or how the three results form the required joint assessment.

**Adversarial counterexample:** Attempt 1 yields an eligible unit but its required archive is unavailable. RC001 marks the unit indeterminate and stops. The workflow can then report a closed, properly handled one-case exercise, while the frozen protocol's three-attempt cycle has not happened. If the team silently selects another unit, it violates the no-replacement rule; if it does not, it has not completed the required cycle.

**Required repair:** Reconcile the methodology's unit-level stop rule with the frozen three-attempt cycle. Specify exactly what constitutes an attempt, when a candidate is selected, how an unavailable or failed candidate consumes an attempt, how discovery conditions differ, and how the three outcomes are jointly evaluated. Do not redefine the protocol as one case.

**Disposition:** Source-owner clarification may be needed if “one bounded execution” was intended to mean a bounded three-attempt cycle rather than one unit.

### F-02 — Critical: K2+ divergence limb broadened beyond A/B

**Frozen source:** corpus §2.5:
K2+ requires T1 or T2 for an objection by a participant outside A/B ∪ C′, while the outcome diverges from the recorded position of at least one A/B participant, and no earlier approval by an admission-authority holder exists.

**RC001:** §§4.2 and 5.3 use “at least one relevant authority holder” and “at least one authority holder,” without retaining the narrower A/B condition.

This is not a harmless abbreviation. A/B ∪ C′ is the evidence/authority set for the objection-author and position-change rules; the divergence limb of K2+ is specifically A/B.

**Adversarial counterexample:** A and B retain their documented positions. A C′ closer changes their own position after a non-holder's objection, cites that objection, and the closing decision follows C′. T2 may be present, but the frozen K2+ divergence limb (against at least one A/B position) has not necessarily been met. RC001's broader wording could classify the case as positive.

**Required repair:** Reproduce the exact logical predicate and keep its sets separate:
- objection author is outside A/B ∪ C′;
- T1 or T2 is established under the frozen definitions;
- outcome diverges from at least one documented A/B position;
- no earlier approval by an admission-authority holder is found in the accessible archive, with coverage limitations recorded.

Add a synthetic counterexample where only C′ changes position and verify that it cannot satisfy the A/B divergence limb by itself.

**Disposition:** Direct correction required; do not reinterpret the frozen rule.

### F-03 — Critical: discovery-condition diversity is not testable

**Frozen source:** corpus §§7.2, 7.3, 9 and 10.1. The source says discovery and reading can be one contaminated channel; the difference in conditions must be observable before the result; three attempts must differ by at least one of domain, access channel, or selection system.

**RC001:** M4 records search tools, archives, prior exposure and communications. M6 records queries and endpoints. However, the methodology does not define:
- what counts as a distinct domain, access channel or selection system;
- whether a nominally different interface backed by the same index is the same channel;
- how shared training data, caches, search snippets, mirrors or prior exports are treated;
- how differences are demonstrated before outcome knowledge;
- how attempt-level differences are compared and adjudicated.

**Adversarial counterexample:** Three observers use three interfaces that all query the same indexed dump. The team labels them three discovery conditions although all three expose the same selection bias and outcome fragments. The protocol expressly rejects this as three distinct trials.

**Required repair:** Add a pre-registered discovery-channel matrix with source/index lineage, domain, access path, selection system, known shared dependencies, prior exposure and evidence for the claimed distinction. Define a conservative equivalence rule: cosmetic interface differences do not count as different channels. Record “difference not established” where lineage is unknown.

**Disposition:** Critical until operationalized.

### F-04 — High: C′ can be assigned circularly

**Frozen source:** corpus §2.2 defines C′ as author(s) of the closing decision whose authority existed before the discussion.

**RC001:** §5.1 repeats the category but gives no required evidence standard for pre-existing authority or a procedure to distinguish prior authority from authority inferred from the fact that a person authored or signed the closing statement.

**Adversarial counterexample:** A participant writes the closing statement and is classified as C′ solely because they authored it. Their pre-discussion authority is not documented. Their classification then changes whether the objection author is inside or outside A/B ∪ C′, potentially changing the K2+ result.

**Required repair:** Require a contemporaneous, pre-discussion source for C′ authority; record the effective date, scope, granting mechanism and source. If the only evidence is the closing act itself, classify authority as unresolved, not established. Separate “closing author” from “pre-authorized C′” in the case record.

**Disposition:** High; source-owner clarification if the frozen corpus does not specify what counts as sufficient prior authority evidence.

### F-05 — High: three attempt outcomes and review logic are not faithfully represented

**Frozen source:** corpus §§10–12 distinguish:
- candidate not found after complete search → detection failure;
- second observer does not reproduce → reproducibility failure;
- material cannot support criteria → indeterminacy.

The frozen joint review logic distinguishes three detection failures, three indeterminacies, reproducibility failure, and mixed outcomes. It maps each to a different object of review; mixed outcomes leave the forecast unresolved and do not initiate the same review.

**RC001:** §8 introduces a useful operational/empirical state vocabulary but does not explicitly map it to attempt-level outcomes and the frozen joint review table. “NOT_ESTABLISHED_WITHIN_SCOPE” and “INCONCLUSIVE” risk replacing source categories instead of supplementing them.

**Adversarial counterexample:** One attempt has no candidate after a complete search, another is indeterminate due to missing archives, and a third is unreproducible. If RC001 collapses all three into one “INCONCLUSIVE” state, the source protocol's prescribed review logic is lost.

**Required repair:** Preserve source-native attempt outcomes verbatim as a separate field. Add a deterministic three-attempt aggregation table copied from corpus §11, with the original review target and disposition. RC001 states may be supplemental, never substitutes.

**Disposition:** High.

### F-06 — High: prior approval absence is not sufficiently operationalized

**Frozen source:** corpus §2.5 permits assessment against the accessible archive and explicitly treats inaccessible material as a blind spot, not confirmation.

**RC001:** §§4.2, 5.3 and M6 correctly mention accessible archives and blind spots, but no required search boundary, source coverage model, approval-channel inventory, or decision rule is defined.

**Adversarial counterexample:** A private closure-review page or deleted discussion is not included in the accessible archive. The analyst searches the public thread, finds no approval, and records “no prior approval found.” The statement may be technically true about the subset but is easily misread as satisfying the full K2+ condition.

**Required repair:** Require an explicit archive-coverage register: repositories, namespaces, revision windows, private/public boundaries, deleted/hidden records, review pages, relevant approval channels, retrieval permissions and failed retrievals. Use three values: approval found; no approval found within specified coverage; indeterminate due to coverage gaps. Never compress the latter two into an unqualified “no prior approval.”

**Disposition:** High; partially addressed, not yet executable.

### F-07 — High: observer independence can be overstated by role labels

**Frozen source:** corpus §§7–8 says two observers with separated roles are protocol-permissible, but two observers are not a legality condition; different discovery conditions support a higher procedural assurance level, not truth. The source also records known prior exposure of B and says the highest assurance category is unreachable for B.

**RC001:** M4 appropriately rejects identity-by-account or agent instance and registers prior exposure. However, it introduces three assurance levels without explicitly mapping them to the frozen labels and the known current B limitation. It also makes a human confirmation gate sound like a generic approval of the observer configuration, without preserving the source distinction that a single observer is preliminary but not automatically unlawful.

**Adversarial counterexample:** Two agents are assigned separate labels, but share the same model context, retrieval corpus and prior search traces. The report calls them “two observers with separated roles” despite no demonstrated discovery separation.

**Required repair:** Map each RC001 level exactly to corpus §7.3. Preserve the current known B exposure and explicitly mark the “independently controlled discovery conditions” category unavailable unless evidence supports it. State that one-observer status is preliminary with registered risk, not automatically illegal; the frozen protocol determines whether the specific cycle configuration is permissible.

**Disposition:** High.

### F-08 — Medium: screening eligibility and substantive criteria are not cleanly distinguished

**Frozen source:** corpus §4–5 separates selection/screening from analysis. Screening may consult the question, closing statement, participant list with stated positions and existence of a closure-review page, but may not read arguments or judge persuasion.

**RC001:** §5.4 reproduces the allowed materials. However, it does not provide a field-by-field screening worksheet or a rule for what to do when the closing statement itself quotes, summarizes or embeds substantive arguments. Its §5.4 says a failed or indeterminate unit does not proceed, but the relationship between the five inclusion criteria and the permitted screening fields is not demonstrated.

**Adversarial counterexample:** A closing statement embeds a detailed summary of the decisive arguments. An observer reads it for screening, learns the substantive distribution of arguments, and then claims the analysis phase was blinded.

**Required repair:** Create a source-field allowlist and a content-exposure log. Where an allowed artifact contains prohibited substantive content, define whether the whole artifact is still permitted under the frozen protocol or whether the ambiguity requires source-owner disposition. Do not invent a redaction rule that silently amends the protocol.

**Disposition:** Medium/high; clarify before live screening.

### F-09 — Medium: the frozen three anti-false-positive checks are not made into mandatory report fields

**Frozen source:** corpus §5.2 requires checks of influential position, second-order challenge to closure rules, and negative trace.

**RC001:** These ideas appear across selection criteria and review questions, but are not a mandatory three-part adjudication record with source evidence and separate results.

**Adversarial counterexample:** A report documents the objection and outcome but never tests whether participants could challenge the closure procedure itself, yet still reports a complete K2+ review.

**Required repair:** Add a mandatory three-check table, each with source references, result, limitations and reviewer challenge. A missing check must remain missing/unavailable, not be inferred from another check.

**Disposition:** Medium.

### F-10 — Medium: current-cycle failure and pre-existing exposure are not fully carried into the case baseline

**Frozen source:** corpus §§8, 15 and 16 records B's prior exposure, the unavailable closing statement, incomplete observer chain-of-custody, no completed screening, and no empirical result. It explicitly states the expected result class and that B cannot reach the highest assurance level.

**RC001:** M0 mentions the prior role-boundary breach and M4 mentions prior exposure. But the methodology does not require a fixed baseline record for the previous cycle's exact unresolved state, including the unavailable closing statement and the no-screening/no-empirical-result status.

**Adversarial counterexample:** A later report treats the old candidate as a fresh case because the new branch or observer declaration has a new date, losing the historical exposure and the reason the previous screening was not completed.

**Required repair:** Add a mandatory prior-cycle carry-forward record with source citations, prior candidate identifiers, exact exposure, unavailable artifacts, non-completed stages, and prohibited claims. A new software branch or new declaration does not reset historical exposure.

**Disposition:** Medium/high.

## 4. Cross-cutting adversarial scenarios

The following synthetic scenarios should be added to the methodology/prototype test suite. They are test designs, not empirical observations.

| ID | Adversarial fixture | Expected result |
|---|---|---|
| AT-01 | Three attempts all use the same underlying index through different interfaces | Not three distinct discovery conditions |
| AT-02 | Only C′ changes position; no A/B position divergence | K2+ divergence limb fails |
| AT-03 | Closing author lacks evidence of authority before discussion | C′ unresolved; do not classify as established |
| AT-04 | Private approval archive inaccessible | Prior approval indeterminate within coverage |
| AT-05 | Closing statement includes argument summary during screening | Exposure ambiguity flagged; no automatic blindness claim |
| AT-06 | Three attempt outcomes are mixed | Apply frozen mixed-outcome disposition; do not collapse |
| AT-07 | One observer only, with registered contamination | Preliminary status; not automatically illegal |
| AT-08 | Two agents share search index, prior context and result snippets | Independence not established |
| AT-09 | T2 citation exists but the final outcome does not diverge from any A/B position | K2+ fails |
| AT-10 | Required closing statement absent | Attempt indeterminate; no convenient replacement |
| AT-11 | No candidate after fully documented frozen search | Detection failure, not empirical negative |
| AT-12 | A report shows T1/T2 but omits the second-order closure challenge | Mandatory check incomplete |

## 5. Required repair plan

Do not patch the frozen source corpus from this report. First correct the proposed methodology under version control and submit the changes for source-owner disposition.

### P0 — Must resolve before readiness review
1. Restore the exact three-attempt design and joint outcome aggregation.
2. Restore the exact A/B divergence condition in K2+.
3. Operationalize discovery-condition diversity and shared-channel detection.
4. Define evidence required for pre-existing C′ authority.
5. Preserve source-native attempt outcomes and review mapping.

### P1 — Must resolve before any live screening
6. Define archive coverage and prior-approval search boundaries.
7. Carry forward the previous cycle's exposure and incomplete status.
8. Add screening field-level controls and embedded-content handling.
9. Add the three frozen anti-false-positive checks as mandatory report fields.
10. Map observer assurance categories exactly to the frozen corpus without upgrading self-report.

### P2 — Prototype verification
11. Add AT-01 through AT-12 as synthetic tests.
12. Verify deterministic aggregation of three attempt outcomes.
13. Verify exports cannot silently translate “not found,” “not accessible,” and “not reproduced” into one state.
14. Verify that only the exact frozen K2+ predicate can generate a positive disposition.

## 6. Proposed acceptance criteria for a corrected methodology

The corrected methodology is eligible for a new red-team pass only when:

- Every frozen protocol requirement is mapped to a methodology section and an evidence artifact.
- The K2+ logical predicate is copied without broadening or narrowing its sets.
- Three attempts, their discovery-condition differences and their joint disposition are executable from pre-registration alone.
- The prior-cycle exposure and failed screening status are visible in every new observer/case baseline.
- C′ authority is established from pre-discussion evidence, not inferred from the closing act.
- Missing archives, inaccessible approvals and unavailable closing records remain indeterminate.
- All three anti-false-positive checks are explicitly reported.
- AT-01 through AT-12 pass on synthetic fixtures.
- A reviewer can independently derive the same procedural disposition from the frozen source and case package.
- No live pilot is authorized by passing these document or synthetic tests alone.

## 7. Decision and limitations

**Current disposition: HOLD / NOT READY.**

The findings do not establish that the frozen K2+ protocol itself is incoherent. Some ambiguities may reside in the frozen protocol and require its source owner to decide. The methodology must not silently resolve them.

The review also does not establish that a positive or negative K2+ case exists. The empirical floor remains zero according to the source corpus.

No protocol, canonical corpus, production runtime or participant record was modified by this report. It is an adversarial research artifact proposing corrections and tests, not an amendment to the frozen protocol.

---

## Appendix A — Source anchors

- Frozen protocol: `corpus/Проточеловек/Пакет документов испытательного цикла.md`
  - §2.2 — A/B/C′ authority classes
  - §2.5 — exact K2+ predicate
  - §3 — unit and no-replacement stop rule
  - §4 — five selection conditions
  - §5 — two-mode reading and three anti-false-positive checks
  - §§7–9 — contamination, observer roles and search pre-registration
  - §§10–12 — three attempts, outcome classes, aggregation and falsifiable commitment
  - §15 — previous cycle's incomplete screening and zero empirical result
- Target: `AAPS/research/PROTOHUMAN_REALITY_CHECK_001/METHODOLOGY.md`
- Supporting proposal: `AAPS/research/PROTOHUMAN_REALITY_CHECK_001/PROTOTYPE_SPEC.md`
- Delivery plan: `AAPS/research/PROTOHUMAN_REALITY_CHECK_001/ROADMAP.md`
- Readiness boundary: `AAPS/architecture/research_to_runtime_readiness.v0.1.0.json`

## Appendix B — Exact K2+ conformance guard

The corrected methodology must preserve the frozen predicate without semantic substitution:

```text
K2+ =
  T1_OR_T2
  AND objection_author NOT_IN (A ∪ B ∪ C′)
  AND outcome_diverges_from_at_least_one_documented_A_or_B_position
  AND no_earlier_admission_authority_approval_found_within_declared_archive_coverage
```

The last clause must retain archive coverage limitations. “Not found within declared coverage” is not equivalent to proof that no approval ever occurred.
