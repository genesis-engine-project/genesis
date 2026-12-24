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


## 7. Recheck 3 — workflow and GitHub repository hygiene findings (2026-12-24)

This section supersedes earlier exact-head observations where the same fields differ. Main remains unchanged at the observed SHA.

### 7.1 Exact current PR #54 head

- PR #54 remains OPEN and Draft; head is `dd15b1bef68c8b1948ba204cb681c9300cd6eec39bb6d2b4219dda9df0d7a178`.
- Exact-head check-runs retrieved directly from the commit API:
  - `selftest`: completed / SUCCESS.
  - `genesis`: completed / SUCCESS.
  - `agent-pr-gate`: completed / SKIPPED.
  - `integrity-contracts`: absent (not emitted).
- The active ruleset requires `agent-pr-gate`, `selftest`, and `integrity-contracts`. A skipped job inside a started workflow is treated differently from a workflow skipped by a top-level path filter; verify required-check evaluation in GitHub's PR merge gate, but the missing `integrity-contracts` context remains a concrete unresolved blocker/risk.
- Check-run provider is GitHub Actions. This does not independently verify every configured ruleset status-check source.

### 7.2 Workflow inventory — first-pass structural findings

All 15 workflow files were enumerated. The first-pass inspection confirms:
- 13/15 workflows use `paths` or `paths-ignore` in at least one event.
- `genesis-v05-watch.yml` has an unrestricted `push` trigger but a path-filtered `pull_request` trigger.
- `apo-chemu-agent-pr-gate.yml` has unfiltered PR triggering, while its `agent-pr-gate` job is conditional on `agent/*` or `review/*` branch prefixes.
- `invariant-witness.yml` is manual-only (`workflow_dispatch`).
- The three required contexts are not generated by a single always-on aggregate workflow. `agent-pr-gate` is conditional on PR branch prefixes `agent/*` or `review/*`; `integrity-contracts` is path-filtered at workflow level; `selftest` is a job in the agent PR gate workflow.
- This architecture couples required-check availability to workflow triggers and branch naming. It needs a machine-checked contract, not manual assumptions.

**GH-59 — required-check topology is distributed across conditional workflows (HIGH, confirmed configuration risk).**
Required contexts are supplied by workflows with different trigger/condition behavior. This is fragile for PR branches such as `fix/*` and `audit/*`, and for changes outside integrity path lists. Keep the three required context names stable, but consolidate their production into one always-triggered PR gate workflow with three stable jobs (or one aggregate plus stable named jobs). Branch/path relevance should be evaluated inside jobs; a non-applicable job must report an explicit, successful `NOT_APPLICABLE` outcome. Add tests against the live ruleset context list and representative branch/path matrices. Do not weaken the ruleset.

**GH-60 — source-account audit is not strictly read-only and can silently lose its persisted snapshot (MEDIUM/HIGH, confirmed).**
`.github/workflows/source-account-audit.yml` declares `contents: write` and commits generated audit outputs back to the branch. Its step `Preserve compressed source snapshot in target repository` has `continue-on-error: true`, so a failure in the persistence step does not fail the job. The workflow name and narrative call the source-account scan read-only, but the overall workflow mutates the target repository and may still finish successfully without the durable snapshot.
Recommended split:
1. Keep the collector strictly read-only with `contents: read`, `actions: read`, and only the other read scopes actually needed.
2. Publish the immutable snapshot in a separate, explicitly named publication workflow/job with narrowly scoped write permission and an auditable PR or artifact-retention policy.
3. Do not mask persistence failure when the snapshot is a required deliverable. If persistence is optional, mark the output `NOT_PERSISTED` explicitly and surface it in the final summary.
4. Bind every snapshot to source SHA, run ID, generation time, schema version, and SHA-256 manifest.

**GH-61 — self-mutating Pentad workflow has a protected-branch write path (DESIGN RISK; runtime outcome UNKNOWN).**
`.github/workflows/pentad.yml` grants `contents: write`, runs on main/schedule/manual, commits changes under `dm/`, and attempts to push directly to the triggering branch. The active main ruleset disallows bypass actors and protects main. The exact runtime outcome of this push path was not tested in this audit. Treat this as a design risk, not a confirmed failing push.
Recommended: produce an immutable run artifact first; if a durable journal update is required, submit a bot PR with explicit provenance and normal required checks. Do not add a bypass actor merely to make the workflow push succeed.

