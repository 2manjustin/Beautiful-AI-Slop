"""card12.py SHOT A-B OUTDIR [--raw] : the filmed picture without the biology cards. The place behind them comes from card12_render.py, its colors are matched to the filmed picture around the cards; then the look of the film (post11.py)"""
import sys, os, io, glob, zipfile, numpy as np; from PIL import Image, ImageChops, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); s, R, OUT = sys.argv[1:4]; RAW = "--raw" in sys.argv; Z = "/tmp/film/ep12/out"; sys.argv = ["post11.py", "ep12", Z, "/tmp/film/ep12/shots"]; sys.path.insert(0, H)
D = f"/tmp/vo/card/{s}/"; A = lambda im: np.asarray(im, np.float32); GROW = dict(b3=15).get(s, 11); PAD = 170 if s == 'h1' else 38; LN = (60, 250, 340, 570)      # LN: the lit lantern in b3
def film(f): return Image.open(io.BytesIO(zipfile.ZipFile(f"{Z}/{s}.zip").read(next(n for n in zipfile.ZipFile(f"{Z}/{s}.zip").namelist() if n.endswith(f"{f:04d}.jpg"))))).convert("RGB")
def box(a, n):
    for ax in (0, 1): q = np.cumsum(np.pad(a, [(n + 1, n) if i == ax else (0, 0) for i in (0, 1)], mode="edge"), ax, dtype=np.float64); a = ((q[2 * n + 1:] - q[:-2 * n - 1]) if ax == 0 else (q[:, 2 * n + 1:] - q[:, :-2 * n - 1])) / (2 * n + 1)
    return a
def mask(f):
    """a picture between two calculated ones gets the cards of both"""
    F = [q for q in (f, f - 1, f + 1) if os.path.exists(f"{D}m{q:04d}.png")]; L = [Image.open(f"{D}m{q:04d}.png").convert("L").resize((1080, 1920), Image.BILINEAR) for q in F]; return L[0] if F[0] == f or len(L) < 2 else ImageChops.lighter(*L[:2])
def lantern(o, pl, m):
    """b3: the lit lantern is much brighter in the film than in the calculated picture: it comes from filmed picture 34, moved to its place"""
    k = 34; g = lambda im, dx=0, dy=0: A(im.convert("L").crop((LN[0] + dx, LN[1] + dy, LN[2] + dx, LN[3] + dy))); R_ = Image.open(f"{D}p{k:04d}.png") if 0 else film(k); E = lambda a: np.abs(np.diff(a, axis=0))[:, :-1] + np.abs(np.diff(a, axis=1))[:-1]; N_ = lambda a: (a - a.mean()) / (a.std() + 1e-3); T = N_(E(g(pl))); _, dx, dy = max(((T * N_(E(g(R_, x, y)))).mean(), x, y) for x in range(-24, 25, 2) for y in range(-24, 25, 2)); _, dx, dy = max(((T * N_(E(g(R_, x, y)))).mean(), x, y) for x in range(dx - 1, dx + 2) for y in range(dy - 1, dy + 2)); print("lantern", dx, dy, flush=True)
    c = Image.new("L", o.size); d = ImageDraw.Draw(c); d.ellipse((200 - 112, 405 - 106, 200 + 112, 405 + 100), fill=255); d.rectangle((160, 495, 240, 522), fill=255); c = ImageChops.multiply(c.filter(ImageFilter.GaussianBlur(3)), m.filter(ImageFilter.MaxFilter(GROW)).filter(ImageFilter.GaussianBlur(2.5))); o.paste(ImageChops.offset(R_, -dx, -dy), (0, 0), c); return o
def comp(f):
    im = film(f); m = mask(f).point(lambda v: 255 * (v > 8)); have = sorted(int(os.path.basename(p)[1:5]) for p in glob.glob(D + "p*.png")); bb = m.getbbox()
    if not bb or not have: return im
    g = min(have, key=lambda q: abs(q - f)); pl = Image.open(f"{D}p{g:04d}.png").convert("RGB").resize((1080, 1920), Image.BICUBIC); p = PAD; b = (max(0, bb[0] - p), max(0, bb[1] - p), min(1080, bb[2] + p), min(1920, bb[3] + p)); x, y = A(im.crop(b)) + 6, A(pl.crop(b)) + 6; M = m.crop(b)
    near = lambda n: M.resize((M.width // 10, M.height // 10), Image.BOX).filter(ImageFilter.MaxFilter(n)).resize(M.size, Image.BILINEAR); M = near(17).point(lambda v: 255 * (v > 100)) if s == 'h1' else M; w = (A(near(5) if s == 'h1' else M.filter(ImageFilter.MaxFilter(GROW + 4))) < 3).astype(np.float32); N = 60 if s in ('h1', 'b3') else 22; r = np.log(x) - np.log(y); w = w * (np.abs(r - np.median(r[w > 0], 0)).max(2) < .55); d = np.stack([box(box(r[..., c] * w, N), N) / np.maximum(box(box(w, N), N), 1e-3) for c in range(3)], 2); far = box(box(w, N), N)[..., None]; mid = np.median(r[w > 0], 0) if (w > 0).any() else 0; k = np.clip(far / .06, 0, 1); d = d * k + mid * (1 - k)
    new = Image.fromarray(np.clip(np.exp(np.log(y) + np.clip(d, -1.6, 1.6)) - 6, 0, 255).astype(np.uint8)); big = M.filter(ImageFilter.MaxFilter(GROW)).filter(ImageFilter.GaussianBlur(22 if s == 'h1' else 2.5)); o = im.copy(); o.paste(Image.composite(new, im.crop(b), big), b[:2]); return lantern(o, pl, m) if s == "b3" and f < 34 else o
def one(j):
    import post; f, T = j; t = f"/tmp/film/ep12/tmp/c_{s}_{f}"; comp(f).point(T).save(t + ".bmp"); post.grade(t + ".bmp", t + ".png", "look"); im = Image.open(t + ".png").convert("RGB"); im.load(); [os.remove(t + e) for e in (".bmp", ".png")]; im.save(f"{OUT}/{f:04d}.png", compress_level=1)
if __name__ == "__main__":
    a, z = (int(v) for v in R.split("-")); os.makedirs(OUT, exist_ok=True)
    if RAW: [comp(f).save(f"{OUT}/{s}_{f:04d}.jpg", quality=95) for f in range(a, z + 1)]
    else:
        import post11 as Q; from concurrent.futures import ProcessPoolExecutor; T = Q.curve(s)
        with ProcessPoolExecutor(4) as ex: list(ex.map(one, [(f, T) for f in range(a, z + 1)]))
