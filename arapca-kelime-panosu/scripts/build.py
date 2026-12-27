"""Build CLI: JSON + assets → tek HTML dosyası.

``build`` katmanı; ``validate.py`` sözleşmesini denetler, ``research.md``
(kanonik; yoksa örnek düzende ``<stem>-research.md``) içindeki zorunlu
``approved: true`` kapısını kontrol eder, ``assets/panel.css`` ve
``assets/panel.js`` içeriğini ``render.py`` sayfasına gömer ve sonucu tek
dosyaya yazar. Onay satırı yoksa HTML üretilmez.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# ``python scripts/build.py`` ile doğrudan çalıştırıldığında ``scripts`` paketi
# içe aktarılabilsin diye skill kökünü sys.path'e ekle.
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from scripts.check import check_lesson
from scripts.render import render_page
from scripts.validate import LessonError, load_lesson, validate_lesson

__all__ = ["check_approval", "build", "main"]

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
APPROVAL_LINE = "approved: true"
# Kapı, dosyanın yalnızca ilk anlamlı satırlarını tarar.
_MEANINGFUL_LIMIT = 5


def check_approval(research_path: Path) -> None:
    """Onay dosyasının başında ``approved: true`` olup olmadığını denetler.

    Dosya yoksa veya ilk anlamlı satırlar arasında tam ``approved: true`` satırı
    yoksa ``LessonError`` fırlatılır. Hata mesajı, kapıyı hangi dosyanın
    denetlediğini adıyla söyler.
    """
    research_path = Path(research_path)
    name = research_path.name
    try:
        text = research_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise LessonError([f"approval: {name} okunamadı: {exc}"]) from exc

    meaningful = 0
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        meaningful += 1
        if stripped == APPROVAL_LINE:
            return
        if meaningful >= _MEANINGFUL_LIMIT:
            break

    raise LessonError(
        [f"approval: {name} başında 'approved: true' satırı yok"]
    )


def _research_path(lesson_path: Path) -> Path:
    """Onay dosyasını bulur; kanonik ``research.md`` her zaman önce gelir.

    ``lessons/<slug>/research.md`` varsa o kullanılır; yoksa örnek ders
    düzenindeki ``<stem>-research.md`` (``examples/mini.json`` →
    ``examples/mini-research.md``) denenir. İkisi de yoksa kanonik yol döner ve
    ``check_approval`` dosya adıyla birlikte hata verir.
    """
    canonical = lesson_path.with_name("research.md")
    if canonical.exists():
        return canonical
    named = lesson_path.with_name(f"{lesson_path.stem}-research.md")
    if named.exists():
        return named
    return canonical


def build(
    lesson_path: Path,
    out_path: Path,
    *,
    require_approval: bool = True,
) -> Path:
    """Ders JSON'unu doğrular, onay kapısından geçirir ve HTML yazar.

    Akış: JSON yükle → ``validate_lesson`` → hata varsa ``LessonError`` → onay
    kapısı → ``assets/panel.css`` + ``assets/panel.js`` oku → ``render_page`` →
    ``check_lesson`` → ``out_path.write_text``. Hata durumunda dosya yazılmaz.
    """
    lesson_path = Path(lesson_path)
    out_path = Path(out_path)

    data = load_lesson(lesson_path)
    errors = validate_lesson(data)
    if errors:
        raise LessonError(errors)

    if require_approval:
        check_approval(_research_path(lesson_path))

    css = (ASSETS_DIR / "panel.css").read_text(encoding="utf-8")
    js = (ASSETS_DIR / "panel.js").read_text(encoding="utf-8")
    html = render_page(data, css, js)
    errors = check_lesson(data, html)
    if errors:
        raise LessonError(errors)
    out_path.write_text(html, encoding="utf-8")
    return out_path


def main(argv: list[str] | None = None) -> int:
    """CLI giriş noktası; başarıda çıktı yolunu yazdırıp 0, hatada stderr'e
    mesaj yazıp 1 döndürür."""
    parser = argparse.ArgumentParser(
        description="Ders JSON'unu tek dosyalık HTML'e derler."
    )
    parser.add_argument("lesson", help="Ders JSON dosyası (lesson.json)")
    parser.add_argument("out", help="Çıktı HTML dosyası")
    args = parser.parse_args(argv)

    try:
        out = build(args.lesson, args.out)
    except LessonError as exc:
        print(f"hata: {exc}", file=sys.stderr)
        return 1

    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
