"""after14.py EP [FOLDER] : the last touches on finished (graded) pictures, once, after post11.py. FOLDER = graded (default) or graded_test. Originals stay in FOLDER_plain.
ep14 b3 the walls wave (warp14.py) | ep14 g3 Leo blacks out: the picture sinks to dark | ep15 h3 the evening sun: warm, then dusk"""
import glob, os, shutil, subprocess, sys
import numpy as np; from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/lib"); import manifest as M
def each(src, out, fn):
    F = sorted(glob.glob(src + "/[0-9]*.png")); os.makedirs(out, exist_ok=True)
    for i, p in enumerate(F): Image.fromarray(np.clip(fn(np.asarray(Image.open(p).convert("RGB"), np.float32), i / 30, len(F) / 30) + .5, 0, 255).astype(np.uint8)).save(f"{out}/{os.path.basename(p)}", compress_level=1)
def smooth(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def blackout(a, t, n):      # a slow blink, then dark; ends at 6 % so the cut to the morning is a jump
    k = smooth((t - .45 * n) / (.5 * n)) * .94; h, w = a.shape[:2]; y, x = np.ogrid[0:h, 0:w]; r = np.sqrt(((x / w - .5) / .75) ** 2 + ((y / h - .5) / .75) ** 2); return a * np.clip(1 - k * (1 + .5 * r), 0, 1)[..., None]
def sunset(sun):
    def f(a, t, n): k = smooth((t - sun) / .5); d = smooth((t - sun - .55) / .5); w = 1 + k * (np.array([1.10, .86, .62], np.float32) - 1); return a * w * (1 - .45 * d) + d * np.array([4, 3, 12], np.float32)
    return f
if __name__ == "__main__":
    ep = sys.argv[1]; sub = sys.argv[2] if len(sys.argv) > 2 else "graded"; E = M.Episode(ep)
    for s in dict(ep14=["b3", "g3"], ep15=["h3"])[ep]:
        d = f"/tmp/e{ep[2:]}/film/{s}/{sub}"; keep = d + "_plain"
        if not os.path.isdir(d): print("missing", s); continue
        if not os.path.isdir(keep): shutil.copytree(d, keep)
        if s == "b3": subprocess.run([sys.executable, H + "/warp14.py", keep, d, "1.5"], check=True)
        else: each(keep, d, blackout if s == "g3" else sunset(E.shot[s]["beats"]["sun"]))
        print("done", ep, s)
