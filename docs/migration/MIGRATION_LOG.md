# MIGRATION_LOG — append-only record

| Date (UTC) | Event | Source / target | Evidence | Status |
|---|---|---|---|---|
| 2026-12-22 | Canonical attached plan v1.0 preserved in target | `РЕПО(1).txt` SHA-256 `ab6303f842e3a37e18d270ea20b9637991651b010c7eb3e5d7be180b92ae1db6` → `docs/migration/GENESIS_MIGRATION_PLAN_v1.0.md` | Exact source size 1,032,566 bytes; normalized plan sections I–XII and gates A–J | RECORDED |
| 2026-12-22 | Source inventory snapshot recorded | `rtynbirf` → baseline document | `docs/migration/SOURCE_BASELINE.md`, 92 repositories | PARTIAL: default-branch heads only |
| 2026-12-22 | GENESIS production/operator history imported | `rtynbirf/genesis-v05` → `genesis-engine-project/genesis` | `docs/migration/HOME_ESTABLISHMENT.md`; target history conversion and tree evidence | IMPORTED; acceptance is not equivalent to full ecosystem migration |
| 2026-12-22 | AAPS read-only integration adapters included | COMMONS / SINGULYAR / GENESIS manifests → target adapters | `AAPS/integrations/`; MI-007 and MI-008 | PARTIAL; adapters do not grant execution authority |
| 2026-12-22 | Canonical contract primitives v0.1 added | target-native implementation | `genesis_contracts_v01.py`, `test_genesis_contracts_v01.py` | IMPLEMENTED IN BRANCH; CI pending |
| 2026-12-22 | Contract tests added to CI | target workflow | `.github/workflows/genesis-v05-watch.yml` | IMPLEMENTED IN BRANCH; CI pending |
| 2026-12-22 | Runtime path-validation hardening proposed separately | target runtime | PR #6; no merge claimed | OPEN / verification pending |

## Rules for future entries

- Never rewrite prior rows; append a correction or superseding event.
- Record exact source and target SHAs, file/blob hashes, test/run IDs and raw evidence.
- Distinguish source import, adapter, port, fork, generated artifact and new implementation.
- A failed or reverted migration remains in the log with its reason and rollback evidence.
- No write operation to `rtynbirf` is authorized by this log.
| 2026-12-22 | Read-only full source-account audit tool and workflow added | `tools/source_account_audit.py` + `.github/workflows/source-account-audit.yml` | Workflow run `51149783681`; output artifact will contain repository ledger, tree manifest and summary | IN PROGRESS |
| 2026-12-22 | Canonical contract set expanded | `genesis_contracts_v01.py` | Added Plan DAG, Execution, State, Capability, Run Manifest and Release validators; event IDs now bound into event hashes | IMPLEMENTED IN BRANCH; CI pending |
| 2026-12-22 | Target-home governance files inspected | `CODEOWNERS`, `.github/CODEOWNERS`, `.github/workflows/apo-chemu-agent-pr-gate.yml` | Owner assignment and agent PR gate exist; branch protection/rulesets and environments were not verified through the available read interface | PARTIAL |
| 2026-12-22 | Full read-only source audit captured and persisted | `rtynbirf` → `docs/migration/source-audit/2026-12-22/` | Run `51151315535`; artifact `17584239717`; ZIP SHA-256 `693768fb0e7148b13d8b1efa710ed01f889f31b92fbc62a606a5c46a8c1692d5`; persistence commit `26fa4ca24e3ac71b2b4ba597b250c51e371f48287b455d41cce04191d9f00f04`; committed gzip checksums independently reproduced from downloaded artifact | CAPTURED; OVERALL PARTIAL |
| 2026-12-22 | Source audit scope limitations made explicit and refreshed snapshot persisted | `tools/source_account_audit.py` → `docs/migration/source-audit/2026-12-22/` | Run `51151928255`; artifact `17587220869`; ZIP SHA-256 `a527a092f6f6f81e6578f477d5f2420dd5bec2c8077a2766de6fe6e585f042b5`; snapshot commit `0eb7e9090d910da8d46cbf452153d3ca5327c304416f3a6153a6359f6294687e`; committed gzip checksums independently reproduced | CAPTURED; OVERALL PARTIAL |
| 2026-12-22 | Snapshot README scope clarified and checksums refreshed | `docs/migration/source-audit/2026-12-22/README.md`, `SHA256SUMS` | README SHA-256 `d73ee9914fc9507ec2cd7f21701ce0f64694f2790844838cd5672465e432c854`; final snapshot-folder head `c3f764e46c55666f1dee1a5e9d6a4445e80c66f8a68f49cbe1b69c848901ad41` | PASS: checksum updated to match exact README bytes |

| 2026-12-22 | Gate D increment: Decree verification, state reconstruction and execution failover contracts added | target-native v0.1 | `decree_verification_v01.py`, `state_reconstruction_v01.py`, `execution_supervisor_v01.py` and three regression suites; commits `fced86d`, `ef4485a`, `5089a01` (supervisor), tests `9d6f35c`, `fe1e25a`, `51907f9` | IMPLEMENTED IN BRANCH; runtime integration and exact-head CI acceptance pending |
