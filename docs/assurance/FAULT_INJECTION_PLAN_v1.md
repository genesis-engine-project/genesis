# Fault Injection Plan v1 — GENESIS durable/retry stack

**Status:** PLAN + MVP suite — `test_fault_injection_mvp.py` covers FI-01/02/03 analogues on DistributedStore  
**Binding roadmap:** `docs/migration/ROADMAP_POST_AUDIT_P0_2026-12-24.md` STREAM-D  
**Rule:** no merge of retry stack (#35…#52) to `main` without drills below PASS on the exact head SHA.

## 1. Purpose

Prove fail-closed behaviour under process death, duplicate intents, lease races and journal corruption. Green unit tests alone are insufficient.

## 2. Drill matrix (MVP)

| Drill ID | Fault | Expected |
|----------|-------|----------|
| FI-01 | `kill -9` worker mid-task | no double-apply; restart resumes or BLOCKED with evidence |
| FI-02 | Duplicate retry intent | second intent rejected or idempotent no-op |
| FI-03 | Lease expiry while running | BLOCKED/supervision path; no silent success |
| FI-04 | Corrupt journal tail byte | verify/witness FAIL; no ACCEPTED |
| FI-05 | Two hosts same worker id | fencing epoch rejects one |

## 3. Exit criteria

- Each drill: automated, non-interactive, exit 0 only if expected fail-closed outcome observed.
- Report JSON: `{drill_id, head_sha, status: PASS|FAIL, evidence_digest}`.
- Required for D3 merges.

## 4. Non-goals

- Chaos across full production media pipeline
- Exactly-once claims for external side effects without provider support
