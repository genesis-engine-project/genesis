#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from tools.source_account_audit import (
    AuditError, classify_error, pages, run_audit, summarize_tree, write_outputs,
    audit_repository,
)

TREE_SHA = "b" * 40
COMMIT_SHA = "a" * 40


class SourceAccountAuditTests(unittest.TestCase):
    def test_pages_collects_all_pages(self):
        def fake_get(path, token):
            if "page=1" in path:
                return [{"name": "one"}, {"name": "two"}]
            return [{"name": "three"}]
        with patch("tools.source_account_audit.PER_PAGE", 2):
            result = pages("/repos", "fake", get=fake_get)
        self.assertEqual([x["name"] for x in result], ["one", "two", "three"])

    def test_tree_summary_records_manifests_submodules_and_lfs_marker(self):
        result = summarize_tree({
            "sha": TREE_SHA, "truncated": False,
            "tree": [
                {"path": "pyproject.toml", "mode": "100644", "type": "blob", "sha": "1" * 40, "size": 20},
                {"path": ".gitmodules", "mode": "100644", "type": "blob", "sha": "2" * 40, "size": 10},
                {"path": ".gitattributes", "mode": "100644", "type": "blob", "sha": "3" * 40, "size": 10},
                {"path": "vendor/sub", "mode": "160000", "type": "commit", "sha": "4" * 40},
            ],
        })
        self.assertEqual(result["dependency_manifests"], ["pyproject.toml"])
        self.assertTrue(result["gitmodules_present"])
        self.assertTrue(result["gitattributes_present"])
        self.assertEqual(result["submodules"][0]["path"], "vendor/sub")

    def test_truncated_tree_is_explicit(self):
        result = summarize_tree({"sha": TREE_SHA, "truncated": True, "tree": []})
        self.assertTrue(result["truncated"])

    def test_http_errors_keep_absent_separate_from_unavailable(self):
        self.assertEqual(classify_error(AuditError("GitHub API HTTP 404: not found")), "ABSENT")
        self.assertEqual(classify_error(AuditError("GitHub API HTTP 403: forbidden")), "UNAVAILABLE")
        self.assertEqual(classify_error(AuditError("GitHub API unavailable: TimeoutError")), "UNKNOWN")

    def test_repository_audit_captures_read_only_dimensions(self):
        metadata = {
            "id": 1, "full_name": "rtynbirf/sample", "visibility": "public",
            "private": False, "archived": False, "fork": False,
            "default_branch": "main", "created_at": "2020-01-01T00:00:00Z",
            "updated_at": "2026-12-22T00:00:00Z", "pushed_at": "2026-12-22T00:00:00Z",
            "size": 42, "language": "Python", "license": {"spdx_id": "MIT"},
            "html_url": "https://github.com/rtynbirf/sample", "topics": [],
        }
        def fake_get(path, token):
            if path.endswith("/commits/main"):
                return {"sha": COMMIT_SHA, "commit": {
                    "committer": {"date": "2026-12-22T00:00:00Z"},
                    "tree": {"sha": TREE_SHA}, "message": "baseline",
                    "verification": {"verified": True},
                }}
            if path.endswith("/branches?per_page=100&page=1"):
                return [{"name": "main", "commit": {"sha": COMMIT_SHA}}]
            if path.endswith("/tags?per_page=100&page=1"):
                return []
            if path.endswith("/releases?per_page=100&page=1"):
                return []
            if path.endswith("/actions/workflows?per_page=100&page=1"):
                return {"workflows": [{"id": 1, "name": "CI", "path": ".github/workflows/ci.yml"}]}
            if path.endswith("/actions/runs?per_page=10"):
                return {"total_count": 1, "workflow_runs": [{
                    "id": 9, "name": "CI", "event": "push", "status": "completed",
                    "conclusion": "success", "head_sha": COMMIT_SHA,
                    "created_at": "2026-12-22T00:00:00Z", "html_url": "https://example.test/run/9",
                }]}
            if path.endswith("/git/trees/" + TREE_SHA + "?recursive=1"):
                return {"sha": TREE_SHA, "truncated": False, "tree": [
                    {"path": "README.md", "mode": "100644", "type": "blob", "sha": "5" * 40, "size": 10}
                ]}
            raise AssertionError("unexpected API path: " + path)

        record = audit_repository(metadata, "fake-token", get=fake_get)
        self.assertEqual(record["capture_status"], "PASS")
        self.assertEqual(record["default_branch_head"]["sha"], COMMIT_SHA)
        self.assertEqual(record["tree"]["entry_count"], 1)
        self.assertTrue(record["read_only"])
        self.assertEqual(record["secret_scanning"]["status"], "NOT_RUN")

    def test_outputs_are_machine_readable_and_scope_remains_partial(self):
        record = {
            "repository": {
                "full_name": "rtynbirf/sample", "default_branch": "main",
                "license_spdx": "MIT",
            },
            "capture_status": "PASS",
            "default_branch_head": {"sha": COMMIT_SHA},
            "branches": {"items": [{"name": "main"}]},
            "tags": {"items": []}, "releases": {"items": []},
            "workflows": {"items": []}, "recent_actions_runs": {"items": []},
            "tree": {"tree_sha": TREE_SHA, "entry_count": 1, "truncated": False},
        }
        with tempfile.TemporaryDirectory() as tmp:
            summary = write_outputs([record], Path(tmp), "rtynbirf")
            self.assertEqual(summary["capture_status"], "PARTIAL")
            self.assertTrue((Path(tmp) / "source_account_manifest.json").is_file())
            self.assertTrue((Path(tmp) / "source_repository_ledger.jsonl").is_file())
            self.assertTrue((Path(tmp) / "source_tree_manifest.jsonl").is_file())
            parsed = json.loads((Path(tmp) / "source_account_manifest.json").read_text())
            self.assertEqual(parsed["repository_count"], 1)

    def test_full_audit_requires_ephemeral_github_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "GITHUB_TOKEN"):
                run_audit("rtynbirf", "", Path(tmp))


if __name__ == "__main__":
    unittest.main()
