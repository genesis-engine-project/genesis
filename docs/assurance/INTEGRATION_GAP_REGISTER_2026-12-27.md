# GENESIS ENGINE — Integration Gap Register (2026-12-27)

**Status:** initial evidence-labelled register; open items are not closed by this document.  
**Base:** `main` at `f0e24133126dfafaacde215d5a4fa93b5679435ed037206728d47859daa33ddb`.  
**Production:** HOLD / ACTIVE PROJECT FREEZE. No production execution authorized.

## Disposition rules

- A gap closes only with a pinned code/spec revision, executable test or observable evidence, result, and authorized disposition.
- A document, directory, implementation stub, or successful unrelated CI run is not proof of runtime integration.
- Keep existence, execution, integration and verified outcome as separate dimensions.
- Do not duplicate an existing engine or map. Reuse/adapt under explicit ownership and contracts.
- Do not change the production pause or release authorization in this register.

## Prioritized gaps

| ID | Gap | Evidence / location | Consequence | Required closure evidence | Priority / state |
|---|---|---|---|---|---|
| GE-001 | Creative Discovery is not demonstrated in the canonical Intent→Core execution path | `creative_discovery_v10.py`; repository AUDIT.md describes it as an island | Creative choices may not be causally bound to authorized Intent and final artifact | Trace a canonical Intent through discovery output, typed contract, Core input and persisted provenance; tests for semantic drift and rejected/changed intent | P0 / OPEN |
| GE-002 | Runtime-to-production media path is sandbox-only at Core boundary | `docs/architecture/GENESIS_CORE_V09.md`; `genesis_core_v09.py`; `genesis_pipeline_v07` | No authorized production run through Core; do not infer production readiness from direct engine runs | First prove adapter contract in sandbox; then separately satisfy freeze-resume authorization and all production gates. No production-mode test while freeze active | P0 / BLOCKED |
| GE-003 | Production pause/resume authority and exact exit criteria must be reconciled across records | `docs/assurance/REQUIREMENT_TRACEABILITY.md`; `docs/migration/MIGRATION_ACCEPTANCE.md`; `GENESIS/production/apo-chemu/PRODUCTION_PIPELINE.json`; `PRODUCTION_GATES_G0_G7.md` | Risk of accidentally treating artifact status as authorization | Single source-linked resume checklist naming required screenplay/decision, signatories, gate statuses and explicit authorization; verify no conflicting pause record | P0 / BLOCKED |
| GE-004 | External checkpoint custody is an interface, not deployed production trust infrastructure | `GENESIS_CORE_V09.md`; Core checkpoint writer/verifier injection | Release evidence can lack independent custody | Deploy separate custody identity/storage; signed checkpoint; tamper/replay/expiry tests; independent retrieval and verification | P1 / OPEN |
| GE-005 | Production signing and key lifecycle are not implemented | `GENESIS_CORE_V09.md` | Test callbacks cannot establish production signer identity or revocation | Key registry, signer identity, rotation, revocation, expiry, separation of duties and negative tests | P1 / OPEN |
| GE-006 | Worker isolation is policy/path confinement, not accepted OS-level isolation | `docs/assurance/REQUIREMENT_TRACEABILITY.md`; `sandbox_execution_v01.py`; Core threat notes | Workers may share host/process/network/credential trust boundary | Pinned runtime image; real isolation/escape/resource/cleanup tests; Docker-enabled CI; explicit host threat model and acceptance | P1 / OPEN |
| GE-007 | Crash recovery and external side-effect reconciliation are not demonstrated end-to-end | Runtime/Supervisor/recovery modules; Core v0.9 limitations | Restart may duplicate, lose or misrepresent external work | Controlled process-kill/restart drill on a disposable non-production fixture; idempotency keys, NOT_EXECUTED evidence, reconciliation and witness verification | P1 / OPEN |
| GE-008 | Witness code path is separate but not yet a separate trust domain | `independent_witness_v01.py`; Core v0.9 | Common-mode compromise remains possible | Separate process/identity/credentials/storage/checkpoint custody; collusion and common-mode tests | P1 / OPEN |
| GE-009 | Domain QA is not yet unified as a required evidence set for a new end-to-end master | Core v0.9 explicitly separates semantic/editorial/rights/artistic QA | Technical ffprobe/hash pass can be mistaken for film acceptance | Versioned QA contract with independent science, safety, narrative, character continuity, visual, dialogue, sound, editorial, rights and audience criteria; evidence bound to exact master hash | P1 / OPEN |
| GE-010 | Full end-to-end autonomous run has not been demonstrated | Core v0.9 Gate H not run; migration acceptance phases F/H incomplete | No proof of INTENT→VERIFIED RESULT as one reproducible run | After freeze is formally lifted: one authorized run, full Run Manifest, master hash, independent technical+domain QA, witness, external checkpoint, reproducibility/recovery evidence | P0 / NOT RUN |
| GE-011 | Ecosystem source inventory and capability provenance are bounded, not exhaustive | MI-005, MI-012, MI-017 and source-account passport | Potentially useful existing mechanisms may be missed or duplicated | Refresh source-account baseline; map candidate capability→source commit/blob/license/callers/tests/runtime use/owner/rollback; mark uninspected as UNKNOWN | P2 / OPEN |
| GE-012 | Repository presentation is stale relative to implemented architecture | Root README and AUDIT.md have different abstraction levels and update cadence | Contributors may mistake repository for v0.5-only or overread the audit snapshot | Update README only after architecture owner review; link canonical map, Core status and freeze state; keep claims synchronized with CI and source evidence | P2 / OPEN |

## Dependency order

```mermaid
flowchart TD
  A[GE-011 source/capability evidence] --> B[GE-001 creative intent integration]
  B --> C[GE-002 sandbox runtime/media contract]
  C --> D[GE-004 checkpoint + GE-005 signing]
  D --> E[GE-006 isolation + GE-007 recovery + GE-008 witness trust]
  E --> F[GE-009 domain QA]
  G[GE-003 freeze resume authorization] --> H[GE-010 authorized real run]
  F --> H
```

GE-003 is an authorization dependency, not an engineering task that an agent may self-approve. GE-010 stays NOT RUN until all applicable technical and human gates are satisfied.

## First implementation slice (safe while production is frozen)

1. Reconcile existing maps and ownership evidence; do not build a second catalog.
2. Add/verify typed, versioned Creative Discovery→Intent/Core contract in tests only.
3. Exercise Core media adapter only in sandbox with synthetic fixture media.
4. Add negative tests proving production mode remains blocked.
5. Specify, but do not deploy, external checkpoint and signer interfaces.
6. Run disposable process-failure/recovery tests with no production credentials or external side effects.
7. Keep project production gates and sign-offs untouched.

## Definition of done for this register

A row can be marked CLOSED only when:
- exact evidence paths and commit/blob IDs are recorded;
- acceptance test and run URL/ID are recorded;
- result is reproducible from a clean checkout;
- failure modes and rollback are tested where relevant;
- human/authority sign-off is recorded where required.

No percentages are assigned until each row has a measurable denominator and evidence.
