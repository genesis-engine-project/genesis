#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.source_capability_discovery import build_discovery, write_discovery, build_code_graph


class SourceCapabilityDiscoveryTests(unittest.TestCase):
    def test_path_signals_are_separate_from_functional_proof(self):
        records = [
            {
                "repository": {"full_name": "rtynbirf/runtime-a", "default_branch": "main",
                    "license_spdx": "MIT"},
                "default_branch_head": {"sha": "a" * 40},
                "tree": {"tree_sha": "b" * 40, "entry_count": 4, "truncated": False,
                    "dependency_manifests": ["pyproject.toml"], "submodules": [],
                    "entries": [
                        {"path": "README.md"}, {"path": "AGENTS.md"},
                        {"path": "src/runtime_executor.py", "type": "blob", "sha": "1" * 40},
                        {"path": "schemas/intent.schema.json", "type": "blob", "sha": "2" * 40},
                    ]},
                "capture_status": "PASS",
            },
            {
                "repository": {"full_name": "rtynbirf/docs-only", "default_branch": "main",
                    "license_spdx": None},
                "default_branch_head": {"sha": "c" * 40},
                "tree": {"tree_sha": "d" * 40, "entry_count": 1, "truncated": False,
                    "dependency_manifests": [], "submodules": [],
                    "entries": [{"path": "docs/runtime-overview.md"}]},
                "capture_status": "PASS",
            },
            {
                "repository": {"full_name": "rtynbirf/runtime-b", "default_branch": "main",
                    "license_spdx": "MIT"},
                "default_branch_head": {"sha": "e" * 40},
                "tree": {"tree_sha": "f" * 40, "entry_count": 1, "truncated": False,
                    "dependency_manifests": [], "submodules": [],
                    "entries": [{"path": "src/runtime.py", "type": "blob", "sha": "1" * 40}]},
                "capture_status": "PASS",
            },
        ]
        result = build_discovery(records)
        self.assertEqual(result["source_repository_count"], 3)
        self.assertEqual(result["status"], "PARTIAL")
        repo_index = {item["repository"]: item for item in result["repositories"]}
        self.assertFalse(repo_index["rtynbirf/docs-only"]["root_readme_present"])
        self.assertTrue(repo_index["rtynbirf/runtime-a"]["root_agents_present"])
        runtime_candidates = result["domain_candidates"]["runtime"]
        self.assertEqual(runtime_candidates[0]["repository"], "rtynbirf/runtime-a")
        self.assertEqual(result["domain_candidates"]["intent"][0]["repository"], "rtynbirf/runtime-a")
        runtime_signal = repo_index["rtynbirf/runtime-a"]["path_signals"]["runtime"]
        self.assertEqual(runtime_signal["shared_blob_count"], 1)
        self.assertEqual(runtime_signal["unique_blob_count"], 0)
        self.assertIn("path matches do not prove code behavior or executable entry points", result["not_proven"])

    def test_bounded_python_static_graph_records_imports_calls_and_hashes(self):
        import base64
        source = "import json\n\ndef helper():\n    return 1\n\ndef run():\n    return helper()\n"
        encoded = base64.b64encode(source.encode("utf-8")).decode("ascii")
        records = [{
            "repository": {"full_name": "rtynbirf/sample"},
            "default_branch_head": {"sha": "a" * 40},
            "tree": {"entries": [
                {"path": "src/engine.py", "type": "blob", "sha": "b" * 40},
            ]},
        }]
        def fake_get(path, token):
            self.assertEqual(path, "/repos/rtynbirf/sample/git/blobs/" + "b" * 40)
            return {"encoding": "base64", "content": encoded}
        graph = build_code_graph(records, "test-token", get=fake_get, max_files_per_repo=1)
        self.assertEqual(graph["repository_count"], 1)
        file_record = graph["repositories"][0]["files"][0]
        self.assertEqual(file_record["imports"], ["json"])
        self.assertIn("run", file_record["functions"])
        self.assertEqual(file_record["call_edges"], [{"from": "run", "to": "helper", "kind": "intra_file_call"}])
        self.assertEqual(len(file_record["sha256"]), 64)
        self.assertEqual(graph["status"], "PARTIAL")

    def test_discovery_outputs_are_machine_readable(self):
        discovery = build_discovery([{
            "repository": {"full_name": "rtynbirf/sample", "default_branch": "main",
                "license_spdx": "MIT"},
            "default_branch_head": {"sha": "a" * 40},
            "tree": {"tree_sha": "b" * 40, "entry_count": 1, "truncated": False,
                "dependency_manifests": [], "submodules": [],
                "entries": [{"path": "worker.py"}]},
            "capture_status": "PASS",
        }])
        with tempfile.TemporaryDirectory() as tmp:
            write_discovery(discovery, Path(tmp))
            parsed = json.loads((Path(tmp) / "source_capability_candidates.json").read_text())
            self.assertEqual(parsed["source_repository_count"], 1)
            self.assertTrue((Path(tmp) / "source_capability_discovery.md").is_file())

    def test_direct_script_mode_imports_sibling_audit_module(self):
        script = Path(__file__).parent / "tools/source_capability_discovery.py"
        completed = subprocess.run(
            [sys.executable, str(script), "--help"],
            capture_output=True, text=True, timeout=15, check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("usage:", completed.stdout.lower())


if __name__ == "__main__":
    unittest.main()
