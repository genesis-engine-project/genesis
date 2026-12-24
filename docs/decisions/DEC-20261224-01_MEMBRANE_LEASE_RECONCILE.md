# Decision DEC-20261224-01 — Membrane Witness, Verification Lease, Fixed-Point Reconcile

| Field | Value |
|-------|--------|
| Decision ID | DEC-20261224-01 |
| Date (UTC) | 2026-12-24 |
| Principal | operator session on genesis-engine-project/genesis (trend + canon synthesis) |
| Repository | genesis-engine-project/genesis |
| Status | **ADOPTED_AS_ARCHITECTURE_TARGET** (implementation evidence still required per block) |
| Base | Constitution v0.1.0, CONTRACTS.md, GENESIS_CORE_V09, genesis-v05 fixed-point lineage |

## 1. Mission reminder (unchanged)

**One intention → one real, independently verified result.**

This decision does not weaken that principle. It makes four missing properties explicit so the logical architecture matches both the Intent→Release CORE and the genesis-v05 fixed-point/reconcile canon.

## 2. Objects adopted

| Object | Disposition | Notes |
|--------|-------------|-------|
| Witness as **membrane** (not pipeline stage) | **ADOPTED** | Continuous, fail-closed; may stop the wave. Producer ≠ Witness. |
| **Verification Lease** on Capability / Authority | **ADOPTED** | Capability and release authority live only while a fresh independent PASS exists. Expired lease → BLOCKED. |
| **FIXED-POINT RECONCILE** as first-class module | **ADOPTED** | x* = T(x*) + H_до ⊆ H_после. Branch preservation is not optional. |
| **Status + SHA + run-id + verdict** on every architecture block | **ADOPTED** | A map without evidence is incomplete under the law of completed result. |
| Effect-scoped Authority (optional strengthening) | TARGET | Authority describes allowed *effects*, not only tool lists. |
| Second independent executor slot | TARGET | Reserved seat for dual-execution verification; not mandatory in v0.9. |

## 3. Architectural consequences

### 3.1 Independent Witness = membrane

- Witness is **not** step N in the Intent→…→Release conveyor.
- Witness is a continuous external membrane: rechecks event chain, artifact hashes, and release predicates; can issue stop (fail-closed).
- Same-process execution is explicitly **not** a separate trust domain until external checkpoint custody and process isolation are demonstrated (already noted in GENESIS_CORE_V09).

### 3.2 Verification Lease

- Every admitted Capability and every release-scoped Authority decision carries a lease bound to independent evidence.
- Freshness window and test suite are declared; the agent/runtime cannot renew its own lease.
- Missing, stale, or UNKNOWN independent evidence → capability or release is BLOCKED (never silent PASS).

### 3.3 Fixed-Point Reconcile (module 10)

- Lattice / meta_operator / Ψ (genesis-v05) and `reconcile.py` are not deleted history; they become an explicit architecture module:
  - Fixed-point iteration and measured emergence where applicable.
  - Reconcile of competing branches with H_до ⊆ H_после (no silent loss of history).
- Pipeline Intent→Gate remains valid for a single run; fixed-point/reconcile is the organism layer that keeps identity and continuity across runs and alternatives.

### 3.4 Block annotation rule

Any architecture diagram, CORE_MANIFEST entry, or capability registry row must carry, when claiming readiness:

| Field | Allowed values |
|-------|----------------|
| status | PASS / PARTIAL / ABSENT / BLOCKED / UNKNOWN |
| evidence | SHA and/or run-id |
| verdict | one of the six explicit verdicts used by witness (or explicit mapping) |

Numbers only from executed runs. Declarative completeness without evidence is NOT complete.

## 4. Explicit non-claims

- This decision does **not** authorize production release (RELEASE_POLICY default DENY remains).
- Adoption as architecture target is not the same as Gate D/F/H acceptance.
- No existing PASS evidence is rewritten; new criteria create new assessments.

## 5. Follow-up work (agents)

1. Update `docs/architecture/CONTRACTS.md` causal chain note: Witness is membrane; add Fixed-Point Reconcile and Verification Lease semantics.
2. Update `docs/architecture/GENESIS_CORE_V09.md` and CORE_MANIFEST with module 10 and lease language.
3. Annotate CAPABILITY_REGISTRY / CORE blocks with status + SHA where evidence exists; leave UNKNOWN where absent.
4. Keep CI green; red CI stops the wave.
5. Append a short pointer in `docs/decisions/GENESIS_DECISIONS.md` to this decision ID (do not rewrite prior sections).

## 6. Independent outcomes (process)

| Dimension | Outcome | Notes |
|-----------|---------|-------|
| Integrity | PRESERVED (process) | Additive decision; no history rewrite |
| Identity | PRESERVED | Target remains genesis-engine-project/genesis |
| Continuity | ESTABLISHED | Links CORE Intent→Release with genesis-v05 fixed-point lineage |

**Final status:** ADOPTED_AS_ARCHITECTURE_TARGET on decision file; implementation claims require executable evidence per block.
