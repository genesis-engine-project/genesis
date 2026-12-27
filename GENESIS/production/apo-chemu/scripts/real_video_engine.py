#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
МЕХАНИЗМ РЕАЛЬНОГО ВИДЕО «А ПОЧЕМУ?» (Real Video Engine) v1.0.0
================================================================

Самоходный производственный конвейер: от контрактного JSON эпизода до
проверенного мастер-файла с изображениями, голосами, звуком, монтажом и
доказанной продолжительностью. Ничего не изобретается заново: все практики
уже утверждены в репозитории и встроены сюда как код.

Интегрированные практики (не изобретать в каждом запуске — здесь они всегда):
  WBL v1.0 (Global Benchmark Layer)              — постоянный слой среды:
    W1 Disney-12 как базовая грамматика движения: только плавные медленные
       зумы, никакой дрожи (zoompan с фиксированным шагом).
    W2 Детская читаемость: главный объект крупный; чипы в зоне 9:16.
    W3 Никакого мерцания/стробоскопа: переходы только через xfade 0.5 c,
       затемнения мягкие; luma-flash-check обязателен на VERIFY.
    W4 Модель ≠ реальность: чип «МОДЕЛЬ» постоянен на модельных сценах.
    W5 dailies-QC культура: ни один файл не считается готовым без проверки;
       VERIFY производит машиночитаемые доказательства (QC-JSON).
    W6 Детерминированная сборка: параметры монтажа фиксированы в контракте,
       арт-кэш версионируется с sha256 (арт-манифест).
    W7 Границы неизменны: движок не переписывает сценарий, партитуру и
       реестр; он только реализует утверждённые контракты.
  AAPS границы циклов (F28–F38):
    ART  = ключевые кадры (layout/блокинг) по визуальному канону;
    ASSEMBLE = монтаж без смены контента (кроссфейды, чипы, марка);
    MIX  = только утверждённые G4-фонограммы, без пересинтеза;
    VERIFY = приёмка реальными проверками, не «файл существует».
  Правила ворот (PRODUCTION_GATES_G0_G7.md):
    PASS ставится только по доказательствам; незаписанные ролики не
    засчитываются; VERIFY пишет ffprobe/QC-отчёты в qc/.

CLI:
  python3 real_video_engine.py episodes/apo-chemu-002.json --stage art
  python3 real_video_engine.py episodes/apo-chemu-002.json --stage assemble --mode animatic
  python3 real_video_engine.py episodes/apo-chemu-002.json --stage assemble --mode master
  python3 real_video_engine.py episodes/apo-chemu-002.json --stage verify  --mode master
  python3 real_video_engine.py episodes/apo-chemu-002.json --stage package --mode master

Всё идемпотентно: повторный запуск не пересоздаёт существующие артефакты
(арт-кэш), кроме явного --force.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

APO = Path(__file__).resolve().parent.parent          # GENESIS/production/apo-chemu
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_BOOK = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------------------------------------------------------------- канон (VISUAL_CANON_v1.md)
STYLE_PREFIX = (
    "Детский обучающий мультсериал: объёмная стилизованная 3D-мультипликация "
    "с мягкими материалами, тёплая студийная палитра, дневной сад и мастерская, "
    "мягкие округлые формы, мягкий рассеянный свет без резких теней, крупная "
    "читаемая композиция. Без текста, без надписей, без букв и цифр в кадре."
)
SAFETY_SUFFIX = (
    " Настроение спокойное и доброжелательное; ничего пугающего; без вспышек."
)
CHAR_PROMPTS = {
    "tim": "мальчик 7 лет, растрёпанные светло-каштановые волосы, большие карие глаза, бирюзовое худи с белой нашивкой-компасом, синие джинсы, красные кроссовки",
    "mira": "девочка 8 лет, тёмно-каштановые волосы в два пучка по бокам, жёлтая куртка-ветровка со светоотражающими полосами, фиолетовый рюкзак",
    "beep": "маленький робот-капсула с белым корпусом, бирюзовый светящийся индикатор, экран-лицо с двумя овальными глазами, парит над землёй",
    "pixel": "кот с графитовой серой шерстью и зелёным ошейником",
    "bublik": "щенок с кремовой шерстью и оранжевым платком",
    "adult": "взрослый помощник в нейтральной серой рабочей одежде",
}

# Эталонные модельные листы (CHARACTER_MODEL_SHEETS_SPEC).
# Путь относительно APO. Отсутствие файла = FAIL при check_inputs.
MODEL_SHEETS = {
    "tim": "assets/model-sheets/MS_TIM_v1.png",
    "mira": "assets/model-sheets/MS_MIRA_v1.png",
    "beep": "assets/model-sheets/MS_BEEP_v1.png",
    "pixel": "assets/model-sheets/MS_PIXEL_v1.png",
    "bublik": "assets/model-sheets/MS_BUBLIK_v1.png",
}

# W3/W1: фиксированные параметры монтажа (детерминизм)
FPS = 25
XF = 0.5                       # длительность кроссфейда
ZOOM_RATE = 0.00045            # шаг зума за кадр (медленно)
ZOOM_MAX = 1.10
FADE_IN = 0.6
FADE_OUT = 1.6
SR = 24000                     # рабочая частота микса (дубли G4 — 24 кГц)
PEAK = 0.88                    # целевой пик мастера (практика G4/G6 EP001)


# ================================================================ утилиты

def sh(cmd: list[str], timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def ff(*args: str, timeout: int = 900) -> subprocess.CompletedProcess:
    return sh(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], timeout=timeout)


def run_ok(p: subprocess.CompletedProcess, what: str) -> None:
    if p.returncode != 0:
        sys.exit(f"[engine] FAIL: {what}\n{p.stderr[-2000:]}")


def serialize_json_document(payload: dict) -> str:
    """Serialize machine-readable evidence as strict JSON with a real final newline."""
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def episode_prefix(cfg: dict) -> str:
    episode_no = cfg.get("episode_no", 2)
    if not isinstance(episode_no, int) or isinstance(episode_no, bool) or episode_no < 1:
        raise ValueError("episode_no must be a positive integer")
    return f"ep{episode_no:03d}"


def master_filename(cfg: dict) -> str:
    """Derive the master name from the episode contract, not an EP002 constant."""
    name = cfg.get("master_filename", f"{episode_prefix(cfg)}_master_16x9_v1.mp4")
    if not isinstance(name, str) or Path(name).name != name or not name.endswith(".mp4"):
        raise ValueError("master_filename must be a safe .mp4 filename")
    return name


def _validate_production_relative_path(relative: Path, label: str) -> None:
    """Reject lexical traversal and symlinks that resolve outside the production root."""
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"{label} must stay inside production root")
    root = APO.resolve(strict=True)
    candidate = (root / relative).resolve(strict=False)
    if candidate != root and not candidate.is_relative_to(root):
        raise ValueError(f"{label} resolves outside production root")


