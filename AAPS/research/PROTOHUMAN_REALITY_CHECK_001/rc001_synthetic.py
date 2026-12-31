"""Synthetic-only reference logic for Reality Check 001.

This module does not search for real cases, access participant data, establish
identity/independence, authorize a pilot, or mutate GENESIS production state.
It implements conservative, explicit checks over caller-supplied synthetic data.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

ATTEMPT_IDS = ("A1", "A2", "A3")
SOURCE_OUTCOMES = {
    "detection_failure",
    "reproducibility_failure",
    "indeterminacy",
}
APPROVAL_STATES = {
    "approval_found",
    "none_found_within_coverage",
    "coverage_incomplete",
}


def _result(status: str, reason: str, **details: Any) -> dict[str, Any]:
    return {"status": status, "reason": reason, **details}


def _is_sequence(value: Any) -> bool:
    return isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray))


def validate_attempt_slots(attempts: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Require exactly A1-A3, preserve outcomes, and reject silent replacement."""
    if not _is_sequence(attempts):
        return _result("FAIL", "attempt records must be a sequence")
    if len(attempts) != 3:
        return _result("FAIL", "cycle must contain exactly three attempt records")
    if any(not isinstance(item, Mapping) for item in attempts):
        return _result("FAIL", "each attempt record must be an object")
    ids = [item.get("attempt_id") for item in attempts]
    if any(not isinstance(item_id, str) or not item_id for item_id in ids):
        return _result("FAIL", "attempt_id values must be non-empty strings")
    if set(ids) != set(ATTEMPT_IDS) or len(set(ids)) != 3:
        return _result("FAIL", "attempt slots must be exactly A1, A2 and A3")
    for item in attempts:
        if (not isinstance(item.get("source_native_outcome"), str)
                or item.get("source_native_outcome") not in SOURCE_OUTCOMES):
            return _result(
                "INCONCLUSIVE",
                "source-native outcome is missing or outside the frozen taxonomy",
                attempt_id=item.get("attempt_id"),
            )
        if item.get("replacement_of") or item.get("replacement_count", 0):
            return _result(
                "FAIL",
                "an attempt was replaced; failed attempts must remain in their slot",
                attempt_id=item.get("attempt_id"),
            )
    return _result("PASS", "three immutable attempt slots and source-native outcomes present")


