# whisper-batch-transcriber

Transcribe any folder of audio or video files to clean text using [OpenAI Whisper](https://github.com/openai/whisper) — **runs 100% locally, no API key, no cost, no data sent anywhere.**

Point it at a folder. Get a `transcripts/` folder back.

```bash
python3 transcribe.py --source /path/to/audio-files
```

---

## Why this exists

Whisper is incredible. But it has no built-in batch mode. If you have 50 podcast episodes, lecture recordings, or meeting files, you're stuck running it one-by-one. This script is the wrapper that fixes that.

---

## Features

- **True batch processing** — transcribes every audio/video file in a folder in one command
- **100% local** — Whisper runs on your machine; no API key, no internet required after setup, no data leaves your computer
- **5 output formats** — `txt`, `srt`, `vtt`, `tsv`, `json`
- **99 languages** — automatic language detection or specify one for faster results
- **6 model sizes** — from `tiny` (fast, lower accuracy) to `large`/`turbo` (slow, near-human accuracy)
- **Skip existing** — re-run safely without re-transcribing already-done files
- **Clear progress output** — shows per-file timing, detected language, and a final summary
- **No dependencies beyond Whisper** — pure standard library wrapper

---

## Supported file types

| Audio | Video |
|---|---|
| `.mp3` `.wav` `.m4a` `.aac` `.ogg` `.flac` `.wma` `.opus` `.aiff` `.amr` | `.mp4` `.mkv` `.avi` `.mov` `.wmv` `.webm` `.ts` `.m4v` |

---

## Install

**1. Install Whisper:**
```bash
pip install openai-whisper
```

**2. Install ffmpeg** (required by Whisper for audio decoding):
```bash
# macOS
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html and add to PATH
```

**3. Download this script:**
```bash
curl -O https://raw.githubusercontent.com/nord342/whisper-batch-transcriber/main/transcribe.py
```

That's it. No virtual environment needed for basic use.

---

## Usage

### Basic — transcribe everything in a folder
```bash
python3 transcribe.py --source /path/to/audio-files
```
Transcripts appear in `/path/to/audio-files/transcripts/` as `.txt` files.

---

### Choose a model
```bash
python3 transcribe.py --source ./recordings --model medium
```

| Model | Speed | Accuracy | VRAM |
|---|---|---|---|
| `tiny` | Fastest | Lowest | ~1 GB |
| `base` | Fast | Good *(default)* | ~1 GB |
| `small` | Moderate | Better | ~2 GB |
| `medium` | Slow | Great | ~5 GB |
| `large` | Very slow | Best | ~10 GB |
| `turbo` | Fast | Near-large | ~6 GB |

---

### Specify language (faster + more accurate)
```bash
python3 transcribe.py --source ./recordings --language en
```
Skip auto-detection when you know the language. Use standard language codes: `en`, `es`, `fr`, `de`, `ja`, `zh`, `pt`, `ar`, etc.

---

### Output as SRT subtitles
```bash
python3 transcribe.py --source ./videos --format srt
```
Also supports: `vtt`, `tsv`, `json`.

---

### Skip files already transcribed
```bash
python3 transcribe.py --source ./recordings --skip-existing
```
Safe to re-run. Only processes new files.

---

### Custom output folder
```bash
python3 transcribe.py --source ./recordings --output ~/Documents/transcripts
```

---

### All options combined
```bash
python3 transcribe.py \
  --source ./recordings \
  --output ./transcripts \
  --model medium \
  --language en \
  --format srt \
  --skip-existing
```

---

## Example output

**Input folder:**
```
recordings/
  interview-ep01.mp3
  interview-ep02.mp3
  meeting-2024-03-15.mp4
```

**After running:**
```
recordings/
  interview-ep01.mp3
  interview-ep02.mp3
  meeting-2024-03-15.mp4
  transcripts/
    interview-ep01.txt
    interview-ep02.txt
    meeting-2024-03-15.txt
```

**Terminal output:**
```
Source       : /Users/you/recordings
Output       : /Users/you/recordings/transcripts
Model        : base
Language     : auto-detect
Format       : txt
Files found  : 3

Loading Whisper model: base...
Model loaded. Starting transcription of 3 file(s).

[1/3] Transcribing: interview-ep01.mp3
      -> interview-ep01.txt  (1m 42s, lang: en)
[2/3] Transcribing: interview-ep02.mp3
      -> interview-ep02.txt  (1m 38s, lang: en)
[3/3] Transcribing: meeting-2024-03-15.mp4
      -> meeting-2024-03-15.txt  (3m 12s, lang: en)

==================================================
Done in 6m 32s
  Transcribed : 3
  Skipped     : 0
  Failed      : 0
  Output dir  : /Users/you/recordings/transcripts
```

---

## All flags

| Flag | Short | Default | Description |
|---|---|---|---|
| `--source` | `-s` | *(required)* | Folder of audio/video files |
| `--output` | `-o` | `<source>/transcripts/` | Where to write transcript files |
| `--model` | `-m` | `base` | Whisper model size |
| `--language` | `-l` | auto-detect | Language code hint (e.g. `en`, `fr`) |
| `--format` | `-f` | `txt` | Output format: `txt` `srt` `vtt` `tsv` `json` |
| `--skip-existing` | | `False` | Skip files already transcribed |
| `--verbose` | | `False` | Print segment-level Whisper output |

---

## Use cases

- 🎙️ **Podcasters** — transcribe back-catalogue episodes for show notes or SEO
- 🎓 **Students** — transcribe lectures and turn them into searchable notes
- 📰 **Journalists** — transcribe interviews in any language
- 💼 **Teams** — transcribe recorded meetings without sending audio to a cloud service
- 🌍 **Language learners** — get transcripts of native-speaker audio in any of 99 languages
- 📹 **YouTubers** — transcribe your own videos for captions without paying a service
- 🔒 **Privacy-conscious users** — transcribe sensitive audio with zero data leaving your machine

---

## Tips

- **First run downloads the model** — `base` is ~140 MB, `large` is ~2.9 GB. Subsequent runs use the cached download.
- **GPU acceleration** — if you have an NVIDIA GPU, Whisper uses it automatically via CUDA. Dramatically faster.
- **Apple Silicon (M1/M2/M3)** — install `openai-whisper` normally; PyTorch uses the Metal backend automatically.
- **Long files** — Whisper handles files of any length. A 2-hour podcast on `base` takes roughly 10–15 minutes on a modern CPU.

---

## License

[MIT](LICENSE) — free to use, modify, and distribute.

---

## Contributing

Issues and PRs welcome. If a file format isn't being picked up, or a language produces odd output, open an issue with details.
