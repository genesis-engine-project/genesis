#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for DAGPlanner.plan_alternatives — law P-04 runtime mechanism.

Plural Development: alternative viable plans for the same goal are first-class,
ranked deterministically by the same cost+risk discipline as the greedy plan,
coexisting until evidence selects one. The enumeration is read-only and
budget-bounded; truncation is reported honestly (never silently complete).
"""
import unittest
from math import inf

from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec


CAPS = {"research", "writing", "visual", "audio", "animation", "render", "release"}


def make_catalog():
    catalog = ProcessCatalog()
    rows = [
        ProcessSpec("research", (), ("science_card",), "research", 1),
        ProcessSpec("write", ("science_card",), ("screenplay",), "writing", 1),
        ProcessSpec("storyboard", ("screenplay",), ("storyboard",), "visual", 1, resources=("visual",)),
        ProcessSpec("voice", ("screenplay",), ("voice_track",), "audio", 1, resources=("audio",)),
        ProcessSpec("animate", ("storyboard", "voice_track"), ("animatic",), "animation", 2, resources=("gpu",)),
        ProcessSpec("render", ("animatic",), ("master_video",), "render", 2, resources=("gpu",)),
    ]
    for row in rows:
        catalog.upsert(row, "test catalog setup")
    return catalog


def two_producer_catalog():
    catalog = ProcessCatalog()
    catalog.upsert(ProcessSpec("render_slow", ("animatic",), ("master_video",), "render", 1,
                               resources=("gpu",)), "cheap slow render")
    catalog.upsert(ProcessSpec("render_fast", ("animatic",), ("master_video",), "render", 5,
                               resources=("gpu",)), "expensive fast render")
    catalog.upsert(ProcessSpec("animate_a", ("storyboard",), ("animatic",), "animation", 2,
                               resources=("gpu",)), "animation path A")
    catalog.upsert(ProcessSpec("animate_b", ("storyboard",), ("animatic",), "animation", 3,
                               resources=("gpu",)), "animation path B")
    catalog.upsert(ProcessSpec("storyboard", ("screenplay",), ("storyboard",), "visual", 1), "board")
    catalog.upsert(ProcessSpec("write", (), ("screenplay",), "writing", 1), "write")
    return catalog


class PlanAlternativesTests(unittest.TestCase):
    def setUp(self):
        self.planner = DAGPlanner(make_catalog())

    def test_alternatives_enumerated_ranked_deterministic(self):
        planner = DAGPlanner(two_producer_catalog())
        goal = GoalSpec("alt-001", ["master_video"])
        result = planner.plan_alternatives(goal, CAPS)
        self.assertEqual(result["status"], "ALTERNATIVES")
        self.assertTrue(len(result["alternatives"]) >= 2)
        scores = [a["score"] for a in result["alternatives"]]
        self.assertEqual(scores, sorted(scores))
        # deterministic: same input -> same ranking
        again = planner.plan_alternatives(goal, CAPS)
        self.assertEqual([a["process_ids"] for a in result["alternatives"]],
                         [a["process_ids"] for a in again["alternatives"]])
        self.assertEqual([a["rank"] for a in result["alternatives"]],
                         list(range(1, len(result["alternatives"]) + 1)))

    def test_greedy_selection_is_among_alternatives(self):
        planner = DAGPlanner(two_producer_catalog())
        goal = GoalSpec("alt-002", ["master_video"])
        greedy = planner.plan(goal, CAPS)
        result = planner.plan_alternatives(goal, CAPS)
        self.assertEqual(greedy["status"], "READY")
        greedy_ids = sorted(n["process_id"] for n in greedy["nodes"])
        self.assertIn(greedy_ids, [a["process_ids"] for a in result["alternatives"]])
        self.assertTrue(result["greedy_consistent"])

    def test_excluded_process_removes_its_alternatives(self):
        planner = DAGPlanner(two_producer_catalog())
        goal = GoalSpec("alt-003", ["master_video"])
        result = planner.plan_alternatives(goal, CAPS, excluded_processes=("render_slow",))
        for alt in result["alternatives"]:
            self.assertNotIn("render_slow", alt["process_ids"])

    def test_budget_bounded_search_reports_truncation_honestly(self):
        catalog = ProcessCatalog()
        # 10 interchangeable producers of the same artifact -> combinatorial space;
        # a tiny budget must truncate and report it, never claim completeness.
        for i in range(10):
            catalog.upsert(ProcessSpec(f"gen_{i:02d}", (), ("widget",), "visual", 1),
                           f"producer {i}")
        planner = DAGPlanner(catalog)
        planner.ALTERNATIVES_NODE_BUDGET = 5
        goal = GoalSpec("alt-004", ["widget"])
        result = planner.plan_alternatives(goal, {"visual"}, max_alternatives=3)
        self.assertTrue(result["search"]["truncated"])
        self.assertLessEqual(result["search"]["nodes_visited"], 5)
        self.assertLessEqual(len(result["alternatives"]), 3)

    def test_max_alternatives_limits_output(self):
        planner = DAGPlanner(two_producer_catalog())
        goal = GoalSpec("alt-005", ["master_video"])
        result = planner.plan_alternatives(goal, CAPS, max_alternatives=1)
        self.assertEqual(len(result["alternatives"]), 1)

    def test_infeasible_over_budget_variants_ranked_last_with_reason(self):
        planner = DAGPlanner(two_producer_catalog())
        goal = GoalSpec("alt-006", ["master_video"])
        # cheapest viable plan = 5 (write+storyboard+animate_a+render_slow);
        # with budget 6 the cheapest stays feasible, expensive variants tail.
        result = planner.plan_alternatives(goal, CAPS, max_cost=6.0)
        self.assertTrue(result["alternatives"], "expected alternatives")
        self.assertEqual(result["alternatives"][0]["feasible"], True)
        self.assertEqual(result["alternatives"][0]["total_cost"], 5.0)
        tails = [a for a in result["alternatives"] if not a["feasible"]]
        if tails:
            self.assertIn("budget exceeded", tails[-1]["reason"])
            self.assertEqual(result["alternatives"][-1], tails[-1])

    def test_read_only_no_side_effects(self):
        planner = DAGPlanner(two_producer_catalog())
        goal = GoalSpec("alt-007", ["master_video"])
        version_before = len(planner.catalog.history)
        planner.plan_alternatives(goal, CAPS)
        self.assertEqual(len(planner.catalog.history), version_before)

    def test_capability_gap_blocks_with_gaps_carried_over(self):
        goal = GoalSpec("alt-008", ["master_video"])
        result = self.planner.plan_alternatives(goal, {"writing"})
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(result["capability_gaps"])
        self.assertFalse(result["alternatives"])

    def test_validation_errors_fail_closed(self):
        goal = GoalSpec("alt-009", ["master_video"])
        with self.assertRaises(ValueError):
            self.planner.plan_alternatives(goal, CAPS, max_alternatives=0)
        with self.assertRaises(ValueError):
            self.planner.plan_alternatives(goal, CAPS, max_alternatives=True)
        with self.assertRaises(ValueError):
            self.planner.plan_alternatives(goal, CAPS, max_cost=-1)


if __name__ == "__main__":
    unittest.main()
