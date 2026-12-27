# Durable autosave for long correction/marking sessions

A correction and marking pass can take an hour. Browser storage is not enough:
the in-app browser, a profile reset, or a suspended tab can wipe `localStorage`
and with it the teacher's whole session. The marking tool therefore has a
**local autosave server** that keeps the live state on disk.

## The rule

**Never hand the teacher a `file://` page or the in-app browser for long human
work.** Start `scripts/marking_server.py`, open the `http://127.0.0.1:<port>/`
URL in a normal Chrome/Edge window, and confirm that the save strip says
`Sunucuya kaydedildi`.

The in-app browser is allowed for checking the page visually, never for the
teacher's real session. Never call `setMarks`, `setSession`, `localStorage.clear`,
or any other destructive API on a tab that contains the teacher's work. Use a
separate port + lesson slug for tests.

## Start the server

```bash
python3 $SKILL_DIR/scripts/marking_server.py \
  --root lessons/<slug> \
  --lesson <slug> \
  --port 8766
```

`--root` is the folder that contains the prepared `marking-tool.html`; session
files are written to `<root>/source/`.

Then open:

```text
http://127.0.0.1:8766/marking-tool.html?lesson=<slug>
```

On Windows, open it in Chrome/Edge explicitly:

```powershell
Start-Process chrome "http://127.0.0.1:8766/marking-tool.html?lesson=<slug>"
# or, if Chrome is not installed:
Start-Process msedge "http://127.0.0.1:8766/marking-tool.html?lesson=<slug>"
```

Keep the server process running while the teacher works. The agent can keep it
in the background and read the session file at any time.

### Launcher for the teacher

Generate `START-MARKING.bat` next to `marking-tool.html` from
`templates/start-marking.bat`, replacing `{{PYTHON}}`, `{{SKILL_DIR}}`,
`{{LESSON}}`, and `{{PORT}}`. Then the teacher can restart the server without
the agent:

```bat
cd /d "%~dp0"
"C:\...\python.exe" "...\arabic-marked\scripts\marking_server.py" ^
  --root "%~dp0" --lesson sali-1b --port 8766 --open
pause
```

This matters when the agent session is suspended: the page keeps working in
localStorage, and the teacher restarts the server, reopens the same URL, and
the state is restored.

## What is written

```text
<root>/source/oturum-yedegi.json          live state, rewritten after every change
<root>/source/oturum-yedekleri/           timestamped snapshots (last 60)
<root>/source/marked.txt                  generated from the live state
<root>/source/duzeltmeler.json            generated from the live state
<root>/source/text-corrected.txt          generated from the live state
```

The live file is atomic (`tmp` + replace), so a crash cannot leave a half-written
JSON. The snapshots rotate; the newest 60 are kept.

## What the teacher sees

A strip below the toolbar:

- `Sunucuya kaydedildi · 12:34:56` — the disk backup is current.
- `Sunucuya ulaşılamadı — yalnızca tarayıcıda saklanıyor` — the server is down.
  The tool keeps working in `localStorage`; `Ara kaydet` and `Yedek indir`
  still work, and the page warns before closing.
- `Ara kaydet` — manual save + snapshot.
- `Yedek indir` — portable JSON of the full session.
- `Yedek yükle` — restore a portable JSON.
- `Metni kopyala` — copy the whole text without switching modes.
- `Seçimi kopyala` — copy the current selection in either mode. In mark mode, if the selection has already become a mark, it copies the last selected text.
- `Kopyalama modu` — while on, selecting text in the poem does not create a mark; the selection stays for `Ctrl+C` / `Seçimi kopyala`.
- In mark mode a plain selection creates a mark; `Ctrl+C` immediately after still copies that last selection. Use `Kopyalama modu` to copy without creating a mark.

The edit view also has `Metni kopyala` / `Panodan yapıştır`. The note editor has
`Panodan yapıştır` and accepts native `Ctrl+V`. Native `Ctrl+C/X/V` is never
intercepted; if the in-app browser swallows it, use the buttons or Chrome/Edge.
While the note editor is open, selecting text in the poem does not create a new
mark, so the teacher can copy a word and paste it into the note. The paste
dialog accepts `Ctrl+Enter` to insert and `Esc` to cancel. A paste that changes
the edit-view line count is flagged before apply; a paste into a note never
changes the text or the marks.

Every change (mark, note, correction, draft keystroke) is saved to
`localStorage` immediately and to the server after a short debounce. The
textarea draft is saved too, so a long correction pass survives a reload even
before `Metni uygula`.

## Recovery

If the browser resets, the tab closes, or the machine restarts:

1. Start the server again with the same `--root` and `--lesson`.
2. Open the same URL.
3. The tool fetches `oturum-yedegi.json` and restores it automatically.
4. If the live file is damaged, use the newest file in `oturum-yedekleri/`
   with `Yedek yükle` (or copy it over `oturum-yedegi.json`).

The restore is automatic only when the server state is newer than the local
one, or when the local state is empty. If the local state is newer (the server
was down), the tool keeps the local state and pushes it to the server.

If the saved session belongs to a different text (line count mismatch), the tool
does not overwrite it; it shows a warning and disables autosave. The agent must
inspect `oturum-yedegi.json` and decide with the teacher.

## Exporting without the teacher's download button

The server can materialize the pipeline inputs at any time:

```bash
curl http://127.0.0.1:8766/api/export/all
```

It writes `marked.txt`, `duzeltmeler.json`, and `text-corrected.txt` and returns
their paths and counts. Individual endpoints:

- `/api/export/marked`
- `/api/export/corrections`
- `/api/export/text`

`draft_pending: true` means the teacher typed corrections but has not pressed
`Metni uygula`; ask them to apply before running the pipeline.

## Agent checklist

Before the teacher starts:

- [ ] `marking-tool.html` is in `lessons/<slug>/` with the right `POEM`.
- [ ] `python3 scripts/marking_server.py --root lessons/<slug> --lesson <slug> --port <port>` is running.
- [ ] The URL opens in Chrome/Edge, not the in-app preview.
- [ ] The save strip says `Sunucuya kaydedildi` or `Sunucu bağlı`.
- [ ] `source/oturum-yedegi.json` exists after the first change.
- [ ] The teacher knows the URL and that reopening it restores the work.

After each stage (corrections applied, marking finished):

- [ ] `GET /api/export/all` and inspect `draft_pending`.
- [ ] Run `apply_corrections.py` and `check_marks.py`.
- [ ] Keep the session file and snapshots until the lesson is delivered.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Address already in use` | Another server on the port | Use `--port 8767` and open the matching URL. |
| `Sunucuya ulaşılamadı` | Server stopped, wrong port, or page opened as `file://` | Start the server and open the `http://127.0.0.1` URL. |
| `lesson mismatch` in the server log | A tab from another lesson posted to this server | Use one server per lesson/port. |
| Restore does not happen | Local state is newer, or line count differs | Check the warning; use `Yedek indir` before forcing anything. |
| `draft_pending: true` | Text typed in stage 1 but not applied | Click `Metni uygula ve işaretlemeye geç`, then export again. |

The server binds to `127.0.0.1` and does not send data anywhere. It is a local
file writer, not a web service.
