"""burn.py SHOT ... : how much of the picture the grade burns to pure white (graded minus raw), and how much brighter bright skin gets; every 6th frame"""
import sys, glob, os, numpy as np
from PIL import Image
F = f"D:/AI slop for claude/render_work/swarm/look4/E{os.environ.get('EP','ep03')[3]}_v3/finals/"
for c in sys.argv[1:]:
    R = []
    for g in sorted(glob.glob(F + c + "/graded/[0-9]*.png"))[::6]:
        r = np.asarray(Image.open(g.replace("graded", "final_raw")).convert("RGB").resize((270, 480), 0)).astype(int); a = np.asarray(Image.open(g).convert("RGB").resize((270, 480), 0)).astype(int)
        w = lambda x: 100 * (x.min(-1) >= 250).mean(); y = 100 * ((a[..., 0] >= 254) & (a[..., 1] >= 225) & (r[..., 1] < 215)).mean(); R.append((w(a) - w(r), y, int(os.path.basename(g)[:4])))
    if R: m = max(R, key=lambda x: x[0] + x[1]); print(f"{c:4} worst frame f{m[2]}: new pure white {m[0]:.2f} %, washed-out bright areas {m[1]:.2f} %", "<-- LOOK" if m[0] + m[1] > .5 else "ok")
