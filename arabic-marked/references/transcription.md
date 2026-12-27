# Transcription with Whisper

## What you need

- Python 3.10+
- `ffmpeg` on `PATH`
- `yt-dlp` for a video URL
- `faster-whisper` (CTranslate2 backend) — much faster than `openai-whisper` on the same hardware

```bash
python -m pip install -U yt-dlp faster-whisper
```

For an NVIDIA GPU (CUDA 12) also install the runtime DLLs in the same environment:

```bash
python -m pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"
```

The script adds the `nvidia/*/bin` folders to the DLL search path on Windows. On Linux, make sure the CUDA runtime is visible; `ctranslate2.get_cuda_device_count()` should return at least 1.

## Model choice

| Model | Size | Use when |
|---|---|---|
| `large-v3-turbo` | ~1.6 GB | Default. Best accuracy/speed on a 4–6 GB GPU; fine on CPU too, just slower. |
| `large-v3` | ~3 GB | Maximum accuracy; needs more VRAM or a long CPU wait. |
| `medium` | ~1.5 GB | Low-memory machines or quick drafts. |
| `small` | ~500 MB | Only for a rough transcript you will fully rewrite. |

The script uses `large-v3-turbo` by default. On a 4 GB laptop GPU, `float16` fits; if it fails, the script falls back to CPU `int8`.

## Command

```bash
python3 $SKILL_DIR/scripts/transcribe_video.py \
  --url "https://youtu.be/..." \
  --output-dir lessons/<slug>/source \
  --model large-v3-turbo
```

For a local file use `--input path/to/audio.mp4` instead of `--url`.

Options:

- `--language ar` — force Arabic if auto-detection is unstable. Omit it to detect.
- `--device cuda|cpu` — force a device.
- `--compute-type float16|int8_float16|int8` — override.
- `--vad` — enable Silero VAD; off by default because `onnxruntime` has crashed on some Windows installs.

## Output

- `audio.wav` — 16 kHz mono, the input actually used.
- `transcript.txt` — timestamped segments plus a plain text block.
- `transcript.srt` — subtitle file; useful for checking a doubtful line against the audio.

Always read the full transcript. ASR confuses:

- poetry and line breaks,
- proper names and place names,
- homophones and case endings,
- Quranic quotations (it may "smooth" them into something else),
- dialect vs. fusha.

Mark doubtful lines and fix them in the normalization pass; never use the raw output as lesson text.

## Known environment problems (and fixes)

| Symptom | Cause | Fix |
|---|---|---|
| `av.open() got an unexpected keyword argument 'metadata_errors'` | `faster-whisper` 1.2.x expects an older PyAV than 19.x | `pip install "av==18.1.0"` |
| Windows fatal exception / access violation when loading the model | CTranslate2 4.8.x wheel issue on some machines | `pip install "ctranslate2==4.5.0" "setuptools<81"` |
| Access violation when VAD starts | `onnxruntime` import crash | Leave VAD off (`--vad` not passed) |
| `Could not load cudnn_ops64_9.dll` | cuDNN not installed or not on DLL path | Install `nvidia-cudnn-cu12==9.*`; use the script's DLL setup |
| CUDA out of memory | model too large for the GPU | use `large-v3-turbo` with `float16`, or CPU `int8` |
| Very slow model download | Hugging Face CDN throttling | resume the download; do not restart from zero |

These are environment fixes, not lesson content. Put them in the working notes, not in the teacher page.

## After transcription

1. Detect the language; if it is not the expected language, stop and inspect the audio.
2. Normalize into `text-vocalized.txt` (one sentence/line per row, full harakat, punctuation).
3. Translate into `translation-tr.txt` (one Turkish line per row).
4. Only then open the marking tool.
