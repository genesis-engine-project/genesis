"""Executable registry of the twelve canonical GENESIS architectural laws.

The twelve principles agreed for GENESIS (see AUDIT.md) become machine-checkable
law records here. A principle is a declarative record, never an executable
callback: it names the law, states its adoption status honestly and binds it to
concrete enforcement evidence that already exists in this repository.

Rules enforced by this module:
  - principle ids are exactly P-01..P-12, one record per law, names immutable;
  - status is one of enforced / partial / declared_only / unknown and must be
    honest: UNKNOWN is never auto-promoted to enforced (law P-07);
  - status "enforced" requires at least one runtime/test/ci evidence entry;
  - runtime/test/ci evidence must point at a real file in the repository, so a
    law cannot claim enforcement from a mechanism that disappeared;
  - the registry is append-only and hash-chained: revisions keep history.

This module adds no engine and duplicates nothing: every law binds to existing
GENESIS mechanisms (semantic core, planner, witness, ledgers, recovery,
admission/evolution gates).
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Mapping
import hashlib
import json
import re

SCHEMA = "genesis.principles"
SCHEMA_VERSION = "1.0.0"
GENESIS = "0" * 64
PRINCIPLE_IDS = tuple(f"P-{i:02d}" for i in range(1, 13))
STATUSES = ("enforced", "partial", "declared_only", "unknown")
ENFORCEMENT_KINDS = ("runtime", "test", "process", "ci")
_EXECUTING_KINDS = ("runtime", "test", "ci")


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def _is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


CANONICAL_PRINCIPLES: tuple[dict, ...] = (
    {"principle_id": "P-01", "name": "Intent Preservation",
     "law": "The original intent survives every transformation; a stage may never silently rewrite what the system was asked to achieve.",
     "status": "enforced",
     "enforcement": [{"kind": "runtime", "evidence": "semantic_core_v01.py"},
                     {"kind": "runtime", "evidence": "intent_runtime_v08.py"},
                     {"kind": "test", "evidence": "test_semantic_core_v01.py"},
                     {"kind": "test", "evidence": "test_intent_runtime_v08.py"}]},
    {"principle_id": "P-02", "name": "Result-First Execution",
     "law": "Success is measured by the proven fitness of the produced result, not by the volume of work performed.",
     "status": "enforced",
     "enforcement": [{"kind": "runtime", "evidence": "genesis_pipeline_v07.py"},
                     {"kind": "test", "evidence": "test_final_artifact_gate_v07.py"},
                     {"kind": "test", "evidence": "test_genesis_pipeline_v07.py"}]},
    {"principle_id": "P-03", "name": "Causal Integrity",
     "law": "Every state change has a declared cause inside the plan; the causal chain from intent to artifact stays reconstructable.",
     "status": "enforced",
     "enforcement": [{"kind": "runtime", "evidence": "planner_v06.py"},
                     {"kind": "runtime", "evidence": "event_witness_v01.py"},
                     {"kind": "test", "evidence": "test_planner_v06.py"},
                     {"kind": "test", "evidence": "test_event_witness_v01.py"}]},
    {"principle_id": "P-04", "name": "Plural Development",
     "law": "Branching, rollback and alternatives are first-class; conflicting variants coexist until evidence selects one.",
     "status": "enforced",
     "enforcement": [{"kind": "runtime", "evidence": "creative_discovery_v10.py"},
                     {"kind": "runtime", "evidence": "planner_v06.py plan_alternatives"},
                     {"kind": "test", "evidence": "test_creative_discovery_v10.py"},
                     {"kind": "test", "evidence": "test_planner_alternatives_v06.py"},
                     {"kind": "process", "evidence": "AUDIT.md section 10 append-only change register"}]},
    {"principle_id": "P-05", "name": "Independent Challenge",
     "law": "Claims are challenged by an instrument independent of their author; the verifier cannot reuse the author's trust.",
     "status": "enforced",
     "enforcement": [{"kind": "runtime", "evidence": "independent_witness_v01.py"},
                     {"kind": "runtime", "evidence": "event_witness_v01.py"},
                     {"kind": "test", "evidence": "test_independent_witness_v01.py"},
                     {"kind": "test", "evidence": "test_event_witness_v01.py"}]},
    {"principle_id": "P-06", "name": "Evidence Integrity",
     "law": "Every assertion is bound to code version, inputs, execution result and verifiable evidence; evidence is append-only and digest-anchored.",
     "status": "enforced",
     "enforcement": [{"kind": "runtime", "evidence": "execution_claim_ledger_v01.py"},
                     {"kind": "runtime", "evidence": "integrity_criteria_registry_v01.py"},
                     {"kind": "test", "evidence": "test_execution_claim_ledger_v01.py"},
                     {"kind": "test", "evidence": "test_integrity_criteria_registry_v01.py"}]},
    {"principle_id": "P-07", "name": "Honest Uncertainty",
     "law": "An unresolved question is recorded as UNKNOWN; converting UNKNOWN into PASS without new evidence is forbidden.",
     "status": "enforced",
     "enforcement": [{"kind": "runtime", "evidence": "integrity_criteria_registry_v01.py"},
                     {"kind": "test", "evidence": "test_integrity_criteria_registry_v01.py"},
                     {"kind": "test", "evidence": "test_principles_registry_v01.py"},
                     {"kind": "process", "evidence": "KNOWN_ISSUES.md"}]},
    {"principle_id": "P-08", "name": "Recoverable Execution",
     "law": "Any interrupted work resumes without lost results or duplicated side effects; crashes are classified and fenced.",
     "status": "enforced",
     "enforcement": [{"kind": "runtime", "evidence": "genesis_recovery_v01.py"},
                     {"kind": "runtime", "evidence": "state_reconstruction_v01.py"},
                     {"kind": "test", "evidence": "test_genesis_recovery_v01.py"},
                     {"kind": "test", "evidence": "test_state_reconstruction_v01.py"}]},
    {"principle_id": "P-09", "name": "Creative Freedom",
     "law": "The system explores dramatic, directorial and compositional alternatives freely, inside declared invariants.",
     "status": "enforced",
     "enforcement": [{"kind": "runtime", "evidence": "creative_discovery_v10.py"},
                     {"kind": "runtime", "evidence": "operator_space_v06.py"},
                     {"kind": "test", "evidence": "test_creative_discovery_v10.py"}]},
    {"principle_id": "P-10", "name": "Verified Learning",
     "law": "Only confirmed experience becomes system knowledge; lessons enter registries with evidence, never as anecdotes.",
     "status": "enforced",
     "enforcement": [{"kind": "runtime", "evidence": "worker_evolution_v01.py"},
                     {"kind": "runtime", "evidence": "validate_source_capability_evidence.py"},
                     {"kind": "test", "evidence": "test_worker_evolution_v01.py"}]},
    {"principle_id": "P-11", "name": "Safe Evolution",
     "law": "New capabilities pass isolated experiments, regression checks and risk assessment before admission into the main system.",
     "status": "enforced",
     "enforcement": [{"kind": "runtime", "evidence": "worker_admission_v01.py"},
                     {"kind": "runtime", "evidence": "capability_acceptance_v01.py"},
                     {"kind": "test", "evidence": "test_worker_admission_v01.py"},
                     {"kind": "test", "evidence": "test_capability_acceptance_v01.py"},
                     {"kind": "ci", "evidence": ".github/workflows/genesis-v05-watch.yml runs test_capability_acceptance_v01"},
                     {"kind": "process", "evidence": "AUDIT.md section 12 branch-protection requirements"}]},
    {"principle_id": "P-12", "name": "Repository as Memory",
     "law": "Decisions, provenance and state live in the repository itself; knowledge survives sessions because records are append-only.",
     "status": "partial",
     "enforcement": [{"kind": "runtime", "evidence": "execution_supervisor_v01.py"},
                     {"kind": "runtime", "evidence": "source_event_import_v01.py"},
                     {"kind": "test", "evidence": "test_execution_supervisor_v01.py"},
                     {"kind": "process", "evidence": "AUDIT.md"}]},
)


def validate_principles(document: Mapping[str, Any]) -> dict:
    """Validate a principles document against the canonical law contract."""
    if not isinstance(document, Mapping):
        raise ValueError("principles document must be an object")
    if document.get("schema") != SCHEMA or document.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported principles schema/version")
    for field in ("principles_id", "version"):
        if not _is_nonempty_str(document.get(field)):
            raise ValueError(f"{field} must be a non-empty string")
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)",
                        document["version"]):
        raise ValueError("version must be semantic MAJOR.MINOR.PATCH")
    laws = document.get("laws")
    if not isinstance(laws, list) or len(laws) != 12:
        raise ValueError("laws must list exactly 12 principles")
    seen_ids: set[str] = set()
    seen_names: set[str] = set()
    normalized: list[dict] = []
    for i, law in enumerate(laws):
        if not isinstance(law, Mapping):
            raise ValueError(f"laws[{i}] must be an object")
        pid = law.get("principle_id")
        if pid not in PRINCIPLE_IDS:
            raise ValueError(f"laws[{i}] principle_id must be one of P-01..P-12, got {pid!r}")
        if pid in seen_ids:
            raise ValueError(f"duplicate principle_id: {pid}")
        seen_ids.add(pid)
        name = law.get("name")
        if not _is_nonempty_str(name):
            raise ValueError(f"{pid} name must be a non-empty string")
        if name in seen_names:
            raise ValueError(f"duplicate principle name: {name}")
        seen_names.add(name)
        if not _is_nonempty_str(law.get("law")):
            raise ValueError(f"{pid} law text must be a non-empty string")
        status = law.get("status")
        if status not in STATUSES:
            raise ValueError(f"{pid} status must be one of {STATUSES}, got {status!r}")
        enforcement = law.get("enforcement")
        if not isinstance(enforcement, list) or not enforcement:
            raise ValueError(f"{pid} must carry at least one enforcement record")
        kinds: set[str] = set()
        for j, item in enumerate(enforcement):
            if not isinstance(item, Mapping):
                raise ValueError(f"{pid} enforcement[{j}] must be an object")
            kind, evidence = item.get("kind"), item.get("evidence")
            if kind not in ENFORCEMENT_KINDS:
                raise ValueError(f"{pid} enforcement[{j}] kind must be one of {ENFORCEMENT_KINDS}")
            if not _is_nonempty_str(evidence):
                raise ValueError(f"{pid} enforcement[{j}] evidence must be a non-empty string")
            kinds.add(kind)
        if status == "enforced" and not (kinds & set(_EXECUTING_KINDS)):
            raise ValueError(
                f"{pid} claims enforced but carries no runtime/test/ci evidence; "
                "UNKNOWN may not be promoted into PASS (law P-07)")
        normalized.append({"principle_id": pid, "name": name,
                           "law": law["law"], "status": status,
                           "enforcement": [{"kind": i2["kind"], "evidence": i2["evidence"]}
                                           for i2 in enforcement]})
    missing = [pid for pid in PRINCIPLE_IDS if pid not in seen_ids]
    if missing:
        raise ValueError(f"missing canonical principles: {missing}")
    return {"schema": SCHEMA, "schema_version": SCHEMA_VERSION,
            "principles_id": document["principles_id"], "version": document["version"],
            "laws": normalized}


def verify_enforcement_paths(document: Mapping[str, Any], root: str | Path) -> dict:
    """Fail-closed check that runtime/test/ci evidence points at real files.

    kind=process evidence is documentary (a register, a policy document) and is
    only checked for presence. kind=runtime/test/ci evidence must be an existing
    file path relative to root, otherwise the law's claimed status is invalid.
    """
    root = Path(root)
    broken: list[dict] = []
    for law in document.get("laws", []):
        for item in law.get("enforcement", []):
            kind, evidence = item["kind"], item["evidence"]
            if kind == "process":
                continue
            candidate = root / evidence.split(" ")[0]
            if not candidate.is_file():
                broken.append({"principle_id": law["principle_id"],
                               "kind": kind, "evidence": evidence})
    return {"status": "FAIL" if broken else "OK", "broken": broken}


def canonical_document(version: str = "1.2.0") -> dict:
    """Return the canonical twelve-law document for registry append.

    History: 1.0.0 = initial twelve laws (P-04 partial); 1.1.0 = P-04 promoted
    to enforced after DAGPlanner.plan_alternatives landed with regression tests
    (AUDIT.md section 17.7 carries the evidence chain); 1.2.0 = P-11 promoted
    to enforced after capability_acceptance_v01 pre-gate merged (PR #48) with
    eight negative/positive regressions and CI wiring in genesis-v05-watch
    (AUDIT.md section 22 carries the evidence chain).
    """
    return {"schema": SCHEMA, "schema_version": SCHEMA_VERSION,
            "principles_id": "GENESIS-CANONICAL-LAWS", "version": version,
            "laws": [deepcopy(dict(p)) for p in CANONICAL_PRINCIPLES]}


class PrinciplesRegistry:
    """Append-only hash-chained registry; persisted ledger is verified on load."""

    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path is not None else None
        self._entries: list[dict] = []
        if self.path is not None and self.path.exists():
            self._load()

    @property
    def entries(self) -> tuple[dict, ...]:
        return tuple(deepcopy(self._entries))

    def append(self, document: Mapping[str, Any]) -> dict:
        principles = validate_principles(document)
        same_id = [e for e in self._entries if e["principles_id"] == principles["principles_id"]]
        if same_id:
            previous = same_id[-1]
            if principles["version"] == previous["version"]:
                if principles != previous["principles"]:
                    raise ValueError("principles revision is immutable; increment version")
                raise ValueError("principles revision already registered")
            old = tuple(int(x) for x in previous["version"].split("."))
            new = tuple(int(x) for x in principles["version"].split("."))
            if new <= old:
                raise ValueError("principles version must increase monotonically")
        sequence = len(self._entries)
        previous_hash = self._entries[-1]["entry_hash"] if self._entries else GENESIS
        body = {
            "sequence": sequence, "previous_entry_hash": previous_hash,
            "principles_id": principles["principles_id"], "version": principles["version"],
            "principles_sha256": digest(principles), "principles": principles,
        }
        entry = {**body, "entry_hash": digest(body)}
        self._entries.append(entry)
        try:
            self._persist()
        except Exception:
            self._entries.pop()
            raise
        return deepcopy(entry)

    def verify(self) -> dict:
        previous = GENESIS
        for index, entry in enumerate(self._entries):
            if not isinstance(entry, Mapping):
                return {"status": "FAIL", "index": index, "reason": "ledger_entry_invalid"}
            body = {k: v for k, v in entry.items() if k != "entry_hash"}
            if (entry.get("sequence") != index
                    or entry.get("previous_entry_hash") != previous):
                return {"status": "FAIL", "index": index, "reason": "ledger_chain_discontinuity"}
            if digest(body) != entry.get("entry_hash"):
                return {"status": "FAIL", "index": index, "reason": "entry_hash_mismatch"}
            principles = entry.get("principles")
            if not isinstance(principles, Mapping):
                return {"status": "FAIL", "index": index, "reason": "principles_schema_invalid"}
            if digest(principles) != entry.get("principles_sha256"):
                return {"status": "FAIL", "index": index, "reason": "principles_digest_mismatch"}
            try:
                validate_principles(principles)
            except ValueError as exc:
                return {"status": "FAIL", "index": index, "reason": str(exc)}
            previous = entry["entry_hash"]
        return {"status": "OK", "entries": len(self._entries),
                "head_sha256": previous}

    def _persist(self) -> None:
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_bytes(canonical(self._entries) + b"\n")
        tmp.replace(self.path)

    def _load(self) -> None:
        raw = self.path.read_bytes().decode("utf-8")
        entries = json.loads(raw)
        if not isinstance(entries, list):
            raise ValueError("principles ledger must be a JSON array")
        self._entries = entries
        result = self.verify()
        if result["status"] != "OK":
            raise ValueError(f"principles ledger failed verification: {result}")


def build_canonical_registry(path: str | Path | None = None) -> PrinciplesRegistry:
    """Registry preloaded with the canonical twelve GENESIS laws."""
    registry = PrinciplesRegistry(path)
    registry.append(canonical_document())
    return registry
