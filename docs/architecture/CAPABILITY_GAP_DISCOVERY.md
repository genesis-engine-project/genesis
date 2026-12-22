# Capability Gap Discovery v0.1

## Purpose

Convert an Intent's explicit `required_capabilities` into an evidence-labelled gap report. Discovery is a read-only planning input: it does not authorize workers, mutate the registry, create code, or start execution.

## Inputs

- Intent-like mapping with a unique, non-empty `required_capabilities` list.
- Capability registry with unique IDs and explicit `implementation_status` values from the GENESIS status vocabulary.
- Optional dependency graph mapping a capability ID to its prerequisites.

## Deterministic behavior

1. Validate input shape and reject duplicate requirements or registry IDs.
2. Expand prerequisite closure with depth-first traversal.
3. Reject dependency cycles instead of producing a partial or ambiguous order.
4. Preserve explicit states such as `ABSENT`, `BLOCKED`, `UNAVAILABLE`, `UNKNOWN`, and `PARTIAL`.
5. Mark a capability `PASS` only when implementation status is `PASS`, runtime use is `OBSERVED`, and at least one test reference exists.
6. Return findings in deterministic dependency-first order.
7. Set `execution_authorized=false` unconditionally.

## Tests

`test_capability_gap_v01.py` covers partial and absent capability detection, deterministic dependency ordering, transitive dependency closure, cycle rejection, duplicate IDs, malformed evidence and invalid state combinations. The suite is wired into `.github/workflows/genesis-v05-watch.yml`.

## Boundaries and limitations

- The report does not verify the referenced test run or source evidence; it classifies registry claims.
- The dependency graph is supplied by the caller; this module does not infer dependencies from code.
- A `PASS` here means registry evidence is internally sufficient under this narrow rule, not that the whole Intent is executable or releasable.
- Authority, planning, worker admission, sandbox execution, independent verification, and release remain separate gates.
- The discovery function never changes the capability registry and never grants execution authority.
