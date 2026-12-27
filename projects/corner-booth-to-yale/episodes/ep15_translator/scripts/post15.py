"""post11.py EP ZIPDIR KEYDIR [--test] [SHOT..] : filmed zips -> gentle light match with the Blender reference picture + look of Episodes 7 to 10 -> whip blur, black end -> /tmp/eNN/film/SHOT/graded/0001.png
ZIPDIR has ID.zip (film) or, with --test, ID/0001.jpg.. ; KEYDIR/ID/key.png is the reference. /tmp/film/epNN/tone.json (optional): {"g1": 1.1} brightness by eye per shot"""
import sys, os, io, json, zipfile, glob; import numpy as np; from PIL import Image, ImageFilter; from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", os.environ.get("BEAUTY", "/home/user/Beautiful-AI-Slop/blender-kit/scripts/beauty")]; import manifest as M, post
EP, Z, KEY = sys.argv[1:4]; E = M.Episode(EP); TEST = "--test" in sys.argv; W0 = f"/tmp/film/{EP}/"; OUT = lambda s: f"/tmp/e{EP[2:]}/film/{s}/" + ("graded_test/" if TEST else "graded/"); TMP = W0 + "tmp/"; CORR = .6
TONE = json.load(open(W0 + "tone.json")) if os.path.exists(W0 + "tone.json") else {}
def names(s): return sorted(glob.glob(f"{Z}/{s}/*.jpg") if TEST else [n for n in zipfile.ZipFile(f"{Z}/{s}.zip").namelist() if n.endswith((".jpg", ".png"))])
def raw(s, n):
    if EP == "epqo" and s == "a2" and not TEST: n = n[:-8] + f"{round(6 + (int(n[-8:-4]) - 1) * 48 / 53):04d}.jpg"      # starts in the middle of the page flip, so that he is shocked at once; stretched over the same 54 pictures
    im = Image.open(n if TEST else io.BytesIO(zipfile.ZipFile(f"{Z}/{s}.zip").read(n))).convert("RGB")
    if EP == "eppg" and s == "e1" and int(os.path.basename(n)[:-4]) <= 3: im.paste(im.crop((590, 580, 670, 636)), (495, 580))      # the 404 sign before it grows is a dark dot on the wall
    return im
MID = {"g3": .7, "a1": .5} if EP == "eput" else {}      # where in the shot the drawing fits (g3 jumps closer in the middle)
WARM = {"eppg": ("b1",)}.get(EP, ()); COOL = (.915, .955, .985)      # shots in the restaurant; whites of the school before the look
def ramp(x, a, b): return np.clip((x - a) / (b - a), 0, 1)
def skin(s, im):
    """Episode 15: the landlord's skin came out orange (d2) and chalk white (g2): furious red, then pale pink as in the drawings"""
    if EP == "epqo" and s == "d2":      # Devon's pen is green when he copies (f3), so it is green here too
        a = np.asarray(im, np.float32) / 255; H_, W_ = a.shape[:2]; m, n = a.max(-1), a.min(-1); d = np.maximum(m - n, 1e-4); S = d / np.maximum(m, 1e-4); h = (a[..., 1] - a[..., 2]) / d; y, x = np.mgrid[0:H_, 0:W_]
        w = (a[..., 0] >= m - 1e-4) * ramp(S, .50, .62) * ramp(h, .60, .68) * (x > .56 * W_) * (x < .92 * W_) * (y > .26 * H_) * (y < .52 * H_); w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)), np.float32)[..., None] / 255
        im = Image.fromarray((np.clip(a * (1 - w) + (m[..., None] * np.array([.20, .56, .33])) * w, 0, 1) * 255 + .5).astype(np.uint8))
    if EP in ("eppg", "epqo"):      # Episodes 17 and 18: skin comes out of the school light yellowish, hands in full light nearly white: everyone's skin goes to the peach of the drawings (hue .41, saturation about .30)
        a = np.asarray(im, np.float32) / 255; H_, W_ = a.shape[:2]; m, n = a.max(-1), a.min(-1); d = np.maximum(m - n, 1e-4); S = d / np.maximum(m, 1e-4); h = (a[..., 1] - a[..., 2]) / d; y = np.arange(H_)[:, None] / H_
        w = (a[..., 0] >= m - 1e-4) * ramp(m, .50, .66) * ramp(S, .075, .12) * (1 - ramp(S, .42, .50)) * ramp(h, .16, .28) * (1 - ramp(h, .78, .90)) * ramp(y, .17, .21) * (y < (.58 if EP == "epqo" and s == "d2" else 0 if EP == "epqo" and s == "b1" else 2)); w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255
        M_ = np.minimum(1, m * 1.035); S2 = S + (.30 - S) * .55 * (S < .30); h2 = h + (.41 - h) * .85; B = M_ * (1 - S2); G = B + h2 * (M_ - B); T = np.stack([M_, G, B], -1); w = w[..., None]
        return Image.fromarray((np.clip(a * (1 - w) + T * w, 0, 1) * 255 + .5).astype(np.uint8))
    if EP == "eput" and s == "i2":      # Leo's face lies in the shade of the plates
        a = np.asarray(im, np.float32) / 255; H_, W_ = a.shape[:2]; m, n = a.max(-1), a.min(-1); S = (m - n) / np.maximum(m, 1e-4); y, x = np.mgrid[0:H_, 0:W_]; x = x / W_; y = y / H_
        w = ramp(x, .33, .37) * (1 - ramp(x, .76, .80)) * ramp(y, .30, .33) * (1 - ramp(y, .485, .505)) * (a[..., 0] >= m - 1e-4) * ramp(m, .40, .50) * ramp(S, .10, .18) * (1 - ramp(S, .56, .64)); w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
        return Image.fromarray((np.clip(a * (1 + w * np.array([.24, .30, .36])), 0, 1) * 255 + .5).astype(np.uint8))
    if EP != "eput" or s not in ("d2", "g2"): return im
    if s == "d2": W_, H_ = im.size; im = im.crop((int(W_ * .02), int(H_ * .04), int(W_ * .98), H_)).resize((W_, H_), Image.LANCZOS)      # the office wall ends at the top edge
    a = np.asarray(im, np.float32) / 255; m, n = a.max(-1), a.min(-1); d = np.maximum(m - n, 1e-4); S = d / np.maximum(m, 1e-4); h = (a[..., 1] - a[..., 2]) / d; red = (a[..., 0] >= m - 1e-4)
    if s == "d2": w = red * ramp(S, .40, .55) * ramp(m, .42, .58) * ramp(h, .28, .38) * (1 - ramp(h, .68, .76)) * (np.arange(a.shape[0])[:, None] < a.shape[0] * .755); G = np.array([1.08, .84, 1.16])      # not the desk (below), the tie (yellow), the plaque and phone (red)
    else: w = (red | (a[..., 1] >= m - 1e-4)) * ramp(S, .03, .07) * (1 - ramp(S, .30, .42)) * ramp(m, .42, .62) * ramp(a[..., 0] - a[..., 2], .02, .06) * ramp(a[..., 0] - a[..., 1], -.03, -.005); G = np.array([1.05, .885, .87])
    w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255
    return Image.fromarray((np.clip(a * (1 + w * (G - 1)), 0, 1) * 255 + .5).astype(np.uint8))
