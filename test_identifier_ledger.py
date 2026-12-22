#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import tempfile
import unittest
from pathlib import Path
from tools.validate_identifier_ledger import LEDGER, load_ledger, validate_ledger

class IdentifierLedgerTests(unittest.TestCase):
    def test_complete_namespaces_and_conflicts_are_retained(self):
        result=validate_ledger()
        self.assertEqual(result["status"],"PASS")
        self.assertIn("MCR-012.11",result["conflicts"])
        self.assertIn("CE-MCR-011",result["conflicts"])
        self.assertIn("CE-MCR-012",result["conflicts"])
        self.assertIn("CE-MCR-013",result["conflicts"])
        self.assertIn("CE-MCR-014",result["conflicts"])
        self.assertIn("CE-MCR-015",result["conflicts"])

    def test_duplicate_entry_id_is_rejected(self):
        lines=LEDGER.read_text(encoding="utf-8").splitlines()
        records=[json.loads(x) for x in lines[:2]]
        records[1]["entry_id"]=records[0]["entry_id"]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.jsonl"
            p.write_text("\n".join(json.dumps(x) for x in records)+"\n",encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"duplicate entry_id"):
                load_ledger(p)

    def test_no_record_can_self_declare_canonical(self):
        records=[json.loads(x) for x in LEDGER.read_text(encoding="utf-8").splitlines()]
        records[0]["canonical"]=True
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.jsonl"
            p.write_text("\n".join(json.dumps(x) for x in records)+"\n",encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"cannot self-declare"):
                load_ledger(p)

if __name__=="__main__":
    unittest.main()
