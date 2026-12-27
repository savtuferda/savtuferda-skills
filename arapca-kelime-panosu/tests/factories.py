"""Test fabrikaları: geçerli ders ve kart sözlükleri üretir.

Farklı bloklardaki Arapça cümleler (örnek, sözlük, ek kullanım) bilinçli
olarak birbirinden farklı tutulur; böylece içerik tekrarı denetimleri
(check.py) geçerli fabrikayı hata saymaz. ``num`` 1'den farklı olduğunda
kartın içerik cümleleri Arapça bir zarfla çeşitlendirilir; yalnızca kaynak
``sentence`` paylaşılır (çok işaretli satır senaryosu).
"""

from __future__ import annotations

import contextlib
import json
import tempfile
from pathlib import Path

# Aynı kaynak cümleyi paylaşan kartların içerik cümlelerini ayırmak için
# numaraya göre döngüsel Arapça zarflar.
_VARIANT_WORDS = ("أَيْضًا", "كَذَلِكَ", "بِالتَّحْدِيدِ")


def _with_variant(text, num: int) -> str:
    """Cümleye numaraya özgü Arapça zarf ekler; boş metni değiştirmez."""
    text = str(text or "").strip()
    if not text:
        return text
    cycle, offset = divmod(num - 2, len(_VARIANT_WORDS))
    word = " ".join(
        _VARIANT_WORDS[(offset + step) % len(_VARIANT_WORDS)]
        for step in range(cycle + 1)
    )
    if text.endswith("."):
        return f"{text[:-1]} {word}."
    return f"{text} {word}"


def _vary_card_content(card: dict) -> None:
    """``num`` 1 değilse örnek/sözlük/ek cümlelerini çeşitlendirir.

    Kaynak ``sentence`` bilinçli olarak dokunulmadan bırakılır; iki kart aynı
    satırı paylaşabilir ama içerik cümleleri paylaşamaz.
    """
    num = card.get("num")
    if not isinstance(num, int) or isinstance(num, bool) or num == 1:
        return
    for example in card.get("examples") or []:
        if isinstance(example, dict) and "ar" in example:
            example["ar"] = _with_variant(example["ar"], num)
    for sense in card.get("senses") or []:
        if isinstance(sense, dict):
            for key in ("ar", "exampleAr"):
                if key in sense:
                    sense[key] = _with_variant(sense[key], num)
    for extra in card.get("extras") or []:
        if isinstance(extra, dict) and "ar" in extra:
            extra["ar"] = _with_variant(extra["ar"], num)


