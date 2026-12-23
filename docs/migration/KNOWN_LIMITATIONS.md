# KNOWN_LIMITATIONS — explicit open states

| ID | Limitation | Status | Consequence / closure evidence |
|---|---|---|---|
| L-01 | All 92 repositories have metadata/ref/workflow/tree snapshots, but not a full code/runtime/license/CI semantic audit | PARTIAL | Complete code/runtime/license/dependency and secret audit before final disposition |
| L-02 | Branches, tags, releases, workflow definitions and a recent Actions sample are captured; complete Actions history and historical trees across commits are not | PARTIAL | Capture full history where required and preserve historical tree states |
| L-03 | Canonical contracts v0.1 are not yet integrated into all legacy modules | PARTIAL | Adapters and differential tests |
| L-04 | Authority approval strings are not cryptographically authenticated decisions | PARTIAL | Key policy, signature verification, expiry/revocation and negative tests |
| L-05 | Runtime distributed store is shared-filesystem/multi-process, not proven multi-host | PARTIAL | Real multi-host deployment and failure tests |
| L-06 | Hash-linked event history has no independent external checkpoint | ABSENT | Independent signed checkpoint and restore verification |
| L-07 | Witness shares some imported primitives with producer-side code | PARTIAL | Independent implementation and common-mode analysis |
| L-08 | Pixel-statistical visual QA is not aesthetic/editorial/semantic QA | PARTIAL | Independent human and semantic review protocols |
| L-09 | No full self-expanding worker admission cycle is proven | ABSENT | System-discovered gap and independently accepted worker |
| L-10 | Full end-to-end restore/rollback drill is not yet accepted; a controlled OS-process-kill recovery drill now exists | PARTIAL | Current test proves checkpointed journal survives hard process termination and recovery fails closed; still require media/artifact restore, external anchor custody, exact artifact re-verification and independent rollback acceptance |
| L-11 | Current production pipeline is paused; real EP003 production run is not authorized | BLOCKED | Only the owner-defined production gate may lift the pause |
| L-12 | No proof yet that routine target operation is independent of all source-account resources | UNKNOWN | Clean isolated clone/run with source account unavailable |
| L-13 | No final selection among competing donor implementations | NOT_RUN by design | Comparative tests under canonical contracts |
| L-14 | Semantic-core equality proposition remains a research hypothesis | UNKNOWN | Operational definition, counterexamples and independent validation |

No limitation is closed by changing this table alone. Closure requires a new evidence record and an append-only migration log entry.

| L-15 | Source baseline does not yet include Git LFS object verification or branch-protection/ruleset inventory across all 92 repositories | NOT_RUN | Audit LFS objects and branch/ruleset configuration where API permissions permit |

| L-16 | Only six source capability families have code-level evidence passports; the remaining source account has not received a full functional/runtime audit | PARTIAL | Continue bounded batches until all relevant capabilities and alternatives have exact code, tests, CI, dependency and runtime-use evidence |
| L-17 | Candidate polymath-os runtime permits execution when no DecreeLog is attached | BLOCKED for direct adoption | Mandatory Decree absence must fail closed; add differential tests against target Decree contract |
| L-18 | agryp namespace setup can fall back to ordinary fork after clone failure | BLOCKED for strict isolation | Force namespace failure and prove that a worker requiring isolation does not start |
| L-19 | Nemoy witness dossier checker does not re-decide truth; ledger uses 48-bit links and a fixed in-code anchor | PARTIAL | Separate verifier trust domain, full-length hash, independently retained signed checkpoint and raw-input recomputation |
| L-20 | COMMONS Sandbox API records unverified hypotheses; it is not an OS/process sandbox | PARTIAL | Keep hypothesis journaling separate from actual worker isolation; review jsonschema dependency and external anchor custody |

These findings are discovery evidence only. They do not authorize copying or admission of any source mechanism.

| L-21 | `singulyar/sqlite_ledger.py` has WAL/checkpoint mechanisms but the inspected test suite does not exercise the SQLite class; its hash primitive is shared with the runtime | PARTIAL | Add direct SQLite crash/reopen, transaction, mutation and independent-checkpoint tests before admission |
| L-22 | `runtime-protocol` is a mathematical phase-transition model, not a demonstrated production execution runtime | RECLASSIFIED | Keep it in research/model lineage; do not select it as an execution engine without a separate real worker implementation |
| L-23 | `nous` ledger's external anchor is Git history and signing is deferred | PARTIAL | Independent signed checkpoint and separate trust-domain storage remain necessary |


| L-24 | Core media mode confines persistent paths to a sandbox root but does not isolate provider processes, network access, credentials or host resources | PARTIAL | Add OS-level sandbox/container policy, resource limits, isolated credentials and adversarial escape tests before admitting untrusted workers |
| L-25 | Core requires an external checkpoint writer/verifier but no production checkpoint custody backend is installed | ABSENT | Implement separately stored, signed, independently verifiable checkpoints and deletion/rewrite recovery tests |
| L-26 | Decree and Authority signature verification are injected callbacks; production key registry, rotation, revocation and signer attestation are absent | ABSENT | Implement reviewed cryptographic key lifecycle and test expired/revoked/wrong-scope/unavailable verifier cases |
| L-27 | Runtime retries are now default-deny and require an explicit worker `retry_safe=True` declaration plus a caller-supplied retry budget; this declaration is a worker contract, not independent proof of external side-effect idempotency | PARTIAL | Bind retry-safe declarations to reviewed capability contracts; for side-effecting work require downstream idempotency and independent reconciliation; do not infer exactly-once execution |
| L-28 | Independent media Witness verifies bytes, streams and duration; semantic, editorial, rights and aesthetic QA are not part of this adapter | PARTIAL | Add separate claim-specific semantic/editorial/rights evidence; no technical PASS may imply artistic acceptance |
| L-29 | Real project production remains paused; only synthetic test media was generated in CI | BLOCKED | Keep production disabled until the existing production pause is explicitly lifted with required human sign-offs |
| L-30 | Core can reconstruct state from a complete journal but does not yet resume an interrupted media run with proven exactly-once/idempotent side effects | NOT_RUN | Add controlled process-kill, restore, duplicate delivery and post-recovery independent verification tests |

