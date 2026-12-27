"""cool_school.py FILM_ROOT SHOT ... : the school gets cool blue-grey light (guide of December 26, 2026: restaurant warm, school cool). Works on FILM_ROOT/SHOT/graded, keeps the warm pictures in graded_warm and always starts from them. Pure red and skin keep more of their colour."""
import numpy as np, os, subprocess, sys; KEEP = float(os.environ.get("KEEP", .6))
from concurrent.futures import ThreadPoolExecutor
root, shots = sys.argv[1], sys.argv[2:]; N = 33; g = np.linspace(0, 1, N, dtype="f4"); B, G, R = np.meshgrid(g, g, g, indexing="ij"); x = np.stack([R, G, B], -1).reshape(-1, 3); w = np.array([.299, .587, .114], "f4")
y = x * np.array([.80, .97, 1.36], "f4"); y *= ((x @ w) / (y @ w + 1e-4))[:, None]; mx, mn = x.max(1), x.min(1); sat = (mx - mn) / (mx + 1e-4); keep = np.clip((sat - .45) / .25, 0, 1) * (x[:, 0] == mx) * KEEP; y = np.clip(y * (1 - keep[:, None]) + x * keep[:, None], 0, 1)
cube = f"{root}/cool.cube"; open(cube, "w").write(f"LUT_3D_SIZE {N}\n" + "\n".join("%.5f %.5f %.5f" % tuple(r) for r in y) + "\n")
def one(s):
    d = f"{root}/{s}"; old, new = d + "/graded_warm", d + "/graded"
    if not os.path.isdir(old): os.rename(new, old)
    os.makedirs(new, exist_ok=True); [os.remove(f"{new}/{f}") for f in os.listdir(new)]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-start_number", "1", "-i", old + "/%04d.png", "-vf", f"format=gbrp,lut3d={cube}:interp=tetrahedral,format=rgb24", "-start_number", "1", "-compression_level", "1", new + "/%04d.png"], check=True); assert len(os.listdir(new)) == len(os.listdir(old)), s; print(s, len(os.listdir(new)), flush=True)
list(ThreadPoolExecutor(3).map(one, shots))
