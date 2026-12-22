# GENESIS Engineering Playbook v1.1
**Date:** 2026-12-22  
**Applies to:** genesis-engine-project/genesis only  
**Status:** engineering standard for implementation and acceptance; this document does not itself close any gate.

This playbook strengthens the migration and build plan with current, externally published engineering practices. It is an implementation standard, not evidence that the described controls already exist.

## 1. Governing objective

GENESIS is accepted only when it can turn a bounded natural-language Intent into a real artifact, preserve the causal history of that run, independently verify the exact artifact bytes and required qualities, and produce a reproducible release bundle.

**Intent → Authority → Plan → Execution → Events → Artifact → Independent Evidence → Release**

The chain is causal, not a rigid linear workflow: planning and creative production may branch, revise, and converge. The final release must nevertheless bind to one exact Intent, execution, artifact set, evidence set, and authority decision.

## 2. Non-negotiable engineering principles

1. **Evidence before status.** No component, capability, migration, or release is PASS because a README says so, a file exists, or its producer reports success.
2. **Preserve source truth.** Source repositories remain unchanged. Every imported or adapted mechanism is pinned to source repository, commit SHA, path, blob digest, license, tests, and observed limitations.
3. **Small reversible changes.** Migrate one bounded capability at a time; use isolated branches, immutable artifacts, reviewed PRs, and revert commits rather than history rewriting.
4. **Fail closed on authority and uncertainty.** Missing, expired, invalid, or unverifiable authority blocks execution. UNKNOWN, UNAVAILABLE, INCONCLUSIVE, and NOT_RUN remain distinct.
5. **No unsafe retry.** An operation with an ambiguous external side effect is reconciled before retry. Requeue requires proof that the previous attempt did not execute, or an explicitly idempotent operation with a stable idempotency key and fencing.
6. **Independent acceptance.** The producer cannot be the sole verifier of its own output. Independence must be stated as a threat-modelled property, not inferred from a different class name.
7. **Exact-subject evidence.** Every QA result and attestation is bound to the exact artifact digest and relevant input/configuration digests. Any change invalidates affected evidence.
8. **Human authority remains explicit.** Technical autonomy never grants rights, consent, editorial approval, or production authority that was not delegated.

## 3. Source-account discovery and migration

### 3.1 Inventory before selection

For every source repository, capture and retain:
- stable repository ID, owner, visibility, URL, default branch and exact HEAD SHA;
- branches, tags, releases, commit history coverage, recursive tree and submodules;
- Git LFS pointer inventory and verification of referenced objects;
- workflows, workflow permissions, environments and recent run evidence;
- issues, PRs and relevant design/decision records where migration fidelity requires them;
- license files, dependency manifests, SBOMs if present, and provenance of vendored code;
- secret-scanning findings as redacted metadata only (never copy secret values);
- source snapshot digests and the exact audit-tool revision used.

The inventory is a snapshot with a timestamp and refresh procedure. It is not a permanent assertion that the source has not changed. Before admitting a capability, re-read its exact source commit and verify its blob digests.

### 3.2 Capability passports

A source repository is not the unit of admission. Each candidate capability receives a passport:
- capability ID and bounded responsibility;
- source repository, commit, file paths and blob hashes;
- license and attribution obligations;
- public interface, schemas, state transitions and error semantics;
- direct imports/callers and observed runtime participation;
- positive, negative, boundary, mutation and failure-injection tests;
- latest exact-SHA CI evidence and its job coverage;
- dependencies, privilege needs, data flows and failure domains;
- known defects, competing implementations and unresolved questions;
- target adapter/port decision and rollback route.

Keep / Transform / Reject is decided per capability, with explicit rationale. Similar names or documentation references do not establish technical dependency.

### 3.3 Migration modes

Choose per capability, not globally:
- **Adapter first:** preserve a stable source boundary while proving target contract compatibility.
- **Port:** reimplement behavior against canonical contracts when source coupling or risk makes direct import unsuitable.
- **Vendor:** copy a pinned, license-reviewed component when a stable external runtime dependency is not viable.
- **Retain as research:** preserve lineage and evidence without including it in the runtime.
- **Reject:** record why it is unnecessary, unsafe, duplicative, or unproven.

Do not use history-filtering or destructive source cleanup as the default. Preserve source history and source snapshots; target history should make the migration decision and provenance explicit.

## 4. Canonical contracts and compatibility

