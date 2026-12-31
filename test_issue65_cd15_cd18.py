"""Regressions for CD-15 and the truncation half of CD-18 (issue #65)."""
import tempfile
import unittest
from pathlib import Path

from genesis_core_v09 import execute_genesis


class ExistingJournalTests(unittest.TestCase):
    def test_existing_journal_is_blocked_and_left_untouched(self):
        with tempfile.TemporaryDirectory() as d:
            journal = Path(d) / "run.jsonl"
            journal.write_text("earlier run\n", encoding="utf-8")
            result = execute_genesis(
                {}, None, None, decree=None, decree_policy=None,
                decree_signature_verifier=None, authority_decision=None,
                authority_policy=None, authority_signature_verifier=None,
                journal_path=journal)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertEqual(result["reason"], "journal_path_exists")
            self.assertEqual(journal.read_text(encoding="utf-8"), "earlier run\n")


if __name__ == "__main__":
    unittest.main()
