---
name: arabic-marked
description: Use when transcribing an Arabic video/audio with Whisper, normalizing the text, and running the teacher's correction and marking pass with the autosave marking tool. Stops at the approved marking manifest. Word-teaching cards, dictionary research, and instructor/student pages belong to a separate skill. Trigger phrases: "transcribe this video", "prepare the text for correction and marking", "start the marking tool", "düzeltme ve işaretleme oturumu".
---

# Arabic lesson pipeline — transcript, correction, marking

## Scope

This skill covers only these stages:

1. source check,
2. Whisper transcription,
3. text normalization,
4. teacher correction,
5. teacher marking,
6. manifest approval.

It produces **no** word cards, dictionary research, instructor HTML, or
student HTML. Those belong to a separate word-teaching skill. Do not write or
read card/research files in this workflow.

`$SKILL_DIR` is the folder containing this `SKILL.md`.

---

## Hard gate — read this before anything else

This pipeline has **two human checkpoints**. You may not skip them, merge them,
or do them yourself:

1. **After transcription and normalization, STOP.** Start the autosave server
   and open the marking tool from `http://127.0.0.1:<port>/marking-tool.html`
   in Chrome/Edge (never the in-app browser for real work). The teacher
   **first corrects the transcript in stage 1**, then marks the target items in
   stage 2. You do **not** choose the words and you do **not** silently fix
   doubtful words. Deliver the transcript, the normalized text, the Turkish
   translation, the server URL, the backup path, and a request to correct and
   mark. End your turn.
2. **After the manifest, STOP.** The teacher approves the exact spans and the
   correction summary. `manifest.json` must contain `approved: true`,
   `approved_by`, `approved_at`, and a reviewed correction block with
   `status: "match"`. Run `scripts/check_gate.py`. It must print `GATE OK`.
   End your turn with the review table.

If the request has no marks and no approved manifest, the only correct action
after transcription is to deliver the transcript and ask for marks.
**Proposing a candidate list is not approval.** You may propose candidates only
if the teacher explicitly asks; the list stays unapproved until the teacher
confirms every boundary.

If you catch yourself writing lesson content or card material before the gate:
stop, delete the draft, and return to the checkpoint.

---

## Non-negotiable principles

- **The teacher's text is the source of truth.** Do not silently correct the
  text. If something looks like an ASR error, a typo, or a questionable vowel,
  report it and let the teacher fix it in the correction stage.
- **The marks are a contract.** Only the items in the approved marking manifest
  leave this pipeline. Do not add a word because it looks interesting, and do
  not drop one because it is hard.
- **Separate stages, separate files.** `transcript.txt`, `text-vocalized.txt`,
  `duzeltmeler.json`, and `text-corrected.txt` are different artefacts. Never
  overwrite the raw transcript or the pre-correction text.
- **Long human sessions must live on disk, not in browser storage.** Start
  `scripts/marking_server.py` and open the `http://127.0.0.1` URL before the
  teacher starts. The tool autosaves every change and restores from
  `source/oturum-yedegi.json`.
- **Never run destructive tests on the teacher's tab.** `setMarks([])`,
  `localStorage.clear()`, `setSession(...)`, and similar calls belong on a
  separate port and a separate lesson slug.
- **Native clipboard stays native.** Do not intercept `Ctrl+C/X/V/A/Z` inside
  textareas, inputs, or the note editor. The tool adds explicit copy/paste
  buttons only as a fallback.

---

## Inputs

Ask for, or infer from the working directory:

| Input | Required | Notes |
|---|---|---|
| Video URL or local audio/video | yes (unless the teacher supplies a text) | The source may be a poem recitation, a lecture, a cartoon, or a song. |
| Normalized Arabic text | optional | If the teacher has one, use it and reconcile it with the transcript. |
| Target items | no | The teacher marks them with the tool. The agent never chooses them. |
| Transcript corrections | yes | The teacher reviews the text in the tool's correction stage and exports `duzeltmeler.json`, even when there is nothing to fix. |
| Output directory | optional | Default `lessons/<slug>/` in the working directory. |
| Port | optional | Default `8766`. |

Ask at most one round of essential questions: whether the teacher already has a
normalized text, and where the lesson folder should live. Otherwise use
sensible defaults and list them in the final report.

---

## Tools and prerequisites

Required:

- Python 3.10+ and a virtual environment.
- `ffmpeg` and `ffprobe` on `PATH`.
- `yt-dlp` for video/audio download.
- `faster-whisper` for transcription.
- `ctranslate2`, `av`, `onnxruntime` (faster-whisper dependencies).
- Chrome or Edge for the real correction/marking session.
- Local autosave server: `scripts/marking_server.py`.

Hardware:

