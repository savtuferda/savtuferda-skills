# SDD ledger — plan: C:\Users\<user>\OneDrive\Desktop\küçük-prenses-sali\docs\superpowers\plans\2026-11-12-arabic-lesson-panel.md

## Rulings

- **Ruling: Git yok.** `git` bu makinede PATH'te değil ve kurulu değil. Planın commit adımları atlanacak; her görev öncesi/sonrası dosya anlık görüntüsü alınacak, `review-N.diff` üretilecek ve test çıktısı rapora yazılacak. Maliyet: görev başına SHA yok; geri dönüş anlık görüntüden yapılır.
- **Ruling: Geliştirme kökü.** Skill doğrudan `C:\Users\<user>\.config\opencode\skills\arabic-lesson-panel` altında geliştirilecek; plan/spec/görsel örnek `docs/` altına kopyalandı. Ayrı worktree yok. Maliyet: değişiklikler doğrudan skill dizininde; anlık görüntüler yedek.
- **Ruling: Alt ajan modeli.** Kullanıcı talimatı: alt ajanlara **hiçbir zaman Pro** ateşlenmeyecek. Tüm implementer/reviewer/re-reviewer oturumları `deepseek/deepseek-flash` ile çalışacak. Maliyet: inceleme derinliği düşebilir; plan/testler telafi eder.
- **Ruling: Playwright.** Task 9'da Playwright yoksa `npm i -D playwright && npx playwright install chromium` denenecek; kurulamazsa QA "blocked" olarak raporlanacak, kod tamamlanacak. Maliyet: tarayıcı QA'sı ertelenebilir.
- **Ruling: Task 5/6/9 sırası.** Task 5'te `assets/panel.css` ve `panel.js` placeholder olarak açılır; Task 6 CSS'i, Task 9 JS'i doldurur; `examples/mini.html` Task 9'da yeniden build edilir. Plan metniyle uyumlu.
- **Ruling: Örnek ders.** `examples/mini.json` fiil kartı `رَاعَى / يُرَاعِي` kullanır (sözlük bloğu olan kart); Task 9 arama testi `رَاعَى` ile yapılır.

## Pre-flight scan

| Tasks | Shared artifact | Produces → Consumes | Finding / ruling |
|---|---|---|---|
| 1 → 2,3,4 | `tests/factories.py`, JSON schema | `verb_card`, `pattern_card`, `lesson`, `validate_lesson` | Clean. Factories include `kind`, `structure`, `harf.rows`, `meta.slug`; tests match. |
| 2 → 3,4,9 | `scripts/render.py` | `section_numbers`, `render_card`, data attributes | Clean. Task 2 deliberately omits senses/extras/info; Task 4 adds them. |
| 3 → 6,9 | `scripts/render.py`, CSS classes | `compare-col`, `edat-table`, `syn-ant-row`, `form-badges` | Clean. CSS Task 6 lists the same classes. |
| 4 → 5,9 | `render_page`, controls | `#lesson-data`, `data-lesson-id`, control IDs | Clean. Task 9 selectors match Task 4 IDs. |
| 5 → 7 | `scripts/build.py` | build/approval → check integration | Clean. Task 5 builds; Task 7 adds `check_lesson` call and tests it. |
| 6 → 8,9 | `assets/panel.css` | pastel theme, mobile, print | Clean. Task 8 uses CSS; Task 9 QA checks layout. |
| 7 → 5,8 | `check_lesson` | duplicate/anchor/todo → build gate, example check | Clean. Task 7 modifies build after Task 5. |
| 8 → 9 | `examples/mini.*` | 3 cards, `رَاعَى`, `approved: true` | Clean. Task 9 rebuilds and searches `رَاعَى`. |
| 9 → 4,6 | JS selectors | `#searchInput`, `.learn-btn`, `.test-mode` | Clean. IDs/classes match. |
| 10 → 11 | `SKILL.md`, references | commands, gates, handoff | Clean. Task 11 validates docs. |

## Task self-check

| Task | Tests vs implementation | Files vs later touches | Finding |
|---|---|---|---|
| 1 | Validation tests use error prefixes defined in Step 3 | `factories.py` later extended by Task 5 `temp_lesson` | Clean |
| 2 | `section_numbers` matrix matches tests | `render.py` later extended by 3/4 | Clean |
| 3 | Pattern tests match two-column DOM order | `render.py` later extended by 4/9 | Clean |
| 4 | Page/numbering tests match `render_page` | `render.py` later touched by 9 | Clean |
| 5 | Build tests use placeholders + approval | `build.py` later touched by 7 | Clean |
| 6 | CSS selector tests match renderer classes | CSS later touched only by 9? No, 9 touches JS | Clean |
| 7 | Check tests match build integration | `build.py` touched here | Clean |
| 8 | Example build/check commands match | Example rebuilt by 9 | Clean |
| 9 | QA selectors match renderer | `render.py` touched here for data attrs | Clean |
| 10 | Docs tests match required strings | No later code touch | Clean |
| 11 | RED/GREEN scenarios match spec | Final only | Clean |

