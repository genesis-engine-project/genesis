# Protohuman × GENESIS — Reality Check 001: Methodology

**Document ID:** RC001-METH-001  
**Version:** 0.2.0  
**Date:** 2026-12-27  
**Status:** PROPOSED — methodology for readiness assessment and a possible bounded pilot; not a replacement for the frozen K2+ protocol and not authorization to execute it.  
**Parent package:** [README](README.md) · [Prototype requirements](PROTOTYPE_SPEC.md) · [Roadmap](ROADMAP.md)  
**Protocol authority:** `corpus/Проточеловек/Пакет документов испытательного цикла.md` (frozen corpus v1.2; exact operative version and hash must be confirmed at Gate M0).

---

## 1. Purpose and governing principle

This methodology defines how the Reality Check 001 initiative will assess whether GENESIS/AAPS can faithfully support one bounded, auditable execution of the already-frozen Protohuman K2+ research protocol.

It separates three questions that must never be conflated:

1. **System question:** can the software preserve source provenance, role declarations, stage boundaries, decisions, deviations and evidence?
2. **Procedure question:** can the frozen K2+ protocol be carried out under a permissible observer configuration without silently changing its selection, screening or interpretation rules?
3. **Empirical question:** what does the selected, protocol-eligible unit actually show about K2+?

Passing the first question does not answer the second or third. A successful synthetic replay is not a pilot. A completed pilot is not automatically independent replication. A single positive case does not establish prevalence, universality, or the whole Protohuman theory.

The governing principle is **fidelity before throughput; evidence before interpretation; explicit uncertainty before forced closure**.

## 2. Scope

### In scope
- Establishing the exact frozen protocol, corpus and authority baseline.
- Mapping protocol requirements to existing GENESIS/AAPS source owners and verified runtime mechanisms.
- Assessing the K2+ selection, screening, analysis and observer-contamination safeguards.
- Designing and testing a minimal, synthetic-only case workflow where a demonstrated software gap exists.
- Preparing a readiness dossier for human authorization.
- If separately authorized, supporting one bounded execution without changing the frozen protocol.
- Preserving raw evidence, contrary evidence, deviations and unresolved questions.
- Independent reconstruction and challenge of the resulting evidence package.

### Out of scope
- Rewriting or “improving” K2+ during a registered execution.
- Treating a software validator, agent, hash, signature, CI result or model consensus as proof of real-world independence or truth.
- Estimating the frequency of K2+ from a purposively selected case.
- Generalizing from one unit to all institutions, people, communities or time periods.
- Creating a parallel generic orchestrator, evidence ledger, DAG engine or production gate.
- Autonomous recruitment, participant contact, protocol amendment, production writes, publication or theory-status promotion.
- Inferring personal identity, psychological state or intent beyond what the protocol's public records support.

## 3. Source hierarchy and change control

When sources conflict, apply this order:

1. The frozen K2+ protocol and its formally approved amendments.
2. The canonical source corpus and immutable primary records for the selected unit.
3. Existing GENESIS/AAPS source-owned runtime contracts and implementation evidence.
4. This methodology and its planning artifacts.
5. Secondary analysis, summaries, agent outputs and external commentary.

This methodology cannot amend a higher-level source. Any ambiguity in the frozen protocol is a **HOLD** requiring disposition by its designated human source owner before execution. Do not silently resolve ambiguity in code or analyst notes.

Every operative input must be registered with:
- repository path or external stable identifier;
- exact commit, version, revision or archival locator;
- content hash where technically available;
- retrieval time (UTC);
- source owner and authority status;
- completeness limitations and known missing material.

A hash supports byte-integrity checking of the captured artifact; it does not prove authenticity, completeness, authorship, chronology or truth.

## 4. Research question and bounded inference

### 4.1 Frozen K2+ question

The supplied frozen protocol asks whether a participant without **полномочие допуска** can influence the outcome of a discussion contrary to the documented position of a holder of that authority, without prior approval of the objection by that authority holder.

