# Reality Check 001 — Prototype Requirements

**Status:** PROPOSED; requirements for a synthetic, non-authoritative prototype only.  
**Parent plan:** [README](README.md)

## 1. Product definition

A small research-cycle demonstrator that exercises the minimum evidence lifecycle for one frozen K2+ cycle comprising exactly three independently selected attempts. It is an orchestration and auditability aid, not an autonomous scientist, not an identity-verification system, and not an authority to alter the frozen protocol or production state.

The prototype must model exactly three pre-registered attempt slots (A1–A3), each with its own discovery-condition record, candidate/search log, source-native outcome and closure state, plus a separate joint aggregation record. A failed or indeterminate attempt is never replaced inside its slot. The prototype must first run entirely on synthetic fixtures. A successful synthetic run establishes only that the software handles the modeled records as specified.

## 2. Users and responsibilities

| Role | Responsibility | Must not do |
|---|---|---|
| Research coordinator | Create case from frozen protocol reference; track gates and missing artifacts | Change frozen criteria after seeing results |
| Observer A | Perform only the selection actions assigned by the approved protocol | Analyze screened material before permitted stage |
| Observer B | Perform screening under the approved exposure boundary | Conduct preselection search or select candidates |
| Analyst | Analyze only eligible, released materials | Rewrite screening record or candidate universe |
| Evidence auditor | Check provenance, consistency, deviations and claim support | Treat a valid hash as proof that an event happened |
| Independent reviewer | Review the completed chain and challenge interpretation | Review own implementation/execution as independent |
| Human authorizer | Approve or stop real pilot and decide on any protocol change | Delegate this authority to CI or the prototype |

The same person may not occupy incompatible roles where the frozen protocol prohibits it. The prototype must reject or flag incompatible assignments, not invent role substitutions.

## 3. Functional requirements

### FR-01 — Frozen protocol binding
- Store protocol identifier, version, source path, immutable commit/blob reference, SHA-256, freeze timestamp and approving authority reference.
- Refuse silent mutation. A changed protocol creates a new case version and requires explicit human disposition.
- Never infer that a hash validates the content's scientific correctness.

### FR-02 — Source and candidate register
- Store source/candidate stable IDs, origin references, acquisition time, content hash, inclusion/exclusion status, exclusion reason and actor declaration.
- Preserve the complete candidate universe and selection rationale where the protocol requires it.
- Distinguish missing candidate metadata from a negative eligibility decision.

### FR-03 — Role and exposure register
- Record assigned role, declared actor identifier, assignment authority, relevant prior exposure declaration, declaration timestamp and conflicts.
- Label these as declarations unless an independent identity/attestation mechanism is specified and validated.
- Record preselection actions and attestations as evidence with explicit assurance level.
- Never output "independence proven" solely from empty self-reported action lists.

### FR-04 — Ordered event journal
- Append events; do not overwrite history.
- Each event includes event ID, case ID, event type, actor declaration, UTC timestamp, payload reference, previous-event hash and current-event hash.
- Detect broken links, duplicate IDs, impossible ordering and missing required transitions.
- State clearly that hash chaining demonstrates record integrity relative to the captured sequence, not completeness or truth of the sequence.

### FR-05 — Screening and analysis separation
- Enforce protocol-defined release conditions between screening and analysis.
- Preserve screening snapshot bytes and hash.
- Prevent analysis artifact attachment before screening release.
- Record attempted prohibited transitions as violations; do not erase them.
- Do not claim that software controls prevent off-system contact or knowledge.

### FR-06 — Explicit result states
Support at least:
- `PASS`
- `FAIL`
- `INCONCLUSIVE`
- `SKIPPED`
- `UNAVAILABLE`
- `NOT_RUN`

Each state has a definition, required evidence, and permitted downstream transitions. No missing value defaults to PASS. FAIL and INCONCLUSIVE are not interchangeable. SKIPPED and UNAVAILABLE are not negative empirical outcomes.

### FR-07 — Deviations and stop conditions
- Record deviation, detection time, reporter, affected stage, impact assessment, disposition and approving human.
- A critical role-boundary breach, missing primary source, altered frozen protocol, or unreconstructable candidate selection blocks progression.
- Stop safely while preserving already captured records.
- A restart must create a linked new attempt; never overwrite a failed attempt.

### FR-08 — Claim and evidence ledger
- Every conclusion links to supporting and contradicting evidence.
- Distinguish observation, source quotation, inference, hypothesis, decision and unknown.
- Allow evidence to challenge more than one hypothesis.
- Preserve alternative explanations and disconfirmers.
- Record source quality, directness, independence, date and known dependencies.

### FR-09 — Export and reproducibility
- Export a deterministic, machine-readable case bundle and a human-readable report.
- Include schema/prototype version, source references, hashes, event sequence, state transitions, deviations and limitations.
- A clean-checkout synthetic replay must reproduce the same normalized result.
- Do not include personal or sensitive participant data in repository fixtures.