## Progress

- Setup: skill root, plan/spec copied, 11 task briefs, constraints, snapshots tool. No git; snapshots used.
- Task 1: review **approved** (spec ✅, quality approved). ⚠️ real gap: `root` not validated for verbs. Ruling: spec §9 says root mandatory for verbs; add `root` error code + test (contract extension beyond brief, deliberate). Minor deferred: `load_lesson` tests; `__init__.py`; empty `senses` allowed for all kinds; empty `sarf.label`; `num` physical order.
- Task 1: fix round 1/5 dispatched (root validation).
- Task 1: complete (snapshots base-01..head-01-fix, review clean after 1 fix round; no git). Deferred minors listed above for final review.
- Task 2: review **needs fixes**. Important: (1) class-name conflict with Task 6/9; **Ruling:** approved visual example wins — keep renderer `.card/.block/.label/.sarf-form`, update Task 6/9 plan+briefs, no code rename. (2) meaning label vs test; fix label to `4 & 5. Anlam ve Eş/Zıt Anlamlılar` and test to check `.ant-item`/`Zıt Anlam:`. Minor deferred: empty questions block, standalone sarf guard, title wording, None defaults.
- Task 2: fix round 1/5 dispatched (meaning label/test only).
- Task 2: complete (snapshots base-02..head-02-fix, review clean after 1 fix round; no git). Deferred minors: empty questions block guard, standalone `render_sarf` on pattern, title label wording, None defaults; `.ant-item` class needs Task 6 CSS or rename to `.syn-ant-row`+`.ant-item`.
- Task 3: review **approved** with one Important finding: examples heading omits `(A2–B2)`. **Ruling:** design §10/§17.8 authoritative over the visual example; add `(A2–B2)`. Minors deferred: ant row class, edat role Arabic `.ar` wrapping, structure fragments `lang/dir`, empty structure guard, examples with missing form.
- Task 3: fix round 1/5 dispatched (heading only).
- Task 3: complete (snapshots base-03..head-03-fix, review clean after 1 fix round; no git). Deferred minors: ant row class, edat role Arabic `.ar`, structure fragments `lang/dir`, empty structure guard, examples with missing form. Task 4 must wire `render_edat_table` into pattern cards (plan updated).
- Task 4: review **needs fixes**. Important: non-pattern cards skip block 8 (examples), leaving a `7 → 9` numbering gap and dropping verb examples. **Ruling:** card layout requires examples for every kind; add flat `render_examples` and a verb-card test. Minor deferred: full numbering test (added in fix), mark order fragility, camelCase sense fields, hero kicker RTL.
- Task 4: fix round 1/5 dispatched (non-pattern examples).
- Task 4: complete (snapshots base-04..head-04-fix, review clean after 1 fix round; no git). Deferred minors: docs test-name drift, mark-order fragility, camelCase sense fields, hero kicker RTL.
- Task 5: review **approved** (spec ✅, quality approved). Deferred minors: asset read failures raw `OSError`; `main` catches only `LessonError`; CLI test doesn't assert printed path; `_MEANINGFUL_LIMIT=5` approval window.
- Task 5: complete (snapshots base-05..head-05, review clean; no git).
- Task 6: review **approved** with one Important in-scope: single-column `.compare` sits half-width in the left cell. Fix in Task 6. Cross-task gaps assigned to Task 9: renderer must emit `style="--card: {color}"`; add `.card-head` + `.card-body` wrapper so collapse hides only the body. Minors deferred: scroll-margin, color-mix fallback, dead `.hide-tr`, print/test-mode interaction, `.learned` border consistency.
- Task 6: fix round 1/5 dispatched (single-column compare).
- Task 6: complete (snapshots base-06..head-06-fix, review clean after 1 fix round; no git). Deferred minors: scroll-margin, color-mix fallback, dead `.hide-tr`, print/test-mode interaction, `.learned` border consistency. `--card` + collapse wrapper assigned to Task 9 (plan updated).
- Task 7: review **needs fixes**. Critical: cross-card duplicate exemption skips all example/sense/extra duplicates when two cards share a source sentence. Important: no positive cross-card duplicate test; messages use positional index instead of `card.num`. **Ruling:** only source sentences may repeat; examples/senses/extras must be unique across cards. Fix the factory/test, narrow the exemption, use `card.num`. Minors deferred: brittle markup regexes, fallback mark count, TODO URL false positives, stale output on failed rebuild, report line counts.
- Task 7: fix round 1/5 dispatched (cross-card duplicates).
- Task 7: complete (snapshots base-07..head-07-fix, review clean after 1 fix round; no git). Deferred minors: fixture tr/ar mismatch for variants, num-fallback lacks unit test, brittle markup regexes, fallback mark count, TODO URL false positives, stale output on failed rebuild.
- Task 8: review **approved** with two Important findings: (1) approval fallback lets `<stem>-research.md` override a canonical `research.md` that says `approved: false`; (2) noun card `عِنَايَة` dictionary block contains root-verb `عَنَى` senses under an `عِنَايَة` heading. **Ruling:** fix both — canonical `research.md` wins; named file only when canonical is absent; label the noun block/root explicitly and add a note. Minors deferred: pattern question wording, empty harf chips on card 1, inline Arabic lang, error text, forward-looking `alp:mini`.
- Task 8: fix round 1/5 dispatched (approval precedence + noun label).
- Task 8: complete (snapshots base-08..head-08-fix, review clean after 1 fix round; no git). Deferred minors: pattern question wording, empty harf chips on card 1, inline Arabic lang, stale `mini.md` precedence sentence, forward-looking `alp:mini` note.
- Task 9: review **needs fixes**. Important: (1) visual order is 2 Başlık before 1 Cümle; move sentence into `.card-head` before title and hide it on collapse. (2) title no longer hugs right edge because actions reserve space; make title full-width row, actions wrap. (3) Playwright resolved from a sibling skill; add `package.json` devDependency, log resolution path, gate sibling fallback behind env var. Minors deferred: dead `setText`, collapseAll label/visible-only, print/test-mode, scroll-margin, label baseline, duplicate title path, missing renderer unit tests, QA gaps, launch error formatting, TTS aria labels, index links.
- Task 9: fix round 1/5 dispatched (card order, title edge, Playwright declaration).
- Task 9: complete (snapshots base-09..head-09-fix, review clean after 1 fix round; no git). Deferred minors: dead `setText`, collapseAll label/visible-only, print/test-mode, scroll-margin, label baseline, duplicate title path, missing renderer unit tests, QA gaps, launch error formatting, TTS aria labels, index links, `render_sentence` wrapper doc drift, title check measures element box.
- Task 10: review **needs fixes**. Critical: `card-schema` documents `info` as an object, but implementation requires an array. Important: `structure.note` documented but not rendered; `harf.chips/note` claims inaccurate; Playwright package/fallback not documented. **Ruling:** render `structure.note` and `harf.note` under the table, correct docs, add Playwright docs. Fix selected minors: error-code attribution, `num` wording, color legend, 5-line approval scan, hadith example, checklist overstatement.
- Task 10: fix round 1/5 dispatched (schema/render docs).
- Task 10: complete (snapshots base-10..head-10-fix, review clean after 1 fix round; no git). Minor deferred: `.note` CSS class unstyled for newly rendered structure/harf notes.
- Task 9 follow-up: generic QA complete (snapshots head-09-fix..head-09-fix2; review clean; minor dead "rarest term" fallback).
- Task 11 GREEN: workflow passes (2-card lesson, gate refusal, build/check/QA). RED baseline recorded. REFACTOR findings: (a) non-`أَنْ` patterns still get hardcoded `Olumlu أَنْ` badges/columns; (b) SKILL.md command cwd ambiguous (skill root vs lesson dir); (c) `mini-research.md` says `رَاعَى` is card 2 but `mini.json` has it as card 1.
- Task 3 follow-up: fix non-`أَنْ` pattern labels (data-driven `label`/`tag`, no hardcoded Olumlu/أَنْ).
- **Next:** Task 11 RED/GREEN fresh-agent validation; then final whole-branch review.
- Task 11: complete (RED/GREEN/REFACTOR report at `validation/2026-11-12-arabic-lesson-panel-green.md`).
- Final whole-branch review: **With fixes**. Important: (1) validator accepts empty mandatory content; (2) `sarfNote` not rendered; (3) zero marks accepted; (4) empty `harf` object renders bare section; (5) mixed-form pattern examples dropped; (6) `<mark>` attributes XSS; (7) example hadith sources lack numbers. Minors 8–20 parked for delivery notes. **Ruling:** fix Important 1–7 + cheap `.note` CSS and `mini.md` precedence; park the rest.
- Final fix wave dispatched (one subagent, complete list).
- Final fix wave: **clean** (101 tests, build/check/QA pass; snapshot `head-final-fix`). All Important findings 1–7 addressed; no new Critical/Important breakage. Parked minors remain delivery notes.
- **Ready to deliver.** Workspace artifacts to be trimmed: keep `validation/`, remove `.sdd/snapshots`, `.sdd/reviews`, `qa/`, `node_modules/`.
- **PAUSED:** API provider returned `Insufficient Balance`; remaining Tasks 6–11 not started. Resume from Task 6 (CSS) when balance/provider is available.