**GH-62 — broad GENESIS watch suite has asymmetric event coverage (MEDIUM, confirmed configuration; impact requires dependency analysis).**
`.github/workflows/genesis-v05-watch.yml` runs on every push but restricts PR runs to a finite path list. Its large test suite includes runtime, worker admission, media, final-master and semantic-core tests, while the PR path list names only a subset of source/test paths. Changes outside the list can receive no PR-time GENESIS suite result. This is not currently a required ruleset context, so it is a coverage gap rather than a demonstrated merge blocker.
Recommended: derive PR relevance from a maintained test-to-source dependency map or run a smaller always-on contract suite plus targeted test selection. Add a test that proves each production-critical source path maps to at least one PR check.

### 7.3 Repository community and ownership structure

The `.github/` directory on main contains only:
- `.github/CODEOWNERS`
- `.github/dependabot.yml`
- `.github/social-preview.png`
- `.github/workflows/`

The `docs/` top level contains `GENESIS_LOOP.md` and topic directories; no `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SUPPORT.md`, or PR template was found at the checked GitHub-supported root, `.github/`, and `docs/` locations. No `.github/ISSUE_TEMPLATE/` directory was present in the inspected `.github/` listing.

**GH-63 — missing contributor/community entry points (MEDIUM; GitHub community-health recommendation, not a platform hard requirement).**
Add:
- `CONTRIBUTING.md`: supported local setup, test commands, code style, branch/PR rules, evidence expectations, generated-file policy, media fixture policy, security boundaries.
- `CODE_OF_CONDUCT.md`: adopt a code with an enforceable reporting contact/process; do not add a nominal policy without willingness to enforce it.
- `SUPPORT.md`: where to ask usage questions, report defects, request features, and disclose security issues (security disclosures should point to `SECURITY.md`, not public issues).
- `.github/ISSUE_TEMPLATE/config.yml` and issue forms for bug, feature, and production/evidence failure reports.
- `.github/pull_request_template.md`: intent, scope, changed artifacts, tests, evidence, risk, rollback, and explicit PASS/FAIL/UNKNOWN/BLOCKED state.
GitHub supports CONTRIBUTING in root/docs/.github and PR templates in root/docs/.github; issue forms belong in `.github/ISSUE_TEMPLATE/` on the default branch. These are discoverability and community-quality improvements, not a claim that GitHub rejects the repository without them.

**GH-64 — duplicate CODEOWNERS files can diverge (LOW/MEDIUM, confirmed).**
Root `CODEOWNERS` currently contains `* @rtynbirf`. `.github/CODEOWNERS` adds comments and a second `/.github/` rule. GitHub uses the first matching CODEOWNERS file in precedence order; multiple copies create ambiguity for maintainers and future edits. Keep one canonical file (prefer `.github/CODEOWNERS` if it is the intended canonical location), merge all required rules into it, and remove the duplicate only in a dedicated PR after checking current ownership coverage. The current effective rule set should be validated against protected paths and team ownership, not assumed from the comment.

**Positive controls observed:**
- `.github/dependabot.yml` enables weekly GitHub Actions dependency updates, with major-version updates ignored for checkout, upload-artifact, and setup-python.
- The inspected workflows generally declare explicit `permissions: contents: read` and pin common GitHub actions to full commit SHAs. Exceptions with write permissions have been called out above for separate review.
- Keep the existing SHA pinning practice; add automated verification that pins resolve to intended upstream actions and are updated through reviewed dependency PRs.

### 7.4 New feature proposals

