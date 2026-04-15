#!/usr/bin/env python3
"""
whisper-batch-transcriber
-------------------------
Transcribe any folder of audio or video files to clean text using
OpenAI Whisper — runs 100% locally, no API key, no cost, no data
sent anywhere. Supports 99 languages and every common audio/video format.

Install once:
  pip install openai-whisper
  brew install ffmpeg        # macOS
  sudo apt install ffmpeg    # Linux

Usage:
  # Transcribe all files in a folder (outputs to transcripts/ subfolder):
  python3 transcribe.py --source /path/to/audio-files

  # Use a larger, more accurate model:
  python3 transcribe.py --source /path/to/audio-files --model medium

  # Specify language for faster, more accurate results:
  python3 transcribe.py --source /path/to/audio-files --language en

  # Output as SRT subtitles instead of plain text:
  python3 transcribe.py --source /path/to/audio-files --format srt

  # Skip files that have already been transcribed:
  python3 transcribe.py --source /path/to/audio-files --skip-existing
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

AUDIO_VIDEO_EXTENSIONS = {
    ".mp3", ".mp4", ".wav", ".m4a", ".aac", ".ogg", ".flac",
    ".mkv", ".avi", ".mov", ".wmv", ".webm", ".ts", ".m4v",
    ".wma", ".opus", ".aiff", ".aif", ".ra", ".amr",
}

MODEL_SIZES = ["tiny", "base", "small", "medium", "large", "turbo"]

OUTPUT_FORMATS = ["txt", "srt", "vtt", "tsv", "json"]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def collect_files(source: Path) -> list[Path]:
    """Return all audio/video files under source, sorted by name."""
    return sorted(
        f for f in source.rglob("*")
        if f.is_file() and f.suffix.lower() in AUDIO_VIDEO_EXTENSIONS
    )


def format_duration(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h}h {m}m {s}s" if h else f"{m}m {s}s" if m else f"{s}s"


def write_txt(result: dict, dest: Path) -> None:
    """Write Whisper result as a single clean paragraph."""
    text = result.get("text", "").strip()
    dest.write_text(text + "\n", encoding="utf-8")


def write_srt(result: dict, dest: Path) -> None:
    """Write Whisper result as an SRT subtitle file."""
    segments = result.get("segments", [])
    lines = []
    for i, seg in enumerate(segments, start=1):
        start = _srt_time(seg["start"])
        end   = _srt_time(seg["end"])
        lines.append(f"{i}\n{start} --> {end}\n{seg['text'].strip()}\n")
    dest.write_text("\n".join(lines), encoding="utf-8")


def write_vtt(result: dict, dest: Path) -> None:
    """Write Whisper result as a WebVTT file."""
    segments = result.get("segments", [])
    lines = ["WEBVTT\n"]
    for seg in segments:
        start = _vtt_time(seg["start"])
        end   = _vtt_time(seg["end"])
        lines.append(f"{start} --> {end}\n{seg['text'].strip()}\n")
    dest.write_text("\n".join(lines), encoding="utf-8")


def write_tsv(result: dict, dest: Path) -> None:
    """Write Whisper result as TSV (start_ms, end_ms, text)."""
    segments = result.get("segments", [])
    lines = ["start_ms\tend_ms\ttext"]
    for seg in segments:
        start_ms = int(seg["start"] * 1000)
        end_ms   = int(seg["end"]   * 1000)
        text = seg["text"].strip().replace("\t", " ")
        lines.append(f"{start_ms}\t{end_ms}\t{text}")
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json(result: dict, dest: Path) -> None:
    import json
    dest.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


WRITERS = {
    "txt":  write_txt,
    "srt":  write_srt,
    "vtt":  write_vtt,
    "tsv":  write_tsv,
    "json": write_json,
}


def _srt_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int(round((seconds % 1) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _vtt_time(seconds: float) -> str:
    return _srt_time(seconds).replace(",", ".")


# ---------------------------------------------------------------------------
# Core
# ---------------------------------------------------------------------------

def transcribe_all(
    files: list[Path],
    output_dir: Path,
    model_name: str,
    language: str | None,
    output_format: str,
    skip_existing: bool,
    verbose: bool,
) -> None:
    try:
        import whisper
    except ImportError:
        sys.exit(
            "\nError: openai-whisper is not installed.\n"
            "Run:  pip install openai-whisper\n"
            "Also make sure ffmpeg is installed:\n"
            "  macOS:  brew install ffmpeg\n"
            "  Linux:  sudo apt install ffmpeg\n"
        )

    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\nLoading Whisper model: {model_name}...")
    model = whisper.load_model(model_name)
    print(f"Model loaded. Starting transcription of {len(files)} file(s).\n")

    total_start = time.time()
    succeeded, skipped, failed = 0, 0, 0

    for idx, src in enumerate(files, start=1):
        dest = output_dir / f"{src.stem}.{output_format}"

        prefix = f"[{idx}/{len(files)}]"

        if skip_existing and dest.exists():
            print(f"{prefix} SKIP (already exists): {src.name}")
            skipped += 1
            continue

        print(f"{prefix} Transcribing: {src.name}")
        file_start = time.time()

        try:
            options: dict = {}
            if language:
                options["language"] = language

            result = model.transcribe(str(src), verbose=verbose, **options)

            writer = WRITERS[output_format]
            writer(result, dest)

            elapsed = time.time() - file_start
            lang_detected = result.get("language", "?")
            print(f"      -> {dest.name}  ({format_duration(elapsed)}, lang: {lang_detected})")
            succeeded += 1

        except Exception as e:  # noqa: BLE001
            print(f"      ERROR: {e}", file=sys.stderr)
            failed += 1

    total_elapsed = time.time() - total_start
    print(f"\n{'='*50}")
    print(f"Done in {format_duration(total_elapsed)}")
    print(f"  Transcribed : {succeeded}")
    print(f"  Skipped     : {skipped}")
    print(f"  Failed      : {failed}")
    print(f"  Output dir  : {output_dir}\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="transcribe",
        description=(
            "Batch-transcribe audio/video files to text using "
            "OpenAI Whisper (100% local, no API key required)."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument(
        "--source", "-s",
        required=True,
        help="Folder containing audio/video files to transcribe.",
    )
    p.add_argument(
        "--output", "-o",
        default=None,
        help=(
            "Folder to write transcripts into. "
            "Defaults to a 'transcripts/' subfolder inside --source."
        ),
    )
    p.add_argument(
        "--model", "-m",
        default="base",
        choices=MODEL_SIZES,
        help=(
            "Whisper model size. Larger = more accurate but slower and needs more RAM. "
            "tiny: fastest, lowest accuracy. "
            "base: good balance (default). "
            "small/medium: better accuracy. "
            "large/turbo: best accuracy, needs a capable GPU or patience. "
            "(default: base)"
        ),
    )
    p.add_argument(
        "--language", "-l",
        default=None,
        help=(
            "Language hint (e.g. 'en', 'es', 'fr', 'ja'). "
            "Skips auto-detection for faster, more accurate results. "
            "Leave blank to auto-detect."
        ),
    )
    p.add_argument(
        "--format", "-f",
        default="txt",
        choices=OUTPUT_FORMATS,
        dest="output_format",
        help="Output format: txt (default), srt, vtt, tsv, or json.",
    )
    p.add_argument(
        "--skip-existing",
        action="store_true",
        default=False,
        help="Skip files that already have a transcript in the output folder.",
    )
    p.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Print Whisper's segment-level output as it transcribes.",
    )
    return p


def main() -> None:
    args = build_parser().parse_args()

    source = Path(args.source).expanduser().resolve()
    if not source.is_dir():
        sys.exit(f"Error: --source '{source}' is not a directory.")

    output_dir = (
        Path(args.output).expanduser().resolve()
        if args.output
        else source / "transcripts"
    )

    files = collect_files(source)
    if not files:
        sys.exit(f"No audio/video files found in: {source}")

    print(f"Source       : {source}")
    print(f"Output       : {output_dir}")
    print(f"Model        : {args.model}")
    print(f"Language     : {args.language or 'auto-detect'}")
    print(f"Format       : {args.output_format}")
    print(f"Skip existing: {args.skip_existing}")
    print(f"Files found  : {len(files)}")

    transcribe_all(
        files=files,
        output_dir=output_dir,
        model_name=args.model,
        language=args.language,
        output_format=args.output_format,
        skip_existing=args.skip_existing,
        verbose=args.verbose,
    )


if __name__ == "__main__":
    main()
