## 2026-12-23 — per-capability passport completeness gate

- Target: `genesis-engine-project/genesis`, branch `agent/capability-passport-gate-v01`.
- Added `capability_acceptance_v01.py` with strict source/target pins, license review, contract compatibility, positive/negative/boundary/mutation/failure/recovery test evidence, runtime-use evidence, independent exact-target-digest verification, threat-model review, rollback and limitation requirements.
- Added eight negative/positive regression tests and wired them into `genesis-v05-watch`.
- Registered the gate under `CAP-EVOLUTION-001` and documented its boundary.
- The positive state is only `READY_FOR_INDEPENDENT_ACCEPTANCE`; no capability is admitted and no execution authority is granted.
- Status: IMPLEMENTED IN BRANCH; exact-head CI pending. Gates B and G remain PARTIAL.

## 2026-12-23 — controlled OS-process-kill recovery drill

- Target: `genesis-engine-project/genesis`; PR #44; exact tested HEAD `2fc6f1255a2974c25ddc14e0a306e28382de7f0944ca7639363291385cbd8ab3`.
- Added `test_os_process_kill_preserves_checkpointed_state_and_fails_closed` to `test_genesis_recovery_v01.py`.
- The test starts a separate Python process, appends fsynced hash-chained events, persists the checkpoint receipt outside the child process, confirms durable state, then terminates the child with an OS kill.
- Recovery replays the journal and verifies the separately persisted checkpoint. With an interrupted worker and no independently verified `NOT_EXECUTED` observation, it returns `BLOCKED`, `resume_allowed=false`, and `retry_executed=false`.
- Exact-head GitHub Actions: push run [51264896764](https://github.com/genesis-engine-project/genesis/actions/runs/51264896764) — SUCCESS; PR checks [51264904505](https://github.com/genesis-engine-project/genesis/actions/runs/51264904505) and [51264904666](https://github.com/genesis-engine-project/genesis/actions/runs/51264904666) — SUCCESS.
- Review-package digest for `docs/migration/KNOWN_LIMITATIONS.md` refreshed and its fail-closed validation passed.
- Gate H / L-10 advance only to `PARTIAL`. This drill proves process termination and fail-closed replay for a checkpointed journal; it does not prove complete media/artifact restore, external anchor custody in production, multi-host recovery, rollback acceptance or production authorization.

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

## 2026-12-24 — Post-audit roadmap published

- `docs/migration/ROADMAP_POST_AUDIT_P0_2026-12-24.md` — binding TZ / streams A–F
- `docs/migration/ROADMAP_POST_AUDIT_CHECKLIST.json`
- `docs/assurance/FAULT_INJECTION_PLAN_v1.md` (D0)
- `docs/assurance/DEFECT_REGISTRY.json`
- Production freeze held; retry stack blocked on fault-injection


## 2026-12-24 — Human Token delegation connected to GENESIS Core

- Target: PR #120, branch `law/human-token-agent-work-v1`; exact branch HEAD at submission `459f18bc056c2858e6b4340453f1ccbda3447ee15a4062adde37b960940e5d9f`.
- Added `human_token_delegation_v01.py`: fail-closed adapter. A trusted resolver must validate the presented token and return canonical Decree + Authority Decision, trust policies and signature-verifier callbacks.
- Connected `execute_genesis` in `genesis_core_v09.py`: when a human token is supplied, the adapter resolves it before planning; Core then independently invokes the existing Decree and Authority gates. Existing direct-authority call sites remain compatible.
- Raw token is not returned or persisted. Only a SHA-256 fingerprint is exposed; the fingerprint is correlation metadata, not proof of authenticity.
- Added adapter tests and Core integration tests for successful delegated execution, missing resolver, incomplete resolution, unavailable verifier and resolver error.
- Added focused workflow `human-token-delegation-v01` to run the adapter and Core integration suites; full suite, agent PR gate and integrity-contract workflow also triggered on the exact PR head.
- Exact-head CI at log entry: queued/pending (run IDs 51637799596, 51637799511, 51637799485, 51637799583); no PASS claimed.
- Remaining external dependencies: production token registry, cryptographic key custody, revocation service and deployed signer/verifier infrastructure. This PR implements the integration boundary, not those services.
- Status: IMPLEMENTED IN BRANCH; exact-head CI pending; PR not merged.


## 2026-12-24 — Superseding clarification: human key is direct-use, non-disclosure credential

This entry supersedes the earlier token-fingerprint handling described above. The human-provided token/key is used in memory only by the delegated target resolver. No hash, fingerprint, mask, derived identifier, echo, or copy is generated for logs or evidence. Logs may record only whether delegated access was used and the operation outcome. The key must not be published, committed, embedded in prompts/reports/artifacts, or forwarded to unrelated people, agents, models, tools, or services. No generic warning or repeated confirmation is shown to the human merely because they supplied the key; only concrete operational failures are reported. This rule is now explicit in root `AGENTS.md`, the Human Token law, and `docs/architecture/CONTRACTS.md`; the adapter and tests were updated accordingly. Use remains bounded to the human's delegated target and task.
