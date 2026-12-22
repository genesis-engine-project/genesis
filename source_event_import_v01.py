#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Opaque, provenance-preserving import of source journal envelopes.

This adapter preserves source records without claiming that their source schema
or semantics have been fully validated or translated into GENESIS state.
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import PurePosixPath
from typing import Any, Mapping

from genesis_contracts_v01 import require_text, sha256_value


def _git_object_id(value: Any, field: str) -> str:
    if not isinstance(value, str) or len(value) not in {40, 64}:
        raise ValueError(f"{field} must be a 40- or 64-character Git object ID")
    try:
        int(value, 16)
    except ValueError as exc:
        raise ValueError(f"{field} must be hexadecimal") from exc
    return value.lower()


def build_source_event_import_payload(
    envelope: Mapping[str, Any],
    *,
    source_repository: str,
    source_commit_sha: str,
    source_path: str,
    source_blob_sha: str,
) -> dict:
    """Return a hash-bound opaque source record for SOURCE_EVENT_IMPORTED.

    Only provenance and canonical byte-content identity are validated here.
    The original source JSON Schema is not reimplemented; successful import
    therefore does not certify source-schema validity or source-event truth.
    """
    if not isinstance(envelope, Mapping):
        raise ValueError("source envelope must be an object")
    repository = require_text(source_repository, "source_repository")
    parts = repository.split("/")
    if len(parts) != 2 or any(not part for part in parts):
        raise ValueError("source_repository must be owner/repository")
    commit = _git_object_id(source_commit_sha, "source_commit_sha")
    path = require_text(source_path, "source_path")
    parsed = PurePosixPath(path)
    if parsed.is_absolute() or "\\" in path or ".." in parsed.parts or str(parsed) != path:
        raise ValueError("source_path must be a normalized relative repository path")
    blob = _git_object_id(source_blob_sha, "source_blob_sha")
    event_id = require_text(envelope.get("id"), "source_event_id")
    event_type = require_text(envelope.get("event_type"), "source_event_type")
    preserved = deepcopy(dict(envelope))
    return {
        "source_repository": repository,
        "source_commit_sha": commit,
        "source_path": path,
        "source_blob_sha": blob,
        "source_event_id": event_id,
        "source_event_type": event_type,
        "source_envelope_sha256": sha256_value(preserved),
        "source_envelope": preserved,
    }