def validate_contract(cfg: dict, *, check_inputs: bool = False) -> dict:
    """Validate an episode contract before any stage can mutate production files."""
    import math
    import re

    if not isinstance(cfg, dict) or cfg.get("schema") != "genesis-episode-contract":
        raise ValueError("unsupported episode contract schema")
    episode_dir = cfg.get("episode_dir")
    if not isinstance(episode_dir, str) or not re.fullmatch(r"ep[0-9]{3,}", episode_dir):
        raise ValueError("episode_dir must match epNNN and cannot contain path components")
    episode_no = cfg.get("episode_no")
    if isinstance(episode_no, bool) or not isinstance(episode_no, int) or episode_no < 1:
        raise ValueError("episode_no must be a positive integer")
    if episode_dir != f"ep{episode_no:03d}":
        raise ValueError("episode_dir and episode_no disagree")
    duration = cfg.get("duration_s")
    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not math.isfinite(duration) or duration <= 0:
        raise ValueError("duration_s must be finite and positive")
    master_filename(cfg)

    art = cfg.get("art")
    if not isinstance(art, list) or not art:
        raise ValueError("art must be a non-empty list")
    art_ids = set()
    for index, item in enumerate(art):
        if not isinstance(item, dict):
            raise ValueError(f"art[{index}] must be an object")
        name, spec = item.get("file"), item.get("spec")
        if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
            raise ValueError(f"art[{index}].file must be a safe asset identifier")
        if name in art_ids:
            raise ValueError(f"duplicate art identifier: {name}")
        art_ids.add(name)
        if not isinstance(spec, dict) or not isinstance(spec.get("composition"), str) or not spec["composition"].strip():
            raise ValueError(f"art[{index}].spec.composition is required")
        cast = spec.get("cast", [])
        if not isinstance(cast, list) or any(person not in CHAR_PROMPTS for person in cast):
            raise ValueError(f"art[{index}].spec.cast contains an unknown character")
        refs = spec.get("model_sheets")
        if refs is None:
            refs = {person: MODEL_SHEETS[person] for person in cast if person in MODEL_SHEETS}
            spec["model_sheets"] = refs
        if not isinstance(refs, dict):
            raise ValueError(f"art[{index}].spec.model_sheets must be an object")
        for person in cast:
            if person == "adult":
                continue
            rel = refs.get(person)
            if not rel:
                raise ValueError(f"art[{index}].spec.model_sheets missing entry for '{person}'")
            rel_norm = str(rel).replace("\\", "/")
            if ".." in Path(rel_norm).parts or Path(rel_norm).is_absolute():
                raise ValueError(f"art[{index}].spec.model_sheets['{person}'] must be relative path")
            if not rel_norm.startswith("assets/model-sheets/"):
                raise ValueError(
                    f"art[{index}].spec.model_sheets['{person}'] must live under assets/model-sheets/")
            if check_inputs and cfg.get("require_repo_model_sheets"):
                path = APO / rel
                if not path.is_file() or path.stat().st_size <= 0:
                    raise ValueError(f"model sheet missing or empty for '{person}': {rel}")

    chips = cfg.get("chips", [])
    if not isinstance(chips, list):
        raise ValueError("chips must be a list")
    chip_ids = {item.get("id") for item in chips if isinstance(item, dict)}
    scenes = cfg.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("scenes must be a non-empty list")
    shot_count = 0
    ordered_windows = []
    previous_scene_end = 0.0
    for index, scene in enumerate(scenes):
        if not isinstance(scene, dict) or not isinstance(scene.get("shots"), list) or not scene["shots"]:
            raise ValueError(f"scenes[{index}] must contain a non-empty shots list")
        scene_no = scene.get("n")
        if isinstance(scene_no, bool) or not isinstance(scene_no, int) or scene_no < 1:
            raise ValueError(f"scenes[{index}].n must be a positive integer")
        scene_start, scene_end = scene.get("from_s"), scene.get("to_s")
        if (any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
                for v in (scene_start, scene_end))
                or scene_start < 0 or scene_end <= scene_start or scene_end > duration + 0.02):
            raise ValueError(f"scenes[{index}] has an invalid timeline window")
        if abs(float(scene_start) - previous_scene_end) > 0.02:
            raise ValueError(f"scenes[{index}] creates a gap or overlap in the scene timeline")
        previous_scene_end = float(scene_end)
        scene_shot_start = None
        scene_shot_end = None
        for shot_index, shot in enumerate(scene["shots"]):
            label = f"scenes[{index}].shots[{shot_index}]"
            if not isinstance(shot, dict):
                raise ValueError(f"{label} must be an object")
            if shot.get("img") not in art_ids:
                raise ValueError(f"{label} references unknown art: {shot.get('img')!r}")
            start, end = shot.get("from_s"), shot.get("to_s")
            if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
                   for v in (start, end)) or start < 0 or end <= start or end > duration + 0.02:
                raise ValueError(f"{label} has an invalid timeline window")
            if shot.get("zoom", "in") not in ("in", "out", "subtle"):
                raise ValueError(f"{label}.zoom must be in, out or subtle")
            if scene_shot_start is None:
                scene_shot_start = float(start)
            scene_shot_end = float(end)
            ordered_windows.append((float(start), float(end), label))
            chip = shot.get("chip")
            if chip is not None and chip not in chip_ids:
                raise ValueError(f"{label} references unknown chip: {chip!r}")
            shot_count += 1
        if (abs(float(scene_start) - scene_shot_start) > 0.02
                or abs(float(scene_end) - scene_shot_end) > 0.02):
            raise ValueError(f"scenes[{index}] bounds do not match its first and last shot")
    brand_start = cfg.get("brand_start_s")
    if (isinstance(brand_start, bool) or not isinstance(brand_start, (int, float))
            or not math.isfinite(brand_start) or brand_start < 0 or brand_start >= duration):
        raise ValueError("brand_start_s must be inside episode duration")
    # ASSEMBLE concatenates shots in contract order; it does not seek to from_s.
    # Therefore the declared timeline must be gap-free and must end exactly where
    # the generated brand card begins, or the rendered film would silently drift.
    for index, (start, end, label) in enumerate(ordered_windows):
        expected_start = 0.0 if index == 0 else ordered_windows[index - 1][1]
        if abs(start - expected_start) > 0.02:
            raise ValueError(f"{label} creates a gap or overlap in the shot timeline")
    if abs(ordered_windows[-1][1] - float(brand_start)) > 0.02:
        raise ValueError("shot timeline must end at brand_start_s")

    audio_items = []
    for group in ("dubs", "sfx", "beds"):
        entries = cfg.get(group, [])
        if not isinstance(entries, list):
            raise ValueError(f"{group} must be a list")
        for index, item in enumerate(entries):
            if not isinstance(item, dict) or not isinstance(item.get("file"), str):
                raise ValueError(f"{group}[{index}].file is required")
            rel = Path(item["file"])
            _validate_production_relative_path(rel, f"{group}[{index}].file")
            audio_items.append(item["file"])
    jingle = cfg.get("jingle")
    if jingle:
        if not isinstance(jingle, dict) or not isinstance(jingle.get("file"), str):
            raise ValueError("jingle.file is required")
        rel = Path(jingle["file"])
        _validate_production_relative_path(rel, "jingle.file")
        audio_items.append(jingle["file"])

    shorts = cfg.get("shorts", {})
    if not isinstance(shorts, dict):
        raise ValueError("shorts must be an object")
    for key in ("hook_s", "discovery_from_s", "discovery_s"):
        value = shorts.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"shorts.{key} must be finite numeric")
    if shorts["hook_s"] <= 0 or shorts["discovery_from_s"] < 0 or shorts["discovery_s"] <= 0:
        raise ValueError("shorts windows must be positive and start non-negative")
    if shorts["hook_s"] > duration or shorts["discovery_from_s"] + shorts["discovery_s"] > duration + 0.02:
        raise ValueError("shorts windows exceed episode duration")

    silence = cfg.get("silence_check")
    if silence is not None:
        max_s = silence.get("max_s") if isinstance(silence, dict) else None
        if (isinstance(max_s, bool) or not isinstance(max_s, (int, float))
                or not math.isfinite(max_s) or max_s <= 0):
            raise ValueError("silence_check.max_s must be finite and positive")
        for window in silence.get("planned", []):
            if (not isinstance(window, list) or len(window) != 2
                    or not 0 <= window[0] < window[1] <= duration + 0.02):
                raise ValueError("silence_check.planned windows must be [from_s, to_s] inside episode")

    missing = []
    if check_inputs:
        for relative in audio_items:
            path = APO / relative
            if not path.is_file() or path.stat().st_size <= 44:
                missing.append(relative)
    if missing:
        raise FileNotFoundError("missing or empty production audio inputs: " + ", ".join(missing))
    return {"episode": cfg.get("episode"), "episode_dir": episode_dir,
            "duration_s": float(duration), "art_count": len(art),
            "scene_count": len(scenes), "shot_count": shot_count, "audio_input_count": len(audio_items),
            "missing_audio_inputs": missing, "status": "READY"}


