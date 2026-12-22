import copy
import unittest

from source_candidate_reconciler import git_blob_sha

from source_candidate_reconciler import reconcile


def baseline():
    return {
        "registry_id": "AAPS-MCR-REC-002",
        "authority": "non_canonical_reconstruction",
        "cycles": [
            {"id": "C12", "name": "Composition Design Engine", "version": "1.0",
             "status": "ACCEPTED_LOCKED", "responsibility": "Composition blueprint"}
        ],
    }


def candidate():
    return {
        "cycle_id": "C12",
        "source": {
            "repository": "rtynbirf/example",
            "ref": "main",
            "path": "specs/C12.md",
            "blob_sha": "a" * 40,
        },
        "fields": {"name": "Composition Design Engine", "status": "ACCEPTED"},
    }


class SourceCandidateReconcilerTests(unittest.TestCase):
    def test_reports_match_and_conflict_without_promotion(self):
        before = copy.deepcopy(baseline())
        result = reconcile(before, candidate())
        self.assertEqual([x["result"] for x in result["comparisons"]], ["MATCH", "CONFLICT"])
        self.assertEqual(result["summary"]["match"], 1)
        self.assertEqual(result["summary"]["conflict"], 1)
        self.assertFalse(result["promotion"]["automatic"])
        self.assertFalse(result["promotion"]["canonical"])
        self.assertFalse(result["promotion"]["status_changed"])
        self.assertFalse(result["promotion"]["baseline_mutated"])
        self.assertEqual(before, baseline())

    def test_reports_new_field_when_baseline_is_unknown(self):
        c = candidate()
        c["fields"] = {"outputs": ["Composition Blueprint"]}
        result = reconcile(baseline(), c)
        self.assertEqual(result["comparisons"][0]["result"], "NEW_EVIDENCE")

    def test_rejects_bad_blob_sha(self):
        c = candidate()
        c["source"]["blob_sha"] = "not-a-sha"
        with self.assertRaises(ValueError):
            reconcile(baseline(), c)

    def test_verifies_actual_source_content_against_git_blob(self):
        c = candidate()
        content = b"def worker():\\n    return 'ok'\\n"
        c["source"]["blob_sha"] = git_blob_sha(content)
        result = reconcile(baseline(), c, source_content=content)
        self.assertEqual(result["source_content_verification"]["status"], "VERIFIED")
        self.assertTrue(result["source_content_verification"]["verified"])
        self.assertEqual(
            result["source_content_verification"]["observed_blob_sha"],
            c["source"]["blob_sha"],
        )

    def test_rejects_source_content_that_does_not_match_pinned_blob(self):
        c = candidate()
        with self.assertRaisesRegex(ValueError, "does not match"):
            reconcile(baseline(), c, source_content=b"unrelated source bytes")

    def test_missing_source_content_is_explicitly_unverified(self):
        result = reconcile(baseline(), candidate())
        self.assertEqual(result["source_content_verification"]["status"], "NOT_PROVIDED")
        self.assertFalse(result["source_content_verification"]["verified"])

    def test_rejects_unknown_cycle_field(self):
        c = candidate()
        c["fields"] = {"canonical": True}
        with self.assertRaises(ValueError):
            reconcile(baseline(), c)

    def test_rejects_canonical_baseline(self):
        b = baseline()
        b["authority"] = "canonical"
        with self.assertRaises(ValueError):
            reconcile(b, candidate())

    def test_rejects_missing_source_locator(self):
        c = candidate()
        del c["source"]["path"]
        with self.assertRaises(ValueError):
            reconcile(baseline(), c)


if __name__ == "__main__":
    unittest.main()
