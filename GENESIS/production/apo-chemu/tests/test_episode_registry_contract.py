import json
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from episode_registry_contract import validate_episode_registry


class EpisodeRegistryContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "episodes").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def write_episode(self, filename, episode_id):
        (self.root / "episodes" / filename).write_text(
            json.dumps({"episode_id": episode_id}), encoding="utf-8"
        )

    def test_discovers_all_registered_episodes_without_fixed_count(self):
        for number in range(1, 6):
            self.write_episode(f"episode-{number:03}.json", f"EP{number:03}")
        valid, errors = validate_episode_registry(self.root)
        self.assertEqual(len(valid), 5)
        self.assertEqual(errors, [])

    def test_rejects_malformed_json_without_hiding_other_valid_files(self):
        self.write_episode("episode-001.json", "EP001")
        (self.root / "episodes" / "episode-002.json").write_text("{broken", encoding="utf-8")
        valid, errors = validate_episode_registry(self.root)
        self.assertEqual(len(valid), 1)
        self.assertEqual(len(errors), 1)
        self.assertIn("episode-002.json", errors[0])

    def test_rejects_duplicate_episode_ids(self):
        self.write_episode("episode-001.json", "EP001")
        self.write_episode("episode-002.json", "EP001")
        valid, errors = validate_episode_registry(self.root)
        self.assertEqual(len(valid), 1)
        self.assertTrue(any("duplicate episode_id" in error for error in errors))

    def test_accepts_canonical_subject_when_episode_id_is_absent(self):
        (self.root / "episodes" / "subject.json").write_text(
            json.dumps({"canonical_subject": "light scattering"}), encoding="utf-8"
        )
        valid, errors = validate_episode_registry(self.root)
        self.assertEqual(valid, ["episodes/subject.json"])
        self.assertEqual(errors, [])

    def test_rejects_empty_episode_id_even_when_subject_exists(self):
        (self.root / "episodes" / "bad.json").write_text(
            json.dumps({"episode_id": "", "canonical_subject": "valid"}), encoding="utf-8"
        )
        valid, errors = validate_episode_registry(self.root)
        self.assertEqual(valid, [])
        self.assertIn("canonical non-empty string", errors[0])

    def test_rejects_non_string_canonical_subject(self):
        (self.root / "episodes" / "bad.json").write_text(
            json.dumps({"canonical_subject": {"title": "not a string"}}), encoding="utf-8"
        )
        valid, errors = validate_episode_registry(self.root)
        self.assertEqual(valid, [])
        self.assertIn("canonical_subject must be a non-empty string", errors[0])

    def test_rejects_whitespace_padded_episode_id(self):
        self.write_episode("episode-001.json", " EP001 ")
        valid, errors = validate_episode_registry(self.root)
        self.assertEqual(valid, [])
        self.assertIn("canonical non-empty string", errors[0])

    def test_rejects_non_object_json(self):
        (self.root / "episodes" / "array.json").write_text("[]", encoding="utf-8")
        valid, errors = validate_episode_registry(self.root)
        self.assertEqual(valid, [])
        self.assertIn("top-level JSON value must be an object", errors[0])

    def test_rejects_missing_episode_directory(self):
        (self.root / "episodes").rmdir()
        valid, errors = validate_episode_registry(self.root)
        self.assertEqual(valid, [])
        self.assertIn("directory is missing", errors[0])


if __name__ == "__main__":
    unittest.main()
