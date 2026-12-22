# GENESIS_LINEAGE — происхождение и преемственность

**Baseline:** source snapshot in `docs/migration/SOURCE_BASELINE.md`; target foundation imported as described in `docs/migration/HOME_ESTABLISHMENT.md`.

## Lineage rules

1. A source repository name never establishes architectural authority.
2. Every admitted mechanism is pinned to a source commit SHA and source file/blob identity.
3. The target commit and target path are recorded separately from the source identity.
4. A source implementation, an adapter, a port and a derived implementation are different lineage relations.
5. Tests must establish preserved properties; code similarity or a successful copy does not.
6. Competing mechanisms remain candidates until comparative acceptance.
7. No source account write is part of this migration.

## Known lineage candidates

| Capability | Source candidate(s) | Target representation | Current status |
|---|---|---|---|
| Production/operator base | `rtynbirf/genesis-v05@3e8b99b89b499916337eedcd8e88d0e4cbcffb37` | Imported history in this repository; see HOME_ESTABLISHMENT | Imported; property preservation still requires staged acceptance |
| Intent/runtime alternatives | `polymath-os@19d9530faf1f89b2eeb0136f479d9845c3d5e7f8`, `singulyar@9aee4e116d8b0497e16d70a4c924dacc26cbee51`, `runtime-protocol@11c8c428504a49067ab93cd6900261cfaa3afa3f` | No donor runtime port admitted | Candidates; semantic equivalence UNKNOWN |
| Organism/memory/task graph | `commons@d3d5793de44cd19c13b1137465239102b4b814b8`, `task-graph-propagator@20a8bc6dc271ac70fa5611c18ad3106c6c089f91`, `cell-swarm@15652a21cc5d16f3086410c6cf65aad1d2c4a58b` | Read-only TaskGraph adapter in `AAPS/integrations/commons_taskgraph_adapter.py` | Adapter exists; no upstream execution authority transferred |
| Human review/consent envelope | `singulyar@9aee4e116d8b0497e16d70a4c924dacc26cbee51` | `AAPS/integrations/singulyar_intent_adapter.py` | Review-intent adapter only; does not grant transport or release authority |
| Witness / chain checks | `nemoy-svidetel@8d2283dcf71080242ae218830e52b0260a3ac621`, `cell-rs@57021171eb406181be66ccaaad157d0dfbc32bd1`, `nous@9bc2144d262ca291e53c082365397af53ae8f2b7` | `witness_v05.py` and target QA modules are separate mechanisms | Comparative independence review open |
| Process supervisor | `agryp@0a3bf9e1d6242dd7e325d909c353bb746ca39862` | No admitted target module | Candidate only |
| Epistemic evidence | `lex-naturae@80e4aaf6a68ee08317ea78bab0574a7169c05eec`, `disciplina-myshleniya@1a53fb3cb9c9a1b5b228d46fe66e199fb364336e` | No canonical target integration | Candidates only |
| Agent/media generation | `polymath-gen@acc74f223a16a1f646341dabe3d9c778f9a33b7e` | Existing explicit media worker adapters in target | No provider implementation assumed to be equivalent |

The source SHAs above are the API-observed default-branch heads from the current source inventory pass. Historical pins in older AAPS reports may refer to earlier commits; they must not be silently substituted for current heads.

## Imported-history caveat

The history-format conversion SHA-1 → SHA-256 and tree reconstruction are documented in HOME_ESTABLISHMENT. The target commit IDs are therefore not expected to equal source commit IDs. The source-to-target mapping must use the recorded conversion evidence, not string equality of commit hashes.

## Open lineage work

- Produce exact file-level source→target mapping for each admitted capability.
- Record license and attribution at the file/mechanism boundary.
- Compare alternatives under identical contract tests.
- Record dropped, transformed and retained behavior with rationale.
- Verify that normal target operation no longer fetches or depends on the source account.

## Runtime candidate reclassification (2026-12-22)

- `polymath-os` and `singulyar` remain runtime state-machine comparison candidates; neither is admitted without target Authority/Decree compatibility and differential failure/recovery tests.
- `runtime-protocol` is not a production executor candidate. Its pinned source is a numerical phase-transition model with demo-scale Euler integration and explicitly non-operationalized coefficients. It remains a research/model source only.
- `nous` is an evidence-ledger comparison candidate, not an external signing/checkpoint service.
- Exact evidence: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json`.


## Target-native Core v0.9 integration

- Implementation commit: `e92bc17c2403ae64ccb038ed7008acf0433171770358adef86a2c283c5594698`.
- New orchestration: `genesis_core_v09.py`; independent verifier: `independent_witness_v01.py`.
- Integrated target mechanisms: canonical contracts, Decree verifier, planner/DAG, Runtime/Artifact Registry, State reconstruction, existing media pipeline and binary media adapters.
- No external donor implementation was selected or copied for this increment.
- CI: [run 51164260858](https://github.com/genesis-engine-project/genesis/actions/runs/51164260858) — SUCCESS at the exact code revision above.
- Scope: generic JSON artifact path and sandbox-only real-media path. This is not full Gate D/F/H acceptance.
