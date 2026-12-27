# Implementation Contradiction 002 — Synthetic Harness

**Date:** 2026-12-27  
**Target:** `rc001_synthetic.py`, `test_rc001_synthetic.py` at PR #206 HEAD `597b25b8d2f958edb3b7d26f1a40e3cd0673ce3d6b97cc73708b388c44897565`  
**Status:** STATIC REVIEW FINDINGS; no live protocol execution  
**Purpose:** challenge whether green unit tests prove the advertised acceptance properties.

## Verified CI result

The repository's full-test-suite workflow completed successfully. Its log shows:

```
python -m pytest -q -p no:cacheprovider
2247 passed, 68 subtests passed in 13.31s
```

This proves the repository test suite passed at the recorded HEAD. It does not by itself prove every acceptance property below is implemented or that the synthetic harness is a faithful executable translation of the frozen protocol.

## Findings

### IC-02-01 — AT-10 does not test the condition its name claims

The test sets `candidate_id = None`, then calls `aggregate_attempts` with mixed source-native outcomes. Aggregation returns `INCONCLUSIVE` because outcomes are mixed; the code never reads `candidate_id`. Therefore the test would still pass if missing candidate records were silently accepted whenever outcomes were homogeneous.

**Required repair:** either define candidate presence as a normative precondition in the frozen source and enforce it in code, or rename/rewrite AT-10 so it tests only the condition actually asserted. Do not invent a new protocol requirement.

### IC-02-02 — mandatory anti-false-positive checks are disconnected from adjudication

`assess_mandatory_checks` exists and has a unit test, but neither `evaluate_k2_plus` nor `aggregate_attempts` calls it. A caller can receive `REVIEW_INDICATED` without supplying the three check outcomes. The report's claim that missing second-order closure review blocks complete adjudication is therefore not enforced by the aggregation path.

**Required repair:** verify the frozen corpus's exact scope and attach the required check record to the correct decision boundary; then make the production adjudication function fail closed. If these checks are per-attempt rather than cycle-wide, model them at that level.

### IC-02-03 — provenance and authority are caller-asserted booleans, not evidence-checked

`lineage_known=True`, `authority_precedes_discussion=True`, and `archive_coverage_complete=True` are accepted without a verifiable evidence locator, timestamp comparison, source identity or integrity check. The functions therefore validate declarations, not the underlying claims.

**Required repair:** distinguish `declared`, `evidence_attached`, and `independently_verified` states; require source references and temporal comparison where the frozen protocol requires them. Never label caller-supplied booleans as verified provenance.

### IC-02-04 — discovery diversity may be syntactically distinct but substantively dependent

The three signatures compare only `domain`, `access_channel`, and `selection_system`. There is no dependency graph or evidence that these labels correspond to genuinely separate upstream datasets, indexes, caches, ranking models, or copied source material. The comment warns against cosmetic labels, but the code cannot detect them.

**Required repair:** require a documented lineage/dependency record for each dimension and mark independence unresolved when shared upstream dependencies cannot be excluded. The protocol/source owner must define what counts as a distinct discovery condition.

### IC-02-05 — screening gate is not part of the end-to-end path

`assess_screening_material` can flag embedded substantive arguments, but the aggregate and K2+ evaluator do not require a screening assessment record. This permits an otherwise positive result without demonstrating that the screening gate was applied.

**Required repair:** identify the exact protocol boundary at which screening clearance is mandatory and make it an explicit input to that boundary, without treating an artifact's type label as proof of clean contents.

### IC-02-06 — tests prove function-local examples, not a complete case reconstruction

There is no end-to-end test that builds a complete three-attempt evidence bundle, runs every required gate in order, serializes it, reloads it, and independently reconstructs the disposition. The current unit tests mostly exercise isolated helper functions with hand-authored dictionaries.

**Required repair:** add a deterministic end-to-end synthetic bundle and round-trip/reconstruction test after the source-owned evidence schema and decision boundaries are settled.

## Decision

**CI: PASS. Synthetic unit suite: PASS. Protocol-faithful end-to-end harness: NOT ESTABLISHED.**

Do not claim the prototype is ready for live use. Resolve the normative questions with the frozen corpus/source owner first; then implement evidence-backed records and end-to-end tests. No canonical corpus or production state was changed.
