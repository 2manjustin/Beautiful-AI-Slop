"""skin2.py views.. : brightest skin in out/VIEW.png, graded, on the exact skin pixels stage2.py found. Limit .79 = 95th percentile of the luminance"""
import sys, json, os; from PIL import Image; import numpy as np; H = os.path.dirname(os.path.abspath(__file__))
for v in sys.argv[1:]:
    a = np.asarray(Image.open(f"{H}/out/{v}.png").convert("RGB").resize((1080, 1920)), float) / 255
    for n, P in json.load(open(f"{H}/out/skin_{v}.json")).items():
        if len(P) < 25: continue
        P = np.array(P); l = a[P[:, 1], P[:, 0]] @ [.2126, .7152, .0722]; q = np.percentile(l, 95); print(f"{v:11s} {n:15s} {len(P):5d} points  p50 {np.percentile(l, 50):.2f}  p95 {q:.2f}  p99 {np.percentile(l, 99):.2f} {'OVER' if q > .79 else ''}")
