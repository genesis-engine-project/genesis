#!/usr/bin/env python3
"""Сценарий -> мастер одной командой, вне репозитория, с записью происхождения.

    python tools/produce_episode.py scenario.txt --config providers.json --work DIR

providers.json:
    {"test_only": false,
     "heroes": {"tim": "refs/tim.png"},
     "image_cmd": ["gen-image", "--prompt", "{prompt}", "--refs", "{refs}", "--out", "{out}"],
     "voice_cmd": ["tts", "--speaker", "{speaker}", "--text", "{text}", "--out", "{out}"],
     "prefer_min_score": 0.35}  # optional: preference.score gate → REJECTED
Пути эталонов считаются от папки providers.json. voice_cmd пишет моно WAV PCM16 24 кГц.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "GENESIS/production/apo-chemu/scripts"
sys.path.insert(0, str(SCRIPTS))
import real_video_engine as engine  # noqa: E402
import scenario_to_contract as s2c  # noqa: E402
# hero_similarity лежит в tools/
import importlib.util as _ilu
_hs = _ilu.spec_from_file_location(
    "hero_similarity", Path(__file__).resolve().parent / "hero_similarity.py")
hero_sim = _ilu.module_from_spec(_hs)
_hs.loader.exec_module(hero_sim)
_fc = _ilu.spec_from_file_location(
    "frame_cast_check", Path(__file__).resolve().parent / "frame_cast_check.py")
cast_check = _ilu.module_from_spec(_fc)
_fc.loader.exec_module(cast_check)


_is = _ilu.spec_from_file_location(
    "image_slot", Path(__file__).resolve().parent / "image_slot.py")
image_slot = _ilu.module_from_spec(_is)
_is.loader.exec_module(image_slot)


class ProductionError(RuntimeError):
    pass

def _sidecar(path: Path, suffix: str) -> dict | None:
    """Прочитать sidecar provenance рядом с артефактом, если есть."""
    side = path.with_suffix(suffix)
    if not side.is_file():
        # image uses .image_ref.json from .png; voice uses .voice.json from .wav
        alt = path.with_suffix(path.suffix + suffix) if not suffix.startswith(".") else None
        return None
    try:
        return json.loads(side.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _voice_sidecar(path: Path) -> dict | None:
    side = path.with_suffix(".voice.json")
    if not side.is_file():
        return None
    try:
        return json.loads(side.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _image_ref_sidecar(path: Path) -> dict | None:
    side = path.with_suffix(".image_ref.json")
    if not side.is_file():
        return None
    try:
        return json.loads(side.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None



def _run(template: list[str], values: dict[str, str], out: Path) -> None:
    cmd = []
    for arg in template:
        for key, value in values.items():
            if arg == "{%s}" % key:
                arg = value
        cmd.append(arg)
    out.unlink(missing_ok=True)
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if done.returncode != 0 or not out.is_file() or out.stat().st_size == 0:
        raise ProductionError(f"генератор не создал {out.name}: {done.stderr[-400:]}")



def apply_preference_gate(record: dict, providers: dict) -> dict:
    """Слой вкуса влияет на статус: prefer_min_score в providers.

    Если score известен и ниже порога — REJECTED (даже при PASS проверок движка).
    Порог не задан → только запись contour, статус не трогаем.
    """
    contour = record.get("contour") or {}
    pref = contour.get("preference") if isinstance(contour, dict) else None
    raw = providers.get("prefer_min_score")
    if raw is None or raw == "":
        return record
    try:
        threshold = float(raw)
    except (TypeError, ValueError):
        return record
    score = None
    if isinstance(pref, dict):
        score = pref.get("score")
    if score is None:
        contour = dict(contour) if isinstance(contour, dict) else {"schema": "singular.contour.eval.v1"}
        contour["preference_gate"] = {
            "applied": False,
            "reason": "no_score",
            "threshold": threshold,
        }
        record["contour"] = contour
        return record
    ok = float(score) >= threshold
    gate = {
        "applied": True,
        "threshold": threshold,
        "score": float(score),
        "ok": ok,
    }
    contour = dict(contour)
    contour["preference_gate"] = gate
    record["contour"] = contour
    if not ok and record.get("status") != "REJECTED":
        record["status"] = "REJECTED"
        record["reject_reason"] = (
            f"preference.score {score:.4f} < prefer_min_score {threshold:.4f}"
        )
    return record


def apply_cast_gate(record: dict) -> dict:
    """Кадр с чужим, лишним или пропавшим героем делает весь выпуск REJECTED."""
    bad = [f"{f['file']}: {'; '.join(f['cast_check']['problems'])}"
           for f in record.get("files", [])
           if "cast_check" in f and not f["cast_check"]["ok"]]
    if bad:
        record["status"] = "REJECTED"
        record["reject_reason"] = "состав кадра: " + " | ".join(bad)
    return record


def _references(cfg: dict, providers: dict, base: Path) -> dict[str, Path]:
    """Каждый герой в кадре обязан иметь эталон - проверяется до генерации."""
    needed = sorted({c for item in cfg["art"] for c in item["spec"]["cast"]})
    refs, missing = {}, []
    for hero in needed:
        path = (providers.get("heroes") or {}).get(hero)
        if path and (base / path).is_file():
            refs[hero] = (base / path).resolve()
        else:
            missing.append(hero)
    if missing:
        raise ProductionError("нет эталона героя: " + ", ".join(missing))
    return refs


def produce(scenario: Path, config: Path, work: Path) -> dict:
    providers = json.loads(config.read_text(encoding="utf-8"))
    for key in ("image_cmd", "voice_cmd"):
        if not providers.get(key):
            raise ProductionError(f"в настройке нет {key}")
    text = scenario.read_text(encoding="utf-8-sig")
    work = work.resolve()
    if work.exists() and any(work.iterdir()):
        raise ProductionError("рабочая папка должна быть пустой")
    work.mkdir(parents=True, exist_ok=True)

    previous_root, engine.APO = engine.APO, work
    try:
        cfg, missing = s2c.build(text)
        refs = _references(cfg, providers, config.resolve().parent)
        sheet_dir = work / "assets" / "model-sheets"
        sheet_dir.mkdir(parents=True, exist_ok=True)
        for hero, src in refs.items():
            dest = sheet_dir / f"MS_{hero.upper()}_USED.png"
            dest.write_bytes(src.read_bytes())
            rel = str(dest.relative_to(work)).replace("\\", "/")
            for item in cfg["art"]:
                cast = item["spec"].get("cast") or []
                if hero in cast:
                    sheets = dict(item["spec"].get("model_sheets") or {})
                    sheets[hero] = rel
                    item["spec"]["model_sheets"] = sheets
        record = {"scenario_sha256": engine.sha256(scenario),
                  "test_only": providers.get("test_only") is not False,
                  "references": {h: engine.sha256(p) for h, p in refs.items()},
                  "files": []}

        for dub, rel in zip(cfg["dubs"], missing):
            out = work / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            _run(providers["voice_cmd"],
                 {"text": dub["text"], "speaker": dub["speaker"], "out": str(out)}, out)
            entry = {"file": rel, "cmd": providers["voice_cmd"],
                     "text": dub["text"], "speaker": dub["speaker"],
                     "sha256": engine.sha256(out)}
            vmeta = _voice_sidecar(out)
            if vmeta:
                entry["voice"] = {
                    "kind": vmeta.get("kind"),
                    "speaker_id": vmeta.get("speaker_id"),
                    "wav_sha256": vmeta.get("wav_sha256"),
                    "text_sha256": vmeta.get("text_sha256"),
                    "phrases": vmeta.get("phrases"),
                    "engine": vmeta.get("engine"),
                }
                # согласованность пломбы
                if vmeta.get("wav_sha256") and vmeta["wav_sha256"] != entry["sha256"]:
                    raise ProductionError(
                        f"voice seal mismatch {out.name}: "
                        f"{vmeta['wav_sha256'][:12]} != {entry['sha256'][:12]}")
            record["files"].append(entry)
        cfg, _ = s2c.build(text)  # тайминг по настоящей длине реплик

        art_dir = work / "assets/video" / cfg["episode_dir"] / "art"
        art_dir.mkdir(parents=True, exist_ok=True)
        for item in cfg["art"]:
            spec, out = item["spec"], art_dir / f"{item['file']}.png"
            prompt = " ".join([engine.STYLE_PREFIX, spec["composition"]]
                              + [engine.CHAR_PROMPTS[c] for c in spec["cast"]]) + engine.SAFETY_SUFFIX
            used = [str(refs[c]) for c in spec["cast"]]
            zoom = spec.get("zoom") or "in"
            hero_refs = {c: refs[c] for c in spec["cast"]}
            slot = providers.get("image_protocol") == image_slot.PROTOCOL
            request = ""
            if slot:
                request = str(image_slot.write_request(
                    out, prompt=prompt, composition=spec["composition"],
                    refs=hero_refs, zoom=zoom))
            _run(providers["image_cmd"],
                 {"prompt": prompt, "refs": ",".join(used), "out": str(out),
                  "zoom": zoom, "request": request}, out)
            if slot:
                try:
                    image_slot.validate_output(out, hero_refs)
                except image_slot.SlotError as exc:
                    raise ProductionError(str(exc)) from exc
            # test_only: skip 4K upscale (CI smoke / fast path). Production keeps 3840.
            if not record["test_only"]:
                engine.run_ok(engine.ff("-i", str(out), "-vf",
                                        "scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160",
                                        str(art_dir / f"{item['file']}_3840.png")), "upscale")
            else:
                # engine still expects _3840 name in some paths — copy native resolution
                dest3840 = art_dir / f"{item['file']}_3840.png"
                dest3840.write_bytes(out.read_bytes())
            entry = {"file": str(out.relative_to(work)), "cmd": providers["image_cmd"],
                     "prompt": prompt, "heroes": spec["cast"], "zoom": zoom,
                     "sha256": engine.sha256(out)}
            imeta = _image_ref_sidecar(out)
            if imeta:
                entry["image_ref"] = {
                    "kind": imeta.get("kind"),
                    "ref_strength": imeta.get("ref_strength"),
                    "zoom": imeta.get("zoom"),
                    "layout_schema": (imeta.get("layout") or {}).get("schema"),
                    "out_sha256": imeta.get("out_sha256"),
                    "refs": imeta.get("refs"),
                }
                if imeta.get("out_sha256") and imeta["out_sha256"] != entry["sha256"]:
                    raise ProductionError(
                        f"image_ref seal mismatch {out.name}")
            record["files"].append(entry)
            if providers.get("require_cast_check"):
                known = {h: (config.resolve().parent / p).resolve()
                         for h, p in providers["heroes"].items()
                         if (config.resolve().parent / p).is_file()}
                entry["cast_check"] = cast_check.check_cast(out, known, spec["cast"])
            sheet_map = {}
            for hero in spec.get("cast") or []:
                rel = (spec.get("model_sheets") or {}).get(hero)
                if rel and (work / rel).is_file():
                    sheet_map[hero] = work / rel
                elif hero in refs:
                    sheet_map[hero] = refs[hero]
            if sheet_map:
                try:
                    sim = hero_sim.check_art_heroes(out, sheet_map,
                        min_score=float(providers.get("hero_min_score", 0.22)))
                except Exception as exc:  # noqa: BLE001
                    sim = {"ok": False, "error": str(exc), "worst": 0.0,
                           "min_score": float(providers.get("hero_min_score", 0.22)), "heroes": {}}
                record["files"][-1]["hero_similarity"] = sim
                if not sim.get("ok") and providers.get("fail_on_hero_drift"):
                    raise ProductionError(
                        f"дрейф героя на {out.name}: worst={sim.get('worst')} < {sim.get('min_score')}")

        contract = work / "contract.json"
        contract.write_text(engine.serialize_json_document(cfg), encoding="utf-8")
        engine.validate_contract(cfg, check_inputs=True)
        engine.stage_assemble(cfg, "master")
        report = engine.stage_verify(cfg, "master")
        record.update(contract_sha256=engine.sha256(contract), master=report["video"],
                      master_sha256=report["master_sha256"], checks=report["checks"])
        if report["status"] != "PASS":
            record["status"] = "REJECTED"
        else:
            record["status"] = "TEST_ONLY" if record["test_only"] else "AWAITING_INDEPENDENT_QA"
        try:
            import importlib.util as _ilu2
            _sc_path = Path(__file__).resolve().parent / "singular_contour.py"
            _sc_spec = _ilu2.spec_from_file_location("singular_contour", _sc_path)
            sc = _ilu2.module_from_spec(_sc_spec)
            _sc_spec.loader.exec_module(sc)
            record["contour"] = sc.evaluate_provenance(record)
        except Exception as exc:  # noqa: BLE001
            record["contour"] = {"schema": "singular.contour.eval.v1", "error": str(exc)}
        record = apply_preference_gate(record, providers)
        record = apply_cast_gate(record)
        (work / "provenance.json").write_text(
            json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        return record
    finally:
        engine.APO = previous_root


def main() -> None:
    ap = argparse.ArgumentParser(description="Сценарий -> мастер")
    ap.add_argument("scenario", type=Path)
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    a = ap.parse_args()
    try:
        record = produce(a.scenario, a.config, a.work)
    except (ProductionError, ValueError) as exc:
        sys.exit(f"[produce] FAIL: {exc}")
    print(f"[produce] {record['status']}: {record['master']}")
    sys.exit(1 if record["status"] == "REJECTED" else 0)


if __name__ == "__main__":
    main()
