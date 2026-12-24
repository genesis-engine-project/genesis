#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed behavior tests for llm_anthropic_v01 (offline, no network).

Two complementary layers:
- subprocess level: the CLI contract exits non-zero with a clear stderr
  message when ANTHROPIC_API_KEY is missing (CD-07/CD-08);
- import level: get_api_key / build_payload / main fail-closed and
  offline behavior (AUDIT.md §17.4, CD-20, session 2026-12-24).
"""
import io
import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import llm_anthropic_v01 as llm

ROOT = Path(__file__).resolve().parent


class LlmAnthropicFailClosedTests(unittest.TestCase):
    def test_missing_api_key_exits_nonzero(self):
        env = os.environ.copy()
        env.pop("ANTHROPIC_API_KEY", None)
        proc = subprocess.run(
            [sys.executable, str(ROOT / "llm_anthropic_v01.py")],
            input="hello",
            text=True,
            capture_output=True,
            env=env,
            timeout=10,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("ANTHROPIC_API_KEY", proc.stderr)


class ApiKeyGuardTests(unittest.TestCase):
    def test_missing_key_fails_closed_with_clear_message(self):
        with self.assertRaises(SystemExit) as ctx:
            llm.get_api_key(env={})
        self.assertIn("ANTHROPIC_API_KEY", str(ctx.exception))

    def test_empty_key_fails_closed(self):
        with self.assertRaises(SystemExit):
            llm.get_api_key(env={"ANTHROPIC_API_KEY": ""})

    def test_present_key_is_returned(self):
        self.assertEqual(
            llm.get_api_key(env={"ANTHROPIC_API_KEY": "test-key"}), "test-key")


class PayloadTests(unittest.TestCase):
    def test_payload_carries_model_and_single_user_message(self):
        data = json.loads(llm.build_payload("prompt-text", "model-x").decode())
        self.assertEqual(data["model"], "model-x")
        self.assertEqual(data["max_tokens"], 8000)
        self.assertEqual(
            data["messages"], [{"role": "user", "content": "prompt-text"}])


class MainEndToEndOfflineTests(unittest.TestCase):
    def test_main_prints_answer_without_touching_real_network(self):
        canned = json.dumps(
            {"content": [{"type": "text", "text": "OK-FILM"}]}).encode()
        fake_cm = mock.MagicMock()
        fake_cm.__enter__.return_value = io.BytesIO(canned)
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}), \
                mock.patch("sys.stdin", new=io.StringIO("draw a film")), \
                mock.patch("llm_anthropic_v01.urllib.request.urlopen") as urlopen, \
                io.StringIO() as out:
            urlopen.return_value = fake_cm
            with redirect_stdout(out):
                llm.main()
            self.assertEqual(out.getvalue().strip(), "OK-FILM")
        request = urlopen.call_args[0][0]
        self.assertEqual(request.get_header("X-api-key"), "test-key")
        self.assertEqual(request.full_url, llm.API_URL)
        urlopen.assert_called_once()


if __name__ == "__main__":
    unittest.main()
