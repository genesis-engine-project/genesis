# GENESIS Acceptance Gates v0.1

A capability or mechanism is accepted only against an immutable candidate revision and exact evidence.

| Gate | Required result | Minimum evidence |
|---|---|---|
| A — Source identity | PASS or explicit UNKNOWN | repository, immutable commit, paths, source digests |
| B — Contract | PASS | versioned inputs, outputs, errors, authority and state transitions |
| C — Isolation/security | PASS or scoped BLOCKED | sandbox profile, denied operations, resource/network limits, adversarial tests |
| D — Functional | PASS | deterministic tests plus meaningful integration test |
| E — Failure/recovery | PASS | fault injection, restart/restore and retry-safety tests |
| F — Provenance | PASS | source-to-adapted-to-integrated lineage and dependency record |
| G — Independent challenge | PASS | verifier independence, exact-subject digest, raw evidence, counterexamples |
| H — Integration | PASS | demonstrated use in governed Intent → Result path |
| I — Release | PASS | separate release authority, manifest, final artifact verification |

## Decision algebra
- `ACCEPTED`: every mandatory gate PASS and no unresolved blocking finding.
- `CONDITIONALLY_ACCEPTED`: explicitly bounded scope, expiry/review condition, no safety-critical uncertainty.
- `REJECTED`: a required property is disproven.
- `BLOCKED`: prerequisite unavailable.
- `UNKNOWN`: evidence insufficient or unverifiable.
- `IN_PROGRESS`: work exists but gates remain open.

A passing unit test does not imply integration. Integration does not imply independent acceptance. A SHA-256 digest proves byte equality only. CI evidence is valid only for the exact tested commit; re-check HEAD before accepting. A later source change invalidates subject-bound evidence.

## Global invariants
No source repository is modified by migration tooling. No destructive operation is part of bootstrap. No production release while the production hold is active. Constitution remains NOT RATIFIED until a separate authorized decision.
