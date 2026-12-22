# Provenance — read-only source-account audit

- Mechanism: Gate A source-account inventory tool.
- Target files: `tools/source_account_audit.py`, `test_source_account_audit.py`, `.github/workflows/source-account-audit.yml`.
- Source scope: GitHub owner `rtynbirf`, expected inventory 92 repositories.
- Access: GitHub REST API GET requests only, using the ephemeral `GITHUB_TOKEN` provided to the target workflow. No write permission is requested and no source repository is mutated.
- Captured dimensions: repository metadata, default-branch HEAD and tree SHA, branches, tags, releases, workflow definitions, recent Actions runs, recursive tree entries, dependency-manifest paths, submodule entries and .gitattributes/.gitmodules markers.
- Output: `source_account_manifest.json`, `source_repository_ledger.jsonl`, `source_tree_manifest.jsonl`, `source_audit_summary.md`, uploaded as a workflow artifact and preserved under `docs/migration/source-audit/2026-12-22/` as compressed JSONL with SHA-256 checksums.
- Tests: `test_source_account_audit.py` uses mocked API responses; it does not prove that the live account audit has completed.
- Live run: [workflow run 51151315535](https://github.com/genesis-engine-project/genesis/actions/runs/51151315535) — SUCCESS. The exact source snapshot was persisted to the target repository by commit `26fa4ca24e3ac71b2b4ba597b250c51e371f48287b455d41cce04191d9f00f04`.
- Captured: 92/92 repositories PASS for the measured dimensions; 918 branches, 448 tags, 394 releases, 1,428 workflows, 920 recent run records and 22,957 tree entries; 0 trees truncated. Overall status remains PARTIAL. Limitations: dependency graph API, secret-scanning results, file/dependency-level license obligations, full Actions history and historical trees remain NOT_RUN.
- Safety: read-only audit only; source account remains unchanged.


## Final source snapshot refresh

- Workflow run: [51151928255](https://github.com/genesis-engine-project/genesis/actions/runs/51151928255) — SUCCESS.
- Artifact ID: `17587220869`; ZIP SHA-256: `a527a092f6f6f81e6578f477d5f2420dd5bec2c8077a2766de6fe6e585f042b5`.
- Initial durable snapshot commit: `0eb7e9090d910da8d46cbf452153d3ca5327c304416f3a6153a6359f6294687e`.
- Final snapshot-folder head after README scope clarification and matching SHA256SUMS update: `c3f764e46c55666f1dee1a5e9d6a4445e80c66f8a68f49cbe1b69c848901ad41`.
- The committed compressed ledger/tree checksums were independently recomputed from the downloaded artifact and match `SHA256SUMS`.
- Residual gaps include dependency graph resolution, secret scanning, file/dependency-level license audit, complete Actions/commit history, historical trees, Git LFS object verification and source branch rulesets.

## Fourth source comparison batch (2026-12-22)

- Added `polymath-multiagent`: parallel orchestration, coroutine PID1, optional Docker runner, USE event/evidence store, and semantic-preservation tests. Docker fallback to local RLIMIT, mutable image tag, and opt-in strict evidence prevent direct admission.
- Added `factum`: scheduled external repository-health monitor; 12-hex chain; not a media/release Witness.
- Added `lex-domus`: claim FSM and SHA-256 ledger; event metadata is not included in the hash; requires full-record hashing and metadata mutation tests.
- Reclassified `cell65-host` (network/Codespaces node) and `os-forge` (OS image builder) out of generic worker-supervisor/sandbox candidates.
- The source capability register now contains 19 pinned records across four batches. The 92-repository inventory is not yet a full functional audit; no donor has been admitted.
