# Reality Check 001 — Roadmap

**Status:** PROPOSED; dates are relative planning windows, not commitments.  
**Parent plan:** [README](README.md)  
**Prototype requirements:** [PROTOTYPE_SPEC.md](PROTOTYPE_SPEC.md)

## Delivery strategy

Use evidence gates, not calendar pressure. Work may proceed in parallel only where role separation and source ownership remain clear. A blocked gate stops dependent work.

| Phase | Indicative window | Work | Deliverable | Exit gate |
|---|---|---|---|---|
| 0. Baseline freeze | Days 1–2 | Identify canonical K2+ files, corpus revision, protocol freeze state, PR/branch state, owners and immutable hashes | Baseline register | G0 |
| 1. Reuse-first audit | Days 3–6 | Inspect RI-011, MI-006/007/009/010/011 and actual runtime/source artifacts; map every requirement to owner/interface/evidence | Capability and ownership matrix | G1 |
| 2. Methodology red-team | Days 5–9 | Independent review of role separation, candidate universe, exposure, blinding, contamination, exclusions, deviations, stop rules and falsification criteria | Adversarial review report | G2 |
| 3. Synthetic prototype | Days 8–15 | Implement only the minimum gaps; use existing contracts where verified; build fixtures for all required states and adversarial cases | Replayable synthetic case | G3 |
| 4. Independent readiness review | Days 16–19 | Clean-checkout replay, code and protocol review by reviewer outside design/execution chain | Review report and blocker register | G4 |
| 5. Human authorization | After G4 | Designated authority checks participant/observer eligibility, ethics/privacy, resources, protocol freeze and operational safety | Explicit authorization or HOLD | G5 |
| 6. Bounded pilot | Only after G5 | Execute exactly the frozen procedure; capture all events, deviations, raw records and negative evidence | Pilot evidence package | G6 |
| 7. Closeout and disposition | After pilot | Independent reconstruction, alternative explanations, limits, and decision on next study | Closeout report | G6 closed |

## Gate definitions

### G0 — Baseline frozen
Required:
- Exact K2+ protocol source and version.
- Exact corpus manifest and relevant source files.
- Immutable repository commit/blob references and hashes.
- Explicit authority status of every referenced protocol.
- Known prior role contamination/deviations recorded.

Failure disposition: HOLD. Do not design around an ambiguous protocol version.

### G1 — Architecture fit
Required:
- Requirement-to-owner mapping.
- Verified interfaces, not inferred APIs.
- Reuse decisions for existing GENESIS/AAPS source owners.
- Explicit list of genuinely missing capabilities.
- PR #195 disposition: keep, revise, split or close based on evidence.
- No duplicate generic orchestration or evidence ledger.

Failure disposition: REWORK. No new runtime architecture until reuse audit is complete.

### G2 — Protocol feasibility
Required:
- Independent methodological critique.
- Explicit selection universe and reproducible selection method.
- Exposure/contamination assessment before role assignment.
- Operational definition of screening versus analysis.
- Clear inclusion/exclusion and stop rules.
- Falsifiable outcomes and alternative hypotheses.
- Human role assignments and conflict handling.
- Privacy/ethics and data-retention review appropriate to the materials.

Failure disposition: return protocol changes to its source owner. Do not silently amend the frozen protocol.

### G3 — Prototype integrity
Required:
- All synthetic acceptance tests in PROTOTYPE_SPEC pass.
- Deterministic clean-checkout replay.
- No hidden network or production dependency for synthetic replay.
- No unsupported claims of identity, independence, completeness or truth.
- Explicit non-PASS states and deviations survive export/import.

Failure disposition: fix prototype or remove unnecessary features.

### G4 — Independent readiness
Required:
- Reviewer is not the prototype author and did not perform the pilot stages.
- Reviewer can reconstruct the case from the exported package.
- Reviewer challenges at least one plausible failure path.
- All critical/high findings resolved or explicitly block authorization.
- Review scope and limitations are published.