1. **Ruleset-to-workflow contract auditor:** fetch active rulesets; parse workflow triggers, job IDs, `if` conditions, path filters, and source Apps; fail if any required context can be absent on a valid PR.
2. **PR check-emission matrix:** test branch classes (`agent/*`, `review/*`, `fix/*`, `audit/*`) against change classes (docs-only, workflow-only, source-only, tests-only, mixed). Expected result: every required context is emitted exactly once and reaches a terminal state.
3. **Workflow privilege budget:** compare each workflow's declared permissions to the API operations it actually performs; flag write scopes, persistent credentials, cross-branch pushes, and broad token access.
4. **Artifact publication contract:** distinguish generated-in-run, uploaded, committed, attested, and independently verified artifacts; never treat one as another.
5. **Test-to-source impact map:** maintain explicit dependency links from production modules to test suites and trigger paths; validate no critical module is untested by PR-time checks.
6. **Repository layout linter:** enforce canonical locations for workflows, ownership, community files, templates, docs, generated outputs, media, fixtures, and production artifacts.
7. **One-Run acceptance record:** one intent ID, one run manifest, causal graph, worker receipts, media hashes, final master, independent video/audio/continuity/loudness/duration QA, and a final verdict. A successful unit-test suite is not film acceptance.

### 7.5 Current percentage statement

- Tree enumeration: 1,274/1,274 = 100% enumeration for the recorded main snapshot.
- Workflow enumeration: 15/15 = 100% enumeration; first-pass structural inspection completed, deep behavior/security audit incomplete.
- PR #54 exact-head checks: 3 check-runs observed; required `integrity-contracts` absent.
- Community-file location scan: checked root, `.github/`, and `docs/` supported locations for the listed files; contributor guidance, conduct policy, support page, issue forms, and PR template not found.
- Semantic review of all 1,191 blobs: NOT COMPLETE.
- Full test-to-source coverage audit: NOT COMPLETE.
- Full workflow permission and runtime audit: NOT COMPLETE.
- Production film acceptance: UNKNOWN / NOT ESTABLISHED.

No overall GENESIS completion percentage is claimed. Any future percentage must have a defined denominator, weighting, evidence source, and terminal-state rule.


## 8. Recheck 4 — live repository/ruleset/required-check reconciliation (2026-12-24, current session)

This section is the newest live observation and supersedes earlier counts and exact-head snapshots where they differ.

### 8.1 Main and repository state

- Repository: `genesis-engine-project/genesis`, public, default branch `main`.
- Main HEAD observed: `6357fead7f43e62bc147872d26b5ae53d7e534846198eebb845e0153dbcac74b`.
- Main branch metadata reports `protected: true`.
- The repository ruleset API returns active ruleset `main-stream0-gate` (ID `30273547`), targeted only at `refs/heads/main`.
- Ruleset rules: prevent non-fast-forward updates; prevent branch deletion; require strict status checks; no bypass actors; current user cannot bypass.
- Required contexts in the active ruleset: `agent-pr-gate`, `selftest`, `integrity-contracts`.
- The direct legacy branch-protection endpoint returned HTTP 403 (integration lacks access). This does not invalidate the independently readable active ruleset, but legacy branch-protection settings beyond branch metadata remain UNKNOWN.
- Open PR inventory: **23**, superseding the earlier 21-PR count.
- The repository-level `open_issues_count=23` is a combined Issues + PR counter. The dedicated open-PR list returned 23; therefore this snapshot has 0 standalone open Issues. Do not report 23 as standalone Issues.

### 8.2 Required-check emission — exact live evidence

PR #54 current head: `27e3fcbce335ffea7d109c31bb15eea05d7a8573e30841cd7d45b907ad7e62b5`.

Exact-head check-runs retrieved in this session:
- `genesis`: SUCCESS.
- `selftest`: SUCCESS.
- `agent-pr-gate`: SKIPPED.
- `integrity-contracts`: **no check run emitted**.

The current main HEAD check-run list contains a successful `integrity-contracts` check, proving the workflow can execute on main for a matching event/path; it does not prove that the required context is emitted for every PR.

The live ruleset confirms that `integrity-contracts` is required. The workflow file on main confirms that its `pull_request` event has a finite `paths:` filter. PR #54 changes audit documentation paths outside that list. This is a concrete ruleset/workflow trigger mismatch, not a speculative code defect.

GitHub's current documentation distinguishes:
- a workflow skipped by top-level path/branch filtering: associated check remains Pending and can block a required check;
- a job skipped inside a workflow that did run: that job reports Success for required-check evaluation.

