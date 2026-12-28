#!/usr/bin/env python3
"""Сингулярный image-ref кадр: layout → эталоны → пиксели (REVO).

Принципы (ориентир, не вендор):
  · composition → зоны layout (кто где)
  · reference = КТО (пиксели героя только с листа)
  · prompt/composition = ГДЕ и ЧТО
  · многомасштабность: layout (грубо) → cutout scale → placement (тонко)\n  · детерминизм, без сети

    python tools/singular_offline_art.py \\
        --prompt "дети смотрят на длинную тень во дворе" \\
        --refs MS_TIM_v1.png,MS_MIRA_v1.png \\
        --out scene.png --ref-strength 0.85
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps


W, H = 1344, 768
BG_TOL = 45      # похоже на цвет углов листа
EDGE_TOL = 10    # перепад, через который заливка фона не проходит (контур героя)


def _seed(text: str) -> int:
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:8], 16)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _palette(img: Image.Image, n: int = 5) -> list[tuple[int, int, int]]:
    small = img.convert("RGB").resize((32, 32), Image.Resampling.BOX)
    try:
        pixels = list(small.get_flattened_data())
        # get_flattened_data returns flat RGB — regroup
        if pixels and not isinstance(pixels[0], tuple):
            pixels = [tuple(pixels[i:i+3]) for i in range(0, len(pixels), 3)]
    except Exception:
        pixels = [small.getpixel((x, y)) for y in range(32) for x in range(32)]
    from collections import Counter

    def bucket(p):
        return (p[0] // 16 * 16, p[1] // 16 * 16, p[2] // 16 * 16)

    cnt = Counter(bucket(p) for p in pixels)
    out = []
    for col, _ in cnt.most_common(40):
        if sum(col) < 40 or sum(col) > 720:
            continue
        out.append(col)
        if len(out) >= n:
            break
    return out or [(120, 140, 160)]


def build_layout(prompt: str, n_heroes: int, seed: int, zoom: str | None = None) -> dict:
    """REVO-стиль: зоны до пикселей. Детерминированно из composition."""
    p = prompt.lower()
    zoom = (zoom or "").lower()
    # horizon
    horizon = 0.58
    if any(k in p for k in ("небо", "солнц", "sun", "крыш")):
        horizon = 0.52
    if any(k in p for k in ("земля", "дорож", "двор", "yard", "мел")):
        horizon = 0.55
    horizon += ((seed % 9) - 4) / 200

    # hero scale by zoom and count
    if zoom in ("out", "wide"):
        scale = 0.38 if n_heroes <= 2 else 0.30
        y_base = 0.62
    elif zoom in ("in", "close"):
        scale = 0.72 if n_heroes == 1 else 0.58
        y_base = 0.48
    else:
        scale = 0.55 if n_heroes <= 2 else 0.42
        y_base = 0.58

    # placement pattern
    if n_heroes <= 1:
        xs = [0.50]
    elif n_heroes == 2:
        # «смотрят на тень» — оба смотрят в одну сторону: слегка к центру-тени
        if "тень" in p or "shadow" in p:
            xs = [0.28, 0.48]
        else:
            xs = [0.35, 0.65]
    else:
        xs = [0.20 + i * (0.60 / max(n_heroes - 1, 1)) for i in range(n_heroes)]

    # shadow zone on ground if mentioned
    shadow = None
    if "тень" in p or "shadow" in p:
        shadow = {
            "x0": 0.05, "y0": horizon + 0.05,
            "x1": 0.55, "y1": 0.95,
            "kind": "long_shadow",
        }

    sun = None
    if any(k in p for k in ("солнц", "sun", "низк")):
        sun = {"x": 0.88, "y": 0.12, "r": 0.04, "kind": "sun_low" if "низк" in p else "sun"}

    roof = None
    if "крыш" in p or "roof" in p:
        roof = {"x0": 0.55, "y0": horizon - 0.18, "x1": 0.98, "y1": horizon, "kind": "roof"}

    chalk = bool(re.search(r"\b(мел(ом|ок|ком)?\b|обвод)", p))

    heroes = []
    for i, x in enumerate(xs):
        jitter = ((seed >> (i * 3)) % 7) - 3
        heroes.append({
            "i": i,
            "cx": min(0.92, max(0.08, x + jitter / 100)),
            "y_base": y_base + ((seed >> (i * 5)) % 5) / 100,
            "scale": scale,
        })

    return {
        "schema": "singular.layout.v1",
        "canvas": [W, H],
        "horizon": round(horizon, 4),
        "heroes": heroes,
        "shadow": shadow,
        "sun": sun,
        "roof": roof,
        "chalk": chalk,
        "mood": (
            "night" if any(k in p for k in ("ночь", "night", "луна")) else
            "morning" if any(k in p for k in ("утро", "morning", "рассвет")) else
            "yard" if any(k in p for k in ("двор", "тень", "солнц", "yard", "shadow")) else
            "neutral"
        ),
    }


def _sky_ground(layout: dict, accent: tuple[int, int, int] | None) -> Image.Image:
    img = Image.new("RGB", (W, H))
    dr = ImageDraw.Draw(img)
    mood = layout["mood"]
    if mood == "night":
        top, mid, bot = (18, 22, 48), (40, 48, 90), (28, 32, 40)
    elif mood == "morning":
        top, mid, bot = (180, 210, 245), (255, 220, 170), (120, 160, 90)
    elif mood == "yard":
        top, mid, bot = (135, 190, 255), (255, 230, 160), (90, 150, 70)
    else:
        top, mid, bot = (160, 200, 240), (240, 230, 200), (110, 140, 90)

    if accent:
        def mix(a, b, t):
            return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))
        top, mid, bot = mix(top, accent, 0.12), mix(mid, accent, 0.08), mix(bot, accent, 0.10)

    horizon = int(H * layout["horizon"])
    for y in range(horizon):
        t = y / max(horizon, 1)
        col = tuple(int(top[i] * (1 - t) + mid[i] * t) for i in range(3))
        dr.line([(0, y), (W, y)], fill=col)
    for y in range(horizon, H):
        t = (y - horizon) / max(H - horizon, 1)
        col = tuple(int(mid[i] * (1 - t) + bot[i] * t) for i in range(3))
        dr.line([(0, y), (W, y)], fill=col)

    # roof block
    if layout.get("roof"):
        r = layout["roof"]
        x0, y0 = int(r["x0"] * W), int(r["y0"] * H)
        x1, y1 = int(r["x1"] * W), int(r["y1"] * H)
        dr.rectangle([x0, y0, x1, y1], fill=(90, 70, 60))
        dr.polygon([(x0, y0), ((x0 + x1) // 2, y0 - 40), (x1, y0)], fill=(120, 50, 45))

    # sun
    if layout.get("sun"):
        s = layout["sun"]
        sx, sy = int(s["x"] * W), int(s["y"] * H)
        rad = int(s["r"] * W)
        for k in range(5, 0, -1):
            glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse(
                [sx - rad * k, sy - rad * k, sx + rad * k, sy + rad * k],
                fill=(255, 220, 80, 40 + k * 18),
            )
            img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
            dr = ImageDraw.Draw(img)
        dr.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=(255, 245, 160))

    return img


def _components(mask: np.ndarray) -> list[list[tuple[int, int, int]]]:
    """4-связные области маски как списки отрезков (y, x0, x1)."""
    parent: list[int] = []
    runs: list[tuple[int, int, int]] = []

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    prev: list[int] = []
    for y, row in enumerate(mask):
        edges = np.flatnonzero(np.diff(np.concatenate(([0], row.astype(np.int8), [0]))))
        cur: list[int] = []
        for x0, x1 in zip(edges[::2].tolist(), edges[1::2].tolist()):
            i = len(runs)
            runs.append((y, x0, x1))
            parent.append(i)
            cur.append(i)
            for j in prev:
                if runs[j][1] < x1 and x0 < runs[j][2]:
                    parent[find(j)] = find(i)
        prev = cur
    groups: dict[int, list[tuple[int, int, int]]] = {}
    for i, run in enumerate(runs):
        groups.setdefault(find(i), []).append(run)
    return list(groups.values())


def _paint(shape: tuple[int, int], runs: list[tuple[int, int, int]]) -> np.ndarray:
    out = np.zeros(shape, dtype=bool)
    for y, x0, x1 in runs:
        out[y, x0:x1] = True
    return out


def _box(runs: list[tuple[int, int, int]]) -> tuple[int, int, int, int]:
    return (min(r[1] for r in runs), runs[0][0],
            max(r[2] for r in runs), max(r[0] for r in runs) + 1)


def figure_mask(sheet: Image.Image) -> tuple[np.ndarray, np.ndarray]:
    """RGBA листа и маска всего, что не фон."""
    rgba = np.array(sheet.convert("RGBA"))
    rgb = rgba[:, :, :3].astype(np.int16)
    corners = rgb[[0, 0, -1, -1], [0, -1, 0, -1]]
    gray = Image.fromarray(rgba[:, :, :3]).convert("L")
    edge = (np.array(gray.filter(ImageFilter.MaxFilter(3)), dtype=np.int16)
            - np.array(gray.filter(ImageFilter.MinFilter(3)), dtype=np.int16))
    near = ((np.abs(rgb - np.median(corners, axis=0)).sum(axis=2) < BG_TOL)
            & (edge < EDGE_TOL)) | (rgba[:, :, 3] < 8)
    h, w = near.shape
    outside = [r for c in _components(near)
               if any(y in (0, h - 1) or x0 == 0 or x1 == w for y, x0, x1 in c)
               for r in c]
    figure = ~_paint(near.shape, outside)
    return rgba, figure


def isolate_pose(sheet: Image.Image) -> tuple[Image.Image, tuple[int, int, int, int]]:
    """Вырезать из модельного листа одну фигуру в рост: самую левую из высоких.

    Лист — это несколько ракурсов, головы и палитра; в кадр идёт только одна поза.
    Фон — то, что похоже на цвет углов И связано с краем (белая одежда не дырявится).
    """
    rgba, figure = figure_mask(sheet)
    near = figure  # только форма холста
    # сужение на 3 px рвёт тонкие касания соседних поз (усы, тени), затем рост обратно
    core = Image.fromarray(figure.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(7))
    parts = _components(np.array(core) > 0)
    if not parts:
        raise SystemExit("singular_offline_art: на эталоне не найдена фигура")
    tallest = max(_box(p)[3] - _box(p)[1] for p in parts)
    pose = min((p for p in parts if _box(p)[3] - _box(p)[1] >= 0.75 * tallest),
               key=lambda p: _box(p)[0])
    grown = Image.fromarray(_paint(near.shape, pose).astype(np.uint8) * 255)
    keep = (np.array(grown.filter(ImageFilter.MaxFilter(7))) > 0) & figure
    x0, y0, x1, y1 = _box(pose)
    tall = y1 - y0
    if x1 - x0 > 0.9 * tall:  # соседние позы слиплись: режем по самому тонкому столбцу
        lo, hi = x0 + int(0.35 * tall), x0 + int(0.85 * tall)
        keep[:, lo + int(keep[:, lo:hi].sum(axis=0).argmin()):] = False
        keep = _paint(near.shape, max(_components(keep), key=lambda p: sum(r[2] - r[1] for r in p)))
    rgb = rgba[:, :, :3].astype(np.int16)
    bg = np.median(rgb[[0, 0, -1, -1], [0, -1, 0, -1]], axis=0)
    pale = np.abs(rgb - bg).sum(axis=2) < 45
    for _ in range(3):  # снимаем кайму цвета фона, только с наружного края
        rim = Image.fromarray((~keep).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))
        keep = keep & ~(pale & (np.array(rim) > 0))
    rgba[:, :, 3] = np.where(keep, rgba[:, :, 3], 0)
    out = Image.fromarray(rgba, "RGBA")
    box = out.getchannel("A").getbbox()
    return out.crop(box), box


def _cutout(path: Path, max_h: int):
    pose, box = isolate_pose(Image.open(path))
    pal = _palette(pose)
    width = max(1, round(pose.width * max_h / pose.height))
    return pose.resize((width, max_h), Image.Resampling.LANCZOS), pal, box


def _apply_ref_strength(hero: Image.Image, strength: float) -> Image.Image:
    strength = max(0.35, min(1.0, strength))
    h = hero.copy()
    if strength >= 0.99:
        return h
    h = ImageEnhance.Contrast(h).enhance(0.85 + 0.15 * strength)
    h = ImageEnhance.Color(h).enhance(0.9 + 0.1 * strength)
    return h


GROUND = 0.22  # сжатие плоскости земли в перспективе


def shadow_ratio(prompt: str) -> float:
    """Длина тени в ростах героя: чем ниже солнце, тем длиннее."""
    p = prompt.lower()
    if re.search(r"\b(низк|длинн|вечер|закат|long\b|low\b)", p):
        return 1.6
    if any(k in p for k in ("полдень", "высок", "коротк", "noon")):
        return 0.35
    return 0.8


def cast_shadow(hero: Image.Image, x: int, y: int, ratio: float, away: int) -> Image.Image:
    """Маска тени на холсте: силуэт героя, уложенный на землю от его ног.

    away: -1 - тень влево (солнце справа), 1 - вправо.
    """
    feet = y + hero.height
    skew = away * ratio / GROUND
    silhouette = hero.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    return silhouette.transform(
        (W, H), Image.Transform.AFFINE,
        (1, skew, -x - skew * feet, 0, 1 / GROUND, hero.height - feet / GROUND),
        resample=Image.Resampling.BILINEAR)


def compose(
    prompt: str,
    ref_paths: list[Path],
    out: Path,
    *,
    ref_strength: float = 0.85,
    zoom: str | None = None,
) -> Path:
    if not ref_paths:
        raise SystemExit("singular_offline_art: нужны --refs (эталоны героев)")
    for p in ref_paths:
        if not p.is_file():
            raise SystemExit(f"нет эталона: {p}")

    seed = _seed(prompt + "|" + ",".join(str(p.resolve()) for p in ref_paths) + f"|{ref_strength:.2f}|{zoom or ''}")
    n = len(ref_paths)
    layout = build_layout(prompt, n, seed, zoom=zoom)

    heroes_img: list[Image.Image] = []
    accents: list[tuple[int, int, int]] = []
    boxes: list[list[int]] = []
    for i, p in enumerate(ref_paths):
        max_h = int(H * layout["heroes"][i]["scale"])
        hero, pal, box = _cutout(p, max_h)
        boxes.append(list(box))
        heroes_img.append(_apply_ref_strength(hero, ref_strength))
        accents.append(pal[0])

    accent = tuple(sum(a[i] for a in accents) // len(accents) for i in range(3)) if accents else None
    canvas = _sky_ground(layout, accent).convert("RGBA")

    placements, spots = [], []
    for i, hero in enumerate(heroes_img):
        hz = layout["heroes"][i]
        cx = int(hz["cx"] * W)
        x = max(10, min(W - hero.width - 10, cx - hero.width // 2))
        feet = H * (0.86 if (zoom or "").lower() in ("out", "wide") else 0.95)
        y = max(10, int(feet) - hero.height)
        spots.append((x, y))
        placements.append({
            "ref": str(ref_paths[i]), "xy": [x, y], "size": [hero.width, hero.height],
            "zone": hz, "source_box": boxes[i],
        })

    # сначала все тени на земле, потом все герои: тень не ложится поверх соседа
    sunlit = layout["shadow"] is not None or layout["sun"] is not None
    away = 1 if layout["sun"] and layout["sun"]["x"] < 0.5 else -1
    ratio = shadow_ratio(prompt)
    ground = Image.new("L", (W, H), 0)
    for hero, (x, y) in zip(heroes_img, spots):
        if sunlit:
            mask = cast_shadow(hero, x, y, ratio, away)
        else:
            mask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mask).ellipse(
                [x + 4, y + hero.height - 10, x + hero.width - 4, y + hero.height + 6], fill=200)
        ground = ImageChops.lighter(ground, mask)
    shade = Image.new("RGBA", (W, H), (20, 30, 20, 0))
    shade.putalpha(ground.point(lambda v: v * 110 // 255).filter(ImageFilter.GaussianBlur(2)))
    canvas.alpha_composite(shade)
    if layout["chalk"]:  # обвести тень мелом - контур самой тени
        solid = ground.point(lambda v: 255 if v > 127 else 0)
        line = ImageChops.subtract(solid.filter(ImageFilter.MaxFilter(7)), solid)
        chalk = Image.new("RGBA", (W, H), (245, 245, 235, 0))
        chalk.putalpha(line)
        canvas.alpha_composite(chalk)
    for hero, xy in zip(heroes_img, spots):
        canvas.alpha_composite(hero, xy)

    final = canvas.convert("RGB")
    final = ImageEnhance.Color(final).enhance(1.06)
    final = ImageEnhance.Contrast(final).enhance(1.04)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    final.save(out, "PNG", optimize=True)

    meta = {
        "kind": "singular.image_ref.v1",
        "prompt": prompt,
        "ref_strength": ref_strength,
        "zoom": zoom,
        "layout": layout,
        "refs": [{"path": str(p), "sha256": _sha(p)} for p in ref_paths],
        "placements": placements,
        "canvas": [W, H],
        "cast_shadow": {"ratio": ratio, "away": away} if sunlit else None,
        "out_sha256": _sha(out),
    }
    out.with_suffix(".image_ref.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--request", type=Path, help="genesis.image_request.v1")
    ap.add_argument("--refs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref-strength", type=float, default=0.85)
    ap.add_argument("--zoom", default=None, help="in|out|wide|close — из контракта кадра")
    a = ap.parse_args()
    refs = [Path(x.strip()) for x in a.refs.split(",") if x.strip()]
    # раскладка читает только описание кадра, а не стиль и приметы героев
    prompt = a.prompt
    if a.request:
        prompt = json.loads(a.request.read_text(encoding="utf-8"))["composition"]
    path = compose(prompt, refs, Path(a.out), ref_strength=a.ref_strength, zoom=a.zoom)
    print(f"[singular_offline_art] {path} {path.stat().st_size}b refs={len(refs)} layout=v1")


if __name__ == "__main__":
    main()