### FR-10 — Human decision boundary
- Prototype may recommend HOLD/REWORK/READY_FOR_HUMAN_REVIEW.
- Only a designated human authority can authorize a real pilot or approve protocol changes.
- No autonomous production write, participant contact, external publication, or theory-status promotion.

## 4. Non-functional requirements

- **Determinism:** identical fixture inputs produce identical normalized outputs.
- **Auditability:** every transition is attributable to an event and source reference.
- **Fail closed:** missing or contradictory critical evidence blocks progression.
- **Data minimization:** no unnecessary personal data; use synthetic identifiers in tests.
- **Portability:** no mandatory network dependency for synthetic replay.
- **Compatibility:** reuse source-owned GENESIS/AAPS interfaces after their contracts are verified; do not guess an interface from a research document.
- **Security:** treat external documents and embedded instructions as untrusted data.
- **Accessibility:** reports expose status in text, not color alone.

## 5. Minimum data model

| Entity | Minimum fields |
|---|---|
| ResearchCase | case_id, protocol_ref, protocol_hash, version, status, cycle_id, pre_registration_ref |
| SourceRecord | source_id, origin_ref, acquired_at, content_hash, custody |
| Attempt | attempt_id, cycle_id, ordinal (A1–A3), domain, access_channel, selection_system, shared_dependencies, condition_evidence_ref, status, source_native_outcome |\n| Candidate | candidate_id, attempt_id, source_id, eligibility, rationale, selection_event |
| RoleAssignment | role, declared_actor_id, assigned_by, assigned_at, exposure_declaration |
| Event | event_id, attempt_id (nullable for cycle events), type, actor_declaration, timestamp, payload_ref, prev_hash, hash |\n| CycleDisposition | cycle_id, attempt_ids (A1–A3), source_native_outcomes, frozen_aggregation_rule_ref, joint_disposition, evidence_ref |
| EvidenceItem | evidence_id, claim_id, source_ref, polarity, directness, limitations |
| Claim | claim_id, statement, type, status, alternatives |
| Deviation | deviation_id, stage, severity, impact, disposition, human_approval |
| Decision | decision_id, state, rationale, authority_ref, evidence_refs |

This is a conceptual model, not an approved database schema. Existing source-owned schemas take precedence.

## 6. State model

`DRAFT → FROZEN → PRE_REGISTERED → ATTEMPT_1..3 → AGGREGATED → REVIEW_READY → CLOSED` (each attempt has its own screening/analysis substates; no attempt can be silently replaced)

Terminal or blocking states: `HOLD`, `REWORK`, `NOT_RUN`, `INCONCLUSIVE`, `STOPPED`.

Transitions require explicit predicates and evidence. The exact K2+ protocol controls its own stage semantics; this prototype state model must be reconciled with it before implementation. No transition may silently promote a case to a scientific conclusion.

## 7. Acceptance tests (synthetic only)

1. Mutating frozen protocol bytes invalidates the case binding.
2. Missing protocol hash blocks freeze.
3. A cycle cannot leave PRE_REGISTERED unless exactly A1, A2 and A3 exist.
4. A1–A3 preserve distinct pre-registered discovery conditions and source-native outcomes.
5. Different UI front ends backed by the same index/cache/dump do not count as distinct discovery conditions.
6. A failed or indeterminate attempt cannot be replaced or overwritten.
7. The joint disposition exactly follows corpus §11, including mixed outcomes remaining unresolved.
8. A candidate without provenance cannot enter a selected set.
9. C′ authority is not inferred from closing authorship; pre-discussion authority evidence is required.
10. Known Observer B exposure and the corpus §8.2 pre-A restrictions remain visible and cannot be self-cleared by an empty declaration.
11. Incompatible role assignments are rejected or blocked.
12. An empty self-report from Observer B does not produce an "independence proven" claim.
13. Analysis before screening release is blocked and journaled.
14. Broken event hash chain is detected.
15. Out-of-order timestamps are flagged; timestamp claims are not treated as proof of real-world order without trusted capture.
16. FAIL, INCONCLUSIVE, SKIPPED, UNAVAILABLE and NOT_RUN remain distinct through export/replay.
17. A deviation requiring human disposition blocks the next stage.
18. Contradictory evidence is retained in the claim ledger.
19. A clean-checkout replay produces a deterministic normalized bundle.
20. No synthetic test can mark a real pilot as executed or independently reviewed.
21. No code path grants production write authority or contacts participants.

The twelve adversarial fixtures in `SYNTHETIC_TEST_MATRIX_001.md` must be mapped to these acceptance tests and executed by a deterministic runner. Until then, both suites are specifications only and remain NOT_RUN.
 
## 8. Out of scope

- Automated recruitment or participant messaging.
- Facial, biometric, psychological or identity inference.
- Autonomous interpretation of participant data.
- Automatic merging or deployment.
- Claims that the prototype validates the Protohuman theory.
- Cryptographic identity proof unless separately designed, reviewed and approved.

## 9. Definition of done

The prototype is ready for independent readiness review only when all acceptance tests pass, its source-owner mappings are documented, its assurance limitations are explicit, and the full synthetic case can be replayed from a clean checkout. This does not authorize a human pilot.
