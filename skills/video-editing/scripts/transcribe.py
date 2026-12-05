"""Word-level transcription of an audio file through fal (ElevenLabs Scribe v2).

    python transcribe.py AUDIO [--out transcript.json] [--keyterm X ...]

Past 20 min (Scribe's limit), the audio is split into chunks at silences, transcribed
chunk by chunk, and stitched back together with the right timings.
Writes transcript.json next to the audio: {"text", "language_code", "words": [{text, start, end, type}]}
and prints only a summary, so the full transcript never goes through the conversation.

Key: the FAL_KEY environment variable.
Without a key, fall back on the fal MCP tools (upload_file, then run_model on
fal-ai/elevenlabs/speech-to-text/scribe-v2), and save the result to transcript.json.
The language is never forced: Scribe detects it, and a wrong forced language makes it translate.
"""
import argparse
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

import fal_client

MODEL = "fal-ai/elevenlabs/speech-to-text/scribe-v2"
MAX_CHUNK = 1080   # Scribe rejects anything over 1200 s: chunks of 18 min at most, cut at a silence


def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(path)], text=True))


def silences(path):
    """Midpoints of silences of at least 0.4 s: the only places to cut without breaking a word."""
    err = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-af", "silencedetect=n=-35dB:d=0.4",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return [(a + b) / 2 for a, b in zip(starts, ends)]


def chunk_bounds(path):
    total = duration(path)
    if total <= 1190:
        return [(0.0, total)]
    cuts, pos, mids = [], 0.0, silences(path)
    while total - pos > 1190:
        target = pos + MAX_CHUNK
        near = [m for m in mids if pos + 600 < m <= target]
        cut = max(near) if near else target
        cuts.append((pos, cut))
        pos = cut
    cuts.append((pos, total))
    return cuts


def transcribe_one(path, args):
    url = fal_client.upload_file(str(path))
    return fal_client.subscribe(MODEL, arguments={**args, "audio_url": url})


def load_key():
    if not os.getenv("FAL_KEY"):
        raise SystemExit("FAL_KEY not found: export FAL_KEY, or use the fal MCP tools instead.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--out")
    ap.add_argument("--keyterm", action="append", default=[], help="proper nouns to spell correctly")
    a = ap.parse_args()
    audio = Path(a.audio)
    out = Path(a.out) if a.out else audio.with_name("transcript.json")
    if out.exists():
        print(f"already transcribed: {out}")
        return
    load_key()
    args = {"diarize": True, "tag_audio_events": True}
    if a.keyterm:
        args["keyterms"] = a.keyterm[:100]
    bounds = chunk_bounds(audio)
    if len(bounds) == 1:
        res = transcribe_one(audio, args)
    else:
        # Chunks transcribed separately, then stitched back, timings shifted by each chunk's start.
        res = {"text": "", "words": [], "language_code": None, "chunks": len(bounds)}
        with tempfile.TemporaryDirectory() as tmp:
            for k, (s0, s1) in enumerate(bounds):
                part = Path(tmp) / f"part{k}.mp3"
                subprocess.check_call(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{s0:.3f}", "-to", f"{s1:.3f}",
                                       "-i", str(audio), "-c:a", "libmp3lame", "-b:a", "64k", str(part)])
                r = transcribe_one(part, args)
                for w in r.get("words", []):
                    w["start"] = round(w["start"] + s0, 3)
                    w["end"] = round(w["end"] + s0, 3)
                    if w.get("speaker_id"):
                        w["speaker_id"] = f"{w['speaker_id']}@{k}"   # speaker ids don't carry over from one chunk to the next
                    res["words"].append(w)
                res["text"] = (res["text"] + " " + r.get("text", "")).strip()
                res["language_code"] = res["language_code"] or r.get("language_code")
    out.write_text(json.dumps(res, ensure_ascii=False))
    words = [w for w in res.get("words", []) if w.get("type") == "word"]
    print(f"{out}: {len(words)} words, language {res.get('language_code')}, "
          f"{words[-1]['end'] if words else 0:.1f} s of speech")


if __name__ == "__main__":
    main()
