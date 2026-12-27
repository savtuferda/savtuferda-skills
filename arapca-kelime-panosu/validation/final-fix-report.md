# Final whole-branch review — fix report

Date: 2026-11-12
Scope: Important findings 1–7 plus cheap minors 8–9 from the final
whole-branch review of `arabic-lesson-panel`. No git, no subagents.

## Result

All requested fixes are implemented. Full Python suite passes, example rebuilds,
`check.py` prints `OK`, and Playwright QA prints `OK`. No requested behavior was
left unimplemented.

## Finding 1 — Validator accepted empty mandatory content

**Changed `scripts/validate.py`**

- Added `sentence:` error code; a card must have a `sentence` object with
  non-empty `ar` and `tr` (module docstring code list updated).
- `examples[].ar` and `examples[].tr` must be non-empty.
- When `senses` is present, every item must have non-empty `ar`, `tr`,
  `exampleAr`, and `exampleTr`.
- `questions[].ar` must be non-empty.
- `extras[].ar` and `extras[].tr` must be non-empty.
- `meaning.syn` must be non-empty **when the key is present**; a missing key is
  still allowed, and an empty `meaning.ant` remains allowed.
- `sarfNote` is mandatory for `kind` `noun` and `adjective` (error code `sarf:`).

**Tests added in `tests/test_validate.py`**

- `test_empty_sentence_fields_error`
- `test_empty_example_fields_error`
- `test_empty_sense_fields_error`
- `test_empty_question_ar_errors`
- `test_empty_extra_fields_error`
- `test_empty_syn_errors_but_empty_ant_is_allowed`
- `test_noun_and_adjective_require_sarf_note` (negative + positive control)

Existing valid verb and pattern fixtures still pass unchanged.

**Docs kept truthful (`references/card-schema.md`)**

- Noted required non-empty fields for `sentence`, `examples`, `senses`,
  `questions`, `extras`, conditional `meaning.syn`, and noun/adjective
  `sarfNote`.
- Error-code table extended; minimal skeleton no longer shows `"syn": ""`.
- Removed nothing from existing `form`/source rules.

## Finding 2 — `sarfNote` was documented but never rendered

**Changed `scripts/render.py`**

- `render_sarf` now appends an escaped `<p class="note sarf-note">` after the
  three `sarf-form` entries when `sarfNote` has text.
- Docstring updated.

**Tests added in `tests/test_render.py`**

- `test_sarf_note_is_rendered_after_forms` — note exists, appears after the
  sarf forms, and contains the expected text.
- `test_sarf_note_is_escaped` — `<b>not</b>` becomes escaped text.

## Finding 3 — Zero marks / zero cards passed the input gate

**Changed `scripts/validate.py`**

- `validate_lesson` now emits a `mark_count:` error when `mark_total == 0` or
  `cards` is empty, even when both counts are zero.
- Existing nonzero mismatch path is preserved.

**Test added in `tests/test_validate.py`**

- `test_zero_marks_or_zero_cards_error` covers one card with zero marks and a
  lesson with zero cards.

## Finding 4 — Empty `harf` object rendered a bare section and shifted numbering

**Changed `scripts/render.py`**

- Added `_harf_present(card)`: `harf` is present only when `rows` is non-empty,
  `chips` is non-empty, or `note` has non-whitespace text.
- `section_numbers` uses the predicate for `harf`.
- `render_harf` uses the same predicate instead of only checking the number.
- `section_numbers` docstring updated.

**Test added in `tests/test_render.py`**

- `test_empty_harf_object_skips_section_and_shifts_numbers` with
  `harf={"chips": [], "note": ""}` asserts no `Harf-i Cer`, no `harf` number,
  and `questions` shifts to `10` for a full verb card.

## Finding 5 — Mixed-form pattern examples were silently dropped

**Changed `scripts/render.py`**

- `render_pattern_examples` renders two columns only when every example has a
  valid `form` (`positive`/`negative`).
