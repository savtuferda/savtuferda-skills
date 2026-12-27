# arabic-marked

**Video → Whisper transcript → normalized text → teacher correction → teacher marking → approved manifest.**

This skill stops at the approved marking manifest. Word-teaching cards,
dictionary research, instructor pages, and student pages belong to a separate
skill.

## Outputs

- `source/transcript.txt` — timestamped raw ASR
- `source/transcript.srt`
- `source/audio.wav` — 16 kHz mono
- `source/text-vocalized.txt` — normalized pre-correction text
- `source/translation-tr.txt` — one Turkish line per text line
- `source/text-corrected.txt` — after the teacher's correction pass
- `source/duzeltmeler.json` — the teacher's corrections
- `source/marked.txt` — the teacher's marks
- `source/manifest.json` — approved spans and correction review
- `source/oturum-yedegi.json` + `source/oturum-yedekleri/` — durable session

No HTML output except the local marking tool. No cards.

## Requirements

- Python 3.10+
- `ffmpeg` and `ffprobe` on `PATH`
- `yt-dlp`
- `faster-whisper` (`large-v3-turbo`; CUDA `float16` when available, otherwise CPU `int8`)
- `ctranslate2`, `av`, `onnxruntime`
- Chrome or Edge for the real correction/marking session

## Quick start

1. Fill in `templates/lesson-request.md` (video URL, optional text, output folder).
2. Run the pipeline phases in `SKILL.md`:
   - transcribe with `scripts/transcribe_video.py`,
   - normalize into `text-vocalized.txt` + `translation-tr.txt`,
   - let the teacher correct the transcript in stage 1 of `assets/marking-tool.html`;
     start `scripts/marking_server.py` and open the `127.0.0.1` URL,
   - verify the correction pass with `scripts/apply_corrections.py` → `text-corrected.txt`,
   - let the teacher mark the target items in stage 2; export with `/api/export/all`,
   - validate with `scripts/check_marks.py marked.txt manifest.json duzeltmeler.json`,
   - get manifest approval and run `scripts/check_gate.py` → `GATE OK`.
3. Stop. The approved manifest and corrected text are the handoff to the
   separate word-teaching skill.

## File map

```text
SKILL.md                     the agent's instructions
README.md                    this file
INTEGRATION.md               how to add the skill to a repository
references/
  transcription.md           Whisper setup, models, environment fixes
  marking.md                 the two-stage tool (correct, then mark), [[...]] format, manifest and approval
  autosave.md                the durable session server, recovery, and agent rules
assets/
  marking-tool.html          the teacher's tool: stage 1 correct, stage 2 mark
scripts/
  marking_server.py          local autosave server + session export (127.0.0.1)
  transcribe_video.py        yt-dlp + ffmpeg + faster-whisper
  apply_corrections.py       duzeltmeler.json -> text-corrected.txt, with replay checks
  check_marks.py             [[...]] -> manifest + review table, with overlap/occurrence/correction checks
  check_gate.py              refuses to proceed unless corrections and approvals are complete
templates/
  lesson-request.md          the intake form
  start-marking.bat          Windows launcher for the autosave server (fill placeholders)
```

## Hard gate

This pipeline has **two human checkpoints**; a lesson that skips one is wrong
even if it looks complete:

1. After transcription + normalization, **stop** and ask the teacher to correct
   the text and mark the items. The agent never chooses the words and never
   silently fixes a doubtful word.
2. After `check_marks.py`, **stop** and get `approved: true` in `manifest.json`;
   `check_gate.py` must print `GATE OK`. The gate also requires a reviewed,
   matching correction pass. No cards or pages are written here.

## Copy and paste

- Edit stage: native `Ctrl+C/X/V/A/Z`; **Metni kopyala** and **Panodan yapıştır**
  buttons. A paste that changes the line count is blocked.
- Marking stage: plain selection creates a mark. **Kopyalama modu** lets the
  teacher select without marking; `Ctrl+C` / **Seçimi kopyala** copies it.
- After a plain selection becomes a mark, `Ctrl+C` / **Seçimi kopyala** copies
  the last selected text.
- While a note is open, selecting text in the poem does not create a new mark and
  does not close the note. `Ctrl+V` / **Panodan yapıştır** pastes into the note.
- Native clipboard shortcuts inside inputs, textareas, and contentEditable are
  never intercepted.

## Why corrections come first

ASR makes mistakes with poetry, names, and homophones. A correction changes
character offsets, so marking a line and then correcting it would silently move
the highlight. The tool therefore keeps two layers:

- **corrections** — `{line, before, after}` plus the full corrected text,
- **marks** — `{line, start, end}` in the *corrected* text.

Applying a correction clears the marks on the changed line. Re-mark it.
`check_marks.py` compares `marked.txt` with `duzeltmeler.json` line by line, so a
stale mark file cannot slip through.

## Long sessions (mandatory)

The teacher's correction/marking pass can take an hour. Browser storage is not a
safe place for it. Start the local autosave server first:

```bash
python3 scripts/marking_server.py --root lessons/<slug> --lesson <slug> --port 8766
```

Open `http://127.0.0.1:8766/marking-tool.html?lesson=<slug>` in Chrome/Edge.
Every change is written to `source/oturum-yedegi.json`, with rotating snapshots.
If the browser or the app resets, reopen the URL and the tool restores the
session. Read `references/autosave.md`.

## The rule that saves the most time

Do not infer the teacher's selection from asterisks. `يصعدون* إلى*` can mean
three different things. Mark with `[[...]]`, produce a manifest, and get the
teacher to approve the boundaries **before** handing the lesson to any card
skill.
