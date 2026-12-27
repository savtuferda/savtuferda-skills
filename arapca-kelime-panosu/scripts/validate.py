"""Ders verisi (JSON) doğrulama sözleşmesi.

İşaretli Arapça metinden üretilen kart verisinin şemaya uygunluğunu denetler.
Hatalar ``kod: mesaj`` biçiminde döner. Hata kodları sözleşmesi:

``meta``, ``lines``, ``mark_count``, ``kind``, ``card_num``, ``card_line``,
``word``, ``harakat``, ``root``, ``sarf``, ``sentence``, ``structure``,
``meaning``, ``examples``, ``senses``, ``questions``, ``extras``, ``info``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

__all__ = [
    "LessonError",
    "load_lesson",
    "validate_lesson",
    "has_harakat",
]

KINDS = {"verb", "noun", "adjective", "pattern"}
EXAMPLE_LEVELS = {"A2", "B1", "B2"}
QUESTION_LEVELS = {"A2", "B1"}
FORMS = {"positive", "negative"}
EXTRA_TAGS = {"mecaz", "basın", "deyim", "atasözü", "ayet", "hadis"}
META_FIELDS = ("title", "slug", "brandAr", "brandTr", "lesson", "updated")
SLUG_RE = re.compile(r"[a-z0-9-]+\Z")


class LessonError(Exception):
    """Bir ders verisi doğrulanamadığında fırlatılır; ``errors`` alanı taşır."""

    def __init__(self, errors):
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))


def has_harakat(text: str) -> bool:
    """Metinde en az bir Arapça hareke (ünlü/şedde/sükûn işareti) var mı?"""
    return any("\u064B" <= ch <= "\u0652" or ch == "\u0670" for ch in text)


def load_lesson(path: Path) -> dict:
    """JSON ders dosyasını okuyup ``dict`` olarak döndürür."""
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise LessonError([f"meta: ders dosyası okunamadı: {exc}"]) from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise LessonError([f"meta: geçersiz JSON: {exc}"]) from exc
    if not isinstance(data, dict):
        raise LessonError(["meta: ders verisi bir nesne olmalı"])
    return data


def _mark_count(lines) -> int:
    total = 0
    for line in lines:
        if isinstance(line, dict):
            total += str(line.get("ar", "")).count("<mark")
    return total


def _check_structure_side(errors: list, pos: int, side, name: str) -> None:
    if not isinstance(side, dict):
        errors.append(f"structure: kart {pos} structure.{name} geçersiz")
        return
    formula = side.get("formula")
    if not isinstance(formula, list) or not formula:
        errors.append(
            f"structure: kart {pos} structure.{name}.formula boş olmayan liste olmalı"
        )
    for field in ("example", "tr"):
        if not str(side.get(field, "")).strip():
            errors.append(f"structure: kart {pos} structure.{name}.{field} zorunlu")


def validate_lesson(data: dict) -> list[str]:
    """Ders verisini denetler; hata yoksa boş liste döndürür."""
    errors: list[str] = []

    # --- meta ---
    meta = data.get("meta")
    if not isinstance(meta, dict):
        errors.append("meta: meta nesnesi eksik veya geçersiz")
    else:
        for field in META_FIELDS:
            value = meta.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"meta: zorunlu alan eksik: {field}")
        slug = meta.get("slug", "")
        if isinstance(slug, str) and slug and not SLUG_RE.match(slug):
            errors.append(f"meta: slug yalnızca [a-z0-9-] içerebilir: {slug!r}")

    # --- lines ---
    lines = data.get("lines")
    line_ns = set()
    if not isinstance(lines, list) or not lines:
        errors.append("lines: en az bir satır gerekli")
        lines = []
    else:
        for i, line in enumerate(lines):
            if not isinstance(line, dict):
                errors.append(f"lines: satır {i + 1} geçersiz")
                continue
            for field in ("n", "ar", "tr"):
                if field not in line:
                    errors.append(f"lines: satır {i + 1} alan eksik: {field}")
            if "n" in line:
                line_ns.add(line["n"])

    # --- cards ---
    cards = data.get("cards")
    if not isinstance(cards, list):
        errors.append("kind: cards alanı geçersiz")
        cards = []

    mark_total = _mark_count(lines)
    if mark_total == 0 or not cards:
        errors.append(
            "mark_count: en az bir <mark> hedefi ve en az bir kart gerekli "
            f"(işaret: {mark_total}, kart: {len(cards)})"
        )
    elif mark_total != len(cards):
        errors.append(
            f"mark_count: <mark> sayısı ({mark_total}) kart sayısıyla ({len(cards)}) eşleşmiyor"
        )

    nums = []
    for idx, card in enumerate(cards):
        pos = idx + 1
        if not isinstance(card, dict):
            errors.append(f"kind: kart {pos} geçersiz")
            continue

        kind = card.get("kind")
        if kind not in KINDS:
            errors.append(f"kind: kart {pos} geçersiz kind: {kind!r}")

        num = card.get("num")
        if not isinstance(num, int) or isinstance(num, bool):
            errors.append(f"card_num: kart {pos} num eksik veya geçersiz")
        else:
            nums.append(num)

        line = card.get("line")
        if line not in line_ns:
            errors.append(f"card_line: kart {pos} var olmayan satırı gösteriyor: {line!r}")

        allow_unvocalized = card.get("allowUnvocalized") is True

        word = card.get("word")
        if not isinstance(word, str) or not word.strip():
            errors.append(f"word: kart {pos} word boş")
        elif not has_harakat(word) and not allow_unvocalized:
            errors.append(f"harakat: kart {pos} word harekesiz: {word!r}")

        sentence = card.get("sentence")
        if not isinstance(sentence, dict):
            errors.append(f"sentence: kart {pos} sentence eksik")
        else:
            for field in ("ar", "tr"):
                if not str(sentence.get(field, "")).strip():
                    errors.append(f"sentence: kart {pos} sentence.{field} boş")

        # Kök, fiil kartında zorunludur; kalıpta aranmaz, isim/sıfatta opsiyoneldir.
        if kind == "verb":
            root = card.get("root")
            if not isinstance(root, str) or not root.strip():
                errors.append(f"root: kart {pos} fiil kartında root zorunlu")

        if kind == "pattern":
            structure = card.get("structure")
            if not isinstance(structure, dict):
                errors.append(f"structure: kart {pos} structure eksik")
            else:
                positive = structure.get("positive")
                if positive is None:
                    errors.append(f"structure: kart {pos} structure.positive eksik")
                else:
                    _check_structure_side(errors, pos, positive, "positive")
                negative = structure.get("negative")
                if negative is not None:
                    _check_structure_side(errors, pos, negative, "negative")
        else:
            sarf = card.get("sarf")
            if not isinstance(sarf, list) or len(sarf) != 3:
                errors.append(f"sarf: kart {pos} sarf tam 3 öğe olmalı")
            else:
                for item in sarf:
                    if (
                        not isinstance(item, dict)
                        or "label" not in item
                        or "value" not in item
                    ):
                        errors.append(f"sarf: kart {pos} öğede label/value eksik")
                        break
                    value = item.get("value")
                    if not isinstance(value, str) or not value.strip():
                        errors.append(f"sarf: kart {pos} value boş")
                    elif not has_harakat(value) and not allow_unvocalized:
                        errors.append(
                            f"harakat: kart {pos} sarf değeri harekesiz: {value!r}"
                        )

        # İsim ve sıfatlarda sarf notu (masdar/ism-i fâil ve veznini söyler) zorunlu.
        if kind in ("noun", "adjective"):
            if not str(card.get("sarfNote", "")).strip():
                errors.append(f"sarf: kart {pos} {kind} kartında sarfNote zorunlu")

        meaning = card.get("meaning")
        if not isinstance(meaning, dict):
            errors.append(f"meaning: kart {pos} meaning eksik")
        else:
            if not str(meaning.get("ar", "")).strip():
                errors.append(f"meaning: kart {pos} meaning.ar boş")
            if not str(meaning.get("tr", "")).strip():
                errors.append(f"meaning: kart {pos} meaning.tr boş")
            if "syn" in meaning and not str(meaning.get("syn", "")).strip():
                errors.append(f"meaning: kart {pos} meaning.syn boş")

        # Kalıp kartında harf varsa rows zorunludur (fiil kartında opsiyonel).
        harf = card.get("harf")
        if kind == "pattern" and harf is not None:
            if not isinstance(harf, dict):
                errors.append(f"structure: kart {pos} harf geçersiz")
            else:
                rows = harf.get("rows")
                if not isinstance(rows, list) or not rows:
                    errors.append(f"structure: kart {pos} kalıp harf.rows zorunlu")
                else:
                    for row in rows:
                        if not isinstance(row, dict) or any(
                            k not in row for k in ("edat", "role", "example")
                        ):
                            errors.append(
                                f"structure: kart {pos} harf satırında edat/role/example eksik"
                            )
                            break

        examples = card.get("examples")
        if not isinstance(examples, list):
            errors.append(f"examples: kart {pos} examples eksik")
        else:
            if not (2 <= len(examples) <= 4):
                errors.append(
                    f"examples: kart {pos} examples 2-4 arası olmalı ({len(examples)})"
                )
            for ex in examples:
                if not isinstance(ex, dict):
                    errors.append(f"examples: kart {pos} örnek geçersiz")
                    continue
                if ex.get("level") not in EXAMPLE_LEVELS:
                    errors.append(f"examples: kart {pos} geçersiz level: {ex.get('level')!r}")
                if "form" in ex and ex.get("form") not in FORMS:
                    errors.append(f"examples: kart {pos} geçersiz form: {ex.get('form')!r}")
                for field in ("ar", "tr"):
                    if not str(ex.get(field, "")).strip():
                        errors.append(f"examples: kart {pos} örnek.{field} boş")

        if "senses" in card:
            senses = card.get("senses")
            if not isinstance(senses, list):
                errors.append(f"senses: kart {pos} senses geçersiz")
            elif senses:
                limit = 7 if kind == "verb" else 6
                if not (2 <= len(senses) <= limit):
                    errors.append(f"senses: kart {pos} senses sayısı geçersiz ({len(senses)})")
                for item in senses:
                    if not isinstance(item, dict):
                        errors.append(f"senses: kart {pos} öğe geçersiz")
                        continue
                    for field in ("ar", "tr", "exampleAr", "exampleTr"):
                        if not str(item.get(field, "")).strip():
                            errors.append(f"senses: kart {pos} {field} boş")

        questions = card.get("questions")
        if not isinstance(questions, list):
            errors.append(f"questions: kart {pos} questions eksik")
        else:
            if not (1 <= len(questions) <= 2):
                errors.append(
                    f"questions: kart {pos} questions 1-2 arası olmalı ({len(questions)})"
                )
            for q in questions:
                if not isinstance(q, dict) or q.get("level") not in QUESTION_LEVELS:
                    level = q.get("level") if isinstance(q, dict) else None
                    errors.append(f"questions: kart {pos} geçersiz soru level: {level!r}")
                if isinstance(q, dict) and not str(q.get("ar", "")).strip():
                    errors.append(f"questions: kart {pos} soru.ar boş")

        if "extras" in card:
            extras = card.get("extras")
            if not isinstance(extras, list):
                errors.append(f"extras: kart {pos} extras geçersiz")
            else:
                if len(extras) > 3:
                    errors.append(
                        f"extras: kart {pos} en çok 3 ek kullanım olabilir ({len(extras)})"
                    )
                for ex in extras:
                    if not isinstance(ex, dict):
                        errors.append(f"extras: kart {pos} öğe geçersiz")
                        continue
                    tag = ex.get("tag")
                    if tag not in EXTRA_TAGS:
                        errors.append(f"extras: kart {pos} geçersiz tag: {tag!r}")
                    if tag in ("ayet", "hadis") and not str(ex.get("src", "")).strip():
                        errors.append(f"extras: kart {pos} {tag} için src zorunlu")
                    for field in ("ar", "tr"):
                        if not str(ex.get(field, "")).strip():
                            errors.append(f"extras: kart {pos} {field} boş")

        if "info" in card:
            info = card.get("info")
            if not isinstance(info, list):
                errors.append(f"info: kart {pos} info geçersiz")
            else:
                for it in info:
                    if not isinstance(it, dict) or not str(it.get("tr", "")).strip():
                        errors.append(f"info: kart {pos} info.tr boş")

    # --- card.num: 1..N sıralı ve benzersiz ---
    if cards and len(nums) == len(cards):
        if sorted(nums) != list(range(1, len(nums) + 1)):
            errors.append(f"card_num: numaralar 1..{len(nums)} sıralı ve benzersiz olmalı")

    return errors
