#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate GENESIS review package structure and recompute repository Git blob digests."""
from __future__ import annotations
import hashlib, json, re
from pathlib import Path
HEX64=re.compile(r"^[0-9a-f]{64}$")
SOURCE_SHA="ab6303f842e3a37e18d270ea20b9637991651b010c7eb3e5d7be180b92ae1db6"
def git_blob_oid(path: Path) -> str:
    data=path.read_bytes()
    return hashlib.sha256(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()
def validate_package(root=None) -> dict:
    base=Path(root or Path(__file__).resolve().parents[1]).resolve()
    pkg=json.loads((base/"docs/assurance/REVIEW_PACKAGE.json").read_text(encoding="utf-8"))
    errors=[]
    required={"schema","package_id","method_version","source_baseline_status","artifacts","registers","tests","evidence","findings","decisions","environment","report"}
    if set(pkg)!=required: errors.append("manifest_fields_do_not_match_schema")
    if pkg.get("schema")!="genesis.review-package-manifest.v0.1": errors.append("schema_version_mismatch")
    if pkg.get("source_baseline_status")!="NOT_ESTABLISHED": errors.append("source_baseline_misreported")
    refs=pkg.get("artifacts",[])+pkg.get("registers",[])+pkg.get("evidence",[])+[pkg.get("report",{})]
    seen=set()
    for ref in refs:
        uri=ref.get("uri",""); digest=ref.get("sha256","")
        if not HEX64.fullmatch(str(digest)): errors.append(f"invalid_digest:{ref.get('id')}"); continue
        if uri.startswith("repo-file:"):
            spec=uri[len("repo-file:"):]
            rel,sep,commit=spec.partition("@")
            if not sep or not HEX64.fullmatch(commit): errors.append(f"invalid_repo_file_uri:{uri}"); continue
            if rel in seen: errors.append(f"duplicate_repo_file_reference:{rel}")
            seen.add(rel)
            candidate=(base/rel).resolve()
            try: candidate.relative_to(base)
            except ValueError: errors.append(f"path_escape:{rel}"); continue
            if not candidate.is_file(): errors.append(f"missing_repo_file:{rel}"); continue
            if git_blob_oid(candidate)!=digest: errors.append(f"git_blob_digest_mismatch:{rel}")
        elif uri=="external-attachment:РЕПО.txt":
            if digest!=SOURCE_SHA: errors.append("attached_source_digest_mismatch")
        elif uri.startswith("git-commit:"):
            if uri.split(":",1)[1]!=digest: errors.append("commit_evidence_digest_mismatch")
        else: errors.append(f"unsupported_reference_uri:{uri}")
    report=pkg.get("report",{})
    if not any(x.get("uri")==report.get("uri") and x.get("sha256")==report.get("sha256") for x in pkg.get("artifacts",[])):
        errors.append("report_not_bound_as_artifact")
    allowed={"PASS","FAIL","UNKNOWN","NOT_RUN","INCONCLUSIVE","BLOCKED"}
    if not pkg.get("tests") or any(t.get("status") not in allowed for t in pkg["tests"]): errors.append("test_status_invalid")
    if pkg.get("source_baseline_status")=="NOT_ESTABLISHED" and any(t.get("test_id")=="22-SECTION-SOURCE-REVIEW" and t.get("status")=="PASS" for t in pkg["tests"]):
        errors.append("source_specific_review_claimed_without_baseline")
    return {"schema":"genesis.review-package-validation.v0.1","status":"PASS" if not errors else "FAIL","source_baseline_status":pkg.get("source_baseline_status"),"repository_refs_checked":len(seen),"tests_recorded":len(pkg.get("tests",[])),"errors":errors}
if __name__=="__main__": print(json.dumps(validate_package(),sort_keys=True))
