#!/usr/bin/env python3
"""Apply the session-5 audit append to AUDIT.md (genesis-engine-project/genesis).

Usage:
  python3 apply_session5_append.py /path/to/AUDIT.md /path/to/AUDIT_append_session5.md [--dry-run]

What it does:
  1. Extracts the register row (Part 1) and the new section (Part 2) from the append file.
  2. Picks the section number: smallest free number >= 15 ("first merged takes the number",
     house rule proposed in the append). Renumbers internal "§16" references accordingly.
  3. Inserts the register row at the END of the §10 table (right before the "## 11." heading).
  4. Appends the new section at EOF after a "---" separator.
  5. Idempotent: refuses to run twice. Verifies anchors before touching anything.
Run it in your local clone, then commit/push/PR yourself (the session does not handle tokens).
"""
import re
import sys

MARKER = "НЕЗАВИСИМАЯ ВЕРИФИКАЦИЯ СЕССИИ-5"


def fail(msg: str) -> None:
    print(f"ABORT: {msg}")
    sys.exit(1)


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    if len(args) != 2:
        fail("usage: apply_session5_append.py AUDIT.md AUDIT_append_session5.md [--dry-run]")
    audit_path, append_path = args

    audit = open(audit_path, encoding="utf-8").read()
    append = open(append_path, encoding="utf-8").read()

    if MARKER in audit:
        fail("append already applied (marker found) — nothing to do")

    # --- extract part 1: the register row line
    row_lines = [ln for ln in append.splitlines() if ln.startswith("| 2026-12-24 | Сессия-5")]
    if len(row_lines) != 1:
        fail(f"expected exactly 1 register row, found {len(row_lines)}")
    row = row_lines[0]

    # --- extract part 2: everything from the section heading to EOF
    m = re.search(r"^## 16\. НЕЗАВИСИМАЯ.*$", append, re.M)
    if not m:
        fail("section heading '## 16. НЕЗАВИСИМАЯ …' not found in append file")
    section = "---\n\n" + append[m.start():].rstrip() + "\n"

    # --- choose the section number: smallest free >= 15
    existing = sorted({int(n) for n in re.findall(r"^## (\d+)\. ", audit, re.M)})
    new_n = next(n for n in range(15, 40) if n not in existing)
    if new_n != 16:
        section = section.replace("## 16. НЕЗАВИСИМАЯ", f"## {new_n}. НЕЗАВИСИМАЯ")
        import re as _re
        section = _re.sub(r"^### 16\.", f"### {new_n}.", section, flags=_re.M)
        section = section.replace("§16", f"§{new_n}")
        row = row.replace("§16", f"§{new_n}")
        print(f"note: section renumbered 16 -> {new_n} (existing sections: {existing})")

    # --- anchor for register insert: the '## 11.' heading
    lines = audit.splitlines()
    anchor_idx = next((i for i, ln in enumerate(lines) if ln.startswith("## 11.")), None)
    if anchor_idx is None:
        fail("anchor '## 11.' not found in AUDIT.md — register table structure changed")

    if dry:
        print(f"DRY RUN ok: would insert 1 register row before line {anchor_idx + 1} "
              f"and append section §{new_n} ({len(section.splitlines())} lines) at EOF")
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

    added_rows = result.count("| 2026-12-24 | Сессия-5")
    print(f"OK: register rows added: {added_rows}; section §{new_n} appended at EOF")
    print("next: git add AUDIT.md && git commit && git push, then open PR with base main")


if __name__ == "__main__":
    main()
