"""Build the evidence pack for one uploaded clip, using ffmpeg alone.

The layout and the timing rule are those of docs/EVIDENCE_PACK.md. The frames are
taken as in build_packs.py. The transcript comes from the same Whisper "small"
model, run by ffmpeg's own whisper filter instead of the Python package. That
package needs torch, which Windows security can block.

The filter gives no confidence figures, so clean() drops doubtful lines by their
text. A transcript that could not be made is an error, never an empty transcript.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.request
import zlib
from pathlib import Path

MODEL_URL = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin"
MODEL = Path.home() / ".cache" / "whisper" / "ggml-small.bin"
FRAME_INTERVAL_S = 2


class PackError(Exception):
    """The pack could not be built. The message is written for the person using the page."""


def run(command, problem, **options):
    """Run a command and return its output."""
    try:
        done = subprocess.run([str(c) for c in command], stdin=subprocess.DEVNULL, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", **options)
    except OSError as e:  # not found, or blocked by Windows security
        raise PackError(f"{problem} {Path(command[0]).name} could not be started: {e}") from e
    if done.returncode:
        print(done.stderr, file=sys.stderr)
        raise PackError(f"{problem} The terminal shows the details.")
    return done.stdout


def can_transcribe():
    """Whether the installed ffmpeg has the whisper filter (ffmpeg 8 or later, full build)."""
    return bool(re.search(r"\bwhisper\b", run(["ffmpeg", "-hide_banner", "-filters"],
                                              "ffmpeg does not work on this computer.")))


def probe(video):
    """Length in seconds, and whether the clip has sound."""
    problem = "This file could not be read as a video."
    info = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration",
                           "-of", "json", video], problem))
    kinds = {s.get("codec_type") for s in info.get("streams", [])}
    if "video" not in kinds or "duration" not in info.get("format", {}):
        raise PackError(problem)
    return float(info["format"]["duration"]), "audio" in kinds


def take_frames(video, folder, clip_id, duration):
    (folder / "frames").mkdir(parents=True, exist_ok=True)
    frames = []
    for t in range(0, int(duration) + 1, FRAME_INTERVAL_S):
        if t >= duration:
            break
        name = f"frames/frame_{t:07.2f}s.jpg"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-q:v", "3",
             folder / name], "The frames could not be taken from this video.")
        if (folder / name).exists():
            frames.append({"clip_id": clip_id, "t": float(t), "file": name})
    if not frames:
        raise PackError("The frames could not be taken from this video.")
    return frames


def get_model():
    """Download the speech model once, about 466 MB."""
    if MODEL.exists():
        return
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    part = MODEL.with_suffix(f".{os.getpid()}.part")
    try:
        with urllib.request.urlopen(MODEL_URL, timeout=60) as reply, open(part, "wb") as f:
            shutil.copyfileobj(reply, f)
            size = reply.headers.get("Content-Length")
        if size and part.stat().st_size != int(size):
            raise OSError("the download stopped early")
        part.replace(MODEL)
    except OSError as e:
        raise PackError(f"The speech model could not be downloaded, so there is no transcript. {e}") from e
    finally:
        part.unlink(missing_ok=True)


def is_note(text):
    """Whether a line only describes a sound, such as "(dramatic music)"."""
    spoken = re.sub(r"\[[^\]]*\]|\([^)]*\)|\*[^*]*\*|[♪♫]", "", text)
    return "\ufffd" not in text and not any(c.isalnum() for c in spoken)


def is_broken(text):
    """Whether a line looks invented: broken characters, stray foreign letters in Latin text, or a loop."""
    letters = [c for c in text if unicodedata.category(c)[0] in "LM"]
    latin = [c for c in letters if unicodedata.name(c, "").startswith(("LATIN", "COMBINING", "MODIFIER"))]
    raw = text.encode()
    return ("\ufffd" in text or len(letters) / 2 < len(latin) < len(letters)
            or len(raw) / len(zlib.compress(raw)) > 2.4)


def clean(lines, clip_id, duration):
    """Turn the filter's lines (milliseconds) into transcript lines, without the doubtful ones."""
    lines = [{**line, "text": line["text"].strip()} for line in lines]
    lines = [line for line in lines if not is_note(line["text"])]
    texts = [line["text"] for line in lines]
    broken = [is_broken(text) or any(texts[j:j + 3] == [text] * 3 for j in range(max(0, i - 2), i + 1))
              for i, text in enumerate(texts)]
    if sum(broken) > len(lines) / 4:  # Whisper lost its way, so its other lines can't be trusted either
        return []
    segments, last = [], 0.0
    for line, bad in zip(lines, broken):
        start = max(round(line["start"] / 1000, 2), last)
        end = min(round(line["end"] / 1000, 2), round(duration, 2))
        if bad or end <= start:
            continue
        segments.append({"clip_id": clip_id, "start": start, "end": end, "text": line["text"]})
        last = end
    return segments


def transcribe(video, clip_id, duration):
    """Timed speech, and the language Whisper heard (None when ffmpeg does not say)."""
    get_model()
    # Run in the model's folder: a Windows path such as C:\... would need escaping inside a filter.
    # The queue holds the whole clip, so that no sentence is cut between two pieces.
    speech = ("aresample=16000,whisper=model={}:language=auto:queue=3600:use_gpu=false"
              ":format=json:destination=-").format(MODEL.name)
    out = run(["ffmpeg", "-v", "error", "-i", Path(video).resolve(), "-vn", "-af", speech, "-f", "null", "-"],
              "The transcript could not be made.", cwd=MODEL.parent)
    try:
        lines = [json.loads(line) for line in out.splitlines() if line.strip()]
    except ValueError as e:
        raise PackError("The transcript could not be read.") from e
    language = lines[0].get("language") if lines else None
    return clean(lines, clip_id, duration), language


def build_pack(video, clip_id, packs):
    """Write packs/<clip_id>/ and return what pack.json holds."""
    video, folder = Path(video), Path(packs) / clip_id
    duration, has_sound = probe(video)
    frames = take_frames(video, folder, clip_id, duration)
    segments, language = transcribe(video, clip_id, duration) if has_sound else ([], None)

    for name, rows in (("frames.jsonl", frames), ("transcript.jsonl", segments)):
        (folder / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    info = {"clip_id": clip_id, "source_file": video.name, "duration_s": round(duration, 2),
            "time_origin": "start of source_file", "source_offset_s": None, "source_cut_end_s": None,
            "frame_interval_s": FRAME_INTERVAL_S, "language": language, "has_sound": has_sound,
            "frames": len(frames), "segments": len(segments)}
    # Written last: decide_upload.py takes a folder without pack.json as no pack at all.
    (folder / "pack.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    return info
