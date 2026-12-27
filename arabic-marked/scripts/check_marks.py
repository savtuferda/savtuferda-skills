#!/usr/bin/env python3
"""Parse [[marked]] text, validate the spans, and write a review manifest.

Usage:
  python check_marks.py marked.txt manifest.json [duzeltmeler.json]

Input format:
  في القدس، [[أَعني]] داخلَ السُّور القديمِ،
  [[يصعدون إلى]] (not: fiil + harf-i cer)

When duzeltmeler.json (the correction pass exported by the marking tool) is
given, the marked text must equal the corrected text line by line, and the
manifest records the corrections for the teacher's approval.

Output:
  manifest.json : {approved, approved_by, approved_at, source, corrections, errors, warnings, items}
  manifest.md   : a table for the teacher to approve
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def parse_line(raw: str) -> tuple[str, list[dict]]:
    """Return (plain_text, marks). Offsets are in plain_text characters."""
    plain = ""
    marks: list[dict] = []
    i = 0
    while i < len(raw):
        if raw.startswith("[[", i):
            end = raw.find("]]", i + 2)
            if end == -1:
                raise ValueError("unclosed [[ at character %d" % i)
            exact = raw[i + 2:end]
            # Accept both [[span]] (marking tool) and [[3|span]] (older selection template).
            if "|" in exact:
                prefix, exact = exact.split("|", 1)
                prefix = prefix.strip()
            else:
                prefix = ""
            start = len(plain)
            plain += exact
            stop = len(plain)
            note = ""
            j = end + 2
            m = re.match(r"\s*\(not:\s*(.*?)\)", raw[j:])
            if m:
                note = m.group(1).strip()
                j += m.end()
            if prefix:
                note = (f"id: {prefix}" + (" · " + note if note else ""))
            marks.append({"start": start, "end": stop, "exact": exact, "note": note})
            i = j
        else:
            plain += raw[i]
            i += 1
    return plain, marks


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_name("manifest.json")
    corr_src = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    if not src.exists():
        print(f"not found: {src}", file=sys.stderr)
        return 2

    raw_lines = src.read_text(encoding="utf-8-sig").splitlines()
    rows: list[dict] = []
    errors: list[str] = []
    warnings: list[str] = []
    md: list[str] = ["| # | Line | Exact span | Occurrence | Note |", "|---|---|---|---|---|"]

    corrections_block = None
    corr_text: list[str] | None = None
    corr_mismatch = False
    if corr_src is not None:
        if not corr_src.exists():
            print(f"corrections file not found: {corr_src}", file=sys.stderr)
            return 2
        try:
            corr_data = json.loads(corr_src.read_text(encoding="utf-8-sig"))
        except Exception as exc:
            print(f"cannot read {corr_src}: {exc}", file=sys.stderr)
            return 2
        if not isinstance(corr_data, dict) or corr_data.get("reviewed") is not True:
            print("corrections were not reviewed (reviewed must be true); "
                  "export duzeltmeler.json after the correction pass", file=sys.stderr)
            return 2
        items = corr_data.get("corrections")
        corr_text = corr_data.get("text")
        if not isinstance(items, list) or not isinstance(corr_text, list) \
                or not all(isinstance(x, str) for x in corr_text):
            print("invalid corrections file: corrections/text missing", file=sys.stderr)
            return 2
        if corr_data.get("count") != len(items) or corr_data.get("line_count") != len(corr_text):
            print("invalid corrections file: count or line_count does not match the data",
                  file=sys.stderr)
            return 2
        if len(raw_lines) != len(corr_text):
            errors.append(
                f"marked text has {len(raw_lines)} lines but the corrected text has "
                f"{len(corr_text)}; re-export marked.txt from the tool")
            corr_mismatch = True
        corrections_block = {
            "reviewed": True,
            "reviewed_at": corr_data.get("reviewed_at", ""),
            "count": len(items),
            "line_count": len(corr_text),
            "file": str(corr_src),
            "items": items,
        }

    for ln, raw in enumerate(raw_lines, 1):
        try:
            plain, marks = parse_line(raw)
        except ValueError as exc:
            errors.append(f"line {ln}: {exc}")
            continue
        if corr_text is not None and ln <= len(corr_text) and plain != corr_text[ln - 1]:
            errors.append(
                f"line {ln}: marked text differs from the corrected text; "
                "apply the corrections in the tool and re-export marked.txt")
            corr_mismatch = True
        if not raw.strip():
            continue
        previous_end = -1
        for m in marks:
            if not m["exact"].strip():
                errors.append(f"line {ln}: empty span")
                continue
            if m["start"] < previous_end:
                errors.append(f"line {ln}: overlapping span {m['exact']!r}")
            previous_end = max(previous_end, m["end"])
            occurrence = plain.count(m["exact"])
            if occurrence == 0:
                errors.append(f"line {ln}: span not found in the line: {m['exact']!r}")
                continue
            occurrence_index = plain[:m["start"]].count(m["exact"]) + 1
            if occurrence > 1:
                warnings.append(
                    f"line {ln}: span occurs {occurrence} times; confirm occurrence "
                    f"#{occurrence_index} ({m['exact']!r})")
            rows.append({
                "id": len(rows) + 1,
                "line": ln,
                "start": m["start"],
                "end": m["end"],
                "exact": m["exact"],
                "note": m["note"],
                "occurrence": occurrence,
                "occurrence_index": occurrence_index,
            })
            md.append(f"| {len(rows)} | {ln} | {m['exact']} | {occurrence_index}/{occurrence} | {m['note']} |")

    if corrections_block is not None:
        corrections_block["status"] = "mismatch" if corr_mismatch else "match"

    dst.write_text(json.dumps({
        "approved": False,
        "approved_by": "",
        "approved_at": "",
        "source": str(src),
        "corrections": corrections_block,
        "errors": errors,
        "warnings": warnings,
        "items": rows,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    dst.with_suffix(".md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print("\n".join(md))
    if corrections_block is None:
        print("\nCorrections: NOT SUPPLIED. Run the correction pass in the marking tool and pass")
        print("duzeltmeler.json as the third argument; the approval gate will block without it.")
    else:
        print(f"\nCorrections: {corrections_block['count']} reviewed; "
              f"line-by-line match with marked.txt: {corrections_block['status'].upper()}.")
    print("\nManifest written. Approval: PENDING (approved=false).")
    print("After the teacher approves the boundaries, set approved=true, approved_by and approved_at,")
    print("then run scripts/check_gate.py before writing any card or HTML.")
    if warnings:
        print("\nWARNINGS (confirm in the review table):")
        for w in warnings:
            print(" -", w)
    if errors:
        print("\nERRORS:", file=sys.stderr)
        for e in errors:
            print(" -", e, file=sys.stderr)
        return 1
    print(f"\nOK: {len(rows)} marks, no overlaps. Manifest: {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