- If any example lacks `form` (or has an unexpected form), all examples render
  as one flat list, so no example is lost.
- Docstring updated.

**Test added in `tests/test_render_pattern.py`**

- `test_mixed_form_examples_render_flat_without_loss` uses 3 examples, one
  without `form`, and asserts all 3 Arabic texts appear and no `compare-col`
  wrapper is emitted.

## Finding 6 — `<mark>` attributes passed through (XSS)

**Changed `scripts/render.py`**

- `_escape_keeping_marks` now re-emits only bare `<mark>` and `</mark>`.
  Attributes such as `onclick="alert(1)"` are stripped before escaping the text
  between marks.
- Docstring updated.

**Test added in `tests/test_render_page.py`**

- `test_mark_attributes_are_stripped` asserts `onclick` is absent and a clean
  `<mark>رُبِّيَتِ</mark>` remains.

## Finding 7 — Example hadith sources lacked book + number

**Changed `examples/mini.json`**

- Removed the `hadis` extra from card 1 (`Buhârî - Müslim`) and card 3
  (`Tirmizî`). No book/number was invented.
- Card 1 extras remain `basın` + `ayet`; card 3 extras remain `basın`.
- Because both cards still have an extras block, section numbering does **not**
  change.

**Changed `examples/mini-research.md`**

- Removed the two hadith bullets.
- Recorded explicitly that the hadith was excluded because book + number could
  not be verified, and that no number was invented.
- Kept the ayah reference (`Hadîd 57:27`) and basın notes.

**Changed `examples/mini.md`**

- Card 1 extras label is now `Basın · Ayet`.
- Card 3 extras label is now `Basın`.
- Added a note that the unverifiable hadith was excluded.
- Updated the research/approval summary.

## Minor 8 — `.note` styling

**Changed `assets/panel.css`**

- Added `.note` rule: `13.5px`, muted `#64748b`, small `8px 0 0` margin,
  `1.6` line-height.
- Applies to `structure.note`, `harf.note`, and `sarfNote`.

**Test added in `tests/test_css.py`**

- `test_note_class_is_muted_and_small`.

## Minor 9 — Approval-precedence sentence in `examples/mini.md`

**Changed `examples/mini.md`**

- Now states that canonical `examples/research.md` is checked first and wins
  when present; `examples/mini-research.md` is only the fallback when the
  canonical file is absent.
- Approval behavior itself was not changed.

## Verification

### Unit tests

```
python -m unittest discover -s tests -v
```

Result: `Ran 101 tests ... OK`, exit code 0. Includes all 14 new tests above
(8 validator tests covering the empty-content families, zero marks/cards,
`sarfNote`, and empty `syn`/allowed `ant`; 3 render tests for `sarfNote` and
empty `harf`; mixed-form examples; mark-attribute stripping; `.note` CSS).

### Example build

```
python scripts/build.py examples/mini.json examples/mini.html
```

Output: `examples\mini.html`, exit 0.

### Static check

```
python scripts/check.py examples/mini.json examples/mini.html
```

Output: `OK`, exit 0.

### Browser QA

```
node scripts/qa.js examples/mini.html qa
```

Output:

```
Playwright: .../node_modules/playwright/index.js (skill)
OK: no errors, no overflow. Screenshots in qa
```

Exit 0.

## Residual concerns

- `sentence:` is a new validator error code beyond the original documented code
  list. It is now documented in `scripts/validate.py` and
  `references/card-schema.md`. `docs/design.md` still only summarizes the
  schema and does not enumerate every non-empty rule.
- `sarfNote` now also renders for verb cards when present. This is intentional
  (the field was always documented for non-pattern cards) and is skipped when
  empty.
- Removing the hadith extras was the only way to satisfy the "do not invent
  numbers" rule without fabricating a source. Card 3 consequently has a single
  extra (basın), which is allowed by the schema.
- No git was used, per the existing SDD ruling.
