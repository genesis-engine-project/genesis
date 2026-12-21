#!/usr/bin/env python3
"""Wave-3 contract tests for GEN-PROD-070 additive validations.

The base contract is covered by test_item_070_story_structure.py; this file
covers the wave-3 additive checks (approval binding, declared structure
families incl. kishotenketsu, causal links with GOAP producer rule, turning
points and character arcs) plus backward compatibility.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import item_070_story_structure as m  # noqa: E402


def _family(fid: str, phases: list[str], causal: bool) -> dict:
    return {"id": fid, "phases": phases, "requires_causal_chain": causal}


def _beat(bid: str, phase: str, order: int, seconds: int = 25,
          family_phase: str | None = None) -> dict:
    b = {
        "beat_id": bid, "phase": phase, "order": order, "title": f"Beat {bid}",
        "description": f"Description of {bid}", "dramatic_function": "advance",
        "owner_id": "WRITER", "duration_seconds": seconds,
        "character_ids": ["POCH"], "evidence_refs": [f"EV-{bid}"],
    }
    if family_phase is not None:
        b["family_phase"] = family_phase
    return b


def _base() -> dict:
    return {
        "project_id": "P-ARK-001",
        "concept_id": "P-ARK-001-CONCEPT-V1",
        "concept_package_ref": "a" * 64,
        "version": "1.0.0",
        "prepared_by": "Story Lead",
        "prepared_on": "2026-12-22",
        "target_duration_seconds": 240,
        "phases": {
            p: {"summary": p, "dramatic_function": "move story",
                "entry_state": "state A", "exit_state": "state B",
                "evidence_refs": [f"PH-{p}"]}
            for p in m.REQUIRED_PHASES
        },
        "beats": [
            _beat("B1", "beginning", 1, 30, "once"),
            _beat("B2", "beginning", 2, 35, "everyday"),
            _beat("B3", "beginning", 3, 25, "one_day"),
            _beat("B4", "development", 4, 30, "because"),
            _beat("B5", "development", 5, 30, "because"),
            _beat("B6", "development", 6, 30, "because"),
            _beat("B7", "climax", 7, 30, "finally"),
            _beat("B8", "resolution", 8, 30, "finally"),
        ],
        "human_review": {"status": "approved", "reviewer_id": "Narrative Editor",
                         "decision_ref": "DEC-070", "reviewed_at": "2026-12-22"},
        "source_refs": ["SYNTH"],
    }


def _families_cfg() -> dict:
    return {
        "declared": [
            _family("story_spine", ["once", "everyday", "one_day", "because", "finally"], True),
            _family("harmon_circle", ["you", "need", "go", "search", "find",
                                      "take", "return", "change"], True),
            _family("kishotenketsu", ["ki", "sho", "ten", "ketsu"], False),
        ],
        "selected_family_id": "story_spine",
    }


def _causal() -> list[dict]:
    return [{"from_beat_id": f"B{i}", "to_beat_id": f"B{i+1}",
             "causal_explanation": f"B{i} causes B{i+1}"} for i in range(1, 8)]


def _full() -> dict:
    data = _base()
    data["structure_families"] = _families_cfg()
    data["causal_links"] = _causal()
    data["turning_points"] = ["B3", "B6"]
    data["character_arcs"] = [
        {"character_id": "POCH", "starting_state": "доверяет удобству",
         "ending_state": "доверяет проверкам", "change_description": "становится хранителем",
         "beat_refs": ["B1", "B3", "B6", "B8"]},
    ]
    return data


class BackwardCompatibilityTests(unittest.TestCase):
    def test_old_contract_without_wave3_fields_still_valid(self):
        rec = m.compile_story_structure(_base())
        self.assertEqual(rec["status"], "IMPLEMENTED")
        self.assertEqual(rec["errors"], [])
        self.assertTrue(any("approval_record absent" in w for w in rec["warnings"]))

    def test_not_reviewed_requires_approval(self):
        data = _base()
        data["human_review"]["status"] = "not_reviewed"
        rec = m.compile_story_structure(data)
        self.assertEqual(rec["status"], "HUMAN_APPROVAL_REQUIRED")


class ApprovalBindingTests(unittest.TestCase):
    def _approval(self, ref: str = "a" * 64) -> dict:
        return {"item_id": "GEN-PROD-069", "decision": "APPROVED",
                "project_id": "P-ARK-001", "concept_id": "P-ARK-001-CONCEPT-V1",
                "concept_package_ref": ref}

    def test_bound_record_no_binding_warning(self):
        data = _full()
        data["approval_record"] = self._approval()
        rec = m.compile_story_structure(data)
        self.assertEqual(rec["status"], "IMPLEMENTED")
        self.assertFalse(any("approval_record absent" in w for w in rec["warnings"]))
        self.assertIn("approval_record", rec["structure"])

    def test_rejected_concept_blocked(self):
        data = _full()
        data["approval_record"] = {**self._approval(), "decision": "REJECTED"}
        rec = m.compile_story_structure(data)
        self.assertEqual(rec["status"], "BLOCKED_WITH_EVIDENCE")
        self.assertTrue(any("must be APPROVED" in e for e in rec["errors"]))

    def test_hash_mismatch_blocked(self):
        data = _full()
        data["approval_record"] = self._approval("b" * 64)
        rec = m.compile_story_structure(data)
        self.assertTrue(any("does not bind" in e for e in rec["errors"]))

    def test_wrong_item_id_blocked(self):
        data = _full()
        data["approval_record"] = {**self._approval(), "item_id": "GEN-PROD-068"}
        rec = m.compile_story_structure(data)
        self.assertTrue(any("GEN-PROD-069" in e for e in rec["errors"]))


class FamilyTests(unittest.TestCase):
    def test_declared_families_selected_valid(self):
        rec = m.compile_story_structure(_full())
        self.assertEqual(rec["errors"], [])
        self.assertIn("structure_families", rec["structure"])

    def test_single_declared_family_rejected(self):
        data = _full()
        data["structure_families"]["declared"] = data["structure_families"]["declared"][:1]
        rec = m.compile_story_structure(data)
        self.assertTrue(any("at least two families" in e for e in rec["errors"]))

    def test_undeclared_selection_rejected(self):
        data = _full()
        data["structure_families"]["selected_family_id"] = "late_family"
        rec = m.compile_story_structure(data)
        self.assertTrue(any("not among declared" in e for e in rec["errors"]))

    def test_all_causal_families_warns_diversity(self):
        data = _full()
        data["structure_families"] = {
            "declared": [_family("story_spine", ["once", "everyday", "one_day",
                                                 "because", "finally"], True),
                         _family("harmon_circle", ["you", "need", "go", "search",
                                                   "find", "take", "return", "change"], True)],
            "selected_family_id": "story_spine",
        }
        rec = m.compile_story_structure(data)
        self.assertTrue(any("non-conflict family" in w for w in rec["warnings"]))

    def test_family_phase_not_covered_rejected(self):
        data = _full()
        for b in data["beats"]:
            if b["family_phase"] == "everyday":
                b["family_phase"] = "one_day"
        rec = m.compile_story_structure(data)
        self.assertTrue(any("not covered" in e for e in rec["errors"]))

    def test_family_phase_order_violated_rejected(self):
        data = _full()
        data["beats"][0]["family_phase"] = "everyday"
        data["beats"][1]["family_phase"] = "once"
        rec = m.compile_story_structure(data)
        self.assertTrue(any("phase order violated" in e for e in rec["errors"]))

    def test_unknown_family_phase_rejected(self):
        data = _full()
        data["beats"][0]["family_phase"] = "mystery"
        rec = m.compile_story_structure(data)
        self.assertTrue(any("not a phase of family" in e for e in rec["errors"]))


class CausalTests(unittest.TestCase):
    def test_valid_causal_chain_accepted(self):
        rec = m.compile_story_structure(_full())
        self.assertEqual(rec["errors"], [])

    def test_backward_causality_rejected(self):
        data = _full()
        data["causal_links"].append({"from_beat_id": "B3", "to_beat_id": "B1",
                                     "causal_explanation": "retro"})
        rec = m.compile_story_structure(data)
        self.assertTrue(any("backwards" in e for e in rec["errors"]))

    def test_self_loop_rejected(self):
        data = _full()
        data["causal_links"].append({"from_beat_id": "B2", "to_beat_id": "B2",
                                     "causal_explanation": "loop"})
        rec = m.compile_story_structure(data)
        self.assertTrue(any("self-loop" in e for e in rec["errors"]))

    def test_missing_producer_rejected_for_causal_family(self):
        data = _full()
        data["causal_links"].pop(2)
        rec = m.compile_story_structure(data)
        self.assertTrue(any("no causal producer" in e for e in rec["errors"]))

    def test_non_causal_family_only_warns(self):
        data = _full()
        cfg = _families_cfg()
        cfg["selected_family_id"] = "kishotenketsu"
        for f in cfg["declared"]:
            pass
        # mark beats with kishotenketsu phases (coverage + order kept)
        kish = {b["beat_id"]: ph for b, ph in zip(data["beats"],
                ["ki", "ki", "sho", "sho", "ten", "ten", "ketsu", "ketsu"])}
        for b in data["beats"]:
            b["family_phase"] = kish[b["beat_id"]]
        cfg["declared"] = [f for f in cfg["declared"] if f["id"] == "kishotenketsu"] + \
            [_family("story_spine", ["once", "everyday", "one_day", "because", "finally"], True)]
        data["structure_families"] = cfg
        rec = m.compile_story_structure(data)
        self.assertEqual(rec["status"], "IMPLEMENTED")
        self.assertFalse(any("no causal producer" in e for e in rec["errors"]))


class TurningArcTests(unittest.TestCase):
    def test_turning_points_valid(self):
        rec = m.compile_story_structure(_full())
        self.assertEqual(rec["errors"], [])

    def test_turning_points_in_single_phase_rejected(self):
        data = _full()
        data["turning_points"] = ["B1", "B2"]
        rec = m.compile_story_structure(data)
        self.assertTrue(any("at least two phases" in e for e in rec["errors"]))

    def test_unknown_turning_point_rejected(self):
        data = _full()
        data["turning_points"] = ["B3", "GHOST"]
        rec = m.compile_story_structure(data)
        self.assertTrue(any("existing beat ids" in e for e in rec["errors"]))

    def test_arc_not_crossing_turning_point_warns(self):
        data = _full()
        data["character_arcs"][0]["beat_refs"] = ["B1", "B2"]
        rec = m.compile_story_structure(data)
        self.assertTrue(any("no character arc passes" in w for w in rec["warnings"]))

    def test_arc_unknown_beat_rejected(self):
        data = _full()
        data["character_arcs"][0]["beat_refs"] = ["B1", "GHOST"]
        rec = m.compile_story_structure(data)
        self.assertTrue(any("unknown beat" in e for e in rec["errors"]))

    def test_arc_empty_beat_refs_rejected(self):
        data = _full()
        data["character_arcs"][0]["beat_refs"] = []
        rec = m.compile_story_structure(data)
        self.assertTrue(any("beat_refs must be a non-empty list" in e
                            for e in rec["errors"]))


class DeterminismTests(unittest.TestCase):
    def test_hash_deterministic_and_structure_fields(self):
        rec1 = m.compile_story_structure(_full())
        rec2 = m.compile_story_structure(_full())
        self.assertEqual(rec1["output_sha256"], rec2["output_sha256"])
        self.assertIn("causal_links", rec1["structure"])
        self.assertIn("turning_points", rec1["structure"])
        self.assertIn("character_arcs", rec1["structure"])


if __name__ == "__main__":
    unittest.main()
