import copy
import datetime
import json
import unittest

from tools.check_accountability import AUTHORITIES, RECORDS, check

TODAY = datetime.date(2026, 12, 25)
AUTH = {"humans": ["h"], "revoked": ["dead"]}
GOOD = {"schema": "genesis.accountability.v1", "actor": {"kind": "agent", "id": "a"},
        "accountable_human": "h", "delegation_chain": ["h", "a"],
        "mandate": {"id": "m", "granted_by": "h", "scope": "s", "paths": ["src/**"],
                    "expires": "2026-12-31"},
        "criteria": ["c"], "evidence": ["e"]}
PATH = RECORDS + "r.json"


def run(record=GOOD, changes=(("A", PATH), ("M", "src/x.py")), base_auth=AUTH, head_auth=AUTH):
    head = {PATH: json.dumps(record), AUTHORITIES: json.dumps(head_auth)}
    base = {AUTHORITIES: json.dumps(base_auth)}
    return check(list(changes), base.get, head.get, TODAY)


class AccountabilityTests(unittest.TestCase):
    def test_complete_record_passes(self):
        self.assertEqual(run(), [])

    def test_missing_record_fails(self):
        self.assertTrue(run(changes=[("M", "src/x.py")]))

    def test_each_broken_field_fails(self):
        for section, key, value in (
                (None, "accountable_human", "x"), (None, "evidence", []), (None, "criteria", [""]),
                (None, "delegation_chain", ["a"]), ("mandate", "granted_by", "x"),
                ("mandate", "id", "dead"), ("mandate", "expires", "2026-01-01"),
                ("mandate", "expires", None), ("actor", "kind", "robot")):
            record = copy.deepcopy(GOOD)
            (record[section] if section else record)[key] = value
            with self.subTest(key=key, value=value):
                self.assertTrue(run(record))

    def test_change_outside_mandate_fails(self):
        self.assertTrue(run(changes=[("A", PATH), ("M", "other.py")]))

    def test_history_cannot_be_rewritten(self):
        self.assertTrue(run(changes=[("M", PATH)]))
        self.assertTrue(run(changes=[("D", PATH)]))

    def test_pr_cannot_authorize_itself(self):
        self.assertTrue(run(base_auth={"humans": ["other"]}))


if __name__ == "__main__":
    unittest.main()