def z_ai_image(prompt: str, out: Path, size: str = "1344x768", retries: int = 3) -> None:
    """Генерация ключевого кадра через платформенный T2I. W6: фикс. ретраи."""
    out.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(1, retries + 1):
        p = sh(["z-ai", "image", "-p", prompt, "-o", str(out), "-s", size], timeout=300)
        if p.returncode == 0 and out.exists() and out.stat().st_size > 40000:
            try:  # изображение не пустое и не «серый лист»
                im = Image.open(out).convert("RGB")
                colors = im.resize((64, 64)).getcolors(maxcolors=4096)
                if colors and len(colors) > 300:
                    return
            except Exception:
                pass
        time.sleep(6 * attempt)
        if out.exists():
            out.unlink()
    sys.exit(f"[engine] FAIL: ар-генерация не удалась после {retries} попыток: {out.name}")


def load_wav(path: Path) -> np.ndarray:
    """WAV → float32 mono @ SR (линейный ресемплинг при расхождении)."""
    with wave.open(str(path), "rb") as w:
        rate, nch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if sw != 2:
        raise ValueError(f"16-bit PCM expected, got {sw * 8}-bit audio: {path}")
    if rate <= 0 or nch <= 0 or not raw or len(raw) % (sw * nch):
        raise ValueError(f"invalid or empty PCM WAV stream: {path}")
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if nch > 1:
        data = data.reshape(-1, nch).mean(axis=1)
    if not len(data) or not np.isfinite(data).all():
        raise ValueError(f"audio contains no usable finite samples: {path}")
    if rate != SR:
        t_old = np.arange(len(data), dtype=np.float64) / rate
        t_new = np.arange(int(len(data) * SR / rate), dtype=np.float64) / SR
        data = np.interp(t_new, t_old, data).astype(np.float32)
    return data


def save_wav(path: Path, data: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(data, -1.0, 1.0) * 32767).astype("<i2").tobytes()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)


def place(buf: np.ndarray, d: np.ndarray, t0: float, gain: float = 1.0,
          fade_in: float = 0.012, fade_out: float = 0.012) -> None:
    """Класть дубль/SFX в буфер с микро-фейдами (анти-щёлчок)."""
    i0 = int(round(t0 * SR))
    if i0 >= len(buf):
        return
    n = min(len(d), len(buf) - i0)
    seg = d[:n].copy() * gain
    fi, fo = max(int(fade_in * SR), 1), max(int(fade_out * SR), 1)
    k = min(fi, n)
    seg[:k] *= np.linspace(0, 1, k, dtype=np.float32)
    k = min(fo, n)
    seg[n - k:] *= np.linspace(1, 0, k, dtype=np.float32)
    buf[i0:i0 + n] += seg


def norm_peak(d: np.ndarray, peak: float = PEAK) -> np.ndarray:
    m = float(np.max(np.abs(d))) or 1.0
    return (d / m * peak).astype(np.float32)


def ffprobe_json(path: Path) -> dict:
    p = sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])
    return json.loads(p.stdout or "{}")


def _validate_declared_audio_duration(label: str, declared_s: float, actual_s: float, tolerance_s: float = 0.02) -> None:
    """Reject dialogue whose source duration can drift beyond its cue window."""
    values = (declared_s, actual_s, tolerance_s)
    if not all(np.isfinite(value) for value in values):
        raise ValueError(f"{label}: declared, source and tolerance durations must be finite")
    if declared_s <= 0 or actual_s <= 0 or tolerance_s < 0:
        raise ValueError(f"{label}: durations must be positive and tolerance non-negative")
    if abs(actual_s - declared_s) > tolerance_s:
        raise ValueError(
            f"{label}: dialogue duration mismatch exceeds {tolerance_s:.3f}s: "
            f"contract={declared_s:.3f}s, source={actual_s:.3f}s"
        )


def _stream_duration_check(stream: dict | None, target_s: float, tolerance_s: float = 1.0) -> dict:
    """Return explicit duration evidence; missing stream duration is not a PASS."""
    raw = stream.get("duration") if isinstance(stream, dict) else None
    try:
        duration = float(raw)
    except (TypeError, ValueError):
        duration = float("nan")
    valid = bool(np.isfinite(duration) and duration > 0)
    ok = bool(valid and abs(duration - float(target_s)) <= tolerance_s)
    return {
        "duration_s": duration if valid else None,
        "target_s": float(target_s),
        "tolerance_s": float(tolerance_s),
        "ok": ok,
        "status": "KNOWN" if valid else "UNKNOWN",
    }


def _artifact_stability_check(initial_sha256: str, final_sha256: str) -> dict:
    """Ensure the file verified is the same byte sequence hashed at the end."""
    valid = bool(initial_sha256 and final_sha256 and initial_sha256 == final_sha256)
    return {
        "initial_sha256": initial_sha256,
        "final_sha256": final_sha256,
        "ok": valid,
    }


# ================================================================ СТАДИЯ ART (ключевые кадры по канону)

