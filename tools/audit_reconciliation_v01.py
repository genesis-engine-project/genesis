#!/usr/bin/env python3
"""Audit Reconciliation Tool v0.1 — механическая проверка целостности канонического AUDIT.md.

Реализует F-33 (§18.7) / F-29 (§16.13.8): уникальность нумерации секций, целостность таблиц
(класс дефекта «слипшаяся таблица» PR #79: `|---||`), число H1, скан плейсхолдеров.

Fail-closed: exit 0 — ошибок нет; exit 1 — есть ERROR; exit 2 — ошибка использования.
WARN не влияет на exit-код, но печатается.

Использование: python tools/audit_reconciliation_v01.py FILE [FILE...]
"""
from __future__ import annotations

import re
import sys

HEADING_RE = re.compile(r"^(#{1,6})\s+§?\s*(\d+(?:\.\d+)*)(?=[\.\s:—–)\-]|$)")
PLACEHOLDER_RE = re.compile(r"\bTODO\b|\bFIXME\b|\bXXX\b|【|____")


def _cells(line: str) -> list[str]:
    # GitHub-семантика: «\|» внутри ячейки — литеральный пайп, не разделитель.
    masked = line.replace("\\|", "\x00")
    parts = masked.split("|")
    if parts and parts[0].strip() == "":
        parts = parts[1:]
    if parts and parts[-1].strip() == "":
        parts = parts[:-1]
    return [p.replace("\x00", "\\") for p in parts]


def _tables(lines: list[str]):
    """Возвращает блоки таблиц: (start_line, [row_lines])."""
    block: list[str] = []
    start = 0
    for i, line in enumerate(lines, 1):
        if line.lstrip().startswith("|"):
            if not block:
                start = i
            block.append(line)
        elif block:
            yield start, block
            block = []
    if block:
        yield start, block


def check_duplicate_section_numbers(lines: list[str]):
    seen: dict[str, int] = {}
    errors: list[str] = []
    for i, line in enumerate(lines, 1):
        m = HEADING_RE.match(line)
        if not m:
            continue
        num = m.group(2)
        if num in seen:
            errors.append(
                f"ERROR: L{i}: дубликат нумерации секции §{num} (впервые L{seen[num]}): {line[:80]}"
            )
        else:
            seen[num] = i
    return errors


def check_h1_count(lines: list[str]):
    h1 = [i for i, l in enumerate(lines, 1) if re.match(r"^#\s+\S", l)]
    errors: list[str] = []
    if len(h1) == 0:
        errors.append("ERROR: отсутствует заголовок H1")
    elif len(h1) > 1:
        errors.append(f"ERROR: более одного H1 (строки {h1})")
    return errors


def check_table_integrity(lines: list[str]):
    errors: list[str] = []
    for start, block in _tables(lines):
        if len(block) < 2:
            continue
        header_cells = len(_cells(block[0]))
        sep = block[1]
        if "||" in sep:
            errors.append(
                f"ERROR: L{start + 1}: слипшийся сепаратор таблицы («||» в '{sep[:40]}') — класс дефекта PR #79"
            )
        sep_cells = len(_cells(sep))
        if sep_cells != header_cells:
            errors.append(
                f"ERROR: L{start + 1}: сепаратор ({sep_cells} ячеек) не совпадает с заголовком ({header_cells})"
            )
        for j, row in enumerate(block[2:], start + 2):
            row_cells = len(_cells(row))
            if row_cells != header_cells:
                errors.append(
                    f"ERROR: L{j}: строка таблицы ({row_cells} ячеек) не совпадает с заголовком ({header_cells}): {row[:60]}"
                )
    return errors


def check_placeholders(lines: list[str]):
    warns: list[str] = []
    for i, line in enumerate(lines, 1):
        m = PLACEHOLDER_RE.search(line)
        if m:
            warns.append(f"WARN: L{i}: плейсхолдер/маркер '{m.group(0)}': {line[:60]}")
    return warns


def audit(path: str) -> tuple[list[str], list[str]]:
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    errors = (
        check_duplicate_section_numbers(lines)
        + check_h1_count(lines)
        + check_table_integrity(lines)
    )
    warns = check_placeholders(lines)
    return errors, warns


def main(argv: list[str]) -> int:
    paths = [a for a in argv if not a.startswith("--")]
    if not paths:
        print("usage: audit_reconciliation_v01.py FILE [FILE...]", file=sys.stderr)
        return 2
    total_errors = 0
    for path in paths:
        try:
            errors, warns = audit(path)
        except OSError as exc:
            print(f"ERROR: {path}: {exc}")
            total_errors += 1
            continue
        print(f"== {path}: {len(errors)} errors, {len(warns)} warnings")
        for line in errors + warns:
            print(line)
        total_errors += len(errors)
    if total_errors:
        print(f"FAIL: {total_errors} error(s)")
        return 1
    print("PASS: нарушений нет")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
