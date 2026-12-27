"""Kart HTML üreticisi (renderer çekirdeği).

``section_numbers`` bölüm numaralarını dinamik üretir; opsiyonel bloklar yoksa
sonraki numaralar kayar. ``render_*`` fonksiyonları kartın bölümlerini HTML'e
çevirir; ``render_card`` bunları tek bir ``<article>`` içinde birleştirir.

Tüm metinler ``html.escape`` ile kaçışlanır; kaynak cümledeki ``<mark>``
etiketleri korunur. Arapça bloklar ``lang="ar" dir="rtl"`` taşır.
"""

from __future__ import annotations

import html
import json
import re

__all__ = [
    "section_numbers",
    "render_card",
    "render_sentence",
    "render_title",
    "render_sarf",
    "render_structure",
    "render_meaning",
    "render_syn_ant",
    "render_pattern_examples",
    "render_examples",
    "render_edat_table",
    "render_harf",
    "render_senses",
    "render_extras",
    "render_info",
    "render_questions",
    "render_text_table",
    "render_page",
]

_MARK_TAG = re.compile(r"</?mark\b[^>]*>", re.IGNORECASE)
# Kart rengi `style="--card: #..."` olarak gömülür; geçersiz değer varsayılana düşer.
_COLOR_RE = re.compile(r"^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
_DEFAULT_CARD_COLOR = "#1e40af"

# 6'dan sonra sırayla numaralanan opsiyonel bloklar.
_NUMBERED_AFTER_MEANING = ("harf", "note", "examples", "senses", "extras", "questions")

# Ek Kullanımlar etiketlerinin Türkçe karşılıkları (sözleşmedeki tag'ler).
_EXTRA_LABELS = {
    "mecaz": "Mecaz",
    "basın": "Basın",
    "deyim": "Deyim",
    "atasözü": "Atasözü",
    "ayet": "Ayet",
    "hadis": "Hadis",
}


def _escape(text) -> str:
    """Metni HTML için kaçışlar."""
    return html.escape(str(text))


def _escape_keeping_marks(text) -> str:
    """Metni kaçışlar ama ``<mark>``/``</mark>`` etiketlerini korur.

    Yalnızca çıplak ``<mark>`` ve ``</mark>`` yeniden basılır; kaynak metindeki
    ``<mark onclick="...">`` gibi öznitelikler atılır (XSS savunması).
    """
    text = str(text)
    parts = _MARK_TAG.split(text)
    tags = _MARK_TAG.findall(text)
    out = [html.escape(parts[0])]
    for tag, part in zip(tags, parts[1:]):
        out.append("</mark>" if tag.startswith("</") else "<mark>")
        out.append(html.escape(part))
    return "".join(out)


def _card_color(card: dict) -> str:
    """Kartın ``--card`` rengini döndürür; geçersiz/boş değerde varsayılan."""
    color = str(card.get("color") or "").strip()
    return color if _COLOR_RE.match(color) else _DEFAULT_CARD_COLOR


def _tts_button(text) -> str:
    """Arapça metni sesli okumak için ``[data-tts]`` düğmesi üretir.

    Metin ``<mark>`` etiketlerinden arındırılır ve kaçışlanır; metin boşsa
    düğme üretilmez. Gerçek okuma panel.js'te ``speechSynthesis`` ile yapılır.
    """
    plain = _MARK_TAG.sub("", str(text or ""))
    plain = re.sub(r"\s+", " ", plain).strip()
    if not plain:
        return ""
    return (
        '<button type="button" class="speak-btn" data-tts '
        f'data-tts-text="{_escape(plain)}" aria-label="Sesli oku" '
        'title="Sesli oku"><span aria-hidden="true">▶</span></button>'
    )


def _block_head(label: str, tts_text="") -> str:
    """Blok etiketi ile varsa sesli okuma düğmesini tek satırda toplar."""
    parts = ['<div class="block-head">', label]
    button = _tts_button(tts_text)
    if button:
        parts.append(button)
    parts.append('</div>')
    return "".join(parts)


def _present(value) -> bool:
    """Bir opsiyonel blok gerçekten var mı? (boş list/dict/str yok sayılır)."""
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return bool(value)
    return True


def _harf_present(card: dict) -> bool:
    """``harf`` bloğu anlamlı içerik taşıyor mu?

    Boş bir ``harf`` nesnesi (``chips: []`` ve boş ``note``) bölüm açmaz ve
    numara tüketmez. Blok yalnızca dolu ``rows``, dolu ``chips`` veya metin
    içeren ``note`` varsa vardır.
    """
    harf = card.get("harf")
    if not isinstance(harf, dict):
        return False
    return bool(harf.get("rows")) or bool(harf.get("chips")) or bool(
        str(harf.get("note") or "").strip()
    )


def section_numbers(card: dict) -> dict:
    """Kartın bölüm numaralarını döndürür; olmayan bölüm ``None`` olur.

    ``sentence``=1, ``title``=2, ``sarf``/``structure``=3, ``meaning`` her zaman
    ``"4 & 5"``. Sonraki numaralar 6'dan başlayıp sırayla ``harf``, ``note``,
    ``examples``, ``senses``, ``extras``, ``questions`` bloklarından var olanlara
    verilir. ``harf`` yalnızca dolu ``rows``/``chips`` veya metin içeren ``note``
    varsa sayılır; boş ``harf`` nesnesi numara tüketmez. ``info`` numara almaz.
    """
    numbers = {
        "sentence": "1",
        "title": "2",
        "sarf": None,
        "structure": None,
        "meaning": "4 & 5",
        "harf": None,
        "note": None,
        "examples": None,
        "senses": None,
        "extras": None,
        "questions": None,
    }
    if card.get("kind") == "pattern":
        numbers["structure"] = "3"
    else:
        numbers["sarf"] = "3"
    next_num = 6
    for key in _NUMBERED_AFTER_MEANING:
        present = _harf_present(card) if key == "harf" else _present(card.get(key))
        if present:
            numbers[key] = str(next_num)
            next_num += 1
    return numbers


def _sentence_inner(card: dict) -> str:
    """1. Cümle içeriği (etiket + sesli okuma + cümle + çeviri).

    ``render_sentence`` bunu ``.block`` içine sarar; ``render_card`` ise kart
    başlığının (``.card-head``) en üstünde ``.card-sentence`` içinde kullanır.
    """
    sentence = card.get("sentence") or {}
    num = section_numbers(card)["sentence"]
    ar = _escape_keeping_marks(sentence.get("ar", ""))
    tr = _escape(sentence.get("tr", ""))
    return (
        _block_head(f'<span class="label">{num}. Cümle</span>', sentence.get("ar", ""))
        + f'<p class="sentence ar" lang="ar" dir="rtl">{ar}</p>'
        f'<p class="sentence-tr">{tr}</p>'
    )


def render_sentence(card: dict) -> str:
    """1. Cümle bloğu; kaynak cümledeki ``<mark>`` vurgusu korunur."""
    return '<div class="block">' + _sentence_inner(card) + '</div>'


def _form_label(side: dict, sign: str, paired: bool, *,
                default_plus: str, default_minus: str,
                single_default: str = "YAPI") -> tuple[str, str]:
    """Bir form sütununun (etiket, Arapça form) çiftini çözer.

    ``structure.positive``/``negative`` içindeki opsiyonel ``label`` (Türkçe
    başlık) ve ``tag`` (Arapça form) verilmişse onlar kullanılır. İki sütun
    varsa varsayılanlar ``default_minus``/``default_plus`` ve ``أَلَّا``/``أَنْ``
    olur. Tek sütunda ``tag`` yoksa (``أَنْ`` almayan kalıp) etiket
    ``single_default`` (``YAPI``) olur ve Arapça form gösterilmez.
    """
    label = side.get("label")
    tag = side.get("tag")
    if paired:
        if label is None:
            label = default_minus if sign == "minus" else default_plus
        if tag is None:
            tag = "أَلَّا" if sign == "minus" else "أَنْ"
    else:
        tag = (tag or "").strip()
        if tag:
            if label is None:
                label = default_minus if sign == "minus" else default_plus
        elif label is None:
            label = single_default
    return str(label), str(tag)


def _form_chip(sign: str, label: str, tag: str) -> str:
    """Başlık altındaki form rozetini üretir; ``tag`` boşsa rozet üretilmez."""
    if not tag:
        return ""
    return (
        f'<span class="form-chip {sign}">{_escape(label)} '
        f'<span class="ar" lang="ar" dir="rtl">{_escape(tag)}</span></span>'
    )


def _title_inner(card: dict) -> str:
    """Başlık bloğunun içeriği: rozet + etiket, ``word`` ve kalıp rozetleri.

    ``render_title`` bunu ``.block`` içine sarar; ``render_card`` ise kart
    başlığında (``.card-head``) doğrudan kullanır. Form rozetleri veri odaklıdır:
    iki formda ``Olumsuz أَلَّا`` / ``Olumlu أَنْ``; tek ``أَنْ`` almayan kalıpta
    rozet üretilmez.
    """
    num = section_numbers(card)["title"]
    badge = _escape(card.get("badge", ""))
    word = _escape(card.get("word", ""))
    parts = [
        '<div class="title-head">'
        f'<span class="badge">{badge}</span>'
        f'<span class="label">{num}. Kart Başlığı</span>'
        '</div>',
        f'<div class="word" lang="ar" dir="rtl">{word}</div>',
    ]
    if card.get("kind") == "pattern":
        structure = card.get("structure") or {}
        positive = structure.get("positive") or {}
        negative = structure.get("negative") or {}
        paired = bool(positive and negative)
        chips = []
        if negative:
            label, tag = _form_label(
                negative, "minus", paired,
                default_plus="Olumlu", default_minus="Olumsuz",
            )
            chip = _form_chip("minus", label, tag)
            if chip:
                chips.append(chip)
        if positive:
            label, tag = _form_label(
                positive, "plus", paired,
                default_plus="Olumlu", default_minus="Olumsuz",
            )
            chip = _form_chip("plus", label, tag)
            if chip:
                chips.append(chip)
        if chips:
            parts.append('<div class="form-badges">' + "".join(chips) + '</div>')
    return "".join(parts)


def render_title(card: dict) -> str:
    """2. Kart Başlığı; solda rozet, sağda etiket; altında ``word``.

    Kalıp kartında ``form-badges`` (Olumsuz ``أَلَّا`` solda, Olumlu ``أَنْ``
    sağda) eklenir.
    """
    return '<div class="block">' + _title_inner(card) + '</div>'


def render_sarf(card: dict) -> str:
    """3. Sarf bloğu; üç ``sarf-form`` ve varsa küçük ``sarfNote``, ``dir="rtl"``."""
    num = section_numbers(card)["sarf"]
    sarf = card.get("sarf") or []
    parts = ['<div class="block">', f'<span class="label">{num}. Sarf</span>']
    parts.append('<div class="sarf" dir="rtl">')
    for item in sarf:
        label = _escape(item.get("label", ""))
        value = _escape(item.get("value", ""))
        parts.append(
            '<div class="sarf-form">'
            f'<span class="sarf-label">{label}</span>'
            f'<span class="sarf-value" lang="ar" dir="rtl">{value}</span>'
            '</div>'
        )
    parts.append('</div>')
    note = str(card.get("sarfNote") or "").strip()
    if note:
        parts.append(f'<p class="note sarf-note">{_escape(note)}</p>')
    parts.append('</div>')
    return "".join(parts)


def _structure_column(sign: str, label: str, tag: str, data: dict) -> str:
    """Tek bir form sütunu üretir.

    ``sign`` "plus" (olumlu) veya "minus" (olumsuz); ``label`` Türkçe başlık,
    ``tag`` Arapça formdur (boşsa Arapça etiket basılmaz). ``data`` sütunun
    ``formula``, ``example`` ve ``tr`` alanlarını taşır.
    """
    formula = data.get("formula") or []
    example = data.get("example", "")
    tr = data.get("tr", "")
    head = f'<span class="form-tag {sign}">{_escape(label)}</span>'
    if tag:
        head += f'<span class="ar">{_escape(tag)}</span>'
    parts = [
        f'<section class="compare-col {sign}">',
        '<div class="compare-head">' + head + '</div>',
        '<div class="formula-stack">',
    ]
    n = len(formula)
    for i, part in enumerate(formula):
        if i == 0:
            color = "blue"
        elif i == n - 1:
            color = "green"
        else:
            color = "orange" if sign == "plus" else "red"
        parts.append(f'<span class="part {color}">{_escape(part)}</span>')
        if i < n - 1:
            parts.append('<span class="sym">+</span>')
    parts.append('</div>')
    parts.append(f'<div class="compare-ex">{_escape(example)}</div>')
    parts.append(f'<p class="compare-ex-tr">{_escape(tr)}</p>')
    parts.append('</section>')
    return "".join(parts)


def render_structure(card: dict) -> str:
    """3. Yapı; olumsuz sütun DOM'da önce (solda), olumlu sonra (sağda).

    Sütun başlıkları veri odaklıdır: ``structure.positive/negative`` içindeki
    opsiyonel ``label``/``tag`` kullanılır. İki sütunda varsayılanlar
    ``OLUMSUZ/أَلَّا`` ve ``OLUMLU/أَنْ``'dir. Yalnız olumlu sütun ve ``tag`` yoksa
    (``أَنْ`` almayan kalıp) başlık ``YAPI`` olur, Arapça form basılmaz.
    """
    num = section_numbers(card)["structure"]
    structure = card.get("structure") or {}
    positive = structure.get("positive") or {}
    negative = structure.get("negative") or {}
    paired = bool(positive and negative)
    parts = [
        '<div class="block">',
        f'<span class="label">{_escape(num)}. Yapı</span>',
        '<div class="compare">',
    ]
    if negative:
        label, tag = _form_label(
            negative, "minus", paired,
            default_plus="OLUMLU", default_minus="OLUMSUZ",
        )
        parts.append(_structure_column("minus", label, tag, negative))
    if positive:
        label, tag = _form_label(
            positive, "plus", paired,
            default_plus="OLUMLU", default_minus="OLUMSUZ",
        )
        parts.append(_structure_column("plus", label, tag, positive))
    parts.append('</div>')
    note = (structure.get("note") or "").strip()
    if note:
        parts.append(f'<p class="note">{_escape(note)}</p>')
    parts.append('</div>')
    return "".join(parts)


def render_meaning(card: dict) -> str:
    """4 & 5. Anlam; ``meaning-ar`` + ``meaning-tr`` + varsa eş/zıt satırları."""
    meaning = card.get("meaning") or {}
    num = section_numbers(card)["meaning"]
    parts = [
        '<div class="block">',
        _block_head(
            f'<span class="label">{_escape(num)}. Anlam ve Eş/Zıt Anlamlılar</span>',
            meaning.get("ar", ""),
        ),
        f'<p class="meaning-ar ar" lang="ar" dir="rtl">{_escape(meaning.get("ar", ""))}</p>',
        f'<p class="meaning-tr">{_escape(meaning.get("tr", ""))}</p>',
        render_syn_ant(card),
        '</div>',
    ]
    return "".join(parts)


def render_syn_ant(card: dict) -> str:
    """Eş/zıt anlam satırları; etiket solda, Arapça değer sağda.

    ``syn``/``ant`` boşsa ilgili satır hiç üretilmez; ``ant`` boşsa yalnızca
    ``syn`` satırı kalır.
    """
    meaning = card.get("meaning") or {}
    syn = (meaning.get("syn") or "").strip()
    ant = (meaning.get("ant") or "").strip()
    parts = []
    if syn:
        parts.append(
            '<div class="syn-ant-row">'
            '<span class="syn-label">Eş Anlam</span>'
            f'<span class="syn-value ar" lang="ar" dir="rtl">{_escape(syn)}</span>'
            '</div>'
        )
    if ant:
        parts.append(
            '<div class="ant-item">'
            '<span class="syn-label">Zıt Anlam:</span>'
            f'<span class="syn-value ar" lang="ar" dir="rtl">{_escape(ant)}</span>'
            '</div>'
        )
    return "".join(parts)


def _example_item(item: dict) -> str:
    """Tek bir örnek kutusu (``.ex``) üretir; ``data-level``/``data-form`` taşır."""
    level = item.get("level", "")
    ar = item.get("ar", "")
    tr = (item.get("tr") or "").strip()
    form = (item.get("form") or "").strip()
    attrs = [f'data-level="{_escape(str(level))}"']
    if form:
        attrs.append(f'data-form="{_escape(form)}"')
    parts = [
        f'<div class="ex" {" ".join(attrs)}>',
        '<div class="ex-top">'
        f'<span class="lvl {_escape(level.lower())}">{_escape(level)}</span>'
        f'{_tts_button(ar)}'
        '</div>',
        f'<p class="ar" lang="ar" dir="rtl">{_escape(ar)}</p>',
    ]
    if tr:
        parts.append(f'<p class="ex-tr">{_escape(tr)}</p>')
    parts.append('</div>')
    return "".join(parts)


def _example_column(sign: str, label: str, tag: str, items: list) -> str:
    """Bir örnek sütunu üretir; başında ``form-tag`` ve varsa Arapça form."""
    head = f'<span class="form-tag {sign}">{_escape(label)}</span>'
    if tag:
        head += f'<span class="ar">{_escape(tag)}</span>'
    parts = [
        f'<section class="compare-col {sign}">',
        '<div class="compare-head">' + head + '</div>',
    ]
    for item in items:
        parts.append(_example_item(item))
    parts.append('</section>')
    return "".join(parts)


def render_pattern_examples(card: dict) -> str:
    """8. Örnekler; tüm örneklerde ``form`` varsa iki sütun.

    ``form`` alanı eksik örnek varsa (karışık biçim) hiçbir örnek kaybolmasın
    diye tüm örnekler tek sütunda düz ``.ex`` listesi olarak basılır. Sütun
    başlıkları 3. bölümle aynı ``label``/``tag`` kurallarını izler; tek
    ``أَنْ`` almayan kalıpta ``OLUMLU``/``أَنْ`` yerine ``YAPI`` kullanılır.
    """
    num = section_numbers(card)["examples"]
    structure = card.get("structure") or {}
    positive = structure.get("positive") or {}
    negative = structure.get("negative") or {}
    paired = bool(positive and negative)
    examples = card.get("examples") or []
    forms = [(e.get("form") or "").strip() for e in examples]
    # Karışık biçim (bazı örneklerde form yok): düz liste, kayıp yok.
    grouped = bool(examples) and all(
        form in ("positive", "negative") for form in forms
    )
    parts = [
        '<div class="block">',
        f'<span class="label">{_escape(num)}. Metindeki Anlamıyla Örnekler (A2–B2)</span>',
    ]
    if grouped:
        negative_items = [
            e for e, form in zip(examples, forms) if form == "negative"
        ]
        positive_items = [
            e for e, form in zip(examples, forms) if form == "positive"
        ]
        parts.append('<div class="compare">')
        if negative_items:
            label, tag = _form_label(
                negative, "minus", paired,
                default_plus="OLUMLU", default_minus="OLUMSUZ",
            )
            parts.append(_example_column("minus", label, tag, negative_items))
        if positive_items:
            label, tag = _form_label(
                positive, "plus", paired,
                default_plus="OLUMLU", default_minus="OLUMSUZ",
            )
            parts.append(_example_column("plus", label, tag, positive_items))
        parts.append('</div>')
    else:
        for item in examples:
            parts.append(_example_item(item))
    parts.append('</div>')
    return "".join(parts)


def render_examples(card: dict, number: str) -> str:
    """8. Örnekler bloğu (kalıp dışı kartlar için); düz ``.ex`` listesi.

    Başlık ``Metindeki Anlamıyla Örnekler (A2–B2)``; her satır seviye rozeti,
    ``data-level`` ve varsa ``data-form``, Arapça ve Türkçe çeviri taşır.
    """
    examples = card.get("examples") or []
    if not number or not examples:
        return ""
    parts = [
        '<div class="block">',
        f'<span class="label">{_escape(number)}. Metindeki Anlamıyla Örnekler (A2–B2)</span>',
    ]
    for item in examples:
        parts.append(_example_item(item))
    parts.append('</div>')
    return "".join(parts)


def render_edat_table(card: dict) -> str:
    """6. Harf-i Cer ve Edatlar; ``harf.rows`` üzerinden RTL mini tablo.

    ``أَلَّا`` satırındaki görev ``أَنْ + لَا`` açılımını içerir.
    """
    harf = card.get("harf") or {}
    rows = harf.get("rows") or []
    num = section_numbers(card)["harf"]
    parts = [
        '<div class="block align-right">',
        f'<span class="label">{_escape(num)}. Harf-i Cer ve Edatlar</span>',
        '<table class="edat-table" dir="rtl">',
        '<thead><tr><th>Edat</th><th>Görevi</th><th>Örnek</th></tr></thead>',
        '<tbody>',
    ]
    for row in rows:
        edat = row.get("edat", "")
        role = row.get("role", "")
        example = row.get("example", "")
        parts.append('<tr>')
        parts.append(f'<td><span class="chip">{_escape(edat)}</span></td>')
        parts.append(f'<td>{_escape(role)}</td>')
        parts.append(f'<td class="arcell">{_escape(example)}</td>')
        parts.append('</tr>')
    parts.append('</tbody>')
    parts.append('</table>')
    note = (harf.get("note") or "").strip()
    if note:
        parts.append(f'<p class="note">{_escape(note)}</p>')
    parts.append('</div>')
    return "".join(parts)


def render_harf(card: dict) -> str:
    """6. Harf-i Cer bloğu.

    ``harf.rows`` varsa mini tabloya (``render_edat_table``) gider; yoksa fiil
    kartındaki ``chips`` + ``note`` biçiminde basılır. Harf bloğu yoksa boş döner.
    """
    num = section_numbers(card)["harf"]
    if not _harf_present(card):
        return ""
    harf = card.get("harf") or {}
    if harf.get("rows"):
        return render_edat_table(card)
    chips = harf.get("chips") or []
    note = (harf.get("note") or "").strip()
    parts = [
        '<div class="block">',
        f'<span class="label">{_escape(num)}. Harf-i Cer</span>',
    ]
    if chips:
        parts.append('<div class="chips">')
        for chip in chips:
            parts.append(f'<span class="chip">{_escape(chip)}</span>')
        parts.append('</div>')
    if note:
        parts.append(f'<p class="plain">{_escape(note)}</p>')
    parts.append('</div>')
    return "".join(parts)


def render_senses(card: dict, number: str) -> str:
    """9. Arapça Sözlüklerde bloğu; her maddede tanım, karşılık, örnek ve çeviri."""
    senses = card.get("senses") or []
    if not number or not senses:
        return ""
    kind = card.get("kind")
    word = _escape(card.get("word", ""))
    which = "Fiilinin" if kind == "verb" else "Kelimesinin"
    parts = [
        '<div class="block">',
        f'<span class="label">{_escape(number)}. Arapça Sözlüklerde «{word}» {which} Anlamları</span>',
    ]
    for item in senses:
        ar = (item.get("ar") or "").strip()
        tr = (item.get("tr") or "").strip()
        example_ar = (item.get("exampleAr") or "").strip()
        example_tr = (item.get("exampleTr") or "").strip()
        parts.append('<div class="sense">')
        if ar:
            parts.append(f'<p class="sense-ar ar" lang="ar" dir="rtl">{_escape(ar)}</p>')
        if tr:
            parts.append(f'<p class="sense-tr">{_escape(tr)}</p>')
        if example_ar:
            parts.append(
                f'<p class="sense-ex ar" lang="ar" dir="rtl">{_escape(example_ar)}</p>'
            )
        if example_tr:
            parts.append(f'<p class="sense-ex-tr">{_escape(example_tr)}</p>')
        parts.append('</div>')
    parts.append('</div>')
    return "".join(parts)


def render_extras(card: dict, number: str) -> str:
    """10. Ek Kullanımlar bloğu; etiket + Arapça + Türkçe + kaynak."""
    extras = card.get("extras") or []
    if not number or not extras:
        return ""
    parts = [
        '<div class="block">',
        f'<span class="label">{_escape(number)}. Ek Kullanımlar (Mecaz · Basın · Deyim · Atasözü · Ayet · Hadis)</span>',
    ]
    for item in extras:
        tag = item.get("tag", "")
        label = _EXTRA_LABELS.get(tag, tag)
        ar = (item.get("ar") or "").strip()
        tr = (item.get("tr") or "").strip()
        src = (item.get("src") or "").strip()
        parts.append('<div class="extra">')
        parts.append(f'<span class="extra-tag">{_escape(label)}</span>')
        if ar:
            parts.append(f'<p class="ar" lang="ar" dir="rtl">{_escape(ar)}</p>')
        if tr:
            parts.append(f'<p class="extra-tr">{_escape(tr)}</p>')
        if src:
            parts.append(f'<span class="extra-src">{_escape(src)}</span>')
        parts.append('</div>')
    parts.append('</div>')
    return "".join(parts)


def render_info(card: dict) -> str:
    """Numarasız ``Ek Bilgi`` bloğu; her madde ``.info`` kutusu olur."""
    info = card.get("info") or []
    if not info:
        return ""
    parts = ['<div class="block">', '<span class="label">Ek Bilgi</span>']
    for item in info:
        ar = (item.get("ar") or "").strip()
        tr = (item.get("tr") or "").strip()
        parts.append('<div class="info">')
        if ar:
            parts.append(f'<p class="ar" lang="ar" dir="rtl">{_escape(ar)}</p>')
        if tr:
            parts.append(f'<p>{_escape(tr)}</p>')
        parts.append('</div>')
    parts.append('</div>')
    return "".join(parts)


def render_questions(card: dict, number: str) -> str:
    """Konuşma soruları bloğu; ``q`` kutuları, numara dışarıdan gelir."""
    questions = card.get("questions") or []
    parts = ['<div class="block">', f'<span class="label">{_escape(number)}. Konuşma Soruları</span>']
    for q in questions:
        level = _escape(q.get("level", ""))
        ar = _escape(q.get("ar", ""))
        tr = (q.get("tr") or "").strip()
        parts.append(
            '<div class="q">'
            '<div class="q-top">'
            f'<span class="q-lvl">{level} Sorusu</span>'
            f'{_tts_button(q.get("ar", ""))}'
            '</div>'
            f'<p class="ar" lang="ar" dir="rtl">{ar}</p>'
        )
        if tr:
            parts.append(f'<p class="q-tr">{_escape(tr)}</p>')
        parts.append('</div>')
    parts.append('</div>')
    return "".join(parts)


def _search_text(card: dict) -> str:
    """Kartın arama dizinini kurar (Arapça sözcük + Türkçe karşılıklar)."""
    meaning = card.get("meaning") or {}
    sentence = card.get("sentence") or {}
    fields = [
        card.get("word", ""),
        card.get("short", ""),
        card.get("badge", ""),
        meaning.get("tr", ""),
        sentence.get("tr", ""),
    ]
    return " ".join(str(f) for f in fields if f)


def render_card(card: dict) -> str:
    """Bir kartı ``<article class="card">`` olarak üretir.

    Kalıp kartında ``sarf`` yerine ``structure``, örneklerde
    ``render_pattern_examples`` kullanılır. ``article``; ``id``, ``data-num``,
    ``data-search`` ve ``--card`` rengi taşır. ``.card-head`` sırasıyla
    ``.card-sentence`` (1. Cümle) ve ``.card-head-row`` (2. Kart Başlığı +
    eylemler) içerir; ``.card-body`` 3. blokla başlar. Daraltma cümleyi ve
    gövdeyi gizler, başlık ile toggle görünür kalır.
    """
    numbers = section_numbers(card)
    num = str(card.get("num", ""))
    search = _escape(_search_text(card))
    color = _escape(_card_color(card))
    parts = [
        f'<article class="card" id="kelime-{_escape(num)}" '
        f'data-num="{_escape(num)}" data-search="{search}" '
        f'style="--card: {color}">',
        '<div class="card-head">',
        f'<div class="card-sentence">{_sentence_inner(card)}</div>',
        '<div class="card-head-row">',
        f'<div class="card-head-main">{_title_inner(card)}</div>',
        '<div class="card-actions">',
        '<button class="learn-btn" type="button" aria-pressed="false">Öğrendim</button>',
        '<button class="reveal-btn" type="button" aria-pressed="false">Cevabı Göster</button>',
        '<button class="card-toggle" type="button" aria-expanded="true" '
        'aria-label="Kartı daralt" title="Kartı daralt">−</button>',
        '</div>',
        '</div>',
        '</div>',
        '<div class="card-body">',
    ]
    if card.get("kind") == "pattern":
        parts.append(render_structure(card))
    else:
        parts.append(render_sarf(card))
    parts.append(render_meaning(card))
    parts.append(render_harf(card))
    note = (card.get("note") or "").strip()
    if note:
        parts.append(
            '<div class="block">'
            f'<span class="label">{numbers["note"]}. Kullanım Notu</span>'
            f'<p class="plain">{_escape(note)}</p>'
            '</div>'
        )
    if card.get("kind") == "pattern":
        parts.append(render_pattern_examples(card))
    else:
        parts.append(render_examples(card, numbers["examples"]))
    parts.append(render_senses(card, numbers["senses"]))
    parts.append(render_extras(card, numbers["extras"]))
    parts.append(render_info(card))
    parts.append(render_questions(card, numbers["questions"]))
    parts.append('</div>')
    parts.append('</article>')
    return "".join(parts)


def _convert_marks(ar: str, nums: list, start: int) -> tuple[str, int]:
    """Satırdaki ``<mark>`` etiketlerini ``#kelime-N`` bağlantısına çevirir.

    ``nums`` kart numaralarıdır (belge sırasıyla); ``start`` o ana kadar tüketilen
    işaret sayısıdır. Kaçışlanan metin ve ``<a class="text-mark">`` üretir; geriye
    yeni sayaç konumuyla birlikte döner.
    """
    out: list[str] = []
    pos = start
    last = 0
    for m in _MARK_TAG.finditer(ar):
        out.append(html.escape(ar[last:m.start()]))
        if m.group(0).startswith("</"):
            out.append('</a>')
        else:
            num = nums[pos] if pos < len(nums) else "?"
            out.append(f'<a class="text-mark" href="#kelime-{_escape(str(num))}">')
            pos += 1
        last = m.end()
    out.append(html.escape(ar[last:]))
    return "".join(out), pos


def render_text_table(lesson: dict) -> str:
    """Metin tablosu; satırlardaki ``<mark>``ları kart bağlantısına çevirir."""
    cards = lesson.get("cards") or []
    nums = [c.get("num") for c in cards]
    lines = lesson.get("lines") or []
    parts = ['<section class="text-table">', '<h2 class="text-table-title">Metin</h2>']
    idx = 0
    for line in lines:
        ar = str(line.get("ar", ""))
        tr = line.get("tr", "")
        converted, idx = _convert_marks(ar, nums, idx)
        parts.append('<div class="line">')
        parts.append(f'<p class="ar line-ar" lang="ar" dir="rtl">{converted}</p>')
        if tr:
            parts.append(f'<p class="line-tr">{_escape(tr)}</p>')
        parts.append('</div>')
    parts.append('</section>')
    return "".join(parts)


def _render_controls(card_count: int) -> str:
    """Kontrol çubuğu; Task 9 seçicileriyle birebir aynı ``id``'leri taşır."""
    return (
        '<div class="controls">'
        '<input id="searchInput" type="search" placeholder="Ara…">'
        '<select id="levelFilter">'
        '<option value="all">Tüm Seviyeler</option>'
        '<option value="A2">A2</option>'
        '<option value="B1">B1</option>'
        '<option value="B2">B2</option>'
        '</select>'
        '<span id="searchCount"></span>'
        '<button id="testModeBtn" type="button">Test Modu</button>'
        '<button id="trToggleBtn" type="button">Türkçeyi Gizle</button>'
        '<button id="collapseAll" type="button">Tümünü Aç/Kapat</button>'
        '<button id="printBtn" type="button">Yazdır</button>'
        '<div class="progress">'
        f'<span id="progressText">0 / {card_count}</span>'
        '<div class="progress-track"><div id="progressBar"></div></div>'
        '</div>'
        '</div>'
    )


def _render_index(cards: list) -> str:
    """Kart indeksi; her girdi ``#kelime-N`` çapasına bağlanır."""
    if not cards:
        return ""
    parts = ['<nav class="index">', '<span class="index-title">İndeks</span>']
    for c in cards:
        num = str(c.get("num", ""))
        word = _escape(c.get("word", ""))
        parts.append(f'<a class="index-link" href="#kelime-{_escape(num)}">{word}</a>')
    parts.append('</nav>')
    return "".join(parts)


def _json_for_page(lesson: dict) -> str:
    """Ders verisini ``#lesson-data`` için JSON'a çevirir; ``</`` kaçışlanır."""
    return json.dumps(lesson, ensure_ascii=False).replace("</", "<\\/")


def render_page(lesson: dict, css: str, js: str) -> str:
    """Tek dosyalık ders sayfasını üretir.

    ``<html lang="tr">``, Google Fonts (Amiri + Inter), ``<style>``/gömülü JS,
    hero, kontrol çubuğu, indeks, kartlar, metin tablosu ve ``#lesson-data`` JSON.
    ``<body>`` öğrenme anahtarı için ``data-lesson-id`` taşır.
    """
    meta = lesson.get("meta") or {}
    title = _escape(meta.get("title", ""))
    slug = _escape(meta.get("slug", ""))
    brand_ar = _escape(meta.get("brandAr", ""))
    brand_tr = _escape(meta.get("brandTr", ""))
    lesson_label = _escape(meta.get("lesson", ""))
    cards = lesson.get("cards") or []

    hero = ['<header class="top">']
    if brand_ar or lesson_label:
        kicker = " · ".join(p for p in (brand_ar, lesson_label) if p)
        hero.append(f'<p class="kicker">{kicker}</p>')
    hero.append(f'<h1>{title}</h1>')
    if brand_tr:
        hero.append(f'<p class="tagline">{brand_tr}</p>')
    hero.append('</header>')

    cards_html = "".join(render_card(c) for c in cards)
    data_json = _json_for_page(lesson)

    parts = [
        '<!DOCTYPE html>',
        '<html lang="tr">',
        '<head>',
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f'<title>{title}</title>',
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link href="https://fonts.googleapis.com/css2?family=Amiri:ital,wght@0,400;0,700;1,400&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">',
        '<style>',
        css,
        '</style>',
        '</head>',
        f'<body data-lesson-id="{slug}">',
        '<div class="page">',
        "".join(hero),
        _render_controls(len(cards)),
        _render_index(cards),
        '<main class="cards">',
        cards_html,
        '</main>',
        render_text_table(lesson),
        '</div>',
        '<script type="application/json" id="lesson-data">',
        data_json,
        '</script>',
        '<script>',
        js,
        '</script>',
        '</body>',
        '</html>',
    ]
    return "".join(parts)