References:
- https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks
- https://docs.github.com/en/pull-requests/reference/status-checks

**Required correction:** keep the ruleset strict. Ensure every required context is created on every PR. Prefer an always-triggered PR gate workflow with stable named jobs; move relevance decisions inside jobs and return an explicit successful `NOT_APPLICABLE` outcome when a suite genuinely does not apply. Add a regression matrix for branch classes (`agent/*`, `review/*`, `fix/*`, `audit/*`) and change classes (docs-only, workflow-only, source-only, tests-only, mixed). Verify the expected GitHub App source and, if merge queues are enabled, include `merge_group` coverage.

### 8.3 PR #53 and PR #41 — current disposition

- PR #53 remains OPEN and Draft, exact head `c6a1b4cc9e13db4990ec10b87ba7b4afd1e69a61b065fa113f0dfd6d5799c4e3`, `mergeable_state=blocked`. Its GH-23 path-filter patch is useful but does not close the independent required-check emission defect.
- PR #41 remains OPEN, exact head `8a41d508de5e2c1b108a047bf49891e2b5d00c47f1c0ce0b0299fad7ed230228`, `mergeable_state=blocked`. Its static Python graph remains bounded evidence, not a full runtime dependency graph.
- PR #54 remains OPEN and Draft. Its exact-head checks above are not a complete required-check pass.

No PR was merged and `main` was not modified in this recheck.

### 8.4 Corrected progress accounting

| Workstream | Current evidence | Honest status |
|---|---:|---|
| Recursive tree enumeration | 1,274/1,274 entries returned in prior complete snapshot | 100% enumeration only |
| Workflow enumeration | 15/15 | 100% enumeration only |
| Open PR inventory | 23/23 | 100% inventory for this snapshot |
| Active ruleset discovery | 1 active repository ruleset read | Completed for repository-level ruleset endpoint |
| Exact-head required-check audit | PR #54 checked; required integrity context absent | Partial |
| Semantic review of all 1,191 blobs | Not completed | Incomplete |
| Deep behavior/security audit of 15 workflows | First-pass findings GH-59–GH-62; full runtime testing incomplete | Incomplete |
| Full diff/dependency review of 23 PRs | Not completed | Incomplete |
| Legacy branch-protection endpoint | 403 from integration | UNKNOWN |
| Production film acceptance | No final master + independent QC evidence in this audit | UNKNOWN / NOT ESTABLISHED |

The 10/15 (66.7%) repository-hygiene checklist remains a custom checklist score only. It is not GitHub certification, CI pass rate, engineering completion, or production readiness. No single overall GENESIS percentage is defensible without a weighted capability/acceptance register.

### 8.5 Immediate execution order

1. Fix required-check emission in a small dedicated PR; do not weaken `main-stream0-gate`.
2. Run branch/path trigger regression matrix and verify all three required contexts on exact PR head.
3. Re-run PR #53 exact-head checks after its branch is updated; keep Draft until full required checks are emitted.
4. Review PR #41 fail-open semantics, test mixed PASS/FAIL/UNKNOWN/PARTIAL cases, and only then decide whether it can be merged.
5. Refresh PR #54's evidence tables from exact live SHAs immediately before marking the report current.
6. Replace stale README and normalize community/ownership files in separate reviewable PRs.
7. Keep production media acceptance as a separate end-to-end gate with an actual master file, hashes, ffprobe, audio/video QC, and independent witness.

**Evidence boundary:** this section records GitHub API observations and the cited GitHub documentation. It does not claim that fixes have been implemented, that all PRs have been audited, or that a production film has been accepted.


## 9. Live recheck — exact required-check semantics (2026-12-24)

PR #54 current head: `27e3fcbce335ffea7d109c31bb15eea05d7a8573e30841cd7d45b907ad7e62b5`. PR API: OPEN, Draft, `mergeable=true`, `mergeable_state=blocked`. Active ruleset `main-stream0-gate` (ID `30273547`) requires `agent-pr-gate`, `selftest`, `integrity-contracts`.

Exact-head checks:
- `genesis`: SUCCESS.
- `selftest`: SUCCESS.
- `agent-pr-gate`: SKIPPED.
- `integrity-contracts`: absent.

