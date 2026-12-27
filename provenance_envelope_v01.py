#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthetic GE-001d.2 provenance envelope contract.

Authenticity is deliberately delegated to injected signer/verifier callbacks.
This module does not establish a production trust root or alter GENESIS CORE.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import re
from typing import Any, Callable, Mapping

from genesis_contracts_v01 import canonical_json, validate_intent

SCHEMA = "genesis.provenance-envelope"
SCHEMA_VERSION = "1.0.0"
CANONICALIZATION = "GENESIS-CJSON-1"
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


def domain_hash(domain: str, value: Any) -> str:
    """SHA-256 over an explicit UTF-8 domain and shared canonical JSON bytes."""
    if not isinstance(domain, str) or not domain.strip():
        raise ValueError("hash domain must be non-empty text")
    return hashlib.sha256(domain.encode("utf-8") + b"\x00" + canonical_json(value)).hexdigest()


def _required(mapping: Mapping[str, Any], key: str) -> str:
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be non-empty text")
    return value


def _intent_digest(intent: Mapping[str, Any]) -> tuple[dict, str]:
    canonical = validate_intent(intent)
    return canonical, domain_hash("GENESIS:INTENT:v1", canonical)


def build_envelope(
    request: Mapping[str, Any],
    report: Mapping[str, Any],
    selected_hypothesis: Mapping[str, Any],
    intent: Mapping[str, Any],
    *,
    run_id: str,
    signer: Callable[[str], Mapping[str, Any]],
) -> dict:
    """Build and sign a provenance envelope; signer is an explicit trust adapter."""
    if not callable(signer):
        raise ValueError("an explicit signer is required")
    canonical_intent, intent_digest = _intent_digest(intent)
    discovery_id = _required(request, "discovery_id")
    if _required(report, "discovery_id") != discovery_id:
        raise ValueError("request/report discovery_id mismatch")
    selected_id = _required(selected_hypothesis, "hypothesis_id")
    selection = report.get("selection")
    if not isinstance(selection, Mapping) or selection.get("hypothesis_id") != selected_id:
        raise ValueError("selected hypothesis is not the report selection")
    if not any(isinstance(item, Mapping) and item.get("hypothesis_id") == selected_id
               and domain_hash("GENESIS:DISCOVERY:HYPOTHESIS:v1", item)
                   == domain_hash("GENESIS:DISCOVERY:HYPOTHESIS:v1", selected_hypothesis)
               for item in report.get("candidates", [])):
        raise ValueError("selected hypothesis content is absent from report candidates")
    prefs = canonical_intent["preferences"]
    request_digest = domain_hash("GENESIS:DISCOVERY:REQUEST:v1", request)
    hypothesis_digest = domain_hash("GENESIS:DISCOVERY:HYPOTHESIS:v1", selected_hypothesis)
    report_provenance = report.get("provenance")
    if not isinstance(report_provenance, Mapping) or report_provenance.get("request_sha256") != request_digest:
        raise ValueError("report is not bound to the supplied Discovery Request")
    if (prefs.get("discovery_id") != discovery_id or prefs.get("hypothesis_id") != selected_id
            or prefs.get("discovery_request_sha256") != request_digest
            or prefs.get("hypothesis_sha256") != hypothesis_digest):
        raise ValueError("Intent discovery/hypothesis provenance mismatch")
    body = {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "canonicalization": CANONICALIZATION,
        "run_id": _required({"run_id": run_id}, "run_id"),
        "discovery": {
            "discovery_id": discovery_id,
            "request_sha256": request_digest,
            "report_sha256": domain_hash("GENESIS:DISCOVERY:REPORT:v1", report),
            "selected_hypothesis_id": selected_id,
            "selected_hypothesis_sha256": domain_hash(
                "GENESIS:DISCOVERY:HYPOTHESIS:v1", selected_hypothesis
            ),
        },
        "intent": {
            "intent_id": canonical_intent["intent_id"],
            "intent_sha256": intent_digest,
        },
    }
    digest = domain_hash("GENESIS:PROVENANCE:ENVELOPE:v1", body)
    signature = signer(digest)
    if not isinstance(signature, Mapping) or not signature:
        raise ValueError("signer must return a non-empty signature record")
    envelope = deepcopy(body)
    envelope["envelope_sha256"] = digest
    envelope["signature"] = dict(signature)
    return envelope


