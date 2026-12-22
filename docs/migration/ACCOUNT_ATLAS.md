# ACCOUNT_ATLAS — исходная экосистема GENESIS

**Snapshot source:** `rtynbirf`  
**Observed repository count:** 92 public repositories  
**Initial source baseline:** `docs/migration/SOURCE_BASELINE.md`  
**Historical role input:** `rtynbirf/polimat-hub/REPOSITORY-ROLE-MATRIX-2026-12-05.md`  
**Research input:** `AAPS/research/AAPS-MI-005_ecosystem_capability_integration_map.md`

## Scope and honesty boundary

The 92-repository inventory is real and is not a claim that all 92 repositories have been fully audited. The initial baseline records default-branch HEAD SHAs. The historical role matrix contains 91 entries from an earlier snapshot; it is a discovery aid, not current truth and not migration authority.

No repository is classified as disposable. No `KEEP`, `TRANSFORM`, `KILL`, or donor-admission decision is final until its current source tree, history, tests, workflows, licenses, runtime participation, dependencies and alternatives have been assessed.

## Functional candidate groups

| Functional question | Candidate repositories | Current evidence boundary |
|---|---|---|
| Intent, authority, policy, runtime substrate | `polymath-os`, `singulyar`, `runtime-protocol`, `nous` | Candidate implementations; current default heads are pinned in SOURCE_BASELINE; exact contract equivalence is not proven |
| Organism, event memory, task graph, recovery | `commons`, `task-graph-propagator`, `cell-swarm` | COMMONS taskgraph adapter has a pinned upstream runtime test; full organism integration is not proven |
| Production and creative generation | `genesis-v05`, `polymath-gen`, `voice-atlas-llm`, `global-video-platforms-registry` | genesis-v05 is imported as the current production/experimental base; real user production remains paused |
| Independent witness and integrity | `nemoy-svidetel`, `cell-rs`, `singulyar-a0-audit`, `pid-integrity`, `invariant-manifest` | Multiple distinct implementations; common contract and independence are not yet established |
| Epistemics and semantic reasoning | `lex-naturae`, `disciplina-myshleniya`, `lex-domus`, `factum` | Candidate claim/evidence and reasoning systems; no final semantic-core selection |
| Process supervision and execution safety | `agryp`, `cell65-host`, `os-forge` | Candidate supervisor/substrate; not yet admitted into target runtime |
| Evolution, repository governance and memory | `index`, `karta`, `meta`, `inv-automat`, `phoenix-engine`, `assembly-protocol`, `repo-doctrine`, `github-doctrine`, `polimat-hub` | Candidate governance and account-operation mechanisms; source ownership remains external |

## Inventory authority

The complete 92-name list, default branch, HEAD SHA, last-push date, size and primary language are recorded in `SOURCE_BASELINE.md`. This atlas intentionally avoids copying the list a second time and becoming a second, drifting inventory.

## Audit state

- Repository count: `PASS` — 92 listed by GitHub API.
- Captured source dimensions: `PASS` for all 92 — 918 branches, 448 tags, 394 releases, 1,428 workflows, 920 recent run records and 22,957 tree entries; 0 truncated trees.
- Durable evidence: `docs/migration/source-audit/2026-12-22/` contains the exact repository ledger and tree manifest (compressed JSONL) plus checksums. Final refresh: run `51151928255`; snapshot folder head after checksum correction `c3f764e46c55666f1dee1a5e9d6a4445e80c66f8a68f49cbe1b69c848901ad41`.
- Default branch HEADs: `PARTIAL` — recorded in SOURCE_BASELINE; a read-only refresh audit tool now captures current HEADs and tree SHAs.
- Branches, tags, releases, workflows and recent Actions runs: audit tool implemented; first execution is in progress (workflow run 51149783681).
- Full commit history and historical trees across all commits: `NOT_RUN`.
- Workflow definitions: `PASS` for all 92; recent Actions sample: `PASS` (10 per repository); complete Actions history: `NOT_RUN`.
- License and dependency audit for all 92: `NOT_RUN`.
- Recursive tree/source/runtime audit for all 92: `PARTIAL` — bounded reconnaissance exists for a subset only.
- Cross-repository import/call/data-flow graph: `PARTIAL`.
- Final Keep/Transform/Kill classification: `NOT_RUN` by design; no premature disposal decisions.

## Next discovery rule

Every candidate record must include exact repository, ref, commit SHA, path/blob SHA, license, tests, workflow evidence, runtime usage, direct/transitive dependencies, alternative implementations, known limitations and proposed disposition. A README or repository name is not proof of implementation.
