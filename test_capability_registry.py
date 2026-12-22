import copy
import unittest

from validate_capability_registry import validate
from pathlib import Path
import json

REGISTRY = json.loads((Path(__file__).parent / "CAPABILITY_REGISTRY.json").read_text(encoding="utf-8"))


class CapabilityRegistryTests(unittest.TestCase):
    def test_bootstrap_registry_is_valid(self):
        self.assertEqual(validate(REGISTRY), [])

    def test_duplicate_capability_ids_are_rejected(self):
        data = copy.deepcopy(REGISTRY)
        data["capabilities"].append(copy.deepcopy(data["capabilities"][0]))
        self.assertTrue(any("duplicated" in e for e in validate(data)))

    def test_unpinned_source_revision_is_rejected(self):
        data = copy.deepcopy(REGISTRY)
        data["capabilities"][0]["source"]["revision"] = "main"
        self.assertTrue(any("must pin" in e for e in validate(data)))

    def test_malformed_digest_is_rejected(self):
        data = copy.deepcopy(REGISTRY)
        data["capabilities"][0]["source"]["sha256"] = "not-a-digest"
        self.assertTrue(any("sha256" in e for e in validate(data)))

    def test_acceptance_cannot_be_claimed_without_independent_evidence(self):
        data = copy.deepcopy(REGISTRY)
        data["capabilities"][0]["status"] = "INDEPENDENTLY_ACCEPTED"
        self.assertTrue(any("accepted capability" in e for e in validate(data)))


if __name__ == "__main__":
    unittest.main()
