"""Loop tests with a SCRIPTED llm: they prove the wiring and the gates, not model quality."""
import json, tempfile, unittest
from pathlib import Path

from genesis_loop_v01 import run_loop

CHECK = ("def check(v, i):\n"
         "    return isinstance(v, dict) and len(v.get('items', [])) >= 2 and "
         "v.get('total') == sum(x['cost'] for x in v['items'])")
CONTRACT = {"required_outputs": ["estimate"],
            "processes": [{"id": "p1", "requires": [], "produces": ["estimate"], "task": "estimate"}],
            "checks": {"estimate": [{"id": "sum", "description": "total equals items", "code": CHECK}]}}
GOOD = ("def run(inputs):\n    return {'estimate': {'items': [{'cost': 10}, {'cost': 20}], "
        "'total': 30}}")
LOL = "def run(inputs):\n    return {'estimate': 'лол'}"


def scripted(*workers, contract=CONTRACT):
    queue = list(workers)
    return lambda p: json.dumps(contract) if p.startswith("CONTRACT") else queue.pop(0)


def go(llm):
    with tempfile.TemporaryDirectory() as d:
        return run_loop("смета ремонта кухни", llm, d, allow_local_exec=True)


class LoopTests(unittest.TestCase):
    def test_programmatic_execution_is_blocked_by_default_before_llm_or_checks(self):
        called = []
        def forbidden_llm(prompt):
            called.append(prompt)
            raise AssertionError("LLM must not be called before explicit execution opt-in")
        with tempfile.TemporaryDirectory() as d:
            r = run_loop("untrusted objective", forbidden_llm, d, contract=CONTRACT)
            self.assertEqual(r["status"], "BLOCKED")
            self.assertFalse(r["execution_started"])
            self.assertEqual(called, [])
            self.assertFalse((Path(d) / "criteria.jsonl").exists())
            self.assertIn("not a sandbox", r["reason"])

    def test_lol_is_rejected(self):
        r = go(scripted(LOL, LOL, LOL))
        self.assertEqual(r["status"], "REJECTED")
        self.assertEqual(r["outputs"], {})
        self.assertNotEqual(r["law"]["integrity"], "ПОДТВЕРЖДЕНО В ЗАДАННЫХ ГРАНИЦАХ")

    def test_worker_is_repaired_and_accepted(self):
        r = go(scripted(LOL, GOOD))
        self.assertEqual(r["status"], "ACCEPTED")
        self.assertEqual(r["outputs"]["estimate"]["total"], 30)
        self.assertEqual([x["attempt"] for x in r["log"]], [1, 2])

    def test_checks_that_accept_junk_are_void(self):
        weak = json.loads(json.dumps(CONTRACT))
        weak["checks"]["estimate"][0]["code"] = "def check(v, i):\n    return True"
        r = go(scripted(GOOD, contract=weak))
        self.assertEqual(r["status"], "BLOCKED")

    def test_output_without_checks_is_blocked(self):
        bare = {**CONTRACT, "checks": {}}
        self.assertEqual(go(scripted(GOOD, contract=bare))["status"], "BLOCKED")

    def test_duplicate_process_ids_are_rejected_before_execution(self):
        duplicate = json.loads(json.dumps(CONTRACT))
        duplicate["processes"].append({
            "id": "p1", "requires": [], "produces": ["other"], "task": "second producer"
        })
        duplicate["checks"]["other"] = [{
            "id": "valid", "description": "not junk",
            "code": "def check(v, i):\\n    return isinstance(v, dict) and v.get('ok') is True"
        }]
        called = []
        def forbidden_llm(prompt):
            called.append(prompt)
            raise AssertionError("a supplied contract must be rejected before LLM execution")
        with tempfile.TemporaryDirectory() as d:
            result = run_loop("duplicate process identity", forbidden_llm, d,
                              contract=duplicate, allow_local_exec=True)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("process IDs must be unique", result["reason"])
        self.assertEqual(called, [])
        self.assertFalse((Path(d) / "criteria.jsonl").exists())

    def test_duplicate_required_outputs_are_rejected(self):
        duplicate = json.loads(json.dumps(CONTRACT))
        duplicate["required_outputs"] = ["estimate", "estimate"]
        with tempfile.TemporaryDirectory() as d:
            result = run_loop("duplicate output requirement", lambda _: "", d,
                              contract=duplicate, allow_local_exec=True)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("required_outputs contains duplicate names", result["reason"])

    def test_two_step_chain(self):
        c = json.loads(json.dumps(CONTRACT))
        c["processes"].append({"id": "p2", "requires": ["estimate"], "produces": ["brief"], "task": "brief"})
        c["required_outputs"] = ["brief"]
        c["checks"]["brief"] = [{"id": "ref", "description": "quotes the total",
                                 "code": "def check(v, i):\n    return v == 'Итого: 30'"}]
        brief = "def run(i):\n    return {'brief': 'Итого: %d' % i['estimate']['total']}"
        r = go(scripted(GOOD, brief, contract=c))
        self.assertEqual(r["status"], "ACCEPTED")
        self.assertEqual(r["law"]["checked_transitions"], 2)


if __name__ == "__main__":
    unittest.main()