The canonical domain model is:
- Intent: objective, expected outputs, constraints, acceptance criteria, preferences, initiator.
- Authority/Decree: principal, issuer, exact action and resource scope, decision, policy version, validity interval, revocation state, signature and verification evidence.
- Plan: capability versions, dependency DAG, assumptions, resource envelope, risk tier and blocked gaps.
- Execution: run, attempt, worker, lease/fencing token, idempotency key, state and timestamps.
- Event: stable event ID, aggregate/run ID, monotonic sequence, actor, event type, schema version, occurred/observed times, causation/correlation IDs and previous/current digest.
- Artifact: immutable content digest, media type, producer, input digests, configuration and tool versions, storage locator and provenance.
- Evidence: claim, exact subject digest, method, verifier identity/version, raw evidence references, observation time, status and limitations.
- Release: exact Intent, run, artifact and evidence digests, authority decision, sign-offs, builder/provenance attestations and rollback reference.
- Capability: version, source pin, contract, privileges, tests, verifier, admission state and revocation path.

Compatibility rules:
1. Use versioned machine-readable schemas and a documented compatibility policy.
2. Test old→new and new→old mappings where compatibility is claimed; preserve unknown fields or reject explicitly rather than silently dropping semantics.
3. Use canonical serialization before hashing; specify Unicode, numeric, timestamp and map-order rules.
4. Add property-based and mutation tests for validators, hash bindings and state transitions.
5. Maintain golden vectors across independent implementations (including the Rust checker where admitted).
6. Keep epistemic state separate from execution state. Do not encode either as a boolean.

## 5. Runtime, orchestration and recovery

### 5.1 Delivery semantics

Assume queues can redeliver and workers can crash at any instruction. Prefer at-least-once delivery with explicit idempotency and reconciliation over an unsubstantiated exactly-once claim.

Every attempt must have:
- durable attempt ID and monotonic fencing token;
- lease owner, lease expiry and heartbeat history;
- stable idempotency key derived from operation identity and immutable inputs;
- explicit side-effect boundary and reconciliation procedure;
- bounded resource/time budget and cancellation behavior;
- durable event record before acknowledging completion.

An expired lease is not proof of non-execution. A worker exception is not proof that no side effect occurred. Unknown outcome blocks retry until an independent reconciliation establishes safe retry or an idempotent replay contract applies.

### 5.2 State and event history

- Persist events before advancing externally visible state.
- Make event append atomic with sequence allocation and expected-head compare-and-swap.
- Make projections rebuildable from validated events.
- Use snapshots only as accelerators; verify snapshot digest and event-head binding before use.
- Test crash points between every durable write and side effect.
- Maintain independently held, signed checkpoints outside the runtime's write authority. A hash chain alone detects local edits only relative to a trusted head; it does not prevent wholesale history replacement.

### 5.3 Worker isolation

Default-deny execution:
- explicit capability allowlist and per-task authority;
- isolated filesystem/workspace and output-root enforcement;
- no ambient credentials; short-lived, task-scoped credentials only;
- network egress allowlist (default none);
- CPU, memory, process, file-size and wall-clock limits;
- OS/container sandbox appropriate to the threat model;
- audit of sandbox fallback paths: if required isolation is unavailable, the worker must not start;
- kill, revoke, quarantine and rollback controls.

A Python API called Sandbox is not proof of OS-level isolation. Test the actual process boundary and adversarial escape cases.

## 6. Witness, evidence and software supply chain

### 6.1 Independent verifier

Witness should:
- recompute artifact hashes from raw bytes;
- validate evidence subject hashes and provenance links;
- replay the relevant event chain and state transitions;
- independently execute the checks it claims to verify;
- report tool/version/configuration and unavailable inputs;
- detect stale, missing, contradictory and producer-authored evidence;
- emit a signed verification statement tied to exact run and artifact digests.

Reduce common-mode failure: separate implementation, dependency set, execution identity, credentials and storage permissions where practical. Record residual shared dependencies explicitly.

### 6.2 Build and artifact provenance

Adopt supply-chain attestations incrementally:
1. Generate a machine-readable SBOM (SPDX or CycloneDX) for each release.
2. Generate build provenance identifying source revision, builder identity, build recipe, dependencies and artifact digest.
3. Sign artifacts/attestations with workload identity or an equivalent managed signing identity; avoid long-lived private keys in repository secrets.
4. Verify signature, signer identity, source pin, builder and policy before release promotion.
5. Store attestations beside immutable artifacts and replicate the verification record outside the producer's trust domain.

Use SLSA as a graduated assurance target and in-toto/Sigstore concepts where they fit. Do not claim a SLSA level until every required control is evidenced.

## 7. Observability and operational learning

