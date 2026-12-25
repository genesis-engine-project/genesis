#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import io
import json
import tarfile
import tempfile
import subprocess
import unittest
from unittest.mock import patch
from source_dependency_graph_v01 import analyze_python_sources, _download_archive, _scan_repository, load_repository_manifest, DiscoveryError


class SourceDependencyGraphTests(unittest.TestCase):
    def test_pinned_repository_manifest_is_validated_and_hashed(self):
        manifest = {"schema": "genesis.source-repository-list", "owner": "rtynbirf",
                    "captured_at": "2026-12-23", "repository_count": 1,
                    "repositories": [{"repository": "rtynbirf/example",
                                      "default_branch": "main", "visibility": "public"}]}
        with tempfile.TemporaryDirectory() as tmp:
            path = __import__("pathlib").Path(tmp) / "repos.json"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            repos, digest, captured = load_repository_manifest(path, "rtynbirf")
        self.assertEqual(len(repos), 1)
        self.assertEqual(len(digest), 64)
        self.assertEqual(captured, "2026-12-23")

    def test_repository_manifest_rejects_private_or_foreign_entries(self):
        manifest = {"schema": "genesis.source-repository-list", "owner": "rtynbirf",
                    "repository_count": 1, "repositories": [{"repository": "other/private",
                    "default_branch": "main", "visibility": "private"}]}
        with tempfile.TemporaryDirectory() as tmp:
            path = __import__("pathlib").Path(tmp) / "repos.json"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaises(DiscoveryError):
                load_repository_manifest(path, "rtynbirf")
    @patch("source_dependency_graph_v01._download_archive")
    @patch("source_dependency_graph_v01.subprocess.run")
    def test_scanner_uses_pinned_manifest_repository_field(self, mocked_git, mocked_download):
        sha = "a" * 40
        mocked_git.return_value = subprocess.CompletedProcess([], 0, stdout=f"{sha}\trefs/heads/main\n", stderr="")
        def write_archive(url, destination, *, max_bytes):
            payload = b"def hello():\n    return 1\n"
            info = tarfile.TarInfo("example-main/main.py")
            info.size = len(payload)
            with tarfile.open(fileobj=destination, mode="w:gz") as archive:
                archive.addfile(info, io.BytesIO(payload))
            destination.seek(0, 2)
            size = destination.tell()
            destination.seek(0)
            return size
        mocked_download.side_effect = write_archive
        result = _scan_repository({"repository": "rtynbirf/example", "default_branch": "main"}, None)
        self.assertEqual(result["repository"], "rtynbirf/example")
        self.assertEqual(result["head_sha"], sha)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["python_file_count"], 1)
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

    @patch("source_dependency_graph_v01.urllib.request.urlopen")
    def test_archive_download_streams_to_file(self, mocked_open):
        class Response:
            headers = {}
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def __init__(self): self.parts = [b"archive", b"-bytes", b""]
            def read(self, size): return self.parts.pop(0)
        mocked_open.return_value = Response()
        with tempfile.TemporaryFile() as output:
            size = _download_archive("https://codeload.github.com/example/repo/tar.gz/sha", output, max_bytes=32)
            self.assertEqual(size, 13)
            self.assertEqual(output.read(), b"archive-bytes")

    @patch("source_dependency_graph_v01.urllib.request.urlopen")
    def test_archive_limit_is_enforced_during_streaming(self, mocked_open):
        class Response:
            headers = {}
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, size): return b"too-large"
        mocked_open.return_value = Response()
        with tempfile.TemporaryFile() as output:
            with self.assertRaises(DiscoveryError):
                _download_archive("https://codeload.github.com/example/repo/tar.gz/sha", output, max_bytes=3)
    def test_from_import_resolves_tracked_absolute_and_relative_submodules(self):
        files = {
            "package/__init__.py": b"",
            "package/submodule.py": b"def build():\n    return 1\n",
            "package/sibling.py": b"VALUE = 1\n",
            "package/consumer.py": (
                b"from package import submodule\n"
                b"from . import sibling\n"
                b"def run():\n    return submodule.build() + sibling.VALUE\n"
            ),
        }
        result = analyze_python_sources(files)
        edges = {(edge["source"], edge["target_module"])
                 for edge in result["internal_import_edges"]}
        self.assertIn(("package/consumer.py", "package.submodule"), edges)
        self.assertIn(("package/consumer.py", "package.sibling"), edges)
        self.assertNotIn(
            ("package/consumer.py", "package.consumer"),
            edges,
        )

    def test_from_import_does_not_falsely_resolve_missing_nested_module_to_root(self):
        files = {
            "package/__init__.py": b"",
            "package/consumer.py": b"from package.missing import thing\n",
        }
        result = analyze_python_sources(files)
        edges = result["internal_import_edges"]
        self.assertEqual(edges, [])
        self.assertEqual(result["external_or_unresolved_import_count"], 1)
        self.assertEqual(
            result["external_or_unresolved_imports"][0]["module"],
            "package.missing",
        )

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


class MainExitContractTests(unittest.TestCase):
    def _run_main(self, payload):
        import sys
        from pathlib import Path
        payload = dict(payload)
        payload.setdefault("python_file_count", 0)
        payload.setdefault("internal_import_edge_count", 0)
        payload.setdefault("same_file_call_edge_count", 0)
        payload.setdefault("external_or_unresolved_import_count", 0)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            manifest = Path(directory) / "manifest.json"
            manifest.write_text("{}", encoding="utf-8")
            argv = ["source_dependency_graph_v01.py", "--output", str(output),
                    "--manifest", str(manifest)]
            with patch.object(sys, "argv", argv), patch(
                "source_dependency_graph_v01.run_discovery", return_value=payload
            ):
                code = __import__("source_dependency_graph_v01").main()
            self.assertTrue(output.exists(), "evidence report must be written on non-PASS")
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), payload)
            return code

    def test_all_pass_returns_zero(self):
        payload = {"status": "PASS", "repository_count": 2,
                   "repository_status_counts": {"PASS": 2, "PARTIAL": 0, "UNKNOWN": 0, "FAIL": 0}}
        self.assertEqual(self._run_main(payload), 0)

    def test_mixed_pass_and_unknown_returns_nonzero(self):
        payload = {"status": "PARTIAL", "repository_count": 2,
                   "repository_status_counts": {"PASS": 1, "PARTIAL": 0, "UNKNOWN": 1, "FAIL": 0}}
        self.assertEqual(self._run_main(payload), 1)

    def test_mixed_pass_and_partial_returns_nonzero(self):
        payload = {"status": "PARTIAL", "repository_count": 2,
                   "repository_status_counts": {"PASS": 1, "PARTIAL": 1, "UNKNOWN": 0, "FAIL": 0}}
        self.assertEqual(self._run_main(payload), 1)

    def test_all_unknown_returns_nonzero(self):
        payload = {"status": "PARTIAL", "repository_count": 2,
                   "repository_status_counts": {"PASS": 0, "PARTIAL": 0, "UNKNOWN": 2, "FAIL": 0}}
        self.assertEqual(self._run_main(payload), 1)

    def test_empty_inventory_cannot_claim_success(self):
        payload = {"status": "PASS", "repository_count": 0,
                   "repository_status_counts": {"PASS": 0, "PARTIAL": 0, "UNKNOWN": 0, "FAIL": 0}}
        self.assertEqual(self._run_main(payload), 1)
