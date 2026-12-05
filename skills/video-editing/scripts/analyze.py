"""Measure how a video is edited: shots, cut types, camera motion, sound, color, contact sheets.

    python analyze.py VIDEO [--out DIR] [--transcript transcript.json]

Writes to DIR (the video's folder by default):
  measurements.json   every number (see "metrics": that is what feeds the style profiles)
  shots.json          the shot list, with cut type and motion
  sheet-hook.jpg      the first 3 seconds at 4 frames/s (hook analysis)
  sheet-NN.jpg        one frame per shot, captioned (number, time, duration, cut type, motion)
Prints a readable summary at the end.

Cut type at the start of each shot:
  hard   a new shot (different angle, different picture)
  jump   same framing, same scale: a cut inside one take that trims out a stretch
  punch  same angle, different scale: a punch-in (>8 %) or a punch-out
A shot shorter than 0.3 s counts as a transition (T), kept apart from real shots.
Motion within the shot: static, zoom_in, zoom_out, pan, handheld, anim (zoom > 40 %/s or
movement > 1 frame width/s: a graphic animation, not a camera). Measured with ORB feature matching.
Known limits: two graphic cards on the same background read as a jump cut, and a screen
scroll reads as a handheld camera. The contact sheets settle it.

The detector is built for social videos (talking head, b-roll, screen recordings): a slow
fade is not always caught as a cut, and a white flash can create a false one. The contact
sheets are there to check by eye.
"""
import argparse
import json
import math
import re
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W_SMALL = 160          # working width for detection
SAMPLE_MOTION = 0.25   # motion sampling step within a shot (s)
MIN_SHOT = 0.12        # below this, two cuts this close count as one (flash, black frame)
MICRO = 0.3            # a shorter shot is a transition frame (whip, glitch, flash), not a real shot


