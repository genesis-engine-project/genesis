import copy
import unittest

from event_witness_v01 import WitnessError, build_witness, verify_witness


def journal():
    return [
        {"seq": 1, "at": 1000.0, "event": "RUN_CREATED", "fields": {"run_id": "r-1"}},
        {"seq": 2, "at": 1001.0, "event": "TASK_ACCEPTED", "fields": {"task_id": "t-1", "attempt": 1}},
        {"seq": 3, "at": 1002.0, "event": "ARTIFACT_PUBLISHED", "fields": {"artifact_id": "a-1", "sha256": "a" * 64}},
    ]


class EventWitnessTests(unittest.TestCase):
    def test_build_and_verify_exact_journal(self):
        events = journal()
        anchor = build_witness(events)
        result = verify_witness(events, anchor)
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["independent_of_producer"])
        self.assertEqual(anchor["event_count"], 3)
        self.assertEqual(anchor["first_seq"], 1)
        self.assertEqual(anchor["last_seq"], 3)

    def test_modified_event_is_detected(self):
        events = journal()
        anchor = build_witness(events)
        changed = copy.deepcopy(events)
        changed[1]["fields"]["attempt"] = 2
        self.assertEqual(verify_witness(changed, anchor)["status"], "FAIL")

    def test_deleted_or_reordered_event_is_detected(self):
        events = journal()
        anchor = build_witness(events)
        self.assertEqual(verify_witness(events[:2], anchor)["status"], "FAIL")
        self.assertEqual(verify_witness([events[1], events[0], events[2]], anchor)["status"], "FAIL")

    def test_anchor_is_bound_to_count_range_and_head(self):
        events = journal()
        anchor = build_witness(events)
        changed = dict(anchor, event_count=4)
        result = verify_witness(events, changed)
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("event_count", result["mismatches"])

    def test_non_contiguous_sequences_are_rejected(self):
        events = journal()
        events[1]["seq"] = 4
        with self.assertRaisesRegex(WitnessError, "non-contiguous"):
            build_witness(events)

    def test_empty_or_malformed_journal_is_rejected(self):
        with self.assertRaises(WitnessError):
            build_witness([])
        with self.assertRaises(WitnessError):
            build_witness([{"seq": 1, "event": "MISSING_FIELDS"}])

    def test_non_json_numbers_are_rejected(self):
        events = journal()
        events[0]["at"] = float("nan")
        with self.assertRaises(WitnessError):
            build_witness(events)


if __name__ == "__main__":
    unittest.main()
