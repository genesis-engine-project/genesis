# Provenance — Process supervisor capability

- Capability: CAP-SUPERVISOR-001
- Source candidate: `rtynbirf/agryp` (current source HEAD is recorded in `GENESIS_LINEAGE.md` and SOURCE_BASELINE).
- Target implementation: none admitted.
- Observed behavior: not established in the target repository.
- Tests: none in target.
- Status: ABSENT.
- Next: inspect supervisor code, isolation model, failure semantics, license and interfaces; compare against current worker runtime before any port.

## Source comparison — exact observed candidate (2026-12-22)

- Source: `rtynbirf/agryp@0a3bf9e1d6242dd7e325d909c353bb746ca39862` (MIT; license blob `747ea2b370a6fad848cb46586eebea948f100b99`).
- Code: `src/agryp.c` blob `7a4eed48f65b1f37c4a5cc88542450375aab2db8`; host jail audit helper `demo/audit_jail_host.py` blob `50566c2410abf6dd442c31339eaddeca55f37d12`; CI workflow blob `d8357a41dbebc9f5ecf33010054db398365c52d2`.
- Finding: actual process lifecycle, restart/backoff and resource budget mechanisms exist. However, if namespace clone fails, code logs `jail-skip`, disables jail flags and retries with ordinary `fork()`.
- Decision: remains a process-supervisor candidate, not an accepted isolation boundary. Target integration must block start when required isolation cannot be established.
- Full pin and evidence: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-SUPERVISOR-AGRYP-001`.
