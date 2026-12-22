#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from pathlib import Path

from validate_source_baseline import validate_source_baseline

FIXTURE = """# SOURCE BASELINE
- Source: `rtynbirf`
- Target: `genesis-engine-project/genesis`
| # | Repository | Branch | HEAD SHA | Last push | Size KB | Language |
|---|---|---|---|---|---:|---|
| 1 | `alpha` | main | `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | 2026-12-22 | 10 | Python |
| 2 | `beta` | main | `bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb` | 2026-12-22 | 20 | Rust |
Уточнение полноты baseline: non-default branches, tags and releases not yet inventoried.
"""


class SourceBaselineValidatorTests(unittest.TestCase):
    def test_current_source_baseline_has_92_unique_default_heads(self):
        text = Path("docs/migration/SOURCE_BASELINE.md").read_text(encoding="utf-8")
        result = validate_source_baseline(text, expected_count=92)
        self.assertEqual(result["structural_status"], "PASS")
        self.assertEqual(result["observed_count"], 92)
        self.assertEqual(result["unique_repositories"], 92)
        self.assertEqual(result["scope_status"], "PARTIAL")
        self.assertIn("tags and releases", result["not_proven"])

    def test_valid_fixture_is_structurally_valid_but_scope_partial(self):
        result = validate_source_baseline(FIXTURE, expected_count=2)
        self.assertEqual(result["structural_status"], "PASS")
        self.assertEqual(result["scope_status"], "PARTIAL")

    def test_wrong_expected_count_fails(self):
        result = validate_source_baseline(FIXTURE, expected_count=3)
        self.assertEqual(result["structural_status"], "FAIL")
        self.assertTrue(any("expected 3 rows" in item for item in result["errors"]))

    def test_duplicate_names_fail(self):
        duplicate = FIXTURE.replace("`beta`", "`alpha`")
        result = validate_source_baseline(duplicate, expected_count=2)
        self.assertEqual(result["structural_status"], "FAIL")
        self.assertIn("repository names must be unique", result["errors"])

    def test_invalid_sha_row_fails(self):
        malformed = FIXTURE.replace("b" * 40, "not-a-sha")
        result = validate_source_baseline(malformed, expected_count=2)
        self.assertEqual(result["structural_status"], "FAIL")
        self.assertTrue(any("malformed repository row" in item for item in result["errors"]))

    def test_missing_source_owner_or_target_fails(self):
        with self.assertRaisesRegex(ValueError, "source owner"):
            validate_source_baseline("# no baseline", expected_count=1)


if __name__ == "__main__":
    unittest.main()
