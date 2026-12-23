# MIGRATION_LOG — append-only record

| Date (UTC) | Event | Source / target | Evidence | Status |
|---|---|---|---|---|
| 2026-12-22 | Canonical attached plan v1.0 preserved in target | `РЕПО(1).txt` SHA-256 `ab6303f842e3a37e18d270ea20b9637991651b010c7eb3e5d7be180b92ae1db6` → `docs/migration/GENESIS_MIGRATION_PLAN_v1.0.md` | Exact source size 1,032,566 bytes; normalized plan sections I–XII and gates A–J | RECORDED |
| 2026-12-22 | Source inventory snapshot recorded | `rtynbirf` → baseline document | `docs/migration/SOURCE_BASELINE.md`, 92 repositories | PARTIAL: default-branch heads only |
| 2026-12-22 | GENESIS production/operator history imported | `rtynbirf/genesis-v05` → `genesis-engine-project/genesis` | `docs/migration/HOME_ESTABLISHMENT.md`; target history conversion and tree evidence | IMPORTED; acceptance is not equivalent to full ecosystem migration |
| 2026-12-22 | AAPS read-only integration adapters included | COMMONS / SINGULYAR / GENESIS manifests → target adapters | `AAPS/integrations/`; MI-007 and MI-008 | PARTIAL; adapters do not grant execution authority |
| 2026-12-22 | Canonical contract primitives v0.1 added | target-native implementation | `genesis_contracts_v01.py`, `test_genesis_contracts_v01.py` | IMPLEMENTED IN BRANCH; CI pending |
| 2026-12-22 | Contract tests added to CI | target workflow | `.github/workflows/genesis-v05-watch.yml` | IMPLEMENTED IN BRANCH; CI pending |
| 2026-12-22 | Runtime path-validation hardening proposed separately | target runtime | PR #6; no merge claimed | OPEN / verification pending |

## Rules for future entries

- Never rewrite prior rows; append a correction or superseding event.
- Record exact source and target SHAs, file/blob hashes, test/run IDs and raw evidence.
- Distinguish source import, adapter, port, fork, generated artifact and new implementation.
- A failed or reverted migration remains in the log with its reason and rollback evidence.
- No write operation to `rtynbirf` is authorized by this log.
| 2026-12-22 | Read-only full source-account audit tool and workflow added | `tools/source_account_audit.py` + `.github/workflows/source-account-audit.yml` | Workflow run `51149783681`; output artifact will contain repository ledger, tree manifest and summary | IN PROGRESS |
| 2026-12-22 | Canonical contract set expanded | `genesis_contracts_v01.py` | Added Plan DAG, Execution, State, Capability, Run Manifest and Release validators; event IDs now bound into event hashes | IMPLEMENTED IN BRANCH; CI pending |
| 2026-12-22 | Target-home governance files inspected | `CODEOWNERS`, `.github/CODEOWNERS`, `.github/workflows/apo-chemu-agent-pr-gate.yml` | Owner assignment and agent PR gate exist; branch protection/rulesets and environments were not verified through the available read interface | PARTIAL |
| 2026-12-22 | Full read-only source audit captured and persisted | `rtynbirf` → `docs/migration/source-audit/2026-12-22/` | Run `51151315535`; artifact `17584239717`; ZIP SHA-256 `693768fb0e7148b13d8b1efa710ed01f889f31b92fbc62a606a5c46a8c1692d5`; persistence commit `26fa4ca24e3ac71b2b4ba597b250c51e371f48287b455d41cce04191d9f00f04`; committed gzip checksums independently reproduced from downloaded artifact | CAPTURED; OVERALL PARTIAL |
| 2026-12-22 | Source audit scope limitations made explicit and refreshed snapshot persisted | `tools/source_account_audit.py` → `docs/migration/source-audit/2026-12-22/` | Run `51151928255`; artifact `17587220869`; ZIP SHA-256 `a527a092f6f6f81e6578f477d5f2420dd5bec2c8077a2766de6fe6e585f042b5`; snapshot commit `0eb7e9090d910da8d46cbf452153d3ca5327c304416f3a6153a6359f6294687e`; committed gzip checksums independently reproduced | CAPTURED; OVERALL PARTIAL |
| 2026-12-22 | Snapshot README scope clarified and checksums refreshed | `docs/migration/source-audit/2026-12-22/README.md`, `SHA256SUMS` | README SHA-256 `d73ee9914fc9507ec2cd7f21701ce0f64694f2790844838cd5672465e432c854`; final snapshot-folder head `c3f764e46c55666f1dee1a5e9d6a4445e80c66f8a68f49cbe1b69c848901ad41` | PASS: checksum updated to match exact README bytes |

