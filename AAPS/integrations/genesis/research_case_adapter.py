"""Read-only projection of validated GENESIS Research Cases into AAPS evidence.

This is an observation adapter, not an RI-011 runtime, scientific reviewer,
case selector, or source-of-truth. GENESIS retains the Research Case contract;
AAPS receives a provenance-preserving projection only.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Mapping

from research_case_v01 import validate_protocol, validate_research_case

SCHEMA = "aaps.genesis-research-observation"
SCHEMA_VERSION = "0.1.0"


class ResearchAdapterError(ValueError):
    """Raised when a research packet cannot be safely projected."""


def build_research_observation(
    protocol: Mapping[str, Any],
    case: Mapping[str, Any],
    *,
    source_ref: str,
) -> dict[str, Any]:
    """Validate and project one case without changing either input."""
    if not isinstance(source_ref, str) or not source_ref.strip():
        raise ResearchAdapterError("source_ref must be a non-empty immutable locator")

    try:
        frozen = validate_protocol(protocol)
        validated = validate_research_case(case, frozen)
    except (TypeError, ValueError) as exc:
        raise ResearchAdapterError(str(exc)) from exc

    # Keep epistemic distinctions verbatim; this adapter must never promote.
    projection = {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "mode": "read_only",
        "source": {
            "system": "GENESIS",
            "ref": source_ref,
            "protocol_id": frozen["protocol_id"],
            "protocol_sha256": frozen["protocol_sha256"],
            "case_id": validated["case_id"],
            "case_sha256": validated["case_sha256"],
        },
        "research_question": frozen["research_question"],
        "scope": validated["scope"],
        "unit_of_analysis": frozen["unit_of_analysis"],
        "selection": validated["selection"],
        "selection_reason": validated["selection_reason"],
        "selection_proposed_by": validated["selection_proposed_by"],
        "screened_by": validated["screened_by"],
        "screened_at": validated["screened_at"],
        "actors": deepcopy(validated["actors"]),
        "reversibility": deepcopy(validated["reversibility"]),
        "cost_bearer": validated["cost_bearer"],
        "provenance": deepcopy(validated["provenance"]),
        "source_refs": deepcopy(validated["source_refs"]),
        "hypotheses": deepcopy(validated.get("hypotheses", [])),
        "blind_spots": deepcopy(validated.get("blind_spots", [])),
        "dissent": deepcopy(validated.get("dissent", [])),
        "disconfirmers": deepcopy(validated.get("disconfirmers", [])),
        "source_independence": deepcopy(validated["source_independence"]),
        "epistemic_status": validated["epistemic_status"],
        "review": {
            "analyst_id": validated["analyst_id"],
            "reviewer_id": validated.get("reviewer_id"),
            "reviewer_distinct_from_analyst": (
                validated.get("reviewer_id") is not None
                and validated.get("reviewer_id") != validated["analyst_id"]
            ),
            "independence_status": "NOT_ESTABLISHED_BY_ID_DIFFERENCE",
        },
        "authority": {
            "genesis_owns_protocol_and_case_verdicts": True,
            "aaps_projection_only": True,
            "no_epistemic_status_promotion": True,
            "no_source_mutation": True,
            "no_case_selection_or_exclusion": True,
            "no_scientific_truth_verdict": True,
        },
    }
    return projection


def build_distributed_exercise_observation(
    protocol: Mapping[str, Any],
    case: Mapping[str, Any],
    exercise: Mapping[str, Any],
    *,
    source_ref: str,
) -> dict[str, Any]:
    """Bind a distributed exercise to one validated Research Case, then project read-only."""
    from protohuman_distributed_exercise_v01 import validate_exercise

    base = build_research_observation(protocol, case, source_ref=source_ref)
    # Check external bindings first, so replay against another case/protocol
    # is reported as a binding failure rather than a stale source digest.
    if exercise.get("protocol_sha256") != base["source"]["protocol_sha256"]:
        raise ResearchAdapterError("exercise protocol_sha256 does not match the frozen Research Protocol")
    if exercise.get("case_sha256") != base["source"]["case_sha256"]:
        raise ResearchAdapterError("exercise case_sha256 does not match the validated Research Case")
    try:
        validated_exercise = validate_exercise(exercise)
    except (TypeError, ValueError) as exc:
        raise ResearchAdapterError(str(exc)) from exc
    if validated_exercise["protocol_sha256"] != base["source"]["protocol_sha256"]:
        raise ResearchAdapterError("exercise protocol_sha256 does not match the frozen Research Protocol")
    if validated_exercise["case_sha256"] != base["source"]["case_sha256"]:
        raise ResearchAdapterError("exercise case_sha256 does not match the validated Research Case")

    # The exercise is attached as evidence, never as a replacement case or verdict.
    base["distributed_exercise"] = {
        "schema": validated_exercise["schema"],
        "schema_version": validated_exercise["schema_version"],
        "exercise_id": validated_exercise["exercise_id"],
        "exercise_sha256": validated_exercise["exercise_sha256"],
        "agents": deepcopy(validated_exercise["agents"]),
        "conflict": deepcopy(validated_exercise["conflict"]),
        "distinction": deepcopy(validated_exercise["distinction"]),
        "validation_result": deepcopy(validated_exercise["validation_result"]),
        "handoff": deepcopy(validated_exercise["handoff"]),
        "authority": "SUPPLEMENTAL_EVIDENCE_ONLY_NO_STATUS_PROMOTION",
    }
    return base
