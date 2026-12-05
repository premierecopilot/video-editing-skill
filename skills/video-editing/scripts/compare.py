"""Compare an edit with the style profile of its genre.

    python compare.py MEASUREMENTS.json --genre reels-talking-head

MEASUREMENTS.json comes from analyze.py (and speech.py for speech). The profile is
assets/style-profiles/<genre>.json: median, p25 and p75 of each metric across videos that perform well.
Outside the p25 to p75 range: "too low" or "too high". A metric known from fewer than
3 videos is marked "(tentative)".
"""
import argparse
import json
from pathlib import Path

PROFILES = Path(__file__).resolve().parent.parent / "assets" / "style-profiles"
LABELS = {
    "cuts_per_min": "cuts/min", "transitions_per_min": "transitions/min", "shot_median_s": "median shot (s)",
    "longest_shot_s": "longest shot (s)", "cuts_first_3s": "cuts before 3 s", "first_cut_s": "first cut (s)",
    "share_jump": "jump cut share", "share_punch": "punch-in share", "punch_per_min": "punch-ins/min",
    "share_shots_moving": "moving shots", "lufs_i": "loudness (LUFS)", "true_peak": "true peak (dBTP)",
    "first_word_s": "first word (s)", "wpm": "words/min", "pauses_per_min": "pauses/min",
    "words_per_shot": "words per shot", "cuts_on_pause": "cuts in a pause", "hook_words": "words before 3 s",
    "mean_sat": "saturation", "mean_contrast": "contrast",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("measurements")
    ap.add_argument("--genre", required=True)
    a = ap.parse_args()
    f = PROFILES / f"{a.genre}.json"
    if not f.exists():
        raise SystemExit(f"no profile for {a.genre}: available genres = "
                         + ", ".join(sorted(p.stem for p in PROFILES.glob('*.json'))))
    prof = json.loads(f.read_text())["metrics"]
    mine = json.loads(Path(a.measurements).read_text()).get("metrics", {})
    print(f"Compared with the {a.genre} profile")
    print(f"{'metric':26} {'you':>8} {'target':>16}  verdict")
    for k, lab in LABELS.items():
        p, v = prof.get(k), mine.get(k)
        if not p or v is None:
            continue
        flag = "OK" if p["p25"] <= v <= p["p75"] else ("too low" if v < p["p25"] else "too high")
        print(f"{lab:26} {v:>8} {p['p25']:>7}–{p['p75']:<8} {flag}{' (tentative)' if p['n'] < 3 else ''}")


if __name__ == "__main__":
    main()
