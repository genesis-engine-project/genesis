#!/usr/bin/env python3
"""Сингулярный image-ref кадр: эталон = якорь идентичности, не коллаж.

Принципы (ориентир, не вендор):
  · reference image задаёт КТО на кадре (identity), промпт — ГДЕ и ЧТО
  · layout раньше пикселей (REVO)
  · детерминизм: тот же prompt+refs → тот же PNG
  · без сети, без ключей, без чужих API

    python tools/singular_offline_art.py \\
        --prompt "дети смотрят на длинную тень во дворе" \\
        --refs MS_TIM_v1.png,MS_MIRA_v1.png \\
        --out scene.png \\
        --ref-strength 0.85
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps, ImageStat


W, H = 1344, 768


def _seed(text: str) -> int:
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:8], 16)


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def _palette(img: Image.Image, n: int = 5) -> list[tuple[int, int, int]]:
    """Грубая палитра эталона — якорь цвета героя в сцене."""
    small = img.convert("RGB").resize((32, 32), Image.Resampling.BOX)
    pixels = list(small.get_flattened_data() if hasattr(small, "get_flattened_data") else small.getdata())
    # самые частые, отбрасывая почти-белое и почти-чёрное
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


def _sky_ground(seed: int, prompt: str, accent: tuple[int, int, int] | None) -> Image.Image:
    img = Image.new("RGB", (W, H))
    dr = ImageDraw.Draw(img)
    p = prompt.lower()
    if any(k in p for k in ("ночь", "night", "тёмн", "луна")):
        top, mid, bot = (18, 22, 48), (40, 48, 90), (28, 32, 40)
    elif any(k in p for k in ("утро", "morning", "рассвет")):
        top, mid, bot = (180, 210, 245), (255, 220, 170), (120, 160, 90)
    elif any(k in p for k in ("солнц", "sun", "тень", "shadow", "двор", "yard")):
        top, mid, bot = (135, 190, 255), (255, 230, 160), (90, 150, 70)
    else:
        top, mid, bot = (160, 200, 240), (240, 230, 200), (110, 140, 90)

    # лёгкий tint от палитры эталона (image-ref → среда)
    if accent:
        def mix(a, b, t):
            return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))
        top, mid, bot = mix(top, accent, 0.12), mix(mid, accent, 0.08), mix(bot, accent, 0.10)

    horizon = int(H * (0.55 + ((seed % 17) - 8) / 100))
    for y in range(horizon):
        t = y / max(horizon, 1)
        col = tuple(int(top[i] * (1 - t) + mid[i] * t) for i in range(3))
        dr.line([(0, y), (W, y)], fill=col)
    for y in range(horizon, H):
        t = (y - horizon) / max(H - horizon, 1)
        col = tuple(int(mid[i] * (1 - t) + bot[i] * t) for i in range(3))
        dr.line([(0, y), (W, y)], fill=col)

    if any(k in p for k in ("солнц", "sun", "тень", "shadow")):
        sx = W - 180 - (seed % 80)
        sy = 60 + (seed % 40)
        r = 48
        for k in range(5, 0, -1):
            glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse(
                [sx - r * k // 2, sy - r * k // 2, sx + r * k // 2, sy + r * k // 2],
                fill=(255, 220, 80, 40 + k * 18),
            )
            img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
            dr = ImageDraw.Draw(img)
        dr.ellipse([sx - r // 2, sy - r // 2, sx + r // 2, sy + r // 2], fill=(255, 245, 160))

    if "тень" in p or "shadow" in p:
        shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(shade).polygon(
            [(W * 0.25, H - 40), (W * 0.55, H - 40), (W * 0.15, H * 0.62), (W * 0.05, H * 0.62)],
            fill=(20, 30, 20, 90),
        )
        shade = shade.filter(ImageFilter.GaussianBlur(12))
        img = Image.alpha_composite(img.convert("RGBA"), shade).convert("RGB")
    return img


def _cutout(path: Path, max_h: int) -> tuple[Image.Image, list[tuple[int, int, int]]]:
    """Вырезать фигуру с эталона: эталон = единственный источник пикселей героя."""
    raw = Image.open(path).convert("RGBA")
    pal = _palette(raw)
    raw = ImageOps.contain(raw, (max_h * 2, max_h), Image.Resampling.LANCZOS)
    px = raw.load()
    w, h = raw.size
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    bg = tuple(sum(c[i] for c in corners) // 4 for i in range(3))
    out = raw.copy()
    opx = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = opx[x, y]
            if a < 8:
                continue
            if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) < 45:
                opx[x, y] = (r, g, b, 0)
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    if out.height > max_h:
        nh = max_h
        nw = max(1, int(out.width * nh / out.height))
        out = out.resize((nw, nh), Image.Resampling.LANCZOS)
    return out, pal


def _apply_ref_strength(hero: Image.Image, strength: float) -> Image.Image:
    """strength→1: эталон как есть; ниже — мягче контраст (сцена «принимает» героя)."""
    strength = max(0.35, min(1.0, strength))
    h = hero.copy()
    if strength >= 0.99:
        return h
    # при низком strength слегка приглушаем — герой остаётся тем же, но вписывается
    h = ImageEnhance.Contrast(h).enhance(0.85 + 0.15 * strength)
    h = ImageEnhance.Color(h).enhance(0.9 + 0.1 * strength)
    return h


def compose(
    prompt: str,
    ref_paths: list[Path],
    out: Path,
    *,
    ref_strength: float = 0.85,
) -> Path:
    if not ref_paths:
        raise SystemExit("singular_offline_art: нужны --refs (эталоны героев)")
    for p in ref_paths:
        if not p.is_file():
            raise SystemExit(f"нет эталона: {p}")

    seed = _seed(prompt + "|" + ",".join(str(p.resolve()) for p in ref_paths) + f"|{ref_strength:.2f}")
    n = len(ref_paths)
    max_h = int(H * (0.55 if n <= 2 else 0.42))

    heroes: list[Image.Image] = []
    accents: list[tuple[int, int, int]] = []
    for p in ref_paths:
        hero, pal = _cutout(p, max_h)
        heroes.append(_apply_ref_strength(hero, ref_strength))
        accents.append(pal[0])

    accent = tuple(sum(a[i] for a in accents) // len(accents) for i in range(3)) if accents else None
    canvas = _sky_ground(seed, prompt, accent).convert("RGBA")

    margin = 80
    usable = W - 2 * margin
    slot = usable // max(n, 1)
    placements = []
    for i, hero in enumerate(heroes):
        jitter = ((seed >> (i * 3)) % 41) - 20
        x = margin + i * slot + (slot - hero.width) // 2 + jitter
        y = H - hero.height - 30 - ((seed >> (i * 5)) % 25)
        x = max(10, min(W - hero.width - 10, x))
        y = max(H // 3, min(H - hero.height - 10, y))
        shadow = Image.new("RGBA", (hero.width, 24), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).ellipse([4, 4, hero.width - 4, 20], fill=(0, 0, 0, 70))
        shadow = shadow.filter(ImageFilter.GaussianBlur(6))
        canvas.alpha_composite(shadow, (x, y + hero.height - 14))
        canvas.alpha_composite(hero, (x, y))
        placements.append({"ref": str(ref_paths[i]), "xy": [x, y], "size": [hero.width, hero.height]})

    final = canvas.convert("RGB")
    final = ImageEnhance.Color(final).enhance(1.06)
    final = ImageEnhance.Contrast(final).enhance(1.04)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    final.save(out, "PNG", optimize=True)

    # sidecar provenance image-ref (рядом с кадром)
    meta = {
        "kind": "singular.image_ref.v1",
        "prompt": prompt,
        "ref_strength": ref_strength,
        "refs": [{"path": str(p), "sha256": _sha(p)} for p in ref_paths],
        "placements": placements,
        "canvas": [W, H],
        "out_sha256": _sha(out),
    }
    out.with_suffix(".image_ref.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--refs", required=True, help="пути к эталонам через запятую")
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref-strength", type=float, default=0.85,
                    help="сила якоря эталона 0.35..1.0 (принцип cref weight)")
    a = ap.parse_args()
    refs = [Path(x.strip()) for x in a.refs.split(",") if x.strip()]
    path = compose(a.prompt, refs, Path(a.out), ref_strength=a.ref_strength)
    print(f"[singular_offline_art] {path} {path.stat().st_size}b refs={len(refs)} strength={a.ref_strength}")


if __name__ == "__main__":
    main()
