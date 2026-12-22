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
| L-10 | No end-to-end restore/rollback drill has been accepted | NOT_RUN | Restore test with exact artifacts and evidence |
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
