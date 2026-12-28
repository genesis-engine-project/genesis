#!/usr/bin/env python3
"""Сингулярный генеративный контур GENESIS — не «парадигма», а роли модулей.

Принципы (ориентир 2025–2026, не вендор и не чужие веса):
  1. Парадигма = роль в стеке, не школа
  2. «Латент» = операционный интерфейс управления (у нас: layout + model_sheets)
  3. Цели обучения сходятся — у нас цели сборки сходятся в gates
  4. Transformer/U-Net как роли → у нас: planner (contract) + spatial assembler (art)
  5. Preference/taste = отдельный слой (hero_sim, silence, loudness)
  6. Joint multimodal = один контракт → art + voice + master
  7. Единица — контур, не одна модель

Дом: нет внешних diffusion/VAE-весов. Генерация кадров — singular_offline_art
(детерминированный layout→pixels + image-ref). Голос — local_tts.
Когда появятся свои веса — слоты encoder/generator заполняются без смены контура.

Схема ролей:
  encoder/space   → scenario_to_contract + MODEL_SHEETS  (задаёт пространство)
  planner         → contract scenes/shots/timing           (глобальная семантика)
  generator/art   → singular_offline_art (layout.v1)      (динамика кадра)
  generator/voice → local_tts                             (динамика речи)
  preference      → hero_similarity + silence + loudness  (что считается годным)
  conditioning    → prompt, refs, zoom, ref_strength      (интерфейс управления)
  feedback        → provenance.json                       (петля факта)

    python tools/singular_contour.py --provenance work/provenance.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROLES = {
    "encoder_space": {
        "principle": "VAE-as-infrastructure → у нас пространство = contract + model_sheets",
        "house": ["scenario_to_contract", "MODEL_SHEETS", "model_sheets in contract"],
    },
    "planner": {
        "principle": "global semantics / long context role (transformer-analogue in pipeline)",
        "house": ["contract scenes/shots", "timing from lines"],
    },
    "generator_art": {
        "principle": "spatial assembly + multi-scale (U-Net-analogue role, not U-Net weights)",
        "house": ["singular_offline_art", "singular.layout.v1", "image-ref anchor"],
    },
    "generator_voice": {
        "principle": "discrete sequential emission (autoregression-analogue at pipeline grain)",
        "house": ["local_tts"],
    },
    "preference": {
        "principle": "taste/alignment as separate layer over any generator",
        "house": ["hero_similarity", "silence gate", "loudness", "blank/flash"],
    },
    "conditioning": {
        "principle": "latent/control interface: who=refs, where=layout, what=prompt",
        "house": ["--refs", "--prompt", "--ref-strength", "--zoom", "layout zones"],
    },
    "feedback": {
        "principle": "contour evolves by recorded fact, not by silent run",
        "house": ["provenance.json", "accountability records"],
    },
    "joint_multimodal": {
        "principle": "one latent decision (contract) → projections art+voice+master",
        "house": ["produce_episode", "real_video_engine assemble"],
    },
}

# Чего в доме ещё нет (честно)
ABSENT = [
    "обученные VAE/diffusion/flow weights для кадров (нет .safetensors в genesis)",
    "adversarial regularizer как отдельный модуль",
    "preference model (ImageReward-класс) — только rule gates",
    "единый neural latent для audio+image",
]


def evaluate_provenance(prov: dict) -> dict:
    """Сводит факт прогона к ролям контура."""
    files = prov.get("files") or []
    has_art = any("art/" in str(f.get("file", "")) and str(f.get("file", "")).endswith(".png") for f in files)
    has_voice = any(str(f.get("file", "")).endswith(".wav") for f in files)
    has_refs = bool(prov.get("references"))
    sims = [f.get("hero_similarity") for f in files if f.get("hero_similarity")]
    gates = prov.get("gates") or prov.get("qa") or {}
    # produce may nest verification differently
    status = prov.get("status") or ("TEST_ONLY" if prov.get("test_only") else "UNKNOWN")
    # preference layer: house rules → scalar 0..1 (не ImageReward)
    checks = prov.get("checks") or {}
    gate_vals = []
    for key in ("ok_blank", "ok_flash", "ok"):
        # nested loudness/silence/audio_duration
        pass
    for section in ("loudness", "silence", "audio_duration", "artifact_stability"):
        block = checks.get(section) if isinstance(checks, dict) else None
        if isinstance(block, dict) and "ok" in block:
            gate_vals.append(1.0 if block["ok"] else 0.0)
    # blank/flash sometimes flat
    if isinstance(checks, dict):
        if "ok_blank" in checks:
            gate_vals.append(1.0 if checks["ok_blank"] else 0.0)
        if "ok_flash" in checks:
            gate_vals.append(1.0 if checks["ok_flash"] else 0.0)
        frames = checks.get("frames") or {}
        if isinstance(frames, dict):
            if "ok_blank" in frames:
                gate_vals.append(1.0 if frames["ok_blank"] else 0.0)
            if "ok_flash" in frames:
                gate_vals.append(1.0 if frames["ok_flash"] else 0.0)
        if checks.get("audio_stream") is True:
            gate_vals.append(1.0)
        elif checks.get("audio_stream") is False:
            gate_vals.append(0.0)
    hero_scores = []
    for s in sims:
        if isinstance(s, dict):
            if "worst" in s and s["worst"] is not None:
                hero_scores.append(float(s["worst"]))
            elif s.get("ok") is True:
                hero_scores.append(1.0)
            elif s.get("ok") is False:
                hero_scores.append(0.0)
    pref = {
        "hero_mean": (sum(hero_scores) / len(hero_scores)) if hero_scores else None,
        "gates_mean": (sum(gate_vals) / len(gate_vals)) if gate_vals else None,
        "n_hero": len(hero_scores),
        "n_gates": len(gate_vals),
    }
    parts = [x for x in (pref["hero_mean"], pref["gates_mean"]) if x is not None]
    pref["score"] = (sum(parts) / len(parts)) if parts else None

    return {
        "schema": "singular.contour.eval.v1",
        "roles_present": {
            "encoder_space": has_refs,
            "generator_art": has_art,
            "generator_voice": has_voice,
            "preference_hero": bool(sims),
            "feedback": True,
            "joint": has_art and has_voice,
        },
        "test_only": bool(prov.get("test_only")),
        "status": status,
        "preference_samples": len(sims),
        "preference": pref,
        "absent_neural": ABSENT,
        "roles_catalog": {k: v["principle"] for k, v in ROLES.items()},
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--provenance", type=Path, help="provenance.json прогона")
    ap.add_argument("--dump-roles", action="store_true")
    a = ap.parse_args()
    if a.dump_roles:
        print(json.dumps({"roles": ROLES, "absent": ABSENT}, ensure_ascii=False, indent=2))
        return
    if not a.provenance or not a.provenance.is_file():
        raise SystemExit("нужен --provenance work/provenance.json или --dump-roles")
    prov = json.loads(a.provenance.read_text(encoding="utf-8"))
    ev = evaluate_provenance(prov)
    print(json.dumps(ev, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
