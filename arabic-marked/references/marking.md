# Correcting and marking the text (human in the loop)

The teacher decides what is taught **and** what the text says. The agent must not infer the selection from asterisks, a screenshot, or a highlight that has lost its boundaries, and must not silently overrule the teacher on a doubtful word.

## Tool — two stages, one file

`assets/marking-tool.html` is the reference marking tool for this pipeline, with a correction stage. It is a single HTML file, but for long sessions you **must** serve it from the autosave server below; opening it as `file://` is only a fallback for a quick look.

### Durable autosave (mandatory for real sessions)

Browser storage alone is not safe: a reset or a suspended in-app tab can erase the whole session. The tool autosaves to disk through `scripts/marking_server.py`.

```bash
python3 $SKILL_DIR/scripts/marking_server.py \
  --root lessons/<slug> \
  --lesson <slug> \
  --port 8766
```

Open in Chrome/Edge:

```text
http://127.0.0.1:8766/marking-tool.html?lesson=<slug>
```

The save strip must say `Sunucuya kaydedildi`. The live state is in
`lessons/<slug>/source/oturum-yedegi.json`, with rotating snapshots in
`oturum-yedekleri/`. If the browser or the app resets, reopen the same URL and the
tool restores the state automatically. Read `references/autosave.md` for the
full procedure, recovery, and agent rules.

**Never test on the teacher's tab.** `setMarks`, `setSession`, and
`localStorage.clear` are destructive; use a separate port and lesson slug.

The steps below assume the server is running.

1. Copy the tool to `lessons/<slug>/marking-tool.html`, start the server, and open the `127.0.0.1` URL. It starts on **1 · Metni düzelt**.
2. Update the page title, the hero kicker/title/lead and the footer to the current text; only the mechanics are reusable.
3. In the `<script>` block near the bottom, replace the `POEM` array with the lines of `text-vocalized.txt`:

```js
const POEM = [
  "في القدس، أَعني داخلَ السُّور القديمِ،",
  "أَسيرُ من زَمَنٍ إلى زَمَنٍ بلا ذكرى تُصوِّبُني.",
  // ...
];
```

4. Reload. The teacher fixes ASR errors, doubtful vowels, and wrong words directly in the text. **The number of lines must not change**; one line is one sentence or poem line. If a line must be split or merged, stop: fix the line breaks in `text-vocalized.txt` with the teacher and regenerate the `POEM` array **before** marking. Offsets are per line, so a line-count change invalidates the whole marking layer.
5. **Metni uygula ve işaretlemeye geç** applies the corrections, switches to **2 · İşaretle**, and drops any mark that was on a changed line. Re-mark those lines. Marks are never shifted silently.
6. **Düzeltmeleri indir** writes `duzeltmeler.json` (the correction pass, including `reviewed: true` and the full corrected text). Do this even when there are no corrections: it is the teacher's confirmation that the text was checked. With the autosave server, `GET /api/export/all` does the same without a download.
7. In the marking stage the teacher selects a word or phrase with the mouse; the tool colours it and stores start/end offsets. Plain selection in this mode **creates a mark**.
8. To copy a word or sentence without creating a mark, switch on **Kopyalama modu** (toolbar) and then select; the selection stays alive for `Ctrl+C` or **Seçimi kopyala**. If a plain selection has already become a mark, `Ctrl+C` still copies the last selected text and **Seçimi kopyala** copies it from the button. The same is true while the note editor is open: selecting text in the poem does not create a new mark, so the teacher can copy a word and paste it into the note.
9. Click a coloured span to add a note (e.g. “şart cümlesi”, “iki fiilin ortak kökü”, “bu geçiş esas alınacak”).
10. **Kaydet** writes `marked.txt`; **Kopyala** copies the same text. With the server, `GET /api/export/all` refreshes both files from the live session.

### Copy and paste

The edit textarea supports the browser's native `Ctrl+C/X/V/A/Z`. The tool also has explicit buttons for environments that swallow shortcuts:

- **Seçimi kopyala** — copies the current selection in either mode (in edit mode it copies the textarea selection). In mark mode, if the selection has already been turned into a mark, it copies the last selected text.
- **Kopyalama modu** — while it is on, mouse selection in the poem does **not** create a mark; use it to copy any word or sentence with `Ctrl+C` or **Seçimi kopyala**.
- In mark mode, a plain selection creates a mark; pressing `Ctrl+C` immediately after still copies that last selection. For copy *without* a mark, use **Kopyalama modu**.
- **Metni kopyala** (edit view) — copies the selection, or the whole text if nothing is selected.
- **Metni kopyala** (save strip) — copies the whole corrected text in either mode, without creating a mark.
- **Panodan yapıştır** — reads the clipboard through the Clipboard API. In the edit view, if the browser refuses, a dialog opens; paste into it and press **Ekle**, or use **Panodan oku**. In the note editor, **Panodan yapıştır** appends the clipboard text to the note; native `Ctrl+V` works too.
- In the dialog, `Ctrl+Enter` inserts, `Esc` closes.

Pasting into the edit view must preserve the line count. If it changes, the status line warns and disables **Metni uygula**. Pasting into a note does not touch the text or the marks. If the in-app browser blocks shortcuts, use Chrome/Edge (recommended for the whole session) or the buttons above.