def stage_art(cfg: dict, force: bool = False) -> Path:
    art_dir = APO / "assets/video" / cfg["episode_dir"] / "art"
    art_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = art_dir / "art_manifest.json"
    if manifest_path.exists():
        old = json.loads(manifest_path.read_text(encoding="utf-8"))
        have = {i["file"]: i for i in old.get("images", [])}
    else:
        have = {}
    manifest = {"schema": "genesis-art-cache", "engine": "real_video_engine 1.0.0",
                "cached_at": time.strftime("%Y-%m-%d %H:%M:%S"), "images": []}
    for img in cfg["art"]:
        name, spec = img["file"], img["spec"]
        out = art_dir / f"{name}.png"
        cast = " ".join(CHAR_PROMPTS[c] for c in spec.get("cast", []))
        prompt = f"{STYLE_PREFIX} {spec['composition']} {cast}.{SAFETY_SUFFIX}"
        sheet_hashes = {}
        for person, rel in (spec.get("model_sheets") or {}).items():
            sp = APO / rel
            sheet_hashes[person] = sha256(sp) if sp.is_file() else None
        previous = have.get(out.name, {})
        image_hash = sha256(out) if out.is_file() else None
        prev_sheets = previous.get("model_sheet_sha256")
        sheets_match = (
            prev_sheets == sheet_hashes
            or (prev_sheets is None and all(v is None for v in sheet_hashes.values()))
        )
        cache_valid = (
            not force and out.is_file()
            and previous.get("prompt") == prompt
            and previous.get("sha256") == image_hash
            and sheets_match
        )
        if cache_valid:
            status = "cache"
        else:
            z_ai_image(prompt, out)
            status = "generated"
            image_hash = sha256(out)
        # Upscaled cache is bound to the exact source image bytes as well.
        big = art_dir / f"{name}_3840.png"
        big_hash = sha256(big) if big.is_file() else None
        upscale_valid = (
            cache_valid and big.is_file()
            and previous.get("upscaled_sha256") == big_hash
        )
        if not upscale_valid:
            run_ok(ff("-i", str(out), "-vf", "scale=3840:2194:flags=lanczos,crop=3840:2160", str(big)),
                   f"upscale {name}")
            big_hash = sha256(big) if big.is_file() else None
        manifest["images"].append({"file": out.name, "prompt": prompt, "status": status,
                                   "sha256": image_hash, "upscaled": big.name,
                                   "upscaled_sha256": big_hash,
                                   "model_sheets": dict(spec.get("model_sheets") or {}),
                                   "model_sheet_sha256": sheet_hashes})
        print(f"[art] {name}: {status} ({out.stat().st_size // 1024} KiB)")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[art] манифест: {manifest_path}")
    return art_dir


# ================================================================ СТАДИЯ MIX (только утверждённые G4-фонограммы)

def stage_mix(cfg: dict, mode: str) -> Path:
    duration_s = float(cfg["duration_s"])
    if not np.isfinite(duration_s) or duration_s <= 0:
        raise ValueError(f"duration_s must be finite and positive, got {duration_s!r}")
    total = int(round(duration_s * SR))
    tracks = {k: np.zeros(total, dtype=np.float32) for k in ("dialogue", "effects", "music")}

    def checked_window(label: str, start: float, length: float, gain: float) -> None:
        if not np.isfinite(start) or not np.isfinite(length) or not np.isfinite(gain):
            raise ValueError(f"{label}: start, duration and gain must be finite")
        if start < 0 or length <= 0 or start + length > duration_s + 0.02:
            raise ValueError(
                f"{label}: audio window [{start:.3f}, {start + length:.3f}]s "
                f"falls outside episode duration {duration_s:.3f}s"
            )

    for index, d in enumerate(cfg["dubs"]):
        data = load_wav(APO / d["file"])
        at = float(d["at_s"])
        gain = float(d.get("gain", 1.0))
        declared = float(d.get("dur_s", len(data) / SR))
        actual_duration = len(data) / SR
        _validate_declared_audio_duration(f"dialogue[{index}] {d['file']}", declared, actual_duration)
        # Validate decoded source length; a longer WAV must not spill beyond its cue.
        checked_window(f"dialogue[{index}] {d['file']}", at, actual_duration, gain)
        place(tracks["dialogue"], data, at, gain)
        print(f"[mix] {Path(d['file']).name} @ {at:.2f}s ({len(data)/SR:.2f}s)")
    for index, s in enumerate(cfg["sfx"]):
        data = load_wav(APO / s["file"])
        at = float(s["at_s"])
        gain = float(s.get("gain", 0.6))
        checked_window(f"sfx[{index}] {s['file']}", at, len(data) / SR, gain)
        if s.get("fade_out"):
            fade = float(s["fade_out"])
            if not np.isfinite(fade) or fade < 0:
                raise ValueError(f"sfx[{index}] fade_out must be finite and non-negative")
            k = min(int(fade * SR), len(data))
            if k:
                data = data.copy()
                data[-k:] *= np.linspace(1, 0, k, dtype=np.float32)
        place(tracks["effects"], data, at, gain)
        print(f"[mix] sfx {Path(s['file']).name} @ {at:.2f}s g={gain}")
    for index, b in enumerate(cfg.get("beds", [])):
        data = load_wav(APO / b["file"])
        start, end = float(b["from_s"]), float(b["to_s"])
        gain = float(b.get("gain", 0.28))
        checked_window(f"bed[{index}] {b['file']}", start, end - start, gain)
        cursor = start
        while cursor < end - 1e-9:
            remaining = end - cursor
            count = min(len(data), max(1, int(round(remaining * SR))))
            chunk = data[:count]
            place(tracks["music"], chunk, cursor, gain,
                  fade_in=1.2 if cursor == start else 0.4,
                  fade_out=1.5 if count < len(data) or cursor + count / SR >= end else 0.4)
            cursor += count / SR
        print(f"[mix] bed {Path(b['file']).name} {start}-{end}s g={gain}")
    j = cfg.get("jingle")
    if j:
        data = load_wav(APO / j["file"])
        at, gain = float(j["at_s"]), float(j.get("gain", 0.85))
        checked_window(f"jingle {j['file']}", at, len(data) / SR, gain)
        place(tracks["effects"], data, at, gain)
        print(f"[mix] jingle @ {at}s")

    mix = norm_peak(tracks["dialogue"] + tracks["effects"] + tracks["music"])
    if mode == "animatic":
        out = APO / "assets/audio" / cfg["episode_dir"] / f"{cfg['episode_dir']}_animatic_audio_v1.wav"
        save_wav(out, mix)
        return out
    rel = APO / "assets/release" / cfg["episode_dir"]
    out = rel / f"{episode_prefix(cfg)}_final_mix_v1.wav"
    save_wav(out, mix)
    stems = rel / "stems"
    stems.mkdir(parents=True, exist_ok=True)
    save_wav(stems / "dialogue_stem_v1.wav", tracks["dialogue"])
    save_wav(stems / "effects_stem_v1.wav", tracks["effects"])
    save_wav(stems / "music_stem_v1.wav", tracks["music"])
    print(f"[mix] мастер-микс: {out} ({len(mix)/SR:.2f}s), стемы: {stems}")
    return out


# ================================================================ PIL-графика оверлеев (чипы, марка, обложка)

def _chip_img(text: str, fs: int = 34) -> Image.Image:
    font = ImageFont.truetype(FONT_BOLD, fs)
    tmp = Image.new("RGBA", (10, 10))
    box = ImageDraw.Draw(tmp).textbbox((0, 0), text, font=font)
    w, h = box[2] - box[0] + 44, box[3] - box[1] + 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], radius=16, fill=(27, 42, 51, 216))
    ImageDraw.Draw(im).text((22 - box[0], 15 - box[1]), text, font=font, fill=(255, 255, 255, 255))
    return im


def stage_overlays(cfg: dict, art_dir: Path, mode: str) -> Path:
    """Чипы «МОДЕЛЬ» (W4) + тег аниматика. Чипы — в зоне 9:16 (W2)."""
    ov_dir = art_dir / "overlays"
    ov_dir.mkdir(parents=True, exist_ok=True)
    for c in cfg.get("chips", []):
        _chip_img(c["text"]).save(ov_dir / f"{c['id']}.png")
    if mode == "animatic":
        _chip_img("АНИМАТИК v1 · скретч", 30).save(ov_dir / "_animatic_tag.png")
    return ov_dir


