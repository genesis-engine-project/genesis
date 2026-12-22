#!/usr/bin/env python3
"""Fail-closed integrity validation for the authoritative 1,585-item GENESIS catalogue."""
from __future__ import annotations
import argparse, json, re
from pathlib import Path
from typing import Any

TOTAL_ITEMS, STAGE_ITEMS, TOTAL_STAGES = 1585, 1560, 71
CROSS_CUTTING = (1561, 1585)
ITEM_RE = re.compile(r"^\s*(\d{1,4})[.)]\s+(.+?)\s*$")
STAGE_RE = re.compile(r"^### Этап (\d+)\. (.+?) \(пункты (\d+)[–-](\d+)\)\s*$")
VALID_STATUSES = {"NOT_STARTED","SPECIFIED","IMPLEMENTED","TESTED","ACCEPTED","HUMAN_APPROVAL_REQUIRED","BLOCKED_WITH_EVIDENCE","NOT_APPLICABLE_WITH_REASON","IMPLEMENTED_TESTS_PENDING"}

class CatalogueError(ValueError): pass

def parse_source(path: Path):
    titles, stages, current = {}, {}, None
    for line_no, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        h = STAGE_RE.match(line)
        if h:
            n, title, first, last = h.groups()
            n, first, last = int(n), int(first), int(last)
            if n in stages: raise CatalogueError(f"duplicate stage {n} at line {line_no}")
            stages[n] = (title.strip(), first, last); current = n
            continue
        if line.startswith("## ") and "Сквозные системы" in line:
            current = "X"; continue
        m = ITEM_RE.match(line)
        if not m: continue
        item_id, title = int(m.group(1)), m.group(2).strip()
        if not 1 <= item_id <= TOTAL_ITEMS: continue
        if item_id in titles: raise CatalogueError(f"duplicate item {item_id} at line {line_no}")
        if item_id <= STAGE_ITEMS and not isinstance(current, int):
            raise CatalogueError(f"item {item_id} has no stage heading at line {line_no}")
        if item_id > STAGE_ITEMS and current != "X":
            raise CatalogueError(f"cross-cutting item {item_id} outside cross-cutting section")
        titles[item_id] = (title, current)
    missing = sorted(set(range(1,TOTAL_ITEMS+1))-titles.keys())
    if missing: raise CatalogueError(f"source missing IDs: {missing[:30]}")
    if set(stages) != set(range(1,TOTAL_STAGES+1)):
        raise CatalogueError("source stage IDs must be exactly 1..71")
    for item_id, (_, stage_id) in titles.items():
        if item_id <= STAGE_ITEMS:
            _, first, last = stages[stage_id]
            if not first <= item_id <= last:
                raise CatalogueError(f"source item {item_id} falls outside declared stage {stage_id} range {first}..{last}")
    return titles, stages

