#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import unittest
from pathlib import Path

from tools.stream0_closeout_status import evaluate

ROOT = Path(__file__).resolve().parent


class Stream0CloseoutStatusTests(unittest.TestCase):
    def test_evaluation_is_json_serializable_and_denies_release(self):
        result = evaluate()
        json.dumps(result)
        self.assertIn(result["status"], {"PASS", "FAIL"})
        self.assertIs(result["release_authorized"], False)
        self.assertFalse(result.get("stream0_closed") and "Q-MERGE-7" in result.get("open_question_ids", []))

    def test_required_policy_artifacts_exist_when_pack_present(self):
        result = evaluate()
        if result["status"] == "PASS":
            self.assertTrue((ROOT / "docs/governance/RELEASE_POLICY_v1.0.md").is_file())
            self.assertTrue((ROOT / "docs/migration/PLATFORM_BLOCKERS_2026-12-22.md").is_file())
            self.assertTrue((ROOT / "docs/decisions/TEMPLATE_RATIFICATION_DECISION.md").is_file())

    def test_open_questions_register_has_required_ids(self):
        path = ROOT / "docs/migration/STREAM0_OPEN_QUESTIONS.json"
        if not path.is_file():
            self.skipTest("register not on this branch yet")
        data = json.loads(path.read_text(encoding="utf-8"))
        ids = {q["id"] for q in data["questions"]}
        for required in ("Q-CI-BILLING", "Q-MERGE-7", "Q-PROTECTION", "Q-RATIFICATION", "Q-RELEASE"):
            self.assertIn(required, ids)


if __name__ == "__main__":
    unittest.main()