def verb_card(**overrides) -> dict:
    """Varsayılan geçerli bir fiil kartı döndürür."""
    card = {
        "num": 1,
        "kind": "verb",
        "word": "رَبَّى",
        "short": "رَبَّى",
        "badge": "Fiil (II. bab)",
        "color": "#2563eb",
        "line": 1,
        "sentence": {
            "ar": "آنِسَةَ مِنْشِن، <mark>رُبِّيَتِ</mark> الْآنِسَةُ الصَّغِيرَةُ فِي الْهِنْدِ كَالْأَمِيرَاتِ.",
            "tr": "Minchin Hanım, küçük hanım Hindistan'da prensesler gibi yetiştirildi.",
        },
        "sarf": [
            {"label": "Mazi", "value": "رَبَّى"},
            {"label": "Muzari", "value": "يُرَبِّي"},
            {"label": "Masdar", "value": "تَرْبِيَة"},
        ],
        "root": "ر-ب-و",
        "sarfNote": "II. bab; تَرْبِيَة masdarı.",
        "meaning": {
            "ar": "أَنْ يَعْتَنِيَ الشَّخْصُ بِالطِّفْلِ وَيُعَلِّمَهُ الْأَخْلَاقَ وَالسُّلُوكَ الْحَسَنَ حَتَّى يَكْبُرَ.",
            "tr": "Bir çocuğa bakmak, büyütmek ve ona iyi ahlak ile davranışları öğretmek.",
            "syn": "نَشَّأَ / نَمَّى",
            "ant": "أَهْمَلَ / أَضَاعَ",
        },
        "harf": {
            "chips": ["عَلَى", "فِي"],
            "note": "Bir esas üzerine / bir yerde yetiştirmek.",
        },
        "note": "Genellikle çocuk ve hayvan yetiştirmek için kullanılır; II. babdan geçişli fiildir.",
        "examples": [
            {
                "level": "A2",
                "ar": "تُرَبِّي الْأُمُّ أَطْفَالَهَا بِحُبٍّ.",
                "tr": "Anne çocuklarını sevgiyle büyütüyor.",
            },
            {
                "level": "B1",
                "ar": "رَبَّى جَدِّي دَجَاجًا وَدِيكًا فِي حَدِيقَةِ الْبَيْتِ.",
                "tr": "Dedem evin bahçesinde tavuk ve horoz yetiştirdi.",
            },
        ],
        "senses": [
            {
                "ar": "أَنْ يُنَمِّيَ الشَّخْصُ الطِّفْلَ وَيُؤَدِّبَهُ.",
                "tr": "Çocuğu büyütmek ve terbiye etmek.",
                "exampleAr": "رَبَّتِ الْمُعَلِّمَةُ الطُّلَّابَ عَلَى الْأَمَانَةِ.",
                "exampleTr": "Öğretmen öğrencileri dürüstlük üzerine yetiştirdi.",
            },
            {
                "ar": "أَنْ يُرَبِّيَ الشَّخْصُ النَّبَاتَ أَوِ الْحَيَوَانَ.",
                "tr": "Bitki veya hayvanı besleyip büyütmek.",
                "exampleAr": "رَبَّى الْمُزَارِعُ أَشْجَارَ الزَّيْتُونِ فِي حَقْلِهِ.",
                "exampleTr": "Çiftçi tarlasında zeytin ağaçları yetiştirdi.",
            },
        ],
        "extras": [
            {
                "tag": "mecaz",
                "ar": "رَبَّى فِي نَفْسِهِ الْأَمَلَ بَعْدَ سَنَوَاتٍ مِنَ الْيَأْسِ.",
                "tr": "Yıllarca süren umutsuzluğun ardından içinde umut besledi.",
                "src": "",
            },
        ],
        "info": [
            {"ar": "تَرْبِيَة", "tr": "Türkçedeki 'terbiye' kelimesi aynı kökten gelir."},
        ],
        "questions": [
            {"level": "A2", "ar": "مَنْ رَبَّاكَ فِي صِغَرِكَ؟"},
        ],
    }
    card.update(overrides)
    _vary_card_content(card)
    return card


