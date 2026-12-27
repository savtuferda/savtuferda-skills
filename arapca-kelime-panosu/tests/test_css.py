"""Task 6: tasarım sistemi CSS'i testleri.

Testler ``assets/panel.css`` dosyasının renderer'ın ürettiği sınıfları
karşıladığını, pastel kart sistemini, iki sütunlu kalıp düzenini, test modunu,
mobil ve yazdırma kurallarını denetler.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_PATH = ROOT / "assets" / "panel.css"

# Test modunda kart bazında gizlenen Türkçe çeviri sınıfları (renderer adları).
TR_CLASSES = (
    ".sentence-tr",
    ".meaning-tr",
    ".compare-ex-tr",
    ".ex-tr",
    ".sense-tr",
    ".sense-ex-tr",
    ".extra-tr",
    ".q-tr",
)


def css_text() -> str:
    """CSS dosyasını okur."""
    return CSS_PATH.read_text(encoding="utf-8")


def declarations(source: str, selector: str) -> str:
    """Düz bir kuralın (veya seçici listesindeki bir üyenin) gövdesini döndürür."""
    source = re.sub(r"/\*.*?\*/", "", source, flags=re.S)
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", source):
        selectors = [part.strip() for part in match.group(1).split(",")]
        if selector in selectors:
            return match.group(2)
    return ""


def block_after(source: str, marker: str) -> str:
    """``marker``dan sonraki ilk süslü bloğun içeriğini (iç içe bloklarla) döndürür."""
    start = source.index(marker)
    open_brace = source.index("{", start)
    depth = 0
    for index in range(open_brace, len(source)):
        char = source[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return source[open_brace + 1:index]
    raise AssertionError(f"Kapanmamış blok: {marker}")


class CssTests(unittest.TestCase):
    def test_required_selectors_exist(self):
        css = css_text()
        for sel in [
            ".hero",
            ".controls",
            ".card",
            ".block",
            ".label",
            ".sarf-form",
            ".compare",
            ".compare-col.plus",
            ".compare-col.minus",
            ".form-badges",
            ".form-chip",
            ".edat-table",
            ".syn-ant-row",
            ".ant-item",
            ".test-mode",
            ".collapsed",
            ".learned",
        ]:
            self.assertIn(sel, css, f"eksik seçici: {sel}")

    def test_note_class_is_muted_and_small(self):
        decl = declarations(css_text(), ".note")
        self.assertIn("font-size: 13.5px", decl)
        self.assertIn("color: #64748b", decl)

    def test_mobile_and_print_rules_exist(self):
        css = css_text()
        self.assertIn("@media (max-width: 720px)", css)
        self.assertIn("@media print", css)

    def test_no_external_urls(self):
        css = css_text()
        self.assertNotIn("url(http", css)
        self.assertNotIn("@import", css)

    def test_page_shell_classes_are_styled(self):
        """Renderer'ın gerçek sayfa kabuğu sınıfları da stillenmeli."""
        css = css_text()
        for sel in ("header.top", ".page", ".index", ".cards", ".text-table", ".line"):
            self.assertIn(sel, css, f"eksik sayfa sınıfı: {sel}")

    def test_card_uses_inline_card_color_with_pastel_mix(self):
        css = css_text()
        self.assertIn("var(--card", css)
        self.assertIn("color-mix(in srgb, var(--card) 12%, white)", css)

    def test_compare_is_two_columns_on_desktop(self):
        decl = declarations(css_text(), ".compare")
        self.assertIn("grid-template-columns: 1fr 1fr", decl)

    def test_compare_stacks_and_puts_positive_first_on_mobile(self):
        mobile = block_after(css_text(), "@media (max-width: 720px)")
        self.assertIn("grid-template-columns: 1fr", declarations(mobile, ".compare"))
        self.assertIn("order: -1", declarations(mobile, ".compare-col.plus"))

    def test_single_compare_column_spans_full_width(self):
        """Olumsuz biçimi olmayan kalıpta tek olumlu sütun yarım kalmamalı."""
        decl = declarations(css_text(), ".compare > .compare-col:only-child")
        self.assertIn("grid-column: 1 / -1", decl)

    def test_edat_table_is_rtl_and_right_aligned(self):
        css = css_text()
        self.assertIn("direction: rtl", declarations(css, ".edat-table"))
        self.assertIn("text-align: right", declarations(css, ".edat-table td"))

    def test_syn_ant_row_has_two_ends(self):
        decl = declarations(css_text(), ".syn-ant-row")
        self.assertIn("display: flex", decl)
        self.assertIn("justify-content: space-between", decl)

    def test_test_mode_hides_translations_until_revealed(self):
        css = css_text()
        for cls in TR_CLASSES:
            self.assertIn(
                f"body.test-mode .card:not(.revealed) {cls}", css, f"gizleme yok: {cls}"
            )
            self.assertIn(
                f"body.test-mode .card.revealed {cls}", css, f"gösterme yok: {cls}"
            )
        # Metin tablosu kart dışında olduğu için ayrı kural gerekir.
        self.assertIn("body.test-mode .line-tr", css)

    def test_collapsed_and_learned_states_are_styled(self):
        css = css_text()
        self.assertIn(".card.collapsed .card-sentence", css)
        self.assertIn(".card.collapsed .card-body", css)
        self.assertIn(".card.collapsed > .block", css)
        self.assertIn(".card.learned", css)

    def test_reduced_motion_exists(self):
        self.assertIn("prefers-reduced-motion", css_text())

    def test_print_expands_collapsed_cards_and_shows_cut_content(self):
        printing = block_after(css_text(), "@media print")
        self.assertIn(".card.collapsed", printing)
        self.assertIn("display: block", printing)
        self.assertIn(".block", printing)

    def test_print_hides_interactive_controls(self):
        printing = block_after(css_text(), "@media print")
        for sel in (".controls", ".index", ".card-toggle", ".learn-btn", ".reveal-btn"):
            self.assertIn(sel, printing, f"yazdırmada gizlenmiyor: {sel}")


if __name__ == "__main__":
    unittest.main()
