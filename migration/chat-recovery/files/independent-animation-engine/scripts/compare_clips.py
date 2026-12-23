#!/usr/bin/env python3
"""Compare a recreation with its reference clip: measured camera motion curves + side-by-side video.

  python3 scripts/compare_clips.py REFERENCE.mp4 RECREATION.mp4 OUTDIR

Runs scripts/analyze_motion.py on both (same measurement for both), then writes
  OUTDIR/compare.json        timing + magnitude metrics (move start/end, final image scale, pan/tilt, curve correlation)
  OUTDIR/curves.png          cumulative zoom / pan / tilt over time, reference vs recreation
  OUTDIR/side_by_side.mp4    reference | recreation, same height, labelled, with the recreation's audio
Only image-space motion is compared; identity/continuity of the reference is deliberately NOT a target
(see references/motion-analysis/REPORT.md)."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def analyse(video, out):
    p = os.path.join(out, "analysis.json")
    if not os.path.exists(p):
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "analyze_motion.py"), video, out], check=True, capture_output=True)
    return json.load(open(p))


def curves(a):
    pf = a["per_frame_motion"]; fps = a["fps"]
    z = np.cumsum([f["zoom"] for f in pf]); x = np.cumsum([f["tx"] for f in pf]); y = np.cumsum([f["ty"] for f in pf])
    t = np.arange(len(pf)) / fps
    return t, z, x, y


def move_window(t, z):
    """first/last time the cumulative zoom passes 10% / 90% of its final change."""
    tot = z[-1] - z[0]
    if abs(tot) < 0.02: return None
    n = (z - z[0]) / tot
    return float(t[np.argmax(n >= 0.1)]), float(t[np.argmax(n >= 0.9)])


def main(ref, rec, out):
    os.makedirs(out, exist_ok=True)
    A = analyse(ref, os.path.join(out, "reference")); B = analyse(rec, os.path.join(out, "recreation"))
    ta, za, xa, ya = curves(A); tb, zb, xb, yb = curves(B)
    n = min(len(ta), len(tb))
    corr = lambda p, q: float(np.corrcoef(p[:n], q[:n])[0, 1]) if np.std(p[:n]) > 1e-6 and np.std(q[:n]) > 1e-6 else None
    M = dict(reference=ref, recreation=rec,
             reference_cuts=A["cut_frames"], recreation_cuts=B["cut_frames"],
             final_image_scale=dict(reference=round(math.exp(za[-1]), 3), recreation=round(math.exp(zb[-1]), 3)),
             final_pan_x=dict(reference=round(float(xa[-1]), 3), recreation=round(float(xb[-1]), 3)),
             final_tilt_y=dict(reference=round(float(ya[-1]), 3), recreation=round(float(yb[-1]), 3)),
             zoom_move_window_s=dict(reference=move_window(ta, za), recreation=move_window(tb, zb)),
             curve_correlation=dict(zoom=corr(za, zb), pan_x=corr(xa, xb), tilt_y=corr(ya, yb)),
             mean_subject_motion_px=dict(reference=round(float(np.mean([f["fg"] for f in A["per_frame_motion"]])), 2),
                                         recreation=round(float(np.mean([f["fg"] for f in B["per_frame_motion"]])), 2)))
    json.dump(M, open(os.path.join(out, "compare.json"), "w"), indent=1)
    # curves plot (PIL, no matplotlib needed)
    W, H, pad = 1200, 900, 60; im = Image.new("RGB", (W, H), "white"); D = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 18) if os.path.exists(FONT) else ImageFont.load_default()
    T = max(ta[-1], tb[-1])
    for k, (name, a, b) in enumerate((("cumulative zoom (log scale)", za, zb), ("cumulative pan x (frame widths)", xa, xb), ("cumulative tilt y (frame heights)", ya, yb))):
        y0 = pad + k * (H - pad) // 3; h = (H - pad) // 3 - 50
        lo, hi = min(a.min(), b.min(), 0), max(a.max(), b.max(), 0); hi = hi if hi - lo > 1e-3 else lo + 1e-3
        D.rectangle((pad, y0, W - 20, y0 + h), outline=(180, 180, 180)); D.text((pad + 6, y0 + 4), name, fill=(0, 0, 0), font=f)
        for s in range(int(T) + 1):
            xx = pad + (W - 20 - pad) * s / T; D.line((xx, y0 + h, xx, y0 + h + 5), fill=(0, 0, 0)); D.text((xx - 5, y0 + h + 6), str(s), fill=(0, 0, 0), font=f)
        for (tt, c, col) in ((ta, a, (200, 40, 40)), (tb, b, (30, 90, 200))):
            pts = [(pad + (W - 20 - pad) * tt[i] / T, y0 + h - (c[i] - lo) / (hi - lo) * h) for i in range(len(tt))]
            D.line(pts, fill=col, width=3)
    D.text((pad, 12), "red = reference (Higgsfield)   blue = recreation (engine)   x axis = seconds", fill=(0, 0, 0), font=f)
    im.save(os.path.join(out, "curves.png"))
    # side by side
    lab = lambda s: f"drawtext=fontfile={FONT}:text='{s}':x=12:y=12:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ref, "-i", rec, "-filter_complex",
                    f"[0:v]scale=-2:480,fps=24,{lab('REFERENCE (Higgsfield)')}[a];[1:v]scale=-2:480,fps=24,{lab('RECREATION (engine)')}[b];[a][b]hstack=inputs=2:shortest=1[v]",
                    "-map", "[v]", "-map", "1:a?", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                    os.path.join(out, "side_by_side.mp4")], check=True)
    print(json.dumps(M, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