def pattern_card(**overrides) -> dict:
    """Varsayılan geçerli bir kalıp ifade kartı döndürür (sarf yok, structure var)."""
    card = {
        "num": 1,
        "kind": "pattern",
        "word": "مِنَ الْأَفْضَلِ أَنْ / أَلَّا",
        "badge": "Kalıp İfade · Tavsiye",
        "color": "#1e40af",
        "line": 1,
        "sentence": {
            "ar": "لَكِنَّ الْبَلْدَةَ بَعِيدَةٌ جِدًّا، لِذَا <mark>مِنَ الْأَفْضَلِ أَلَّا تَأْخُذِي</mark> طِفْلَتَكِ مَعَكِ.",
            "tr": "Ama kasaba çok uzak; bu yüzden çocuğunu yanına almaman daha iyi olur.",
        },
        "structure": {
            "positive": {
                "formula": ["مِنَ الْأَفْضَلِ", "أَنْ", "فِعْلٌ مُضَارِعٌ مَنْصُوبٌ"],
                "example": "مِنَ الْأَفْضَلِ أَنْ تَسْتَرِيحَ.",
                "tr": "Dinlenmen daha iyi olur.",
            },
            "negative": {
                "formula": ["مِنَ الْأَفْضَلِ", "أَلَّا", "فِعْلٌ مُضَارِعٌ مَنْصُوبٌ"],
                "example": "مِنَ الْأَفْضَلِ أَلَّا تَتَأَخَّرَ.",
                "tr": "Gecikmemen daha iyi olur.",
            },
            "note": "أَلَّا = أَنْ + لَا",
        },
        "meaning": {
            "ar": "تَرْكِيبٌ يُفِيدُ النَّصِيحَةَ وَالتَّرْجِيحَ: مِنَ الْأَفْضَلِ أَنْ تَفْعَلَ شَيْئًا، أَوْ أَلَّا تَفْعَلَهُ.",
            "tr": "Bir şeyi yapmanın ya da yapmamanın daha iyi olacağını söyleme kalıbı.",
            "syn": "مِنَ الْأَحْسَنِ أَنْ / مِنَ الْأَجْدَرِ أَنْ",
            "ant": "",
        },
        "harf": {
            "chips": ["مِنْ", "أَنْ", "أَلَّا"],
            "rows": [
                {"edat": "مِنْ", "role": "Harf-i cer; + mecrur isim", "example": "مِنَ الْأَفْضَلِ"},
                {"edat": "أَنْ", "role": "Masdar ve nasb edatı; + muzari", "example": "أَنْ تَأْخُذِي"},
                {"edat": "أَلَّا", "role": "أَنْ + لَا; olumsuz fiil yuvası", "example": "أَلَّا تَأْخُذِي"},
            ],
            "note": "أَلَّا = أَنْ + لَا",
        },
        "note": "Metinde olumsuz şekli geçiyor; olumlu karşılığı أَنْ ile kurulur.",
        "examples": [
            {
                "level": "A2",
                "form": "positive",
                "ar": "مِنَ الْأَفْضَلِ أَنْ تَلْبَسَ مِعْطَفًا ثَقِيلًا.",
                "tr": "Kalın bir palto giymen daha iyi olur.",
            },
            {
                "level": "A2",
                "form": "negative",
                "ar": "مِنَ الْأَفْضَلِ أَلَّا تَخْرُجَ بِدُونِ مِظَلَّةٍ.",
                "tr": "Şemsiyesiz çıkmaman daha iyi olur.",
            },
        ],
        "questions": [
            {"level": "A2", "ar": "مَا مِنَ الْأَفْضَلِ أَنْ نَفْعَلَهُ فِي الْعُطْلَةِ؟"},
        ],
    }
    card.update(overrides)
    _vary_card_content(card)
    return card


def lesson(cards, **overrides) -> dict:
    """Kartları tek satırlık bir derse sarar.

    Satırdaki ``<mark>`` sayısı kart sayısına eşit olacak şekilde kurulur.
    """
    data = {
        "meta": {
            "title": "Örnek Ders",
            "slug": "ornek-ders",
            "brandAr": "سالي",
            "brandTr": "Örnek Ders · Marka",
            "lesson": "1. Bölüm",
            "updated": "2026-11-11",
        },
        "lines": [
            {
                "n": 1,
                "ar": " ".join(f"<mark>{card['word']}</mark>" for card in cards),
                "tr": "Örnek çeviri.",
            }
        ],
        "cards": list(cards),
    }
    data.update(overrides)
    return data


@contextlib.contextmanager
def temp_lesson(approved=True, research=None, todo=False):
    """Geçici klasöre ``lesson.json`` + ``research.md`` yazan context manager.

    ``approved=True`` ise ``research.md`` başına ``approved: true`` yazılır;
    değilse ``approved: true`` satırı hiç yazılmaz (dosya yine de oluşur).
    ``research`` verilirse ``research.md`` içeriği olduğu gibi onunla
    değiştirilir. ``todo=True`` ise ilk kartın ``note`` alanına ``TODO`` eklenir.
    """
    with tempfile.TemporaryDirectory(prefix="alp-build-") as tmp:
        card = verb_card()
        if todo:
            card["note"] = "TODO " + (card.get("note") or "")
        data = lesson(cards=[card])
        (Path(tmp) / "lesson.json").write_text(
            json.dumps(data, ensure_ascii=False), encoding="utf-8"
        )
        if research is not None:
            research_text = research
        elif approved:
            research_text = "approved: true\n"
        else:
            research_text = "# Araştırma notları\n"
        (Path(tmp) / "research.md").write_text(research_text, encoding="utf-8")
        yield tmp