- GPU: CUDA + cuDNN; use `compute_type="float16"`.
- No GPU: CPU; use `compute_type="int8"`.
- Enough disk space for audio, model files, and snapshots.

Quick check:

```bash
python3 -c "import faster_whisper, ctranslate2, av, onnxruntime; print('ok')"
ffmpeg -version
yt-dlp --version
```

On Windows, use the Python executable of the prepared environment, for example:

```powershell
& "C:\Users\<user>\whisper\venv\Scripts\python.exe" -c "import faster_whisper; print('ok')"
```

---

## Lesson folder

```text
lessons/<slug>/
  source/
    transcript.txt          # raw ASR, timestamped
    transcript.srt
    audio.wav               # 16 kHz mono
    text-vocalized.txt      # normalized pre-correction text
    translation-tr.txt      # one Turkish line per text line
    text-corrected.txt      # after the teacher's correction pass
    duzeltmeler.json
    marked.txt
    manifest.json
    oturum-yedegi.json
    oturum-yedekleri/
  marking-tool.html
  START-MARKING.bat
```

`text-corrected.txt` is the single source for marking and for any later stage
handled by another skill. `text-vocalized.txt` stays untouched as the
pre-correction record.

---

## Phase 0 — Source check

Before transcription:

1. Identify the text or episode: title, author, series/book/album, year if known.
2. Verify the attribution against at least one reliable source. Do not trust
   the video title or a social-media caption.
3. If you cannot verify the attribution, say so in the report. Do not assert an
   author.
4. If the teacher's attribution is wrong, say so clearly but do not change the
   text.

---

## Phase 1 — Transcribe with Whisper

Use `scripts/transcribe_video.py`, or reproduce its steps:

```bash
python3 $SKILL_DIR/scripts/transcribe_video.py \
  --url "https://youtu.be/..." \
  --output-dir lessons/<slug>/source \
  --model large-v3-turbo
```

The script:

- downloads the best audio with `yt-dlp` (if a URL is given),
- extracts 16 kHz mono WAV with `ffmpeg`,
- transcribes with `faster-whisper` on CUDA (`float16`) when available,
  otherwise CPU (`int8`),
- writes `transcript.txt` (timestamped segments), `transcript.srt`, and
  `audio.wav`,
- prints the detected language and duration.

Read `references/transcription.md` for installation, model choice, and the
CUDA/cuDNN/`av`/`onnxruntime` pitfalls.

If the helper script is unavailable, run the same steps manually:

```bash
yt-dlp -x --audio-format wav -o "lessons/<slug>/source/audio.%(ext)s" "<URL>"
ffmpeg -y -i "lessons/<slug>/source/audio.wav" -ar 16000 -ac 1 "lessons/<slug>/source/audio-16k.wav"
```

Then transcribe `audio-16k.wav` with `faster-whisper` (`large-v3-turbo`,
language `ar`) and write `transcript.txt` + `transcript.srt`.

Quality gate:

- The detected language must be Arabic (or the language the teacher expects).
  If not, stop and inspect the audio.
- Read the whole transcript. ASR makes mistakes with poetry, proper names, and
  homophones. Mark doubtful lines for the cleanup pass.
- Keep the audio and `.srt`; the teacher may want to check a timestamp.

---

## Phase 2 — Normalize the text

Raw ASR is not lesson text. Produce a clean, teacher-checkable source:

1. **`text-vocalized.txt`** — one sentence or poem line per line, fully
   vocalized (harakat), with punctuation. Keep the original wording; do **not**
   silently fix doubtful words. List them for the teacher's correction pass.
2. **`translation-tr.txt`** — one natural Turkish line per source line. For
   poetry, keep the image; do not flatten it into explanation.
3. Reconcile with any text the teacher supplied. If the transcript and the
   supplied text differ, report the differences; do not choose silently.

Quality gate:

- Every line has a Turkish translation.
- The Arabic is fully vocalized, including case endings where they matter.
- One line is one text unit: a sentence, a poem line, or a dialogue turn.
- Doubtful words and vowels are listed for the teacher; they are **not** fixed
  silently here.

