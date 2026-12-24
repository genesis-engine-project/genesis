"""Тесты Audit Reconciliation Tool v0.1 (F-33 / §18.7 PR #94)."""

import os
import subprocess
import sys
import tempfile
import unittest

TOOL = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "tools", "audit_reconciliation_v01.py"
)


def run_tool(text: str):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(text)
        path = f.name
    try:
        proc = subprocess.run(
            [sys.executable, TOOL, path], capture_output=True, text=True, check=False
        )
    finally:
        os.unlink(path)
    return proc.returncode, proc.stdout


CLEAN = """# Единый аудит

## 1. Раздел

| A | B |
|---|---|
| 1 | 2 |

### 1.1 Подраздел

Текст.
"""


class TestCleanDocument(unittest.TestCase):
    def test_clean_document_passes(self):
        code, out = run_tool(CLEAN)
        self.assertEqual(code, 0, out)
        self.assertIn("PASS", out)

    def test_no_errors_on_clean(self):
        code, out = run_tool(CLEAN)
        self.assertNotIn("ERROR:", out)


class TestDuplicateNumbering(unittest.TestCase):
    def test_duplicate_section_detected(self):
        doc = CLEAN.replace("### 1.1 Подраздел", "### 1.1 Подраздел") + "\n### 1.1 Дубль\n"
        code, out = run_tool(doc)
        self.assertEqual(code, 1, out)
        self.assertIn("дубликат нумерации секции §1.1", out)

    def test_second_duplicate_counts_lines(self):
        doc = "## 2. Один\n\n## 2. Два\n"
        code, out = run_tool(doc)
        self.assertEqual(code, 1)
        self.assertIn("§2", out)


class TestTableIntegrity(unittest.TestCase):
    def test_broken_separator_detected(self):
        doc = "# А\n\n## 1. X\n\n| A | B |\n|---||\n| 1 | 2 |\n"
        code, out = run_tool(doc)
        self.assertEqual(code, 1, out)
        self.assertIn("слипшийся сепаратор", out)

    def test_row_cell_mismatch_detected(self):
        doc = "# А\n\n## 1. X\n\n| A | B |\n|---|---|\n| 1 |\n"
        code, out = run_tool(doc)
        self.assertEqual(code, 1, out)
        self.assertIn("строка таблицы (1 ячеек)", out)

    def test_separator_header_mismatch_detected(self):
        doc = "# А\n\n## 1. X\n\n| A | B | C |\n|---|---|\n| 1 | 2 | 3 |\n"
        code, out = run_tool(doc)
        self.assertEqual(code, 1, out)
        self.assertIn("сепаратор (2 ячеек) не совпадает с заголовком (3)", out)


class TestHeadings(unittest.TestCase):
    def test_missing_h1_detected(self):
        code, out = run_tool("## 1. Без H1\n")
        self.assertEqual(code, 1)
        self.assertIn("отсутствует заголовок H1", out)

    def test_multiple_h1_detected(self):
        code, out = run_tool("# Один\n\n# Два\n")
        self.assertEqual(code, 1)
        self.assertIn("более одного H1", out)


class TestPlaceholders(unittest.TestCase):
    def test_placeholder_warns_without_failure(self):
        doc = CLEAN + "\nTODO: уточнить\n"
        code, out = run_tool(doc)
        self.assertEqual(code, 0, out)
        self.assertIn("WARN", out)
        self.assertIn("TODO", out)


class TestEscapedPipes(unittest.TestCase):
    def test_escaped_pipe_inside_row_passes(self):
        doc = "# А\n\n## 1. X\n\n| A | B |\n|---|---|\n| x `a\\|b` | 2 |\n"
        code, out = run_tool(doc)
        self.assertEqual(code, 0, out)
        self.assertNotIn("строка таблицы", out)


class TestCli(unittest.TestCase):
    def test_missing_file_exit_nonzero(self):
        proc = subprocess.run(
            [sys.executable, TOOL, "/nonexistent/audit.md"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 1)
        self.assertIn("ERROR:", proc.stdout)

    def test_no_args_usage_exit_2(self):
        proc = subprocess.run(
            [sys.executable, TOOL], capture_output=True, text=True, check=False
        )
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
