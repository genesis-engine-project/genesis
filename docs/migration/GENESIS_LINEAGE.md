# GENESIS_LINEAGE — происхождение системы, механизмов и доказательств

**Document ID:** GENESIS-LINEAGE-001  
**Version:** 0.1.0  
**Status:** WORKING REGISTER — NOT A COMPLETED ACCOUNT-WIDE AUDIT  
**Target:** `genesis-engine-project/genesis` only  
**Source-account boundary:** `rtynbirf` is read-only; this register grants no write authority over source repositories.

## 1. Purpose and epistemic rule

This register records where target artifacts and mechanism candidates came from, what transformation was performed, and what evidence exists. It distinguishes:

- **history import** — preserving an existing repository's commit graph and content;
- **adapter/integration** — connecting a source-described interface without claiming the source implementation was migrated;
- **port** — a target implementation derived from an identified source mechanism;
- **comparison candidate** — inspected for behavior, but not admitted as a donor;
- **target-native implementation** — created in the target without claiming source equivalence;
- **unknown/unverified** — lineage or acceptance evidence is insufficient.

A repository name, README, matching filename, hash, passing unit test, or imported history alone does not establish functional equivalence, authorship, correctness, runtime use, license clearance, or migration acceptance.

## 2. Account-level baseline

The historical baseline records 92 public repositories under `rtynbirf`, with default-branch HEAD snapshots. The inventory is preserved in [SOURCE_BASELINE.md](SOURCE_BASELINE.md).

**Coverage boundary:** the baseline is a dated snapshot, not a current live inventory. It does not by itself establish complete branch/tag/release history, all historical trees, Git LFS object availability, dependency closure, code-level capability coverage, runtime behavior, licensing of every file, secrets status, or branch-protection state. The read-only audit artifacts and bounded code-signal studies extend the evidence, but the account-wide code/runtime/license/CI audit remains PARTIAL. See [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md) L-01, L-02, L-15 and L-16.

No source repository under `rtynbirf` is modified by this migration work.

## 3. Confirmed history import

### 3.1 `rtynbirf/genesis-v05` → `genesis-engine-project/genesis`

- Source main snapshot recorded as `3e8b99b89b499916337eedcd8e88d0e4cbcffb37` (SHA-1).
- The documented import reconstructed the source history using 15 patches, verified the reconstructed SHA-1 tree against the merged local tree, then converted the commit graph to the target repository's SHA-256 object format using fast-export/fast-import.
- The target main after the documented import was `3577ddf8630c8a2add7a672cc6db0dfa06ff12759775fb52aaaf92e16b38df4f` (SHA-256), with 1,617 commits and 1,041 files at that recorded point.
- Commit object hashes necessarily changed across SHA-1 → SHA-256 conversion. The history-import record states that messages, authors, dates and graph structure were retained; exact pairwise old/new commit mappings were not separately materialized in that record.
- Tags/releases and Issues/PRs were not part of that import wave.
- Evidence: [HOME_ESTABLISHMENT.md](HOME_ESTABLISHMENT.md), especially sections 1–4.

**Classification:** HISTORY IMPORT RECORDED. This does not mean the whole 92-repository ecosystem has been migrated or that every imported mechanism is accepted.

## 4. Integration and source-candidate lineages

| Target area | Recorded source lineage | Relationship | Current boundary |
|---|---|---|---|
| AAPS read-only integrations | COMMONS / SINGULYAR / GENESIS manifests | Adapter/integration | Partial; adapters do not grant execution authority. |
| Intent and planning | `polymath-os`, `singulyar` | Comparison candidates and selected source evidence | Target implementation remains PARTIAL; canonical contract is not wired through every entry point. |
| Runtime and recovery | `polymath-os`, `singulyar` | Behavior comparison and source-pinned evidence | Target runtime is PARTIAL; multi-host execution and process recovery are not proven. |
| `runtime-protocol` | Mathematical phase-transition model | Research/model lineage only | Explicitly not classified as a production execution runtime. |
| Authority / Decree | `polymath-os`, COMMONS, NOUS candidates | Comparative source lineage | Direct adoption is blocked where source behavior permits execution without mandatory Decree. |
| GENESIS Core v0.9 | Target-native composition of target contracts, Decree, Authority, planner/runtime, journal, Witness and media adapters | Target-native integration | PARTIAL; production keys, external checkpoint custody, OS isolation and real production remain open. |
| Capability-gap discovery | Target-native implementation in the capability-discovery stream | New target mechanism | Advisory only; it must never grant execution authority. |

Detailed source pins and mechanism-specific limitations belong in [SOURCE_CAPABILITY_EVIDENCE.json](SOURCE_CAPABILITY_EVIDENCE.json), [CAPABILITY_REGISTRY.json](../architecture/CAPABILITY_REGISTRY.json), and the corresponding files under [../provenance/](../provenance/).

## 5. Rules for adding or changing a lineage record

Every new mechanism record must include, where available:

1. Stable source repository identity and exact source commit SHA.
2. Exact source path(s), Git blob SHA(s), and license/attribution review.
3. Source behavior and contract as observed, including negative behavior and failure states.
4. Target path(s), target commit SHA, and whether the relationship is import, adapter, port, comparison, or target-native.
5. Tests, CI run IDs, runtime traces and exact artifact/evidence hashes.
6. Independent verification method and trust-domain limitations.
7. Alternatives and competing implementations retained for comparison.
8. Known gaps, unresolved conflicts, and rollback reference.

Missing evidence is recorded as `UNKNOWN`, `UNAVAILABLE`, `NOT_RUN`, `BLOCKED`, or another applicable explicit state. It is never silently upgraded to PASS.

## 6. Preservation and evolution

- Source repositories remain unchanged.
- Historical records are append-only; corrections supersede earlier records without erasing them.
- No source candidate is preselected as the final GENESIS core.
- No external studio or vendor pipeline is treated as GENESIS authority.
- Mechanisms are evaluated independently and may be retained, transformed, combined, rejected, or revisited.
- Branching, parallel experiments, merge and revert remain available; this register is not a fixed production chronology.

## 7. Current conclusion

The target repository has a recorded history import from `genesis-v05`, target-native architecture/runtime work, read-only integrations, and source-comparison evidence. The lineage is **PARTIAL**, not complete: the 92-repository source universe has not yet received a complete code/runtime/license/CI audit, and not every candidate capability has a verified source-to-target mapping and independent acceptance dossier.

This document records the present evidence boundary. It does not ratify the Constitution, close migration gates, lift the production pause, or authorize a production release.
