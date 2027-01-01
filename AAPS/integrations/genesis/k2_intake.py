"""Fail-closed K2+ intake envelope.

This module accepts only an Observer-A-fixed unit after preregistration.
It never searches, suggests candidates, or performs substantive analysis.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import hashlib
from typing import Any, Mapping

from AAPS.integrations.genesis.k2_preregistration import (
    PreregistrationError, validate_k2_preregistration,
)


class IntakeError(ValueError):
    """Raised when a K2+ intake record violates the frozen sequence."""


def _timestamp(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise IntakeError(f"{field} must be a non-empty ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise IntakeError(f"{field} must be ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise IntakeError(f"{field} must include timezone")
    return parsed


def validate_k2_intake(
    registration: Mapping[str, Any],
    intake: Mapping[str, Any],
    *,
    protocol_text: str,
    screening_snapshot_text: str,
) -> dict[str, Any]:
    """Validate an A-selected unit and pre-analysis screen against frozen K2+."""
    try:
        frozen = validate_k2_preregistration(registration, protocol_text=protocol_text)
    except (TypeError, ValueError) as exc:
        raise IntakeError(f"preregistration invalid: {exc}") from exc
    if not isinstance(screening_snapshot_text, str):
        raise IntakeError("screening_snapshot_text must be the exact UTF-8 screening-only snapshot")
    if not isinstance(intake, Mapping):
        raise IntakeError("intake must be an object")
    if intake.get("schema") != "protohuman.k2-intake" or intake.get("schema_version") != "0.1.0":
        raise IntakeError("unsupported K2+ intake schema/version")
    for field in ("intake_id", "attempt_id", "unit_ref", "selected_by", "screened_by",
                  "screening_reason", "screening_snapshot_sha256"):
        value = intake.get(field)
        if not isinstance(value, str) or not value.strip():
            raise IntakeError(f"{field} must be a non-empty string")
    attempts = {item["attempt_id"] for item in frozen["attempts"]}
    if intake["attempt_id"] not in attempts:
        raise IntakeError("attempt_id is not part of the frozen three-attempt registration")
    if intake["selected_by"] != frozen["observer_a_id"]:
        raise IntakeError("only Observer A may fix the selected unit")
    if intake["screened_by"] != frozen["observer_a_id"]:
        raise IntakeError("screening record must identify Observer A before B analysis")
    selected_at = _timestamp(intake.get("selected_at"), "selected_at")
    frozen_at = _timestamp(frozen.get("frozen_at"), "frozen_at")
    if selected_at < frozen_at:
        raise IntakeError("Observer A cannot fix a unit before the preregistration is frozen")
    screened_at = _timestamp(intake.get("screened_at"), "screened_at")
    if screened_at < selected_at:
        raise IntakeError("screening cannot precede A's fixed selection")
    digest = intake["screening_snapshot_sha256"]
    if len(digest) != 64:
        raise IntakeError("screening_snapshot_sha256 must be 64 hexadecimal characters")
    try:
        int(digest, 16)
    except ValueError as exc:
        raise IntakeError("screening_snapshot_sha256 must be hexadecimal") from exc
    actual_snapshot_digest = hashlib.sha256(screening_snapshot_text.encode("utf-8")).hexdigest()
    if digest.lower() != actual_snapshot_digest:
        raise IntakeError("screening_snapshot_sha256 does not match exact screening snapshot bytes")
    outcome = intake.get("screening_outcome")
    if outcome not in {"PASS", "FAIL", "INDETERMINATE"}:
        raise IntakeError("screening_outcome must be PASS, FAIL or INDETERMINATE")
    if intake.get("analysis_started_at") is not None:
        analysis_at = _timestamp(intake["analysis_started_at"], "analysis_started_at")
        if analysis_at < screened_at:
            raise IntakeError("substantive analysis cannot begin before screening is frozen")
        if outcome != "PASS":
            raise IntakeError("FAIL/INDETERMINATE units must not enter substantive analysis")
    if outcome == "PASS":
        refs = intake.get("analysis_material_refs")
        if not isinstance(refs, list) or not refs or any(not isinstance(x, str) or not x.strip() for x in refs):
            raise IntakeError("PASS requires analysis_material_refs for post-screen handoff")
    else:
        if intake.get("analysis_started_at") is not None or intake.get("analysis_material_refs") not in (None, []):
            raise IntakeError("non-PASS screening outcomes must remain outside substantive analysis")
    result = deepcopy(dict(intake))
    result["protocol_sha256"] = frozen["protocol_sha256"]
    result["intake_status"] = "SCREENED-PASS" if outcome == "PASS" else (
        "SCREENED-FAIL" if outcome == "FAIL" else "SCREENED-INDETERMINATE"
    )
    # These are validations of submitted declarations and timestamp/order
    # constraints, not cryptographic proof of a human's identity or conduct.
    result["validated_constraints"] = {
        "selected_by_matches_registered_observer_a_id": True,
        "screened_by_matches_registered_observer_a_id": True,
        "observer_b_preselection_actions_declared_empty": frozen["observer_b_preselection_actions"] == [],
        "screening_snapshot_matches_exact_bytes": True,
        "screening_precedes_analysis": (
            intake.get("analysis_started_at") is None
            or _timestamp(intake["analysis_started_at"], "analysis_started_at") >= screened_at
        ),
        "non_pass_has_no_analysis_handoff": (
            outcome == "PASS"
            or (
                intake.get("analysis_started_at") is None
                and intake.get("analysis_material_refs") in (None, [])
            )
        ),
    }
    result["assurance_limitations"] = [
        "Submitted actor IDs are not authenticated identities.",
        "The intake cannot prove that Observer B performed no unrecorded preselection search.",
        "The intake cannot prove that Observer A did not replace or suppress candidates outside this record.",
        "A matching screening snapshot hash proves byte consistency, not truthful or complete capture.",
    ]
    return result