Keep the stages as **separate files**: `transcript.txt` (raw ASR),
`text-vocalized.txt` (normalized pre-correction text), `duzeltmeler.json` (the
teacher's correction pass), and `text-corrected.txt` (the lesson source).
Never overwrite the raw transcript or the pre-correction text with the
corrected version.

### Checkpoint 1 — stop here

Reply with:

- the path to `transcript.txt` and the detected language,
- the paths to `text-vocalized.txt` and `translation-tr.txt`,
- a short note on doubtful lines or ASR corrections,
- **the autosave server URL** and the path of `source/oturum-yedegi.json`,
- the instruction to open the URL in Chrome/Edge, **correct the text in stage 1
  first**, then mark in stage 2,
- the instruction to reopen the same URL if the browser closes; the work
  restores automatically.

Then **end your turn**. Do not open a card template, do not research vocabulary,
do not choose words.

---

## Phase 3 — Human correction and marking (the teacher decides)

Never guess which words the teacher wants from asterisks, highlights, or a
screenshot. Never overwrite a doubtful word yourself. Use the marking tool.
Read `references/marking.md` for the full procedure and the manifest rules.

### Stage 0 — start the durable session (mandatory)

Do this **before** the teacher starts. A long session must not live only in
browser storage.

1. Copy `$SKILL_DIR/assets/marking-tool.html` to
   `lessons/<slug>/marking-tool.html`. Replace the `POEM` array with the lines
   of `text-vocalized.txt`; keep the order and the line count.
2. Start the autosave server:

```bash
python3 $SKILL_DIR/scripts/marking_server.py \
  --root lessons/<slug> \
  --lesson <slug> \
  --port 8766
```

Also generate `START-MARKING.bat` in the lesson folder from
`templates/start-marking.bat` (replace the placeholders), so the teacher can
restart the server without the agent if the session is suspended.

3. Open the tool in Chrome/Edge, not the in-app browser:

```text
http://127.0.0.1:8766/marking-tool.html?lesson=<slug>
```

On Windows: `Start-Process chrome "http://127.0.0.1:8766/marking-tool.html?lesson=<slug>"`
(or `msedge` if Chrome is not installed).

4. Verify the save strip says `Sunucuya kaydedildi` (or `Sunucu bağlı` before
   the first change), and that `lessons/<slug>/source/oturum-yedegi.json`
   appears after the first edit. If the server is not reachable, stop and fix
   it; do not hand over a `file://` page for a long session. Read
   `references/autosave.md`.

### Stage 1 — the teacher corrects the transcript

1. The tool starts on **1 · Metni düzelt**. The teacher fixes ASR errors, wrong
   words, and doubtful vowels directly in the text. The draft autosaves on
   every keystroke. One line stays one text unit. If a line must be split or
   merged, stop and fix the line breaks in `text-vocalized.txt` first; do not
   reflow the text inside the tool.
2. Native `Ctrl+C/X/V/A/Z` works. The edit view also has **Metni kopyala** and
   **Panodan yapıştır** buttons for environments that swallow shortcuts. A paste
   that changes the line count is flagged and **Metni uygula** is disabled.
3. **Metni uygula ve işaretlemeye geç** applies the corrections and switches to
   marking. Marks on changed lines are cleared; the teacher re-marks them.
4. Export the session from the server:

```bash
curl http://127.0.0.1:8766/api/export/all
```

It writes `marked.txt`, `duzeltmeler.json`, and `text-corrected.txt` into
`source/` and returns `draft_pending`. If `draft_pending` is true, the teacher
has typed but not applied edits; ask them to press **Metni uygula** before
continuing.

5. Verify the correction pass:

```bash
python3 $SKILL_DIR/scripts/apply_corrections.py \
  lessons/<slug>/source/duzeltmeler.json \
  lessons/<slug>/source/text-corrected.txt \
  --original lessons/<slug>/source/text-vocalized.txt
```

It must exit 0. If it fails, the teacher re-exports; do not patch the JSON by
hand.

### Stage 2 — the teacher marks the corrected text

1. The teacher selects a word, phrase, or pattern with the mouse. The tool
   colours it and lets the teacher add a note. Every mark is saved to the server
   automatically.
2. Plain selection **creates a mark** by design. To copy a word or sentence
   without creating a mark, the teacher turns on **Kopyalama modu** and selects;
   the selection stays for `Ctrl+C` or **Seçimi kopyala**.
3. If a plain selection has already become a mark, `Ctrl+C` or **Seçimi
   kopyala** copies the last selected text. This fallback is intentional.
4. While a note editor is open, selecting text in the poem does **not** create
   a new mark and does not close the note. The teacher can copy from the text
   and paste into the note with `Ctrl+V` or **Panodan yapıştır**.
5. `Ctrl+C/X/V/A/Z` inside an input, textarea, or contentEditable stays native;
   the tool must not intercept it.
6. When the teacher says marking is done, export again:

```bash
curl http://127.0.0.1:8766/api/export/all
```

This refreshes `marked.txt` and `duzeltmeler.json` from the live session.
Manual `Kaydet` / `Düzeltmeleri indir` downloads are a fallback when the server
is down.

7. Run the checker with **both** files:

```bash
python3 $SKILL_DIR/scripts/check_marks.py \
  lessons/<slug>/source/marked.txt \
  lessons/<slug>/source/manifest.json \
  lessons/<slug>/source/duzeltmeler.json
```

It must exit 0 and report `Corrections: ... MATCH`. Then produce a short review
table:

| # | Line | Exact span | Corrections | Note | Type guess |
|---|---|---|---|---|---|

8. The teacher approves the table **and** the correction summary. **Do not write
   any lesson content before this approval.** Keep `oturum-yedegi.json` and the
   snapshots until the handoff to the card skill.

### Checkpoint 2 — manifest approval

Before handing the lesson to any other skill:

```bash
python3 $SKILL_DIR/scripts/check_gate.py lessons/<slug>/source/manifest.json
```

It must print `GATE OK`. A manifest with `approved: false` is not approval. The
gate also blocks when the correction pass is missing or unreviewed, when
`marked.txt` no longer matches the corrected text, or when `check_marks.py`
reported errors. If the teacher changes a boundary, rerun the checker, ask for
approval again, and rerun the gate. Until then, end your turn with the table.

Rules for boundaries:

- A mark is the **exact** substring the teacher selected; include prefixes such
  as `و` only if they are part of the selection.
- For a phrase, mark the whole phrase; do not split it into separate marks
  unless the teacher asks for two separate items.
- For a repeated word, record the line number (or the occurrence index) in the
  note.
- If an asterisk-based file is the only input, convert it to `[[...]]` with the
  teacher and verify every span; do not infer boundaries from star position.

### If a session is lost

1. Check `lessons/<slug>/source/oturum-yedegi.json` and
   `source/oturum-yedekleri/` before saying anything is lost.
2. Restart the server with the same `--root` and `--lesson`, reopen the URL; the
   tool restores the newest state automatically.
3. If the live file is damaged, import the newest snapshot with **Yedek yükle**
   (or copy it over `oturum-yedegi.json`).
4. If no file exists, say so honestly. Do not reconstruct the teacher's marks
   from memory or from a candidate list.

Read `references/autosave.md` for the full recovery procedure.

---

## Handoff to the word-teaching skill

This pipeline ends with:

- `source/text-corrected.txt`
- `source/marked.txt`
- `source/manifest.json` with `approved: true`
- `source/duzeltmeler.json`
- `source/oturum-yedegi.json` and its snapshots

The word-teaching skill reads the approved manifest and the corrected text. It
does **not** re-mark the text and does **not** change the approved boundaries.
If the teacher changes a mark after the handoff, rerun `check_marks.py` and
`check_gate.py` before continuing there.

---

## Final report

Reply with:

```text
Transcript:  lessons/<slug>/source/transcript.txt  (<language>, <duration>)
Normalized:  lessons/<slug>/source/text-vocalized.txt
Translation: lessons/<slug>/source/translation-tr.txt
Corrected:   lessons/<slug>/source/text-corrected.txt
Session:     lessons/<slug>/source/oturum-yedegi.json  (<n> snapshots)
Corrections: <n> teacher-reviewed (<list of changes, or "none">)
Marks:       <n> approved; <list of boundary changes, or "none">
Manifest:    GATE OK · lessons/<slug>/source/manifest.json
Tools:       Python <version>, ffmpeg, yt-dlp, faster-whisper <model>
Assumptions: <line-splitting, phrase boundaries, repeated words>
Teacher review: <approved after N revisions | pending>
```

---

## Lessons we learned (do not repeat these mistakes)

- **Raw ASR is not text.** Normalize, vocalize, sentence-split, and translate
  before asking the teacher to correct or mark.
- **Corrections come first.** A correction changes character offsets. Apply the
  correction pass before marking; a correction invalidates the marks on that
  line, so the teacher re-marks it.
- **Never choose the words yourself.** If the request has no marks, the correct
  deliverable after transcription is the transcript + normalized text + a
  request to correct and mark.
- **Stars are ambiguous.** `يصعدون* إلى*` can mean `إلى`, `يصعدون`, or
  `يصعدون إلى`. Use `[[...]]` plus a manifest and get the teacher to approve the
  boundaries.
- **Long sessions must live on disk.** A suspended tab can wipe localStorage.
  Use `marking_server.py`, open the `127.0.0.1` URL in Chrome/Edge, and verify
  `oturum-yedegi.json` exists before the teacher invests an hour.
- **Never run destructive tests on the teacher's tab.** `setMarks([])`,
  `setSession(...)`, and `localStorage.clear()` belong on a separate port and
  lesson slug.
- **Plain selection in marking mode creates a mark; copying is explicit.**
  `Kopyalama modu` prevents the mark, and `Ctrl+C`/`Seçimi kopyala` falls back to
  the last selected text if a mark was already created. Do not "fix" this by
  intercepting native clipboard shortcuts inside inputs.
- **A one-word meaning is not a lesson.** This pipeline stops at the manifest;
  the separate card skill owns the teaching content.
