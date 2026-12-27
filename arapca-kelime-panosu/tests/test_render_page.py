"""Task 4: sayfa kabuğu, sözlük/ek kullanım, metin tablosu ve blok bağlama testleri."""

from __future__ import annotations

import unittest

from scripts.render import render_card, render_page
from tests.factories import lesson, pattern_card, verb_card


class PageRenderTests(unittest.TestCase):
    def test_senses_and_extras_get_numbers_9_and_10(self):
        html = render_card(verb_card())
        self.assertIn("9. Arapça Sözlüklerde", html)
        self.assertIn("10. Ek Kullanımlar", html)

    def test_no_senses_extras_moves_questions_to_9(self):
        html = render_card(verb_card(senses=[], extras=[]))
        self.assertIn("9. Konuşma Soruları", html)

    def test_info_is_unnumbered_and_before_questions(self):
        html = render_card(verb_card())
        self.assertIn("Ek Bilgi", html)
        self.assertNotIn("11. Ek Bilgi", html)
        self.assertLess(html.index("Ek Bilgi"), html.index("Konuşma Soruları"))

    def test_pattern_card_includes_edat_table_and_sixth_block(self):
        html = render_card(pattern_card())
        self.assertIn("6. Harf-i Cer ve Edatlar", html)
        self.assertIn('class="edat-table"', html)

    def test_page_inlines_css_js_and_data(self):
        html = render_page(lesson(cards=[verb_card()]), "/*css*/", "/*js*/")
        self.assertIn("<style>", html)
        self.assertIn("/*css*/", html)
        self.assertIn('id="lesson-data"', html)
        self.assertIn("/*js*/", html)
        self.assertIn('lang="tr"', html)

    def test_text_table_links_to_card_ids(self):
        html = render_page(lesson(cards=[verb_card()]), "", "")
        self.assertIn('href="#kelime-1"', html)
        self.assertIn('id="kelime-1"', html)

    def test_json_script_cannot_break_out(self):
        c = verb_card(note="</script><script>alert(1)</script>")
        html = render_page(lesson(cards=[c]), "", "")
        self.assertNotIn("</script><script>alert(1)</script>", html)

    def test_mark_attributes_are_stripped(self):
        """Kaynak cümledeki `<mark onclick=...>` özniteliği çıktıya geçmez."""
        c = verb_card()
        c["sentence"]["ar"] = (
            'قَبْلَ <mark onclick="alert(1)">رُبِّيَتِ</mark> بَعْدُ.'
        )
        html = render_card(c)
        self.assertNotIn("onclick", html)
        self.assertIn("<mark>رُبِّيَتِ</mark>", html)

    # --- Step 3 gereksinimleri (Task 9 seçicilerinin karşılıkları) ---

    def test_page_has_control_bar_ids(self):
        html = render_page(lesson(cards=[verb_card()]), "", "")
        for ident in (
            "searchInput",
            "levelFilter",
            "searchCount",
            "testModeBtn",
            "trToggleBtn",
            "collapseAll",
            "printBtn",
            "progressText",
            "progressBar",
        ):
            self.assertIn(f'id="{ident}"', html)

    def test_body_has_lesson_id(self):
        html = render_page(lesson(cards=[verb_card()]), "", "")
        self.assertIn('data-lesson-id="ornek-ders"', html)

    def test_card_article_has_data_attributes(self):
        html = render_card(verb_card())
        self.assertIn('id="kelime-1"', html)
        self.assertIn('data-num="1"', html)
        self.assertIn("data-search=", html)

    def test_examples_carry_data_level_and_form(self):
        html = render_card(pattern_card())
        self.assertIn('data-level="A2"', html)
        self.assertIn('data-form="positive"', html)
        self.assertIn('data-form="negative"', html)

    def test_verb_card_renders_examples_block_8(self):
        html = render_card(verb_card())
        self.assertIn("8. Metindeki Anlamıyla Örnekler (A2–B2)", html)
        self.assertIn('data-level="A2"', html)
        self.assertLess(html.index("7. Kullanım Notu"), html.index("8. Metindeki Anlamıyla Örnekler"))

    def test_card_head_keeps_sentence_before_title(self):
        """Kart başlığı 1. Cümle ile başlar; 2. Kart Başlığı ondan sonra gelir."""
        html = render_card(verb_card())
        self.assertLess(html.index("1. Cümle"), html.index("2. Kart Başlığı"))
        head = html[html.index('class="card-head"'):html.index('class="card-body"')]
        self.assertIn("1. Cümle", head)
        self.assertIn("2. Kart Başlığı", head)
        self.assertIn('class="card-sentence"', head)
        self.assertNotIn("3. Sarf", head)


if __name__ == "__main__":
    unittest.main()