FRONT = {"eppg": ("d2", "f3", "g1", "g2"), "epqo": ("a1", "g1", "g2", "i1", "i2", "i4")}.get(EP, ())      # white board behind the person: darker, or hands and faces turn yellow-white
def curve(s):
    N = names(s); a, b = [np.asarray(im.resize((270, 480), Image.BOX), float).reshape(-1, 3) / 255 for im in (skin(s, raw(s, N[int(len(N) * MID.get(s, .5))])), Image.open(f"{KEY}/{s}/key.png").convert("RGB"))]; q = np.linspace(.08, .95, 40); x = np.linspace(0, 1, 256); T = []
    for c in range(3):
        u, v = np.quantile(a[:, c], q), np.quantile(b[:, c], q); _, p, k = min((np.abs(np.clip(k * u ** p, 0, 1) - v).mean(), p, k) for p in np.linspace(.6, 1.3, 36) for k in np.linspace(.8, 1.3, 26)); y = (1 + (k - 1) * CORR) * x ** (1 + (p - 1) * CORR)
        T += [int(min(255, max(0, round(v * 255)))) for v in np.where(y > .85, .85 + .15 * np.tanh((y - .85) / .15), y)]
    school = EP in ("eppg", "epqo") and s not in WARM; T = [round((T[i % 256] + T[256 + i % 256] + T[512 + i % 256]) / 3) for i in range(768)] if school else T; g = 1 / TONE.get(s, (.80 if s in FRONT else .90) if school else 1); L = COOL if school else (1, 1, 1)      # the look brightens and warms; the school stays cool and its white floor keeps its tiles
    return [int(min(255, round(255 * L[i // 256] * (v / 255) ** g))) for i, v in enumerate(T)]
def one(j):
    s, n, T = j; i = int(os.path.basename(n)[:-4]); t = f"{TMP}{s}_{i}"; skin(s, raw(s, n)).point(T).save(t + ".bmp"); post.grade(t + ".bmp", t + ".png", "look"); im = Image.open(t + ".png").convert("RGB"); im.load(); os.remove(t + ".bmp"); os.remove(t + ".png"); W, Ht = im.size
    if "whip" in E.shot[s]["beats"]:      # whip-pan: the picture smears sideways while the camera flies
        u = (i - .5) / E.fps - (E.shot[s]["beats"]["whip"] - .08); v = max(0, 1 - abs(u - .11) / .13)
        if v > 0: b = max(2, int(150 * v * W / 1080)); im = im.resize((max(2, W // b), Ht), Image.BOX).resize((W, Ht), Image.BICUBIC)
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