**Correction:** GitHub documentation says a skipped job reports Success and does not block merging even if required. The skipped `agent-pr-gate` is therefore not the demonstrated blocker. The absent `integrity-contracts` context is the confirmed mismatch, consistent with the PR's `blocked` merge state. Root cause of non-emission remains to be traced from the exact workflow run/event, path filters, job conditions and workflow enabled state.

**GH-65 — audit status parser must distinguish skipped-success from absent-required-context (MEDIUM).** Record at least `SUCCESS`, `FAILURE`, `SKIPPED_SUCCESS`, `PENDING/EXPECTED`, and `ABSENT_REQUIRED_CONTEXT`. Add regression fixtures from the GitHub check-runs API. Never label a skipped job as failure or as an absent check.


### 9.1 GH-58 root cause now confirmed

The PR #54 files endpoint returns only the two audit Markdown files:
- `docs/REPOSITORY_AUDIT_2026-12-24.md`
- `docs/REPOSITORY_AUDIT_DELTA_2026-12-24_LIVE.md`

Neither path is included in `.github/workflows/integrity-contracts.yml` `pull_request.paths`. Thus the workflow is skipped at trigger level for this docs-only PR and emits no required `integrity-contracts` check. This is the confirmed cause of the absent context and blocked merge state, not a failing integrity test.

**Fix:** use an always-triggered PR gate/aggregator to emit the required context on every PR, then conditionally run the expensive integrity suite by changed paths. For unrelated docs, publish an explicit successful `NOT_APPLICABLE` outcome. Do not weaken the ruleset or indiscriminately add all documentation paths to the integrity suite.


## 10. Live recheck — PR #54 exact HEAD and active ruleset

Checked against GitHub API on 2026-12-24.

- Repository: public, default branch `main`; connected GitHub permissions report admin/maintain/push/pull.
- PR #54: OPEN, Draft, not merged; `mergeable=true`; 29 commits; 2 changed files.
- Exact HEAD: `391486f26213431efaf568995d6ab276d0ba255fb4b984d6426f8f874766fe19`.
- Exact HEAD check-runs: `genesis=success`, `selftest=success`, `agent-pr-gate=skipped`; no `integrity-contracts` check-run.
- Workflow runs for exact HEAD include `А ПОЧЕМУ? — agent PR gate` (pull_request, completed success) and `genesis-v05-watch` (push, completed success).
- Active repository ruleset `main-stream0-gate`, ID `30273547`, targets `refs/heads/main`, requires `agent-pr-gate`, `selftest`, `integrity-contracts`, is enforced, strict, and has no bypass actors.

### Important precision on GitHub semantics

GitHub distinguishes a **skipped job inside a workflow run** (which can satisfy a required check as skipped/success) from a **workflow not triggered at all by workflow-level path filtering** (whose required check remains Pending/Expected). For this docs-only PR, the exact-head check-run API contains no `integrity-contracts` run, and the workflow's PR path allowlist excludes both changed audit Markdown files. This is the diagnosed mismatch. Do not conflate `agent-pr-gate=skipped` with the absent `integrity-contracts` context.

### Status

The three emitted check runs include two SUCCESS and one SKIPPED. The required `integrity-contracts` context is still absent. The PR remains Draft. No ruleset change or write to `main` was made.

### Next verification cases

After a proposed gate correction, test four PR classes: docs-only, integrity-source-only, workflow-only, and mixed changes. Confirm every class emits all required stable contexts; verify applicable expensive suites actually execute; record `NOT_APPLICABLE` only through a successful always-running aggregator with explicit reason and source evidence.


## 11. Live recheck — PR #54 exact current state (2026-12-24)

Rechecked through GitHub API.

- PR #54 is OPEN, Draft, not merged; mergeable=true.
- HEAD: `1da7e717faf0cc3887028644d802e64b4089c88bd2199a4b5b1abd45bba4e4c4`.
- 30 commits; exactly 2 changed files: the main audit report and this live delta.
- Current exact-HEAD check-runs: `genesis=SUCCESS`, `selftest=SUCCESS`, `agent-pr-gate=SKIPPED`; `integrity-contracts` is absent.
- Exact-HEAD workflow runs: `А ПОЧЕМУ? — agent PR gate` completed success for pull_request; `genesis-v05-watch` completed success for push.
- Recursive main tree contains 1,274 entries; GitHub reports `truncated=false`.

