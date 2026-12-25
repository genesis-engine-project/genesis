"""Regression tests for crash-durable atomic writes."""
import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from durable_io_v01 import atomic_write_bytes, atomic_write_text


class AtomicWriteTests(unittest.TestCase):
    def test_text_write_replaces_existing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "nested" / "state.json"
            path.parent.mkdir()
            path.write_text("old", encoding="utf-8")
            atomic_write_text(path, "new\n")
            self.assertEqual(path.read_text(encoding="utf-8"), "new\n")
            self.assertEqual(list(path.parent.glob("*.tmp")), [])

    def test_bytes_write_is_exact(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.bin"
            payload = bytes(range(256))
            atomic_write_bytes(path, payload)
            self.assertEqual(path.read_bytes(), payload)

    def test_concurrent_calls_use_distinct_temporary_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "shared.json"
            seen = []
            real_mkstemp = tempfile.mkstemp

            def recording_mkstemp(*args, **kwargs):
                result = real_mkstemp(*args, **kwargs)
                seen.append(result[1])
                return result

            with patch("durable_io_v01.tempfile.mkstemp", side_effect=recording_mkstemp):
                with ThreadPoolExecutor(max_workers=2) as pool:
                    futures = [
                        pool.submit(atomic_write_text, path, "first"),
                        pool.submit(atomic_write_text, path, "second"),
                    ]
                    for future in futures:
                        future.result()
            self.assertEqual(len(seen), 2)
            self.assertEqual(len(set(seen)), 2)
            self.assertIn(path.read_text(encoding="utf-8"), {"first", "second"})

    def test_success_fsyncs_file_and_parent_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            real_fsync = os.fsync
            calls = []

            def recording_fsync(fd):
                calls.append(fd)
                return real_fsync(fd)

            with patch("durable_io_v01.os.fsync", side_effect=recording_fsync):
                atomic_write_text(path, "durable")
            self.assertEqual(len(calls), 2, "file and containing directory must both be fsynced")

    def test_invalid_payload_types_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state"
            with self.assertRaises(TypeError):
                atomic_write_bytes(path, "not bytes")
            with self.assertRaises(TypeError):
                atomic_write_text(path, b"not text")
            self.assertFalse(path.exists())

    def test_fsync_failure_does_not_publish_partial_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            path.write_text("old", encoding="utf-8")
            with patch("durable_io_v01.os.fsync", side_effect=OSError("disk failure")):
                with self.assertRaises(OSError):
                    atomic_write_text(path, "new")
            # File fsync failed before os.replace, so old target remains intact.
            self.assertEqual(path.read_text(encoding="utf-8"), "old")


if __name__ == "__main__":
    unittest.main(verbosity=2)
