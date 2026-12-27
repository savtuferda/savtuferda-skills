#!/usr/bin/env python3
"""Apply the teacher's corrections and write the clean text used for marking.

Usage:
  python apply_corrections.py duzeltmeler.json text-corrected.txt
  python apply_corrections.py duzeltmeler.json text-corrected.txt --original text-vocalized.txt

The input is the file exported by the "Duzeltmeleri indir" button of
assets/marking-tool.html:

  {
    "reviewed": true,
    "line_count": 26,
    "count": 2,
    "corrections": [{"line": 1, "before": "...", "after": "..."}],
    "text": ["...", "..."]
  }

What it does:
  - refuses a file the teacher did not review (reviewed must be true),
  - checks that line_count and count agree with the data,
  - replays the corrections on the original text when --original is given,
    so a stale or hand-edited corrections file is caught,
  - writes the corrected text (one line per text unit, UTF-8),
  - prints the correction table for the lesson record.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def fail(msg: str) -> int:
    print(f"ERROR: {msg}", file=sys.stderr)
    return 1


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2

    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    original: Path | None = None
    if "--original" in sys.argv:
        i = sys.argv.index("--original")
        if i + 1 >= len(sys.argv):
            return fail("--original needs a path")
        original = Path(sys.argv[i + 1])

    if not src.exists():
        return fail(f"corrections file not found: {src}")
    try:
        data = json.loads(src.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        return fail(f"cannot read {src}: {exc}")
    if not isinstance(data, dict):
        return fail("corrections file must be a JSON object")
    if data.get("reviewed") is not True:
        return fail("reviewed is not true; export the file from the marking tool after the correction pass")

    corrections = data.get("corrections")
    text = data.get("text")
    if not isinstance(corrections, list):
        return fail("corrections must be a list")
    if not isinstance(text, list) or not all(isinstance(x, str) for x in text):
        return fail("text must be a list of strings")
    if data.get("line_count") != len(text):
        return fail(f"line_count is {data.get('line_count')!r} but text has {len(text)} lines")
    if data.get("count") != len(corrections):
        return fail(f"count is {data.get('count')!r} but corrections has {len(corrections)} entries")

    for n, c in enumerate(corrections, 1):
        if not isinstance(c, dict):
            return fail(f"correction {n} is not an object")
        for key in ("line", "before", "after"):
            if key not in c:
                return fail(f"correction {n} is missing {key}")
        if not isinstance(c["line"], int) or not 1 <= c["line"] <= len(text):
            return fail(f"correction {n} has an invalid line: {c['line']!r}")
        if not isinstance(c["before"], str) or not isinstance(c["after"], str):
            return fail(f"correction {n}: before/after must be strings")

    # Replay on the original so a stale corrections file cannot pass silently.
    if original is not None:
        if not original.exists():
            return fail(f"original text not found: {original}")
        lines = original.read_text(encoding="utf-8-sig").splitlines()
        if len(lines) != len(text):
            return fail(
                f"original has {len(lines)} lines but corrections expect {len(text)}; "
                "the corrections belong to a different text")
        for n, c in enumerate(corrections, 1):
            idx = c["line"] - 1
            if lines[idx] != c["before"]:
                return fail(
                    f"correction {n} (line {c['line']}) does not match the original text; "
                    "re-export from the marking tool")
            lines[idx] = c["after"]
        if lines != text:
            return fail(
                "text does not equal the original plus corrections; "
                "re-export from the marking tool instead of editing the JSON by hand")

    dst.write_text("\n".join(text) + "\n", encoding="utf-8")

    print(f"Reviewed corrections: {len(corrections)}")
    if corrections:
        print("\n| # | Line | Before | After |")
        print("|---|---|---|---|")
        for n, c in enumerate(corrections, 1):
            print(f"| {n} | {c['line']} | {c['before']} | {c['after']} |")
    else:
        print("No corrections: the teacher confirmed the normalized text as-is.")
    print(f"\nCorrected text written: {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