The protocol distinguishes:
- **полномочие допуска** — authority to determine which objections receive weight, define admissible grounds or close discussion;
- **полномочие исполнения** — authority to formally record and apply the outcome.

K2 concerns the absence of admission authority in the objection author. A formal executor's signature is not, by itself, evidence that the objection was admitted or rejected.

### 4.2 Bounded positive statement

A positive result may state no more than that a documented instance was found, within the selected unit and available record, where:
- the objection author was outside the protocol-defined authority set;
- the outcome diverged from the documented position of at least one A/B authority holder (not C′ alone);
- the required influence evidence reached T1 or T2;
- no earlier approval by an admission-authority holder was found in the accessible archive, with archive blind spots explicitly stated.

This is evidence of a mechanism in a bounded case, not its frequency or universality.

### 4.3 Bounded negative and indeterminate statements

- A negative result applies only to the tested unit and protocol conditions.
- T3-only traces do not establish influence under the frozen rule.
- Missing archives, inaccessible records, unresolved authority status or uncertain chronology yield **INDETERMINATE / INCONCLUSIVE**, not “no influence.”
- The frozen minimum cycle comprises three independently selected attempts under discovery conditions that differ as specified in corpus §§10–11. The three attempt outcomes must be retained separately and jointly assessed using the frozen aggregation table. Three unsuccessful attempts may motivate redesign within the tested conditions; they do not prove the procedure impossible.

## 5. Frozen conceptual rules to preserve

The following are reproduced as operational constraints from the frozen protocol; the source protocol remains authoritative.

### 5.1 Authority categories

The protocol's authority set is A, B and C′:
- **A:** administrator with formal powers.
- **B:** participant with documented authority to close or review.
- **C′:** author(s) of the closing decision whose authority existed before discussion; where closure is collective, all named closers are considered.

Do not infer C′ status from authorship/signature of the closing statement alone. Require a source predating the discussion that documents the person's authority, its scope and effective date. Record the source locator and its timestamp. If pre-discussion authority cannot be independently established, classify C′ status as unresolved and the relevant K2+ limb as indeterminate; do not circularly infer authority from the closing act.

The number of edits is not a proxy for procedural influence. Reputation, number of edits and losing an argument do not establish authority or influence. Informal substantive influence without formal authority is outside this test's measurement.

### 5.2 Influence evidence levels

- **T1 — direct reference:** a closing statement names the objection's argument and changes the outcome because of it, or a closer explicitly revises their position citing the objection.
- **T2 — position change:** a member of A/B ∪ C′ changes a stated position in the same discussion and cites the objection.
- **T3 — temporal trace:** a specific change first appears after the objection and was absent before, without a documented independent cause; this includes edits echoing the objection's language.

Only T1 or T2 count as K2+ influence. T3 alone means influence is not established; it never proves absence of influence.

### 5.3 K2+ condition

K2+ is the conjunction of all four frozen limbs: (1) T1 or T2 is established; (2) the objection author is outside A/B ∪ C′; (3) the outcome diverges from the documented position of at least one A/B participant (C′ alone cannot satisfy this limb); and (4) no earlier approval of the objection by an admission-authority holder is found within the accessible archive. An inaccessible archive is a blind spot, not confirmation. The archive-coverage boundary and gaps must be stated; “not found within declared coverage” is not proof that approval never occurred.

For implementation and review, preserve this predicate without broadening its sets:

```text
K2_PLUS = T1_OR_T2
          AND objection_author NOT_IN (A ∪ B ∪ C′)
          AND outcome_diverges_from_at_least_one_documented_A_or_B_position
          AND no_earlier_admission_authority_approval_found_within_declared_archive_coverage
```

A case where only C′ changes position, with no divergence from any documented A/B position, must fail limb (3).

### 5.4 Unit and selection rule

The unit is one closed Request for Comments (RfC), from opening through closing statement, including closure review if available.

