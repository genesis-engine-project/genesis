# Provenance — read-only source-account audit

- Mechanism: Gate A source-account inventory tool.
- Target files: `tools/source_account_audit.py`, `test_source_account_audit.py`, `.github/workflows/source-account-audit.yml`.
- Source scope: GitHub owner `rtynbirf`, expected inventory 92 repositories.
- Access: GitHub REST API GET requests only, using the ephemeral `GITHUB_TOKEN` provided to the target workflow. No write permission is requested and no source repository is mutated.
- Captured dimensions: repository metadata, default-branch HEAD and tree SHA, branches, tags, releases, workflow definitions, recent Actions runs, recursive tree entries, dependency-manifest paths, submodule entries and .gitattributes/.gitmodules markers.
- Output: `source_account_manifest.json`, `source_repository_ledger.jsonl`, `source_tree_manifest.jsonl`, `source_audit_summary.md`, uploaded as a workflow artifact.
- Tests: `test_source_account_audit.py` uses mocked API responses; it does not prove that the live account audit has completed.
- Live run: [workflow run 51149783681](https://github.com/genesis-engine-project/genesis/actions/runs/51149783681) — IN PROGRESS at the time this record was written.
- Limitations: dependency graph API, secret-scanning results, file/dependency-level license obligations and full Actions history remain NOT_RUN. Git trees may be truncated; truncated results are marked PARTIAL.
- Safety: read-only audit only; source account remains unchanged.
