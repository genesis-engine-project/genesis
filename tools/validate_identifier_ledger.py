#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate append-only GENESIS constitutional identifier history."""
from __future__ import annotations
import json
import re
from collections import defaultdict
from pathlib import Path

LEDGER = Path(__file__).resolve().parents[1] / "docs/assurance/IDENTIFIER_LEDGER.jsonl"
ID_RE = re.compile(r"^(?:MCR-\d{3}(?:\.\d{2})?|CE-MCR-\d{3}|CI-\d{3}|IR-\d{3})$")

def load_ledger(path: Path = LEDGER) -> list[dict]:
    records=[]
    seen=set()
    for line_no,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip():
            continue
        item=json.loads(line)
        for key in ("entry_id","identifier","namespace","label","source_position","status"):
            if not isinstance(item.get(key),str) or not item[key].strip():
                raise ValueError(f"line {line_no}: {key} must be non-empty text")
        if item["entry_id"] in seen:
            raise ValueError(f"line {line_no}: duplicate entry_id {item['entry_id']}")
        seen.add(item["entry_id"])
        if not ID_RE.fullmatch(item["identifier"]):
            raise ValueError(f"line {line_no}: invalid identifier {item['identifier']}")
        if item.get("canonical") is not False:
            raise ValueError(f"line {line_no}: ledger entries cannot self-declare canonical status")
        records.append(item)
    return records

def validate_ledger(path: Path = LEDGER) -> dict:
    records=load_ledger(path)
    groups=defaultdict(list)
    for item in records:
        groups[item["identifier"]].append(item)
    conflicts=[]
    for identifier,items in groups.items():
        labels={x["label"] for x in items}
        if len(labels)>1:
            unresolved_markers = ("CONFLICTED", "NOT_CANONICAL", "UNRESOLVED")
            if not all(any(marker in item["status"] for marker in unresolved_markers) for item in items):
                raise ValueError(f"{identifier}: conflicting proposals must remain explicitly unresolved")
            if any(item.get("canonical") is not False for item in items):
                raise ValueError(f"{identifier}: conflicting entries cannot be canonical")
            conflicts.append(identifier)
    required={*(f"MCR-{n:03d}" for n in range(1,19)),*(f"CE-MCR-{n:03d}" for n in range(1,19)),*(f"CI-{n:03d}" for n in range(1,9)),*(f"IR-{n:03d}" for n in range(1,11))}
    missing=required-set(groups)
    if missing:
        raise ValueError(f"missing historical identifiers: {sorted(missing)}")
    return {"status":"PASS","entries":len(records),"identifiers":len(groups),"conflicts":sorted(conflicts)}

if __name__=="__main__":
    print(json.dumps(validate_ledger(),sort_keys=True))
