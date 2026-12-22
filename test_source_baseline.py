"""Validate the immutable 92-repository source baseline without contacting sources."""
from pathlib import Path
import re
import unittest

BASELINE = Path(__file__).parent / "docs/migration/SOURCE_BASELINE.md"
ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*`([^\`]+)`\s*\|\s*([^|]+)\s*\|\s*`([0-9a-f]{40})`\s*\|", re.M)


def parse_baseline(text):
    return [(int(n), name, branch.strip(), sha) for n, name, branch, sha in ROW.findall(text)]


class SourceBaselineTests(unittest.TestCase):
    def test_baseline_contains_92_unique_pinned_repositories(self):
        rows = parse_baseline(BASELINE.read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 92)
        self.assertEqual([r[0] for r in rows], list(range(1, 93)))
        self.assertEqual(len({r[1] for r in rows}), 92)
        self.assertTrue(all(r[2] and len(r[3]) == 40 for r in rows))

    def test_genesis_v05_source_is_preserved_in_baseline(self):
        rows = parse_baseline(BASELINE.read_text(encoding="utf-8"))
        self.assertIn(("genesis-v05", "main"), {(r[1], r[2]) for r in rows})

    def test_baseline_explicitly_forbids_mutating_source_account(self):
        text = BASELINE.read_text(encoding="utf-8").lower()
        self.assertIn("rtynbirf", text)
        self.assertIn("остаётся нетронутым архивом", text)


if __name__ == "__main__":
    unittest.main()
