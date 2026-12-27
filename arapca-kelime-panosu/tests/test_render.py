"""Task 2: renderer çekirdeği ve dinamik numaralandırma testleri."""

from __future__ import annotations

import unittest

from scripts.render import (
    render_card,
    render_meaning,
    render_sarf,
    render_title,
    section_numbers,
)
from tests.factories import pattern_card, verb_card


class RenderCoreTests(unittest.TestCase):
    def test_full_verb_numbers(self):
        n = section_numbers(verb_card())
        self.assertEqual(n["sentence"], "1")
        self.assertEqual(n["title"], "2")
        self.assertEqual(n["sarf"], "3")
        self.assertEqual(n["meaning"], "4 & 5")
        self.assertEqual(n["harf"], "6")
        self.assertEqual(n["note"], "7")
        self.assertEqual(n["examples"], "8")
        self.assertEqual(n["senses"], "9")
        self.assertEqual(n["extras"], "10")
        self.assertEqual(n["questions"], "11")

    def test_numbers_shift_when_optional_blocks_are_missing(self):
        c = verb_card(harf=None, senses=[], extras=[])
        n = section_numbers(c)
        self.assertIsNone(n["harf"])
        self.assertEqual(n["note"], "6")
        self.assertEqual(n["examples"], "7")
        self.assertEqual(n["questions"], "8")

    def test_title_has_no_meaning_repeat(self):
        html = render_title(pattern_card())
        self.assertIn('class="title-head"', html)
        self.assertIn('class="word"', html)
        self.assertNotIn("meaning-ar", html)

    def test_meaning_rendered_once(self):
        html = render_card(verb_card())
        self.assertEqual(html.count('class="meaning-ar'), 1)
        self.assertEqual(html.count('class="meaning-tr"'), 1)

    def test_empty_ant_does_not_render_ant(self):
        c = verb_card(meaning={**verb_card()["meaning"], "ant": ""})
        html = render_meaning(c)
        self.assertNotIn('class="ant-item"', html)
        self.assertNotIn("Zıt Anlam:", html)

    def test_html_is_escaped(self):
        c = verb_card(note="<script>alert(1)</script>")
        html = render_card(c)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>alert(1)</script>", html)

    def test_sarf_note_is_rendered_after_forms(self):
        html = render_sarf(verb_card())
        self.assertIn('class="note sarf-note"', html)
        self.assertIn("II. bab; تَرْبِيَة masdarı.", html)
        self.assertGreater(html.index("sarf-note"), html.index('class="sarf"'))

    def test_sarf_note_is_escaped(self):
        html = render_sarf(verb_card(sarfNote="<b>not</b>"))
        self.assertIn("&lt;b&gt;not&lt;/b&gt;", html)
        self.assertNotIn("<b>not</b>", html)

    def test_empty_harf_object_skips_section_and_shifts_numbers(self):
        c = verb_card(harf={"chips": [], "note": ""})
        n = section_numbers(c)
        self.assertIsNone(n["harf"])
        self.assertEqual(n["note"], "6")
        self.assertEqual(n["examples"], "7")
        self.assertEqual(n["questions"], "10")
        html = render_card(c)
        self.assertNotIn("Harf-i Cer", html)
        self.assertIn("10. Konuşma Soruları", html)


if __name__ == "__main__":
    unittest.main()
