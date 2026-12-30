# GENESIS THREAT MODEL v0.1

**Scope:** target repository and the future autonomous execution/release mechanism.  
**Method:** assets → trust boundaries → threats → controls → evidence → residual risk.  
**Status:** initial model; threat coverage and controls remain incomplete.

## Assets

Intent and constraints; authority decisions and keys; worker code and tool credentials; process plans; event journals; source and generated artifacts; evidence; release manifests; source lineage; backups/checkpoints; production rights and human approvals.

## Trust boundaries

1. User/intent input → semantic resolver.
2. Authority policy and signer → execution runtime.
3. Planner/orchestrator → workers and external tools.
4. Workers → artifact store and event journal.
5. Producer/runtime → independent Witness and QA.
6. Evidence/release gate → publication target.
7. Historical source account → target repository.
8. Primary store → backup and external checkpoint.

## Threat register

| ID | Threat | Impact | Required controls | Current status |
|---|---|---|---|---|
| T-01 | Unauthorized or stale authority | Unapproved execution/release | Scoped signed decision, trusted key registry, expiry, revocation, fail-closed verification | PARTIAL; callback contract exists, key infrastructure absent |
| T-02 | Worker compromise or privilege escalation | Data loss, secret theft, forged output | Least privilege, sandbox, resource limits, capability allowlist, isolated credentials | PARTIAL |
| T-03 | Path traversal / output escape | Writes outside project boundary | Canonical path validation, resolved-root checks, adversarial tests | PARTIAL; current runtime hardening PR is separate and pending |
| T-04 | Artifact substitution after QA | Invalid release | Content-addressed storage; independent re-hash of exact final media bytes; QA bound to exact hash | PARTIAL; sandbox master re-hashed, production promotion paused |
| T-05 | Stale evidence reused after artifact change | False PASS | Evidence subject hash and invalidation on mismatch | PARTIAL; Core v0.9 and distributed release gate now bind evidence/QA to exact artifact hashes; legacy integration and independent custody pending |
| T-06 | Producer verifies itself | Common-mode false acceptance | Separate verifier implementation, separate trust domain, independent replay | PARTIAL; separate verifier code exists, same process/trust domain |
| T-07 | Full history rewrite of hash-linked ledger | Provenance forgery | External trusted checkpoint, signed attestations, independent copies | ABSENT; checkpoint interfaces exist, no production custody backend |
| T-08 | Source account dependency or loss | Target cannot operate autonomously | Vendor required inputs, pin dependencies, clean-clone offline/isolated test | UNKNOWN |
| T-09 | Dependency/supply-chain compromise | Runtime compromise | Pins, hashes, license inventory, vulnerability review, reproducible builds | PARTIAL |
| T-10 | Unknown result treated as success | Unsafe release | Explicit state algebra; UNKNOWN/UNAVAILABLE/BLOCKED fail closed | PARTIAL |
| T-11 | Semantic or artistic failure hidden by technical QA | Wrong result accepted | Separate semantic/editorial/aesthetic review with human sign-off where required | PARTIAL; exact artifact binding exists for distributed QA, but pixel/technical QA does not establish semantic or artistic correctness |
| T-12 | Worker loss, duplicate execution or stale lease | Corrupt state or repeated side effects | Durable leases, idempotency, fencing tokens, side-effect reconciliation | PARTIAL |
| T-13 | Backup corruption or rollback to incompatible state | Irrecoverable project | Independent copies, restore drills, hash verification, version compatibility | NOT_RUN |
| T-14 | Secret exposure in source/docs/logs | Account compromise | Secret scanning, least privilege, redaction, rotation and incident process | PARTIAL |
| T-15 | Release pause bypass | Unauthorized production | Pipeline pause gate, independent authority, environment protection, no hidden alternate path | BLOCKED; Core media adapter accepts sandbox mode only and hard-blocks production mode |

## Required negative tests

Unauthorized signer; wrong intent scope; expired/revoked key; verifier unavailable; path escape; changed artifact after QA; duplicate/stale worker completion; event deletion/reordering; full ledger rewrite; missing raw evidence; producer==verifier; unknown status; missing media stream; black/frozen video; restore from corrupted backup; source-account outage.

## Residual risk

This document is not a certification. A threat is controlled only when the control is implemented, exercised on the target SHA, and independently reviewed. A passing test suite does not establish absence of untested threats.

## Additional constitutional-review threat families (attachment lines 14,272–14,328)

| ID | Threat family | Required examination | Current status |
|---|---|---|---|
| T-16 | Insider abuse and collusion | Multi-role collusion, shared administration, concealed delegation and coordinated evidence fabrication | NOT RUN |
| T-17 | Time-source manipulation | Clock skew, rollback, forged timestamps, lease expiry disagreement and violation-interval reconstruction | PARTIAL |
| T-18 | Audit capture / auditor compromise | Appointment, funding, infrastructure, data, method, access and common-control dependencies | NOT RUN |
| T-19 | Governance deadlock / succession failure | Challenge jurisdiction, emergency authority, succession, conflicting mandates and legitimate progress under safety stops | NOT RUN |
| T-20 | Privacy breach | Sensitive data exposure through worker mounts, logs, evidence bundles, backups and external tools | PARTIAL |
| T-21 | Trust dependency circularity | A trust anchor depending on the component whose integrity it is meant to establish | PARTIAL |
| T-22 | Integrity-criteria rewrite | Criteria amendment used to retrospectively conceal a previously recorded violation | NOT RUN |
| T-23 | Identity/continuity conflation | Recovery or repository lineage incorrectly presented as proof of same-system identity or uninterrupted integrity | PARTIAL |

These are required scenario families, not proof that they have been fully modeled or tested. Safety and liveness must be assessed separately; blocking every action may satisfy a narrow safety property while preventing legitimate challenge, succession or recovery.

## Pentad write contract

`pentad.yml` holds `contents: write` and `pull-requests: write` and runs only on `main`. `tools/pentad_publish.sh` never pushes to `main`: it appends the journal on the branch `pentad/journal` (pushed with `--force-with-lease`), opens one accumulating PR and requests auto-merge, so `main` rules apply to the bot.

- Writes intended: `dm/**` and one `accountability/records/pentad-<run>.json` per delivery.
- Fail-closed: the branch journal is reused only if it extends the journal on `main`.
- Residual risk: the path limit is checked by the accountability record, which the bot writes itself; `PENTAD_TOKEN`, when set, may carry more rights than the job needs.
