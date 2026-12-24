#!/usr/bin/env python3
"""Apply the session-6 owner-directives append to AUDIT.md (genesis-engine-project/genesis).

Usage:
  python3 apply_session6_append.py AUDIT.md AUDIT_append_session6.md [--dry-run]

MUST run AFTER apply_session5_append.py (the session-5 section must already be present).
What it does:
  1. Own section number = (max existing ## number) + 1  ->  first free after session-5.
  2. Substitutes placeholders: {SELF} -> own section number, {S5} -> session-5 section
     number (located by its marker heading "НЕЗАВИСИМАЯ ВЕРИФИКАЦИЯ СЕССИИ-5").
  3. Inserts the session-6 register row at the END of the §10 table (right before
     "## 11.", i.e. after the session-5 row if present).
  4. Appends the new section at EOF after a "---" separator.
  5. Idempotent: refuses to run twice. Verifies anchors before touching anything.
"""
import re
import sys

MARKER_S6 = "ДИРЕКТИВЫ ВЛАДЕЛЬЦА (СЕССИЯ-6)"
MARKER_S5 = "НЕЗАВИСИМАЯ ВЕРИФИКАЦИЯ СЕССИИ-5"
ROW_PREFIX = "| 2026-12-24 | Сессия-6"


def fail(msg: str) -> None:
    print(f"ABORT: {msg}")
    sys.exit(1)


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    if len(args) != 2:
        fail("usage: apply_session6_append.py AUDIT.md AUDIT_append_session6.md [--dry-run]")
    audit_path, append_path = args

    audit = open(audit_path, encoding="utf-8").read()
    append = open(append_path, encoding="utf-8").read()

    if MARKER_S6 in audit:
        fail("session-6 append already applied (marker found) — nothing to do")

    # session-5 section must exist to resolve {S5}
    m5 = re.search(r"^## (\d+)\. .*" + re.escape(MARKER_S5), audit, re.M)
    if not m5:
        fail("session-5 section not found in AUDIT.md — run apply_session5_append.py first")
    s5 = m5.group(1)

    # own number: first free after the current maximum
    existing = sorted({int(n) for n in re.findall(r"^## (\d+)\. ", audit, re.M)})
    self_n = max(existing) + 1

    # extract register row
    rows = [ln for ln in append.splitlines() if ln.startswith(ROW_PREFIX)]
    if len(rows) != 1:
        fail(f"expected exactly 1 register row, found {len(rows)}")
    row = rows[0]

    # extract section: from the heading to EOF
    m = re.search(r"^## 16\. ДИРЕКТИВЫ.*$", append, re.M)
    if not m:
        fail("heading '## 16. ДИРЕКТИВЫ …' not found in append file")
    section = "---\n\n" + append[m.start():].rstrip() + "\n"

    # placeholder substitution
    section = section.replace("## 16. ДИРЕКТИВЫ", f"## {self_n}. ДИРЕКТИВЫ")
    section = section.replace("{SELF}", str(self_n)).replace("{S5}", s5)
    row = row.replace("{SELF}", str(self_n)).replace("{S5}", s5)

    # anchor for register insert: the '## 11.' heading
    lines = audit.splitlines()
    anchor_idx = next((i for i, ln in enumerate(lines) if ln.startswith("## 11.")), None)
    if anchor_idx is None:
        fail("anchor '## 11.' not found in AUDIT.md — register table structure changed")

    if dry:
        print(f"DRY RUN ok: session-5=§{s5}, own=§{self_n}; would insert 1 register row "
              f"before line {anchor_idx + 1} and append section §{self_n} "
              f"({len(section.splitlines())} lines) at EOF")
        return

    # insert AFTER the last register-row line (not before '## 11.'): the table may be
    # followed by a '---' separator, and inserting before the heading would drop the
    # row out of the table.
    ins_idx = anchor_idx
    while ins_idx > 0 and not lines[ins_idx - 1].startswith("| 2026-12-24"):
        ins_idx -= 1
    out = lines[:ins_idx] + [row] + lines[ins_idx:]
    result = "\n".join(out).rstrip("\n") + "\n\n" + section
    with open(audit_path, "w", encoding="utf-8") as f:
        f.write(result)

    print(f"OK: session-5=§{s5}; own section §{self_n} appended at EOF; register row inserted")
    print("next: git add AUDIT.md && git commit && git push, then open PR with base main")


if __name__ == "__main__":
    main()