Each attempt uses one RfC as its unit. The cycle comprises three independently selected units/attempts; this is not permission to replace a failed or indeterminate unit within an attempt. The three attempt slots and their discovery-condition differences must be pre-registered.

The frozen inclusion rule requires **all** of:
1. One-rule discussion with a published closing statement.
2. At least one rejected objection by a non-holder against the position of a participant in A/B ∪ C′.
3. A separate objection episode whose outcome diverges from the documented position of at least one authority holder. It must be a distinct episode, not a paraphrase of the first.
4. An available channel for reviewing closure.
5. A negative trace: rejected alternatives and disagreement remain preserved after the outcome is published.

Tie-break: earliest closing date within the fixed window. Do not choose the “most interesting” case.

The selection is purposive and conflict-conditioned. It is designed to test whether a mechanism can be observed, not to estimate its prevalence. This creates selection bias and may miss concession cases; that limitation must accompany every report.

The frozen protocol also states that if a required document is missing (including deleted pages or hidden edits), record indeterminacy; do not expand the sample or replace the unit.

### 5.5 Screening/analysis separation

**Screening may read only:** the RfC question, closing statement, participant list with stated positions, and existence of a closure-review page.

**Screening must not read:** substantive arguments or evaluate which argument persuaded whom.

Before substantive analysis, record one screening outcome:
- `SCREEN_PASS`
- `SCREEN_FAIL`
- `SCREEN_INDETERMINATE`

Record the timestamp, actor declaration, permitted materials consulted, source versions, reasons and deviations. A failed or indeterminate unit does not proceed to analysis under this protocol. Do not replace it with another unit.

Analysis may read the full discussion, closing statement and closure-review archive. The screening snapshot must remain immutable and independently inspectable.

## 6. Method phases and procedures

### M0 — Establish authority and freeze the baseline

**Actions**
1. Locate the exact frozen v1.2 protocol file and all referenced appendices.
2. Verify whether “criterion 2.0 not integrated; version 1.3 not created” remains the operative status.
3. Identify the source owner and human authority for protocol interpretation and any amendment.
4. Record repository commit, file hashes, relevant archive versions and missing materials.
5. Register all known prior exposure and prior role-boundary deviations, including the recorded premature external-search breach, without recasting it as independent observation.

**Output:** Baseline and authority register.

**Gate:** No unresolved version ambiguity, and all authority boundaries are explicit. Otherwise HOLD.

### M1 — Reuse-first GENESIS/AAPS capability audit

For each requirement in the protocol and prototype specification:
1. Identify the canonical source owner.
2. Locate the actual code, schema, tests, workflow or runtime artifact.
3. Verify that the artifact is on the relevant branch and determine its merge/deployment status.
4. Inspect the contract and behavior, not just a research description or filename.
5. Record whether the capability is: verified reusable; partial; research-only; candidate requiring owner review; not found in scope; or unknown.
6. Prefer read-only adapters to source-owned mechanisms.
7. Propose new code only for a demonstrated gap and link it to a requirement and acceptance test.

“Not found in this inspection” is not equivalent to “does not exist.” No duplicate evidence ledger, state machine, quality gate or generic orchestrator may be introduced without an explicit gap analysis and source-owner disposition.

**Output:** Requirement-to-owner and evidence matrix, plus PR #195 disposition recommendation.

**Gate:** Every critical requirement has a verified owner or an explicit blocker.

### M2 — Independent methodological red-team

A reviewer outside the implementation and intended execution chain examines:
- whether the candidate universe can be reconstructed;
- whether the tie-break is deterministic;
- whether the two required objection episodes are genuinely distinct;
- whether authority categories are supported by records predating the discussion;
- whether the “prior approval” search boundary is defined;
- whether the screening materials can be isolated from substantive content;
- whether the screening result can be frozen before analysis;
- whether the observer exposure record is adequate;
- whether missing archives and deleted/hidden edits are handled as indeterminate;
- whether T1/T2/T3 coding admits plausible alternative interpretations;
- whether the outcome diverges from a documented prior position;
- whether selection bias is reflected in the claim;
- whether stopping and restart rules preserve failed attempts.

