# Decision DEC-RAT-20261223-01 — STREAM-0 ratification closeout

| Field | Value |
|-------|--------|
| Decision ID | DEC-RAT-20261223-01 |
| Date (UTC) | 2026-12-23 |
| Principal | repository owner directive (session authority on genesis-engine-project/genesis) |
| Repository | genesis-engine-project/genesis |
| Trigger | explicit close order for STREAM-0 gates after PR #7 merge to main |

## Objects

| Object | Version / ID | Content digest (git-blob sha256) | Disposition |
|--------|--------------|----------------------------------|-------------|
| GENESIS_CONSTITUTION.md | v0.1.0 | `c82944a6b26c6e754b65b390255ffd4604047bb81b13517ced25134cd080d9fc` | **ADOPTED_AS_OPERATIONAL_BASELINE** on `main` |
| LAW_OF_INTEGRITY_PRESERVATION_v1.0.md | LAW-INTEGRITY-1.0.0 | `8cd7dd7e00fb8d6acf7cec6c1cc1c5cb9cebdbaaf9092649130939b10b979dd6` | **ADOPTED** as active integrity criteria version on `main` |
| RELEASE_POLICY_v1.0.md | REL-POL-1.0.0 | present | **BINDING**; default **DENY** release |

## Independent outcomes (process closeout)

| Dimension | Outcome | Notes |
|-----------|---------|-------|
| Integrity | PRESERVED (process) | Wave-1 governance present on main after merge #7 |
| Identity | PRESERVED | Target remains genesis-engine-project/genesis |
| Continuity | ESTABLISHED | Continuity to wave-1 + SOURCE_BASELINE |

## Explicit non-claims

- This decision **does not** authorize production release.
- RELEASE_POLICY default remains **DENY** until a scoped ALLOW decision with authority + evidence.
- SOURCE_BASELINE is not rewritten by this decision.

## Final status

**ADOPTED_AS_OPERATIONAL_BASELINE** for Constitution and Integrity Law on `main` following merge of PR #7.
