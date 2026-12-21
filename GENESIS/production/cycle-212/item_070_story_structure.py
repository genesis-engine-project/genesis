"""WP01 / GEN-PROD-070 — deterministic story-structure compiler.

Source title is preserved verbatim. This module validates a proposed story spine;
it does not invent story content or approve creative decisions.

Волна 3 (2026-12-22) — аддитивные проверки мировых практик (обратная
совместимость: входы прежнего контракта остаются валидными):
- привязка approval_record (GEN-PROD-069, decision=APPROVED, точный хеш
  concept_package_ref) — строго при наличии поля; без него — предупреждение;
- семейства структур structure_families (Story Spine / Harmon Circle /
  кишотэнку, S5-S8): объявляются до выбора (AS-RV-9); фазы выбранного
  семейства покрываются битами family_phase в каноническом порядке;
- причинные звенья causal_links (GOAP, Orkin 2005): причина предшествует
  следствию по order, без дублей и петель; для семейств с
  requires_causal_chain=true у каждого бита после первого есть производитель;
- поворотные точки turning_points (>=2, в >=2 фазах) и арки character_arcs
  с проверкой ссылок; предупреждение, если ни одна арка не проходит через
  поворотную точку.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any
import hashlib
import json

SOURCE_ID = 70
SOURCE_TITLE = "Формирование общей структуры истории."
ALGORITHM_VERSION = "1.0.0"
REQUIRED_PHASES = ("beginning", "development", "climax", "resolution")
REQUIRED_FIELDS = ("project_id", "concept_id", "concept_package_ref", "version",
                   "prepared_by", "prepared_on", "target_duration_seconds", "phases",
                   "beats", "human_review")
MAX_BEATS = 120
MAX_RETRIES = 2

@dataclass(frozen=True)
class StoryStructureResult:
    source_id: int
    source_title: str
    algorithm_version: str
    status: str
    structure: dict[str, Any]
    errors: tuple[str, ...]
    warnings: tuple[str, ...]
    output_sha256: str


def _canonical_hash(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def compile_story_structure(data: dict[str, Any]) -> dict[str, Any]:
    """Compile and validate a four-phase story spine.

    Inputs are explicit human-authored phase summaries and ordered beats.
    No external side effects occur; repeated calls with the same input are
    idempotent. Retry budget for upstream authoring is zero here; validation
    failures return actionable errors and never auto-rewrite creative content.
    """
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        data = {}
        errors.append("input must be an object")
    for key in REQUIRED_FIELDS:
        if key not in data:
            errors.append(f"{key} is required")
    for key in ("project_id", "concept_id", "concept_package_ref", "version",
                "prepared_by", "prepared_on"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            errors.append(f"{key} must be a non-empty string")
    duration = data.get("target_duration_seconds")
    if not isinstance(duration, int) or isinstance(duration, bool) or duration <= 0:
        errors.append("target_duration_seconds must be a positive integer")
    phases = data.get("phases")
    if not isinstance(phases, dict):
        errors.append("phases must be an object")
        phases = {}
    if set(phases) != set(REQUIRED_PHASES):
        errors.append("phases must contain exactly beginning, development, climax, resolution")
    phase_order = []
    for name in REQUIRED_PHASES:
        phase = phases.get(name)
        if not isinstance(phase, dict):
            errors.append(f"phases.{name} must be an object")
            continue
        for key in ("summary", "dramatic_function", "entry_state", "exit_state"):
            if not isinstance(phase.get(key), str) or not phase[key].strip():
                errors.append(f"phases.{name}.{key} is required")
        refs = phase.get("evidence_refs")
        if not isinstance(refs, list) or not refs or any(not isinstance(x, str) or not x.strip() for x in refs):
            errors.append(f"phases.{name}.evidence_refs must be a non-empty list")
        phase_order.append(name)
    beats = data.get("beats")
    if not isinstance(beats, list) or not beats:
        errors.append("beats must be a non-empty list")
        beats = []
    if len(beats) > MAX_BEATS:
        errors.append(f"beats exceeds maximum of {MAX_BEATS}")
    beat_ids: set[str] = set()
    previous_order = 0
    allocated = 0
    known_phase = set(REQUIRED_PHASES)
    for index, beat in enumerate(beats):
        if not isinstance(beat, dict):
            errors.append(f"beats[{index}] must be an object")
            continue
        for key in ("beat_id", "phase", "title", "description", "dramatic_function", "owner_id"):
            if not isinstance(beat.get(key), str) or not beat[key].strip():
                errors.append(f"beats[{index}].{key} is required")
        beat_id = beat.get("beat_id")
        if isinstance(beat_id, str):
            if beat_id in beat_ids:
                errors.append(f"duplicate beat_id: {beat_id}")
            beat_ids.add(beat_id)
        if beat.get("phase") not in known_phase:
            errors.append(f"beats[{index}].phase is invalid")
        order = beat.get("order")
        if not isinstance(order, int) or isinstance(order, bool) or order <= previous_order:
            errors.append(f"beats[{index}].order must be a strictly increasing positive integer")
        else:
            previous_order = order
        seconds = beat.get("duration_seconds")
        if not isinstance(seconds, int) or isinstance(seconds, bool) or seconds < 0:
            errors.append(f"beats[{index}].duration_seconds must be a non-negative integer")
        else:
            allocated += seconds
        refs = beat.get("evidence_refs")
        if not isinstance(refs, list) or not refs or any(not isinstance(x, str) or not x.strip() for x in refs):
            errors.append(f"beats[{index}].evidence_refs must be a non-empty list")
        if not isinstance(beat.get("character_ids"), list):
            errors.append(f"beats[{index}].character_ids must be a list")
    if isinstance(duration, int) and not isinstance(duration, bool) and duration > 0:
        if allocated > duration:
            errors.append("beat durations exceed target_duration_seconds")
        elif allocated < duration:
            warnings.append(f"{duration - allocated} seconds remain unallocated")
    if isinstance(beats, list):
        present = {b.get("phase") for b in beats if isinstance(b, dict)}
        missing = [p for p in REQUIRED_PHASES if p not in present]
        if missing:
            errors.append("at least one beat required in each phase: " + ", ".join(missing))

    # --- Волна 3 (2026-12-22): аддитивные проверки мировых практик. --------
    # Все поля опциональны: входы прежнего контракта остаются валидными.
    order_of: dict[str, int] = {}
    if isinstance(beats, list):
        for b in beats:
            if isinstance(b, dict) and isinstance(b.get("beat_id"), str) \
                    and isinstance(b.get("order"), int) and not isinstance(b.get("order"), bool):
                order_of[b["beat_id"]] = b["order"]

    # 1) Привязка к утверждению концепции (GEN-PROD-069): строго при наличии.
    approval = data.get("approval_record")
    if approval is not None:
        if not isinstance(approval, dict) or approval.get("item_id") != "GEN-PROD-069":
            errors.append("approval_record must be a GEN-PROD-069 Concept Approval Record")
        elif approval.get("decision") != "APPROVED":
            errors.append("approval_record.decision must be APPROVED for story structure")
        elif approval.get("concept_package_ref") != data.get("concept_package_ref"):
            errors.append("concept_package_ref does not bind the approval_record")
    else:
        warnings.append("approval_record absent: structure is not bound to a "
                        "GEN-PROD-069 approval record in this request")

    # 2) Семейства структур (волна 2, S5-S8): объявляются до выбора (AS-RV-9).
    family: dict | None = None
    fam_cfg = data.get("structure_families")
    if fam_cfg is not None:
        if not isinstance(fam_cfg, dict):
            errors.append("structure_families must be an object")
        else:
            declared = fam_cfg.get("declared")
            selected = fam_cfg.get("selected_family_id")
            if not isinstance(declared, list) or len(declared) < 2:
                errors.append("structure_families.declared must list at least two families")
            else:
                seen_fam: list[str] = []
                for i, fam in enumerate(declared):
                    if not isinstance(fam, dict):
                        errors.append(f"structure_families.declared[{i}] must be an object")
                        continue
                    fid = fam.get("id")
                    if not isinstance(fid, str) or not fid.strip():
                        errors.append(f"structure_families.declared[{i}].id is required")
                    elif fid in seen_fam:
                        errors.append(f"structure_families.declared duplicates {fid}")
                    else:
                        seen_fam.append(fid)
                    phs = fam.get("phases")
                    if not isinstance(phs, list) or len(phs) < 2 or \
                            any(not isinstance(x, str) or not x.strip() for x in phs):
                        errors.append(f"structure_families.declared[{i}].phases must be "
                                      "a list of at least two strings")
                    if not isinstance(fam.get("requires_causal_chain"), bool):
                        errors.append(f"structure_families.declared[{i}].requires_causal_chain "
                                      "must be boolean")
                    if isinstance(fid, str) and fid == selected:
                        family = fam
                if not isinstance(selected, str) or not selected.strip():
                    errors.append("structure_families.selected_family_id is required")
                elif family is None:
                    errors.append(f"structure_families.selected_family_id {selected!r} "
                                  "is not among declared families")
            if isinstance(selected, str) and all(
                    not isinstance(f, dict) or f.get("requires_causal_chain") is not False
                    for f in (declared or []) if isinstance(f, dict)) and declared:
                warnings.append("all declared families require a causal chain; consider a "
                                "non-conflict family (kishotenketsu) for structural "
                                "diversity (S2/S8)")
        # Покрытие фаз выбранного семейства битами (если биты помечены family_phase).
        if isinstance(family, dict) and isinstance(family.get("phases"), list) \
                and isinstance(beats, list):
            fam_phases = family["phases"]
            tagged = [(b.get("order"), b) for b in beats if isinstance(b, dict)
                      and b.get("family_phase") is not None]
            if tagged:
                for _, b in tagged:
                    if b.get("family_phase") not in fam_phases:
                        errors.append(f"beats[{b.get('beat_id')}].family_phase "
                                      f"{b.get('family_phase')!r} is not a phase of family "
                                      f"{family.get('id')!r}")
                covered = {b.get("family_phase") for _, b in tagged}
                not_covered = [p for p in fam_phases if p not in covered]
                if not_covered:
                    errors.append("family phases not covered by any beat: "
                                  + ", ".join(not_covered))
                firsts: dict[str, int] = {}
                for order_key, b in sorted(tagged, key=lambda t: t[0]):
                    firsts.setdefault(b.get("family_phase"), order_key)
                ordered = sorted(fam_phases, key=lambda p: firsts.get(p, 10**12))
                if ordered != fam_phases:
                    errors.append("family phase order violated: first occurrences do not "
                                  "follow the declared phase order")

    # 3) Причинные звенья (GOAP, Orkin 2005): только вперёд, без дублей и петель.
    causal = data.get("causal_links")
    links_valid = False
    if causal is not None:
        if not isinstance(causal, list) or not causal:
            errors.append("causal_links must be a non-empty list")
        else:
            links_valid = True
            seen_pairs: set[tuple[str, str]] = set()
            for i, link in enumerate(causal):
                if not isinstance(link, dict):
                    errors.append(f"causal_links[{i}] must be an object")
                    links_valid = False
                    continue
                src, dst = link.get("from_beat_id"), link.get("to_beat_id")
                expl = link.get("causal_explanation")
                if not isinstance(expl, str) or not expl.strip():
                    errors.append(f"causal_links[{i}].causal_explanation is required")
                if not isinstance(src, str) or not isinstance(dst, str) \
                        or src not in order_of or dst not in order_of:
                    errors.append(f"causal_links[{i}] references unknown beat")
                    links_valid = False
                    continue
                if src == dst:
                    errors.append(f"causal_links[{i}] is a self-loop")
                    links_valid = False
                    continue
                if (src, dst) in seen_pairs:
                    errors.append(f"causal_links[{i}] duplicates {src}->{dst}")
                    links_valid = False
                seen_pairs.add((src, dst))
                if order_of[src] >= order_of[dst]:
                    errors.append(f"causal_links[{i}] {src}->{dst} points backwards in "
                                  "narrative order (cause must precede effect)")
                    links_valid = False
            if links_valid and isinstance(family, dict) and family.get("requires_causal_chain") \
                    and isinstance(beats, list):
                chain = sorted((b for b in beats if isinstance(b, dict)
                                and isinstance(b.get("beat_id"), str)),
                               key=lambda b: order_of.get(b["beat_id"], 0))
                for b in chain[1:]:
                    bid = b["beat_id"]
                    if not any(isinstance(l, dict) and l.get("to_beat_id") == bid
                               for l in causal if isinstance(l, dict)):
                        errors.append(f"beat {bid} has no causal producer "
                                      "(requires_causal_chain=true)")

    # 4) Поворотные точки и арки персонажей (аддитивно).
    turning = data.get("turning_points")
    arcs = data.get("character_arcs")
    phase_of: dict[str, str] = {}
    if isinstance(beats, list):
        phase_of = {b.get("beat_id"): b.get("phase") for b in beats
                    if isinstance(b, dict) and isinstance(b.get("beat_id"), str)}
    if turning is not None:
        if not isinstance(turning, list) or len(turning) < 2 or \
                any(not isinstance(t, str) or t not in order_of for t in turning):
            errors.append("turning_points must list at least two existing beat ids")
        else:
            span = {phase_of.get(t) for t in turning}
            if len(span) < 2:
                errors.append("turning points must span at least two phases")
            if isinstance(arcs, list) and arcs and all(isinstance(a, dict) for a in arcs):
                hit = any(isinstance(a.get("beat_refs"), list)
                          and set(a["beat_refs"]) & set(turning) for a in arcs)
                if not hit:
                    warnings.append("no character arc passes through a turning point")
    if arcs is not None:
        if not isinstance(arcs, list) or not arcs:
            errors.append("character_arcs must be a non-empty list")
        else:
            for i, arc in enumerate(arcs):
                if not isinstance(arc, dict):
                    errors.append(f"character_arcs[{i}] must be an object")
                    continue
                for key in ("character_id", "starting_state", "ending_state",
                            "change_description"):
                    if not isinstance(arc.get(key), str) or not arc[key].strip():
                        errors.append(f"character_arcs[{i}].{key} is required")
                arc_refs = arc.get("beat_refs")
                if not isinstance(arc_refs, list) or not arc_refs:
                    errors.append(f"character_arcs[{i}].beat_refs must be a non-empty list")
                else:
                    for r in arc_refs:
                        if not isinstance(r, str) or r not in order_of:
                            errors.append(f"character_arcs[{i}] references unknown beat {r!r}")
    # --- конец волны 3 -----------------------------------------------------

    review = data.get("human_review")
    if not isinstance(review, dict):
        errors.append("human_review must be an object")
        review = {}
    if review.get("status") not in {"not_reviewed", "revise", "approved"}:
        errors.append("human_review.status must be not_reviewed, revise or approved")
    if review.get("status") == "approved":
        for key in ("reviewer_id", "decision_ref", "reviewed_at"):
            if not isinstance(review.get(key), str) or not review[key].strip():
                errors.append(f"human_review.{key} required for approval")
    if review.get("status") == "revise":
        warnings.append("human review requests revision")
    source_refs = data.get("source_refs", [])
    if not isinstance(source_refs, list) or any(not isinstance(x, str) or not x.strip() for x in source_refs):
        errors.append("source_refs must be a list of non-empty strings")
    structure = {
        "project_id": data.get("project_id"),
        "concept_id": data.get("concept_id"),
        "concept_package_ref": data.get("concept_package_ref"),
        "version": data.get("version"),
        "target_duration_seconds": duration,
        "phases": phases,
        "beats": beats,
        "source_refs": source_refs,
        "human_review": review,
    }
    # Волна 3: аддитивные поля попадают в структуру только при наличии.
    for opt_key, opt_value in (
            ("approval_record", approval if isinstance(approval, dict) else None),
            ("structure_families", fam_cfg if isinstance(fam_cfg, dict) else None),
            ("causal_links", causal if isinstance(causal, list) else None),
            ("turning_points", turning if isinstance(turning, list) else None),
            ("character_arcs", arcs if isinstance(arcs, list) else None),
    ):
        if opt_value is not None:
            structure[opt_key] = opt_value
    status = "BLOCKED_WITH_EVIDENCE" if errors else (
        "HUMAN_APPROVAL_REQUIRED" if review.get("status") != "approved" else "IMPLEMENTED"
    )
    result = {
        "source_id": SOURCE_ID, "source_title": SOURCE_TITLE,
        "algorithm_version": ALGORITHM_VERSION, "status": status,
        "structure": structure, "errors": errors, "warnings": warnings,
    }
    result["output_sha256"] = _canonical_hash(result)
    return result


def validate_story_structure(data: dict[str, Any]) -> dict[str, Any]:
    """Adapter entry point; no file/network writes, safe to retry (budget=2)."""
    return compile_story_structure(data)