def assess_discovery_conditions(
    attempts: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Conservatively assess observable differences, not interface labels."""
    if not _is_sequence(attempts) or len(attempts) != 3:
        return _result("INCONCLUSIVE", "three attempts are required for comparison")
    if any(not isinstance(item, Mapping) for item in attempts):
        return _result("INCONCLUSIVE", "attempt records must be objects")
    required = ("domain", "access_channel", "selection_system")
    if any(any(not isinstance(item.get(key), str) or not item[key].strip()
               for key in required) for item in attempts):
        return _result("INCONCLUSIVE", "discovery-condition lineage must use non-empty strings")
    if any(item.get("lineage_known") is not True for item in attempts):
        return _result("INCONCLUSIVE", "upstream source/index lineage is missing or unknown")
    signatures = {
        tuple(item.get(key) for key in required)
        for item in attempts
    }
    # The canonical access_channel must describe the actual backend/channel,
    # not a cosmetic UI, account, prompt or agent label.
    if len(signatures) != 3:
        return _result(
            "FAIL",
            "each pair of attempts must differ on at least one frozen discovery dimension",
            distinct_signatures=len(signatures),
        )
    return _result(
        "PASS",
        "at least one frozen discovery dimension differs",
        distinct_signatures=len(signatures),
    )


def assess_cprime_authority(record: Mapping[str, Any]) -> dict[str, Any]:
    """C′ requires evidence predating discussion; closing authorship is insufficient."""
    if not isinstance(record, Mapping):
        return _result("INCONCLUSIVE", "authority record must be an object")
    if record.get("closing_author") != record.get("person_id"):
        return _result("INCONCLUSIVE", "record does not identify the closing author")
    if not isinstance(record.get("authority_source"), str) or not record["authority_source"].strip():
        return _result("INCONCLUSIVE", "pre-discussion authority source is absent")
    if record.get("authority_precedes_discussion") is not True:
        return _result("INCONCLUSIVE", "authority is not evidenced before discussion")
    if (not isinstance(record.get("authority_scope"), str) or not record["authority_scope"].strip()
            or not isinstance(record.get("effective_date"), str) or not record["effective_date"].strip()):
        return _result("INCONCLUSIVE", "authority scope or effective date is missing")
    return _result("PASS", "pre-discussion authority evidence is present")


def evaluate_k2_plus(case: Mapping[str, Any]) -> dict[str, Any]:
    """Evaluate the frozen four-limb conjunction without broadening A/B."""
    if not isinstance(case, Mapping):
        return _result("INCONCLUSIVE", "case record must be an object")
    if case.get("t1_or_t2") is not True:
        return _result("FAIL", "limb 1 failed: neither T1 nor T2 is established")
    if case.get("objection_author_in_authority_set") is not False:
        return _result("FAIL", "limb 2 failed: objection author is not established outside A/B ∪ C′")
    if case.get("diverges_from_documented_A_or_B") is not True:
        return _result("FAIL", "limb 3 failed: no divergence from a documented A/B position")
    approval = case.get("approval_state")
    if not isinstance(approval, str) or approval not in APPROVAL_STATES:
        return _result("INCONCLUSIVE", "prior-approval state is missing or invalid")
    if approval == "approval_found":
        return _result("FAIL", "limb 4 failed: earlier approval was found")
    if approval == "coverage_incomplete":
        return _result("INCONCLUSIVE", "archive coverage is incomplete; absence is not confirmed")
    if not isinstance(case.get("archive_coverage_ref"), str) or not case["archive_coverage_ref"].strip():
        return _result("INCONCLUSIVE", "archive coverage reference is missing")
    if case.get("archive_coverage_complete") is not True:
        return _result("INCONCLUSIVE", "archive coverage completeness is not established")
    return _result("PASS", "all four frozen K2+ limbs are established")


def aggregate_attempts(attempts: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Apply only unambiguous homogeneous outcomes; mixed sets remain unresolved."""
    slots = validate_attempt_slots(attempts)
    if slots["status"] != "PASS":
        return _result("INCONCLUSIVE", "cycle cannot be aggregated", validation=slots)
    conditions = assess_discovery_conditions(attempts)
    if conditions["status"] != "PASS":
        return _result(
            "INCONCLUSIVE",
            "cycle cannot be aggregated because three distinct discovery conditions are not established",
            discovery_conditions=conditions,
        )
    outcomes = [item["source_native_outcome"] for item in attempts]
    if len(set(outcomes)) != 1:
        return _result(
            "INCONCLUSIVE",
            "mixed attempt outcomes: forecast unresolved; no review initiated",
            source_native_outcomes=outcomes,
        )
    outcome = outcomes[0]
    review_target = {
        "detection_failure": "selection_criterion",
        "indeterminacy": "access_channel_observability",
        "reproducibility_failure": "protocol_construction_or_discovery_conditions",
    }[outcome]
    return _result(
        "REVIEW_INDICATED",
        "three homogeneous source-native outcomes map to the frozen review target",
        source_native_outcomes=outcomes,
        review_target=review_target,
    )


def assess_observer_b(preselection_actions: Sequence[str]) -> dict[str, Any]:
    """Enforce the known corpus §8.2 prohibition before A freezes selection."""
    if not _is_sequence(preselection_actions) or any(not isinstance(x, str) for x in preselection_actions):
        return _result("INCONCLUSIVE", "preselection action record must be a sequence of strings")
    prohibited = {"search", "suggest_domain", "identify_candidate", "change_criterion", "interpret_result"}
    violations = sorted(prohibited.intersection(preselection_actions))
    if violations:
        return _result("FAIL", "Observer B performed a prohibited pre-A action", violations=violations)
    return _result(
        "PRELIMINARY_WITH_KNOWN_EXPOSURE",
        "absence of listed actions does not establish independence or complete isnad",
    )


def assess_screening_material(material: Mapping[str, Any]) -> dict[str, Any]:
    """Flag embedded substantive content; do not invent a redaction policy."""
    if not isinstance(material, Mapping):
        return _result("INCONCLUSIVE", "screening material must be an object")
    if not isinstance(material.get("contains_substantive_arguments"), bool):
        return _result("INCONCLUSIVE", "substantive-content declaration must be boolean")
    allowed_kind = isinstance(material.get("kind"), str) and material.get("kind") in {
        "question", "closing_statement", "participant_positions", "closure_review_exists"
    }
    if not allowed_kind:
        return _result("FAIL", "material type is outside the frozen screening allowlist")
    if material.get("contains_substantive_arguments"):
        return _result(
            "INCONCLUSIVE",
            "permitted artifact contains substantive arguments; source-owner disposition required",
        )
    return _result("PASS", "screening material is within the declared allowlist")


def assess_archive_coverage(coverage: Mapping[str, Any]) -> dict[str, Any]:
    """Distinguish no approval within declared coverage from incomplete coverage."""
    if not isinstance(coverage, Mapping):
        return _result("INCONCLUSIVE", "archive coverage record must be an object")
    if (not isinstance(coverage.get("coverage_ref"), str) or not coverage["coverage_ref"].strip()
            or not _is_sequence(coverage.get("sources")) or not coverage["sources"]
            or any(not isinstance(x, str) or not x.strip() for x in coverage["sources"])):
        return _result("INCONCLUSIVE", "archive coverage boundary is not documented")
    if coverage.get("approval_found") is True:
        return _result("FAIL", "an earlier approval is present in the inspected archive")
    if coverage.get("approval_found") is not False:
        return _result("INCONCLUSIVE", "approval absence is not explicitly established")
    if coverage.get("complete") is not True:
        return _result("INCONCLUSIVE", "coverage gaps prevent confirmation of absence")
    return _result("PASS", "no earlier approval found within the explicitly declared coverage")


def assess_mandatory_checks(checks: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(checks, Mapping):
        return _result("INCONCLUSIVE", "mandatory checks record must be an object")
    required = ("influential_position", "second_order_closure_challenge", "negative_trace")
    allowed = {"present", "absent", "unavailable"}
    missing = [key for key in required if not isinstance(checks.get(key), str) or checks.get(key) not in allowed]
    if missing:
        return _result("INCONCLUSIVE", "mandatory anti-false-positive checks are incomplete", missing=missing)
    unavailable = [key for key in required if checks[key] == "unavailable"]
    if unavailable:
        return _result("INCONCLUSIVE", "one or more mandatory checks are unavailable", unavailable=unavailable)
    return _result("PASS", "all three mandatory checks have explicit outcomes")
