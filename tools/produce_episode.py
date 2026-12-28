#!/usr/bin/env python3
"""Сценарий -> мастер одной командой, вне репозитория, с записью происхождения.

    python tools/produce_episode.py scenario.txt --config providers.json --work DIR

providers.json:
    {"test_only": false,
     "heroes": {"tim": "refs/tim.png"},
     "image_cmd": ["gen-image", "--prompt", "{prompt}", "--refs", "{refs}", "--out", "{out}"],
     "voice_cmd": ["tts", "--speaker", "{speaker}", "--text", "{text}", "--out", "{out}"]}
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


class ProductionError(RuntimeError):
    pass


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


def _validate_image_ref_sidecar(out: Path, refs: list[Path]) -> dict:
    """Fail closed: prove the exact references and pixels behind one frame."""
    sidecar = out.with_suffix(".image_ref.json")
    if not sidecar.is_file():
        raise ProductionError(f"нет image-ref provenance sidecar: {sidecar.name}")
    try:
        data = json.loads(sidecar.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ProductionError(f"повреждён image-ref sidecar {sidecar.name}: {exc}") from exc

    if not isinstance(data, dict) or data.get("kind") != "singular.image_ref.v1":
        raise ProductionError("image-ref sidecar: неизвестная или повреждённая схема")
    strength = data.get("ref_strength")
    if isinstance(strength, bool) or not isinstance(strength, (int, float)) or not 0.35 <= strength <= 1.0:
        raise ProductionError("image-ref sidecar: ref_strength вне диапазона 0.35..1.0")
    if data.get("out_sha256") != engine.sha256(out):
        raise ProductionError(f"image-ref sidecar не соответствует байтам кадра: {out.name}")

    expected = {str(path): engine.sha256(path) for path in refs}
    rows = data.get("refs")
    if not isinstance(rows, list):
        raise ProductionError("image-ref sidecar: refs должен быть списком")
    actual = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("path"), str) or not isinstance(row.get("sha256"), str):
            raise ProductionError("image-ref sidecar: некорректная запись эталона")
        if row["path"] in actual:
            raise ProductionError("image-ref sidecar: повторяющийся эталон")
        actual[row["path"]] = row["sha256"]
    if actual != expected:
        raise ProductionError(f"image-ref sidecar: набор эталонов или SHA не совпадает для {out.name}")

    placements = data.get("placements")
    if not isinstance(placements, list) or len(placements) != len(expected):
        raise ProductionError(f"image-ref sidecar: число размещений не совпадает с числом эталонов для {out.name}")
    placed = []
    canvas = data.get("canvas")
    if (not isinstance(canvas, list) or len(canvas) != 2
            or any(isinstance(v, bool) or not isinstance(v, int) or v <= 0 for v in canvas)):
        raise ProductionError("image-ref sidecar: некорректный размер canvas")
    for item in placements:
        if not isinstance(item, dict) or not isinstance(item.get("ref"), str):
            raise ProductionError("image-ref sidecar: некорректная запись размещения")
        xy, size = item.get("xy"), item.get("size")
        if (not isinstance(xy, list) or len(xy) != 2
                or not isinstance(size, list) or len(size) != 2
                or any(isinstance(v, bool) or not isinstance(v, int) for v in xy + size)
                or size[0] <= 0 or size[1] <= 0
                or xy[0] < 0 or xy[1] < 0
                or xy[0] + size[0] > canvas[0] or xy[1] + size[1] > canvas[1]):
            raise ProductionError("image-ref sidecar: размещение выходит за границы canvas")
        placed.append(item["ref"])
    if sorted(placed) != sorted(expected):
        raise ProductionError("image-ref sidecar: размещения не соответствуют эталонам")

    return {
        "file": str(sidecar),
        "kind": data["kind"],
        "ref_strength": float(strength),
        "references": expected,
        "sha256": engine.sha256(sidecar),
    }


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
            record["files"].append({"file": rel, "cmd": providers["voice_cmd"],
                                    "text": dub["text"], "speaker": dub["speaker"],
                                    "sha256": engine.sha256(out)})
        cfg, _ = s2c.build(text)  # тайминг по настоящей длине реплик

        art_dir = work / "assets/video" / cfg["episode_dir"] / "art"
        art_dir.mkdir(parents=True, exist_ok=True)
        for item in cfg["art"]:
            spec, out = item["spec"], art_dir / f"{item['file']}.png"
            prompt = " ".join([engine.STYLE_PREFIX, spec["composition"]]
                              + [engine.CHAR_PROMPTS[c] for c in spec["cast"]]) + engine.SAFETY_SUFFIX
            used = [str(refs[c]) for c in spec["cast"]]
            _run(providers["image_cmd"],
                 {"prompt": prompt, "refs": ",".join(used), "out": str(out)}, out)
            engine.run_ok(engine.ff("-i", str(out), "-vf",
                                    "scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160",
                                    str(art_dir / f"{item['file']}_3840.png")), "upscale")
            image_record = {"file": str(out.relative_to(work)), "cmd": providers["image_cmd"],
                            "prompt": prompt, "heroes": spec["cast"],
                            "sha256": engine.sha256(out)}
            if providers.get("require_image_ref_provenance", False):
                image_ref_record = _validate_image_ref_sidecar(out, [refs[c] for c in spec["cast"]])
                image_ref_record["file"] = str(out.with_suffix(".image_ref.json").relative_to(work))
                image_record["image_ref"] = image_ref_record
                record["files"].append({**image_ref_record, "kind": "image_ref_provenance"})
            record["files"].append(image_record)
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
