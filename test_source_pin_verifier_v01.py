#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from source_pin_verifier_v01 import verify_source_pins

REPO = "example/source"
COMMIT = "a" * 40
TREE = "b" * 40
BLOB_LICENSE = "c" * 40
BLOB_CODE = "d" * 40


def fixture():
    return {"records": [{
        "id": "SRC-001", "source_repository": REPO, "source_commit": COMMIT,
        "license": {"path": "LICENSE", "blob_sha": BLOB_LICENSE},
        "evidence": [{"path": "src/worker.py", "blob_sha": BLOB_CODE}],
    }]}


class SourcePinVerifierTests(unittest.TestCase):
    def make_fetcher(self, *, tree=None, truncated=False, commit_ok=True):
        calls = []
        def fetch(url):
            calls.append(url)
            if "/git/commits/" in url:
                if not commit_ok:
                    raise RuntimeError("HTTP 404 Not Found")
                return {"tree": {"sha": TREE}}
            if "/git/trees/" in url:
                return {"truncated": truncated, "tree": tree if tree is not None else [
                    {"path": "LICENSE", "type": "blob", "sha": BLOB_LICENSE},
                    {"path": "src/worker.py", "type": "blob", "sha": BLOB_CODE},
                ]}
            raise AssertionError(url)
        return fetch, calls

    def test_all_commit_and_blob_pins_verify(self):
        fetch, calls = self.make_fetcher()
        result = verify_source_pins(fixture(), fetch_json=fetch)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["verified_records"], 1)
        self.assertEqual(result["verified_pins"], 2)
        self.assertEqual(len(calls), 2)

    def test_blob_mismatch_is_fail(self):
        fetch, _ = self.make_fetcher(tree=[
            {"path": "LICENSE", "type": "blob", "sha": BLOB_LICENSE},
            {"path": "src/worker.py", "type": "blob", "sha": "e" * 40},
        ])
        result = verify_source_pins(fixture(), fetch_json=fetch)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["failed_pins"], 1)
        self.assertEqual(result["records"][0]["pins"][1]["reason"], "blob_sha_mismatch")

    def test_missing_path_is_fail(self):
        fetch, _ = self.make_fetcher(tree=[
            {"path": "LICENSE", "type": "blob", "sha": BLOB_LICENSE},
        ])
        result = verify_source_pins(fixture(), fetch_json=fetch)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["records"][0]["pins"][1]["reason"], "path_absent_from_pinned_commit")

    def test_truncated_tree_is_unknown_not_pass(self):
        fetch, _ = self.make_fetcher(truncated=True)
        result = verify_source_pins(fixture(), fetch_json=fetch)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["unknown_records"], 1)

    def test_inaccessible_source_commit_is_unknown_not_absent(self):
        fetch, _ = self.make_fetcher(commit_ok=False)
        result = verify_source_pins(fixture(), fetch_json=fetch)
        self.assertEqual(result["status"], "UNKNOWN")

    def test_one_tree_fetch_per_unique_repository_commit(self):
        evidence = fixture()
        second = dict(evidence["records"][0])
        second["id"] = "SRC-002"
        evidence["records"].append(second)
        fetch, calls = self.make_fetcher()
        result = verify_source_pins(evidence, fetch_json=fetch)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(len(calls), 2)
        self.assertEqual(result["record_count"], 2)

    def test_invalid_source_commit_fails_closed(self):
        evidence = fixture()
        evidence["records"][0]["source_commit"] = "main"
        result = verify_source_pins(evidence, fetch_json=lambda _: {})
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["records"][0]["reason"], "invalid_source_commit")


if __name__ == "__main__":
    unittest.main()
