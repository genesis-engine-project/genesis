#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Evaluate STREAM-0 closeout checklist and open questions (fail-closed).

Reports mechanism readiness for the closeout *process*, not production release.
Does not ratify, merge, or authorize release.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_json(rel: str) -> dict:
    path = ROOT / rel
    if not path.is_file():
        return {"_missing": True, "path": rel}
    return json.loads(path.read_text(encoding="utf-8"))


def evaluate() -> dict:
    checklist = load_json("docs/migration/STREAM0_CLOSEOUT_CHECKLIST.json")
    questions = load_json("docs/migration/STREAM0_OPEN_QUESTIONS.json")
    errors: list[str] = []
    notes: list[str] = []
    checklist_items = checklist.get("items", []) if isinstance(checklist, dict) else []
    question_items = questions.get("questions", []) if isinstance(questions, dict) else []
    if not isinstance(checklist_items, list):
        errors.append("closeout_checklist_items_must_be_list")
        checklist_items = []
    if not isinstance(question_items, list):
        errors.append("open_questions_must_be_list")
        question_items = []
    valid_terminal = {"CLOSED", "DEFERRED"}
    invalid_checklist = []
    for item in checklist_items:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            invalid_checklist.append("malformed_item")
            continue
        if item.get("status") not in valid_terminal:
            invalid_checklist.append(item["id"])
        elif item.get("status") == "DEFERRED" and not all(
            isinstance(item.get(k), str) and item[k].strip()
            for k in ("owner", "due_date", "backlog_id")
        ):
            invalid_checklist.append(item["id"] + ":deferred_metadata_missing")
    if invalid_checklist:
        notes.append("nonterminal_checklist_items=" + ",".join(invalid_checklist))

    if checklist.get("_missing"):
        errors.append("missing_closeout_checklist")
    if questions.get("_missing"):
        errors.append("missing_open_questions_register")

    policy = ROOT / "docs/governance/RELEASE_POLICY_v1.0.md"
    if not policy.is_file():
        errors.append("missing_release_policy")
    else:
        text = policy.read_text(encoding="utf-8")
        if "DENY" not in text or "does **not** authorize release" not in text and "does not authorize release" not in text:
            # soft check — require DENY default language
            if "Default:** **DENY" not in text and "Default: **DENY" not in text and "DENY release" not in text:
                errors.append("release_policy_missing_deny_default")

    blockers = ROOT / "docs/migration/PLATFORM_BLOCKERS_2026-12-22.md"
    if not blockers.is_file():
        errors.append("missing_platform_blockers_register")

    ratification_template = ROOT / "docs/decisions/TEMPLATE_RATIFICATION_DECISION.md"
    if not ratification_template.is_file():
        errors.append("missing_ratification_template")

    constitution_mainish = (ROOT / "GENESIS_CONSTITUTION.md").is_file()
    law = (ROOT / "docs/principles/LAW_OF_INTEGRITY_PRESERVATION_v1.0.md").is_file()
    notes.append(f"constitution_present={constitution_mainish}")
    notes.append(f"integrity_law_present={law}")

    open_q = []
    deferred = []
    nonterminal_q = []
    answered = []
    if not questions.get("_missing"):
        for q in question_items:
            if not isinstance(q, dict) or not isinstance(q.get("id"), str):
                errors.append("malformed_open_question_record")
                continue
            st = q.get("status")
            if st == "DEFERRED":
                if not all(isinstance(q.get(k), str) and q[k].strip()
                           for k in ("owner", "due_date", "backlog_id")):
                    nonterminal_q.append(q["id"] + ":deferred_metadata_missing")
                else:
                    deferred.append(q["id"])
            elif st == "CLOSED":
                answered.append(q["id"])
            else:
                # ANSWERED_BLOCKED / ANSWERED_DENY describe an outcome,
                # not closure of the required action or decision.
                open_q.append(q["id"])
                nonterminal_q.append(q["id"] + ":" + str(st))

    # Mechanism pack readiness (process artifacts), not stream closed
    mechanism_ready = not errors
    stream_closed = (
        mechanism_ready and not open_q and not nonterminal_q
        and not invalid_checklist
        and all(item.get("status") in valid_terminal for item in checklist_items
                if isinstance(item, dict))
        and constitution_mainish and law
    )
    # stream_closed still false while Q-MERGE-7 / Q-RATIFICATION open — correct

    status = "PASS" if mechanism_ready else "FAIL"
    return {
        "schema": "genesis.stream0-closeout-evaluation.v1",
        "status": status,
        "mechanism_pack_ready": mechanism_ready,
        "stream0_closed": stream_closed,
        "open_question_ids": open_q,
        "nonterminal_question_details": nonterminal_q,
        "nonterminal_checklist_ids": invalid_checklist,
        "deferred_question_ids": deferred,
        "answered_question_ids": answered,
        "errors": errors,
        "notes": notes,
        "release_authorized": False,
        "non_claim": "This evaluation does not authorize production release or ratification.",
    }


def main() -> int:
    result = evaluate()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
