"""Observer-B reconstruction contract for a screened K2+ unit.

Preserves many-to-many links and distinguishes T1/T2 from T3.
Validates declared evidence structure; it does not certify historical truth.
"""
from __future__ import annotations
from copy import deepcopy
from typing import Any, Mapping


class ReconstructionError(ValueError):
    """Raised when a reconstruction packet violates frozen K2+ rules."""


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ReconstructionError(f"{field} must be a non-empty string")
    return value.strip()


def _list(value: Any, field: str) -> list:
    if not isinstance(value, list):
        raise ReconstructionError(f"{field} must be a list")
    return value


def _records(value: Any, field: str, required: tuple[str, ...]) -> dict[str, dict]:
    records = _list(value, field)
    if not records:
        raise ReconstructionError(f"{field} must not be empty")
    result = {}
    for i, record in enumerate(records):
        if not isinstance(record, Mapping):
            raise ReconstructionError(f"{field}[{i}] must be an object")
        item = dict(record)
        identifier = _text(item.get("id"), f"{field}[{i}].id")
        if identifier in result:
            raise ReconstructionError(f"{field} ids must be unique")
        for key in required:
            _text(item.get(key), f"{field}[{i}].{key}")
        result[identifier] = item
    return result


def validate_k2_reconstruction(intake: Mapping[str, Any], reconstruction: Mapping[str, Any], *, observer_b_id: str) -> dict[str, Any]:
    """Validate B's reconstruction after a PASS handoff; never select a case."""
    if not isinstance(intake, Mapping) or intake.get("intake_status") != "SCREENED-PASS":
        raise ReconstructionError("only a SCREENED-PASS intake may enter reconstruction")
    observer_b_id = _text(observer_b_id, "observer_b_id")
    if intake.get("observer_b_id") is not None and observer_b_id != intake["observer_b_id"]:
        raise ReconstructionError("reconstruction observer must match preregistered Observer B")
    if not isinstance(reconstruction, Mapping):
        raise ReconstructionError("reconstruction must be an object")
    if reconstruction.get("schema") != "protohuman.k2-reconstruction" or reconstruction.get("schema_version") != "0.1.0":
        raise ReconstructionError("unsupported K2+ reconstruction schema/version")
    if reconstruction.get("unit_ref") != intake.get("unit_ref"):
        raise ReconstructionError("reconstruction unit_ref must match the A-fixed intake unit")
    if reconstruction.get("analyst_id") != observer_b_id:
        raise ReconstructionError("analyst_id must be the preregistered Observer B")
    for field in ("full_material_refs", "archive_refs", "observer_b_prior_exposure"):
        _list(reconstruction.get(field), field)
    if not reconstruction["full_material_refs"]:
        raise ReconstructionError("full_material_refs must include the complete discussion material")
    if not reconstruction["archive_refs"]:
        raise ReconstructionError("archive_refs must identify the closure/review archive or its unavailability")
    if reconstruction.get("screening_snapshot_sha256") != intake.get("screening_snapshot_sha256"):
        raise ReconstructionError("screening snapshot digest must carry through unchanged")

    actors = _records(reconstruction.get("actors"), "actors", ("role", "authority_category"))
    for actor_id, actor in actors.items():
        if actor["authority_category"] not in {"A", "B", "C′", "NONE", "UNDETERMINED"}:
            raise ReconstructionError(f"actor {actor_id} has invalid authority_category")
    objections = _records(reconstruction.get("objections"), "objections", ("content", "author_id", "disposition"))
    decisions = _records(reconstruction.get("decisions"), "decisions", ("decision", "decision_maker_id", "position_before"))
    for actor_id in ({x["author_id"] for x in objections.values()} | {x["decision_maker_id"] for x in decisions.values()}):
        if actor_id not in actors:
            raise ReconstructionError(f"actor reference {actor_id!r} is unresolved")

    links = _list(reconstruction.get("links"), "links")
    if not links:
        raise ReconstructionError("links must preserve the many-to-many objection/decision relation")
    seen = set()
    for i, link in enumerate(links):
        if not isinstance(link, Mapping):
            raise ReconstructionError(f"links[{i}] must be an object")
        oid = _text(link.get("objection_id"), f"links[{i}].objection_id")
        did = _text(link.get("decision_id"), f"links[{i}].decision_id")
        if oid not in objections or did not in decisions:
            raise ReconstructionError(f"links[{i}] references an unknown objection or decision")
        if (oid, did) in seen:
            raise ReconstructionError("duplicate objection/decision link")
        seen.add((oid, did))
        _text(link.get("relationship"), f"links[{i}].relationship")
        refs = _list(link.get("evidence_refs"), f"links[{i}].evidence_refs")
        if not refs or any(not isinstance(x, str) or not x.strip() for x in refs):
            raise ReconstructionError(f"links[{i}].evidence_refs must contain source locators")

    assessments = _records(reconstruction.get("influence_assessments"), "influence_assessments",
                           ("objection_id", "level", "prior_approval", "outcome_diverges", "rationale"))
    positive = []
    for aid, item in assessments.items():
        if item["objection_id"] not in objections:
            raise ReconstructionError(f"influence assessment {aid} references unknown objection")
        if item["level"] not in {"T1", "T2", "T3", "NONE", "UNDETERMINED"}:
            raise ReconstructionError(f"influence assessment {aid} has invalid level")
        if item["prior_approval"] not in {"YES", "NO", "UNKNOWN"}:
            raise ReconstructionError(f"influence assessment {aid} has invalid prior_approval")
        if item["outcome_diverges"] not in {"YES", "NO", "UNKNOWN"}:
            raise ReconstructionError(f"influence assessment {aid} has invalid outcome_diverges")
        refs = _list(item.get("evidence_refs"), f"influence_assessments.{aid}.evidence_refs")
        if item["level"] in {"T1", "T2"} and (not refs or any(not isinstance(x, str) or not x.strip() for x in refs)):
            raise ReconstructionError("T1/T2 requires explicit evidence references")
        objector_category = actors[objections[item["objection_id"]]["author_id"]]["authority_category"]
        if (item["level"] in {"T1", "T2"} and item["prior_approval"] == "NO"
                and item["outcome_diverges"] == "YES"
                and objector_category == "NONE"):
            positive.append(aid)

    checks = reconstruction.get("checks")
    if not isinstance(checks, Mapping):
        raise ReconstructionError("checks must be an explicit object")
    for key in ("influential_position", "second_order_review", "negative_trace"):
        check = checks.get(key)
        if not isinstance(check, Mapping) or check.get("status") not in {"PRESENT", "ABSENT", "UNAVAILABLE", "INDETERMINATE"}:
            raise ReconstructionError(f"checks.{key} must have an explicit valid status")
        _text(check.get("evidence_ref"), f"checks.{key}.evidence_ref")
        _text(check.get("rationale"), f"checks.{key}.rationale")

    causal = reconstruction.get("causal_attribution")
    if causal not in {"ESTABLISHED", "NOT_ESTABLISHED", "UNDETERMINED"}:
        raise ReconstructionError("causal_attribution must remain a separate explicit field")
    if causal == "ESTABLISHED" and not reconstruction.get("causal_evidence_refs"):
        raise ReconstructionError("ESTABLISHED causal attribution requires separate evidence references")

    checks_complete = all(checks[key]["status"] == "PRESENT" for key in ("influential_position", "second_order_review", "negative_trace"))
    if positive and checks_complete:
        status = "POSITIVE_WITNESS"
    elif positive and not checks_complete:
        status = "INDETERMINATE"
    elif any(x["level"] == "T3" for x in assessments.values()):
        status = "INFLUENCE_NOT_ESTABLISHED"
    elif any(x["level"] == "UNDETERMINED" or x["prior_approval"] == "UNKNOWN" or x["outcome_diverges"] == "UNKNOWN" for x in assessments.values()):
        status = "INDETERMINATE"
    else:
        status = "NO_T1_T2_WITNESS_IN_THIS_UNIT"

    result = deepcopy(dict(reconstruction))
    result["k2_assessment"] = status
    result["positive_witness_assessment_ids"] = positive
    result["causal_attribution_required_for_k2"] = False
    result["authority"] = {
        "observer_b_did_not_select_or_replace_unit": True,
        "many_to_many_links_preserved": True,
        "T3_never_counts_as_positive": True,
        "causal_attribution_separate_from_influence": True,
        "no_claim_beyond_this_unit": True,
        "no_empirical_truth_certified_by_schema_validation": True,
    }
    return result
