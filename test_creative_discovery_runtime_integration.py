#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Non-production integration proof: Creative Discovery -> Intent Runtime v0.8.

Uses only synthetic workers and an in-memory artifact registry. It does not
invoke GENESIS CORE v0.9 media execution or any production worker.
"""
import unittest

import creative_discovery_v10 as cd
from intent_runtime_v08 import execute_intent
from planner_v06 import ProcessCatalog, ProcessSpec
from runtime_v06 import WorkerRegistry

from test_creative_discovery_v10 import _base_request


class CreativeDiscoveryRuntimeIntegrationTests(unittest.TestCase):
    def test_selected_hypothesis_executes_through_intent_runtime(self):
        report = cd.run_discovery(_base_request())
        self.assertEqual(report["status"], "SELECTED")
        spec = report["intent_spec"]
        self.assertEqual(
            spec["preferences"]["discovery_id"], report["discovery_id"]
        )
        self.assertEqual(
            spec["preferences"]["hypothesis_id"],
            report["selection"]["hypothesis_id"],
        )

        catalog = ProcessCatalog()
        catalog.upsert(
            ProcessSpec(
                "compile-story-plan", (), ("story_reel_plan",), "synthetic-compiler"
            ),
            "non-production integration fixture",
        )
        workers = WorkerRegistry()
        workers.register(
            "synthetic-compiler",
            lambda _: {
                "story_reel_plan": {
                    "discovery_id": spec["preferences"]["discovery_id"],
                    "hypothesis_id": spec["preferences"]["hypothesis_id"],
                    "objective": spec["objective"],
                }
            },
            version="synthetic-compiler-1",
        )

        result = execute_intent(spec, catalog, workers)
        self.assertEqual(result["status"], "ACCEPTED", result.get("blockers"))
        artifact = result["final_artifacts"]["story_reel_plan"]["value"]
        self.assertEqual(artifact["discovery_id"], report["discovery_id"])
        self.assertEqual(
            artifact["hypothesis_id"], report["selection"]["hypothesis_id"]
        )
        self.assertTrue(result["evidence"]["run_id"])
        self.assertEqual(
            result["evidence"]["requested_outputs"], ["story_reel_plan"]
        )

    def test_blocked_discovery_never_reaches_runtime(self):
        report = cd.run_discovery({})
        self.assertEqual(report["status"], "BLOCKED")
        self.assertNotIn("intent_spec", report)


if __name__ == "__main__":
    unittest.main()
