# GENESIS canonical contracts v0.1

**Implementation:** `genesis_contracts_v01.py`  
**Tests:** `test_genesis_contracts_v01.py`  
**Status:** foundational structural contract library; integration across all subsystems remains open.

## Canonical causal chain

`Intent → Authority → Planning → Execution → Events → Artifacts → Evidence → Independent Verification → Release`

This is a traceability model, not a mandatory temporal conveyor. Execution plans may branch and run in parallel; creative discovery and revision may loop.

## Explicit statuses

`PASS | FAIL | UNKNOWN | ABSENT | UNAVAILABLE | NOT_RUN | INCONCLUSIVE | BLOCKED | PARTIAL`

They are distinct epistemic/operational outcomes. They must not be collapsed into booleans or inferred from missing fields.

## Contract records

| Record | Required semantics |
|---|---|
| Intent | Versioned objective, required outputs, constraints, acceptance criteria and preferences |
| Authority Decision | Principal, role, decision, exact intent/action scope, validity interval, signature metadata and evidence |
| Plan | Selected capabilities, dependency graph, resource/risk envelope, assumptions and blocked gaps; execution DAG must be acyclic |
| Event | Run ID, contiguous sequence, actor, event type, timestamp, payload, previous hash and event hash |
| Execution | Execution/run IDs, intent and plan binding, status, time interval, attempts, worker invocations and event references |
| State | Snapshot ID, run, sequence, state hash, event-head hash and restore reference |
| Capability | Versioned worker capability, source and contract references, test evidence, independent verifier and admission decision |
| Run Manifest | Intent/plan/execution binding, event head, artifact hashes, evidence and authority references |
| Artifact | Stable ID, media/type, SHA-256, producer, input references, provenance and creation time |
| Evidence | Claim, subject reference and hash, method, verifier, observation time, raw evidence references, tool versions and status |
| Release | Exact artifact set, run and intent references, current independent evidence, valid authority and release verdict |
| Worker Candidate / Admission | Source and contract pins, test evidence, sandbox profile, independent verifier, scoped authority and admission verdict |

## Authority semantics

The v0.1 library now provides structural validators for Intent, Authority Decision, Plan DAG, Execution, State, Capability, Artifact, Evidence, Event, Run Manifest and Release, plus a fail-closed `authorize_intent` boundary. It requires an external authority policy and signature-verifier callback. It does **not** implement key management or a cryptographic signature algorithm. Without a verifier or policy, execution authorization is `UNAVAILABLE` or `BLOCKED`, never PASS.

A human approval string is not a signed authority decision. Existing runtime approval tokens are compatibility inputs, not canonical proof of authority.

## Evidence semantics

A PASS evidence record must identify raw evidence and a verifier distinct from the producer. Evidence binds to the exact subject SHA-256. A changed subject hash makes prior evidence stale.

The validator checks record structure and independence identifiers; it does not prove that the method is sound, the verifier is honest, or the claim is true.

## Event and history semantics

The event hash chain detects accidental or partial modification when the chain head is trusted. The implementation explicitly reports `external_checkpoint: ABSENT`. A full-history rewrite remains possible without an independently held checkpoint.

## Compatibility and migration

Worker admission v0.1 evaluates candidate evidence and fails closed without an external policy and signature verifier; it does not create workers or run their sandbox. Existing v0.5–v0.9 runtime records are not silently re-labelled as v0.1. Adapters must preserve source schema/version and map every source state to a canonical state. Unknown or unmappable states remain UNKNOWN/PARTIAL. Property-based and differential tests are required before contract freeze.
