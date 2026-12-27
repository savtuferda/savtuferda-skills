#!/usr/bin/env python3
"""Hard gate: refuse to continue until the teacher has approved the manifest.

Usage:
  python check_gate.py manifest.json

A valid manifest is the object written by check_marks.py with:
  approved: true
  approved_by: "<teacher's name>"
  approved_at: "<ISO date/time>"
  corrections: {reviewed: true, count: N, line_count: N, items: [...]}
  items: [ ... at least one item ... ]

The corrections block proves the teacher reviewed the transcript before
marking. Without it the gate stays closed.

Legacy list manifests (the old format) are rejected: re-run check_marks.py and approve again.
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
    print(f"GATE BLOCKED: {msg}", file=sys.stderr)
    print("Do not write cards or HTML. Return to the marking checkpoint and ask the teacher.", file=sys.stderr)
    return 1


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    path = Path(sys.argv[1])
    if not path.exists():
        return fail(f"manifest not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        return fail(f"cannot read manifest: {exc}")

    if isinstance(data, list):
        return fail("legacy list manifest; re-run check_marks.py and get a new approval")
    if not isinstance(data, dict):
        return fail("manifest must be a JSON object")
    if data.get("approved") is not True:
        return fail("approved is not true")
    if not str(data.get("approved_by", "")).strip():
        return fail("approved_by is empty; record who approved the boundaries")
    approved_by = str(data["approved_by"]).strip()
    if approved_by.lower() in {"agent", "ai", "assistant", "bot", "opencode", "claude", "codex"}:
        return fail("approved_by looks like the agent; the teacher must approve the boundaries")
    if not str(data.get("approved_at", "")).strip():
        return fail("approved_at is empty; record the approval date/time")

    errors = data.get("errors")
    if isinstance(errors, list) and errors:
        return fail(f"check_marks.py reported {len(errors)} error(s): {errors[0]}")

    corrections = data.get("corrections")
    if not isinstance(corrections, dict):
        return fail("no correction pass recorded; export duzeltmeler.json from the marking tool "
                    "and rerun check_marks.py with it as the third argument")
    if corrections.get("reviewed") is not True:
        return fail("the correction pass is not reviewed; the teacher must export duzeltmeler.json")
    if corrections.get("status") != "match":
        return fail("marked.txt does not match the corrected text; redo the marking after the corrections")
    count = corrections.get("count")
    corr_items = corrections.get("items")
    if not isinstance(count, int) or count < 0:
        return fail("corrections.count is missing or invalid")
    if not isinstance(corr_items, list) or len(corr_items) != count:
        return fail("corrections.items does not match corrections.count")
    if not isinstance(corrections.get("line_count"), int):
        return fail("corrections.line_count is missing or invalid")

    items = data.get("items")
    if not isinstance(items, list) or not items:
        return fail("items is empty; there is nothing to teach")

    for i, item in enumerate(items, 1):
        if not isinstance(item, dict):
            return fail(f"item {i} is not an object")
        for key in ("line", "start", "end", "exact"):
            if key not in item:
                return fail(f"item {i} is missing {key}")
        if not str(item["exact"]).strip():
            return fail(f"item {i} has an empty exact span")

    print(f"GATE OK: {len(items)} approved items")
    print(f"approved_by: {data['approved_by']} · approved_at: {data['approved_at']}")
    print(f"corrections: {count} (reviewed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