def make_brand_card(cfg: dict, art_dir: Path) -> Path:
    """Карта серии-марки: текст рисуем мы (PIL), не генерацией — без искажённых букв."""
    ov_dir = art_dir / "overlays"
    ov_dir.mkdir(parents=True, exist_ok=True)
    W, H = 1920, 1080
    im = Image.new("RGBA", (W, H), (27, 42, 51, 255))
    # мягкое свечение фона
    for r, a, col in ((820, 24, (46, 196, 182)), (600, 26, (46, 196, 182)), (400, 30, (111, 227, 255))):
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).ellipse([W // 2 - r, H // 2 - r, W // 2 + r, H // 2 + r], fill=col + (a,))
        im = Image.alpha_composite(im, gl.filter(ImageFilter.GaussianBlur(80)))
    d = ImageDraw.Draw(im)
    # пузырь-логотип: мягкий радиальный градиент + переливчатый обод + блики
    cx, cy, r = W // 2, 400, 200
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gx = np.zeros((H, W, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    inside = np.clip(1.0 - dist, 0, 1)
    gx[..., 0] = (111 + 60 * inside).astype(np.uint8)   # teal→lighter
    gx[..., 1] = (227 - 40 * inside).astype(np.uint8)
    gx[..., 2] = 255
    gx[..., 3] = (60 + 90 * inside ** 0.6).astype(np.uint8)
    grad = Image.fromarray(gx, "RGBA")
    im = Image.composite(Image.alpha_composite(im, grad), im, mask)
    rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(rim)
    for a0, a1, col in ((200, 340, (111, 227, 255, 200)), (340, 80, (255, 160, 220, 180)), (80, 200, (255, 209, 102, 180))):
        dr.arc([cx - r, cy - r, cx + r, cy + r], start=a0, end=a1, fill=col, width=9)
    im = Image.alpha_composite(im, rim)
    d = ImageDraw.Draw(im)
    d.ellipse([cx - 120, cy - 140, cx - 40, cy - 80], fill=(255, 255, 255, 90))
    d.ellipse([cx + 60, cy + 40, cx + 110, cy + 90], fill=(255, 255, 255, 55))
    d.ellipse([cx - 40, cy + 90, cx + 10, cy + 130], fill=(255, 255, 255, 40))
    f_big = ImageFont.truetype(FONT_BOLD, 112)
    f_mid = ImageFont.truetype(FONT_BOOK, 42)
    f_sm = ImageFont.truetype(FONT_BOOK, 34)
    for t, font, y, col in (("А ПОЧЕМУ?", f_big, 660, (255, 255, 255)),
                            (cfg["title"], f_mid, 836, (255, 209, 102)),
                            (f"Выпуск {cfg['episode_no']} · серия «А ПОЧЕМУ?»", f_sm, 906, (200, 214, 222))):
        b = d.textbbox((0, 0), t, font=font)
        d.text(((W - b[2] + b[0]) / 2, y), t, font=font, fill=col)
    out = ov_dir / "brand_card.png"
    im.convert("RGB").save(out, quality=95)
    big = ov_dir / "brand_card_3840.png"
    run_ok(ff("-i", str(out), "-vf", "scale=3840:2160:flags=lanczos", str(big)), "brand upscale")
    return big


def make_thumb(cfg: dict, art_dir: Path) -> Path:
    src = Image.open(art_dir / f"{cfg['thumb']['base']}.png").convert("RGB")
    im = src.resize((1280, 731), Image.LANCZOS).crop((0, 0, 1280, 720))
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([40, 500, 1240, 686], radius=24, fill=(27, 42, 51, 200))
    d.text((66, 512), "А ПОЧЕМУ?", font=ImageFont.truetype(FONT_BOLD, 58), fill=(111, 227, 255))
    d.text((66, 586), cfg["thumb"]["caption"], font=ImageFont.truetype(FONT_BOLD, 40), fill=(255, 209, 102))
    out = APO / "assets/release" / cfg["episode_dir"] / cfg["thumb"]["file"]
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=90)
    return out


# ================================================================ СТАДИЯ ASSEMBLE (детерминированный монтаж)

def _zoom_filter(direction: str) -> str:
    """W1: фиксированный медленный зум по центру; выход 1920x1080@25."""
    if direction == "in":
        z = f"min(1+{ZOOM_RATE}*on,{ZOOM_MAX})"
    elif direction == "out":
        z = f"max({ZOOM_MAX}-{ZOOM_RATE}*on,1.001)"
    else:
        z = "min(1+0.0002*on,1.05)"
    return (f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
            f":d={FPS * 45}:s=1920x1080:fps={FPS}")


def _over(seg: Path, png: Path, x: int, y: int, tag: str) -> None:
    tmp = Path(str(seg) + f".{tag}.mp4")
    run_ok(ff("-i", str(seg), "-i", str(png),
              "-filter_complex", f"[0:v][1:v]overlay={x}:{y}:eof_action=repeat[v]",
              "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "medium",
              "-crf", "20", "-pix_fmt", "yuv420p", str(tmp)), f"overlay {tag}")
    seg.unlink()
    tmp.rename(seg)


def stage_assemble(cfg: dict, mode: str) -> Path:
    art_dir = APO / "assets/video" / cfg["episode_dir"] / "art"
    ov_dir = stage_overlays(cfg, art_dir, mode)
    brand = make_brand_card(cfg, art_dir)
    vdir = APO / "assets/video" / cfg["episode_dir"]
    vdir.mkdir(parents=True, exist_ok=True)

    segs: list[dict] = []
    for sc in cfg["scenes"]:
        for shot in sc["shots"]:
            segs.append({"art": shot["img"], "span": shot["to_s"] - shot["from_s"],
                         "zoom": shot.get("zoom", "in"), "chip": shot.get("chip"),
                         "name": f"s{sc['n']:02d}_{shot['img']}"})
    segs.append({"art": "brand_card", "span": cfg["duration_s"] - cfg["brand_start_s"],
                 "zoom": "subtle", "chip": None, "name": "brand"})

    tmp = vdir / (".segs" if mode == "animatic" else ".segs_master")  # кэш по режимам
    tmp.mkdir(exist_ok=True)
    manifest_path = tmp / "cache_manifest.json"
    try:
        cache_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if cache_manifest.get("schema") != "genesis-video-segment-cache-v1":
            cache_manifest = {}
    except (OSError, ValueError, AttributeError):
        cache_manifest = {}
    cache_entries = cache_manifest.get("segments", {})
    if not isinstance(cache_entries, dict):
        cache_entries = {}

    def persist_cache_manifest() -> None:
        payload = {"schema": "genesis-video-segment-cache-v1", "mode": mode,
                   "engine": "real_video_engine-v1", "segments": cache_entries}
        staged_manifest = manifest_path.with_suffix(".json.tmp")
        staged_manifest.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        staged_manifest.replace(manifest_path)

    paths: list[Path] = []
    for i, s in enumerate(segs):
        raw = s["span"] + (XF if i < len(segs) - 1 else 0)
        seg = tmp / f"{i:02d}_{s['name']}.mp4"
        src = brand if s["art"] == "brand_card" else (art_dir / f"{s['art']}_3840.png")
        chip_path = ov_dir / f"{s['chip']}.png" if s["chip"] else None
        tag_path = ov_dir / "_animatic_tag.png" if mode == "animatic" else None
        # A cache hit is valid only for the exact source bytes and render recipe.
        # This prevents old footage surviving an ART, chip, timing, or engine change.
        fingerprint_data = {
            "source_sha256": sha256(src),
            "chip_sha256": sha256(chip_path) if chip_path else None,
            "tag_sha256": sha256(tag_path) if tag_path else None,
            "art": s["art"], "span": round(float(s["span"]), 6), "raw": round(float(raw), 6),
            "zoom": s["zoom"], "mode": mode, "fps": FPS, "xf": XF,
            "zoom_rate": ZOOM_RATE, "zoom_max": ZOOM_MAX,
            "filter": _zoom_filter(s["zoom"]), "chip_position": [660, 985],
            "codec": "libx264", "preset": "medium", "crf": 20, "pix_fmt": "yuv420p",
            "overlay_pipeline": ["chip", "animatic_tag"] if mode == "animatic" else ["chip"],
        }
        fingerprint = hashlib.sha256(
            json.dumps(fingerprint_data, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        cache_hit = (seg.is_file() and seg.stat().st_size > 100000
                     and cache_entries.get(seg.name) == fingerprint)
        if not cache_hit:
            if seg.exists():
                seg.unlink()
            run_ok(ff("-loop", "1", "-framerate", str(FPS), "-i", str(src),
                      "-filter_complex", f"[0:v]{_zoom_filter(s['zoom'])},trim=duration={raw:.3f},setpts=PTS-STARTPTS[v]",
                      "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "medium",
                      "-crf", "20", "-pix_fmt", "yuv420p", str(seg)), f"segment {s['name']}")
            if s["chip"]:
                _over(seg, chip_path, 660, 985, f"chip{i}")
            if mode == "animatic":
                _over(seg, tag_path, 1556, 34, f"tag{i}")
            if not seg.is_file() or seg.stat().st_size <= 100000:
                raise RuntimeError(f"segment render produced an invalid artifact: {seg}")
            cache_entries[seg.name] = fingerprint
            persist_cache_manifest()
            print(f"[assemble] сегмент {i:02d} {s['name']}: {raw:.2f}s (encoded)")
        else:
            print(f"[assemble] сегмент {i:02d} {s['name']}: cache (fingerprint match)")
        paths.append(seg)

    # xfade-цепочка: плавные кроссфейды (W3), затемнения только начало/конец
    inputs: list[str] = []
    for p in paths:
        inputs += ["-i", str(p)]
    flt, prev, off_acc = [], "[0:v]", 0.0
    for i in range(len(paths) - 1):
        off_acc += segs[i]["span"]
        flt.append(f"{prev}[{i + 1}:v]xfade=transition=fade:duration={XF}:offset={off_acc:.3f}[x{i}]")
        prev = f"[x{i}]"
    flt.append(f"{prev}fade=t=in:st=0:d={FADE_IN},"
               f"fade=t=out:st={cfg['duration_s'] - FADE_OUT:.3f}:d={FADE_OUT}[vout]")
    silent = tmp / "video_only.mp4"
    run_ok(ff(*inputs, "-filter_complex", ";".join(flt), "-map", "[vout]",
              "-c:v", "libx264", "-preset", "medium", "-crf", "20",
              "-pix_fmt", "yuv420p", str(silent), "-t", f"{cfg['duration_s']:.3f}"), "xfade chain")

    mix = stage_mix(cfg, mode)
    if mode == "animatic":
        out = vdir / "animatic_scratch_v1.mp4"
    else:
        out = APO / "assets/release" / cfg["episode_dir"] / master_filename(cfg)
    out.parent.mkdir(parents=True, exist_ok=True)
    staged_out = out.with_name(f".{out.stem}.assembling{out.suffix}")
    if staged_out.exists():
        staged_out.unlink()
    run_ok(ff("-i", str(silent), "-i", str(mix),
              "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
              "-b:a", "112k", "-ar", "48000", "-movflags", "+faststart", str(staged_out)), f"mux {out.name}")
    if not staged_out.is_file() or staged_out.stat().st_size <= 100000:
        raise RuntimeError(f"mux produced an invalid master artifact: {staged_out}")
    staged_info = ffprobe_json(staged_out)
    staged_streams = staged_info.get("streams", [])
    if not any(stream.get("codec_type") == "video" for stream in staged_streams):
        raise RuntimeError("mux output has no video stream; preserving previous output")
    if not any(stream.get("codec_type") == "audio" for stream in staged_streams):
        raise RuntimeError("mux output has no audio stream; preserving previous output")
    staged_duration = float(staged_info.get("format", {}).get("duration", 0) or 0)
    if not np.isfinite(staged_duration) or abs(staged_duration - cfg["duration_s"]) > 1.0:
        raise RuntimeError(f"mux output duration {staged_duration!r}s differs from contract")
    # Replace the published file only after the new mux is structurally valid.
    staged_out.replace(out)
    # Keep segment files + manifest: the next run can resume safely. Only the
    # large concatenated silent intermediate is disposable.
    silent.unlink(missing_ok=True)
    print(f"[assemble] готово: {out} ({out.stat().st_size // 1048576} MiB); segment cache retained at {tmp}")
    return out


# ================================================================ СТАДИЯ PACKAGE (шорты, SRT, обложка)

def srt_ts(t: float) -> str:
    ms = int(round((t - int(t)) * 1000))
    if ms == 1000:
        t, ms = t + 1, 0
    h, m, s = int(t // 3600), int(t % 3600 // 60), int(t % 60)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def stage_package(cfg: dict) -> dict:
    rel = APO / "assets/release" / cfg["episode_dir"]
    sub = APO / "assets/subtitles" / cfg["episode_dir"]
    sub.mkdir(parents=True, exist_ok=True)
    master = rel / master_filename(cfg)
    verify_path = rel / "qc" / f"{master.stem}_verify.json"
    if not verify_path.is_file():
        raise RuntimeError("package blocked: final master has no VERIFY evidence")
    verify_report = json.loads(verify_path.read_text(encoding="utf-8"))
    if (not master.is_file()
            or verify_report.get("status") != "PASS"
            or verify_report.get("master_sha256") != sha256(master)
            or verify_report.get("master_size_bytes") != master.stat().st_size):
        raise RuntimeError("package blocked: final master is not the exact verified PASS artifact")
    independent_qa_path = rel / "qc" / "runtime_final_master_qa.json"
    if not independent_qa_path.is_file():
        raise RuntimeError("package blocked: independent Runtime final-master QA evidence is missing")
    independent_qa = json.loads(independent_qa_path.read_text(encoding="utf-8"))
    if (independent_qa.get("status") != "PASS"
            or independent_qa.get("sha256") != sha256(master)
            or independent_qa.get("size_bytes") != master.stat().st_size):
        raise RuntimeError("package blocked: independent QA does not bind to the exact master bytes")
    made: dict[str, Path] = {}

    episode_duration = float(cfg["duration_s"])
    if not np.isfinite(episode_duration) or episode_duration <= 0:
        raise ValueError("package requires a finite positive episode duration")
    for index, dub in enumerate(cfg["dubs"]):
        start, duration = float(dub["at_s"]), float(dub["dur_s"])
        if (not np.isfinite(start) or not np.isfinite(duration) or start < 0
                or duration <= 0 or start + duration > episode_duration + 0.02):
            raise ValueError(
                f"caption/dialogue cue {index} is outside the episode timeline: "
                f"start={start}, duration={duration}, episode={episode_duration}"
            )
        if not str(dub.get("text", "")).strip():
            raise ValueError(f"caption/dialogue cue {index} has empty text")

    lines = []
    for d in cfg["dubs"]:
        txt = d["text"]
        parts = [txt[:44], txt[44:]] if len(txt) > 44 else [txt]
        lines.append(f"{len(lines) + 1}\n{srt_ts(d['at_s'])} --> {srt_ts(d['at_s'] + d['dur_s'])}\n" + "\n".join(parts))
    srt = sub / f"{episode_prefix(cfg)}_captions_ru_v1.srt"
    staged_srt = srt.with_name(f".{srt.stem}.packaging{srt.suffix}")
    staged_srt.write_text("\n\n".join(lines) + "\n", encoding="utf-8")
    staged_srt.replace(srt)
    made["srt"] = srt

    crops = {"hook": (0, cfg["shorts"]["hook_s"]),
             "discovery": (cfg["shorts"]["discovery_from_s"], cfg["shorts"]["discovery_s"]),
             "full": (0, cfg["duration_s"])}
    for name, (frm, dur) in crops.items():
        frm, dur = float(frm), float(dur)
        if (not np.isfinite(frm) or not np.isfinite(dur) or frm < 0 or dur <= 0
                or frm + dur > episode_duration + 0.02):
            raise ValueError(
                f"short {name} window [{frm}, {frm + dur}]s is outside "
                f"episode duration {episode_duration}s"
            )
        out = rel / f"{episode_prefix(cfg)}_shorts_9x16_{name}_v1.mp4"
        staged = out.with_name(f".{out.stem}.packaging{out.suffix}")
        staged.unlink(missing_ok=True)
        run_ok(ff("-ss", f"{frm:.2f}", "-t", f"{dur:.2f}", "-i", str(master),
                  "-vf", "crop=608:1080:656:0,scale=1080:1920:flags=lanczos",
                  "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
                  "-c:a", "aac", "-b:a", "96k", "-ar", "48000", "-movflags", "+faststart",
                  str(staged)), f"short {name}")
        if not staged.is_file() or staged.stat().st_size <= 50000:
            raise RuntimeError(f"short {name} produced an invalid artifact")
        short_info = ffprobe_json(staged)
        short_streams = short_info.get("streams", [])
        if not any(stream.get("codec_type") == "video" for stream in short_streams):
            raise RuntimeError(f"short {name} has no video stream")
        if not any(stream.get("codec_type") == "audio" for stream in short_streams):
            raise RuntimeError(f"short {name} has no audio stream")
        short_duration = float(short_info.get("format", {}).get("duration", 0) or 0)
        if not np.isfinite(short_duration) or abs(short_duration - dur) > 1.0:
            raise RuntimeError(
                f"short {name} duration mismatch: expected about {dur:.2f}s, got {short_duration:.2f}s"
            )
        staged.replace(out)
        made[f"short_{name}"] = out

    made["thumb"] = make_thumb(cfg, APO / "assets/video" / cfg["episode_dir"] / "art")

    # Publish a machine-readable release manifest only after every package
    # member exists. Each entry is content-addressed so downstream delivery,
    # archival and audits can bind to exact bytes rather than mutable paths.
    artifacts = {}
    for key, path in sorted(made.items()):
        if not path.is_file() or path.stat().st_size <= 0:
            raise RuntimeError(f"package artifact is missing or empty: {key} -> {path}")
        artifacts[key] = {
            "path": str(path.relative_to(rel.parent)),
            "size_bytes": path.stat().st_size,
            "sha256": sha256(path),
        }
        if path.suffix.lower() == ".mp4":
            probe = ffprobe_json(path)
            streams = probe.get("streams", [])
            if not any(s.get("codec_type") == "video" for s in streams):
                raise RuntimeError(f"package artifact {key} has no video stream")
            if not any(s.get("codec_type") == "audio" for s in streams):
                raise RuntimeError(f"package artifact {key} has no audio stream")
            artifacts[key]["duration_s"] = float(probe.get("format", {}).get("duration", 0) or 0)
            artifacts[key]["streams"] = [
                {"type": s.get("codec_type"), "codec": s.get("codec_name"),
                 "width": s.get("width"), "height": s.get("height"),
                 "sample_rate": s.get("sample_rate"), "channels": s.get("channels")}
                for s in streams
            ]

    manifest = {
        "schema": "GENESIS-RELEASE-MANIFEST-1.0",
        "episode": cfg["episode_dir"],
        "status": "PACKAGED",
        "master": {
            "path": str(master.relative_to(rel.parent)),
            "sha256": sha256(master),
            "size_bytes": master.stat().st_size,
            "verify_evidence": str(verify_path.relative_to(rel.parent)),
            "independent_qa_evidence": str(independent_qa_path.relative_to(rel.parent)),
        },
        "artifacts": artifacts,
    }
    manifest_path = rel / "release_manifest.json"
    staged_manifest = manifest_path.with_suffix(".json.tmp")
    staged_manifest.write_text(serialize_json_document(manifest), encoding="utf-8")
    staged_manifest.replace(manifest_path)
    made["manifest"] = manifest_path
    print("[package] " + json.dumps({k: str(v) for k, v in made.items()}, ensure_ascii=False))
    return made


# ================================================================ СТАДИЯ VERIFY (только реальные проверки)

def unplanned_silence(silences: list, planned: list, max_s: float) -> list:
    """Куски тишины длиннее max_s, не покрытые паузами из контракта."""
    found = []
    for start, end in silences:
        cursor = start
        for p_start, p_end in sorted(planned):
            if p_end <= cursor or p_start >= end:
                continue
            if p_start - cursor > max_s:
                found.append([round(cursor, 2), round(p_start, 2)])
            cursor = max(cursor, p_end)
        if end - cursor > max_s:
            found.append([round(cursor, 2), round(end, 2)])
    return found


def detect_silences(video: Path, duration_s: float, min_s: float) -> list:
    """Интервалы тише -45 дБ не короче min_s (ffmpeg silencedetect)."""
    p = sh(["ffmpeg", "-nostdin", "-i", str(video), "-vn", "-af",
            f"silencedetect=n=-45dB:d={min_s}", "-f", "null", "-"], timeout=900)
    run_ok(p, "silencedetect")
    starts = [float(x) for x in re.findall(r"silence_start: (-?[0-9.]+)", p.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[0-9.]+)", p.stderr)]
    ends += [duration_s] * (len(starts) - len(ends))
    return [[max(0.0, a), b] for a, b in zip(starts, ends)]


def stage_verify(cfg: dict, mode: str) -> dict:
    qc_dir = APO / "assets/release" / cfg["episode_dir"] / "qc"
    qc_dir.mkdir(parents=True, exist_ok=True)
    vid = ((APO / "assets/video" / cfg["episode_dir"] / "animatic_scratch_v1.mp4") if mode == "animatic"
           else (APO / "assets/release" / cfg["episode_dir"] / master_filename(cfg)))
    report: dict = {"video": str(vid), "mode": mode, "checks": {}}

    # VERIFY must fail closed: never let a missing, empty, or undecodable input
    # produce a partial report that can later be mistaken for usable evidence.
    if not vid.is_file() or vid.stat().st_size <= 0:
        raise RuntimeError(f"VERIFY input is missing or empty: {vid}")
    initial_master_sha256 = sha256(vid)
    # 1) продолжительность — проверенная, не заявленная
    info = ffprobe_json(vid)
    video_stream = next((s for s in info.get("streams", [])
                         if s.get("codec_type") == "video"), None)
    if video_stream is None:
        raise RuntimeError(f"VERIFY input has no decodable video stream: {vid}")
    dur = float(info["format"]["duration"])
    if not np.isfinite(dur) or dur <= 0:
        raise RuntimeError(f"VERIFY input has invalid duration: {dur!r}")
    report["checks"]["duration"] = {"duration_s": dur, "target_s": cfg["duration_s"],
                                    "ok": abs(dur - cfg["duration_s"]) <= 1.0}
    (qc_dir / f"{vid.stem}_ffprobe.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")

    # 2) чёрные/пустые кадры + 3) мерцание (W3)
    fr_dir = qc_dir / "_frames"
    if fr_dir.exists():
        shutil.rmtree(fr_dir)
    fr_dir.mkdir(parents=True)
    extraction = ff("-i", str(vid), "-vf", "fps=10,scale=320:180",
                     str(fr_dir / "f%05d.jpg"), timeout=1800)
    if extraction.returncode != 0:
        shutil.rmtree(fr_dir, ignore_errors=True)
        raise RuntimeError(
            f"VERIFY frame extraction failed ({extraction.returncode}): "
            f"{extraction.stderr[-1600:]}"
        )
    frames = sorted(fr_dir.glob("f*.jpg"))
    if not frames:
        shutil.rmtree(fr_dir, ignore_errors=True)
        raise RuntimeError("VERIFY produced no sampled frames; evidence is inconclusive")
    luma, blank = [], 0
    for f in frames:
        g = np.asarray(Image.open(f).convert("L"), dtype=np.float32) / 255.0
        m = float(g.mean())
        luma.append(m)
        if m < 0.06 and float(g.std()) < 0.05:
            blank += 1
    luma = np.array(luma)
    jumps = np.abs(np.diff(luma))
    flash_frames = int((jumps > 0.30).sum())
    blank_pct = 100.0 * blank / max(len(frames), 1)
    report["checks"]["frames"] = {"sampled": len(frames), "blank_pct": round(blank_pct, 2),
                                  "ok_blank": blank_pct < 6.0,
                                  "flash_jumps_gt_0.30": flash_frames, "ok_flash": flash_frames <= 3}
    (qc_dir / f"{vid.stem}_luma_flash_check.json").write_text(
        json.dumps({"max_jump": float(jumps.max()) if len(jumps) else 0.0,
                    "flash_jumps": flash_frames}, ensure_ascii=False), encoding="utf-8")
    shutil.rmtree(fr_dir)

    # 4) аудио присутствует и не тише тишины
    ainfo = ffprobe_json(vid)
    astream = next((s for s in ainfo.get("streams", []) if s.get("codec_type") == "audio"), None)
    report["checks"]["audio_stream"] = bool(astream)
    report["checks"]["audio_duration"] = _stream_duration_check(astream, float(cfg["duration_s"]))

    # 5) громкость (EBU R128)
    p = sh(["ffmpeg", "-nostdin", "-i", str(vid), "-af", "loudnorm=print_format=json", "-f", "null", "-"], timeout=900)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg loudnorm failed ({p.returncode}): {p.stderr[-1200:]}")
    tail = p.stderr[-1200:]
    try:
        j = json.loads(tail[tail.index("{"):tail.rindex("}") + 1])
        ok_l = -21.0 <= float(j.get("input_i", -99.0)) <= -13.0
        report["checks"]["loudness"] = {"input_i": j.get("input_i"), "input_tp": j.get("input_tp"),
                                        "ok": ok_l}
    except Exception as exc:
        report["checks"]["loudness"] = {
            "note": "loudnorm parse fail", "ok": False,
            "status": "UNKNOWN", "error": f"{type(exc).__name__}: {exc}",
        }

    # 6) незапланированная тишина - только если контракт задаёт порог
    silence_cfg = cfg.get("silence_check")
    if silence_cfg is not None:
        max_s = float(silence_cfg["max_s"])
        bad = unplanned_silence(detect_silences(vid, dur, max_s),
                                silence_cfg.get("planned", []), max_s)
        report["checks"]["silence"] = {"max_s": max_s, "unplanned": bad, "ok": not bad}

    # Bind the verdict to exact bytes and reject a file changed during QC.
    final_master_sha256 = sha256(vid)
    report["master_sha256"] = final_master_sha256
    report["master_size_bytes"] = vid.stat().st_size
    report["checks"]["artifact_stability"] = _artifact_stability_check(
        initial_master_sha256, final_master_sha256
    )
    required_checks = (
        report["checks"].get("duration", {}).get("ok") is True
        and report["checks"].get("frames", {}).get("sampled", 0) > 0
        and report["checks"].get("frames", {}).get("ok_blank") is True
        and report["checks"].get("frames", {}).get("ok_flash") is True
        and report["checks"].get("audio_stream") is True
        and report["checks"].get("audio_duration", {}).get("ok") is True
        and report["checks"].get("artifact_stability", {}).get("ok") is True
        and report["checks"].get("loudness", {}).get("ok") is True
        and report["checks"].get("silence", {"ok": True}).get("ok") is True
    )
    report["status"] = "PASS" if required_checks else "FAIL"
    qc_out = qc_dir / f"{vid.stem}_verify.json"
    qc_out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verify] status={report['status']} {json.dumps(report['checks'], ensure_ascii=False, indent=1)}")
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Real Video Engine «А ПОЧЕМУ?»")
    ap.add_argument("config", type=Path)
    ap.add_argument("--stage", required=True, choices=["preflight", "art", "mix", "assemble", "package", "verify", "all"])
    ap.add_argument("--mode", default="master", choices=["animatic", "master"])
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cfg = json.loads(a.config.read_text(encoding="utf-8"))
    preflight = validate_contract(cfg, check_inputs=a.stage in ("mix", "assemble", "package", "all"))
    if a.stage == "preflight":
        print("[preflight] " + json.dumps(preflight, ensure_ascii=False, indent=2))
        return
    print("[preflight] contract valid: " + cfg["episode_dir"])
    if a.stage in ("art", "all"):
        stage_art(cfg, a.force)
    if a.stage in ("assemble", "all"):
        stage_assemble(cfg, a.mode)   # mix вызывается внутри assemble
    elif a.stage == "mix":
        stage_mix(cfg, a.mode)
    if a.stage in ("verify", "all"):
        verification = stage_verify(cfg, a.mode)
        if verification.get("status") != "PASS":
            sys.exit("[engine] FAIL: VERIFY did not produce PASS; packaging is blocked")
    if a.stage == "package" and a.mode == "master":
        stage_package(cfg)
    elif a.stage == "all" and a.mode == "master":
        stage_package(cfg)


if __name__ == "__main__":
    main()