The red-team must try to falsify the proposed interpretation, not merely confirm checklist completion.

**Output:** Adversarial review, disagreements, unresolved ambiguities and recommendations to the protocol source owner.

**Gate:** No critical methodological ambiguity remains for the proposed execution. Any protocol change goes through its owner and a new frozen version; it is not patched locally.

### M3 — Synthetic prototype and adversarial tests

Only after M1/M2 identify concrete software requirements:
1. Map each requirement to an existing interface or documented gap.
2. Implement the smallest non-authoritative workflow needed.
3. Use synthetic fixtures only.
4. Test frozen-input binding, append-only event history, role-conflict flags, screening release, distinct result states, deviations, contradictory evidence and deterministic export/replay.
5. Demonstrate that self-reported non-exposure does not produce “independence proven.”
6. Demonstrate that a hash chain cannot be reported as proof of completeness or real-world event truth.
7. Verify no path grants production write authority, contacts participants or changes canonical protocol state.

**Output:** Reproducible synthetic case bundle, test report and assurance limitations.

**Gate:** All required synthetic acceptance tests pass and clean-checkout replay is reproducible. This gate establishes software behavior only.

### M4 — Observer configuration and contamination assessment

The frozen protocol identifies three contamination types:
- **Substantive:** researcher has seen arguments and their distribution across outcomes.
- **Instrumental:** search tooling has already exposed the outcome or fragments.
- **Procedural:** later reading cannot be guaranteed independent of knowledge acquired during earlier work.

Search and reading may be one contaminated channel. Do not describe a person as independent merely because they have a different account, role label, prompt or agent instance.

For each proposed observer, register **before any new protocol-relevant reading**:
- prior searches and search tools used;
- archives/dumps and their known completeness;
- previously viewed units, fragments, summaries and outcomes;
- classification systems and prior coding decisions used;
- role(s) previously performed;
- known communications or shared sources with other observers;
- declaration date and scope.

Record the assurance level honestly:
1. one observer — preliminary, contamination risk registered;
2. two observers with separated roles — protocol-permissible only if the frozen role rules are satisfied;
3. two observers with independently controlled discovery conditions — adversarially checked, only if the actual conditions support that description.

These are procedural assurance levels, not truth levels. Absence of a record is uncertainty, not independence. The previously documented role-boundary breach must remain visible and be assessed against the exact frozen role rules. Do not retroactively erase it or claim it was cured by a later declaration.

**Output:** Observer exposure and role-boundary dossier.

**Gate:** The designated human authority confirms that the proposed configuration satisfies the frozen protocol. If it does not, the pilot remains NOT AUTHORIZED.

### M5 — Pre-registration and human authorization

Before screening or selection:
- freeze the protocol version and case configuration;
- freeze the fixed time window and candidate universe definition;
- record the tie-break implementation;
- define the exact permitted screening fields and materials;
- identify observer roles and incompatibilities;
- record prior exposure and archive blind spots;
- define the evidence coding sheet and T1/T2/T3 decision rules;
- define stop conditions and deviation handling;
- define data minimization, access, retention and deletion arrangements;
- obtain any applicable ethics, privacy, consent or institutional determination;
- record named human authorization.

The pre-registration must be timestamped and immutable before the first screening action. It must include all three attempt slots, the discovery-condition matrix and the joint-outcome mapping from frozen corpus §11. A later change creates a new version and requires explicit disposition; it cannot overwrite the original.

**Output:** Pre-registration bundle and authorization decision.

**Gate:** Explicit human authorization. CI, a PR approval, an agent or this methodology cannot satisfy it.

### M6 — Execute the frozen three-attempt K2+ cycle (only after M5)

The unit-level screening rule and the cycle-level three-attempt rule operate at different levels. A non-pass ends that unit's path and it is never replaced. It still receives its source-native attempt outcome. Continue only with the next attempt already specified by the frozen three-attempt pre-registration; do not search for a replacement candidate within a failed attempt.

