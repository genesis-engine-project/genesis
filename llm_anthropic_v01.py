#!/usr/bin/env python3
"""stdin prompt -> stdout answer via the Anthropic Messages API.

Fail-closed: without ANTHROPIC_API_KEY the program exits with a clear
message instead of an unhandled KeyError traceback (AUDIT.md §17.4,
CD-20, session 2026-12-24). GENESIS_MODEL overrides the model id.
Missing key or transport/API errors exit non-zero with a clear stderr
message (CD-07/CD-08). Does not claim production readiness.

Used as a subprocess CLI by genesis_loop_v01.py (--llm), so the module
keeps its stdin->stdout contract and only runs under __main__.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

API_URL = "https://api.anthropic.com/v1/messages"


def get_api_key(env: dict[str, str] | None = None) -> str:
    """Return ANTHROPIC_API_KEY or fail closed with a clear message."""
    source = os.environ if env is None else env
    key = source.get("ANTHROPIC_API_KEY", "")
    if not key:
        raise SystemExit(
            "llm_anthropic_v01: ANTHROPIC_API_KEY is not set; "
            "refusing to call the API without credentials (fail-closed)."
        )
    return key


def build_payload(prompt: str, model: str, max_tokens: int = 8000) -> bytes:
    """Build the Messages API request body for a single user prompt."""
    return json.dumps({
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()


def main() -> int:
    key = get_api_key()
    model = os.environ.get("GENESIS_MODEL", "claude-sonnet-5-6")
    prompt = sys.stdin.read()
    request = urllib.request.Request(
        API_URL,
        data=build_payload(prompt, model),
        headers={
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=580) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as e:
        print(f"anthropic HTTP {e.code}: {e.read()[:500]!r}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"anthropic request failed: {e}", file=sys.stderr)
        return 1
    content = payload.get("content") or []
    text = "".join(block.get("text", "") for block in content if isinstance(block, dict))
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
