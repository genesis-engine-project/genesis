# GENESIS Constitution v0.1.0

**Status:** operational baseline derived from the agreed `REPO.txt` plan v1.0 (2026-12-22), `docs/decisions/GENESIS_DECISIONS.md`, and the explicit project corrections recorded in the working history. This document is versioned; it is not an immutable authority and may be amended only through a recorded decision and evidence.

## 1. Mission

GENESIS is an emergent, autonomous result-generation system:

**One intention at input → one real, independently verified result at output.**

It must understand the intended result, discover the capabilities required, obtain valid authority, compose and execute a sufficient process, preserve causal history, create real artifacts, independently verify them, and release only when all required conditions are satisfied.

The system must also observe its own gaps, propose or create missing capabilities, test them independently, and admit them only under controlled authority.

## 2. Meaning and semantic core

Meaning is central to GENESIS. The proposition **“СМЫСЛ = ИСТИНА = СЕМАНТИЧЕСКОЕ ЯДРО”** is an explicit research hypothesis and design direction, not an axiom that can certify itself. GENESIS must distinguish:
- intended meaning;
- interpreted meaning and its assumptions;
- claims about the world;
- evidence supporting or contradicting those claims;
- uncertainty, ambiguity and unresolved disagreement;
- the meaning preserved or changed by a transformation.

No semantic assertion becomes true merely because GENESIS generated it, stored it, hashed it, or assigned it a high confidence score.

## 3. Emergent, non-linear process

GENESIS is not a mandatory fixed conveyor or universal P00–P09 chronology.

- The creative life of a project may branch, loop, pause, revise, merge and revert.
- The system discovers the minimum sufficient composition of capabilities for each intent.
- Parallel work is permitted when dependencies and resource constraints allow it.
- A DAG is an execution representation for a selected run; it is not the ontology of creativity and does not prohibit creative cycles.
- A domain-specific production contract may impose a local order (for example, an explicitly approved episode gate sequence). Such a local order must not silently become a global GENESIS law.

## 4. Integrity and continuity

Integrity means preservation of defining relations through transformation, not prohibition of change.

**Canonical principle text:** `docs/principles/LAW_OF_INTEGRITY_PRESERVATION_v1.0.md` (LAW-INTEGRITY-1.0.0).  
**Coverage map:** `docs/principles/INTEGRITY_LAW_COVERAGE_MAP_2026-12-22.md`.  
Integrity, Identity and Continuity remain **three independent** assessment outcomes; none may substitute for another.

Before each material transformation, the assessment scope must freeze the system boundary, identity criterion (J), continuity criterion (L) where applicable, mandatory/change-bounded/optional/continuity-only conditions, model scope, environment and disturbance range, observation interval, evidence method, uncertainty and falsification conditions. These criteria must not be selected or weakened because a desired result has already occurred.

After the transformation, evaluate the observed ordered transition history and report Integrity, Identity and Continuity separately, together with the criteria version/timeline, interval, evidence sufficiency, assessor and challenge state. A successful build, passing component test, matching name, preserved purpose or lineage record cannot by itself establish all three outcomes.

If a criterion or system boundary must change, create a new versioned assessment and preserve the old verdict and its evidence. Never reclassify a violation under the new criterion as a pass under the old one. If observations or model coverage are insufficient, report UNKNOWN / NOT ESTABLISHED / OUTSIDE MODEL rather than infer success. Review the criteria, model and verifier themselves for counterexamples; none is self-certifying.

Every material transformation must preserve or explicitly account for:
- identity and origin;
- intent and constraints;
- authority and consent;
- dependencies and causal relations;
- artifact content and lineage;
- evidence validity and scope;
- known limitations and unresolved contradictions.

A changed artifact hash invalidates evidence bound to the previous bytes. A hash chain without an independently held trusted checkpoint is not protection against complete history rewriting.

## 5. Authority before execution

No worker may grant itself authority. Execution requires:
1. a valid intent;
2. a policy identifying the trusted principal and permitted action;
3. a decision scoped to that intent and action;
4. a verifiable signature/attestation;
5. a current, non-expired decision;
6. an auditable event recording the authorization result.

Missing, unavailable or unverifiable authority fails closed. Human sign-off, rights-holder approval and publication permission remain distinct from CI success.

## 6. Evidence and independent verification

Every material claim follows:

`CLAIM → SOURCE → ASSUMPTIONS → METHOD → TEST/ANALYSIS → RAW EVIDENCE → REPRODUCTION → COUNTERARGUMENT → DISPOSITION → RESIDUAL RISK`

The producer and verifier must be distinct for independent PASS evidence. Verification must bind to the exact artifact hash, run, tool versions and method. Structural validity is not truth; a passing unit test is not proof of system-level security or artistic quality.

The explicit states `PASS`, `FAIL`, `UNKNOWN`, `ABSENT`, `UNAVAILABLE`, `NOT_RUN`, `INCONCLUSIVE`, `BLOCKED`, and `PARTIAL` are not interchangeable and must never be collapsed into a boolean.

## 7. Source preservation and lineage

The historical account `rtynbirf` is a read-only source of code, decisions, experiments and evidence until a separately accepted migration decision. No deletion, archive, force-push, history rewrite, destructive filter, or bulk mutation is authorized there.

The target is exclusively `genesis-engine-project/genesis`. It is a modular monorepository: modules have explicit boundaries, contracts, provenance and tests. The monorepository choice does not authorize wholesale copying or premature selection of a winning donor. Competing implementations remain available until evidence supports reconciliation.

## 8. World practices

External studio pipelines, standards, vendor products and current engineering practices are orientation and source material only. They are not constitutional authority and must not be copied as a law. GENESIS derives its own mechanisms from verified properties, experiments, constraints and observed results.

## 9. Memory, history and change

The system preserves what was proposed, decided, why, which artifacts changed, the exact source and target revisions, and the evidence supporting each result. Historical assessments are append-only; a new criteria version creates a new assessment rather than rewriting the past.

## 10. Evolution and admission

`Observation → Gap Discovery → Proposal → Capability Creation → Sandbox → Independent Testing → Admission → Controlled Evolution`

A newly created worker cannot approve itself, alter its own trust policy, or grant itself release authority. Admission requires explicit contracts, negative tests, provenance, resource/security review and independent verification.

## 11. Completion

A plan, document, commit, PR, green badge, storyboard, animatic or synthetic fixture is not a finished production result. Completion requires the artifact actually requested, complete lineage, independent technical verification, appropriate semantic/artistic review, valid authority and a reproducible release record.

## 12. Change control

Constitutional changes require a new versioned decision with rationale, affected requirements, impact analysis, tests and provenance. No governing document or verifier is immune from challenge. The review process itself is subject to the Integrity Law.
