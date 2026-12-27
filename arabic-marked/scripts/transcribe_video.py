#!/usr/bin/env python3
"""Transcribe a video/audio file with faster-whisper.

Usage:
  python transcribe_video.py --url "https://youtu.be/..." --output-dir source
  python transcribe_video.py --input lesson.mp4 --output-dir source --language ar

Outputs: audio.wav, transcript.txt, transcript.srt
"""
from __future__ import annotations

import argparse
import os
import site
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def add_nvidia_dll_dirs() -> None:
    """Make pip-installed cuBLAS/cuDNN DLLs visible on Windows."""
    if os.name != "nt":
        return
    for sp in site.getsitepackages():
        base = Path(sp) / "nvidia"
        if not base.is_dir():
            continue
        for sub in base.iterdir():
            for name in ("bin", "lib"):
                d = sub / name
                if d.is_dir():
                    try:
                        os.add_dll_directory(str(d))
                    except OSError:
                        pass
                    os.environ["PATH"] = str(d) + os.pathsep + os.environ.get("PATH", "")


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main() -> int:
    ap = argparse.ArgumentParser(description="Video/audio -> Arabic transcript with faster-whisper")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--url", help="Video URL (downloaded with yt-dlp)")
    src.add_argument("--input", help="Local video/audio file")
    ap.add_argument("--output-dir", default="source")
    ap.add_argument("--model", default="large-v3-turbo",
                    help="faster-whisper model name or local model directory")
    ap.add_argument("--language", default=None, help="e.g. ar; omit for auto-detect")
    ap.add_argument("--device", choices=["cuda", "cpu"], default=None)
    ap.add_argument("--compute-type", default=None, help="float16, int8_float16, int8")
    ap.add_argument("--vad", action="store_true", help="enable Silero VAD (needs onnxruntime)")
    args = ap.parse_args()

    out = Path(args.output_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    wav = out / "audio.wav"

    if args.url:
        raw = out / "audio.%(ext)s"
        run([sys.executable, "-m", "yt_dlp", "-x", "--audio-format", "wav",
             "--postprocessor-args", "-ar 16000 -ac 1",
             "-o", str(raw), args.url])
        produced = out / "audio.wav"
        if produced.exists():
            wav = produced
        else:
            candidates = sorted(out.glob("audio.*"))
            if not candidates:
                raise SystemExit("yt-dlp did not produce an audio file")
            wav = candidates[0]
            run(["ffmpeg", "-y", "-i", str(wav), "-ar", "16000", "-ac", "1", str(out / "audio.wav")])
            wav = out / "audio.wav"
    else:
        run(["ffmpeg", "-y", "-i", args.input, "-ar", "16000", "-ac", "1", str(wav)])

    add_nvidia_dll_dirs()
    try:
        import ctranslate2
        from faster_whisper import WhisperModel
    except Exception as exc:  # pragma: no cover - environment dependent
        print("faster-whisper is not installed. Run:\n"
              "  python -m pip install -U faster-whisper yt-dlp\n"
              f"Original error: {exc}", file=sys.stderr)
        return 2

    device = args.device
    if device is None:
        device = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
    compute = args.compute_type or ("float16" if device == "cuda" else "int8")

    def load(dev: str, ctype: str):
        print(f"[i] model={args.model} device={dev} compute={ctype}", flush=True)
        return WhisperModel(args.model, device=dev, compute_type=ctype,
                            cpu_threads=os.cpu_count() or 4)

    try:
        model = load(device, compute)
    except Exception as exc:
        print(f"[!] {device}/{compute} failed: {exc}\n[!] falling back to CPU int8", flush=True)
        model = load("cpu", "int8")

    print("[i] transcribing ...", flush=True)
    segments, info = model.transcribe(
        str(wav),
        language=args.language,
        task="transcribe",
        beam_size=5,
        vad_filter=args.vad,
        word_timestamps=False,
        condition_on_previous_text=False,
    )
    print(f"[i] language={info.language} p={info.language_probability:.2f} "
          f"duration={info.duration:.1f}s", flush=True)

    rows = []
    for seg in segments:
        text = seg.text.strip()
        if text:
            rows.append((seg.start, seg.end, text))
            print(f"[{srt_time(seg.start)[:-4]}] {text}", flush=True)

    (out / "transcript.txt").write_text(
        "\n".join(f"[{srt_time(s)[:-4]} --> {srt_time(e)[:-4]}] {t}" for s, e, t in rows)
        + "\n\n" + "\n".join(t for _, _, t in rows) + "\n",
        encoding="utf-8",
    )
    (out / "transcript.srt").write_text(
        "\n".join(f"{i}\n{srt_time(s)} --> {srt_time(e)}\n{t}\n" for i, (s, e, t) in enumerate(rows, 1)),
        encoding="utf-8",
    )
    print(f"[i] wrote {out/'transcript.txt'} and {out/'transcript.srt'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
