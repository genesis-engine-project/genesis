"""Fail-closed pre-registration validator for the frozen Protohuman K2+ trial.

It validates the search boundary before any candidate is screened. It does not
search, select, replace, or analyse cases and does not claim an empirical result.
"""
from __future__ import annotations

from datetime import datetime
import hashlib
from typing import Any, Mapping


class PreregistrationError(ValueError):
    """Raised when a K2+ search registration is incomplete or contaminated."""


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise PreregistrationError(f"{field} must be a non-empty string")
    return value.strip()


def _date(value: Any, field: str) -> datetime:
    raw = _text(value, field)
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise PreregistrationError(f"{field} must be ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise PreregistrationError(f"{field} must include timezone")
    return parsed


def validate_k2_preregistration(
    record: Mapping[str, Any], *, protocol_text: str
) -> dict[str, Any]:
    """Validate registration against the exact frozen protocol bytes."""
    if not isinstance(protocol_text, str):
        raise PreregistrationError("protocol_text must be the exact UTF-8 protocol content")
    actual_digest = hashlib.sha256(protocol_text.encode("utf-8")).hexdigest()
    if not isinstance(record, Mapping):
        raise PreregistrationError("registration must be an object")
    declared_digest = record.get("protocol_sha256")
    if not isinstance(declared_digest, str) or declared_digest.lower() != actual_digest:
        raise PreregistrationError("protocol_sha256 does not match the supplied frozen protocol text")
    if record.get("protocol_ref") != "corpus/Проточеловек/Пакет документов испытательного цикла.md":
        raise PreregistrationError("protocol_ref must identify the frozen K2+ protocol in the corpus")
    if record.get("schema") != "protohuman.k2-preregistration" or record.get("schema_version") != "0.1.0":
        raise PreregistrationError("unsupported K2+ preregistration schema/version")
    for field in ("registration_id", "protocol_ref", "protocol_sha256",
                  "observer_a_id", "observer_b_id", "selection_criteria_ref",
                  "exhaustion_rule", "search_tooling_description"):
        _text(record.get(field), field)
    if record["observer_a_id"].strip() == record["observer_b_id"].strip():
        raise PreregistrationError("Observer A and Observer B must be distinct roles; self-observation is not independent")

    digest = record["protocol_sha256"]
    if len(digest) != 64:
        raise PreregistrationError("protocol_sha256 must be 64 hexadecimal characters")
    try:
        int(digest, 16)
    except ValueError as exc:
        raise PreregistrationError("protocol_sha256 must be hexadecimal") from exc
    if record.get("frozen") is not True:
        raise PreregistrationError("registration must be frozen before search")
    frozen_at = _date(record.get("frozen_at"), "frozen_at")
    if record.get("selection_criteria_ref") != "K2+ frozen protocol §4":
        raise PreregistrationError("selection criteria must point to frozen K2+ §4")
    if record.get("unit_of_analysis") != "one closed RfC discussion":
        raise PreregistrationError("unit_of_analysis must remain one closed RfC discussion")
    if record.get("screening_before_analysis") is not True:
        raise PreregistrationError("screening must be recorded before substantive analysis")

    start = _date(record.get("window_start"), "window_start")
    end = _date(record.get("window_end"), "window_end")
    if end <= start:
        raise PreregistrationError("search window end must be after start")

    boundaries = record.get("search_boundaries")
    if not isinstance(boundaries, Mapping):
        raise PreregistrationError("search_boundaries must be an object")
    for field in ("domains", "namespaces", "tools", "access_channels", "selection_methods"):
        values = boundaries.get(field)
        if not isinstance(values, list) or not values or any(not isinstance(x, str) or not x.strip() for x in values):
            raise PreregistrationError(f"search_boundaries.{field} must be a non-empty string list")

    prior = record.get("observer_b_prior_exposure")
    if not isinstance(prior, Mapping):
        raise PreregistrationError("observer_b_prior_exposure must be explicitly declared")
    for field in ("known_materials", "known_searches", "known_outcomes", "limitations"):
        values = prior.get(field)
        if not isinstance(values, list) or any(not isinstance(x, str) or not x.strip() for x in values):
            raise PreregistrationError(f"observer_b_prior_exposure.{field} must be a string list")
    if not prior.get("limitations"):
        raise PreregistrationError("observer B limitations must be explicit")

    prohibited = record.get("observer_b_preselection_actions")
    if prohibited != []:
        raise PreregistrationError("observer B must not search, suggest domains/candidates, or alter criteria before A fixes selection")

    attempts = record.get("attempts")
    if not isinstance(attempts, list) or len(attempts) != 3:
        raise PreregistrationError("K2+ requires exactly three pre-registered attempts")
    signatures = set()
    attempt_ids = set()
    for index, attempt in enumerate(attempts):
        if not isinstance(attempt, Mapping):
            raise PreregistrationError(f"attempts[{index}] must be an object")
        attempt_id = _text(attempt.get("attempt_id"), f"attempts[{index}].attempt_id")
        if attempt_id in attempt_ids:
            raise PreregistrationError("attempt_id values must be unique")
        attempt_ids.add(attempt_id)
        signature = tuple(_text(attempt.get(field), f"attempts[{index}].{field}")
                          for field in ("domain", "access_channel", "selection_method"))
        if signature in signatures:
            raise PreregistrationError("three attempts must differ by discovery conditions, not only by material")
        signatures.add(signature)
        for field in ("domain", "namespace", "tool", "access_channel", "selection_method"):
            boundary_field = {"domain": "domains", "namespace": "namespaces", "tool": "tools", "access_channel": "access_channels", "selection_method": "selection_methods"}[field]
            value = _text(attempt.get(field), f"attempts[{index}].{field}")
            if value not in boundaries[boundary_field]:
                raise PreregistrationError(f"attempts[{index}].{field} falls outside frozen search boundaries")
        if attempt.get("replacement_allowed") is not False:
            raise PreregistrationError("failed or inconvenient attempts must not be replaced")

    return {
        "schema": record["schema"],
        "schema_version": record["schema_version"],
        "registration_id": record["registration_id"],
        "protocol_ref": record["protocol_ref"],
        "protocol_sha256": digest.lower(),
        "frozen": True,
        "frozen_at": frozen_at.isoformat(),
        "observer_a_id": record["observer_a_id"],
        "observer_b_id": record["observer_b_id"],
        "selection_criteria_ref": record["selection_criteria_ref"],
        "unit_of_analysis": record["unit_of_analysis"],
        "window_start": start.isoformat(),
        "window_end": end.isoformat(),
        "search_boundaries": {k: list(v) for k, v in boundaries.items()},
        "exhaustion_rule": record["exhaustion_rule"],
        "search_tooling_description": record["search_tooling_description"],
        "observer_b_prior_exposure": {k: list(v) for k, v in prior.items()},
        "observer_b_preselection_actions": [],
        "screening_before_analysis": True,
        "attempts": [dict(a) for a in attempts],
        "authority": {
            "no_search_or_candidate_selection_by_observer_b_before_observer_a_registration": True,
            "no_post_hoc_boundary_changes": True,
            "no_replacement_of_failed_attempts": True,
            "no_empirical_result_inferred_from_registration": True,
        },
    }