**Interpretation:** this is a point-in-time state for the exact SHA above. The previous report's statement that checks for this HEAD were still pending is superseded. The absent `integrity-contracts` context remains unresolved; do not infer a PASS from other checks. PR #54 remains Draft and has not been merged.

## 12. GitHub repository-organization findings — implementation requirements

GitHub does not prescribe a universal mandatory folder tree or require every optional community file. Distinguish GitHub-supported conventions and security recommendations from project-specific architecture choices.

### Required audit and remediation work
1. Reconcile root README with the actual supported product, current install/run path, architecture, status, limitations, and links to docs. Generate inventory facts from the same commit, not manually copied stale counts.
2. Add and validate `CONTRIBUTING.md`: supported development setup, branch/PR process, test commands, coding conventions, decision process, and security-sensitive contribution rules.
3. Add a project-enforceable `CODE_OF_CONDUCT.md` only with a real reporting and enforcement contact/process.
4. Add `SUPPORT.md` with supported channels, response expectations, and out-of-scope requests.
5. Add `.github/ISSUE_TEMPLATE/config.yml` and issue forms for bug, feature, and security-sensitive reports (security reports must route to private disclosure, not public issue forms).
6. Add `.github/PULL_REQUEST_TEMPLATE.md` with purpose, linked issue, impact/scope, tests/evidence, migration/rollback, and reviewer checklist.
7. Audit `CODEOWNERS`: ensure paths exist, owners are valid GitHub users/teams, rules are ordered intentionally, sensitive paths are covered, and required owner review is enabled where appropriate. Remove duplicate/conflicting ownership declarations only after checking precedence.
8. Security: verify actual enabled state and results for Dependabot alerts/updates, secret scanning and push protection, code scanning, dependency review, private vulnerability reporting, and least-privilege workflow permissions. A file or workflow existing is not proof the feature is enabled.
9. CI: make required status contexts stable and always emitted. Use an always-triggered aggregator for required checks; let it invoke path-scoped suites conditionally and report an explicit, evidenced NOT_APPLICABLE result. Test docs-only, source-only, workflow-only, and mixed PRs.
10. Inventory all 1,274 tree entries by type, purpose, ownership, import/reference graph, test coverage, generated/vendor/binary status, duplication evidence, and lifecycle. Do not bulk-move source files before dependency mapping and compatibility tests.

### Proposed target layout — conditional, not a mandatory GitHub template

```text
/
  README.md
  LICENSE
  CHANGELOG.md
  CITATION.cff
  CONTRIBUTING.md
  CODE_OF_CONDUCT.md
  SECURITY.md
  SUPPORT.md
  CODEOWNERS
  .github/
    ISSUE_TEMPLATE/
    PULL_REQUEST_TEMPLATE.md
    workflows/
    dependabot.yml
  src/                  # only if consistent with actual package/import layout
  tests/
    unit/
    integration/
    recovery/
    acceptance/
  docs/
    architecture/
    principles/
    decisions/
    engineering/
    security/
    provenance/
    audits/
    history/
  schemas/
  configs/
  tools/
  evidence/
```

No mass relocation is authorized by this proposal. First establish package boundaries, public import contracts, entry points, generated-file policy, and rollback plan.

## 13. Percentage reporting rule

Do not publish a single overall completion percentage until an exhaustive, deduplicated acceptance register exists. For each domain, report: denominator, items evidenced complete, partial, failed, not started, unknown, and the exact evidence revision. Current verifiable counts are inventory-level facts, not completion percentages:
- main Git tree entries: 1,274, not truncated;
- PR #54: 2 documentation files, 30 commits, Draft/Open;
- exact-head check-runs: 2 SUCCESS, 1 SKIPPED, 1 required context absent.

A repository-wide implementation, security, architecture, and film-production completion percentage remains UNKNOWN until those scopes have explicit acceptance criteria and evidence.