Use OpenTelemetry-compatible traces, metrics and structured logs. Carry stable identifiers across every boundary:
**intent.id, run.id, plan.id, task.id, attempt.id, worker.id, artifact.digest, evidence.id, release.id**.

- Spans represent operations with duration and parent/child causality.
- Events represent meaningful state changes and point-in-time outcomes.
- Metrics measure queue age, lease expiry, retry/reconciliation, worker saturation, artifact throughput, verifier disagreement, blocked releases and recovery.
- Redact secrets and personal data at emission; telemetry is not a secret store.
- Every final run report links to raw evidence, not just dashboards.

Track DORA's five delivery metrics for the software delivery process: change lead time, deployment frequency, failed deployment recovery time, change fail rate and deployment rework rate. Add GENESIS-specific outcome measures: verified-artifact rate, evidence freshness, independent-verifier disagreement, unsafe-retry prevention, restore success and cost per accepted artifact. Never optimize a metric by weakening acceptance.

## 8. Testing strategy: prove failure handling

A passing unit suite is necessary but insufficient. The required testing pyramid is:
1. Schema and unit tests.
2. Property-based, mutation and golden-vector tests.
3. Contract and differential tests across adapters and donor implementations.
4. Integration tests with real process boundaries and durable stores.
5. Fault-injection tests: kill worker, expire lease, duplicate message, reorder event, partition storage, corrupt checkpoint, rotate/revoke authority, fail verifier, alter artifact after QA.
6. Clean-clone reproducibility tests with network disabled except explicitly declared providers.
7. End-to-end tests that create a real artifact through the production adapter and independently inspect the exact output.
8. Restore and rollback drills from separately retained backups/checkpoints.

For every failure test, assert both the visible status and the absence of forbidden side effects. Keep fixtures deterministic, but never label fixture media as real production evidence.

## 9. Media and semantic acceptance

Separate the following claims; one cannot substitute for another:
- **Technical:** decodeability, codec/container, duration, dimensions, frame rate, audio streams, loudness/clipping, black/silent frames, corruption and synchronization.
- **Semantic:** the artifact depicts/contains the requested subject, sequence, language, facts and constraints.
- **Editorial/aesthetic:** pacing, continuity, composition, intelligibility, originality and suitability for the intended audience.
- **Rights and release:** source licenses, music/voice/image rights, consent, attribution and human sign-off.

Each check is bound to the exact artifact digest. VLM/LLM critics are fallible assessors, not oracles: preserve raw observations, model/version/prompt, confidence and disagreements. If an assessor is unavailable or errors, status is UNAVAILABLE/INCONCLUSIVE, never automatic PASS. Require human/rights-holder approval wherever the authority policy says so.

## 10. Autonomy and controlled evolution

Autonomy is bounded by an explicit risk policy:
- low-risk, reversible, sandboxed actions may be automated within delegated scope;
- actions with external side effects require idempotency/reconciliation and appropriate authority;
- high-impact, irreversible, rights-sensitive or production-release actions require explicit human authority unless a valid prior delegation covers the exact scope.

The self-expansion cycle is:
**Observe → Capability Gap → Proposal → Build → Sandbox → Independent Tests → Security Review → Witness → Registry → Canary → Controlled Activation → Monitor → Revoke/Rollback**.

A generated worker cannot approve itself, change its own authority, disable its verifier, or promote its own release. Admission must be signed by an independent policy authority and reversible. Discovery/build/activation remain separate gates; a proposed capability is not an installed capability.

## 11. CI/CD and repository governance

- Keep PRs small, short-lived and focused; protect the mainline with required checks and review ownership.
- Pin third-party actions to immutable commit SHAs; restrict workflow token permissions to the minimum required.
- Separate untrusted PR validation from privileged release workflows; never expose production credentials to untrusted code.
- Run unit, contract, integration, security, license, SBOM and end-to-end checks at appropriate stages.
- Require exact-head status checks and verify that the checked SHA equals the proposed merge SHA.
- Build once, attest once, promote the same digest; do not rebuild silently between QA and release.
- Use dependency update automation, secret scanning, static analysis and vulnerability triage with documented exceptions.
- Keep production environments protected and deployment approvals separate from code merge approval.

Use DORA outcomes to improve delivery flow; do not equate branch count, PR count, commits, or CI green rate with value delivered.

## 12. Revised execution sequence and gates

