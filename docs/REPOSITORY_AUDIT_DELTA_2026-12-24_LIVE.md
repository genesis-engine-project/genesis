# GENESIS — audit delta 2026-12-24 (live recheck)

**Scope:** read-only recheck of `genesis-engine-project/genesis` after the initial Repository Audit 2026-12-24. This delta records only facts observed from GitHub during this recheck. It does not modify `main`, repository rules, production files, secrets, or release settings.

## 1. Current repository snapshot

- Default branch: `main`.
- Current main SHA observed: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`.
- Recursive tree: 1,274 entries; GitHub response was not truncated.
- GitHub Actions workflow files: 15.
- Open pull requests: **23**, not 21.
- Active repository ruleset: `main-stream0-gate` (ID `30273547`), applied to `refs/heads/main`, strict required-status-check policy enabled, no bypass actors.
- Required status contexts: `agent-pr-gate`, `selftest`, `integrity-contracts`.

The open-PR count supersedes the earlier 21-PR inventory. The count is a live snapshot, not a measure of completed work.

## 2. Exact-head status of audit-related PRs

### PR #53 — GH-23 path-filter correction

- State: OPEN, Draft.
- Head branch: `fix/gh23-pr-path-filters`.
- Exact head: `c6a1b4cc9e13db4990ec10b87ba7b4afd1e69a61b065fa113f0dfd6d5799c4e3`.
- The diff adds the three previously missing path entries across the two named workflows.
- Exact-head runs observed successful:
  - AAPS reconstructed cycle registry validation.
  - AAPS GENESIS read-only integration.
  - `selftest`.
- `agent-pr-gate` was skipped by its branch-name condition (the branch is `fix/*`, not `agent/*` or `review/*`).
- `integrity-contracts` is absent from the exact-head check-runs because its workflow-level PR path filter does not match these workflow-file changes.

**Assessment:** the two targeted workflow checks pass on the current PR head, but PR #53 remains Draft and does not yet satisfy the full required-check contract. Do not mark GH-23 fully closed until the required-check behavior is resolved and the PR is reviewed/merged through the protected process.

### PR #54 — repository audit

- State: OPEN, Draft.
- Head branch: `audit/repository-assessment-2026-12-24`.
- Current exact head observed: `4e0590985bf88295a524ce51d70cdcf96d7422bb6f6c4006b94294e93dd749e0`.
- Exact-head check-runs observed: `selftest` SUCCESS, `genesis` SUCCESS, `agent-pr-gate` SKIPPED.
- `integrity-contracts` is absent.
- The audit document's earlier evidence-update text still names a previous PR #54 head (`e0814efb9900b0fe1ae8a1ea930b8de530551b17df7bd690c1dc5394bbcf9ca2`) and its then-current check state.

**New finding R-08 — audit evidence freshness mismatch (MEDIUM):** the audit document contains an exact-head statement that no longer matches the current PR #54 head. The document must identify its evidence timestamp and distinguish historical snapshots from current status. Before calling the report current, refresh every PR SHA/check table from the live API or label older snapshots explicitly as historical.

### PR #41 — tracked Python source graph

- State: OPEN.
- Exact head observed: `8a41d508de5e2c1b108a047bf49891e2b5d00c47f1c0ce0b0299fad7ed230228`.
- Exact-head checks observed: `agent-pr-gate` SUCCESS, `selftest` SUCCESS, `genesis` SUCCESS, `discover` SUCCESS.
- `integrity-contracts` is absent.

The full owner-wide static scan reported in the PR body remains bounded evidence for tracked Python files. It is not a full runtime dependency graph and does not establish production readiness.

## 3. Repository organization — independently reconfirmed

The root `README.md` still presents the project as `GENESIS v0.5`, describes the historic Operator Genesis line, and displays a repository passport of 343 files / 29 folders / 188 commits updated 2026-12-16. The current recursive Git tree contains 1,274 entries.

**R-01 remains open:** the repository's front door materially understates and misidentifies the current Engine. Rewrite the README as the current GENESIS Engine landing page; preserve the v0.5 narrative as history rather than deleting it.

The repository tree inventory and workflow inventory are complete for this bounded snapshot; this does not mean all 1,274 entries or all workflow behavior have been semantically audited.

## 4. Required next actions

1. Fix required-check emission without weakening `main-stream0-gate`: `integrity-contracts` must exist for every PR, or an always-created required job must explicitly report a successful no-op when no relevant files changed.
2. Add a regression test that compares required ruleset contexts with workflow/job trigger behavior, including path-filter and branch-name conditions.
3. Refresh PR #54 evidence tables to the current exact heads and timestamps; preserve previous snapshots as historical evidence.
4. Re-run the exact-head check audit for all 23 open PRs and produce a dependency-aware integration matrix. Do not infer dependency order from PR numbers or titles alone.
5. Keep PR #53 Draft until all required checks are accounted for; targeted AAPS checks passing is not equivalent to the full merge gate passing.
6. Replace the stale README and reconcile repository-facing documentation with the current tree.
7. Continue runtime/media acceptance separately: a code inventory or successful static scan does not prove a finished, independently accepted film master.

## 5. Percentage discipline

- Workflow inventory: 15/15 = 100% inventory only.
- Recursive tree inventory: 1,274 entries returned, not truncated; semantic review of every entry is not complete.
- PR inventory: 23/23 = 100% inventory for this snapshot; full diff/review/dependency audit is not complete.
- The 10/15 = 66.7% repository-hygiene checklist in the main report is a custom checklist score, not GitHub compliance and not GENESIS/product completion.
- Production readiness: UNKNOWN / NOT ESTABLISHED by this repository snapshot.

**Safety boundary:** this delta is documentation-only on the existing audit branch. No merge was performed and `main` was not changed.


---

## 6. Recheck 2 — authoritative exact-head correction (2026-12-24 09:xx UTC)

This section supersedes earlier PR #54 head/check snapshots above. Older snapshots are retained as history and must not be interpreted as current.

### 6.1 Current inventory

- Main tree SHA: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`.
- Recursive tree: 1,274 entries, 1,191 blobs.
- Python files: 283.
- Workflow files: 15.
- Open PRs returned by the dedicated pulls endpoint: 23.
- Open Issues excluding PRs: 0.
- Repository API `open_issues_count=23` is the combined open Issue + PR counter, not the standalone Issue count.

Root community-file presence (default branch):
- Present: `README.md`, `LICENSE`, `SECURITY.md`, `CODEOWNERS`, `CITATION.cff`, `CHANGELOG.md`.
- Absent at root: `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SUPPORT.md`.
- This is a root-path check only. GitHub supports some community files in `.github/` or `docs/`; a complete community-health check must inspect supported locations and content before declaring absence.

### 6.2 Current PR #54 — exact head and files

- Current PR head: `67409e6ee7b759a5fc27598b7364ba3c199bd87eb8c44b5bf7a45519d3b7e343`.
- State: OPEN, Draft.
- Commits: 20.
- Changed files: 2.
- Files:
  - `docs/REPOSITORY_AUDIT_2026-12-24.md` — added, 1,769 lines.
  - `docs/REPOSITORY_AUDIT_DELTA_2026-12-24_LIVE.md` — added, 80 lines at this recheck.
- Exact-head check runs:
  - `selftest`: SUCCESS.
  - `genesis`: SUCCESS.
  - `agent-pr-gate`: SKIPPED.
  - `integrity-contracts`: no check run found.

This supersedes earlier statements that PR #54 changes only one file or has 18 commits. Those were valid only for earlier snapshots.

### 6.3 Confirmed defect — GH-58: required integrity context can be omitted by workflow-level path filters (HIGH)

Direct inspection of `.github/workflows/integrity-contracts.yml` on `main` confirms that both `push` and `pull_request` triggers use a finite `paths:` list. The workflow contains the required job/context `integrity-contracts`.

For PR #54, the two changed files are audit documentation paths that do not match that list. Therefore the workflow is not started for the PR, and no `integrity-contracts` check run is emitted, while the active `main-stream0-gate` ruleset requires that exact context.

This is not merely a theoretical risk. The exact-head check-run API response for PR #54 contains no `integrity-contracts` run. The same absence is observed on PR #53 and PR #41 exact heads in the queried check-run sets.

**Why this matters:** GitHub documents that a workflow skipped by branch/path filtering can leave its associated required check Pending and block merging. This is distinct from a job skipped inside an invoked workflow, which reports Success for required-check evaluation. See official GitHub documentation: Status checks and Skipping workflow runs.

**Proposed fix — do not weaken ruleset:**
1. Remove workflow-level `paths:` filters from the workflow that supplies a globally required check.
2. Always trigger the workflow on `pull_request` (and `push` as intended).
3. Inside the workflow, detect whether integrity-relevant paths changed.
4. Always create the required `integrity-contracts` job. If relevant files changed, run the full integrity test suite. If not, complete successfully with an explicit, logged `NOT_APPLICABLE` rationale.
5. Keep the required context name exactly `integrity-contracts`; verify the GitHub App source.
6. Add regression cases for docs-only, workflow-only, integrity-source, test-only, and mixed changes.
7. Test on a separate PR before changing the workflow on the audit branch.

Do not use a separate condition that skips the required job itself if that risks ambiguous status behavior. Prefer an always-created aggregator job whose result is deterministic.

### 6.4 Reconciliation of PR check observations

- PR #41 exact head `8a41d508de5e2c1b108a047bf49891e2b5d00c47f1c0ce0b0299fad7ed230228`: observed `agent-pr-gate`, `selftest`, `genesis`, `discover` success; no `integrity-contracts` run in queried check-runs.
- PR #53 exact head `c6a1b4cc9e13db4990ec10b87ba7b4afd1e69a61b065fa113f0dfd6d5799c4e3`: observed `selftest`, `genesis`, `validate-reconstruction`, `genesis-read-only-contract` success; `agent-pr-gate` skipped; no `integrity-contracts` run in queried check-runs.
- PR #54 exact head as above: `selftest` and `genesis` success; `agent-pr-gate` skipped; no `integrity-contracts` run.

Absence of a check run in the exact-head query is evidence that the required context was not emitted for that SHA at retrieval time. The ruleset evaluation/merge-blocking status should still be confirmed in the PR merge box or ruleset evaluation API; do not infer mergeability solely from the REST `mergeable` field, which primarily indicates merge-conflict state.

### 6.5 Updated percentage and status policy

- Tree enumeration: 1,274/1,274 entries returned = 100% enumeration for this snapshot.
- Workflow enumeration: 15/15 = 100% enumeration.
- Root community-file presence check: 9/9 requested root paths evaluated; 6 present, 3 absent. This is not a GitHub compliance score.
- PR #54 exact-head check-run inspection: completed for the four observed check contexts; required `integrity-contracts` absent.
- Semantic review of all 1,191 blobs: NOT COMPLETE.
- Full audit of 15 workflows: NOT COMPLETE.
- Full audit of all open PR diffs/dependencies: NOT COMPLETE.
- Production film acceptance: UNKNOWN / NOT ESTABLISHED.

No single overall GENESIS completion percentage is defensible yet. The prior 66.7% checklist score is historical and narrowly scoped.

### 6.6 New feature proposals

- **Required-Check Contract Test:** compare active ruleset required contexts to actual workflow/job names and trigger coverage.
- **Check Emission Matrix:** for each PR change class, prove every required context is emitted exactly once and reaches a terminal conclusion.
- **Evidence Freshness Monitor:** detect when report tables cite a stale PR head or stale workflow run.
- **Community Health Validator:** inspect GitHub-supported locations, YAML frontmatter, and actual discoverability rather than root-file presence alone.
- **Repository Passport:** deterministic inventory generated from a pinned main SHA, with separate counts for blobs, directories, languages, workflows, tests, and generated assets.

This recheck changes only the audit delta document on the existing audit branch. It does not change `main`, workflows, rulesets, security settings, or production code.
