#!/usr/bin/env python3
"""stdin prompt -> stdout answer. Needs ANTHROPIC_API_KEY; model: GENESIS_MODEL.

Fail-closed: missing API key or transport/API errors exit non-zero with a
clear message on stderr. Does not claim production readiness.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request


def main() -> int:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        print("ANTHROPIC_API_KEY is not set", file=sys.stderr)
        return 2
    model = os.environ.get("GENESIS_MODEL", "claude-sonnet-5-6")
    prompt = sys.stdin.read()
    body = {
        "model": model,
        "max_tokens": 8000,
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(body).encode(),
        headers={
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=580) as r:
            payload = json.load(r)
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
