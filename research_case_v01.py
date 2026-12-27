#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Research Case contract for GENESIS.

Structural validation and tamper-evident decision journaling only.
This module does not assess truth, scientific merit, or ethical correctness.
stdlib only.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
from typing import Any, Mapping

SCHEMA_VERSION = "0.1.0"
CASE_SCHEMA = "genesis.research-case"
PROTOCOL_SCHEMA = "genesis.research-protocol"
JOURNAL_SCHEMA = "genesis.research-decision-journal"


class ResearchStatus(str, Enum):
    SOURCE = "SOURCE"
    RECONSTRUCTION = "RECONSTRUCTION"
    HYPOTHESIS = "HYPOTHESIS"
    PROCESS_VERIFIED = "PROCESS-VERIFIED"
    EMPIRICALLY_TESTED = "EMPIRICALLY-TESTED"
    INDEPENDENTLY_REVIEWED = "INDEPENDENTLY-REVIEWED"
    OPEN = "OPEN/UNKNOWN"
    REFUTED_IN_SCOPE = "REFUTED-IN-SCOPE"


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256_value(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _strings(value: Any, field: str, *, minimum: int = 0) -> list[str]:
    if not isinstance(value, list) or len(value) < minimum:
        raise ValueError(f"{field} must be a list with at least {minimum} entries")
    if any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{field} entries must be non-empty strings")
    if len(set(value)) != len(value):
        raise ValueError(f"{field} entries must be unique")
    return list(value)


def _sha256(value: Any, field: str) -> str:
    raw = _text(value, field)
    if len(raw) != 64:
        raise ValueError(f"{field} must be a 64-character SHA-256 digest")
    try:
        int(raw, 16)
    except ValueError as exc:
        raise ValueError(f"{field} must be hexadecimal SHA-256") from exc
    return raw.lower()


def _timestamp(value: Any, field: str) -> str:
    raw = _text(value, field)
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def validate_protocol(record: Mapping[str, Any]) -> dict:
    if not isinstance(record, Mapping):
        raise ValueError("protocol must be an object")
    if record.get("schema") != PROTOCOL_SCHEMA or record.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported research protocol schema/version")
    for field in ("protocol_id", "version", "research_question", "scope", "unit_of_analysis"):
        _text(record.get(field), field)
    _timestamp(record.get("registered_at"), "registered_at")
    if record.get("frozen") is not True:
        raise ValueError("protocol must be frozen before case analysis")
    criteria = record.get("inclusion_criteria")
    exclusions = record.get("exclusion_criteria")
    if not isinstance(criteria, list) or not criteria or not isinstance(exclusions, list):
        raise ValueError("inclusion_criteria must be non-empty and exclusion_criteria must be a list")
    _strings(criteria, "inclusion_criteria", minimum=1)
    _strings(exclusions, "exclusion_criteria")
    detached = deepcopy(dict(record))
    detached["protocol_sha256"] = sha256_value({
        key: value for key, value in detached.items() if key != "protocol_sha256"
    })
    supplied = record.get("protocol_sha256")
    if supplied is not None and supplied != detached["protocol_sha256"]:
        raise ValueError("protocol_sha256 does not match frozen protocol")
    return detached


def validate_research_case(record: Mapping[str, Any], protocol: Mapping[str, Any]) -> dict:
    """Validate a case packet against a frozen protocol; no truth verdict is made."""
    frozen = validate_protocol(protocol)
    if not isinstance(record, Mapping):
        raise ValueError("research case must be an object")
    if record.get("schema") != CASE_SCHEMA or record.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported research case schema/version")
    for field in ("case_id", "scope", "conflict", "selection_rule", "selection_reason",
                  "selection_proposed_by", "screened_by", "cost_bearer"):
        _text(record.get(field), field)
    _timestamp(record.get("screened_at"), "screened_at")
    actors = record.get("actors")
    if not isinstance(actors, list) or not actors:
        raise ValueError("actors must be a non-empty list")
    actor_ids = []
    for index, actor in enumerate(actors):
        if not isinstance(actor, Mapping):
            raise ValueError(f"actors[{index}] must be an object")
        for field in ("actor_id", "role", "affected_subjects"):
            if field == "affected_subjects":
                _strings(actor.get(field), f"actors[{index}].{field}", minimum=1)
            else:
                _text(actor.get(field), f"actors[{index}].{field}")
        actor_ids.append(actor["actor_id"])
    if len(set(actor_ids)) != len(actor_ids):
        raise ValueError("actor_id values must be unique")
    reversibility = record.get("reversibility")
    if not isinstance(reversibility, Mapping):
        raise ValueError("reversibility must be an explicit object")
    for field in ("consequences", "assessment", "uncertainty"):
        _text(reversibility.get(field), f"reversibility.{field}")
    provenance = record.get("provenance")
    if not isinstance(provenance, Mapping):
        raise ValueError("provenance must be an explicit object")
    for field in ("theory_version", "protocol_version", "analyst_id", "created_at"):
        _text(provenance.get(field), f"provenance.{field}")
    if provenance["analyst_id"] != record.get("analyst_id"):
        raise ValueError("provenance analyst_id must match case analyst_id")
    if _timestamp(provenance["created_at"], "provenance.created_at") != _timestamp(record.get("created_at"), "created_at"):
        raise ValueError("provenance created_at must match case created_at")
    if record.get("protocol_id") != frozen["protocol_id"]:
        raise ValueError("case protocol_id does not match frozen protocol")
    if record.get("protocol_sha256") != frozen["protocol_sha256"]:
        raise ValueError("case is not bound to the exact frozen protocol")
    selection = record.get("selection")
    if selection not in {"INCLUDED", "EXCLUDED", "INDETERMINATE"}:
        raise ValueError("selection must be INCLUDED, EXCLUDED or INDETERMINATE")
    if selection == "INDETERMINATE" and not record.get("uncertainty_reason"):
        raise ValueError("INDETERMINATE selection requires uncertainty_reason")
    sources = record.get("source_refs")
    if not isinstance(sources, list) or not sources:
        raise ValueError("source_refs must be a non-empty list")
    source_ids = []
    for index, source in enumerate(sources):
        if not isinstance(source, Mapping):
            raise ValueError(f"source_refs[{index}] must be an object")
        for field in ("source_id", "uri", "retrieved_at", "sha256", "publisher"):
            _text(source.get(field), f"source_refs[{index}].{field}")
        digest = source["sha256"]
        if len(digest) != 64:
            raise ValueError(f"source_refs[{index}].sha256 must be SHA-256")
        try:
            int(digest, 16)
        except ValueError as exc:
            raise ValueError(f"source_refs[{index}].sha256 must be hexadecimal") from exc
        _timestamp(source["retrieved_at"], f"source_refs[{index}].retrieved_at")
        source_ids.append(source["source_id"])
    if len(set(source_ids)) != len(source_ids):
        raise ValueError("source_id values must be unique")
    hypotheses = record.get("hypotheses")
    if selection == "INCLUDED":
        if not isinstance(hypotheses, list) or len(hypotheses) < 2:
            raise ValueError("included case requires at least two competing hypotheses")
        hypothesis_ids = []
        for index, hypothesis in enumerate(hypotheses):
            if not isinstance(hypothesis, Mapping):
                raise ValueError(f"hypotheses[{index}] must be an object")
            for field in ("hypothesis_id", "statement", "proponent", "status"):
                _text(hypothesis.get(field), f"hypotheses[{index}].{field}")
            if hypothesis["status"] not in {s.value for s in ResearchStatus}:
                raise ValueError(f"hypotheses[{index}].status is not a recognized epistemic status")
            _strings(hypothesis.get("discriminators"), f"hypotheses[{index}].discriminators", minimum=1)
            hypothesis_ids.append(hypothesis["hypothesis_id"])
        if len(set(hypothesis_ids)) != len(hypothesis_ids):
            raise ValueError("hypothesis_id values must be unique")
        _strings(record.get("blind_spots"), "blind_spots", minimum=1)
        _strings(record.get("dissent"), "dissent", minimum=1)
        _strings(record.get("disconfirmers"), "disconfirmers", minimum=1)
    else:
        if hypotheses not in (None, []):
            raise ValueError("excluded/indeterminate cases must not contain substantive hypotheses")
    independence = record.get("source_independence")
    if not isinstance(independence, Mapping):
        raise ValueError("source_independence must be an explicit object")
    _text(independence.get("assessment"), "source_independence.assessment")
    _strings(independence.get("dependency_notes"), "source_independence.dependency_notes")
    if independence["assessment"] not in {"ASSESSED", "DEPENDENT", "UNKNOWN"}:
        raise ValueError("source independence assessment must be ASSESSED, DEPENDENT or UNKNOWN")
    _text(record.get("analyst_id"), "analyst_id")
    _timestamp(record.get("created_at"), "created_at")
    if record.get("reviewer_id") == record.get("analyst_id") and record.get("reviewer_id") is not None:
        raise ValueError("analyst cannot independently review their own case")
    if record.get("epistemic_status") not in {s.value for s in ResearchStatus}:
        raise ValueError("epistemic_status must be explicit and recognized")
    if record.get("epistemic_status") == ResearchStatus.EMPIRICALLY_TESTED.value:
        if record.get("selection") != "INCLUDED" or not record.get("data_refs") or not record.get("method_ref"):
            raise ValueError("EMPIRICALLY-TESTED requires included case, data_refs and method_ref")
        _strings(record.get("data_refs"), "data_refs", minimum=1)
        _text(record.get("method_ref"), "method_ref")
        if independence["assessment"] == "UNKNOWN":
            raise ValueError("EMPIRICALLY-TESTED requires source-independence assessment; UNKNOWN cannot be promoted")
    detached = deepcopy(dict(record))
    detached["case_sha256"] = sha256_value({
        key: value for key, value in detached.items() if key != "case_sha256"
    })
    supplied = record.get("case_sha256")
    if supplied is not None and supplied != detached["case_sha256"]:
        raise ValueError("case_sha256 does not match case content")
    return detached


def append_decision(journal: list[Mapping[str, Any]], *, decision_id: str,
                    actor_id: str, action: str, subject_sha256: str,
                    rationale: str, occurred_at: str) -> dict:
    """Append one hash-linked decision; caller must persist append-only snapshots."""
    if not isinstance(journal, list):
        raise ValueError("journal must be a list")
    verification = verify_decision_journal(journal)
    if verification["status"] != "PASS":
        raise ValueError(f"cannot append to invalid journal: {verification['reason']}")
    for index, item in enumerate(journal):
        if not isinstance(item, Mapping) or item.get("sequence") != index:
            raise ValueError("journal sequence is invalid")
        expected_previous = "0" * 64 if index == 0 else journal[index - 1].get("entry_sha256")
        if item.get("previous_sha256") != expected_previous:
            raise ValueError("journal previous hash mismatch")
        body = {key: value for key, value in item.items() if key != "entry_sha256"}
        if item.get("entry_sha256") != sha256_value(body):
            raise ValueError("journal entry hash mismatch")
    _text(decision_id, "decision_id")
    _text(actor_id, "actor_id")
    _text(action, "action")
    subject_sha256 = _sha256(subject_sha256, "subject_sha256")
    _text(rationale, "rationale")
    _timestamp(occurred_at, "occurred_at")
    if any(item.get("decision_id") == decision_id for item in journal):
        raise ValueError("decision_id already exists")
    body = {
        "schema": JOURNAL_SCHEMA, "schema_version": SCHEMA_VERSION,
        "sequence": len(journal), "decision_id": decision_id,
        "actor_id": actor_id, "action": action,
        "subject_sha256": subject_sha256.lower(), "rationale": rationale,
        "occurred_at": _timestamp(occurred_at, "occurred_at"),
        "previous_sha256": "0" * 64 if not journal else journal[-1]["entry_sha256"],
    }
    return {**body, "entry_sha256": sha256_value(body)}


def verify_decision_journal(journal: list[Mapping[str, Any]]) -> dict:
    try:
        if not isinstance(journal, list):
            raise ValueError("journal must be a list")
        previous = "0" * 64
        decision_ids = set()
        for index, item in enumerate(journal):
            if not isinstance(item, Mapping) or item.get("schema") != JOURNAL_SCHEMA:
                raise ValueError(f"entry {index} schema invalid")
            if item.get("schema_version") != SCHEMA_VERSION:
                raise ValueError(f"entry {index} schema version invalid")
            decision_id = _text(item.get("decision_id"), f"entry {index} decision_id")
            if decision_id in decision_ids:
                raise ValueError(f"entry {index} duplicates decision_id")
            decision_ids.add(decision_id)
            _text(item.get("actor_id"), f"entry {index} actor_id")
            _text(item.get("action"), f"entry {index} action")
            _sha256(item.get("subject_sha256"), f"entry {index} subject_sha256")
            _text(item.get("rationale"), f"entry {index} rationale")
            _timestamp(item.get("occurred_at"), f"entry {index} occurred_at")
            if item.get("sequence") != index or item.get("previous_sha256") != previous:
                raise ValueError(f"entry {index} chain position invalid")
            body = {key: value for key, value in item.items() if key != "entry_sha256"}
            digest = sha256_value(body)
            if item.get("entry_sha256") != digest:
                raise ValueError(f"entry {index} digest mismatch")
            previous = digest
        return {"status": "PASS", "entry_count": len(journal),
                "head_sha256": previous,
                "scope_note": "Internal tamper evidence only; external custody and actor identity are not authenticated."}
    except (TypeError, ValueError) as exc:
        return {"status": "FAIL", "entry_count": len(journal) if isinstance(journal, list) else 0,
                "reason": str(exc),
                "scope_note": "Internal tamper evidence only; external custody and actor identity are not authenticated."}

def main() -> int:
    """Validate frozen protocol/case JSON or verify a decision journal."""
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    protocol_parser = sub.add_parser("validate-protocol")
    protocol_parser.add_argument("protocol")
    case_parser = sub.add_parser("validate-case")
    case_parser.add_argument("--protocol", required=True)
    case_parser.add_argument("--case", required=True)
    journal_parser = sub.add_parser("verify-journal")
    journal_parser.add_argument("journal")
    args = parser.parse_args()

    try:
        if args.command == "validate-protocol":
            result = validate_protocol(json.loads(Path(args.protocol).read_text(encoding="utf-8")))
            output = {"status": "PASS", "protocol_id": result["protocol_id"],
                      "protocol_sha256": result["protocol_sha256"]}
        elif args.command == "validate-case":
            protocol = json.loads(Path(args.protocol).read_text(encoding="utf-8"))
            case = json.loads(Path(args.case).read_text(encoding="utf-8"))
            result = validate_research_case(case, protocol)
            output = {"status": "PASS", "case_id": result["case_id"],
                      "case_sha256": result["case_sha256"],
                      "protocol_sha256": result["protocol_sha256"]}
        else:
            journal = json.loads(Path(args.journal).read_text(encoding="utf-8"))
            output = verify_decision_journal(journal)
        print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))
        return 0 if output.get("status") == "PASS" else 1
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(json.dumps({"status": "FAIL", "reason": str(exc)},
                         ensure_ascii=False, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