def validate(source_path: Path, registry_path: Path) -> dict[str, Any]:
    titles, source_stages = parse_source(source_path)
    reg = json.loads(registry_path.read_text(encoding="utf-8"))
    if not isinstance(reg, dict):
        raise CatalogueError("registry root must be an object")
    errors=[]
    if reg.get("source_total") != TOTAL_ITEMS: errors.append("source_total must be 1585")
    if reg.get("stage_count") != TOTAL_STAGES: errors.append("stage_count must be 71")
    if reg.get("cross_cutting_range") != list(CROSS_CUTTING): errors.append("cross_cutting_range must be [1561, 1585]")
    declared=reg.get("stage_ranges",[])
    if not isinstance(declared, list):
        raise CatalogueError("stage_ranges must be a list")
    if len(declared)!=TOTAL_STAGES: errors.append("registry must declare 71 stage ranges")
    previous=0
    for expected, stage in enumerate(declared,1):
        if not isinstance(stage, dict):
            errors.append(f"stage {expected} must be an object"); continue
        stage_id=stage.get("stage")
        if not isinstance(stage_id,int) or isinstance(stage_id,bool) or stage_id!=expected:
            errors.append(f"stage order/ID mismatch at {expected}")
        first,last=stage.get("first"),stage.get("last")
        if (not isinstance(first,int) or isinstance(first,bool)
                or not isinstance(last,int) or isinstance(last,bool)
                or first!=previous+1 or last<first):
            errors.append(f"stage {expected} has invalid/non-contiguous range"); continue
        if stage.get("count")!=last-first+1: errors.append(f"stage {expected} count mismatch")
        src=source_stages.get(expected)
        if src and (stage.get("title"),first,last)!=(src[0],src[1],src[2]):
            errors.append(f"stage {expected} differs from source heading")
        previous=last
    if previous!=STAGE_ITEMS: errors.append("stage ranges must cover exactly 1..1560")
    rows=reg.get("item_registry",[])
    if not isinstance(rows, list):
        raise CatalogueError("item_registry must be a list")
    if len(rows)!=TOTAL_ITEMS: errors.append(f"item_registry must contain 1585 rows, found {len(rows)}")
    seen=set()
    for row in rows:
        if not isinstance(row,list) or len(row)!=5: errors.append(f"invalid item row {row!r}"); continue
        item_id,title,stage_id,stage_title,status=row
        if not isinstance(item_id,int) or isinstance(item_id,bool) or item_id in seen: errors.append(f"duplicate/invalid item ID {item_id!r}"); continue
        seen.add(item_id)
        source=titles.get(item_id)
        if source is None: errors.append(f"unknown registry item {item_id}"); continue
        if title!=source[0]: errors.append(f"item {item_id} title differs from source")
        if item_id<=STAGE_ITEMS:
            expected_stage=source[1]; expected_title=source_stages[expected_stage][0]
            if (stage_id,stage_title)!=(expected_stage,expected_title): errors.append(f"item {item_id} stage assignment differs from source")
        elif (stage_id,stage_title)!=("X","Cross-cutting production systems"):
            errors.append(f"cross-cutting item {item_id} must use stage X")
        if not isinstance(status,str) or status not in VALID_STATUSES: errors.append(f"item {item_id} unknown status {status!r}")
    if seen!=set(range(1,TOTAL_ITEMS+1)): errors.append("registry IDs are not exactly 1..1585")
    packages=reg.get("work_packages",[])
    if not isinstance(packages, list):
        raise CatalogueError("work_packages must be a list")
    package_ids=[p.get("id") for p in packages if isinstance(p,dict)]
    if len(package_ids)!=len(packages) or any(not isinstance(pid,str) or not pid.strip() for pid in package_ids):
        errors.append("every work package requires a non-empty string ID")
    if len(packages)!=17: errors.append("exactly 17 work packages are required")
    if len(package_ids)!=len(set(package_ids)): errors.append("work package IDs are not unique")
    owners={}
    for p in packages:
        if not isinstance(p, dict):
            errors.append("work package entries must be objects"); continue
        pid=p.get("id","<missing>")
        stage_list=p.get("stages",[])
        ranges=p.get("ranges",[])
        if (not isinstance(stage_list,list) or any(not isinstance(s,int) or isinstance(s,bool) for s in stage_list)
                or len(stage_list)!=len(set(stage_list))):
            errors.append(f"{pid} stages must be unique integer IDs")
            stage_list=[]
        if not isinstance(ranges,list):
            errors.append(f"{pid} ranges must be a list"); ranges=[]
        range_stage_ids=[x.get("stage") for x in ranges if isinstance(x,dict)]
        valid_range_stage_ids=all(isinstance(s,int) and not isinstance(s,bool) for s in range_stage_ids)
        if (len(range_stage_ids)!=len(ranges) or not valid_range_stage_ids
                or len(range_stage_ids)!=len(set(range_stage_ids)) or set(range_stage_ids)!=set(stage_list)):
            errors.append(f"{pid} stage list and range ownership differ")
        for s in stage_list:
            if s in owners: errors.append(f"stage {s} assigned to both {owners[s]} and {pid}")
            owners[s]=pid
        for scope in ranges:
            if not isinstance(scope,dict): continue
            s=scope.get("stage")
            if not isinstance(s,int) or isinstance(s,bool):
                errors.append(f"{pid} range stage must be an integer"); continue
            src=source_stages.get(s)
            if not src or (scope.get("first"),scope.get("last"),scope.get("title"))!=(src[1],src[2],src[0]):
                errors.append(f"{pid} range does not match source stage {s}")
    if set(owners)!=set(range(1,TOTAL_STAGES+1)): errors.append("work packages must own every stage 1..71 exactly once")
    wp17=[p for p in packages if isinstance(p,dict) and p.get("id")=="WP17"]
    if len(wp17)!=1 or wp17[0].get("cross_cutting_range")!=list(CROSS_CUTTING):
        errors.append("WP17 must explicitly own cross-cutting items 1561..1585")
    owner_rows=reg.get("global_owners",[])
    if not isinstance(owner_rows,list) or any(not isinstance(x,dict) for x in owner_rows):
        raise CatalogueError("global_owners must be a list of objects")
    owner_ids=[x.get("id") for x in owner_rows]
    if any(not isinstance(x,str) or not x.strip() for x in owner_ids) or len(owner_ids)!=len(set(owner_ids)):
        errors.append("global owner IDs must be unique non-empty strings")
    if any(not isinstance(x.get("role"),str) or not x.get("role").strip() for x in owner_rows):
        errors.append("every global owner requires a role")
    if any(not isinstance(x.get("issue"),int) or isinstance(x.get("issue"),bool) or x.get("issue")<1 for x in owner_rows):
        errors.append("every global owner requires a positive issue number")
    global_owners=set(owner_ids)
    if not {"INT","QA"}.issubset(global_owners): errors.append("global INT and QA owners are required")
    qa_owner=next((x for x in owner_rows if x.get("id")=="QA"),{})
    required_separation={
        "reviewer identity must differ from producer and implementer",
        "separate credentials and signing authority",
        "independent hashing and verification of the exact final artifact",
        "disclose shared controllers, administrators, infrastructure, data, algorithms and recovery mechanisms",
        "independent evidence custody and reproducible review decision",
    }
    if qa_owner.get("independence_status")!="NOT_ESTABLISHED":
        errors.append("QA independence must remain NOT_ESTABLISHED until independently evidenced")
    if qa_owner.get("independence_claim_permitted") is not False:
        errors.append("QA independence claim must remain disabled until evidence is accepted")
    if not required_separation.issubset(set(qa_owner.get("separation_requirements",[]))):
        errors.append("QA separation requirements are incomplete")
    if errors: raise CatalogueError("\n".join(errors))
    return {"status":"PASS","source_items":len(titles),"stage_items":STAGE_ITEMS,"stages":len(source_stages),"cross_cutting_systems":25,"work_packages":len(packages),"global_owners":sorted(global_owners),"registry_statuses":{s:sum(1 for r in rows if r[4]==s) for s in sorted({r[4] for r in rows})}}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=Path(__file__).with_name("SOURCE_ITEMS_001_1585.md"))
    p.add_argument("--registry",type=Path,default=Path(__file__).with_name("full_cycle_registry_1585.json"))
    a=p.parse_args()
    try: result=validate(a.source,a.registry)
    except (OSError,json.JSONDecodeError,CatalogueError) as e:
        print(json.dumps({"status":"FAIL","error":str(e)},ensure_ascii=False,indent=2)); return 1
    print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
