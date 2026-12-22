# GENESIS Review Protocol v0.1 — controls for IR-001–IR-010

**Status:** proposed review-method control; not constitutional ratification.  
**Applies to:** MCR review method, registers, findings, evidence and audit process.  
**Historical input:** v0.2.1 remains immutable; this protocol is an additive control artifact.

## 1. Identifier and configuration control

Use `IDENTIFIER_LEDGER.json` as the append-only authority for identifiers. An ID is never reused. Each occurrence records source, date/order, exact label, exact meaning, later proposals, status and cross-links. Historical uncertainty is represented as unresolved, not filled by inference. A change to an ID's meaning requires an explicit authorized supersession record; it never overwrites the original occurrence.

MCR-009–MCR-011 remain separate unresolved placeholders. MCR-012.11–.13 remain conflicted because two historical proposal sets exist. CE-MCR-011–.013 retain their earliest recorded meanings; later conflicting proposals and proposed CE-MCR-014–018 remain separately visible and pending reconciliation.

## 2. Criteria timeline and temporal assessment

Use a time-indexed obligation function `O(t)`, not one static set across an interval where criteria may change. Each criteria version has a content digest, authority record, effective-from time, supersession relation and non-retroactivity rule. Every state and transition is evaluated against the version effective at its event time. A later criteria version can produce a separately labeled reassessment but cannot overwrite the historical verdict under the earlier version.

For each possible violation, retain separately: last confirmed valid time; occurrence interval (bounded or UNKNOWN); detection time; restoration time; evidence coverage; clock uncertainty; affected conditions; consequences; and the method used to infer interval bounds. Detection time is not substituted for occurrence time.

## 3. Independent outcome tuple

Do not emit a single aggregate Integrity/Identity/Continuity PASS. Every transformation assessment is a tuple:

`(Integrity, Identity, Continuity, interval, criteria_version_timeline, evidence_sufficiency, assessor, challenge_state)`

Allowed values:
- Integrity: `PRESERVED`, `VIOLATED`, `RESTORED_AFTER_VIOLATION`, `UNKNOWN`.
- Identity: `PRESERVED`, `LOST`, `UNKNOWN`.
- Continuity: `ESTABLISHED`, `NOT_ESTABLISHED`, `UNKNOWN`.
- Challenge: `NOT_CHALLENGED`, `OPEN`, `CONTESTED`, `RESOLVED`, `UNRESOLVED`.

`PRESERVED` requires claim-sufficient evidence covering the declared interval and all applicable states/transitions. Missing or contradictory observations force `UNKNOWN` unless a justified coverage/inference model is declared. `RESTORED_AFTER_VIOLATION` never collapses into `PRESERVED`. Identity loss is not inferred automatically from an Integrity violation; Continuity does not prove Identity.

## 4. Claim-specific evidence sufficiency

Each claim carries an assurance argument with:
- exact claim, object, scope and examined interval;
- criteria version(s), assumptions and defeaters;
- required evidence types and why they support this claim;
- coverage and sampling model;
- clock source, uncertainty and event-order assumptions;
- method/tool validation and version;
- independence requirements and shared dependencies;
- acceptance threshold and legitimate decision owner;
- raw evidence, provenance, reproduction steps and residual uncertainty.

There is no universal evidence score. A hash, log, monitor, formal proof, witness statement and independent reproduction support different propositions. A missing evidence item is not silently interpreted as negative or positive proof.

## 5. Bounded independent challenge

The protocol does not appoint an ultimate auditor or claim an absolutely independent verifier. A challenge record must identify the challenged claim, challenger standing and provenance, conflicts/dependencies, evidence access, alternative method, counter-evidence and disposition.

Bounded sequence:
1. register the challenged claim and standing evidence;
2. disclose conflicts and common-control dependencies;
3. provide scoped evidence access;
4. run an alternative method where feasible;
5. preserve disagreements and counter-evidence;
6. issue `CONFIRMED`, `REFUTED`, `INCONCLUSIVE` or `UNRESOLVED`;
7. allow one defined appeal/reconsideration route;
8. if standing or result remains unresolved, retain `UNKNOWN/UNRESOLVED`.

The legitimate source of challenge standing is not established by this protocol. If no valid external/authorized standing can be evidenced, the challenge gate remains BLOCKED; do not invent an authority.

## 6. Finding severity and risk treatment

Finding severity is based on consequence and scope, not probability:
- **CRITICAL:** compromise of constitutional authority/trust, bypass of non-waivable safety/release controls, irreversible side effects, or destruction/forgery of required historical evidence.
- **HIGH:** material integrity, identity, continuity, evidence or recovery failure with broad or hard-to-reverse impact.
- **MEDIUM:** bounded failure affecting a component or review procedure with a feasible containment path.
- **LOW:** limited documentation/operability defect with no demonstrated impact on a mandatory condition.

Likelihood remains a separate risk attribute. Severity does not authorize risk acceptance. Risk acceptance requires a named decision owner, delegated authority, rationale, affected scope, expiry/review trigger and residual risk. No non-waivable condition can be waived by a component owner. If the authorized acceptance role is not established, status remains `OPEN`/ `NOT_ACCEPTED`.

## 7. Invalidation and reopening

A prior conclusion is reopened when new evidence, source change, criteria change, tool/method defect, custody break, counterexample or dependency change could alter its result.

Reopening procedure:
1. preserve the prior report and evidence byte-for-byte;
2. register trigger, discovery time and source;
3. freeze affected evidence and record custody;
4. impact-map dependent claims, tests, findings and risks;
5. reopen the smallest justified scope, expanding where dependency propagation requires;
6. execute reassessment under an explicit method/criteria version;
7. publish an append-only addendum or superseding report linked to the prior one;
8. retain both verdicts and the reason for supersession.

A new result never erases the prior record. A review may be invalidated only for the affected scope with explicit dependency analysis.

## 8. Executable review package

The package contract is defined by `REVIEW_PACKAGE_MANIFEST.schema.json` and instantiated by `REVIEW_PACKAGE.json`. Every repository artifact reference carries the Git object ID; the validator recomputes the SHA-256 Git blob object ID from exact bytes. External attachments are recorded with their raw SHA-256 and explicitly marked as external, not falsely resolved as repository files.

The package validator checks referenced repository files, object IDs, schema/version fields, stable IDs and explicit source-baseline blockers. It does not claim that external source authenticity, Constitutional Model availability or audit completion has been established.
