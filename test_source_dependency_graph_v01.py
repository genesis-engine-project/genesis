#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from source_dependency_graph_v01 import analyze_python_sources


class SourceDependencyGraphTests(unittest.TestCase):
    def test_internal_absolute_and_relative_imports_are_resolved(self):
        files = {
            "pkg/__init__.py": b"",
            "pkg/core.py": b"def build():\n    return helper()\n\ndef helper():\n    return 1\n",
            "pkg/worker.py": b"from .core import build\nimport pkg.core\n\ndef run():\n    return build()\n",
        }
        result = analyze_python_sources(files)
        self.assertEqual(result["parsed_python_file_count"], 3)
        self.assertGreaterEqual(result["internal_import_edge_count"], 2)
        self.assertGreaterEqual(result["same_file_call_edge_count"], 1)

    def test_external_imports_remain_explicitly_unresolved(self):
        result = analyze_python_sources({"main.py": b"import requests\nfrom pathlib import Path\n"})
        self.assertEqual(result["external_or_unresolved_import_count"], 2)
        self.assertEqual(result["internal_import_edge_count"], 0)

    def test_syntax_error_is_preserved_as_parse_error(self):
        result = analyze_python_sources({"broken.py": b"def broken(:\n"})
        self.assertEqual(result["parsed_python_file_count"], 0)
        self.assertEqual(result["parse_errors"][0]["reason"], "parse_error:SyntaxError")

    def test_oversized_file_is_not_silently_parsed(self):
        from source_dependency_graph_v01 import MAX_SINGLE_FILE_BYTES
        result = analyze_python_sources({"large.py": b"x" * (MAX_SINGLE_FILE_BYTES + 1)})
        self.assertEqual(result["parsed_python_file_count"], 0)
        self.assertEqual(result["parse_errors"][0]["reason"], "file_size_limit")

    def test_same_file_call_edges_only_claim_resolved_symbols(self):
        result = analyze_python_sources({"module.py": b"def outer():\n    inner()\n\ndef inner():\n    return 1\n"})
        self.assertEqual(result["same_file_call_edge_count"], 1)
        self.assertEqual(result["same_file_call_edges"][0]["callee"], "inner")
        self.assertEqual(result["same_file_call_edges"][0]["resolution"], "same_file_symbol_match")


if __name__ == "__main__":
    unittest.main()