| Gate | Work | Exit evidence |
|---|---|---|
| G0 Source preservation | Refresh all 92 repositories and source snapshot | Exact source heads, refs, trees, LFS, licenses, workflow inventory, checksums and audit-tool SHA |
| G1 Capability discovery | Complete passports and call/data-flow maps | Every candidate is KEEP / TRANSFORM / RESEARCH / REJECT with source evidence and unresolved items |
| G2 Contract convergence | Canonical schemas, adapters and compatibility tests | Golden vectors, property/mutation tests, differential behavior and explicit unmapped states |
| G3 Secure foundation | Decree, Authority, journal, state replay, checkpoints, registry | Signed authority verification, independent checkpoint custody, deterministic replay and tamper tests |
| G4 Runtime reliability | Durable queues, leases, fencing, idempotency, sandbox, supervisor | Crash/partition/duplicate/unknown-outcome tests; no unsafe retry or stale worker mutation |
| G5 Integrated production | Planner→workers→real provider→artifact store | Real artifact, exact run manifest, raw logs, provenance and reproducible clean-clone execution |
| G6 Independent QA | Technical, semantic, editorial and rights checks | Independent verifier statements bound to exact bytes; disagreements and unavailable checks explicit |
| G7 Evolution | Gap discovery through canary and revocation | New worker independently admitted, activated, monitored, disabled and rolled back |
| G8 Release and operation | SBOM, signed provenance, protected release, restore | Verified release bundle, external checkpoint, backup restore drill and operating metrics |
| G9 Source independence and switch | Run with source account unavailable; compare and rollback | No hidden source-account dependency; accepted side-by-side comparison and rollback |

Gates are sequential for admission; research and implementation within a gate may be parallelized. A later gate cannot waive an earlier blocker. Production remains blocked while the existing production pause or missing authority is in force.

## 13. Release Evidence Bundle

Every accepted release must contain:
- canonical Intent and authority/decree verification;
- plan and capability versions;
- exact source revision and build recipe;
- run/task/attempt identifiers and event-chain head;
- artifact bytes or immutable locator plus SHA-256;
- SBOM and signed build provenance;
- raw technical and semantic QA evidence;
- independent Witness statement and verifier identity;
- human/rights-holder approvals where required;
- known limitations and unresolved status list;
- rollback artifact, backup/checkpoint references and restore evidence.

A release manifest is valid only if all referenced digests verify and every required status is PASS or an explicitly authorized waiver. No waiver may convert missing evidence into a factual claim of correctness.

## 14. Definition of done

GENESIS is not fully accepted until all are true:
1. A clean clone can install and run without undocumented source-account resources.
2. A natural-language Intent yields a plan and real artifact using an actual provider/production tool.
3. The run survives controlled interruption and resumes without duplicate unsafe side effects.
4. A separate verifier validates exact bytes, provenance, event history and required quality claims.
5. A second clean run can reproduce the declared deterministic portions; nondeterministic provider variance is recorded and bounded.
6. Tampering, stale evidence, revoked authority, worker loss, unavailable verifier and checkpoint corruption fail safely.
7. The release bundle is complete, signed, independently verifiable and restorable.
8. Semantic/editorial/rights acceptance is present where the Intent requires it.
9. Metrics and operational runbooks exist; rollback and restore drills have actually passed.
10. Every remaining limitation is explicit. No PARTIAL/UNKNOWN/NOT_RUN/BLOCKED item is hidden behind an overall ACCEPTED label.

## 15. External references checked 2026-12-22

- GitHub Docs — [Planning your migration to GitHub](https://docs.github.com/en/migrations/overview/planning-your-migration-to-github): inventory, source/history/metadata and migration strategy.
- DORA — [Software delivery performance metrics](https://dora.dev/guides/dora-metrics/) and [Continuous delivery](https://dora.dev/capabilities/continuous-delivery/): throughput, instability and reliable delivery.
- OpenTelemetry — [Semantic conventions](https://opentelemetry.io/docs/concepts/semantic-conventions/), [Events](https://opentelemetry.io/docs/specs/semconv/general/events/) and [Observability primer](https://opentelemetry.io/docs/concepts/observability-primer/): correlated traces, metrics, logs and event semantics.
- SLSA — [Supply-chain Levels for Software Artifacts](https://slsa.dev/): graduated build provenance and integrity.
- in-toto — [Attestation framework](https://in-toto.io/): verifiable supply-chain steps and metadata.
- Sigstore — [Documentation](https://docs.sigstore.dev/): signing and verification workflows.
- NIST — [AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework): governance, measurement and management of AI risks. The NIST SI RMF 2.0 material announced on 2026-12-09 is a draft and is not treated here as a finalized standard.

External references inform the engineering choices; they do not prove that GENESIS has implemented or passed them.
