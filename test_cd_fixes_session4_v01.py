#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from distributed_v09 import DistributedStore


class CDFixesSession4(unittest.TestCase):
    def test_visual_qa_cli_nonzero_on_missing_file(self):
        proc = subprocess.run(
            [sys.executable, "visual_qa_v09.py", "/nonexistent/media.bin"],
            capture_output=True, text=True, cwd=str(Path(__file__).resolve().parent),
        )
        self.assertNotEqual(proc.returncode, 0)

    def test_enqueue_plan_reports_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            rt = DistributedStore(Path(tmp) / "rt.sqlite")
            plan = {
                "status": "READY",
                "goal_id": "g1",
                "acceptance_criteria": {},
                "nodes": [
                    {
                        "process_id": "p1",
                        "capability": "cap",
                        "requires": [],
                        "produces": ["out"],
                        "resources": [],
                    }
                ],
            }
            first = rt.enqueue_plan(plan)
            second = rt.enqueue_plan(plan)
            self.assertEqual(first["enqueued"], 1)
            self.assertEqual(first.get("ignored", 0), 0)
            self.assertEqual(second["enqueued"], 0)
            self.assertEqual(second["ignored"], 1)
            self.assertEqual(second["requested"], 1)


if __name__ == "__main__":
    unittest.main()
