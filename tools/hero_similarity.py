#!/usr/bin/env python3
"""Сравнение кадра с эталонными модельными листами героев.

Не заменяет художественный QA. Ловит грубый дрейф: другой силуэт/палитра.
Возвращает score 0..1 (1 = близко) и ok по порогу.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps


def _load_rgb(path: Path, size: int = 128) -> np.ndarray:
    try:
        img = Image.open(path).convert("RGB")
    except Exception as exc:  # noqa: BLE001 — любой сбой чтения = нет сравнения
        raise ValueError(f"cannot read image {path}: {exc}") from exc
    img = ImageOps.contain(img, (size, size), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (size, size), (240, 236, 228))
    canvas.paste(img, ((size - img.width) // 2, (size - img.height) // 2))
    return np.asarray(canvas, dtype=np.float32)


def _hist_score(a: np.ndarray, b: np.ndarray, bins: int = 16) -> float:
    """Корреляция гистограмм по каналам RGB."""
    scores = []
    for ch in range(3):
        ha, _ = np.histogram(a[:, :, ch], bins=bins, range=(0, 256), density=True)
        hb, _ = np.histogram(b[:, :, ch], bins=bins, range=(0, 256), density=True)
        ha = ha - ha.mean()
        hb = hb - hb.mean()
        denom = (np.linalg.norm(ha) * np.linalg.norm(hb)) or 1.0
        scores.append(float(np.dot(ha, hb) / denom))
    return max(0.0, min(1.0, float(np.mean(scores)) * 0.5 + 0.5))


def _edge_score(a: np.ndarray, b: np.ndarray) -> float:
    """Сходство карт краёв (грубый силуэт)."""
    def edges(x: np.ndarray) -> np.ndarray:
        g = Image.fromarray(x.astype(np.uint8)).convert("L").filter(ImageFilter.FIND_EDGES)
        arr = np.asarray(g, dtype=np.float32)
        return (arr > 24).astype(np.float32)

    ea, eb = edges(a), edges(b)
    inter = float(np.logical_and(ea > 0, eb > 0).sum())
    union = float(np.logical_or(ea > 0, eb > 0).sum()) or 1.0
    return inter / union


def _ahash(path: Path, size: int = 16) -> np.ndarray:
    g = Image.open(path).convert("L").resize((size, size), Image.Resampling.LANCZOS)
    arr = np.asarray(g, dtype=np.float32)
    return (arr > arr.mean()).flatten()


def _hash_score(a: Path, b: Path) -> float:
    ha, hb = _ahash(a), _ahash(b)
    return float((ha == hb).mean())


def compare_to_sheet(art: Path, sheet: Path) -> dict:
    """Сравнить один кадр с одним модельным листом."""
    if not art.is_file() or not sheet.is_file():
        return {"score": 0.0, "hist": 0.0, "edge": 0.0, "hash": 0.0, "error": "missing file"}
    try:
        a, b = _load_rgb(art), _load_rgb(sheet)
    except ValueError as exc:
        return {"score": 0.0, "hist": 0.0, "edge": 0.0, "hash": 0.0, "error": str(exc)}
    hist = _hist_score(a, b)
    edge = _edge_score(a, b)
    hh = _hash_score(art, sheet)
    # Вес: палитра важнее для детских персонажей с яркой одеждой
    score = 0.45 * hist + 0.25 * edge + 0.30 * hh
    return {
        "score": round(float(score), 4),
        "hist": round(float(hist), 4),
        "edge": round(float(edge), 4),
        "hash": round(float(hh), 4),
        "art": str(art),
        "sheet": str(sheet),
    }


def check_art_heroes(
    art_path: Path,
    sheets: dict[str, Path],
    *,
    min_score: float = 0.22,
) -> dict:
    """Для кадра с несколькими героями: каждый эталон должен набрать min_score
    (кадр содержит героя — score к его листу не обязан быть высоким как 1:1 портрет,
    порог низкий, чтобы ловить только грубый провал / чужую палитру).
    """
    per: dict[str, dict] = {}
    worst = 1.0
    for hero, sheet in sheets.items():
        r = compare_to_sheet(art_path, sheet)
        per[hero] = r
        worst = min(worst, r.get("score", 0.0))
    ok = bool(sheets) and worst >= min_score
    return {
        "ok": ok,
        "min_score": min_score,
        "worst": round(float(worst if sheets else 0.0), 4),
        "heroes": per,
    }
