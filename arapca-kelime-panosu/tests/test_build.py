"""Task 5: build CLI ve zorunlu onay kapısı testleri."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.build import build, main
from scripts.validate import LessonError
from tests.factories import lesson, temp_lesson, verb_card


class BuildTests(unittest.TestCase):
    def test_build_writes_html(self):
        with temp_lesson(approved=True) as tmp:
            out = Path(tmp) / "out.html"
            build(Path(tmp) / "lesson.json", out)
            self.assertTrue(out.exists())
            self.assertIn("<html", out.read_text(encoding="utf-8"))

    def test_build_refuses_without_approved(self):
        with temp_lesson(approved=False) as tmp:
            out = Path(tmp) / "out.html"
            with self.assertRaises(LessonError):
                build(Path(tmp) / "lesson.json", out)
            self.assertFalse(out.exists())

    def test_build_refuses_approved_false_text(self):
        with temp_lesson(research="approved: false") as tmp:
            with self.assertRaises(LessonError):
                build(Path(tmp) / "lesson.json", Path(tmp) / "out.html")

    def test_cli_prints_output_path(self):
        with temp_lesson(approved=True) as tmp:
            code = main([str(Path(tmp) / "lesson.json"), str(Path(tmp) / "out.html")])
            self.assertEqual(code, 0)

    def test_build_finds_stem_research_file(self):
        with tempfile.TemporaryDirectory(prefix="alp-build-") as tmp:
            lesson_path = Path(tmp) / "mini.json"
            lesson_path.write_text(
                json.dumps(lesson(cards=[verb_card()]), ensure_ascii=False),
                encoding="utf-8",
            )
            (Path(tmp) / "mini-research.md").write_text(
                "approved: true\n", encoding="utf-8"
            )
            out = Path(tmp) / "out.html"
            build(lesson_path, out)
            self.assertTrue(out.exists())

    def test_canonical_false_wins_over_named_true(self):
        with tempfile.TemporaryDirectory(prefix="alp-build-") as tmp:
            lesson_path = Path(tmp) / "lesson.json"
            lesson_path.write_text(
                json.dumps(lesson(cards=[verb_card()]), ensure_ascii=False),
                encoding="utf-8",
            )
            (Path(tmp) / "research.md").write_text(
                "approved: false\n", encoding="utf-8"
            )
            (Path(tmp) / "lesson-research.md").write_text(
                "approved: true\n", encoding="utf-8"
            )
            out = Path(tmp) / "out.html"
            with self.assertRaises(LessonError) as ctx:
                build(lesson_path, out)
            self.assertIn("approval: research.md başında", str(ctx.exception))
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
