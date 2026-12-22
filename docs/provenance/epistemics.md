# Provenance — Epistemics and semantic reasoning

- Capability: CAP-EPISTEMIC-001
- Target implementation: initial evidence record primitives in `genesis_contracts_v01.py`.
- Source candidates: `lex-naturae`, `disciplina-myshleniya`, `lex-domus`, `factum`.
- Observed behavior: evidence records bind a claim to subject hash, method, verifier, time and raw evidence references; explicit status distinctions are preserved.
- Tests: `test_genesis_contracts_v01.py`.
- Status: PARTIAL. A full claim/contradiction engine and a validated semantic-core mechanism are not integrated.
- Next: inspect exact source contracts and counterexamples; do not treat “meaning = truth” as a self-validating axiom.