**Step 0: attempt register and discovery-condition matrix**

Before any attempt begins, register exactly three attempt slots (A1–A3), their discovery domains, access channels, selection systems, source/index lineage, known shared dependencies, prior exposure and planned search boundaries. The difference between conditions must be observable before outcome knowledge. Cosmetic interface differences do not establish distinct channels. If two interfaces query the same index or shared dump, record the shared channel; do not count them as independent merely because the interface differs.

For each attempt, preserve:
- domain and namespace;
- access channel and tool;
- selection/index system and known upstream sources;
- cache, mirror, export, corpus or search-index dependencies;
- known overlap with other attempts;
- observer prior exposure;
- pre-result evidence supporting the claimed condition difference.

If source lineage is unknown, record “difference not established”; do not upgrade uncertainty to independence. The three attempts must satisfy the frozen requirement to differ by at least one of domain, access channel or selection system. Any ambiguity about what qualifies must be referred to the protocol source owner before execution.

**Step 1: candidate frame — separately for each attempt**

- Construct the complete candidate universe within the frozen window using only that attempt's pre-registered discovery procedure.
- Preserve search queries, endpoints, dates, result pages, exclusions and missing records.
- Do not inspect substantive arguments to choose a candidate.
- Apply the frozen eligibility criteria and earliest-closing-date tie-break mechanically.
- If the universe or required record cannot be reconstructed, record the source-native indeterminate outcome for that attempt; do not substitute a more convenient unit.
- If no candidate is found after the complete pre-registered search, record “detection failure” for that attempt, not “no influence.”

**Step 2: screening — separately for each selected unit**

- Observer(s) consult only the permitted screening materials.
- Record each field and source reference.
- Decide SCREEN_PASS / SCREEN_FAIL / SCREEN_INDETERMINATE.
- Freeze the result and its supporting snapshot before any analysis.
- A non-pass result ends this unit's protocol path; no replacement unit is selected. Preserve the precise source-native outcome and its reason.

**Step 3: release to analysis**

- Release the immutable screened unit only if SCREEN_PASS.
- Log the release event and actor.
- Preserve evidence of any attempted early access to substantive materials as a deviation.

**Step 4: analysis**

- Build an episode register for each distinct objection and each relevant decision.
- Record author and authority status as supported by contemporaneous records; C′ requires pre-discussion authority evidence.
- Reconstruct the documented prior position, the objection, consideration, closing outcome and any closure review.
- Code evidence T1, T2 or T3 with verbatim source locations and concise rationale.
- Record alternative explanations, independent causes, contradictory evidence and missing archive segments.
- Preserve many-to-many relations: one objection may relate to multiple decisions and one decision may address multiple objections.
- Do not force a single author or a one-to-one causal link where the record is distributed.

**Step 5: mandatory anti-false-positive checks**

For each attempt, separately report evidence and limitations for all three frozen checks:
1. influential position;
2. second-order challenge to the closure rules;
3. negative trace.

A missing or inaccessible check remains missing/indeterminate; it cannot be inferred from another check.

**Step 6: interpretation and attempt-level outcome**

- Apply the exact four-limb K2+ predicate in §5.3.
- The divergence limb must be against at least one documented A/B position; C′ alone is insufficient.
- Separate traceability, influence and causal attribution.
- Report whether prior approval was absent within declared archive coverage, or whether the archive is incomplete.
- Preserve the frozen source-native outcome: detection failure, reproducibility failure, indeterminacy, or the applicable case-level result. RC001 operational labels are supplemental and must never replace these categories.
- Bound every statement to the selected unit and evidence level.

**Step 7: three-attempt aggregation**

After A1, A2 and A3 are closed, apply the frozen corpus §11 aggregation table without modification:

