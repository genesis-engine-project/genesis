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

    def test_ci_watches_normative_sources_on_push_and_pull_request(self):
        workflow = (ROOT / ".github/workflows/integrity-contracts.yml").read_text(encoding="utf-8")
        push = workflow.split("  pull_request:", 1)[0]
        pull_request = workflow.split("  pull_request:", 1)[1].split("  workflow_dispatch:", 1)[0]
        required = (
            "test_integrity_law_document.py",
            "docs/principles/LAW_OF_INTEGRITY_PRESERVATION_v1.0.md",
            "docs/principles/INTEGRITY_LAW_COVERAGE_MAP_2026-12-22.md",
            "GENESIS_CONSTITUTION.md",
            "independent_witness_v01.py",
            "test_independent_witness_v01.py",
            "docs/provenance/witness.md",
        )
        for path in required:
            self.assertIn(path, push)

        # The integrity-contracts job is a required ruleset context. A
        # workflow-level pull_request path filter can suppress that context
        # entirely for unrelated PRs and leave the merge gate unresolved.
        # Either watch the required sources explicitly or trigger on every PR.
        if "    paths:" in pull_request:
            for path in required:
                self.assertIn(path, pull_request)
        else:
            self.assertNotIn("    paths:", pull_request)
            self.assertTrue(pull_request.strip())

        self.assertIn("python -m unittest -v test_integrity_law_document", workflow)
        self.assertIn("python -m unittest -v test_independent_witness_v01", workflow)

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