If the teacher corrects a line *after* marking it, the tool clears that line's marks and says so. That is intended: a correction changes the offsets.

If you adapt the tool, keep the `window.__poemTool` API (`getMarks`, `setMarks`, `markRange`, `buildOutput`, `getCorrections`, `getText`, `applyCorrections`); it makes automated checks possible.

## Correction output

`duzeltmeler.json` is the evidence that the transcript was reviewed:

```json
{
  "reviewed": true,
  "reviewed_at": "2026-11-06T10:00:00+03:00",
  "line_count": 26,
  "count": 1,
  "corrections": [
    {"line": 1, "before": "...داخلَ...", "after": "...داخِلَ..."}
  ],
  "text": ["...", "..."]
}
```

Turn it into a plain corrected text for the record:

```bash
python3 $SKILL_DIR/scripts/apply_corrections.py \
  lessons/<slug>/source/duzeltmeler.json \
  lessons/<slug>/source/text-corrected.txt \
  --original lessons/<slug>/source/text-vocalized.txt
```

The script refuses a file with `reviewed: false`, checks `count`/`line_count`, replays the corrections on the original, and fails if the result does not match `text`. A stale or hand-edited corrections file cannot pass.

`text-corrected.txt` is the text used for marking and for the handoff to the card skill. `text-vocalized.txt` stays untouched as the pre-correction record.

## Output format

The saved text is the teacher's corrected text with the selections in double brackets:

```
في القدس، [[أَعني]] داخلَ السُّور القديمِ،
أَسيرُ من زَمَنٍ إلى زَمَنٍ بلا ذكرى [[تُصوِّبُني]].
(([[إنْ لم تُؤْمنوا لن تَأْمَنُوا]]))
```

A note is appended in parentheses:

```
[[يصعدون إلى]] (not: fiil + harf-i cer)
```

Rules:

- The span is exactly what the teacher selected. Do not add or remove a prefix (`و`, `ب`, `ل`) unless the teacher selected it.
- For a phrase, mark the whole phrase. If the teacher wants two separate items, mark them separately.
- For a repeated word, add the line number or occurrence to the note, e.g. `(not: 10. cümle; ikinci geçiş 14)`.
- Do not use asterisks. `يصعدون* إلى*` is ambiguous; `[[يصعدون إلى]]` is not.

## Manifest and review

Run:

```bash
python3 $SKILL_DIR/scripts/check_marks.py \
  lessons/<slug>/source/marked.txt \
  lessons/<slug>/source/manifest.json \
  lessons/<slug>/source/duzeltmeler.json
```

The third argument is mandatory for a new lesson. The checker:

- parses `[[...]]` and `(not: ...)`,
- checks that `marked.txt` matches `duzeltmeler.json`'s `text` **line by line** (catches marking done before the corrections were applied),
- verifies that each span occurs exactly once in its line,
- rejects overlapping or empty spans,
- warns when a span occurs more than once, with the occurrence index to confirm,
- writes `manifest.json` as an **object**:

```json
{
  "approved": false,
  "approved_by": "",
  "approved_at": "",
  "source": "marked.txt",
  "corrections": {
    "reviewed": true,
    "status": "match",
    "count": 1,
    "line_count": 26,
    "items": [{"line": 1, "before": "...", "after": "..."}]
  },
  "errors": [],
  "warnings": [],
  "items": [
    {"id": 1, "line": 1, "start": 12, "end": 17, "exact": "أَعني", "note": "", "occurrence": 1, "occurrence_index": 1}
  ]
}
```

- prints a review table and `manifest.md`.

A new manifest is always `approved: false`. That is deliberate. Do not write lesson content or HTML while it is false. The `corrections` block and `errors` are part of the approval: the gate refuses a manifest whose corrections were not reviewed, whose `status` is not `match`, or that carries checker errors.

If the session ran on the autosave server, `GET /api/export/all` writes
`marked.txt`, `duzeltmeler.json`, and `text-corrected.txt` into `source/`; use
them instead of asking the teacher for downloads. Refuse to continue while
`draft_pending` is true (stage 1 edits not applied).

Then show the teacher:

| # | Line | Exact span | Note | Suggested type |
|---|---|---|---|---|

**Stop until the teacher approves the table.** Boundary changes are common: `إلى` → `يصعدون إلى`, `جندية` → `فجأة جندية`. Re-run the checker after every change.

Only the approved rows leave this pipeline. Do not add a "useful" word that the teacher did not select; do not drop a selected item because it is difficult.

## Approval gate

After the teacher approves the table, edit the manifest:

```json
"approved": true,
"approved_by": "Teacher's name",
"approved_at": "2026-11-05T15:00:00+03:00"
```

Then run:

```bash
python3 $SKILL_DIR/scripts/check_gate.py lessons/<slug>/source/manifest.json
```

It must print `GATE OK`. If it prints `GATE BLOCKED`, stop and return to the teacher. A changed boundary resets the approval: rerun `check_marks.py`, ask again, and rerun the gate.

## After approval

Save the approved manifest next to the source. The mark order is the order of the text, not the order in which the teacher clicked. If the teacher wants a different teaching order, record that explicitly and use it; otherwise keep the text order.