| Combined attempt outcomes | Required disposition |
|---|---|
| Three detection failures | Review the selection criterion (§5); do not infer that the construct is absent |
| Three indeterminacies | Review access/observability; do not infer a construct or protocol failure |
| Reproducibility failure | Review protocol construction or discovery-condition differences |
| Mixed outcomes | Forecast remains unresolved; no review is initiated under the frozen rule |

Retain the complete three-row attempt record and the joint disposition. Do not collapse mixed outcomes into one generic inconclusive label. Do not mechanically add attempt outcomes or select a post-hoc diagnosis. Any ambiguity in the source aggregation table is a HOLD for source-owner disposition.

**Step 8: closeout**

- Freeze the raw evidence package, codebook, event journal, deviations and analyst report for each attempt.
- Freeze the joint three-attempt report separately.
- Do not amend raw records to make the narrative coherent.
- Corrections are appended as new events with reason, author and timestamp.

### M7 — Independent reconstruction and disposition

A reviewer who did not design the prototype or perform screening/analysis receives the exported evidence package and:
1. reconstructs the candidate selection and screening outcome;
2. checks source provenance and record completeness;
3. independently reviews authority classification and objection-episode separation;
4. challenges T1/T2 coding and plausible T3-only interpretations;
5. checks prior approval and archive blind spots;
6. attempts at least one credible alternative explanation;
7. verifies that the conclusion does not exceed the evidence;
8. records reproducibility limits and disagreements.

If no suitably independent reviewer is available, mark independent review **NOT PERFORMED**. Do not relabel an internal self-audit.

**Output:** Independent review report and final bounded decision record.

## 7. Data model and evidence discipline

The case package should preserve, or link losslessly to source-owned equivalents of:

- `Case`: case ID, protocol reference/hash, status and authority.
- `Source`: stable source ID, origin, revision, acquisition time, hash and completeness.
- `Candidate`: candidate ID, inclusion status, exclusion reason, selection event and tie-break position.
- `RoleAssignment`: role, declared actor, assignment authority, time, prior exposure and conflicts.
- `Event`: append-only event ID, case ID, type, actor declaration, UTC time, payload reference and previous/current hash.
- `ScreeningRecord`: permitted fields, source snapshots, outcome, rationale and freeze time.
- `ObjectionEpisode`: source location, author, authority classification, target position and episode distinction.
- `DecisionRecord`: prior position, closing outcome, divergence, closing authority and review route.
- `EvidenceItem`: claim link, source location, polarity, directness, independence, date and limitations.
- `Deviation`: stage, severity, reporter, impact, disposition and human approval.
- `ReviewRecord`: reviewer independence declaration, scope, findings and limitations.

### Claim taxonomy

Every report must distinguish:
- **Observation:** directly recorded content or event.
- **Source assertion:** what a source says, without adopting it as fact.
- **Inference:** conclusion drawn from observations.
- **Hypothesis:** proposed explanation not yet established.
- **Decision:** protocol-defined classification or authorized human disposition.
- **Unknown:** unresolved or unavailable information.

Every material claim links to supporting and contradicting evidence. A lack of contradiction in the captured subset is not proof that no contradiction exists.

## 8. Outcome vocabulary

Keep operational, procedural and empirical states separate.

### Operational case states
`DRAFT`, `FROZEN`, `SCREENING_READY`, `SCREENED`, `ANALYSIS_RELEASED`, `ANALYZED`, `REVIEW_READY`, `CLOSED`, `HOLD`, `REWORK`, `STOPPED`.

### Screening states
`SCREEN_PASS`, `SCREEN_FAIL`, `SCREEN_INDETERMINATE`.

### Empirical disposition
- **POSITIVE_WITHIN_SCOPE:** K2+ criteria met at T1 or T2, with bounded statement.
- **NOT_ESTABLISHED_WITHIN_SCOPE:** required T1/T2 influence not established in the available, protocol-eligible record; distinguish this from evidence of absence.
- **INCONCLUSIVE:** material uncertainty, archive gap, role contamination, or unresolved classification prevents a defensible decision.
- **NOT_RUN:** no empirical execution occurred.
- **STOPPED:** execution halted due to a stop condition; report any partial evidence without treating it as a completed test.

