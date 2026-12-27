#!/usr/bin/env python3
"""Сингулярный offline-кадр: эталоны героев → сцена без внешних вендоров.

Метод дома (REVO): сначала структура, потом пиксели. Источник лиц/фигур —
только модельные листы. Фон и свет — детерминированная композиция из промпта.
Никаких API, никаких ключей, никакой сети.

    python tools/singular_offline_art.py \\
        --prompt "дети смотрят на длинную тень во дворе" \\
        --refs path/to/MS_TIM_v1.png,path/to/MS_MIRA_v1.png \\
        --out scene.png
"""
from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps


W, H = 1344, 768


def _seed(text: str) -> int:
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:8], 16)


def _sky_ground(seed: int, prompt: str) -> Image.Image:
    """Двор / небо по ключам промпта; иначе нейтральный детский фон."""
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

    horizon = int(H * (0.55 + ((seed % 17) - 8) / 100))
    for y in range(horizon):
        t = y / max(horizon, 1)
        col = tuple(int(top[i] * (1 - t) + mid[i] * t) for i in range(3))
        dr.line([(0, y), (W, y)], fill=col)
    for y in range(horizon, H):
        t = (y - horizon) / max(H - horizon, 1)
        col = tuple(int(mid[i] * (1 - t) + bot[i] * t) for i in range(3))
        dr.line([(0, y), (W, y)], fill=col)

    # Солнце / светило
    if any(k in p for k in ("солнц", "sun", "тень", "shadow")):
        sx = W - 180 - (seed % 80)
        sy = 60 + (seed % 40)
        r = 48
        for k in range(5, 0, -1):
            alpha = 40 + k * 18
            glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse(
                [sx - r * k // 2, sy - r * k // 2, sx + r * k // 2, sy + r * k // 2],
                fill=(255, 220, 80, alpha),
            )
            img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
            dr = ImageDraw.Draw(img)
        dr.ellipse([sx - r // 2, sy - r // 2, sx + r // 2, sy + r // 2], fill=(255, 245, 160))

    # Длинная тень на земле
    if "тень" in p or "shadow" in p:
        shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shade)
        base_y = H - 40
        sd.polygon(
            [(W * 0.25, base_y), (W * 0.55, base_y), (W * 0.15, H * 0.62), (W * 0.05, H * 0.62)],
            fill=(20, 30, 20, 90),
        )
        shade = shade.filter(ImageFilter.GaussianBlur(12))
        img = Image.alpha_composite(img.convert("RGBA"), shade).convert("RGB")

    return img


def _prepare_hero(path: Path, max_h: int) -> Image.Image:
    """Вырезать героя с листа: убрать почти-белый/почти-однотонный фон по краям."""
    raw = Image.open(path).convert("RGBA")
    # contain
    raw = ImageOps.contain(raw, (max_h * 2, max_h), Image.Resampling.LANCZOS)
    px = raw.load()
    w, h = raw.size
    # простой chroma: если угол почти белый — сделать прозрачным близкие пиксели
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    bg = tuple(sum(c[i] for c in corners) // 4 for i in range(3))
    out = raw.copy()
    opx = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = opx[x, y]
            if a < 8:
                continue
            dist = abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2])
            if dist < 45:
                opx[x, y] = (r, g, b, 0)
    # crop to content
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    # scale height
    if out.height > max_h:
        nh = max_h
        nw = max(1, int(out.width * nh / out.height))
        out = out.resize((nw, nh), Image.Resampling.LANCZOS)
    return out


def compose(prompt: str, ref_paths: list[Path], out: Path) -> Path:
    if not ref_paths:
        raise SystemExit("singular_offline_art: нужны --refs (эталоны героев)")
    for p in ref_paths:
        if not p.is_file():
            raise SystemExit(f"нет эталона: {p}")

    seed = _seed(prompt + "|" + ",".join(str(p) for p in ref_paths))
    canvas = _sky_ground(seed, prompt).convert("RGBA")

    n = len(ref_paths)
    max_h = int(H * (0.55 if n <= 2 else 0.42))
    heroes = [_prepare_hero(p, max_h) for p in ref_paths]

    # Раскладка: равномерно по нижней трети, лёгкий jitter от seed
    margin = 80
    usable = W - 2 * margin
    slot = usable // max(n, 1)
    for i, hero in enumerate(heroes):
        jitter = ((seed >> (i * 3)) % 41) - 20
        x = margin + i * slot + (slot - hero.width) // 2 + jitter
        y = H - hero.height - 30 - ((seed >> (i * 5)) % 25)
        x = max(10, min(W - hero.width - 10, x))
        y = max(H // 3, min(H - hero.height - 10, y))
        # лёгкая тень под ногами
        shadow = Image.new("RGBA", (hero.width, 24), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).ellipse([4, 4, hero.width - 4, 20], fill=(0, 0, 0, 70))
        shadow = shadow.filter(ImageFilter.GaussianBlur(6))
        canvas.alpha_composite(shadow, (x, y + hero.height - 14))
        canvas.alpha_composite(hero, (x, y))

    # Виньетка детского кадра
    final = canvas.convert("RGB")
    final = ImageEnhance.Color(final).enhance(1.08)
    final = ImageEnhance.Contrast(final).enhance(1.05)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    final.save(out, "PNG", optimize=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--refs", required=True, help="пути к эталонам через запятую")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    refs = [Path(x.strip()) for x in a.refs.split(",") if x.strip()]
    path = compose(a.prompt, refs, Path(a.out))
    print(f"[singular_offline_art] {path} {path.stat().st_size}b refs={len(refs)}")


if __name__ == "__main__":
    main()
