#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Packaging metadata contract (F-01, AUDIT.md §11/§12).

The pyproject.toml is metadata-only by design (flat-root module packaging is
tracked as F-15). This contract keeps the published metadata honest: version
stays 0.5.x until the first Release (F-06), the Python floor matches the
language features actually used, and the COMMONS pin must be the same
MI-007-inspected commit everywhere it is declared.
"""
import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class PackagingMetadataTests(unittest.TestCase):
    def test_pyproject_is_valid_and_declares_core_metadata(self):
        data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        project = data["project"]
        self.assertEqual(project["name"], "genesis-engine")
        self.assertTrue(project["version"].startswith("0.5."))
        self.assertEqual(project["requires-python"], ">=3.10")
        self.assertEqual(project["license"]["text"], "MIT")
        # Metadata-only by design until F-15 (src-layout migration).
        self.assertEqual(data["tool"]["setuptools"]["py-modules"], [])
        self.assertEqual(data["tool"]["setuptools"]["packages"], [])

    def test_commons_pin_is_identical_in_every_declaration(self):
        # Single source of truth: the MI-007 inspected commit of the
        # single-owned planner must be identical in pyproject.toml and in the
        # COMMONS requirements include.
        pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        commons_req = (ROOT / "AAPS/integrations/commons-requirements.txt").read_text(encoding="utf-8")
        pins = set(re.findall(r"rtynbirf/commons(?:\.git)?@([0-9a-f]{40})", pyproject))
        pins |= set(re.findall(r"rtynbirf/commons(?:\.git)?@([0-9a-f]{40})", commons_req))
        self.assertEqual(len(pins), 1, f"COMMONS pins diverge: {sorted(pins)}")

    def test_requirements_and_pyproject_media_pins_agree(self):
        pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8")
        for package in ("numpy", "Pillow"):
            self.assertIn(package, pyproject, f"{package} missing from pyproject.toml")
            self.assertIn(package, requirements, f"{package} missing from requirements.txt")


if __name__ == "__main__":
    unittest.main()
