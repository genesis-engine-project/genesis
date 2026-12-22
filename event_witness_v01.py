#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS event witness v0.1 — independently verify an ordered event journal.

The witness is deliberately separate from the producer's journal writer.
It computes a deterministic hash chain over the supplied event sequence and
binds the result to a separately retained anchor. A valid chain proves
internal consistency against that anchor; it does not prove who created the
anchor or that the source journal was truthful.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from typing import Any

SCHEMA = "GENESIS-EVENT-WITNESS-1"
ZERO_HASH = "0" * 64
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class WitnessError(ValueError):
    """Raised when an event journal cannot be independently witnessed."""


def canonical_bytes(value: Any) -> bytes:
    try:
        return json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise WitnessError(f"event data is not canonical JSON: {exc}") from exc


def sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _event_body(event: dict) -> dict:
    if not isinstance(event, dict):
        raise WitnessError("event must be an object")
    required = {"seq", "at", "event", "fields"}
    if set(event) != required:
        raise WitnessError("event fields must be exactly seq, at, event, fields")
    if not isinstance(event["seq"], int) or isinstance(event["seq"], bool) or event["seq"] < 1:
        raise WitnessError("event.seq must be a positive integer")
    if (not isinstance(event["at"], (int, float)) or isinstance(event["at"], bool)
            or not math.isfinite(event["at"])):
        raise WitnessError("event.at must be a finite number")
    if not isinstance(event["event"], str) or not event["event"].strip():
        raise WitnessError("event.event must be a non-empty string")
    if not isinstance(event["fields"], dict):
        raise WitnessError("event.fields must be an object")
    return {key: event[key] for key in ("seq", "at", "event", "fields")}


def build_witness(events: list[dict]) -> dict:
    """Create an anchor over a complete, ordered journal snapshot."""
    if not isinstance(events, list) or not events:
        raise WitnessError("journal must be a non-empty array")
    previous = ZERO_HASH
    first_seq = None
    expected_seq = None
    for raw in events:
        event = _event_body(raw)
        if expected_seq is None:
            first_seq = event["seq"]
            expected_seq = first_seq
        if event["seq"] != expected_seq:
            raise WitnessError(f"non-contiguous journal sequence: expected {expected_seq}, got {event['seq']}")
        payload = {"previous": previous, "event": event}
        previous = sha256(canonical_bytes(payload))
        expected_seq += 1
    return {
        "schema": SCHEMA,
        "algorithm": "sha256-chain-v1",
        "event_count": len(events),
        "first_seq": first_seq,
        "last_seq": expected_seq - 1,
        "head_sha256": previous,
    }


def verify_witness(events: list[dict], anchor: dict) -> dict:
    """Verify a snapshot against a separately retained witness anchor."""
    if not isinstance(anchor, dict) or set(anchor) != {
        "schema", "algorithm", "event_count", "first_seq", "last_seq", "head_sha256"
    }:
        raise WitnessError("anchor has an invalid shape")
    if anchor.get("schema") != SCHEMA or anchor.get("algorithm") != "sha256-chain-v1":
        raise WitnessError("unsupported witness schema or algorithm")
    if not isinstance(anchor.get("head_sha256"), str) or not _SHA256.fullmatch(anchor["head_sha256"]):
        raise WitnessError("anchor head_sha256 must be lowercase SHA-256")
    try:
        observed = build_witness(events)
    except WitnessError as exc:
        return {
            "status": "FAIL",
            "independent_of_producer": True,
            "anchor_matches": False,
            "mismatches": ["journal_shape"],
            "error": str(exc),
            "observed": None,
            "anchor": dict(anchor),
            "scope_note": (
                "Verifies journal integrity against the supplied anchor only; "
                "anchor custody, author identity and event truth require separate trust."
            ),
        }
    mismatches = [key for key, value in observed.items() if anchor.get(key) != value]
    return {
        "status": "PASS" if not mismatches else "FAIL",
        "independent_of_producer": True,
        "anchor_matches": not mismatches,
        "mismatches": mismatches,
        "observed": observed,
        "anchor": dict(anchor),
        "scope_note": (
            "Verifies journal integrity against the supplied anchor only; "
            "anchor custody, author identity and event truth require separate trust."
        ),
    }


def main() -> int:
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal", help="JSON file containing an ordered event array")
    parser.add_argument("--anchor", help="JSON file containing a separately retained anchor")
    parser.add_argument("--write-anchor", help="write a new anchor to this path")
    args = parser.parse_args()
    events = json.loads(Path(args.journal).read_text(encoding="utf-8"))
    if args.write_anchor:
        result = build_witness(events)
        Path(args.write_anchor).write_text(
            json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            encoding="utf-8",
        )
        print(json.dumps({"status": "ANCHORED", "anchor": result}, ensure_ascii=False))
        return 0
    if not args.anchor:
        parser.error("provide --anchor or --write-anchor")
    anchor = json.loads(Path(args.anchor).read_text(encoding="utf-8"))
    result = verify_witness(events, anchor)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
