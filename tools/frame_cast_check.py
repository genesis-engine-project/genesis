#!/usr/bin/env python3
"""Кто на самом деле в кадре: каждый заявленный герой ровно один раз, чужих нет.

Шаблоны берутся из всех ракурсов модельного листа (голова/лицо), поиск -
нормированная корреляция по масштабам. Генератору на слово не верим: смотрим пиксели.
Граница: находит героя в ракурсе, близком к нарисованному на листе.
"""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import singular_offline_art as soa  # noqa: E402

SHRINK = 0.35          # поиск на уменьшенном кадре
THRESHOLD = 0.82
MIN_SIDE = 20          # мелкий шаблон похож на что угодно
HEIGHTS = [int(150 * 1.04 ** i) for i in range(40)]  # рост героя в кадре, px


def _views(mask: np.ndarray) -> list[tuple[int, int, int, int]]:
    """Рамки отдельных ракурсов; слипшиеся соседи режутся по самому тонкому столбцу."""
    boxes, queue = [], soa._components(mask)
    while queue:
        part = queue.pop()
        x0, y0, x1, y1 = soa._box(part)
        w, h = x1 - x0, y1 - y0
        if h <= 0.2 * mask.shape[0] or w <= 0.35 * h:
            continue  # палитра, мелочь и обрезки
        if w <= h:
            boxes.append((x0, y0, x1, y1))
            continue
        piece = soa._paint(mask.shape, part)
        lo, hi = x0 + int(0.4 * h), x0 + min(int(0.9 * h), int(0.8 * w))
        cut = lo + int(piece[:, lo:hi].sum(axis=0).argmin())
        left, right = piece.copy(), piece
        left[:, cut:] = False
        right[:, :cut + 1] = False
        queue += soa._components(left) + soa._components(right)
    return boxes


@lru_cache(maxsize=32)
def _templates(sheet: str) -> list[tuple[Image.Image, float]]:
    """(фрагмент лица, доля роста фигуры) для каждого ракурса листа."""
    with Image.open(sheet) as img:
        rgba, figure = soa.figure_mask(img)
    boxes = _views(figure)
    if not boxes:
        raise ValueError(f"на листе нет фигур: {sheet}")
    tallest = max(b[3] - b[1] for b in boxes)
    color = Image.fromarray(rgba[:, :, :3])
    out = []
    for x0, y0, x1, y1 in boxes:
        w, h = x1 - x0, y1 - y0
        full = h >= 0.75 * tallest
        top, bottom = (0.08, 0.40) if full else (0.20, 0.75)
        crop = (x0 + int(0.22 * w), y0 + int(top * h),
                x0 + int(0.78 * w), y0 + int(bottom * h))
        if figure[crop[1]:crop[3], crop[0]:crop[2]].mean() < 0.75:
            continue  # пустой фон в шаблоне совпадает с любым краем тени
        out.append((color.crop(crop), (crop[3] - crop[1]) / tallest))
    return out


class _Frame:
    """Спектр и интегральные суммы кадра считаются один раз на все шаблоны."""

    def __init__(self, image: np.ndarray):
        self.h, self.w = image.shape[:2]
        self.shape = (_fast(self.h + self.h // 2), _fast(self.w + self.w // 2))
        self.channels = [image[:, :, c] for c in range(3)]
        self.spectra = [np.fft.rfft2(c, self.shape) for c in self.channels]
        self.sums = [(_integral(c), _integral(c * c)) for c in self.channels]

    def ncc(self, tpl: np.ndarray) -> np.ndarray:
        th, tw = tpl.shape[:2]

        def window(c: np.ndarray) -> np.ndarray:
            return c[th:, tw:] - c[:-th, tw:] - c[th:, :-tw] + c[:-th, :-tw]

        total = 0.0
        for i in range(3):
            t = tpl[:, :, i] - tpl[:, :, i].mean()
            norm = np.sqrt((t * t).sum()) or 1.0
            corr = np.fft.irfft2(self.spectra[i] * np.fft.rfft2(t[::-1, ::-1], self.shape),
                                 self.shape)[th - 1:self.h, tw - 1:self.w]
            first, second = self.sums[i]
            var = window(second) - window(first) ** 2 / (th * tw)
            ok = var > 25.0 * th * tw  # ровный фон не сравнивается
            total = total + np.where(ok, corr / (np.sqrt(np.where(ok, var, 1.0)) * norm), 0.0)
        return total / 3


def _integral(a: np.ndarray) -> np.ndarray:
    return np.pad(a, ((1, 0), (1, 0))).cumsum(0).cumsum(1)


def _fast(n: int) -> int:
    """Ближайший размер >= n из множителей 2, 3, 5 - быстрое преобразование Фурье."""
    while True:
        m = n
        for f in (2, 3, 5):
            while m % f == 0:
                m //= f
        if m == 1:
            return n
        n += 1


def find_hero(image: _Frame, sheet: Path) -> list[tuple[float, int, int, int]]:
    """Непересекающиеся находки героя: (score, cx, cy, радиус фигуры) в пикселях кадра."""
    hits = []
    for tpl, share in _templates(str(sheet)):
        for height in HEIGHTS:
            th = round(height * share * SHRINK)
            tw = round(tpl.width * th / tpl.height)
            if th < MIN_SIDE or tw < MIN_SIDE or th >= image.h or tw >= image.w:
                continue
            t = np.asarray(tpl.resize((tw, th), Image.Resampling.BOX), dtype=np.float64)
            score = image.ncc(t)
            for y, x in zip(*np.nonzero(score >= THRESHOLD)):
                hits.append((float(score[y, x]), int((x + tw / 2) / SHRINK),
                             int((y + th / 2) / SHRINK), int(0.3 * height)))
    kept: list[tuple[float, int, int, int]] = []
    for hit in sorted(hits, reverse=True):
        if all(np.hypot(hit[1] - k[1], hit[2] - k[2]) > max(hit[3], k[3]) for k in kept):
            kept.append(hit)
    return kept


def check_cast(frame_path: Path, sheets: dict[str, Path], cast: list[str]) -> dict:
    """sheets - эталоны всех известных героев; cast - кто должен быть в кадре."""
    with Image.open(frame_path) as img:
        small = img.convert("RGB").resize(
            (round(img.width * SHRINK), round(img.height * SHRINK)), Image.Resampling.BOX)
    frame = _Frame(np.asarray(small, dtype=np.float64))
    found = {hero: find_hero(frame, sheet) for hero, sheet in sheets.items()}
    # одно место не может быть двумя героями: остаётся лучший
    taken: list[tuple[str, tuple]] = []
    for hero, hit in sorted(((h, x) for h, xs in found.items() for x in xs),
                            key=lambda p: -p[1][0]):
        if all(np.hypot(hit[1] - t[1], hit[2] - t[2]) > max(hit[3], t[3]) for _, t in taken):
            taken.append((hero, hit))
    counts = {hero: sum(h == hero for h, _ in taken) for hero in sheets}
    problems = [f"{h}: найдено {n}, ожидалось {int(h in cast)}"
                for h, n in counts.items() if n != int(h in cast)]
    problems += [f"{h}: нет эталона" for h in cast if h not in sheets]
    return {"ok": not problems, "counts": counts, "problems": problems,
            "best": {h: round(v[0][0], 3) for h, v in found.items() if v}}
