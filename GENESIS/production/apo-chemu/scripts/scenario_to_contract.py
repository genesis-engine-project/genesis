#!/usr/bin/env python3
"""Текст сценария -> контракт эпизода для real_video_engine.

Формат (одна директива на строку, '#' - комментарий):
    ЭПИЗОД: 999
    НАЗВАНИЕ: Заголовок
    СЦЕНА: Название сцены
    КАДР: что в кадре | герои: Тим, Мира | сек: 6 | зум: in
    МОДЕЛЬ: подпись плашки (к последнему кадру)
    ТИШИНА: да            (задуманная пауза в этом кадре)
    ТИМ: реплика
'сек' и 'зум' необязательны. Без 'сек' длина кадра считается по репликам.
"""
from __future__ import annotations

import argparse
import json
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import real_video_engine as engine  # noqa: E402

CAST = {"тим": "tim", "мира": "mira", "бип": "beep", "пиксель": "pixel", "бублик": "bublik"}
LEAD, GAP, TAIL, BRAND_S, MIN_SHOT = 0.5, 0.4, 0.6, 5.0, 3.0
MAX_SILENCE_S = 5.0
CHARS_PER_S = 13.0  # оценка длины реплики, пока нет WAV


class ScenarioError(ValueError):
    pass


def _parse_shot(body: str, line_no: int) -> dict:
    parts = [p.strip() for p in body.split("|")]
    shot = {"composition": parts[0], "cast": [], "sec": None, "zoom": "in",
            "lines": [], "chip": None, "quiet": False, "line_no": line_no}
    if not parts[0]:
        raise ScenarioError(f"строка {line_no}: пустое описание кадра")
    for part in parts[1:]:
        key, sep, value = part.partition(":")
        key, value = key.strip().lower(), value.strip()
        if not sep:
            raise ScenarioError(f"строка {line_no}: ожидается 'ключ: значение', получено '{part}'")
        if key == "герои":
            for name in filter(None, (n.strip() for n in value.split(","))):
                if name.lower() not in CAST or CAST[name.lower()] not in engine.CHAR_PROMPTS:
                    raise ScenarioError(f"строка {line_no}: неизвестный герой '{name}'")
                shot["cast"].append(CAST[name.lower()])
        elif key == "сек":
            try:
                shot["sec"] = float(value.replace(",", "."))
            except ValueError:
                raise ScenarioError(f"строка {line_no}: 'сек' не число") from None
        elif key == "зум" and value in ("in", "out", "subtle"):
            shot["zoom"] = value
        else:
            raise ScenarioError(f"строка {line_no}: неизвестный параметр '{part}'")
    return shot


def parse(text: str) -> dict:
    doc = {"episode_no": None, "title": "", "scenes": []}
    shot = None
    for line_no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition(":")
        key, value = key.strip().upper(), value.strip()
        if not sep or not value:
            raise ScenarioError(f"строка {line_no}: не понимаю '{line}'")
        if key == "ЭПИЗОД":
            if not value.isdigit() or int(value) < 1:
                raise ScenarioError(f"строка {line_no}: номер эпизода - целое число от 1")
            doc["episode_no"] = int(value)
        elif key == "НАЗВАНИЕ":
            doc["title"] = value
        elif key == "СЦЕНА":
            doc["scenes"].append({"title": value, "shots": []})
            shot = None
        elif key == "КАДР":
            if not doc["scenes"]:
                raise ScenarioError(f"строка {line_no}: КАДР до первой СЦЕНЫ")
            shot = _parse_shot(value, line_no)
            doc["scenes"][-1]["shots"].append(shot)
        elif shot is None:
            raise ScenarioError(f"строка {line_no}: реплика или плашка до КАДРА")
        elif key == "МОДЕЛЬ":
            shot["chip"] = value
        elif key == "ТИШИНА" and value.lower() == "да":
            shot["quiet"] = True
        elif key.lower() in CAST:
            shot["lines"].append((key, value))
        else:
            raise ScenarioError(f"строка {line_no}: неизвестный говорящий '{key}'")
    if doc["episode_no"] is None:
        raise ScenarioError("нет строки ЭПИЗОД")
    if not doc["scenes"] or any(not s["shots"] for s in doc["scenes"]):
        raise ScenarioError("нужна хотя бы одна СЦЕНА, и в каждой хотя бы один КАДР")
    return doc


