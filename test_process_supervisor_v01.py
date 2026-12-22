#!/usr/bin/env python3
import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from process_supervisor_v01 import launch, recover, wait_for_exit


class OSProcessSupervisorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.record = self.root / "run.json"

    def tearDown(self):
        self.temp.cleanup()

    def test_real_child_process_is_launched_and_terminal_receipt_is_durable(self):
        result = launch([sys.executable, "-c", "print('GENESIS_CHILD_OK')"],
                        record_path=self.record, execution_id="run-success", cwd=self.root)
        self.assertEqual(result["status"], "RUNNING")
        receipt = wait_for_exit(record_path=self.record, timeout=5)
        self.assertEqual(receipt["status"], "SUCCEEDED")
        persisted = json.loads(self.record.read_text(encoding="utf-8"))
        self.assertEqual(persisted["terminal_receipt"]["receipt_sha256"], receipt["receipt_sha256"])
        self.assertEqual(recover(record_path=self.record)["decision"], "NO_RETRY")

    def test_nonzero_child_exit_is_failed_not_success(self):
        launch([sys.executable, "-c", "raise SystemExit(7)"],
               record_path=self.record, execution_id="run-failed", cwd=self.root)
        receipt = wait_for_exit(record_path=self.record, timeout=5)
        self.assertEqual(receipt["status"], "FAILED")
        self.assertEqual(receipt["exit_code"], 7)

    def test_live_child_is_classified_running_and_never_relaunched(self):
        launch([sys.executable, "-c", "import time; time.sleep(2)"],
               record_path=self.record, execution_id="run-live", cwd=self.root)
        result = recover(record_path=self.record)
        self.assertEqual(result["status"], "RUNNING")
        self.assertEqual(result["decision"], "WAIT")

    def test_supervisor_restart_without_terminal_receipt_is_unknown_not_retry(self):
        # Simulate a durable invocation left behind by a crashed supervisor.
        # A dead/unverifiable PID cannot establish whether side effects occurred.
        record = {
            "schema": "genesis.os-process-supervisor", "version": "0.1.0",
            "execution_id": "run-uncertain", "argv": [sys.executable, "-c", "pass"],
            "cwd": str(self.root), "pid": 2**30, "process_start_token": "unknown",
            "started_at_unix": 1.0, "status": "RUNNING", "terminal_receipt": None,
        }
        invocation = {k: v for k, v in record.items() if k != "terminal_receipt"}
        canonical = json.dumps(invocation, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        record["record_sha256"] = hashlib.sha256(canonical).hexdigest()
        self.record.write_text(json.dumps(record), encoding="utf-8")
        result = recover(record_path=self.record)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["decision"], "NO_RETRY")

    @unittest.skipUnless(sys.platform.startswith("linux"), "requires Linux /proc process identity")
    def test_killed_child_after_supervisor_exit_is_unknown_not_retry(self):
        record_arg = str(self.record)
        code = (
            "import os, sys, time; "
            "from process_supervisor_v01 import launch; "
            "r=launch([sys.executable, '-c', 'import time; time.sleep(30)'], "
            "record_path=sys.argv[1], execution_id='run-killed-child', cwd=sys.argv[2]); "
            "print(r['pid'], flush=True); os._exit(0)"
        )
        supervisor = subprocess.run(
            [sys.executable, "-c", code, record_arg, str(self.root)],
            check=True, capture_output=True, text=True, timeout=5,
        )
        child_pid = int(supervisor.stdout.strip())
        os.kill(child_pid, signal.SIGKILL)
        # Reap the killed child when this test process is its parent (the
        # detached supervisor may be adopted/reaped asynchronously otherwise).
        deadline = __import__("time").monotonic() + 3
        while __import__("time").monotonic() < deadline:
            if not Path(f"/proc/{child_pid}").exists():
                break
            stat = Path(f"/proc/{child_pid}/stat")
            if stat.exists() and stat.read_text().split(") ", 1)[-1].split()[0] in {"Z", "X"}:
                break
            __import__("time").sleep(0.02)
        result = recover(record_path=self.record)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["decision"], "NO_RETRY")

    def test_tampered_invocation_record_is_held(self):
        launch([sys.executable, "-c", "import time; time.sleep(1)"],
               record_path=self.record, execution_id="run-invocation-tamper", cwd=self.root)
        record = json.loads(self.record.read_text(encoding="utf-8"))
        record["argv"] = [sys.executable, "-c", "pass"]
        self.record.write_text(json.dumps(record), encoding="utf-8")
        result = recover(record_path=self.record)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["decision"], "HOLD")
        # Child is intentionally allowed to finish; recovery never kills it.

    def test_tampered_terminal_receipt_is_held(self):
        launch([sys.executable, "-c", "pass"],
               record_path=self.record, execution_id="run-tamper", cwd=self.root)
        wait_for_exit(record_path=self.record, timeout=5)
        record = json.loads(self.record.read_text(encoding="utf-8"))
        record["terminal_receipt"]["exit_code"] = 99
        self.record.write_text(json.dumps(record), encoding="utf-8")
        result = recover(record_path=self.record)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["decision"], "HOLD")

    def test_refuses_to_overwrite_an_existing_execution_record(self):
        self.record.write_text("{}", encoding="utf-8")
        with self.assertRaises(ValueError):
            launch([sys.executable, "-c", "pass"], record_path=self.record,
                   execution_id="run-duplicate", cwd=self.root)


if __name__ == "__main__":
    unittest.main()
