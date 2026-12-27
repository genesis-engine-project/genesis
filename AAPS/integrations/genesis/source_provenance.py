"""Evidence-source provenance checks for Protohuman research packets.

Checks byte-level integrity of supplied source captures. It does not establish
authenticity, independence, completeness, or truth of the underlying source.
"""
from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any, Mapping


class ProvenanceError(ValueError):
    """Raised when a source capture fails its declared provenance contract."""


ALLOWED_CLASSES = {"PRIMARY", "CONTEMPORARY_RECORD", "SECONDARY", "ANALYST_DERIVED", "HYPOTHESIS"}
ALLOWED_STATUS = {"AVAILABLE", "UNAVAILABLE", "WITHHELD", "DESTROYED"}


def _aware_timestamp(value: Any, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ProvenanceError(f"{field} must be a timezone-aware ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ProvenanceError(f"{field} must be a timezone-aware ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ProvenanceError(f"{field} must be a timezone-aware ISO-8601 timestamp")


def validate_source_register(register: Mapping[str, Any]) -> dict[str, Any]:
    """Validate captures and preserve source classes without promoting epistemic status."""
    if not isinstance(register, Mapping) or register.get("schema") != "protohuman.source-register":
        raise ProvenanceError("unsupported source register schema")
    if register.get("schema_version") != "0.1.0":
        raise ProvenanceError("unsupported source register version")
    records = register.get("sources")
    if not isinstance(records, list) or not records:
        raise ProvenanceError("sources must be a non-empty list")
    seen: set[str] = set()
    verified: list[str] = []
    for index, item in enumerate(records):
        field = f"sources[{index}]"
        if not isinstance(item, Mapping):
            raise ProvenanceError(f"{field} must be an object")
        source_id = item.get("source_id")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ProvenanceError(f"{field}.source_id is required")
        if source_id in seen:
            raise ProvenanceError("source_id values must be unique")
        seen.add(source_id)
        source_class = item.get("source_class")
        if source_class not in ALLOWED_CLASSES:
            raise ProvenanceError(f"{field}.source_class is invalid")
        status = item.get("availability")
        if status not in ALLOWED_STATUS:
            raise ProvenanceError(f"{field}.availability is invalid")
        if not isinstance(item.get("locator"), str) or not item["locator"].strip():
            raise ProvenanceError(f"{field}.locator is required")
        _aware_timestamp(item.get("captured_at"), f"{field}.captured_at")
        if status == "AVAILABLE":
            raw = item.get("captured_bytes")
            if not isinstance(raw, str):
                raise ProvenanceError(f"{field}.captured_bytes must be base64 text for AVAILABLE sources")
            import base64
            try:
                payload = base64.b64decode(raw, validate=True)
            except Exception as exc:
                raise ProvenanceError(f"{field}.captured_bytes is invalid base64") from exc
            digest = hashlib.sha256(payload).hexdigest()
            if item.get("sha256") != digest:
                raise ProvenanceError(f"{field}.sha256 does not match captured bytes")
            if item.get("byte_length") != len(payload):
                raise ProvenanceError(f"{field}.byte_length does not match captured bytes")
            if item.get("immutable_capture") is not True:
                raise ProvenanceError(f"{field}.immutable_capture must be true")
            verified.append(source_id)
        else:
            if item.get("captured_bytes") is not None:
                raise ProvenanceError(f"{field} unavailable source must not contain captured_bytes")
            if not isinstance(item.get("unavailability_reason"), str) or not item["unavailability_reason"].strip():
                raise ProvenanceError(f"{field}.unavailability_reason is required")
            if item.get("sha256") is not None or item.get("byte_length") is not None:
                raise ProvenanceError(f"{field} unavailable source cannot claim a verified digest or length")
    result = dict(register)
    result["verified_capture_ids"] = verified
    result["provenance_assessment"] = "BYTE_INTEGRITY_CHECKED_ONLY"
    result["epistemic_status_promotion"] = False
    result["limitations"] = [
        "byte integrity does not prove source authenticity",
        "source class does not prove source independence",
        "register completeness requires external audit",
        "capture validation does not establish claim truth",
    ]
    return result