Do not collapse these into one PASS/FAIL field. Prototype test PASS is not empirical POSITIVE_WITHIN_SCOPE.

## 9. Deviation severity and stop rules

### Critical — immediate stop
- Frozen protocol or case configuration changed after pre-registration without approved versioning.
- Screening observer accessed prohibited substantive content before screening freeze.
- Candidate selection cannot be reconstructed or the tie-break was bypassed.
- Required primary source is missing or materially altered.
- Role conflict or prior exposure violates a frozen protocol requirement.
- Raw evidence is overwritten, fabricated or irretrievably lost.
- An unauthorized person or automated process performs a reserved human decision.
- Privacy, consent or safety conditions are breached.

### Major — hold pending disposition
- Timestamp/order conflict.
- Ambiguous authority classification.
- Unclear separation of objection episodes.
- Archive coverage insufficient to assess prior approval.
- Contradictory records cannot be reconciled.
- Reviewer independence is doubtful.

### Minor — document and assess
- Non-material metadata omission with recoverable provenance.
- Formatting or export defect that does not alter source content or interpretation.

A deviation is never silently repaired. Record detection time, reporter, affected stage, evidence, impact, disposition and approving human. A restart is a linked new attempt; the stopped attempt remains immutable.

## 10. Reporting template

The final report must contain:

1. **Executive disposition:** operational state, screening state, empirical disposition, independent-review state.
2. **Question and scope:** exact frozen K2+ question and limits.
3. **Protocol identity:** version, hash, authority and pre-registration timestamp.
4. **Candidate frame:** window, universe, discovery procedure, tie-break and exclusions.
5. **Observer configuration:** roles, prior exposure, contamination and assurance limitations.
6. **Screening:** permitted materials, frozen outcome and rationale.
7. **Unit reconstruction:** objection episodes, authority status, prior positions, decisions and closure review.
8. **Evidence coding:** T1/T2/T3 with source locations and counterevidence.
9. **Prior approval:** archive searched, coverage and blind spots.
10. **Alternative explanations:** independent causes and unresolved interpretations.
11. **Deviations:** all events, severity and disposition.
12. **Independent review:** reviewer scope, challenges, disagreements and limits.
13. **Conclusion:** bounded to the unit and evidence level.
14. **Reproducibility:** bundle version, hashes, replay procedure and known limitations.
15. **Next decision:** stop, repeat only if protocol permits, revise through source owner, or propose a separate study.

## 11. Readiness gates and decision rights

| Gate | Required evidence | Decision authority |
|---|---|---|
| M0 Baseline | Frozen source register and protocol authority | Protocol/source owner |
| M1 Architecture | Verified requirement-to-owner map | GENESIS/AAPS source owners |
| M2 Methodology | Red-team review and resolved critical ambiguities | Protocol/source owner |
| M3 Prototype | Synthetic acceptance and replay report | Engineering owner; no empirical authority |
| M4 Observer configuration | Exposure and role-boundary dossier | Designated human authority |
| M5 Authorization | Pre-registration, safeguards and named role assignments | Designated human authority |
| M6 Execution | Complete event and evidence package | Authorized research team |
| M7 Independent review | Reconstructed case and challenge report | Independent reviewer; final disposition by designated human authority |

No single agent, developer, implementer or reviewer may self-authorize all gates. Conflicts of interest must be disclosed.

## 12. Metrics — report separately

- Source baseline coverage: verified frozen inputs / required inputs.
- Architecture mapping: requirements with verified source owner / total requirements.
- Critical architecture gaps remaining.
- Synthetic acceptance tests passed / total.
- Role/exposure records complete / required.
- Screening reproducibility and deviations.
- Evidence items with both supporting and contrary review.
- Independent reconstruction findings by severity.
- Actual execution state: NOT_RUN / STOPPED / completed.
- Empirical disposition and exact evidence level.