Failure disposition: HOLD. A self-review cannot satisfy G4.

### G5 — Human authorization
Required:
- Named human authority.
- Named eligible role holders.
- Approved protocol version and case configuration.
- Appropriate ethics/privacy/consent determination.
- Safe handling and retention plan.
- Explicit authorization recorded outside automated CI status.

Failure disposition: NOT AUTHORIZED. No recruitment, contact or live execution.

### G6 — Pilot closeout
Required:
- Raw records and deviations preserved.
- Actual execution status clearly distinguished from synthetic tests.
- No missing evidence silently interpreted as negative evidence.
- Independent reconstruction and challenge.
- Outcome reported as PASS, FAIL, INCONCLUSIVE, SKIPPED, UNAVAILABLE or NOT_RUN according to the frozen definitions.
- Any theoretical implication remains bounded by the sample and design.

Failure disposition: publish limitations and unresolved status; do not upgrade theoretical claims.

## Critical path and dependencies

`G0 → G1 → G2 → G3 → G4 → G5 → G6`

Phases 1 and 2 can overlap after G0. Prototype design can be drafted while the methodology review runs, but implementation must not encode disputed protocol semantics before G2. Human authorization cannot be replaced by an agent, test, PR approval, or green CI.

## Resource and scope controls

- One frozen cycle only, comprising exactly three independently selected attempts under corpus §§10–11.
- One frozen protocol version.
- Synthetic data for development.
- No new general-purpose agent framework.
- No new generic DAG engine, evidence ledger, or quality system.
- New code only for a demonstrated gap not covered by a verified source-owned mechanism.
- Every proposed code change must cite the requirement and acceptance test it satisfies.
- Stop feature work when the synthetic end-to-end chain is complete; spend the remaining effort on review and evidence quality.

## Metrics

Report these separately:
1. Requirements mapped to verified source owners / total requirements.
2. Critical unresolved architecture gaps.
3. Synthetic acceptance tests passed / total.
4. Independent review findings by severity and disposition.
5. Human authorization state.
6. Actual pilot execution state.
7. Evidence completeness and reproducibility findings.

Do not publish a single blended completion percentage as if it represented scientific progress.

## Immediate backlog

| ID | Task | Owner class | Priority | Dependency |
|---|---|---|---|---|
| RC001-01 | Freeze exact protocol and corpus references | Research coordinator | P0 | None |
| RC001-02 | Audit existing runtime/source owners | Architecture auditor | P0 | RC001-01 |
| RC001-03 | Reconcile PR #195 with source-owned contracts | Implementer + source owner | P0 | RC001-02 |
| RC001-04 | Independent red-team review of K2+ | Methodologist outside implementation | P0 | RC001-01 |
| RC001-05 | Decide whether any prototype code is actually needed | Architecture auditor | P0 | RC001-02, RC001-04 |
| RC001-06 | Build synthetic case only for verified gaps | Implementer | P1 | RC001-05 |
| RC001-07 | Clean-checkout replay and adversarial tests | Test engineer | P1 | RC001-06 |
| RC001-08 | Independent readiness review | Independent reviewer | P0 | RC001-07 |
| RC001-09 | Human authorization decision | Designated human authority | P0 | RC001-08 |
| RC001-10 | Execute and close bounded pilot | Authorized human team | P1 | RC001-09 |

## Stop conditions

Stop or return to an earlier gate if:
- canonical protocol version is ambiguous;
- the role boundary is contaminated or unverifiable to the protocol's required standard;
- the candidate universe cannot be reconstructed;
- a critical source is missing or altered;
- the software makes an unsupported assurance claim;
- a critical deviation is hidden, overwritten or retroactively normalized;
- independent review is unavailable;
- human authorization or required safeguards are absent.

A stop is a valid outcome and must remain visible in the final record.