def validate_envelope(
    envelope: Mapping[str, Any],
    request: Mapping[str, Any],
    report: Mapping[str, Any],
    selected_hypothesis: Mapping[str, Any],
    intent: Mapping[str, Any],
    *,
    expected_run_id: str,
    signature_verifier: Callable[[str, Mapping[str, Any]], bool],
) -> dict:
    """Fail-closed validation of content links, run binding and external signature."""
    try:
        if not isinstance(envelope, Mapping):
            raise ValueError("envelope must be an object")
        if envelope.get("schema") != SCHEMA or envelope.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("unsupported envelope schema/version")
        if envelope.get("canonicalization") != CANONICALIZATION:
            raise ValueError("unsupported canonicalization")
        body = {k: deepcopy(v) for k, v in envelope.items()
                if k not in {"envelope_sha256", "signature"}}
        expected_digest = domain_hash("GENESIS:PROVENANCE:ENVELOPE:v1", body)
        if envelope.get("envelope_sha256") != expected_digest:
            raise ValueError("envelope digest mismatch")
        if envelope.get("run_id") != expected_run_id:
            raise ValueError("run_id mismatch (possible replay)")
        canonical_intent, intent_digest = _intent_digest(intent)
        d = envelope.get("discovery")
        i = envelope.get("intent")
        if not isinstance(d, Mapping) or not isinstance(i, Mapping):
            raise ValueError("discovery and intent sections are required")
        if _required(report, "discovery_id") != _required(request, "discovery_id"):
            raise ValueError("request/report discovery_id mismatch")
        selected_id = _required(selected_hypothesis, "hypothesis_id")
        if not isinstance(report.get("selection"), Mapping) or report["selection"].get("hypothesis_id") != selected_id:
            raise ValueError("selected hypothesis is not the report selection")
        candidates = report.get("candidates")
        if not isinstance(candidates, list) or not any(
            isinstance(item, Mapping)
            and item.get("hypothesis_id") == selected_id
            and domain_hash("GENESIS:DISCOVERY:HYPOTHESIS:v1", item)
                == domain_hash("GENESIS:DISCOVERY:HYPOTHESIS:v1", selected_hypothesis)
            for item in candidates
        ):
            raise ValueError("selected hypothesis content is absent from report candidates")
        request_digest = domain_hash("GENESIS:DISCOVERY:REQUEST:v1", request)
        hypothesis_digest = domain_hash("GENESIS:DISCOVERY:HYPOTHESIS:v1", selected_hypothesis)
        report_provenance = report.get("provenance")
        if not isinstance(report_provenance, Mapping) or report_provenance.get("request_sha256") != request_digest:
            raise ValueError("report is not bound to the supplied Discovery Request")
        expected = {
            "discovery_id": _required(request, "discovery_id"),
            "request_sha256": request_digest,
            "report_sha256": domain_hash("GENESIS:DISCOVERY:REPORT:v1", report),
            "selected_hypothesis_id": _required(selected_hypothesis, "hypothesis_id"),
            "selected_hypothesis_sha256": domain_hash(
                "GENESIS:DISCOVERY:HYPOTHESIS:v1", selected_hypothesis
            ),
        }
        if dict(d) != expected:
            raise ValueError("discovery provenance mismatch")
        if i.get("intent_id") != canonical_intent["intent_id"] or i.get("intent_sha256") != intent_digest:
            raise ValueError("intent provenance mismatch")
        prefs = canonical_intent["preferences"]
        if (prefs.get("discovery_id") != expected["discovery_id"]
                or prefs.get("hypothesis_id") != expected["selected_hypothesis_id"]
                or prefs.get("discovery_request_sha256") != request_digest
                or prefs.get("hypothesis_sha256") != hypothesis_digest):
            raise ValueError("Intent Discovery provenance mismatch")
        if not callable(signature_verifier):
            raise ValueError("signature verifier unavailable")
        signature = envelope.get("signature")
        if not isinstance(signature, Mapping) or signature_verifier(expected_digest, signature) is not True:
            raise ValueError("trust anchor verification failed")
        return {"status": "PASS", "envelope_sha256": expected_digest, "run_id": expected_run_id}
    except Exception as exc:
        return {"status": "BLOCKED", "reason": f"{type(exc).__name__}: {exc}"}