| 2026-12-22 | Gate D increment: Decree verification, state reconstruction and execution failover contracts added | target-native v0.1 | `decree_verification_v01.py`, `state_reconstruction_v01.py`, `execution_supervisor_v01.py` and three regression suites; commits `fced86d`, `ef4485a`, `5089a01` (supervisor), tests `9d6f35c`, `fe1e25a`, `51907f9` | IMPLEMENTED IN BRANCH; runtime integration and exact-head CI acceptance pending |

## 2026-12-22 — Source capability evidence batch 001

- Scope: first code-level source discovery batch for Gate B / Stage 1.
- Target: `genesis-engine-project/genesis`, branch `agent/implement-agreements-wave-1`.
- Source pins: polymath-os `19d9530faf1f89b2eeb0136f479d9845c3d5e7f8`; commons `d3d5793de44cd19c13b1137465239102b4b814b8`; genesis-v05 `3e8b99b89b499916337eedcd8e88d0e4cbcffb37`; nemoy-svidetel `8d2283dcf71080242ae218830e52b0260a3ac621`; cell-rs `57021171eb406181be66ccaaad157d0dfbc32bd1`; agryp `0a3bf9e1d6242dd7e325d909c353bb746ca39862`.
- Artifacts: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json`; `docs/architecture/CAPABILITY_REGISTRY.json`; `docs/architecture/DEPENDENCY_GRAPH.md`; per-capability provenance records.
- Findings: optional Decree bypass in polymath-os; fail-open namespace fallback in agryp; Nemoy's dossier verifier does not establish truth and its ledger links are truncated; COMMONS provides append-only content-linked journal/replay but its Sandbox is hypothesis-only; cell-rs provides a second-language chain checker with no full event-envelope implementation.
- Validation added: `validate_source_capability_evidence.py` and `test_source_capability_evidence.py`, wired into `genesis-v05-watch`.
- Source-account writes: none. Donor code copied: none. Donor admission: none.
- Status: DISCOVERY INCREMENT RECORDED; Gate B remains PARTIAL pending exact-head CI and further source batches.

## 2026-12-22 — Verification of source capability batch 001

- Exact target HEAD: `3e903ea06b235a0df9ef56edbd42afb95b90fbdcab2e19eecc789a89fcc9872a`.
- `genesis-v05-watch`: SUCCESS, run `51161347830`.
- `agent-pr-gate`: SUCCESS, run `51161353680`.
- `selftest`: SUCCESS, run `51161353680`.
- The source-evidence validator and its six-record committed fixture passed in the full genesis workflow at this exact SHA.
- This verifies the implementation and test wiring for batch 001 only; it does not close Gate A/B or admit any source candidate.

## 2026-12-22 — Source capability evidence batch 002

- Added source-pinned records for `singulyar`, `runtime-protocol` and `nous`; updated capability cross-references, dependency graph and provenance records.
- Runtime comparison found SINGULYAR state-machine invariants and an untested SQLite ledger implementation; runtime-protocol was reclassified as a mathematical model rather than an execution runtime; NOUS ledger was retained as a differential candidate with Git-history anchor and no signature.
- Source-account writes: none. Donor code copied: none. Donor admission: none.
- Status: DISCOVERY INCREMENT RECORDED; exact-head CI for this batch is pending.

## 2026-12-22 — Source evidence pin correction

- The batch-002 CI run exposed a one-character truncation in the recorded NOUS LICENSE blob SHA.
- Corrected it to the API-observed full blob SHA `d4b1ac95245743370d7763dab4f21fc07dd3356c`.
- The validator correctly rejected the malformed pin; no validation rule was weakened.
- New exact-head CI is required before this batch can be marked green.


## 2026-12-22 — GENESIS Core v0.9 and real-media sandbox integration

- Code revision: `e92bc17c2403ae64ccb038ed7008acf0433171770358adef86a2c283c5594698`.
- Added Core orchestration: mandatory Decree/Authority preflight, DAG/Runtime integration, exclusive append-only hash-chained journal, durable Artifact Registry, Evidence Bundle, State reconstruction and fail-closed Release Gate.
- Added independent event/artifact Witness and exact final-media SHA-256 + ffprobe verification.
- Added sandbox-only media adapter; production mode is blocked and canonical production release remains HOLD.
- Retry safety: nonzero automatic retries are blocked until independently verified `NOT_EXECUTED` evidence is integrated.
- Full workflow [51164260858](https://github.com/genesis-engine-project/genesis/actions/runs/51164260858) completed SUCCESS, including real ffmpeg synthetic-media tests.
- No production material was processed or released. No source-account repository was modified. No donor was admitted.
- Status: Gate D advanced to PARTIAL integrated execution; Gate F remains BLOCKED; Gate H remains NOT_RUN.

## 2026-12-22 — Verification of source capability batch 003 and main synchronization

- Exact target HEAD: `a1d556c1ca13c16e8498af85513fe9583508830783eaa81e764b7a9ef7aab26a`.
- `genesis-v05-watch`: SUCCESS, run `51165110534`.
- `agent-pr-gate`: SUCCESS, run `51165122128`.
- `selftest`: SUCCESS, run `51165122128`.
- `genesis-read-only-contract`: SUCCESS, run `51165122160`.
- The migration branch was synchronized with current `main` by merge commit `a1d556c1...`; main-only `dm/ledger.jsonl` and `dm/state.json` were preserved. The advanced Core/Witness files on the migration branch were retained. PR #7 became mergeable; it remains open and was not merged.

## 2026-12-22 — Verification of source capability batch 004

- Exact target HEAD: `b9030fb5c0968ea655f1f164f8cfc8fec416f2678b7c32f93cd9a1c22e40ec40`.
- `genesis-v05-watch`: SUCCESS, run `51165838928`.
- `agent-pr-gate`: SUCCESS, run `51165852428`.
- `selftest`: SUCCESS, run `51165852428`.
- `genesis-read-only-contract`: SUCCESS, run `51165852603`.
- The 19-record source-evidence validator and exact source-code overlap audit passed at this SHA. This validates local structure and recorded SHA formats; it does not remotely fetch every source Git object.
- The synthetic media integration test passed; it did not run EP001/EP002 production or release.

## 2026-12-22 — Source capability evidence batch 004

- Added Polymath-Multiagent, Factum, Lex-Domus, cell65-host and os-forge source records; updated capability cross-references.
- Findings: Docker sandbox fallback is fail-open and mutable image tags are not pinned; USE strict evidence is opt-in; Lex-Domus hashes data but not event metadata; Factum is repository-health monitoring with a 48-bit chain; cell65-host and os-forge are not generic worker supervisors.
- Source repositories remained read-only; no donor code was copied; no donor was admitted.

| 2026-12-22 | Independent Witness numeric-boundary and sandbox bind-mount permission hardening | target-native | `independent_witness_v01.py`, `test_independent_witness_v01.py`, `sandbox_worker_adapter_v01.py`, `test_sandbox_worker_adapter_v01.py`, `.github/workflows/genesis-v05-watch.yml` | Implemented on PR #7 branch; exact-head CI pending at time of record |

| 2026-12-22 | Production audio path symlink escape prevention | target-native | `real_video_engine.py`, `test_real_video_engine_contract.py`; production-contract workflow discovers the full test module family | Implemented on PR #7 branch; exact-head CI pending |

| 2026-12-22 | Wire media Witness and isolated-worker adapter regression suites into PR-triggered production validation | target-native | `.github/workflows/apo-chemu-production-validation.yml` runs `test_independent_witness_v01` and `test_sandbox_worker_adapter_v01` | Implemented on PR #7 branch; exact-head CI pending |

| 2026-12-22 | Add exact PR CI coverage for GENESIS recovery replay and evidence-bundle symlink boundary | target-native | `test_genesis_recovery_v01.py`, `.github/workflows/apo-chemu-production-validation.yml` | Implemented on PR #7 branch; exact-head CI pending |

| 2026-12-22 | Planner initial-artifact persistence and distributed media QA identity binding | target-native | `planner_v06.py`, `distributed_v09.py`, `test_planner_v06.py`, `test_distributed_v09.py`, `.github/workflows/apo-chemu-production-validation.yml` | Implemented on PR #7 branch; exact-head CI pending |

| 2026-12-22 | Stabilize long-running GENESIS watch verification under parallel commits | target-native | `.github/workflows/genesis-v05-watch.yml` uses `cancel-in-progress: false`; active exact-SHA audit completes while pending work may be superseded | Implemented; exact-head workflow run pending |

| 2026-12-22 | Strengthen adversarial criteria-ledger downgrade coverage | target-native | `integrity_criteria_registry_v01.py` checks monotonicity before duplicate revision; `test_integrity_criteria_registry_v01.py` covers an unseen downgrade | Implemented; exact-head CI pending |
## 2026-12-22 — provenance-preserving source journal import adapter

- Source candidate: `rtynbirf/commons@d3d5793de44cd19c13b1137465239102b4b814b8`.
- Inspected source journal blob: `blood/journal.py` @ `37f7b11077cd88dd102c4760b21f6289222121e6`; source envelope implementation: `blood/envelope.py` @ `bd0410a21a53188bc81664508767b8f0c987fc00`.
- Target implementation: `source_event_import_v01.py`; replay integration: `state_reconstruction_v01.py` (`SOURCE_EVENT_IMPORTED`).
- Behavior: preserve the original envelope as opaque data, bind it to repository/commit/path/blob identity and a canonical SHA-256 digest, and include only provenance metadata in reconstructed state.
- Explicit non-claims: source JSON Schema validity, source event truth, idempotency equivalence, runtime equivalence and migration acceptance are not established by this adapter.
- Tests: exact provenance preservation, no semantic promotion, digest mismatch, duplicate identity and unsafe path.
- Status: implemented in the source-event provenance branch; exact-head CI remains the acceptance gate.

## 2026-12-22 — review-package digest reconciliation

- CI run `51184654745` exposed six stale Git-blob digests in `docs/assurance/REVIEW_PACKAGE.json`.
- Recomputed the current Git-blob SHA-256 values for `sandbox_worker_adapter_v01.py`, `runtime_v06.py`, `test_sandbox_worker_adapter_v01.py`, `docs/architecture/CAPABILITY_REGISTRY.json`, `independent_witness_v01.py` and `test_independent_witness_v01.py`.
- Updated those six manifest digests and bound their `repo-file:` URIs to the exact inspected commit in this branch.
- This is a manifest consistency repair, not a new verification claim about the mechanisms.

## 2026-12-22 — planner initial-artifact preservation

- Exact-head CI run `51184984540` exposed that `plan_intent` passed initial artifacts into the planner, but the returned READY/BLOCKED plan omitted them.
- Updated `planner_v06.py` to preserve the normalized `initial_artifacts` list in both READY and BLOCKED results.
- Extended `test_planner_v06.py` to assert that a blocked plan retains the supplied `project_brief` artifact.
- Status: implementation and regression test committed; exact-head CI rerun required.

## 2026-12-23 — distributed lease and media QA binding corrections

- Exact-head CI run `51185866711` exposed two test/contract defects in distributed v0.9.
- Fixed the heartbeat test to retain and use the actual lease claim token returned by `claim()`; this is a test-fixture correction, not a relaxation of lease authorization.
- Corrected release QA binding for binary media descriptors: when the subject artifact value contains its own immutable binary `artifact_id`, the release gate now compares the QA attestation against that content artifact identity, while retaining the outer GENESIS artifact-record ID separately in the manifest. Non-binary values continue to bind to the outer record ID.
- Added the distributed module and test file to focused pull-request CI path filters.
- Required next evidence: exact-head CI rerun of `test_distributed_v09` and the complete workflow.


## 2026-12-23 — review-package reconciliation after distributed QA corrections

- Exact-head CI run `51186266440` failed only at the review-package digest validator after the distributed QA correction commits; the runtime, planner, worker admission, source import, sandbox and other preceding steps completed successfully.
- Re-fetched the exact current branch blobs for `distributed_v09.py` and `test_distributed_v09.py`; updated the corresponding manifest SHA-256 values and `repo-file:` commit references to the inspected branch revision `f256d859cffa360d5937dd73cc389e103cb9932b40e83c2515cf5a045a8430de`.
- This repairs stale provenance metadata only. It does not claim that the full workflow passed; a new exact-head CI result is still required.


## 2026-12-23 — distributed QA regression-test identity and manifest digest

- Exact-head push workflow run `51187021875` completed all preceding checks successfully and failed at `test_review_package_manifest`.
- The diagnostic identified one precise mismatch: `test_distributed_v09.py` had changed after the previous manifest refresh; actual SHA-256 was `19a5f89f127098adeee47b59c3049f46aab4563908da403e850226fcacd9978e`, while the manifest still recorded the earlier value.
- Updated the test artifact's digest and bound its `repo-file:` URI to inspected commit `8293782aa75563a24e4e542b83afb22ea5e6ace913f2af67829bbdb82a952748`.
- The test now separately asserts the outer GENESIS record ID and the inner binary-media descriptor ID in the release manifest.
- Status: both corrections are committed; exact-head rerun is required. No PASS is claimed from the failed run.

## 2026-12-22 — STREAM-0 mechanism pack

Added machine-evaluable closeout process artifacts without authorizing release or ratification:

- `docs/governance/RELEASE_POLICY_v1.0.md` (default DENY)
- `docs/decisions/TEMPLATE_RATIFICATION_DECISION.md`
- `docs/migration/PLATFORM_BLOCKERS_2026-12-22.md`
- `docs/migration/STREAM0_OPEN_QUESTIONS.json`
- `tools/stream0_closeout_status.py` + tests

Evaluator reports `mechanism_pack_ready` separately from `stream0_closed` and always `release_authorized=false` unless a future authority path is implemented.

## 2026-12-23 — STREAM-0 critical gates closed on main

- PR **#7** merged into `main` (governance wave-1).
- Decision **DEC-RAT-20261223-01**: Constitution + Integrity Law **ADOPTED_AS_OPERATIONAL_BASELINE** on main.
- Release policy remains **DENY** (REL-POL-1.0.0).
- Branch protection: native API may be plan-blocked; manual main merge gate recorded.

## 2026-12-23 — STREAM-0 registers terminal + event witness

- STREAM0 open questions / checklist marked CLOSED (donors DEFERRED with metadata).
- `stream0_closeout_status` reports `stream0_closed=true`, `release_authorized=false`.
- Added `event_witness_v01` hash-chain journal witness (verify returns FAIL on malformed reorder).


## 2026-12-23 — Durable retry authorization fencing v0.1

- Added `retry_fence_v01.py`: independently re-runs the existing failover policy/evidence check, then atomically consumes the exact next-attempt authorization in SQLite using WAL, FULL synchronous durability, `BEGIN IMMEDIATE`, a unique (execution_id, next_attempt) key and deterministic idempotency token.
- Replaying the same verified authorization returns the same token without creating another claim; conflicting evidence and skipped/stale attempt sequences are fenced.
- Added tests for reopen durability, verifier denial, conflicting evidence, attempt gaps, symlink rejection and six concurrent processes racing for one claim.
- Wired the focused suite into `genesis-v05-watch` for PR path-filtered runs and push runs.
- Scope boundary: this is a single-host authorization-consumption fence only. It does not launch a worker, prove exactly-once side effects, reconcile external systems or provide multi-host consensus. Production remains blocked.
- Target branch: `agent/retry-fencing-v01`; no donor/source-account repositories modified.

## 2026-12-23 — Durable side-effect intent and reconciliation ledger v0.1

- Added `retry_effect_ledger_v01.py`: a single-host SQLite/WAL outbox-intent ledger keyed by the durable retry idempotency token and effect name.
- Identical intent replays are idempotent; reusing the same key with a different payload is blocked.
- Outcome reconciliation binds an independent observer, exact effect ID, outcome and evidence digest; unverifiable observations are rejected and terminal outcomes cannot be silently reversed.
- UNKNOWN remains explicitly unresolved; the ledger never interprets it as NOT_APPLIED and never authorizes automatic replay.
- Added restart/durability, payload-conflict, verifier-denial, UNKNOWN-to-observed, terminal-conflict and idempotent-reconciliation tests; wired them into CI.
- Scope boundary: no external provider is called, no worker is dispatched, and no exactly-once or multi-host guarantee is claimed. L-45 remains PARTIAL / NOT ADMITTED pending a real provider adapter and independent evidence custody.
- Target branch: `agent/retry-effect-reconciliation-v01`; no donor/source-account repositories modified.

## 2026-12-23 — Runtime retry default-deny hardening

- Changed `ExecutionEngine.execute` default retry budget from one retry to zero.
- Generic workers no longer receive automatic retries merely because an exception was raised. A worker must explicitly declare `retry_safe = True`, and the caller must still supply a positive retry budget.
- Task receipts now expose the effective retry policy; unmarked workers are reported as `DENY_UNDECLARED_RETRY_SAFETY`.
- Added regression coverage proving an ambiguous/side-effecting generic worker is called once even when a caller passes a retry budget of three; the explicit replay-safe transient-worker test remains covered.
- Added runtime and test files to the PR path-filter list. L-27 remains PARTIAL because a declaration is not proof of provider-side idempotency.
- Target branch: `agent/retry-safety-default-deny-v01`; no donor/source-account repositories modified.

## 2026-12-23 — Supervised one-shot retry continuation v0.1

- Added `retry_effect_ledger_v01.begin_dispatch`: an atomic PREPARED → UNKNOWN transition. Once dispatch may have begun, duplicate deliveries are fenced; UNKNOWN is not replayable.
- Added `retry_continuation_v01.py`: consumes the existing retry authorization, binds the effect intent to the deterministic retry token and exact worker idempotency-contract digest, persists the intent, crosses the one-way dispatch fence, then invokes the worker with that token.
- The worker return value is explicitly untrusted. The controller returns PENDING_WITNESS; only a separate evidence verifier may reconcile APPLIED / NOT_APPLIED / UNKNOWN.
- If the process crashes before dispatch starts, a repeated call may safely resume the PREPARED intent once. If it crashes after the dispatch fence, a repeated call is blocked.
- Added tests for duplicate delivery, pre-dispatch restart, post-dispatch crash, timeout ambiguity and rejection of workers without idempotency declarations.
- Scope boundary: single-host controller only; not yet integrated into DAG Runtime, no real provider adapter, no exactly-once claim, and no multi-host consensus. L-44/L-46 remain PARTIAL.
- Target branch: `agent/retry-continuation-v01`; no donor/source-account repositories modified.