| L-29 | Polymath Docker sandbox is opt-in, defaults off and falls back to local RLIMIT if Docker is unavailable; image tag is mutable | BLOCKED for mandatory isolation | Required Docker/container isolation must fail closed; pin image by digest and run real-daemon negative tests |
| L-30 | Polymath USE strict-evidence gate defaults off | PARTIAL | Force strict evidence for protected claim promotion; reject bypass paths |
| L-31 | Lex-Domus SHA-256 chain hashes data payload but not sequence/time/type/note/source metadata | BLOCKED as complete event journal | Hash the complete canonical record and test independent metadata mutation |
| L-32 | Factum, Nemoy and Polymath witness compatibility paths use 12-hex truncated links | BLOCKED as release checkpoint | Use full-length hash and separately retained signed checkpoint |
| L-33 | cell65-host is a network/Codespaces node and os-forge is an ISO builder, not worker supervisor/sandbox | RECLASSIFIED | Remove from worker-supervisor shortlist; retain only for their actual infrastructure roles |
| L-34 | GENESIS media adapter confines workspace paths but does not establish OS process/container isolation; configured command runs via subprocess | BLOCKED for untrusted production execution | Require a real fail-closed sandbox runner with no network, resource caps, non-root, pinned image and no local fallback |
| L-35 | Generic media QA checks stream presence and minimum duration, not full episode acceptance (duration, dimensions, FPS, audio, voice windows, captions, luma/flash, derivatives, human reviews) | PARTIAL | Bind the complete episode-specific G0–G7 acceptance policy and independently verify every required artifact |
| L-36 | Core media adapter currently wraps generic genesis_pipeline_v07, not the canonical apo-chemu real_video_engine.py contract | PARTIAL | Add an adapter to the existing episode engine and centralize release authority; do not create a competing production path |
| L-37 | apo-chemu project-wide operational freeze remains ACTIVE; project PAUSED, production BLOCKED, release SUSPENDED | BLOCKED by explicit owner authority | Only read-only audit/backup and mechanism hardening are allowed until per-episode screenplay approval and separate resume decision |

| L-31 | Recovery v0.1 verifies replay, artifacts, evidence, manifest, release and external checkpoint receipt, but it does not restart an OS process or continue a real media job | PARTIAL | Add process-kill/restart, worker lease fencing, isolated execution and restored media continuation tests |

| L-38 | GENESIS has a digest-pinned Docker-only sandbox execution policy and fake-CLI tests, but no real-daemon isolation/escape acceptance | PARTIAL / NOT ADMITTED | Run against an approved digest-pinned image on a real Docker daemon; verify network denial, filesystem confinement, privilege drop, resource limits, timeout kill and process cleanup |
| L-39 | Attached constitutional consistency review is a DRAFT method; the original 22-section Constitutional Model source baseline is NOT ESTABLISHED | BLOCKED | Obtain exact source bytes/version, hash, provenance and clause inventory; do not claim source-specific review before that |
| L-40 | MCR-009–MCR-011 historical definitions are unavailable; CI-001–CI-008 exact definitions/source locations are not established in the review input | UNKNOWN / BLOCKED | Preserve identifiers; reconcile original records before definition, classification or ratification |
| L-41 | Review Integrity, Identity, Continuity and independent challenge have not been assessed | NOT RUN | Complete review-process independence, temporal evidence and challenge records |
| L-42 | Attached `РЕПО.txt` (1,030,566 bytes) differs from repository-root `REPO.txt` (554,691 characters) | PARTIAL | Perform byte-preserving source sync and verify exact digest; do not silently substitute either file |

| L-43 | The isolated-worker adapter can publish outputs to the existing content-addressed media store, but the store is optional and no retention/GC or replication policy is enforced by the adapter | PARTIAL / NOT ADMITTED | Require the store for admitted production workers; define retention/GC, replication and downstream re-verification; real Docker daemon and approved image acceptance still required |

| L-44 | Durable retry authorization, a one-shot supervised continuation controller, and an effect-intent/reconciliation ledger now exist; the controller is not yet wired into the DAG Runtime and all fencing remains single-host | PARTIAL | Integrate the continuation controller into Runtime task recovery; validate provider idempotency and independent outcome reconciliation; run process-kill/restart and true multi-host fencing tests |
\n| L-45 | Durable side-effect intent and reconciliation ledger v0.1 is implemented and CI-wired, but no production dispatcher, downstream idempotency contract, independently operated evidence verifier, or real provider reconciliation adapter is integrated | PARTIAL / NOT ADMITTED | Integrate only behind the retry supervisor; require provider-side idempotency/query semantics, independently held evidence verification, crash/restart drills and exact provider contract tests before enabling dispatch |\n\n| L-46 | Supervised continuation v0.1 dispatches once to a worker declaring an exact idempotency-contract digest and leaves outcome UNKNOWN until independent reconciliation; no real provider adapter or runtime-DAG integration exists | PARTIAL / NOT ADMITTED | Bind worker contract digests to admitted capability provenance; implement real provider adapters with provider-side idempotency/query semantics; verify outcomes from a separate trust domain; test process kill at every dispatch boundary and multi-host fencing |\n