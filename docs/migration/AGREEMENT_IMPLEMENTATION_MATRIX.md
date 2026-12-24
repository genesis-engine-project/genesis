# REPO.txt v1.0 — agreement implementation matrix

**Canonical source:** attached `РЕПО(1).txt`, SHA-256 `ab6303f842e3a37e18d270ea20b9637991651b010c7eb3e5d7be180b92ae1db6`, 1,032,566 bytes; normalized target copy: `docs/migration/GENESIS_MIGRATION_PLAN_v1.0.md`. The historical root `REPO.txt` remains untouched.  
**Target:** `genesis-engine-project/genesis` only.  
**Baseline reviewed:** main at `17f416b3a39b514d9a970da1d962e770670af574ca4d8df2f7d55d4cfb4ace7c`; source account inventory 92 repositories.  
**Rule:** status describes observed implementation, not intention or prose claims.

## Status vocabulary

- `PASS`: requirement has direct, current, reproducible evidence at the cited revision.
- `PARTIAL`: some implementation/evidence exists; at least one required property is missing.
- `ABSENT`: no implementation found in the inspected target.
- `UNKNOWN`: insufficient evidence to determine.
- `UNAVAILABLE`: evidence could not be obtained.
- `NOT_RUN`: a required test or operation has not been executed.
- `BLOCKED`: an explicit gate or missing authority prevents the operation.
- `FAIL`: a reproducible counterexample disproves the claimed property.
- `INCONCLUSIVE`: observations do not settle the claim.

## Constitutional requirements

| ID | Agreement | Current status | Evidence / gap |
|---|---|---|---|
| C-01 | One intent produces one real independently verified result | PARTIAL | `genesis_core_v09.py` now connects Decree/Authority/DAG/Runtime/Events/Artifacts/Witness/Release; sandbox adapter creates and independently checks a real synthetic H.264/AAC master. Production pause remains active; no real project film released |
| C-02 | Meaning/semantic core is central, but claims are evidence-tested | PARTIAL | `semantic_core_v01.py` now validates Intent-rooted meaning traces, assumptions, constraints, claims, transformations, independent per-artifact reviews and exact-digest evidence; conditionally integrated into Core v0.9: when `acceptance_criteria.semantic_review_required=true`, missing/negative/unknown semantic assessment prevents release; exact artifact SHA and independent verifier are enforced. CI evidence: `test_semantic_compliance_counterexample_blocks_technically_valid_artifact`, run 51174780781. Production-grade semantic assessor and artistic QA remain open |
| C-03 | No universal fixed production chronology; branch/loop/revise/merge/revert | PARTIAL | `planner_v06.py` builds intent-specific DAGs; creative revision/branch merge model is not yet unified. Existing episode-specific order remains local |
| C-04 | World practices are orientation, not authority | PARTIAL | Research documents cite practices; constitution now records the boundary; systematic source-to-decision provenance remains incomplete |
| C-05 | Integrity survives transformation; changed bytes invalidate evidence | PARTIAL | Core Witness independently hashes the exact final media file and binds Evidence/Manifest to that digest; external checkpoints and cross-system invalidation remain open |
| C-06 | Preserve causal memory and decision history | PARTIAL | Core writes exclusive append-only hash-chained events and persists Evidence Bundle, Run Manifest, Release and State; external anchor and cross-system memory remain open |
| C-07 | Source account remains untouched | PASS for this workstream | No write operations were made to `rtynbirf`; ongoing enforcement requires audit |
| C-08 | Only target repository is `genesis-engine-project/genesis` | PASS | Confirmed target and branch operations are scoped to this repository |
| C-09 | No donor is preselected as the final core | PASS as a decision rule | Candidate set retained; comparative acceptance remains open |
| C-10 | Autonomous gap discovery and safe worker admission | PARTIAL | Worker admission contract and discovery experiments exist; full discover→build→OS-sandbox→independent-admit lifecycle remains absent |

## Migration stages and gates