def _wav_seconds(path: Path) -> float | None:
    if not path.is_file():
        return None
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def build(text: str, root: Path | None = None) -> tuple[dict, list[str]]:
    """Вернуть (контракт, список ещё не записанных реплик)."""
    root = engine.APO if root is None else root
    doc = parse(text)
    ep = f"ep{doc['episode_no']:03d}"
    art, chips, scenes, dubs, missing, quiet = [], [], [], [], [], []
    t = 0.0
    for s_no, scene in enumerate(doc["scenes"], 1):
        start, shots = t, []
        for k, shot in enumerate(scene["shots"], 1):
            art_id = f"s{s_no}_{k}"
            cursor = t + LEAD
            for speaker, phrase in shot["lines"]:
                rel = f"assets/audio/{ep}/v{len(dubs) + 1:02d}_s{s_no}_{CAST[speaker.lower()]}.wav"
                dur = _wav_seconds(root / rel)
                if dur is None:
                    dur = max(1.0, len(phrase) / CHARS_PER_S)
                    missing.append(rel)
                dubs.append({"file": rel, "at_s": round(cursor, 3), "dur_s": round(dur, 3),
                             "speaker": speaker, "text": phrase})
                cursor += dur + GAP
            need = max(MIN_SHOT, cursor - GAP + TAIL - t) if shot["lines"] else MIN_SHOT
            span = shot["sec"] if shot["sec"] is not None else need
            if shot["lines"] and span + 1e-6 < cursor - GAP - t:
                raise ScenarioError(
                    f"строка {shot['line_no']}: реплики не помещаются в {span:g} с")
            end = round(t + span, 3)
            entry = {"img": art_id, "from_s": t, "to_s": end, "zoom": shot["zoom"]}
            if shot["chip"]:
                entry["chip"] = f"chip_{art_id}"
                chips.append({"id": entry["chip"], "text": f"МОДЕЛЬ · {shot['chip']}"})
            sheets = {c: engine.MODEL_SHEETS[c] for c in shot["cast"] if c in getattr(engine, "MODEL_SHEETS", {})}
            art.append({"file": art_id,
                        "spec": {"composition": shot["composition"], "cast": shot["cast"],
                                 "model_sheets": sheets, "zoom": shot["zoom"]}})
            shots.append(entry)
            if shot["quiet"]:
                quiet.append([t, end])
            t = end
        scenes.append({"n": s_no, "title": scene["title"], "from_s": start, "to_s": t,
                       "shots": shots})
    duration = round(t + BRAND_S, 3)
    cfg = {"schema": "genesis-episode-contract", "episode": f"apo-chemu-{doc['episode_no']:03d}",
           "episode_dir": ep, "episode_no": doc["episode_no"], "title": doc["title"],
           "duration_s": duration, "brand_start_s": t, "art": art, "chips": chips,
           "scenes": scenes, "dubs": dubs, "sfx": [], "beds": [],
           "silence_check": {"max_s": MAX_SILENCE_S, "planned": quiet + [[t, duration]]},
           "shorts": {"hook_s": min(38.0, duration), "discovery_from_s": 0.0,
                      "discovery_s": min(80.0, duration)},
           "thumb": {"base": art[0]["file"], "caption": doc["title"],
                     "file": f"{ep}_thumb_1280x720_v1.jpg"}}
    engine.validate_contract(cfg)
    return cfg, missing


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("scenario", type=Path)
    ap.add_argument("-o", "--out", type=Path, required=True)
    a = ap.parse_args()
    try:
        cfg, missing = build(a.scenario.read_text(encoding="utf-8-sig"))
    except ScenarioError as exc:
        sys.exit(f"[scenario] FAIL: {exc}")
    a.out.write_text(engine.serialize_json_document(cfg), encoding="utf-8")
    print(f"[scenario] {a.out}: кадров {len(cfg['art'])}, {cfg['duration_s']} с")
    for rel in missing:
        print(f"[scenario] нет голоса: {rel}")


if __name__ == "__main__":
    main()
