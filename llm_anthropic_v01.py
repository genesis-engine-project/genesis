#!/usr/bin/env python3
"""stdin prompt -> stdout answer. Needs ANTHROPIC_API_KEY; model: GENESIS_MODEL."""
import json, os, sys, urllib.request

req = urllib.request.Request(
    "https://api.anthropic.com/v1/messages",
    data=json.dumps({"model": os.environ.get("GENESIS_MODEL", "claude-sonnet-5-6"),
                     "max_tokens": 8000,
                     "messages": [{"role": "user", "content": sys.stdin.read()}]}).encode(),
    headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"],
             "anthropic-version": "2023-06-01", "content-type": "application/json"})
with urllib.request.urlopen(req, timeout=580) as r:
    print("".join(b.get("text", "") for b in json.load(r)["content"]))
