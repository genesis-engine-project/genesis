#!/usr/bin/env python3
"""Fail-closed guard: duplicate numbered H2 sections in AUDIT.md.

Lesson of 2026-12-24: five parallel PRs (#86/#87/#88/#91/#94) each appended
a different "## 15." to the canonical AUDIT.md (AUDIT.md §17.3). This tool
turns that collision into a locally detectable condition; run it before
pushing any audit delta.

Usage: python3 tools/validate_audit_sections.py [path-to-AUDIT.md]
Exit codes: 0 = no duplicate numbered H2 headings; 1 = duplicates or
missing file.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

H2_RE = re.compile(r"^## (\d+)\.")


def h2_numbers(text: str) -> list[int]:
    """Return numbers of numbered H2 headings ('## 12. Title'), in order."""
    return [int(match.group(1)) for line in text.splitlines()
            if (match := H2_RE.match(line))]


def duplicates(numbers: list[int]) -> dict[int, int]:
    """Return {number: count} for numbers occurring more than once."""
    counts: dict[int, int] = {}
    for number in numbers:
        counts[number] = counts.get(number, 0) + 1
    return {number: count for number, count in counts.items() if count > 1}


def main(argv: list[str]) -> int:
    path = Path(argv[1] if len(argv) > 1 else "AUDIT.md")
    if not path.is_file():
        print(f"validate_audit_sections: file not found: {path}")
        return 1
    numbers = h2_numbers(path.read_text(encoding="utf-8"))
    repeated = duplicates(numbers)
    if repeated:
        for number, count in sorted(repeated.items()):
            print(f"DUPLICATE: '## {number}.' occurs {count}x in {path} "
                  f"— renumber before merge")
        return 1
    print(f"OK: {len(numbers)} numbered H2 sections, no duplicates in {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
