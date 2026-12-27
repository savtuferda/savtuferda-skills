"""Task 3: kalıp kartı renderer'ı testleri."""

from __future__ import annotations

import unittest

from scripts.render import (
    render_card,
    render_edat_table,
    render_pattern_examples,
    render_structure,
    render_syn_ant,
    render_title,
)
from tests.factories import pattern_card


class PatternRenderTests(unittest.TestCase):
    def test_positive_column_is_after_negative(self):
        html = render_structure(pattern_card())
        self.assertLess(html.index("compare-col minus"), html.index("compare-col plus"))
        self.assertIn("OLUMSUZ", html)
        self.assertIn("OLUMLU", html)

    def test_pattern_without_negative_renders_one_column(self):
        c = pattern_card()
        c["structure"].pop("negative")
        html = render_structure(c)
        self.assertIn("compare-col plus", html)
        self.assertNotIn("compare-col minus", html)

    def test_non_an_pattern_uses_yapi_and_no_form_tag(self):
        """`أَنْ` almayan tek sütunlu kalıp: YAPI başlığı, Arapça form etiketi yok."""
        c = pattern_card(
            word="عَلَى الرَّحْبِ وَالسَّعَةِ",
            structure={
                "positive": {
                    "formula": ["عَلَى", "الرَّحْبِ", "وَالسَّعَةِ"],
                    "example": "نَزَلَ الضَّيْفُ عِنْدَنَا عَلَى الرَّحْبِ وَالسَّعَةِ.",
                    "tr": "Misafir yanımıza genişlik ve rahatlık içinde indi.",
                }
            },
        )
        html = render_structure(c)
        self.assertIn("YAPI", html)
        self.assertNotIn("OLUMLU", html)
        self.assertNotIn(">أَنْ<", html)
        # Tek sütun: `.compare > .compare-col:only-child` CSS'i tam genişlik verir.
        self.assertEqual(html.count('<section class="compare-col'), 1)
        # Başlık altında form rozeti de üretilmez.
        self.assertNotIn("form-badges", render_title(c))

    def test_pattern_examples_are_grouped_by_form(self):
        html = render_pattern_examples(pattern_card())
        self.assertLess(html.index("compare-col minus"), html.index("compare-col plus"))
        self.assertEqual(html.count("compare-col"), 2)

    def test_mixed_form_examples_render_flat_without_loss(self):
        c = pattern_card()
        examples = [
            {
                "level": "A2",
                "form": "positive",
                "ar": "مِنَ الْأَفْضَلِ أَنْ تَنَامَ مُبَكِّرًا.",
                "tr": "Erken yatman daha iyi olur.",
            },
            {
                "level": "B1",
                "form": "negative",
                "ar": "مِنَ الْأَفْضَلِ أَلَّا تَتَأَخَّرَ عَنِ الدَّرْسِ.",
                "tr": "Derse gecikmemen daha iyi olur.",
            },
            {
                "level": "A2",
                "ar": "مِنَ الْأَفْضَلِ أَنْ تَشْرَبَ الْمَاءَ كَثِيرًا.",
                "tr": "Bol su içmen daha iyi olur.",
            },
        ]
        c["examples"] = examples
        html = render_pattern_examples(c)
        for example in examples:
            self.assertIn(example["ar"], html)
        self.assertNotIn("compare-col", html)

    def test_examples_heading_includes_levels(self):
        html = render_pattern_examples(pattern_card())
        self.assertIn("Metindeki Anlamıyla Örnekler (A2–B2)", html)

    def test_edat_table_is_rtl(self):
        html = render_edat_table(pattern_card())
        self.assertIn('class="edat-table"', html)
        self.assertIn('dir="rtl"', html)
        self.assertIn("مِنْ", html)
        self.assertIn("أَلَّا", html)

    def test_syn_ant_row_has_label_left_value_right(self):
        html = render_syn_ant(pattern_card())
        self.assertIn('class="syn-label"', html)
        self.assertIn('class="syn-value', html)
        self.assertLess(html.index("syn-label"), html.index("syn-value"))

    def test_structure_note_is_rendered_after_columns(self):
        html = render_structure(pattern_card())
        self.assertIn('<p class="note">', html)
        self.assertIn("أَلَّا = أَنْ + لَا", html)
        self.assertLess(html.index("compare-col plus"), html.index('<p class="note">'))

    def test_structure_note_is_escaped(self):
        c = pattern_card()
        c["structure"]["note"] = "<b>not</b>"
        html = render_structure(c)
        self.assertIn("&lt;b&gt;not&lt;/b&gt;", html)
        self.assertNotIn("<b>not</b>", html)

    def test_edat_table_renders_harf_note_below_table(self):
        html = render_edat_table(pattern_card())
        self.assertIn('<p class="note">', html)
        self.assertIn("أَلَّا = أَنْ + لَا", html)
        self.assertLess(html.index("</table>"), html.index('<p class="note">'))

    def test_edat_table_does_not_render_chips(self):
        html = render_edat_table(pattern_card())
        self.assertNotIn('class="chips"', html)

    def test_pattern_meaning_rendered_once(self):
        html = render_card(pattern_card())
        self.assertEqual(html.count('class="meaning-ar'), 1)


if __name__ == "__main__":
    unittest.main()
