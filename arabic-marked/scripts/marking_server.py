#!/usr/bin/env python3
"""Local autosave server for the Arabic lesson marking tool.

Why this exists
---------------
Long correction/marking sessions must not live only in browser storage. If the
in-app browser is suspended or its profile is reset, localStorage disappears.
This server keeps the live session on disk and restores it automatically when
the tool is reopened.

Usage
-----
  python marking_server.py --root "lessons/sali-1b" --lesson sali-1b --port 8766

Then open:
  http://127.0.0.1:8766/marking-tool.html?lesson=sali-1b

Files written next to the lesson:
  source/oturum-yedegi.json            live state (every change)
  source/oturum-yedekleri/*.json       timestamped snapshots
  source/marked.txt                    generated from the live state
  source/duzeltmeler.json              generated from the live state
  source/text-corrected.txt            generated from the live state

API:
  GET  /api/health
  GET  /api/session?lesson=<slug>
  GET  /api/session/versions
  GET  /api/export/marked
  GET  /api/export/corrections
  GET  /api/export/text
  GET  /api/export/all
  POST /api/session                    {"lesson": "...", "state": {...}}

The server binds to 127.0.0.1 by default. No data leaves the machine.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import sys
import threading
import time
import webbrowser
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

MAX_BODY = 8 * 1024 * 1024
SNAPSHOT_MIN_SECONDS = 30
KEEP_SNAPSHOTS = 60

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    # newline="" keeps the exact line endings we generated (marked.txt uses CRLF).
    tmp.write_text(text, encoding="utf-8", newline="")
    os.replace(tmp, path)


def validate_state(state: object) -> dict:
    if not isinstance(state, dict):
        raise ValueError("state must be an object")
    lines = state.get("lines")
    if not isinstance(lines, list) or not lines or not all(isinstance(x, str) for x in lines):
        raise ValueError("state.lines must be a non-empty list of strings")
    if len(lines) > 5000:
        raise ValueError("state.lines is too large")
    marks = state.get("marks", [])
    if not isinstance(marks, list):
        raise ValueError("state.marks must be a list")
    for i, m in enumerate(marks, 1):
        if not isinstance(m, dict):
            raise ValueError(f"mark {i} is not an object")
        for key in ("line", "start", "end"):
            if not isinstance(m.get(key), int):
                raise ValueError(f"mark {i} has no integer {key}")
        if not 0 <= m["line"] < len(lines):
            raise ValueError(f"mark {i} points to a missing line")
        if not 0 <= m["start"] < m["end"] <= len(lines[m["line"]]):
            raise ValueError(f"mark {i} has invalid offsets")
    corrections = state.get("corrections", [])
    if not isinstance(corrections, list):
        raise ValueError("state.corrections must be a list")
    for i, c in enumerate(corrections, 1):
        if not isinstance(c, dict):
            raise ValueError(f"correction {i} is not an object")
        for key in ("line", "before", "after"):
            if key not in c:
                raise ValueError(f"correction {i} is missing {key}")
        if not isinstance(c["line"], int) or not 1 <= c["line"] <= len(lines):
            raise ValueError(f"correction {i} has an invalid line")
        if not isinstance(c["before"], str) or not isinstance(c["after"], str):
            raise ValueError(f"correction {i} has invalid text")
    return state


def build_marked(state: dict) -> str:
    lines = state["lines"]
    marks = state.get("marks", [])
    out = []
    for i, line in enumerate(lines):
        line_marks = sorted((m for m in marks if m["line"] == i), key=lambda m: m["start"])
        text = ""
        pos = 0
        for m in line_marks:
            text += line[pos:m["start"]]
            text += "[[" + line[m["start"]:m["end"]] + "]]"
            note = str(m.get("note") or "").strip()
            if note:
                text += " (not: " + note + ")"
            pos = m["end"]
        out.append(text + line[pos:])
    return "\r\n".join(out)


def build_corrections(state: dict) -> dict:
    corrections = state.get("corrections", [])
    return {
        "source": "text-vocalized.txt",
        "reviewed": True,
        "reviewed_at": now_iso(),
        "line_count": len(state["lines"]),
        "count": len(corrections),
        "corrections": corrections,
        "text": state["lines"],
    }


class Store:
    def __init__(self, root: Path, lesson: str, keep: int = KEEP_SNAPSHOTS):
        self.root = root.resolve()
        self.lesson = lesson.strip()
        self.keep = max(5, keep)
        # The tool lives in the lesson folder; all session files go to <root>/source.
        self.save_dir = self.root / "source"
        self.save_dir.mkdir(parents=True, exist_ok=True)
        self.snap_dir = self.save_dir / "oturum-yedekleri"
        self.snap_dir.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.last_snapshot = 0.0
        self.last_sig = ""

    @property
    def session_path(self) -> Path:
        return self.save_dir / "oturum-yedegi.json"

    def load(self) -> dict | None:
        if not self.session_path.exists():
            return None
        try:
            data = json.loads(self.session_path.read_text(encoding="utf-8-sig"))
        except Exception:
            return None
        return data if isinstance(data, dict) else None

    def save(self, client_state: object, reason: str = "autosave") -> dict:
        state = validate_state(client_state)
        payload = {
            "version": 1,
            "lesson": self.lesson,
            "saved_at": now_iso(),
            "reason": reason,
            "state": state,
        }
        body = json.dumps(payload, ensure_ascii=False, indent=2)
        sig = hashlib.sha256(body.encode("utf-8")).hexdigest()
        with self.lock:
            changed = sig != self.last_sig
            if changed:
                atomic_write(self.session_path, body)
                self.last_sig = sig
            now = time.time()
            if changed and (reason == "manual" or now - self.last_snapshot >= SNAPSHOT_MIN_SECONDS):
                self._snapshot(payload)
                self.last_snapshot = now
        return payload

    def _snapshot(self, payload: dict) -> None:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        path = self.snap_dir / f"oturum-{stamp}.json"
        atomic_write(path, json.dumps(payload, ensure_ascii=False, indent=2))
        snaps = sorted(self.snap_dir.glob("oturum-*.json"))
        for old in snaps[:-self.keep]:
            try:
                old.unlink()
            except OSError:
                pass

    def versions(self) -> list[dict]:
        out = []
        for p in sorted(self.snap_dir.glob("oturum-*.json")):
            try:
                data = json.loads(p.read_text(encoding="utf-8-sig"))
                state = data.get("state", {})
                out.append({
                    "file": p.name,
                    "saved_at": data.get("saved_at"),
                    "reason": data.get("reason"),
                    "lines": len(state.get("lines", [])),
                    "marks": len(state.get("marks", [])),
                    "corrections": len(state.get("corrections", [])),
                })
            except Exception:
                continue
        return out

    def latest_state(self) -> dict | None:
        data = self.load()
        if not data or not isinstance(data.get("state"), dict):
            return None
        return data

    def export_all(self, state: dict) -> dict:
        self.save_dir.mkdir(parents=True, exist_ok=True)
        marked = build_marked(state)
        corrections = build_corrections(state)
        marked_path = self.save_dir / "marked.txt"
        corr_path = self.save_dir / "duzeltmeler.json"
        text_path = self.save_dir / "text-corrected.txt"
        atomic_write(marked_path, marked)
        atomic_write(corr_path, json.dumps(corrections, ensure_ascii=False, indent=2))
        atomic_write(text_path, "\n".join(state["lines"]) + "\n")
        draft = state.get("draft") or ""
        draft_pending = bool(draft.strip() and draft.replace("\r\n", "\n") != "\n".join(state["lines"]))
        return {
            "marked": str(marked_path),
            "corrections": str(corr_path),
            "text": str(text_path),
            "marks": len(state.get("marks", [])),
            "corrections_count": len(state.get("corrections", [])),
            "lines": len(state["lines"]),
            "draft_pending": draft_pending,
        }


class Handler(BaseHTTPRequestHandler):
    store: Store
    static_root: Path
    server_version = "MarkingAutosave/1.0"

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("[%s] %s\n" % (datetime.now().strftime("%H:%M:%S"), fmt % args))

    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _json(self, status: int, payload: object) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _text(self, status: int, body: str, ctype: str = "text/plain; charset=utf-8") -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        self._cors()
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _lesson(self) -> str:
        q = parse_qs(urlparse(self.path).query)
        return (q.get("lesson") or [self.store.lesson])[0]

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self) -> None:
        path = unquote(urlparse(self.path).path)
        try:
            if path == "/api/health":
                self._json(HTTPStatus.OK, {
                    "ok": True,
                    "lesson": self.store.lesson,
                    "save_dir": str(self.store.save_dir),
                    "snapshots": len(self.store.versions()),
                    "server_time": now_iso(),
                })
                return
            if path == "/api/session":
                data = self.store.load()
                if data is None:
                    self._json(HTTPStatus.OK, {"ok": True, "session": None})
                else:
                    self._json(HTTPStatus.OK, data)
                return
            if path == "/api/session/versions":
                self._json(HTTPStatus.OK, {"ok": True, "versions": self.store.versions()})
                return
            if path in ("/api/export/marked", "/api/export/corrections", "/api/export/text", "/api/export/all"):
                data = self.store.latest_state()
                if data is None:
                    self._json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "no saved session yet"})
                    return
                result = self.store.export_all(data["state"])
                if path == "/api/export/marked":
                    body = Path(result["marked"]).read_text(encoding="utf-8")
                    self._text(HTTPStatus.OK, body)
                    return
                if path == "/api/export/corrections":
                    body = Path(result["corrections"]).read_text(encoding="utf-8")
                    self._text(HTTPStatus.OK, body, "application/json; charset=utf-8")
                    return
                if path == "/api/export/text":
                    body = Path(result["text"]).read_text(encoding="utf-8")
                    self._text(HTTPStatus.OK, body)
                    return
                self._json(HTTPStatus.OK, {"ok": True, **result})
                return
            self._static(path)
        except Exception as exc:  # keep the teacher's session alive
            self._json(HTTPStatus.INTERNAL_SERVER_ERROR, {"ok": False, "error": str(exc)})

    def _static(self, path: str) -> None:
        rel = path.lstrip("/") or "index.html"
        target = (self.static_root / rel).resolve()
        if not target.is_relative_to(self.static_root):
            self._json(HTTPStatus.FORBIDDEN, {"ok": False, "error": "path outside root"})
            return
        if target.is_dir():
            target = target / "index.html"
        if not target.exists() or not target.is_file():
            self._json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "not found", "path": rel})
            return
        data = target.read_bytes()
        ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype += "; charset=utf-8"
        self.send_response(HTTPStatus.OK)
        self._cors()
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path != "/api/session":
            self._json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "unknown endpoint"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > MAX_BODY:
            self._json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid body size"})
            return
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            client_lesson = str(payload.get("lesson") or "").strip()
            if client_lesson and self.store.lesson and client_lesson != self.store.lesson:
                self._json(HTTPStatus.CONFLICT, {
                    "ok": False,
                    "error": f"lesson mismatch: server={self.store.lesson!r} client={client_lesson!r}",
                })
                return
            state = payload.get("state", payload)
            reason = str(payload.get("reason") or "autosave")
            saved = self.store.save(state, reason=reason)
            self._json(HTTPStatus.OK, {
                "ok": True,
                "saved_at": saved["saved_at"],
                "path": str(self.store.session_path),
                "marks": len(saved["state"].get("marks", [])),
                "corrections": len(saved["state"].get("corrections", [])),
            })
        except ValueError as exc:
            self._json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
        except Exception as exc:
            self._json(HTTPStatus.INTERNAL_SERVER_ERROR, {"ok": False, "error": str(exc)})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="lesson folder (contains marking-tool.html)")
    ap.add_argument("--lesson", default="", help="lesson slug; saves under <root>/<lesson>/source")
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--keep", type=int, default=KEEP_SNAPSHOTS, help="number of snapshots to keep")
    ap.add_argument("--open", action="store_true", help="open the tool in the default browser")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(f"root not found: {root}", file=sys.stderr)
        return 2
    tool = root / "marking-tool.html"
    if not tool.exists():
        print(f"warning: {tool} not found; copy assets/marking-tool.html there first", file=sys.stderr)

    store = Store(root, args.lesson, keep=args.keep)
    Handler.store = store
    Handler.static_root = root
    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    url = f"http://{args.host}:{args.port}/marking-tool.html" + (f"?lesson={args.lesson}" if args.lesson else "")
    print(f"Marking autosave server: {url}")
    print(f"Save file: {store.session_path}")
    print(f"Snapshots: {store.snap_dir}")
    print("Press Ctrl+C to stop.")
    if args.open:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
