"""Task 10: ``SKILL.md`` ve referans belgelerinin sözleşme testleri."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class SkillDocsTests(unittest.TestCase):
    def test_frontmatter(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: arapca-kelime-panosu\n"))
        self.assertIn("description:", text)

    def test_commands_and_gates_are_documented(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for required in ["scripts/build.py", "scripts/check.py", "scripts/qa.js",
                         "approved: true", "savtuferda-lesson-page"]:
            self.assertIn(required, text)

    def test_references_exist(self):
        for name in ["research-protocol.md", "card-schema.md", "design-system.md", "translation.md"]:
            self.assertTrue((ROOT / "references" / name).exists())

    def test_description_marks_static_panel(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = text.split("---", 2)[1]
        self.assertIn("statik", frontmatter.lower())
        self.assertIn("panel", frontmatter.lower())

    def test_references_are_substantive(self):
        expected = {
            "research-protocol.md": ["almaany", "3–6", "atasözü", "TDK"],
            "card-schema.md": ["meta.slug", "structure", "harf.rows", "examples.form"],
            "design-system.md": ["pastel", "Test Modu", "Mobil", "Yazdırma"],
            "translation.md": ["bitişik zamir", "belirsizlik", "düzeltilmez"],
        }
        for name, needles in expected.items():
            text = (ROOT / "references" / name).read_text(encoding="utf-8")
            for needle in needles:
                self.assertIn(needle, text, f"{name}: {needle!r} eksik")


if __name__ == "__main__":
    unittest.main()
