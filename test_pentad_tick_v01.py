import contextlib
import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent / "pentad"))
import pentad  # noqa: E402


class TickFailClosed(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = str(Path(tmp.name) / "ledger.jsonl")
        pentad.append(self.path, {"type": "наблюдение", "src": "u", "data": {"x": 1}})

    def tick(self, **observe):
        with mock.patch.object(pentad, "observe", **observe), \
                contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            return pentad.tick(self.path, "u", None)

    def test_tampered_ledger_is_not_extended(self):
        entry = json.loads(Path(self.path).read_text(encoding="utf-8"))
        entry["data"] = {"x": 9}
        Path(self.path).write_text(json.dumps(entry) + "\n", encoding="utf-8")
        before = Path(self.path).read_bytes()
        self.assertEqual(self.tick(return_value={"x": 2}), 1)
        self.assertEqual(Path(self.path).read_bytes(), before)

    def test_network_error_has_own_code(self):
        self.assertEqual(self.tick(side_effect=urllib.error.URLError("down")), 3)

    def test_normal_codes_unchanged(self):
        self.assertEqual(self.tick(return_value={"x": 1}), 0)
        self.assertEqual(self.tick(return_value={"x": 2}), 2)


if __name__ == "__main__":
    unittest.main()
