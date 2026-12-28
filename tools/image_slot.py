#!/usr/bin/env python3
"""Слот генератора кадра, протокол genesis.image_request.v1.

Конвейер пишет запрос в JSON ({request} в image_cmd), любой генератор читает его
и кладёт кадр в out. Результат проверяется здесь, словам генератора не верим.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image

PROTOCOL = "genesis.image_request.v1"
MIN_WIDTH = 1280
ASPECT = 16 / 9


class SlotError(ValueError):
    pass


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_request(out: Path, *, prompt: str, composition: str,
                  refs: dict[str, Path], zoom: str) -> Path:
    path = out.with_suffix(".request.json")
    path.write_text(json.dumps({
        "schema": PROTOCOL, "prompt": prompt, "composition": composition, "zoom": zoom,
        "refs": [{"hero": h, "path": str(p), "sha256": _sha(p)} for h, p in refs.items()],
        "min_width": MIN_WIDTH, "aspect": "16:9", "out": str(out),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def validate_output(out: Path, refs: dict[str, Path]) -> None:
    try:
        with Image.open(out) as img:
            img.verify()
        with Image.open(out) as img:
            width, height = img.size
    except Exception as exc:  # noqa: BLE001 - любой сбой чтения = отказ
        raise SlotError(f"{out.name}: не читается как изображение: {exc}") from exc
    if width < MIN_WIDTH or abs(width / height / ASPECT - 1) > 0.03:
        raise SlotError(f"{out.name}: размер {width}x{height}, нужно 16:9 от {MIN_WIDTH} px")
    if _sha(out) in {_sha(p) for p in refs.values()}:
        raise SlotError(f"{out.name}: вместо кадра возвращён эталон")
