"""Statik içerik denetimi: tekrar, çapa, TODO, hareke ve işaret sayısı.

``validate.py`` şemayı denetler; bu modül ise derlenmiş dersin **içeriğini**
denetler. Hata kodları sözleşmesi: ``duplicate``, ``anchor``, ``todo``,
``harakat``, ``mark_count``. Hatalar ``kod: mesaj`` biçiminde döner.

Kaynak cümle (``sentence.ar``) tekrar taramasının dışındadır: aynı metin
satırındaki iki işaret iki kart üretir ve kartlar aynı cümleyi paylaşabilir.
Örnek, sözlük ve ek kullanım cümleleri ise kaynak cümleyle aynı olamaz.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# ``python scripts/check.py`` ile doğrudan çalıştırıldığında ``scripts`` paketi
# içe aktarılabilsin diye skill kökünü sys.path'e ekle.
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from scripts.validate import LessonError, has_harakat, load_lesson

__all__ = ["check_lesson", "normalize", "main"]

# Harakeler (fetha, damme, kesra, sükûn, şedde, tenvinler) ve süper elif.
_HARAKAT_RE = re.compile(r"[\u064B-\u0652\u0670]")
_TATWEEL_RE = re.compile("\u0640")
_TAG_RE = re.compile(r"<[^>]+>")
# Harf/digit/alt çizgi dışındaki her şey (Arapça noktalama dâhil) ayırıcıdır.
_PUNCT_RE = re.compile(r"[^\w\s]")
_WS_RE = re.compile(r"\s+")

# ``…`` yer tutucudur; üç nokta (``...``) değil, tek karakter U+2026 aranır.
_TODO_RE = re.compile(r"\bTODO\b|\bTBD\b|…", re.IGNORECASE)

_MARK_TAG_RE = re.compile(r"<mark\b", re.IGNORECASE)
_TEXT_MARK_RE = re.compile(r'class="text-mark"', re.IGNORECASE)
_SCRIPT_RE = re.compile(r"<script\b.*?</script>", re.IGNORECASE | re.DOTALL)
_STYLE_RE = re.compile(r"<style\b.*?</style>", re.IGNORECASE | re.DOTALL)
_TEXT_TABLE_RE = re.compile(
    r'<section[^>]*class="text-table"[^>]*>.*?</section>',
    re.IGNORECASE | re.DOTALL,
)
_HREF_RE = re.compile(r'href="#(kelime-[A-Za-z0-9_-]+)"', re.IGNORECASE)
_ID_RE = re.compile(r'id="(kelime-[A-Za-z0-9_-]+)"', re.IGNORECASE)


def normalize(text: str) -> str:
    """Metni tekrar karşılaştırmasına hazırlar.

    HTML etiketlerini, harakeleri ve tatvili kaldırır; noktalama işaretlerini
    boşluğa çevirir, küçük harfe indirir ve boşlukları sadeleştirir.
    """
    if not isinstance(text, str):
        text = "" if text is None else str(text)
    text = _TAG_RE.sub(" ", text)
    text = _HARAKAT_RE.sub("", text)
    text = _TATWEEL_RE.sub("", text)
    text = text.casefold()
    text = _PUNCT_RE.sub(" ", text)
    return _WS_RE.sub(" ", text).strip()


def _iter_strings(obj, path: str = ""):
    """İç içe yapıdaki tüm metinleri ``(yol, metin)`` olarak üretir."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            child = f"{path}.{key}" if path else str(key)
            yield from _iter_strings(value, child)
    elif isinstance(obj, list):
        for index, value in enumerate(obj):
            yield from _iter_strings(value, f"{path}[{index}]")
    elif isinstance(obj, str):
        yield path, obj


def _content_sentences(card: dict) -> list[tuple[str, str]]:
    """Kartın tekrar taramasına giren cümlelerini ``(alan, metin)`` olarak verir."""
    items: list[tuple[str, str]] = []
    for index, example in enumerate(card.get("examples") or []):
        if isinstance(example, dict):
            items.append((f"examples[{index}].ar", str(example.get("ar", ""))))
    for index, sense in enumerate(card.get("senses") or []):
        if isinstance(sense, dict):
            items.append(
                (f"senses[{index}].exampleAr", str(sense.get("exampleAr", "")))
            )
    for index, extra in enumerate(card.get("extras") or []):
        if isinstance(extra, dict):
            items.append((f"extras[{index}].ar", str(extra.get("ar", ""))))
    return items


def _source_sentence(card: dict) -> str:
    sentence = card.get("sentence")
    if not isinstance(sentence, dict):
        return ""
    return str(sentence.get("ar", ""))


def _card_label(card: dict, index: int) -> str:
    """Hata mesajları için kart numarasını, yoksa sıra numarasını döndürür."""
    if isinstance(card, dict):
        num = card.get("num")
        if isinstance(num, int) and not isinstance(num, bool):
            return str(num)
        if isinstance(num, str) and num.strip():
            return num.strip()
    return str(index + 1)