| Stage | Required outcome | Current status | Evidence / next closure condition |
|---|---|---|---|
| 0 — Preserve | Full source inventory, default heads, branches/tags/releases/workflows, hashes, licenses | PARTIAL | `SOURCE_BASELINE.md` structurally validates 92 default heads. `tools/source_account_audit.py` and the read-only workflow now capture refs, releases, workflows, recent runs and recursive trees; first audit run 51149783681 is in progress. Dependency graph, secret scanning and file/dependency-level license audit remain open |
| 1 — Discover | Capability registry, source lineage, real dependency/call graph, duplicates and alternatives | PARTIAL | AAPS-MI-005/007/008/013/017 and path-signal discovery are bounded studies. The read-only audit now fetches up to 20 source files per repository for static import/function/intra-file call signals; this is still a bounded sample, not a full 92-repository runtime/call audit. |
| 2 — Contract | Canonical Intent/Authority/Execution/Event/Artifact/Evidence/Release contracts; property tests | PARTIAL | `genesis_contracts_v01.py` and tests establish first contract primitives; integration, schemas and compatibility mappings remain |
| 3 — Foundation | Transfer mechanisms one by one with source SHA, tests, provenance and comparison | PARTIAL | Core v0.9 composes Decree, Authority, DAG, Runtime, journal, artifacts, independent Witness and Release Gate; external checkpoint custody, key lifecycle and full process supervision remain open |
| 4 — Integration | Positive/negative end-to-end paths, worker loss, unknown result, journal tampering, process recovery | PARTIAL | Generic Core and real-ffmpeg sandbox paths pass positive/negative integration tests; interruption/resume, process-kill recovery and multi-host recovery remain unproven |
| 5 — Real production | Real artifact, technical + semantic + artistic QA, complete Evidence Bundle | BLOCKED / PARTIAL | Project-wide production pause is active; synthetic FFmpeg/FFprobe tests are not a real production artifact |
| 6 — Self-expansion | System detects a gap, creates a worker, tests and admits it independently | PARTIAL | `worker_evolution_v01.py` orchestrates proposal → candidate build → independent exact-source test → existing admission → process-local registration. New `capability_acceptance_v01.py` adds a fail-closed passport completeness pre-gate: source/target pins, license, contract compatibility, test classes, recovery, runtime use, independent exact-digest verification, threat model and rollback. It returns only READY_FOR_INDEPENDENT_ACCEPTANCE, never ADMITTED. Eight regression tests are wired into CI. OS-isolated generated-code execution, durable deployment and autonomous authority remain unimplemented. |
| 7 — Parallel operation and switch | Compare old/new, verified rollback, independent acceptance, autonomy from source account | NOT_RUN | No accepted parallel-operation dossier or rollback drill |

## Capability-level status

