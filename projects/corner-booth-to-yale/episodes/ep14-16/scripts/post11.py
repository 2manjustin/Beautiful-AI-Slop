"""post11.py EP ZIPDIR KEYDIR [--test] [SHOT..] : filmed zips -> gentle light match with the Blender reference picture + look of Episodes 7 to 10 -> whip blur, black end -> /tmp/eNN/film/SHOT/graded/0001.png
ZIPDIR has ID.zip (film) or, with --test, ID/0001.jpg.. ; KEYDIR/ID/key.png is the reference. /tmp/film/epNN/tone.json (optional): {"g1": 1.1, "even": ["g1"]} brightness by eye per shot; "even": match brightness only, no colour shift"""
import sys, os, io, json, zipfile, glob; import numpy as np; from PIL import Image; from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", os.environ.get("BEAUTY", "/mnt/user-data/uploads/AI slop for claude/render_work/swarm/look4/BEAUTY")]; import manifest as M, post
EP, Z, KEY = sys.argv[1:4]; E = M.Episode(EP); TEST = "--test" in sys.argv; W0 = f"/tmp/film/{EP}/"; OUT = lambda s: f"/tmp/e{EP[2:]}/film/{s}/" + ("graded_test/" if TEST else "graded/"); TMP = W0 + "tmp/"; CORR = .6
TONE = json.load(open(W0 + "tone.json")) if os.path.exists(W0 + "tone.json") else {}
def names(s): return sorted(glob.glob(f"{Z}/{s}/*.jpg") if TEST else [n for n in zipfile.ZipFile(f"{Z}/{s}.zip").namelist() if n.endswith((".jpg", ".png"))])
def raw(s, n): return Image.open(n if TEST else io.BytesIO(zipfile.ZipFile(f"{Z}/{s}.zip").read(n))).convert("RGB")
def curve(s):
    N = names(s); a, b = [np.asarray(im.resize((270, 480), Image.BOX), float).reshape(-1, 3) / 255 for im in (raw(s, N[len(N) // 2]), Image.open(f"{KEY}/{s}/key.png").convert("RGB"))]; q = np.linspace(.08, .95, 40); x = np.linspace(0, 1, 256); T = []
    for c in range(3):
        u, v = np.quantile(a[:, c], q), np.quantile(b[:, c], q); _, p, k = min((np.abs(np.clip(k * u ** p, 0, 1) - v).mean(), p, k) for p in np.linspace(.6, 1.3, 36) for k in np.linspace(.8, 1.3, 26)); y = (1 + (k - 1) * CORR) * x ** (1 + (p - 1) * CORR)
        T += [int(min(255, max(0, round(v * 255)))) for v in np.where(y > .85, .85 + .15 * np.tanh((y - .85) / .15), y)]
    if s in TONE.get("even", []): T = [int(round((T[i] + T[256 + i] + T[512 + i]) / 3)) for i in range(256)] * 3      # no colour shift, only brightness
    g = 1 / TONE.get(s, 1); C = TONE.get("rgb", {}).get(s, (1, 1, 1)); return [int(min(255, round(255 * (v / 255) ** g * (1 + (C[i // 256] - 1) * (1 - v / 255) ** .5)))) for i, v in enumerate(T)]      # "rgb": {"b2": [1.04, .95, 1]} takes a colour cast out by eye, white stays white
def one(j):
    s, n, T = j; i = int(os.path.basename(n)[:-4]); t = f"{TMP}{s}_{i}"; raw(s, n).point(T).save(t + ".bmp"); post.grade(t + ".bmp", t + ".png", "look"); im = Image.open(t + ".png").convert("RGB"); im.load(); os.remove(t + ".bmp"); os.remove(t + ".png"); W, Ht = im.size
    if "whip" in E.shot[s]["beats"]:      # whip-pan: the picture smears sideways while the camera flies
        u = (i - .5) / E.fps - (E.shot[s]["beats"]["whip"] - .08); v = max(0, 1 - abs(u - .11) / .13)
        if v > 0: b = max(2, int(110 * v * W / 1080)); c = np.cumsum(np.pad(np.asarray(im, np.float32), ((0, 0), (b + 1, b), (0, 0)), "edge"), 1, dtype=np.float64); im = Image.fromarray(((c[:, 2 * b + 1:] - c[:, :-2 * b - 1]) / (2 * b + 1)).round().astype(np.uint8))
    if im.size != (1080, 1920): im = im.resize((1080, 1920), Image.LANCZOS)
    im.save(f"{OUT(s)}{i:04d}.png", compress_level=1)
if __name__ == "__main__":
    os.makedirs(TMP, exist_ok=True); J = []; O = [a for a in sys.argv[4:] if a[0] != "-"]
    for c in E.shots:
        s, n = c["id"], c["frames"]
        if O and s not in O: continue
        os.makedirs(OUT(s), exist_ok=True)
        if s == "end": [Image.new("RGB", (1080, 1920)).save(f"{OUT(s)}{i:04d}.png", compress_level=1) for i in range(1, n + 1)]; continue
        if not (glob.glob(f"{Z}/{s}/*.jpg") if TEST else os.path.exists(f"{Z}/{s}.zip")): print("missing", s); continue
        T = curve(s); print(s, n, "mid grey ->", [T[128], T[384], T[640]], flush=True); J += [(s, x, T) for x in names(s)]
    with ProcessPoolExecutor(4) as ex: list(ex.map(one, J, chunksize=4))
