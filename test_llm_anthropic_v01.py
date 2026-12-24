#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import subprocess
import sys
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
