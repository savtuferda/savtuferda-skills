"""Task 1: doğrulama sözleşmesi testleri."""

import unittest

from scripts.validate import has_harakat, validate_lesson
from tests.factories import lesson, pattern_card, verb_card


class ValidateTests(unittest.TestCase):
    def test_valid_verb_has_no_errors(self):
        self.assertEqual(validate_lesson(lesson(cards=[verb_card()])), [])

    def test_valid_pattern_has_no_errors(self):
        self.assertEqual(validate_lesson(lesson(cards=[pattern_card()])), [])

    def test_mark_count_must_match_cards(self):
        data = lesson(cards=[verb_card()])
        data["lines"][0]["ar"] += " <mark>ثَانٍ</mark>"
        self.assertTrue(any(e.startswith("mark_count:") for e in validate_lesson(data)))

    def test_verb_requires_root(self):
        c = verb_card()
        c.pop("root")
        self.assertTrue(any(e.startswith("root:") for e in validate_lesson(lesson(cards=[c]))))

    def test_pattern_without_root_is_valid(self):
        self.assertEqual(validate_lesson(lesson(cards=[pattern_card()])), [])

    def test_pattern_requires_structure(self):
        c = pattern_card()
        c.pop("structure")
        self.assertTrue(any(e.startswith("structure:") for e in validate_lesson(lesson(cards=[c]))))

    def test_unvocalized_word_errors(self):
        c = verb_card(word="ربى")
        self.assertTrue(any(e.startswith("harakat:") for e in validate_lesson(lesson(cards=[c]))))

    def test_one_question_is_allowed_three_is_not(self):
        c = verb_card(questions=[{"level": "A2", "ar": "مَنْ رَبَّاكَ؟"}])
        self.assertEqual(validate_lesson(lesson(cards=[c])), [])
        c["questions"] *= 3
        self.assertTrue(any(e.startswith("questions:") for e in validate_lesson(lesson(cards=[c]))))

    def test_ayat_requires_source(self):
        c = verb_card(extras=[{"tag": "ayet", "ar": "…", "tr": "…", "src": ""}])
        self.assertTrue(any(e.startswith("extras:") for e in validate_lesson(lesson(cards=[c]))))

    def test_multi_mark_line_can_share_sentence(self):
        data = lesson(cards=[verb_card(num=1), verb_card(num=2, word="ثَانٍ")])
        data["lines"][0]["ar"] = "<mark>رَبَّى</mark> … <mark>ثَانٍ</mark>"
        self.assertEqual(validate_lesson(data), [])

    # --- Zorunlu içerik boş olamaz (final review Important 1) ---

    def test_empty_sentence_fields_error(self):
        for field in ("ar", "tr"):
            c = verb_card()
            c["sentence"][field] = "  "
            errors = validate_lesson(lesson(cards=[c]))
            self.assertTrue(
                any(e.startswith("sentence:") for e in errors), f"sentence.{field}"
            )

    def test_empty_example_fields_error(self):
        for field in ("ar", "tr"):
            c = verb_card()
            c["examples"][0][field] = ""
            errors = validate_lesson(lesson(cards=[c]))
            self.assertTrue(
                any(e.startswith("examples:") for e in errors), f"example.{field}"
            )

    def test_empty_sense_fields_error(self):
        for field in ("ar", "tr", "exampleAr", "exampleTr"):
            c = verb_card()
            c["senses"][0][field] = ""
            errors = validate_lesson(lesson(cards=[c]))
            self.assertTrue(
                any(e.startswith("senses:") for e in errors), f"senses.{field}"
            )

    def test_empty_question_ar_errors(self):
        c = verb_card()
        c["questions"][0]["ar"] = ""
        errors = validate_lesson(lesson(cards=[c]))
        self.assertTrue(any(e.startswith("questions:") for e in errors))

    def test_empty_extra_fields_error(self):
        for field in ("ar", "tr"):
            c = verb_card()
            c["extras"][0][field] = ""
            errors = validate_lesson(lesson(cards=[c]))
            self.assertTrue(
                any(e.startswith("extras:") for e in errors), f"extras.{field}"
            )

    def test_empty_syn_errors_but_empty_ant_is_allowed(self):
        c = verb_card()
        c["meaning"] = {**c["meaning"], "syn": ""}
        self.assertTrue(
            any(e.startswith("meaning:") for e in validate_lesson(lesson(cards=[c])))
        )
        c = verb_card()
        c["meaning"] = {**c["meaning"], "ant": ""}
        self.assertEqual(validate_lesson(lesson(cards=[c])), [])

    def test_noun_and_adjective_require_sarf_note(self):
        for kind in ("noun", "adjective"):
            c = verb_card(kind=kind)
            c["sarfNote"] = "   "
            errors = validate_lesson(lesson(cards=[c]))
            self.assertTrue(any(e.startswith("sarf:") for e in errors), kind)
            self.assertEqual(validate_lesson(lesson(cards=[verb_card(kind=kind)])), [])

    def test_zero_marks_or_zero_cards_error(self):
        data = lesson(cards=[verb_card()])
        data["lines"][0]["ar"] = "لا يوجد أي علامة هنا."
        self.assertTrue(
            any(e.startswith("mark_count:") for e in validate_lesson(data))
        )
        empty = lesson(cards=[])
        self.assertTrue(
            any(e.startswith("mark_count:") for e in validate_lesson(empty))
        )

    def test_has_harakat_detects_vowel_marks(self):
        self.assertTrue(has_harakat("رَبَّى"))
        self.assertTrue(has_harakat("ثَانٍ"))
        self.assertFalse(has_harakat("ربى"))


if __name__ == "__main__":
    unittest.main()
