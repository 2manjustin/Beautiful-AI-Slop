"""flash_check.py FOLDER_OR_FILM [--fps 24] : counts flashes, for police lights, lightning, panels and hard light changes.
One flash = a pair of opposite brightness changes (at least .10 relative luminance, darker side under .80), or of strong red, in at least a quarter of the picture at the same time.
More than 3 in any one second = FAIL. More than 3 at 10 % of the picture = a warning. This is a home-made version of the broadcast rule, not a certified test.
Same counting as originals/flash5.py; new: any picture shape, films, exit code (0 OK, 1 fail)."""
import sys, glob, argparse, subprocess, os
import numpy as np
from PIL import Image
P = argparse.ArgumentParser(); P.add_argument("src"); P.add_argument("--fps", type=int, default=24)
def load(src):
    if os.path.isdir(src):
        F = [f for f in sorted(glob.glob(src + "/*.png") + glob.glob(src + "/*.jpg")) if "raw" not in os.path.basename(f)]; F or sys.exit("no pictures found")
        s = Image.open(F[0]).size; wh = (216, 384) if s[1] >= s[0] else (384, 216); return np.stack([np.asarray(Image.open(f).convert("RGB").resize(wh, Image.LANCZOS), float) / 255 for f in F])
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")
    if len(r) < 2: print("FLASHES FAIL: this film cannot be opened"); sys.exit(1)
    w, h = (216, 384) if int(r[1]) >= int(r[0]) else (384, 216)
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={w}:{h}", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; return np.frombuffer(b, np.uint8).reshape(-1, h, w, 3) / 255.
def events(M, th, dark):
    E = np.zeros(M.shape, int)
    for k in range(M.shape[1]):
        x = M[:, k]; lo = hi = x[0]; d = 0
        for i, v in enumerate(x):
            if d >= 0 and (hi := max(hi, v)) - v >= th and v < dark: E[i, k] = -1; d = -1; lo = v; continue
            if d <= 0 and v - (lo := min(lo, v)) >= th and lo < dark: E[i, k] = 1; d = 1; hi = v
            if d == 0: hi = max(hi, v); lo = min(lo, v)
    return E
def count(E, share, fps):
    s = []; st = 0
    for i in range(len(E)):
        w = E[max(st, i - 2):i + 1]
        for sg in (1, -1):
            if (w == sg).any(0).mean() >= share and (not s or s[-1][1] != sg): s.append((i, sg)); st = i + 1; break
    return max(sum(a <= i < a + fps for i, _ in s) / 2 for a in range(max(1, len(E) - fps + 1)))
def check(src, fps=24):
    A = load(src); lin = np.where(A <= .04045, A / 12.92, ((A + .055) / 1.055) ** 2.4); L = lin @ np.array([.2126, .7152, .0722]); red = np.maximum(0, (lin[..., 0] - lin[..., 1] - lin[..., 2]) * 320) * (lin[..., 0] / np.maximum(lin.sum(-1), 1e-3) >= .8)
    g = lambda M: M.reshape(len(M), M.shape[1] // 8, 8, M.shape[2] // 8, 8).mean((2, 4)).reshape(len(M), -1); r = {}
    for n, E in (("brightness", events(g(L), .10, .80)), ("red", events(g(red), 20, 1e9))): r[n] = [count(E, q, fps) for q in (.25, .10)]
    return r, len(A)
if __name__ == "__main__":
    a = P.parse_args(); r, n = check(a.src, a.fps); big = max(v[0] for v in r.values()); little = max(v[1] for v in r.values())
    for k, v in r.items(): print(f"  {k}: most flashes in one second: {v[0]} (a quarter of the picture), {v[1]} (a tenth)")
    if little > 3 >= big: print("  look   more than 3 in a smaller part of the picture: slow the light down if you can")
    print(f"FLASHES {'FAIL' if big > 3 else 'OK'}: {n} frames, limit 3 in any second"); sys.exit(1 if big > 3 else 0)