| Capability | Target implementation | Status | Principal limitation |
|---|---|---|---|
| Intent / planner | `intent_runtime_v08.py`, `planner_v06.py` | PARTIAL | No unified semantic resolver and fully canonical intent contract integration |
| Authority / Decree | `authorize_intent` + `decree_verification_v01.py` | PARTIAL | Exact intent/action/scope/policy/expiry are checked; cryptographic key management and signature implementation remain external callbacks |
| Runtime | `runtime_v06.py`, `distributed_v09.py` | PARTIAL | Shared-filesystem multi-process coordination; no demonstrated multi-host deployment |
| Event journal / memory | JSONL journal, local snapshots, SQLite event journal | PARTIAL | Hash-linked data is not externally anchored; cross-system causal memory not unified |
| Orchestration | `planner_v06.py`, `distributed_v09.py` | PARTIAL | Worker discovery/admission and remote execution remain incomplete |
| Production | `genesis_pipeline_v07.py`, `real_video_runtime_v08.py` | PARTIAL | Real production remains paused; no full creative/production master run |
| Witness | `witness_v05.py`, final-master QA, visual QA | PARTIAL | Some checks share implementation dependencies; pixel QA is not aesthetic review |
| Epistemics | existing claim/evidence candidates in source repos | UNKNOWN / PARTIAL | Canonical cross-system epistemic model not admitted |
| Supervisor | `execution_supervisor_v01.py` | PARTIAL | Failover decision contract is tested; process lifecycle, leases in a real store, resource enforcement and runtime integration remain open |
| Evolution | `operator_space_v06.py`, `worker_admission_v01.py`, `admitted_worker_registry_v01.py`, `worker_evolution_v01.py` (PR #20) | PARTIAL | Orchestration and admission are composed, but code generation is injected, no OS sandbox is provisioned here, activation is process-local, and exact-head CI is pending |

## Gate D implementation increment — v0.1

- `decree_verification_v01.py`: fail-closed normative decision verification, separate from Authority identity/policy.
- `state_reconstruction_v01.py`: deterministic event replay, explicit UNKNOWN for unrecognized events, state snapshot bound to event head, optional external checkpoint comparison.
- `execution_supervisor_v01.py`: retry only after lease expiry and independent NOT_EXECUTED evidence bound to exact worker/execution/attempt.
- Regression suites: `test_decree_verification_v01.py`, `test_state_reconstruction_v01.py`, `test_execution_supervisor_v01.py`; wired into `genesis-v05-watch`.

The supervisor contract is now connected to the distributed queue: lease expiry alone cannot transfer a task; stale RUNNING tasks are BLOCKED until `authorize_failover()` validates an independent NOT_EXECUTED observation bound to the exact execution, worker and attempt. The persisted retry budget remains authoritative. This closes the unsafe automatic-takeover path, but Gate D remains PARTIAL until process-level supervision, independent checkpoint custody and controlled fault/recovery acceptance are demonstrated.

### Worker runtime source-binding increment — v0.1

PR #32 adds a fail-closed check to `worker_evolution_v01.py`: the trusted builder must attest that the callable it returns is bound to the exact SHA-256 of the source bytes independently tested and admitted. Missing or mismatched binding blocks before registry mutation. The exact-source binding tests pass in CI run 51203265439 on head `edbe145938a00740d822546e6b811592e1a66ef3650632f23675bfbb245504a3`.

This closes an accidental/mismatched source-to-callable gap but does not prove semantic equivalence of arbitrary callables. Full self-expansion remains PARTIAL until the builder constructs the callable from the pinned bytes (or an independently verified sandbox adapter), and deployment/authority are durable and independently accepted.

### Worker admission activation increment — v0.1

`admitted_worker_registry_v01.py` joins the evidence-only admission decision to a concrete `WorkerRegistry` activation boundary. It recomputes SHA-256 over the exact supplied source bytes, requires the existing fail-closed admission policy and signature-verifier decision, refuses to overwrite an existing capability, and writes `ADMISSION_ACCEPTED` followed by `WORKER_REGISTERED` to an fsync'd append-only SHA-256 hash-chained ledger. Tampering, missing verifier, source mismatch and duplicate capability are negative-tested. This is process-local registration, not worker code generation, durable deployment, OS sandbox provisioning or production authority; therefore full self-expansion remains ABSENT.

## Required artifact checklist

| Artifact | Required location | Status |
|---|---|---|
| Account atlas | `docs/migration/ACCOUNT_ATLAS.md` | PARTIAL |
| Source baseline | `docs/migration/SOURCE_BASELINE.md` | PARTIAL |
| Lineage | `docs/architecture/GENESIS_LINEAGE.md` | PARTIAL |
| Dependency graph | `docs/architecture/DEPENDENCY_GRAPH.md` | PARTIAL |
| Capability registry | `docs/architecture/CAPABILITY_REGISTRY.json` | PARTIAL |
| Contracts | `docs/architecture/CONTRACTS.md` | PARTIAL |
| Core manifest | `docs/architecture/CORE_MANIFEST.md` | PARTIAL |
| Threat model | `docs/security/THREAT_MODEL.md` | PARTIAL |
| Migration log | `docs/migration/MIGRATION_LOG.md` | PARTIAL |
| Migration acceptance | `docs/migration/MIGRATION_ACCEPTANCE.md` | PARTIAL |
| Known limitations | `docs/migration/KNOWN_LIMITATIONS.md` | PARTIAL |
| Rollback plan | `docs/migration/ROLLBACK_PLAN.md` | PARTIAL |
| Per-mechanism provenance | `docs/provenance/` | PARTIAL |

**No stage is declared complete solely because its document exists.** Each row must be closed by code, exact source/target revisions, tests, raw evidence and independent review.


## Additional executable governance checks in this wave

- `validate_source_baseline.py` validates the 92-row source inventory structure and deliberately reports scope `PARTIAL` because non-default refs, tags, releases, workflows and full source audits remain open.
- `validate_capability_registry.py` validates unique capability IDs and resolves every target/test/provenance reference.
- `worker_admission_v01.py` defines a fail-closed admission contract requiring pinned source, contract, positive/negative/failure-injection tests, sandbox profile, independent verifier, scoped authority and external signature verification. It does not create workers or execute the sandbox.


## Detailed Gate A–J mapping from plan v1.0

| Gate | Required outcome | Current status | Closure condition |
|---|---|---|---|
| A | Full account inventory: repositories, refs, releases, trees, workflows, licenses, checksums | PARTIAL | 92/92 repositories captured: 918 branches, 448 tags, 394 releases, 1,428 workflows, 920 recent runs, 22,957 tree entries, 0 truncated. Durable JSONL snapshots and SHA256SUMS committed. Dependency graph, secret scanning, file/dependency license audit, full Actions history, historical trees, Git LFS object verification and branch protection/rulesets remain open |
| B | Functional capability passports for all mechanisms and alternatives | PARTIAL | Inspect code, calls, tests, CI and runtime evidence for all 92 repositories |
| C | Canonical contracts v0.1 with property/negative tests and compatibility mappings | PARTIAL | Exact-head CI pass, cross-module integration and differential tests |
| D | Minimal Core: Intent, Authority, Decree, Journal, State, Runtime, Registry, Supervisor, Witness, Evidence | PARTIAL | Implement and verify missing authority, decree, state reconstruction and supervisor mechanisms |
| E | Resolve duplicates, harden sandbox/fail-closed, external journal checkpoints | NOT_RUN / PARTIAL | Comparative tests, independent checker and trusted external checkpoint |
| F | Real production artifact with Run Manifest and independent technical/semantic/artistic QA | BLOCKED | Current production pause remains; require the explicit production gate and human sign-offs |
| G | Self-discovered capability gap → build → sandbox → independent tests → admission | PARTIAL | Admission contract exists; full discovery/build/sandbox/activation/revocation cycle remains |
| H | Reproducible autonomous run including interruption, recovery, worker failure and re-verification | PARTIAL | A real child OS process is now hard-killed after fsynced events and a separately persisted checkpoint; replay verifies the anchor and correctly BLOCKS resumption without independent NOT_EXECUTED proof. Full media-run interruption/resume and restore acceptance remain open |
| I | Target GitHub home protected, reproducible and independent of source account | PARTIAL | Organization/repository exist; root and `.github/CODEOWNERS` both assign `@rtynbirf`; agent PR gate exists. Branch protection/rulesets, environments, backups and isolated operation are not yet verified |
| J | Parallel comparison, tested rollback and independent switching acceptance | NOT_RUN | Run side-by-side comparison and accepted rollback drill; separate switching decision |

The compact stages 0–7 in the earlier matrix map to these detailed gates: A–B → 0–1, C → 2, D → 3, E → 4, F → 5, G → 6, H–J → 7. The detailed Gate A–J sequence is retained because it distinguishes full autonomous operation, target-home hardening and final switching.

## Source capability evidence — first code-level batch (2026-12-22)

- Added `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json`: six source-pinned records for polymath-os, commons, genesis-v05, nemoy-svidetel, cell-rs and agryp.
- Every record carries source repository/ref/commit, code/test/workflow Git blob SHAs, repository-level license-file SHA, observed properties, limitations, target mapping and next acceptance tests.
- `CAPABILITY_REGISTRY.json` links the source evidence IDs; `validate_source_capability_evidence.py` checks pins, record shape and cross-references; CI runs `test_source_capability_evidence.py`.
- First-batch results: mandatory-Decree bypass in polymath-os; namespace isolation fallback in agryp; Nemoy dossier/trust-boundary and truncated-hash limitations; COMMONS journal/replay strengths and sandbox boundary; cell-rs second-language chain scope.
- No source repository was modified and no donor code was copied in this increment. genesis-v05 is an existing history import; its property acceptance remains partial.
- Gate B remains PARTIAL. Six source records are not a 92-repository functional audit; no candidate is admitted solely by this report.

## Source capability evidence — second comparison batch (2026-12-22)

- Added exact code/test/license pins for `singulyar`, `runtime-protocol` and `nous` to `SOURCE_CAPABILITY_EVIDENCE.json`.
- Runtime comparison: SINGULYAR's state machine preserves UNKNOWN/ABSENT/UNAVAILABLE distinctions, requires postcondition verification before CONFIRMED, and only fails over on NotExecuted. Its SQLite ledger has WAL/FULL, transactional append and checkpoint methods, but the inspected tests do not exercise that SQLite class and its hash implementation is shared with the runtime.
- Classification correction: `runtime-protocol` is a mathematical phase-transition model, not an operational execution runtime; removed it from CAP-RUNTIME source candidates and retained it as a research/model source.
- Ledger comparison: NOUS has a full SHA-256 canonical-JSON chain and tamper/deletion tests; its trust anchor is Git history and signing is deferred.
- No source repository was modified; no code was copied; no donor was admitted. Gate B remains PARTIAL.


## Gate D implementation increment — integrated Core v0.9 (2026-12-22)

- `genesis_core_v09.py` composes canonical Intent, mandatory Decree, separate Authority, intent-specific DAG, Runtime, hash-chained journal, persistent Artifact Registry, independent Witness, State reconstruction, Run Manifest and Release Gate.
- `independent_witness_v01.py` independently recomputes event hashes and artifact content hashes; `verify_media_file` separately re-hashes the exact final file and checks streams/duration with ffprobe.
- `execute_genesis_media` connects Core to `genesis_pipeline_v07.py`; it is restricted to sandbox mode and checks persistent paths under the supplied sandbox root.
- Release requires execute/release scopes, valid injected signature verifiers, persistent artifact storage, PASS evidence and an external checkpoint receipt.
- Automatic retry requests above zero are blocked until independently verified `NOT_EXECUTED` evidence is integrated.
- Tests: `test_genesis_core_v09.py`, `test_genesis_core_media_v09.py`, `test_one_run_real_media_v07.py`, existing distributed/Witness suite.
- Exact code revision: `e92bc17c2403ae64ccb038ed7008acf0433171770358adef86a2c283c5594698`; CI [51164260858](https://github.com/genesis-engine-project/genesis/actions/runs/51164260858) — SUCCESS. Media is synthetic test media; production release remains HOLD.
- Gate D remains PARTIAL: production key lifecycle, external checkpoint backend, OS-level worker sandbox and controlled process-interruption restore proof remain open.

## Source capability evidence — fourth comparison batch (2026-12-22)

- Added five source-pinned records: polymath-multiagent, factum, lex-domus, cell65-host and os-forge. The register now contains 19 unique source records across four bounded batches.
- Polymath-Multiagent contributes useful parallel orchestration, coroutine restart/quarantine, Docker policy and a durable USE evidence store. Direct admission is blocked by Docker-unavailable fallback, mutable image tag, fake-Docker tests and opt-in strict evidence.
- Factum is a scheduled repository-health monitor, not an artifact/release Witness; its chain is 48-bit.
- Lex-Domus has a claim FSM and SHA-256 data chain, but metadata fields are not hashed; complete-record hashing and mutation tests are required.
- cell65-host and os-forge were reclassified out of generic worker supervision/sandboxing.

## Core media integration — contract-level status

- GENESIS Core media adapter now runs a synthetic ffmpeg pipeline in sandbox mode, verifies the produced file with an independent implementation and ffprobe, persists an evidence bundle, and returns HOLD while release authority is absent.
- Exact-head CI for the synchronized tree is recorded in MIGRATION_LOG.md. This is a mechanism test, not a production episode run.
- The canonical apo-chemu project remains governed by PRODUCTION_PIPELINE.json and G0–G7. Its operational freeze is ACTIVE; project_status PAUSED, production_status BLOCKED, release_authorization SUSPENDED.
- The generic adapter is not yet wired to the canonical `scripts/real_video_engine.py` episode contract; its path confinement is not OS-level process isolation and its generic media QA does not yet enforce the full episode acceptance record.
- No production episode, master, package or release was generated or modified.


## Worker evolution implementation increment — v0.1 (PR #20)

The worker lifecycle is no longer represented only by separate discovery and admission components. `worker_evolution_v01.py` composes them into an explicit fail-closed orchestration boundary:

1. Record the capability gap and proposal in the caller-supplied evolution journal.
2. Build a candidate through an injected builder; verify candidate source metadata against the exact source bytes.
3. Run an injected independent test function against those exact bytes.
4. Reject FAIL/UNKNOWN outcomes, missing evidence references, producer/verifier identity collision, and evidence bound to a different source digest.
5. Pass the resulting candidate to the existing `admit_and_register_worker` policy/signature/ledger boundary.
6. Record the activation result. The returned scope explicitly limits success to process-local registration.

Five regression tests cover successful admission, failed independent testing, wrong-subject evidence, missing journal, and producer/verifier collision. The tests are wired into `.github/workflows/genesis-v05-watch.yml`.

**Verification state:** initial workflow run `51189943379` failed, but GitHub did not provide job steps or downloadable logs (the logs endpoint returned BlobNotFound). A job rerun was requested; the rerun is queued. No PASS is claimed until the rerun completes against the exact PR head.

**Remaining Gate F/G boundary:** the injected builder and test runner are extension points, not autonomous code generation or a security sandbox. No generated source is executed by this orchestrator. OS/container isolation, resource quotas, durable worker deployment, revocation, restart recovery, and independent adversarial acceptance remain open.


## Temporal integrity implementation increment — 2026-12-23

`temporal_integrity_v01.py` now evaluates each transition under the integrity-criteria revision effective at that event time. It rejects backdated/non-monotonic criteria revisions and out-of-order transitions, treats incomplete observations as UNKNOWN, keeps Integrity/Identity/Continuity separate, and records immutable hash-chained assessment receipts. Regression suite: `test_temporal_integrity_v01.py`, wired into `integrity-contracts.yml`.

Disposition remains PARTIAL until exact-head CI passes, criteria governance is independently authorized, external checkpoint custody is deployed, and adversarial challenge/review is completed. This increment does not ratify MCR or the Law.

## Immutable source-object verification increment — 2026-12-23

- Added `source_pin_verifier_v01.py`, a read-only verifier for the exact Git object identity behind every source-capability evidence record.
- For each unique `(source_repository, source_commit)`, it resolves the commit tree once and checks every cited license/evidence path is a Git blob with the recorded full blob SHA.
- Missing paths, non-blob entries and digest mismatches are FAIL. Inaccessible source repositories, API errors and truncated recursive trees are UNKNOWN; they are never converted into PASS or ABSENT.
- Added seven deterministic regression tests and `.github/workflows/source-pin-verification.yml` (pull request, manual and weekly scheduled execution; `contents: read` only).
- Exact verification on target HEAD `0f296ff6f0464ad983bb7168dd5e59c955ab97568b1fff89db722b230859421c`: 19/19 source records PASS, 105/105 Git blob pins verified, 0 FAIL, 0 UNKNOWN. GitHub Actions run `51260414332` SUCCESS; artifact `genesis-source-pin-verification` ID `17631134103`.
- This establishes immutable object identity only. It does not prove source behavior, test validity, licensing obligations, capability equivalence, or donor admission. Gate B remains PARTIAL until functional passports, full dependency/call graph and independent property acceptance are complete.
