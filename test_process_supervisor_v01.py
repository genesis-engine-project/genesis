#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

from process_supervisor_v01 import inspect_execution, read_journal, register_supervised_worker, run_process
from runtime_v06 import NonRetryableWorkerError, WorkerRegistry


@unittest.skipUnless(os.name == "posix", "POSIX process groups required")
class ProcessSupervisorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def run_py(self, code, **kwargs):
        return run_process(execution_id="test-run", argv=[sys.executable, "-c", code],
            cwd=self.root, journal_path=self.root / "run.jsonl", timeout_seconds=2, **kwargs)

    def test_success_records_fsynced_hash_chained_lifecycle(self):
        result = self.run_py("print('genesis')")
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["stdout"].strip(), "genesis")
        records = read_journal(self.root / "run.jsonl")
        self.assertEqual([x["event"] for x in records], ["STARTED", "FINISHED"])
        self.assertEqual(inspect_execution(self.root / "run.jsonl")["outcome"], "EXECUTED")

    def test_nonzero_exit_is_failure_not_retry(self):
        result = self.run_py("raise SystemExit(7)")
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["returncode"], 7)
        self.assertEqual(inspect_execution(self.root / "run.jsonl")["outcome"], "EXECUTED")

    def test_timeout_terminates_process_group_and_records_execution(self):
        result = run_process(execution_id="timeout", argv=[sys.executable, "-c", "import time; time.sleep(10)"],
            cwd=self.root, journal_path=self.root / "timeout.jsonl",
            timeout_seconds=0.1, terminate_grace_seconds=0.1)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(result["timed_out"])
        self.assertEqual(inspect_execution(self.root / "timeout.jsonl")["outcome"], "EXECUTED")

    def test_timeout_kills_descendants_that_ignore_sigterm(self):
        child = "import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(30)"
        parent = ("import subprocess,sys,time; "
                  "subprocess.Popen([sys.executable,'-c'," + repr(child) + "]); "
                  "time.sleep(30)")
        result = run_process(execution_id="tree-timeout", argv=[sys.executable, "-c", parent],
            cwd=self.root, journal_path=self.root / "tree.jsonl",
            timeout_seconds=0.2, terminate_grace_seconds=0.2)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(result["timed_out"])
        self.assertEqual(inspect_execution(self.root / "tree.jsonl")["outcome"], "EXECUTED")

    def test_output_is_bounded_in_receipt_but_digest_covers_full_stream(self):
        result = self.run_py("print('x' * 1000)", output_limit_bytes=20)
        self.assertTrue(result["output_truncated"])
        self.assertEqual(len(result["stdout"]), 20)
        self.assertEqual(len(result["stdout_sha256"]), 64)

    def test_interrupted_started_record_is_unknown_never_not_executed(self):
        journal = self.root / "crash.jsonl"
        # Reserve the journal as run_process does before appending STARTED.
        journal.touch(mode=0o600)
        # A STARTED record with no FINISHED record models parent death after spawn.
        from process_supervisor_v01 import _append_event
        _append_event(journal, "STARTED", {"execution_id": "crash", "pid": 99999999,
            "proc_start_ticks": "1", "command_sha256": "a" * 64})
        observed = inspect_execution(journal)
        self.assertEqual(observed["status"], "UNKNOWN")
        self.assertEqual(observed["outcome"], "UNKNOWN")

    def test_real_parent_sigkill_leaves_worker_outcome_unknown(self):
        journal = self.root / "parent-kill.jsonl"
        helper = (
            "import sys; sys.path.insert(0, " + repr(str(Path(__file__).resolve().parent)) + "); "
            "from process_supervisor_v01 import run_process; "
            "from pathlib import Path; "
            "run_process(execution_id='orphan-check', "
            "argv=[__import__('sys').executable, '-c', 'import time; time.sleep(30)'], "
            "cwd=Path(" + repr(str(self.root)) + "), "
            "journal_path=Path(" + repr(str(journal)) + "), timeout_seconds=60)"
        )
        parent = subprocess.Popen([sys.executable, "-c", helper],
            cwd=self.root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                if journal.exists() and journal.read_text().count('"event":"STARTED"'):
                    break
                if parent.poll() is not None:
                    self.fail("supervisor parent exited before durable STARTED")
                time.sleep(0.02)
            else:
                self.fail("supervisor did not durably record STARTED")
            parent.kill()
            parent.wait(timeout=3)
            observed = inspect_execution(journal)
            self.assertEqual(observed["status"], "PARTIAL")
            self.assertEqual(observed["outcome"], "UNKNOWN")
            self.assertEqual(observed["reason"], "process_still_running")
        finally:
            if parent.poll() is None:
                parent.kill()
                parent.wait(timeout=3)
            records = read_journal(journal) if journal.exists() else []
            if records and isinstance(records[0]["payload"].get("pid"), int):
                try:
                    os.killpg(records[0]["payload"]["pid"], 9)
                except ProcessLookupError:
                    pass

    def test_tampered_journal_is_rejected(self):
        journal = self.root / "tamper.jsonl"
        self.run_py("print('ok')")
        data = (self.root / "run.jsonl").read_text()
        (self.root / "tamper.jsonl").write_text(data.replace('"returncode":0', '"returncode":9'))
        with self.assertRaises(ValueError):
            read_journal(journal) if journal.exists() else read_journal(self.root / "tamper.jsonl")

    def test_runtime_registry_invokes_supervised_process_worker(self):
        registry = WorkerRegistry()
        register_supervised_worker(registry, "test.json-worker",
            command_builder=lambda inputs: [sys.executable, "-c",
                "import json; print(json.dumps({'answer': " + str(int(inputs['value'])) + "}))"],
            cwd_builder=lambda inputs: self.root,
            journal_dir=self.root / "runtime-journal",
            output_name="result", timeout_seconds=2)
        worker = registry.get("test.json-worker")
        self.assertIsNotNone(worker)
        self.assertEqual(worker({"execution_id": "runtime-1", "value": 42}),
            {"result": {"answer": 42}})
        self.assertIn("test.json-worker", registry.capabilities)
        self.assertIn("sha256:", registry.version("test.json-worker"))

    def test_runtime_registry_supervised_failure_is_nonretryable(self):
        registry = WorkerRegistry()
        register_supervised_worker(registry, "test.failing-worker",
            command_builder=lambda inputs: [sys.executable, "-c", "raise SystemExit(4)"],
            cwd_builder=lambda inputs: self.root,
            journal_dir=self.root / "failure-journal",
            output_name="result", timeout_seconds=2)
        with self.assertRaises(NonRetryableWorkerError):
            registry.get("test.failing-worker")({"execution_id": "failure-1"})

    def test_runtime_registry_refuses_duplicate_capability(self):
        registry = WorkerRegistry()
        register_supervised_worker(registry, "test.duplicate",
            command_builder=lambda inputs: [sys.executable, "-c", "print('{}')"],
            cwd_builder=lambda inputs: self.root,
            journal_dir=self.root / "duplicate-journal", output_name="result")
        with self.assertRaises(ValueError):
            register_supervised_worker(registry, "test.duplicate",
                command_builder=lambda inputs: [sys.executable, "-c", "print('{}')"],
                cwd_builder=lambda inputs: self.root,
                journal_dir=self.root / "duplicate-journal", output_name="result")

    def test_duplicate_execution_id_journal_is_rejected(self):
        journal = self.root / "run.jsonl"
        self.run_py("print('one')")
        with self.assertRaises(ValueError):
            run_process(execution_id="test-run", argv=[sys.executable, "-c", "print('two')"],
                cwd=self.root, journal_path=journal)

    def test_empty_reserved_journal_is_unknown_not_absent(self):
        journal = self.root / "reserved.jsonl"
        journal.touch()
        observed = inspect_execution(journal)
        self.assertEqual(observed["status"], "UNKNOWN")
        self.assertEqual(observed["reason"], "journal_reserved_without_durable_started_record")

    def test_invalid_environment_does_not_consume_execution_journal(self):
        journal = self.root / "invalid-env.jsonl"
        with self.assertRaisesRegex(ValueError, "env must map strings to strings"):
            run_process(execution_id="invalid-env", argv=[sys.executable, "-c", "print('no')"],
                cwd=self.root, journal_path=journal, env={"INVALID": None})
        self.assertFalse(journal.exists())

    def test_dangling_symlink_journal_is_rejected_without_target_creation(self):
        target = self.root / "outside.jsonl"
        journal = self.root / "dangling.jsonl"
        journal.symlink_to(target)
        with self.assertRaisesRegex(ValueError, "symbolic link"):
            run_process(execution_id="symlink", argv=[sys.executable, "-c", "print('bad')"],
                cwd=self.root, journal_path=journal)
        self.assertFalse(target.exists())

    def test_concurrent_same_journal_has_exactly_one_dispatch(self):
        journal = self.root / "concurrent.jsonl"
        barrier = threading.Barrier(3)
        outcomes = []
        lock = threading.Lock()

        def invoke(index):
            barrier.wait()
            try:
                result = run_process(
                    execution_id=f"concurrent-{index}",
                    argv=[sys.executable, "-c", "import time; time.sleep(0.15); print('ok')"],
                    cwd=self.root, journal_path=journal, timeout_seconds=2,
                )
                value = ("PASS", result["status"])
            except ValueError as exc:
                value = ("REJECTED", str(exc))
            with lock:
                outcomes.append(value)

        threads = [threading.Thread(target=invoke, args=(i,)) for i in range(2)]
        for thread in threads:
            thread.start()
        barrier.wait()
        for thread in threads:
            thread.join(timeout=5)
        self.assertTrue(all(not thread.is_alive() for thread in threads))
        self.assertEqual(sum(kind == "PASS" for kind, _ in outcomes), 1)
        self.assertEqual(sum(kind == "REJECTED" for kind, _ in outcomes), 1)
        self.assertEqual([record["event"] for record in read_journal(journal)],
                         ["STARTED", "FINISHED"])

if __name__ == "__main__":
    unittest.main()
