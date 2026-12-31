"""Regression for CD-18 (issue #65): the final gate follows the latest pointer."""
import unittest

from genesis_pipeline_v07 import current_records


class CurrentRecordsTests(unittest.TestCase):
    def test_pointer_wins_over_insertion_order(self):
        older = {"artifact_id": "a1", "name": "video"}
        newer = {"artifact_id": "a2", "name": "video"}
        snapshot = {"artifacts": [older, newer], "latest": {"video": "a1"}}
        self.assertIs(current_records(snapshot)["video"], older)


if __name__ == "__main__":
    unittest.main()
