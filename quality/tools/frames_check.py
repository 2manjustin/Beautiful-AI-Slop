"""frames_check.py FOLDER_OR_FILM [--shots 48,53,57] [--size 1080x1920] [--json OUT]
Looks at every frame of one shot (folder of numbered pictures) or of a whole film and stops on:
unreadable, missing, wrong size, black, empty or magenta frames; a frame unlike both neighbours; a frame shown twice; a cut nobody planned.
--shots = length of each shot in frames: the cuts at those places are planned. Without it a folder counts as ONE shot, and cuts in a film are only listed.
Exit code 0 = OK, 1 = fault found. Method and limits taken from render_farm3/final3.py (finish) and originals/second_reviewer_check.py."""
import sys, os, re, glob, json, argparse, subprocess
import numpy as np
from PIL import Image
P = argparse.ArgumentParser(); P.add_argument("src"); P.add_argument("--shots"); P.add_argument("--size"); P.add_argument("--json")
def pictures(d):
    """number -> small picture (or the reason why not), size"""
    F = {}
    for p in sorted(glob.glob(d + "/*")):
        m = re.search(r"(\d+)\.(png|jpg|jpeg)$", p, re.I)
        if m: F[int(m[1])] = p
    o = {}
    for f, p in F.items():
        try: im = Image.open(p); im.load(); s = im.size; o[f] = (np.asarray(im.convert("RGB").resize(small(s), Image.BOX), np.float32), s)
        except Exception as e: o[f] = (None, type(e).__name__)
    return o
def small(s): return (270, 480) if s[1] >= s[0] else (480, 270)
def film(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(",")
    if len(r) < 2: print("  FAULT   this film cannot be opened: broken or only half written"); print("FRAMES FAIL: 0 frames"); sys.exit(1)
    s = (int(r[0]), int(r[1])); w, h = small(s); q = subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale={w}:{h}:flags=area", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); o = {}
    while len(b := q.stdout.read(w * h * 3)) == w * h * 3: o[len(o) + 1] = (np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(np.float32), s)
    if q.wait(): sys.exit("ffmpeg could not read the whole film")
    return o
def check(src, shots=None, size=None):
    is_dir = os.path.isdir(src); A = pictures(src) if is_dir else film(src); bad = []; note = []
    if not A: return ["no frames found"], [], 0
    n = sorted(A); miss = sorted(set(range(n[0], n[-1] + 1)) - set(n)); miss and bad.append(f"missing frames {miss[:20]}"); T = {}; L = {}; want = tuple(map(int, size.split("x"))) if size else next((s for x, s in A.values() if x is not None), None)
    for f in n:
        x, s = A[f]
        if x is None: bad.append(f"frame {f}: cannot be read ({s})"); continue
        if s != want: bad.append(f"frame {f}: size {s}, wanted {want}")
        if x.mean() < 15: bad.append(f"frame {f}: black")
        elif x.std() < 8: bad.append(f"frame {f}: empty (one flat colour)")
        if ((x[..., 0] > 200) & (x[..., 2] > 200) & (x[..., 1] < 60)).mean() > .0015: bad.append(f"frame {f}: magenta area (a picture file is missing in the scene)")
        h, w = x.shape[:2]; t = 30; T[f] = x[:h // t * t, :w // t * t].reshape(h // t, t, w // t, t, 3).mean((1, 3)); L[f] = x.mean(-1)
    mv = lambda a, b: float(np.median(abs(T[a] - T[b]).max(-1))); ok = [f for f in n if f in T and f - 1 in T and T[f].shape == T[f - 1].shape]; D = {f: mv(f, f - 1) for f in ok}; fine = {f: float(abs(L[f] - L[f - 1]).mean()) for f in ok}
    near = lambda X, f, k: [X[g] for g in range(f - k, f + k + 1) if g in X and g != f]
    cuts = [f for f in ok if D[f] > 6 and D[f] > 5 * np.median(near(D, f, 6) or [0])]; plan = []
    if shots: c = n[0]; plan = [c := c + k for k in shots]; end = plan.pop(); end != n[-1] + 1 and bad.append(f"{n[-1] - n[0] + 1} frames, the shot list adds up to {end - n[0]}")
    odd = [f for f in ok if f + 1 in D and f not in plan and f + 1 not in plan and min(D[f], D[f + 1]) > 2 + 3 * mv(f - 1, f + 1)]; odd and bad.append(f"frames unlike both neighbours {odd}")
    extra = [f for f in cuts if f not in plan and f not in odd and f - 1 not in odd]
    if extra: (bad if shots or is_dir else note).append(f"cut or hard jump at frames {extra}" + ("" if shots or is_dir else " (no --shots given: compare with the plan)"))
    twice = [f for f in ok if f not in plan and len(q := near(fine, f, 4)) >= 4 and fine[f] < .02 and np.median(q) > .1]; twice and bad.append(f"frame shown twice {twice}")
    still = [f for f in ok if fine[f] < .02 and f not in twice]; still and note.append(f"{len(still)} frames without any movement, first {still[0]}: wanted?")
    return bad, note, len(n)
if __name__ == "__main__":
    a = P.parse_args(); bad, note, k = check(a.src, [int(x) for x in a.shots.split(",")] if a.shots else None, a.size)
    for b in bad: print("  FAULT ", b)
    for b in note: print("  look  ", b)
    print(f"FRAMES {'FAIL' if bad else 'OK'}: {k} frames, {len(bad)} faults"); a.json and json.dump(dict(ok=not bad, frames=k, faults=bad, look=note), open(a.json, "w"), indent=1); sys.exit(1 if bad else 0)
