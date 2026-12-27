# Integrating with a lesson repository

This skill covers transcription, correction, and marking only. It ends at the
approved manifest. Word-teaching cards are a separate skill.

## Add the skill

1. Copy this folder into the repository:

```bash
cp -r arabic-marked <repo>/skills/
```

2. Add a row to the repository `README.md`:

```markdown
| [`arabic-marked`](skills/arabic-marked/SKILL.md) | Video → Whisper transcript → teacher-corrected and teacher-marked text → approved marking manifest. |
```

3. If the plugin manifest lists skills explicitly, add the new folder there too.
   If it copies `skills/*`, no change is needed.

## Marking tool

`assets/marking-tool.html` is the teacher's tool. It contains a sample poem in
its `POEM` array. For a new lesson, replace:

- the page `<title>`, the hero kicker/title/lead and the footer,
- the `POEM` array.

The tool has two stages: **1 · Metni düzelt** (the teacher fixes ASR errors and
the draft autosaves) and **2 · İşaretle** (the teacher selects the target
items). For real sessions, serve it with `scripts/marking_server.py`:

```bash
python3 scripts/marking_server.py --root lessons/<slug> --lesson <slug> --port 8766
```

Open `http://127.0.0.1:8766/marking-tool.html?lesson=<slug>` in Chrome/Edge.
The server keeps `source/oturum-yedegi.json` and snapshots on disk; the browser
can reset without losing the session. Do not use the in-app browser for long
human work.

## Requirements

- Python 3.10+ for the scripts.
- `ffmpeg`, `yt-dlp`, `faster-whisper` for transcription.
- Chrome or Edge for the correction/marking session.

## Handoff

After `check_gate.py` prints `GATE OK`, hand these files to the word-teaching
skill:

- `source/text-corrected.txt`
- `source/marked.txt`
- `source/manifest.json`
- `source/duzeltmeler.json`
- `source/oturum-yedegi.json` and its snapshots