def ffprobe(path):
    j = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)], text=True))
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    num, den = (v.get("avg_frame_rate") or v.get("r_frame_rate") or "30/1").split("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 30.0
    return {
        "duration": float(j["format"]["duration"]), "width": int(v["width"]), "height": int(v["height"]),
        "fps": round(fps, 3), "has_audio": any(s["codec_type"] == "audio" for s in j["streams"]),
    }


def read_small_frames(path, width, height):
    """Every frame, downscaled, decoded by ffmpeg (OpenCV stopped halfway through some YouTube MP4s)."""
    h = int(round(height * W_SMALL / width / 2)) * 2
    proc = subprocess.Popen(["ffmpeg", "-loglevel", "fatal", "-i", str(path), "-vf", f"scale={W_SMALL}:{h}:flags=area",
                             "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    size = W_SMALL * h * 3
    grays, colors = [], []
    while True:
        buf = proc.stdout.read(size)
        if len(buf) < size:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(h, W_SMALL, 3)
        colors.append(fr)
        grays.append(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY))
    proc.wait()
    return grays, colors


def detect_cuts(grays, colors, fps):
    """A cut is a difference spike well above the local noise, or a sudden jump in the histogram."""
    n = len(grays)
    diff = np.zeros(n)
    hist_jump = np.zeros(n)
    prev_h = None
    for i in range(n):
        hsv = cv2.cvtColor(colors[i], cv2.COLOR_BGR2HSV)
        h = cv2.calcHist([hsv], [0, 1], None, [24, 16], [0, 180, 0, 256])
        cv2.normalize(h, h)
        if i:
            diff[i] = float(np.mean(cv2.absdiff(grays[i], grays[i - 1])))
            hist_jump[i] = 1 - cv2.compareHist(prev_h, h, cv2.HISTCMP_CORREL)
        prev_h = h
    cuts = []
    win = max(5, int(fps * 0.5))
    last = -10**9
    for i in range(1, n):
        local = diff[max(1, i - win):i]
        base = float(np.median(local)) if len(local) else 0.0
        is_cut = (diff[i] > max(9.0, 3.5 * base + 4.0)) or (hist_jump[i] > 0.45 and diff[i] > 6.0)
        # Before 0.2 s, a "change" is an intro effect (glitch, flash), not a cut.
        if is_cut and i / fps >= 0.2 and (i - last) / fps >= MIN_SHOT:
            cuts.append(i)
            last = i
    return cuts, diff


ORB = cv2.ORB_create(500)
BF = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)


def similarity(a, b):
    """Similarity transform between two frames: (scale, dx, dy, inlier ratio) or None."""
    ka, da = ORB.detectAndCompute(a, None)
    kb, db = ORB.detectAndCompute(b, None)
    if da is None or db is None or len(ka) < 12 or len(kb) < 12:
        return None
    m = BF.match(da, db)
    if len(m) < 12:
        return None
    pa = np.float32([ka[x.queryIdx].pt for x in m])
    pb = np.float32([kb[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=3.0)
    if M is None:
        return None
    s = math.hypot(M[0, 0], M[1, 0])
    return s, float(M[0, 2]), float(M[1, 2]), float(inl.sum()) / len(m), int(inl.sum())


def classify_cut(prev_last, next_first):
    r = similarity(prev_last, next_first)
    if not r or r[4] < 15 or r[3] < 0.35:
        return "hard", None
    s = r[0]
    if s > 1.08:
        return "punch", round(s, 3)
    if s < 0.92:
        return "punch", round(s, 3)
    return "jump", round(s, 3)


def shot_motion(grays, a, b, fps, width):
    """Cumulative zoom (%/s) and movement (frame widths/s) within the shot [a, b)."""
    step = max(1, int(round(fps * SAMPLE_MOTION)))
    idx = list(range(a, b, step))
    if len(idx) < 3:
        return {"kind": "static", "zoom_pct_s": 0.0, "pan_ws": 0.0}
    log_s, dx, jitter = 0.0, 0.0, []
    for i, j in zip(idx, idx[1:]):
        r = similarity(grays[i], grays[j])
        if not r:
            continue
        log_s += math.log(r[0])
        move = math.hypot(r[1], r[2]) / W_SMALL
        dx += r[1] / W_SMALL
        jitter.append(move)
    dur = (idx[-1] - idx[0]) / fps or 1
    zoom = (math.exp(log_s) - 1) * 100 / dur
    pan = abs(dx) / dur
    jit = float(np.mean(jitter)) if jitter else 0.0
    if abs(zoom) > 40 or pan > 1.0:
        kind = "anim"      # too fast for a camera: a graphic animation or an animated transition
    elif zoom > 1.5:
        kind = "zoom_in"
    elif zoom < -1.5:
        kind = "zoom_out"
    elif pan > 0.06:
        kind = "pan"
    elif jit > 0.008:
        kind = "handheld"
    else:
        kind = "static"
    return {"kind": kind, "zoom_pct_s": round(zoom, 2), "pan_ws": round(pan, 3)}


def shot_color(colors, a, b):
    sub = colors[a:b:max(1, (b - a) // 6)]
    hsv = np.concatenate([cv2.cvtColor(c, cv2.COLOR_BGR2HSV).reshape(-1, 3) for c in sub])
    lab = np.concatenate([cv2.cvtColor(c, cv2.COLOR_BGR2LAB).reshape(-1, 3) for c in sub])
    return {"sat": round(float(hsv[:, 1].mean()) / 255, 3), "bright": round(float(lab[:, 0].mean()) / 255, 3),
            "contrast": round(float(lab[:, 0].std()) / 255, 3),
            "warmth": round((float(lab[:, 2].mean()) - 128) / 128, 3)}


def loudness(path):
    p = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    tail = p.stderr[p.stderr.rfind("Summary:"):]
    def grab(key):
        m = re.search(key + r":\s+(-?[\d.]+)", tail)
        return float(m.group(1)) if m else None
    return {"lufs_i": grab("I"), "lra": grab("LRA"), "true_peak": grab("Peak")}


def grab_frame(path, t, width):
    cap = cv2.VideoCapture(str(path))
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, fr = cap.read()
    cap.release()
    if not ok:
        return None
    h = int(fr.shape[0] * width / fr.shape[1])
    return Image.fromarray(cv2.cvtColor(cv2.resize(fr, (width, h)), cv2.COLOR_BGR2RGB))


def font(size):
    for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def sheet(frames_labels, cols, path):
    tiles = [(im, lab) for im, lab in frames_labels if im is not None]
    if not tiles:
        return
    tw, th = tiles[0][0].size
    pad, lab_h = 6, 22
    rows = math.ceil(len(tiles) / cols)
    out = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + lab_h + pad) + pad), (18, 18, 18))
    d = ImageDraw.Draw(out)
    f = font(14)
    for k, (im, lab) in enumerate(tiles):
        x = pad + (k % cols) * (tw + pad)
        y = pad + (k // cols) * (th + lab_h + pad)
        out.paste(im.resize((tw, th)), (x, y + lab_h))
        d.text((x + 2, y + 3), lab, fill=(255, 220, 90), font=f)
    out.save(path, quality=85)


def pct(values, q):
    return round(float(np.percentile(values, q)), 3) if len(values) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out")
    ap.add_argument("--every", type=float, default=0,
                    help="screen recordings: extra contact sheets, one large frame every N seconds (readable screen)")
    a = ap.parse_args()
    video = Path(a.video)
    out = Path(a.out) if a.out else video.parent
    out.mkdir(parents=True, exist_ok=True)

    meta = ffprobe(video)
    grays, colors = read_small_frames(video, meta["width"], meta["height"])
    fps = meta["fps"]
    n = len(grays)
    expected = meta["duration"] * fps
    if n < 0.97 * expected:
        print(f"WARNING: read {n} frames out of ~{int(expected)} expected, the analysis only covers "
              f"{n / fps:.0f} s of {meta['duration']:.0f} s")
    cuts, _ = detect_cuts(grays, colors, fps)
    bounds = [0] + cuts + [n]

    shots = []
    for k in range(len(bounds) - 1):
        s, e = bounds[k], bounds[k + 1]
        if e - s < 1:
            continue
        cut_in, scale = ("start", None) if k == 0 else classify_cut(grays[s - 1], grays[s])
        shots.append({
            "i": len(shots) + 1, "start": round(s / fps, 3), "end": round(e / fps, 3),
            "dur": round((e - s) / fps, 3), "cut_in": cut_in, "cut_scale": scale,
            "motion": shot_motion(grays, s, e, fps, meta["width"]), "color": shot_color(colors, s, e),
        })

    dur = meta["duration"]
    for x in shots:
        x["micro"] = x["dur"] < MICRO
    real = [x for x in shots if not x["micro"]]
    durs = [x["dur"] for x in real]
    kinds = [x["cut_in"] for x in real[1:]]
    mot = [x["motion"]["kind"] for x in real]
    first3 = [x for x in shots[1:] if x["start"] < 3.0]
    aspect = meta["width"] / meta["height"]
    loud = loudness(video) if meta["has_audio"] else {}
    # Platform AAC often goes above 0 dBTP once decoded: true peak is only reliable on a master export.

    metrics = {
        "duration_s": round(dur, 2),
        "aspect": "9:16" if aspect < 0.7 else "1:1" if aspect < 1.2 else "16:9",
        "shots": len(real),
        "cuts_per_min": round(max(len(real) - 1, 0) / dur * 60, 2) if dur else None,
        "transitions_per_min": round(sum(x["micro"] for x in shots) / dur * 60, 2) if dur else None,
        "asl_s": round(float(np.mean(durs)), 3) if durs else None,
        "shot_p25_s": pct(durs, 25), "shot_median_s": pct(durs, 50), "shot_p75_s": pct(durs, 75),
        "longest_shot_s": round(max(durs), 2) if durs else None,
        "cuts_first_3s": len(first3),
        "first_cut_s": shots[1]["start"] if len(shots) > 1 else None,
        "share_hard": round(kinds.count("hard") / len(kinds), 3) if kinds else None,
        "share_jump": round(kinds.count("jump") / len(kinds), 3) if kinds else None,
        "share_punch": round(kinds.count("punch") / len(kinds), 3) if kinds else None,
        "punch_per_min": round(kinds.count("punch") / dur * 60, 2) if dur else None,
        "share_shots_moving": round(sum(k in ("zoom_in", "zoom_out", "pan") for k in mot) / len(mot), 3) if mot else None,
        "share_shots_zoom_in": round(mot.count("zoom_in") / len(mot), 3) if mot else None,
        "share_shots_anim": round(mot.count("anim") / len(mot), 3) if mot else None,
        "lufs_i": loud.get("lufs_i"), "lra": loud.get("lra"), "true_peak": loud.get("true_peak"),
        "mean_sat": round(float(np.mean([x["color"]["sat"] for x in real])), 3) if real else None,
        "mean_contrast": round(float(np.mean([x["color"]["contrast"] for x in real])), 3) if real else None,
        "mean_warmth": round(float(np.mean([x["color"]["warmth"] for x in real])), 3) if real else None,
    }

    # Contact sheets: the hook at 4 frames/s, then one frame from the middle of each shot.
    tw = 180 if aspect < 1 else 288
    hook = [(grab_frame(video, t / 4, tw), f"{t / 4:.2f}s") for t in range(0, 12) if t / 4 < dur]
    sheet(hook, 6, out / "sheet-hook.jpg")
    cols, per = (8, 32) if aspect < 1 else (5, 25)
    for old in out.glob("sheet-[0-9]*.jpg"):
        old.unlink()
    labels = []
    for x in shots:
        tag = {"start": "", "hard": "", "jump": " J", "punch": " P"}[x["cut_in"]] + (" T" if x["micro"] else "")
        mv = {"static": "", "zoom_in": " Z+", "zoom_out": " Z-", "pan": " pan", "handheld": " ~", "anim": " A"}[x["motion"]["kind"]]
        labels.append((x, f"#{x['i']} {x['start']:.1f}s {x['dur']:.1f}{tag}{mv}"))
    sheets = []
    for p in range(0, len(labels), per):
        chunk = labels[p:p + per]
        frames = [(grab_frame(video, (x["start"] + x["end"]) / 2, tw), lab) for x, lab in chunk]
        name = out / f"sheet-{p // per + 1:02d}.jpg"
        sheet(frames, cols, name)
        sheets.append(name.name)

    # Tutorials (screen recordings): few cuts, so few thumbnails. Add frames at a fixed interval,
    # large enough to read the software's panels and the values being set.
    for old in out.glob("screen-*.jpg"):
        old.unlink()
    if a.every:
        stw = 640 if aspect >= 1 else 360
        times = [t * a.every for t in range(int(dur // a.every) + 1)]
        for p in range(0, len(times), 12):
            frames = [(grab_frame(video, t, stw), f"{int(t // 60)}:{int(t % 60):02d}") for t in times[p:p + 12]]
            name = out / f"screen-{p // 12 + 1:02d}.jpg"
            sheet(frames, 3 if aspect >= 1 else 6, name)
            sheets.append(name.name)

    # Pacing over time: cuts per window (30 s under 3 min, 60 s beyond). A single overall figure hides
    # whether the video speeds up toward the end, slows down in the middle, and so on.
    step = 30 if dur < 180 else 60
    rhythm = [sum(1 for x in real[1:] if k * step <= x["start"] < (k + 1) * step) for k in range(int(dur // step) + 1)]

    result = {"video": str(video), "meta": meta, "metrics": metrics, "rhythm": {"step_s": step, "cuts": rhythm},
              "sheets": ["sheet-hook.jpg"] + sheets}
    (out / "measurements.json").write_text(json.dumps(result, indent=1))
    (out / "shots.json").write_text(json.dumps(shots, indent=1))

    m = metrics
    print(f"{m['duration_s']} s, {m['aspect']}, {m['shots']} shots, {m['cuts_per_min']} cuts/min "
          f"+ {m['transitions_per_min']} transitions/min, "
          f"median shot {m['shot_median_s']} s, longest {m['longest_shot_s']} s")
    print(f"Hook: {m['cuts_first_3s']} cuts before 3 s, first at {m['first_cut_s']} s")
    print(f"Cuts: hard {m['share_hard']}, jump {m['share_jump']}, punch {m['share_punch']} "
          f"({m['punch_per_min']}/min); moving shots {m['share_shots_moving']}")
    print(f"Pacing (cuts per {step} s): {' '.join(map(str, rhythm))}")
    print(f"Sound: {m['lufs_i']} LUFS, LRA {m['lra']}, true peak {m['true_peak']} dBTP")
    print("Contact sheets:", ", ".join(str(out / s) for s in result["sheets"]))


if __name__ == "__main__":
    main()
