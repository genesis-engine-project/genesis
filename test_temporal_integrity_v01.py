import tempfile
import unittest
from pathlib import Path

from temporal_integrity_v01 import (
    AssessmentLedger, CriteriaRevision, TemporalCriteriaTimeline, assess_interval
)


def rev(version, effective, predicate):
    return CriteriaRevision("LAW-CORE", version, effective, {"state-kept": predicate})


def identity(states):
    return all(s.get("identity") == "A" for s in states)


def continuity(a, b):
    return a.get("lineage") == b.get("lineage")


class TemporalIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.timeline = TemporalCriteriaTimeline()
        self.timeline.append(rev("1.0.0", "2026-01-01T00:00:00Z",
                                 lambda a, b: b.get("valid") is True))

    def test_event_uses_criteria_effective_at_event_time(self):
        self.timeline.append(rev("2.0.0", "2026-02-01T00:00:00Z",
                                 lambda a, b: b.get("valid") is True and b.get("signed") is True))
        edges = [
            {"event_time":"2026-01-15T00:00:00Z","source":{"valid":True,"identity":"A","lineage":"L"},"target":{"valid":True,"identity":"A","lineage":"L"},"observation_complete":True},
            {"event_time":"2026-02-15T00:00:00Z","source":{"valid":True,"identity":"A","lineage":"L"},"target":{"valid":True,"signed":False,"identity":"A","lineage":"L"},"observation_complete":True}
        ]
        result = assess_interval(assessment_id="a1", criteria_id="LAW-CORE", timeline=self.timeline,
            transitions=edges, initial_state=edges[0]["source"], final_state=edges[-1]["target"],
            identity_rule=identity, continuity_rule=continuity)
        self.assertEqual([x["criteria_version"] for x in result["applied_criteria"]],["1.0.0","2.0.0"])
        self.assertEqual(result["integrity"],"VIOLATED")

    def test_observation_gap_cannot_be_pass(self):
        edge={"event_time":"2026-01-15T00:00:00Z","source":{"valid":True,"identity":"A","lineage":"L"},"target":{"valid":True,"identity":"A","lineage":"L"},"observation_complete":False}
        result=assess_interval(assessment_id="a2",criteria_id="LAW-CORE",timeline=self.timeline,
            transitions=[edge],initial_state=edge["source"],final_state=edge["target"],
            identity_rule=identity,continuity_rule=continuity)
        self.assertEqual(result["integrity"],"UNKNOWN")

    def test_criteria_cannot_be_backdated_or_reused(self):
        with self.assertRaises(ValueError):
            self.timeline.append(rev("2.0.0","2025-12-31T23:59:59Z",lambda a,b: True))
        with self.assertRaises(ValueError):
            self.timeline.append(rev("1.0.0","2026-03-01T00:00:00Z",lambda a,b: True))

    def test_past_receipt_is_append_only_and_survives_new_criteria(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger=AssessmentLedger(Path(tmp)/"assessments.json")
            edge={"event_time":"2026-01-15T00:00:00Z","source":{"valid":True,"identity":"A","lineage":"L"},"target":{"valid":True,"identity":"A","lineage":"L"},"observation_complete":True}
            first=assess_interval(assessment_id="immutable-1",criteria_id="LAW-CORE",timeline=self.timeline,
                transitions=[edge],initial_state=edge["source"],final_state=edge["target"],
                identity_rule=identity,continuity_rule=continuity,ledger=ledger)
            first_bytes=ledger.path.read_bytes()
            self.timeline.append(rev("2.0.0","2026-02-01T00:00:00Z",lambda a,b: b.get("valid") is True and b.get("signed") is True))
            self.assertEqual(ledger.path.read_bytes(),first_bytes)
            with self.assertRaises(ValueError):
                ledger.append(first)
            self.assertEqual(AssessmentLedger(ledger.path).verify()["status"],"PASS")

    def test_receipt_digest_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger=AssessmentLedger(Path(tmp)/"assessments.json")
            edge={"event_time":"2026-01-15T00:00:00Z","source":{"valid":True,"identity":"A","lineage":"L"},"target":{"valid":True,"identity":"A","lineage":"L"},"observation_complete":True}
            assess_interval(assessment_id="tamper-1",criteria_id="LAW-CORE",timeline=self.timeline,
                transitions=[edge],initial_state=edge["source"],final_state=edge["target"],
                identity_rule=identity,continuity_rule=continuity,ledger=ledger)
            payload=__import__("json").loads(ledger.path.read_text())
            payload["entries"][0]["receipt"]["integrity"]="VIOLATED"
            # Recompute the outer chain to prove the inner receipt digest is independently checked.
            body={k:v for k,v in payload["entries"][0].items() if k!="entry_hash"}
            import hashlib
            payload["entries"][0]["entry_hash"]=hashlib.sha256(
                __import__("json").dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
            ).hexdigest()
            ledger.path.write_text(__import__("json").dumps(payload))
            with self.assertRaises(ValueError):
                AssessmentLedger(ledger.path)

    def test_non_monotonic_event_time_is_rejected(self):
        edge={"event_time":"2026-01-15T00:00:00Z","source":{"valid":True},"target":{"valid":True},"observation_complete":True}
        second=dict(edge,event_time="2026-01-14T00:00:00Z")
        with self.assertRaises(ValueError):
            assess_interval(assessment_id="a5",criteria_id="LAW-CORE",timeline=self.timeline,
                transitions=[edge,second],initial_state=edge["source"],final_state=second["target"],
                identity_rule=identity,continuity_rule=continuity)


if __name__ == "__main__":
    unittest.main()
