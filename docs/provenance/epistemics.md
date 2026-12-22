# Provenance — Epistemics and semantic reasoning

- Capability: CAP-EPISTEMIC-001
- Target implementation: initial evidence record primitives in `genesis_contracts_v01.py`.
- Source candidates: `lex-naturae`, `disciplina-myshleniya`, `lex-domus`, `factum`.
- Observed behavior: evidence records bind a claim to subject hash, method, verifier, time and raw evidence references; explicit status distinctions are preserved.
- Tests: `test_genesis_contracts_v01.py`.
- Status: PARTIAL. A full claim/contradiction engine and a validated semantic-core mechanism are not integrated.
- Next: inspect exact source contracts and counterexamples; do not treat “meaning = truth” as a self-validating axiom.

## Fourth source comparison batch (2026-12-22)

- `polymath-multiagent/projects/USE/prototype/use/core.py` blob `2b8691cb1dcb66a77a080f770082e0bb1a2e1ba6` and integration `ca1b5bd3ea05b382fb2acc3b14cbe50fa7e64021` provide content-addressed evidence and a promotion gate, but `strict_evidence` defaults to false. The gate is not mandatory unless the caller enables strict mode.
- `lex-domus/verifikator.py` blob `1f24ab5ab353b185a2b2c306582405273eb36de8` uses SHA-256 over `data` only. Sequence, timestamp, type, note and source metadata are outside the hashed payload and can be altered without invalidating the data hash.
- `factum` observes repository health via GitHub API; it does not verify claims or evidence semantics and its witness link is 12 hex characters.
- Decision: USE is an evidence-pipeline candidate only after strict mode is mandatory; Lex-Domus requires full-record hashing; Factum is monitoring, not epistemic validation.
- Full pins: `docs/migration/SOURCE_CAPABILITY_EVIDENCE.json#SRC-ORCH-POLYMATH-MULTIAGENT-001`, `#SRC-EVIDENCE-LEX-DOMUS-001`, `#SRC-WITNESS-FACTUM-001`.
