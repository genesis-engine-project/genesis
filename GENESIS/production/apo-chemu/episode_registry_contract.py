"""Dynamic episode-registry validation shared by production checks and tests.

The registry is discovered from episodes/*.json; episode count is never hard-coded.
"""
from __future__ import annotations

import json
from pathlib import Path


def validate_episode_registry(base: Path) -> tuple[list[str], list[str]]:
    """Return (valid relative paths, errors) for every registered episode JSON."""
    episodes_dir = Path(base) / "episodes"
    if not episodes_dir.is_dir():
        return [], ["episodes/: directory is missing"]

    files = sorted(episodes_dir.glob("*.json"))
    if not files:
        return [], ["episodes/: no episode JSON files found"]

    valid: list[str] = []
    errors: list[str] = []
    seen_ids: set[str] = set()
    for path in files:
        relative = path.relative_to(base).as_posix()
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("top-level JSON value must be an object")
            episode_id = payload.get("episode_id")
            canonical_subject = payload.get("canonical_subject")
            if episode_id is not None:
                if (not isinstance(episode_id, str) or not episode_id.strip()
                        or episode_id != episode_id.strip()):
                    raise ValueError("episode_id must be a canonical non-empty string")
            if canonical_subject is not None:
                if not isinstance(canonical_subject, str) or not canonical_subject.strip():
                    raise ValueError("canonical_subject must be a non-empty string")
            if episode_id is None and canonical_subject is None:
                raise ValueError("missing episode_id and canonical_subject")
            if episode_id is not None:
                if episode_id in seen_ids:
                    raise ValueError(f"duplicate episode_id: {episode_id}")
                seen_ids.add(episode_id)
            valid.append(relative)
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
            errors.append(f"{relative}: {exc}")
    return valid, errors
