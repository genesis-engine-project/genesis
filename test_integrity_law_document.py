#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Structural presence checks for Law of Integrity Preservation v1.0."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent


class IntegrityLawDocumentTests(unittest.TestCase):
    def test_law_document_present_with_required_sections(self):
        path = ROOT / "docs/principles/LAW_OF_INTEGRITY_PRESERVATION_v1.0.md"
        self.assertTrue(path.is_file())
        text = path.read_text(encoding="utf-8")
        for marker in (
            "LAW-INTEGRITY-1.0.0",
            "Целостность",
            "Идентичность",
            "Преемственность",
            "PRESERVED",
            "VIOLATED",
            "UNKNOWN",
            "ESTABLISHED",
            "NOT_ESTABLISHED",
            "означает сохранения целостности прежней системы",
        ):
            self.assertIn(marker, text)

    def test_coverage_map_and_constitution_link(self):
        cmap = ROOT / "docs/principles/INTEGRITY_LAW_COVERAGE_MAP_2026-12-22.md"
        self.assertTrue(cmap.is_file())
        const = (ROOT / "GENESIS_CONSTITUTION.md").read_text(encoding="utf-8")
        self.assertIn("LAW_OF_INTEGRITY_PRESERVATION_v1.0.md", const)
        self.assertIn("three independent", const.lower())
        self.assertIn("Before each material transformation", const)
        self.assertIn("criteria version/timeline", const)
        self.assertIn("Never reclassify a violation", const)
        self.assertIn("counterexamples", const)


if __name__ == "__main__":
    unittest.main()