def _check_duplicates(data: dict, errors: list[str]) -> None:
    cards = data.get("cards")
    if not isinstance(cards, list):
        return

    # Kaynak cümleler havuzun parçası değildir (birbirleriyle karşılaştırılmaz);
    # yalnızca "kopyalanamaz" kümesidir.
    sources = {
        normalized
        for card in cards
        if isinstance(card, dict) and (normalized := normalize(_source_sentence(card)))
    }

    # (normalize, alan, kart sırası, kart etiketi); kart sırası kimlik için.
    seen: list[tuple[str, str, int, str]] = []
    for index, card in enumerate(cards):
        if not isinstance(card, dict):
            continue
        label = _card_label(card, index)
        for field, text in _content_sentences(card):
            normalized = normalize(text)
            if not normalized:
                continue
            if normalized in sources:
                errors.append(
                    f"duplicate: kart {label} {field} kaynak cümleyle aynı: {text!r}"
                )
                continue
            match = next(
                (item for item in seen if item[0] == normalized),
                None,
            )
            if match is None:
                seen.append((normalized, field, index, label))
                continue
            if match[2] == index:
                errors.append(
                    f"duplicate: kart {label} {field} ile {match[1]} "
                    "aynı cümleyi kullanıyor"
                )
            else:
                errors.append(
                    f"duplicate: kart {label} {field} ile kart {match[3]} "
                    f"{match[1]} aynı cümleyi kullanıyor"
                )


def _check_todo(data: dict, errors: list[str]) -> None:
    for path, text in _iter_strings(data):
        if _TODO_RE.search(text):
            errors.append(f"todo: {path} alanında yer tutucu var: {text!r}")


def _check_harakat(data: dict, errors: list[str]) -> None:
    cards = data.get("cards")
    if not isinstance(cards, list):
        return
    for index, card in enumerate(cards):
        if not isinstance(card, dict):
            continue
        label = _card_label(card, index)
        allow_unvocalized = card.get("allowUnvocalized") is True
        if allow_unvocalized:
            continue
        word = card.get("word")
        if isinstance(word, str) and word.strip() and not has_harakat(word):
            errors.append(f"harakat: kart {label} word harekesiz: {word!r}")
        sarf = card.get("sarf")
        if isinstance(sarf, list):
            for item in sarf:
                if not isinstance(item, dict):
                    continue
                value = item.get("value")
                if (
                    isinstance(value, str)
                    and value.strip()
                    and not has_harakat(value)
                ):
                    errors.append(
                        f"harakat: kart {label} sarf değeri harekesiz: {value!r}"
                    )


def _html_mark_count(html: str) -> int:
    """Üretilmiş HTML'deki işaret sayısını döndürür.

    ``render_page`` metin tablosundaki ``<mark>``ları ``#kelime-N`` bağlantısına
    (``class="text-mark"``) çevirir; bu yüzden metin tablosu varsa bağlantılar
    sayılır. Aksi hâlde (parça HTML) ``script``/``style`` dışındaki ``<mark>``
    etiketleri sayılır.
    """
    cleaned = _SCRIPT_RE.sub(" ", html)
    cleaned = _STYLE_RE.sub(" ", cleaned)
    table = _TEXT_TABLE_RE.search(cleaned)
    if table:
        return len(_TEXT_MARK_RE.findall(table.group(0)))
    return len(_MARK_TAG_RE.findall(cleaned))


def _data_mark_count(data: dict) -> int:
    lines = data.get("lines")
    if not isinstance(lines, list):
        return 0
    total = 0
    for line in lines:
        if isinstance(line, dict):
            total += len(_MARK_TAG_RE.findall(str(line.get("ar", ""))))
    return total


def _check_mark_count(data: dict, html: str, errors: list[str]) -> None:
    cards = data.get("cards")
    card_count = len(cards) if isinstance(cards, list) else 0
    count = _html_mark_count(html)
    if count != card_count:
        errors.append(
            f"mark_count: <mark> sayısı ({count}) kart sayısıyla "
            f"({card_count}) eşleşmiyor"
        )


def _check_anchor(html: str, errors: list[str]) -> None:
    targets = {match.lower() for match in _HREF_RE.findall(html)}
    ids = {match.lower() for match in _ID_RE.findall(html)}
    for target in sorted(targets - ids):
        errors.append(f"anchor: #{target} hedefi için id bulunamadı")


def check_lesson(data: dict, html: str | None = None) -> list[str]:
    """Ders verisini ve (verilmişse) üretilmiş HTML'i denetler.

    Hata yoksa boş liste döndürür. ``html`` verilirse çapa ve ``<mark>``
    sayısı da denetlenir; verilmezse işaret sayısı ``lines`` alanından sayılır.
    """
    errors: list[str] = []
    _check_duplicates(data, errors)
    _check_todo(data, errors)
    _check_harakat(data, errors)

    if html is None:
        cards = data.get("cards")
        card_count = len(cards) if isinstance(cards, list) else 0
        count = _data_mark_count(data)
        if count != card_count:
            errors.append(
                f"mark_count: <mark> sayısı ({count}) kart sayısıyla "
                f"({card_count}) eşleşmiyor"
            )
    else:
        _check_anchor(html, errors)
        _check_mark_count(data, html, errors)

    return errors


def main(argv: list[str] | None = None) -> int:
    """CLI giriş noktası.

    ``lesson.json`` ve isteğe bağlı ``output.html`` alır. Hata varsa her hatayı
    stderr'e yazıp 1, yoksa ``OK`` yazıp 0 döndürür.
    """
    parser = argparse.ArgumentParser(
        description="Ders verisini ve üretilmiş HTML'i statik olarak denetler."
    )
    parser.add_argument("lesson", help="Ders JSON dosyası (lesson.json)")
    parser.add_argument(
        "html", nargs="?", help="İsteğe bağlı üretilmiş HTML dosyası"
    )
    args = parser.parse_args(argv)

    try:
        data = load_lesson(args.lesson)
    except LessonError as exc:
        for error in exc.errors:
            print(error, file=sys.stderr)
        return 1

    html = None
    if args.html:
        try:
            html = Path(args.html).read_text(encoding="utf-8")
        except OSError as exc:
            print(f"anchor: HTML dosyası okunamadı: {exc}", file=sys.stderr)
            return 1

    errors = check_lesson(data, html)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1

    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