Do not combine these into a blended “research completion” percentage. In particular, infrastructure readiness must never be represented as empirical progress.

## 13. Immediate implementation sequence

1. Confirm this methodology against the exact frozen protocol and obtain source-owner disposition of any ambiguity.
2. Complete M0 and M1 using the actual repository source, not PR descriptions alone.
3. Commission M2 to a reviewer outside the implementation chain.
4. Reconcile PR #195 only after the reuse-first matrix is complete.
5. Implement only proven prototype gaps and run synthetic tests.
6. Resolve M4/M5 with the designated human authority before any live screening.
7. Execute no real pilot unless the explicit authorization gate is satisfied.
8. Complete M7 or record that independent review was not performed.

## 14. Limitations and explicit non-claims

This methodology does not claim:
- that the K2+ protocol is valid merely because it is frozen;
- that a hash proves source authenticity or completeness;
- that two different agent instances are independent observers;
- that a declared exposure log proves absence of prior knowledge;
- that the selected case is representative;
- that T1/T2 automatically establishes exclusive causation;
- that no observed influence means no influence exists;
- that a synthetic prototype demonstrates real-world procedural compliance;
- that a positive case validates the entire Protohuman framework.

The appropriate result may be HOLD, NOT_RUN or INCONCLUSIVE. These are legitimate research outcomes, not failures to be hidden.

---

## Appendix A — Traceability to current repository materials

| Source | Use in this methodology | Authority limitation |
|---|---|---|
| `corpus/Проточеловек/Пакет документов испытательного цикла.md` | Frozen K2+ concepts, selection, unit, screening, observer contamination and inference boundaries | Authoritative protocol source; verify exact operative revision/hash |
| `AAPS/research/RI-011_autonomous_research_intelligence.md` | Research lifecycle, evidence artifacts, validation and integration proposal | PROPOSED; not approved runtime contract |
| `AAPS/architecture/research_to_runtime_readiness.v0.1.0.json` | Reuse-first, source-owner verdicts, research/runtime separation and non-inferences | Readiness map; no execution or production authority |
| `AAPS/research/AAPS-MI-006_integration_contract_adapter_engineering.md` | Adapter and contract review | Verify implementation evidence and current status |
| `AAPS/research/AAPS-MI-007_runtime_verification_first_end_to_end_integration.md` | End-to-end verification practices | Research/audit artifact unless runtime proof is linked |
| `AAPS/research/AAPS-MI-009_artifact_ownership_interface_contract_mapping.md` | Ownership and interface mapping | Must be checked against actual source |
| `AAPS/research/AAPS-MI-010_quality_intelligence_reuse_coverage_audit.md` | Reuse and quality mechanism inventory | Do not infer deployment from inventory |
| `AAPS/research/AAPS-MI-011_genesis_observation_evidence_integration.md` | Observation/evidence integration candidates | Verify actual contracts and source-owner status |
| `AAPS/research/PROTOHUMAN_REALITY_CHECK_001/PROTOTYPE_SPEC.md` | Synthetic prototype requirements | Proposed, non-authoritative |
| `AAPS/research/PROTOHUMAN_REALITY_CHECK_001/ROADMAP.md` | Delivery sequence and gates | Planning only |

## Appendix B — Minimum per-event record

```json
{
  "event_id": "synthetic-or-approved-case-event-id",
  "case_id": "case-reference",
  "event_type": "SCREENING_FROZEN",
  "actor_declaration": "role-and-actor-reference",
  "occurred_at_utc": "RFC3339 timestamp",
  "recorded_at_utc": "RFC3339 timestamp",
  "payload_ref": "immutable-artifact-reference",
  "source_refs": ["source-reference"],
  "previous_event_hash": "hash-or-null-for-genesis-event",
  "event_hash": "hash-of-canonicalized-event",
  "assurance_note": "What this record establishes and what it does not"
}
```

This is an illustrative minimum, not a new canonical schema. Existing source-owned schemas take precedence.
