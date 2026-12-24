"""Tests for tools/validate_audit_sections.py (H2 numbering guard)."""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "tools"))
import validate_audit_sections as vas


class ValidateAuditSectionsTests(unittest.TestCase):
    def _tmp(self, text: str) -> str:
        handle = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
        handle.write(text)
        handle.close()
        self.addCleanup(Path(handle.name).unlink)
        return handle.name

    def test_ok_file_passes(self):
        text = "# title\n\n## 1. Alpha\n\n## 2. Beta\n"
        self.assertEqual(vas.main(["prog", self._tmp(text)]), 0)

    def test_duplicate_h2_numbers_fail_closed(self):
        text = "## 1. Alpha\n\n## 2. Beta\n\n## 1. Gamma\n"
        with io.StringIO() as out:
            with redirect_stdout(out):
                code = vas.main(["prog", self._tmp(text)])
            self.assertEqual(code, 1)
            self.assertIn("## 1.", out.getvalue())

    def test_missing_file_fails_closed(self):
        self.assertEqual(vas.main(["prog", "/nonexistent/AUDIT.md"]), 1)

    def test_h2_numbers_extracts_numbered_only(self):
        text = "## 15. X\n## Intro\n### 15.1. Y\n## 16. Z\n"
        self.assertEqual(vas.h2_numbers(text), [15, 16])

    def test_duplicates_counts_and_filters(self):
        self.assertEqual(vas.duplicates([1, 2, 2, 3, 3, 3]), {2: 2, 3: 3})
        self.assertEqual(vas.duplicates([1, 2, 3]), {})


if __name__ == "__main__":
    unittest.main()
