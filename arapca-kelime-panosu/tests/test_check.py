"""Task 7: statik içerik denetimi (``check.py``) testleri."""

from __future__ import annotations

import contextlib
import io
import json
import unittest
from pathlib import Path

from scripts.build import build
from scripts.check import check_lesson, main, normalize
from scripts.validate import LessonError, load_lesson
from tests.factories import lesson, temp_lesson, verb_card


class NormalizeTests(unittest.TestCase):
    def test_normalize_strips_harakat_tatweel_and_punctuation(self):
        self.assertEqual(normalize("رَبَّى،"), normalize("ربى"))
        self.assertEqual(normalize("رَـبَّى"), normalize("ربى"))

    def test_normalize_strips_mark_tags_and_collapses_whitespace(self):
        self.assertEqual(
            normalize("<mark>رُبِّيَتِ</mark>  الْآنِسَةُ"),
            normalize("ربيت الآنسة"),
        )


class CheckTests(unittest.TestCase):
    def test_duplicate_example_and_sense_is_flagged(self):
        c = verb_card()
        c["senses"][0]["exampleAr"] = c["examples"][0]["ar"]
        errs = check_lesson(lesson(cards=[c]))
        self.assertTrue(any(e.startswith("duplicate:") for e in errs))

    def test_shared_source_sentence_is_not_a_duplicate(self):
        c1, c2 = verb_card(num=1), verb_card(num=2, word="ثَانٍ")
        data = lesson(cards=[c1, c2])
        # Yalnızca kaynak cümle paylaşılır; içerik cümleleri farklıdır.
        self.assertEqual(
            normalize(c1["sentence"]["ar"]), normalize(c2["sentence"]["ar"])
        )
        self.assertNotEqual(
            normalize(c1["examples"][0]["ar"]),
            normalize(c2["examples"][0]["ar"]),
        )
        self.assertFalse(any(e.startswith("duplicate:") for e in check_lesson(data)))

    def test_same_source_identical_example_is_flagged(self):
        c1, c2 = verb_card(num=1), verb_card(num=2, word="ثَانٍ")
        c2["examples"][0]["ar"] = c1["examples"][0]["ar"]
        errs = check_lesson(lesson(cards=[c1, c2]))
        self.assertTrue(any(e.startswith("duplicate:") for e in errs))

    def test_different_source_identical_example_is_flagged(self):
        c1, c2 = verb_card(num=1), verb_card(num=2, word="ثَانٍ")
        c2["sentence"] = {
            "ar": "جُمْلَةٌ أُخْرَى فِيهَا <mark>ثَانٍ</mark>.",
            "tr": "İçinde ثَانٍ geçen başka bir cümle.",
        }
        c2["examples"][0]["ar"] = c1["examples"][0]["ar"]
        errs = check_lesson(lesson(cards=[c1, c2]))
        self.assertTrue(any(e.startswith("duplicate:") for e in errs))

    def test_duplicate_message_uses_card_num(self):
        c1, c2 = verb_card(num=4), verb_card(num=9, word="ثَانٍ")
        c2["examples"][0]["ar"] = c1["examples"][0]["ar"]
        errs = check_lesson(lesson(cards=[c1, c2]))
        message = next(
            (e for e in errs if e.startswith("duplicate:")),
            "",
        )
        self.assertIn("kart 9", message)
        self.assertIn("kart 4", message)

    def test_example_cannot_copy_source_sentence(self):
        c = verb_card()
        c["examples"][0]["ar"] = c["sentence"]["ar"]
        errs = check_lesson(lesson(cards=[c]))
        self.assertTrue(any(e.startswith("duplicate:") for e in errs))

    def test_missing_anchor_is_flagged(self):
        html = '<a href="#kelime-2">x</a><article id="kelime-1"></article>'
        errs = check_lesson(lesson(cards=[verb_card()]), html)
        self.assertTrue(any(e.startswith("anchor:") for e in errs))

    def test_todo_is_flagged(self):
        c = verb_card(note="TODO: düzelt")
        errs = check_lesson(lesson(cards=[c]))
        self.assertTrue(any(e.startswith("todo:") for e in errs))

    def test_valid_lesson_is_clean(self):
        self.assertEqual(check_lesson(lesson(cards=[verb_card()])), [])

    def test_missing_harakat_is_flagged(self):
        c = verb_card()
        c["sarf"][0]["value"] = "ربى"
        errs = check_lesson(lesson(cards=[c]))
        self.assertTrue(any(e.startswith("harakat:") for e in errs))

    def test_mark_count_mismatch_is_flagged(self):
        html = (
            '<section class="text-table">'
            '<a class="text-mark" href="#kelime-1">a</a>'
            '<a class="text-mark" href="#kelime-2">b</a>'
            '</section>'
        )
        errs = check_lesson(lesson(cards=[verb_card()]), html)
        self.assertTrue(any(e.startswith("mark_count:") for e in errs))

    def test_build_refuses_check_errors(self):
        with temp_lesson(approved=True, todo=True) as tmp:
            with self.assertRaises(LessonError):
                build(Path(tmp) / "lesson.json", Path(tmp) / "out.html")
            self.assertFalse((Path(tmp) / "out.html").exists())

    def test_rendered_build_output_is_clean(self):
        with temp_lesson(approved=True) as tmp:
            out = Path(tmp) / "out.html"
            build(Path(tmp) / "lesson.json", out)
            data = json.loads(
                (Path(tmp) / "lesson.json").read_text(encoding="utf-8")
            )
            html = out.read_text(encoding="utf-8")
            self.assertEqual(check_lesson(data, html), [])


class MainTests(unittest.TestCase):
    def test_main_returns_zero_and_prints_ok(self):
        with temp_lesson(approved=True) as tmp:
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main([str(Path(tmp) / "lesson.json")])
            self.assertEqual(code, 0)
            self.assertIn("OK", stdout.getvalue())

    def test_main_returns_one_on_todo(self):
        with temp_lesson(approved=True, todo=True) as tmp:
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                code = main([str(Path(tmp) / "lesson.json")])
            self.assertEqual(code, 1)
            self.assertIn("todo:", stderr.getvalue())

    def test_main_reads_optional_html(self):
        with temp_lesson(approved=True) as tmp:
            out = Path(tmp) / "out.html"
            build(Path(tmp) / "lesson.json", out)
            code = main(
                [str(Path(tmp) / "lesson.json"), str(out)],
            )
            self.assertEqual(code, 0)


class LoadTests(unittest.TestCase):
    def test_load_lesson_used_by_main_roundtrip(self):
        with temp_lesson(approved=True) as tmp:
            data = load_lesson(Path(tmp) / "lesson.json")
            self.assertEqual(check_lesson(data), [])


if __name__ == "__main__":
    unittest.main()
