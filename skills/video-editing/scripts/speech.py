"""Speech measurements, cross-checked against the shots: speaking rate, pauses, spoken hook, cuts timed to the voice.

    python speech.py SOURCE_DIR

Reads transcript.json (Scribe: words[] with start/end/type) and, if present, shots.json.
Adds a "speech" block to measurements.json and prints a summary.

What it measures, and why:
  first_word_s        delay before the first word: a Reel that opens on silence loses the thumb
  wpm                 words per minute of video (pace as perceived after the edit)
  pauses_per_min      pauses > 0.3 s still left in: a tight edit leaves almost none
  max_pause_s         the longest pause kept
  words_per_shot      how many words fit in one shot: the real pace of the cutting
  cuts_on_pause       share of cuts placed in a pause or at the end of a word (clean edit)
                      versus cuts that land mid-word (a deliberate effect, or a sloppy cut)
  hook_words          number of words spoken before 3 s
"""
import json
import sys
from pathlib import Path

PAUSE = 0.3


def main():
    src = Path(sys.argv[1])
    tr = json.loads((src / "transcript.json").read_text())
    words = [w for w in tr.get("words", []) if w.get("type") == "word"]
    meas_p = src / "measurements.json"
    meas = json.loads(meas_p.read_text()) if meas_p.exists() else {"metrics": {}}
    dur = meas.get("meta", {}).get("duration") or (words[-1]["end"] if words else 0)
    if not words:
        print("no words: a video with no speech (music only, pure visual edit)")
        meas["speech"] = {"has_speech": False}
        meas_p.write_text(json.dumps(meas, indent=1))
        return

    gaps = [(a["end"], b["start"]) for a, b in zip(words, words[1:]) if b["start"] - a["end"] > PAUSE]
    speech = {
        "has_speech": True,
        "language": tr.get("language_code"),
        "first_word_s": round(words[0]["start"], 2),
        "wpm": round(len(words) / dur * 60, 1) if dur else None,
        "pauses_per_min": round(len(gaps) / dur * 60, 2) if dur else None,
        "max_pause_s": round(max((b - a for a, b in gaps), default=0), 2),
        "hook_words": sum(1 for w in words if w["start"] < 3.0),
        "speech_ratio": round(sum(w["end"] - w["start"] for w in words) / dur, 3) if dur else None,
    }

    shots_p = src / "shots.json"
    if shots_p.exists():
        shots = [s for s in json.loads(shots_p.read_text()) if not s.get("micro")]
        cuts = [s["start"] for s in shots[1:]]
        mid_word = 0
        for t in cuts:
            if any(w["start"] + 0.04 < t < w["end"] - 0.04 for w in words):
                mid_word += 1
        speech["cuts_on_pause"] = round(1 - mid_word / len(cuts), 3) if cuts else None
        speech["words_per_shot"] = round(len(words) / len(shots), 2) if shots else None

    meas["speech"] = speech
    for k in ("first_word_s", "wpm", "pauses_per_min", "max_pause_s", "hook_words",
              "words_per_shot", "cuts_on_pause", "speech_ratio"):
        if speech.get(k) is not None:
            meas.setdefault("metrics", {})[k] = speech[k]
    meas_p.write_text(json.dumps(meas, indent=1))
    s = speech
    print(f"Speech ({s['language']}): first word at {s['first_word_s']} s, {s['wpm']} words/min, "
          f"{s['hook_words']} words before 3 s, {s['pauses_per_min']} pauses/min (max {s['max_pause_s']} s)")
    if "words_per_shot" in s:
        print(f"Cutting: {s['words_per_shot']} words per shot, {s['cuts_on_pause']} of cuts land in a pause")


if __name__ == "__main__":
    main()
