"""screens11.py [test] : new laptop screens inside the filmed pictures of Midnight Rush (approved rewrite of 2026-12-28).
Screen corners and what covers the screen come from the Blender scene of the same shot (mask11.py -> MK/SHOT/NNNN.png, q_*.json), the colors from the filmed old screens.
b1: "Midnight call?" instead of the scholarship; h3: the call, answered, the crush at her party; j1: closer on the same laptop, she leans in"""
import sys, os, io, json, glob, zipfile, math, random; import numpy as np; from PIL import Image, ImageDraw, ImageFilter
TEST = "test" in sys.argv; os.chdir("/tmp/st/scripts"); sys.path.insert(0, "."); sys.argv = ["post11.py", "ep11", "/tmp/film/ep11/out", "/tmp/film/ep11/shots"]
import post11 as P; from concurrent.futures import ProcessPoolExecutor
UI = "/tmp/vo/call/"; SCR = "/tmp/e11/scr/"; MK = "/tmp/vo/mk_"; OUT = "/tmp/e11/film/%s/graded/"; TMP = "/tmp/vo/rwtmp/"; os.makedirs(TMP, exist_ok=True); W, H = 1550, 910; PRESS = 1.17; CALL0 = 1.27      # second of h3 at which she appears
def raw(s, f):
    with zipfile.ZipFile(f"/tmp/film/ep11/out/{s}.zip") as z: return Image.open(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith(f"{f:04d}.jpg"))))).convert("RGB")
def corners(s, f): return next(q for q in (json.load(open(p)).get(str(f)) for p in glob.glob(f"{MK}{s}/q_*.json")) if q)
def coef(src, dst):      # maps picture points dst -> screen points src
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A), np.array(B)).tolist()
def warp(im, q, size=(1080, 1920)):
    """the screen picture in the place of the laptop screen, made at double size so that letters stay smooth"""
    w, h = im.size; e = 3; im2 = im; return im2.transform((size[0] * 2, size[1] * 2), Image.PERSPECTIVE, coef([(0, h), (w, h), (w, 0), (0, 0)], [(x * 2, y * 2) for x, y in q]), Image.BICUBIC).resize(size, Image.BOX)
def fit(s, f, src):
    """how the camera saw the old screen: one curve per color, from source color to filmed color"""
    a = np.asarray(warp(Image.open(src).convert("RGB"), corners(s, f)).resize((540, 960), Image.BOX), float); b = np.asarray(raw(s, f).resize((540, 960), Image.BOX), float); m = np.asarray(Image.open(f"{MK}{s}/{f:04d}.png").convert("L").filter(ImageFilter.MinFilter(9)).resize((540, 960), Image.BOX)) > 254
    T = []
    for c in range(3):
        u, v = a[..., c][m] / 255, b[..., c][m] / 255; e, p, k, o = min(((np.minimum(np.abs(k * u ** p + o - v), .25)).mean(), p, k, o) for p in np.linspace(.6, 1.6, 21) for k in np.linspace(.6, 1.1, 26) for o in (0, .01, .02, .04)); T += [int(min(255, max(0, 255 * (k * (i / 255) ** p + o)))) for i in range(256)]; print(s, f, "color", c, "error", round(e, 3), "power", round(p, 2), "gain", round(k, 2), o)
    return T
def pip(i):
    """small picture of Leo in the corner of the call: he stands on the hood"""
    j = i % 18; j = 1 + (j if j < 9 else 17 - j); im = raw("i1", j).crop(PIP); im = im.resize((262, round(262 * im.height / im.width)), Image.LANCZOS); return im.point([min(255, int(255 * (v / 255) ** .72 * 1.08)) for v in range(256)] * 3)
PIP = (270, 855, 890, 1650)
def call(i):
    """picture i of the video call, 1550 x 910"""
    n = max(1, min(93, i)); n -= 1 - n % 2; n = min((int(os.path.basename(p)[:4]) for p in glob.glob(UI + "0*.png")), key=lambda q: abs(q - n)) if TEST else n; im = Image.open(f"{UI}{n:04d}.png").convert("RGB").resize((W, H), Image.LANCZOS); p = pip(i); w, h = p.size; m = Image.new("L", (w * 2, h * 2)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 60, fill=255); m = m.resize((w, h), Image.LANCZOS); x, y = W - w - 26, H - h - 26
    b = Image.new("L", (w * 2 + 28, h * 2 + 28)); ImageDraw.Draw(b).rounded_rectangle((0, 0, w * 2 + 27, h * 2 + 27), 72, fill=255); b = b.resize((w + 14, h + 14), Image.LANCZOS); im.paste((255, 255, 255), (x - 7, y - 7), b); im.paste(p, (x, y), m); return im
def put(s, f, scr, T): return Image.composite(warp(scr.point(T), corners(s, f)), raw(s, f), Image.open(f"{MK}{s}/{f:04d}.png").convert("L"))
def finish(im, s, k, curve):
    t = f"{TMP}{s}_{k}"; im.point(curve).save(t + ".bmp"); P.post.grade(t + ".bmp", t + ".png", "look"); o = Image.open(t + ".png").convert("RGB"); os.remove(t + ".bmp"); d = OUT % s if not TEST else "/tmp/vo/rwtest/"; os.makedirs(d, exist_ok=True); o.save(f"{d}{'' if not TEST else s + '_'}{k:04d}.png", compress_level=1); os.remove(t + ".png")
FW = [(255, 80, 120), (255, 214, 70), (90, 220, 255), (190, 255, 110), (255, 130, 240)]
def plate():
    """picture 64 of h3 without its fireworks: every row of the sky gets its own middle color"""
    im = raw("h3", 64); a = np.asarray(im).copy(); y1 = 522
    for y in range(y1): x = a[y, :930]; l = x.sum(1); d = np.median(x[l <= np.percentile(l, 60)], 0); bad = np.abs(x.astype(int) - d).sum(1) > 16; x[bad] = d
    s = Image.fromarray(a); t = s.crop((0, 0, 930, y1)).filter(ImageFilter.GaussianBlur(2)); s.paste(t, (0, 0)); return s
def fireworks(im, t, seed=5):
    """dotted rings like the filmed ones: open fast, hang, fade"""
    r = random.Random(seed); L = Image.new("RGB", (im.width * 2, im.height * 2)); d = ImageDraw.Draw(L)
    for n in range(9):
        t0 = -.55 + n * .36; cx, cy = r.uniform(120, 860), r.uniform(215, 420); R = r.uniform(95, 140); c = FW[n % 5]; c2 = FW[(n + 2) % 5]; u = t - t0
        if not 0 < u < 1.15: continue
        g = (1 - (1 - min(1, u / .55)) ** 3); f = 1 if u < .7 else max(0, 1 - (u - .7) / .45)
        for q, (k, N) in enumerate(((1, 20), (.68, 14), (.36, 9))):
            for j in range(N): a = 6.2832 * j / N + q * .2; x, y, z = 2 * (cx + g * R * k * math.cos(a)), 2 * (cy + g * R * k * math.sin(a) + 10 * u * u), (8.4 - q * 1.5) * 2 * (.6 + .4 * f); d.ellipse((x - z, y - z, x + z, y + z), fill=tuple(int(v * f * .92) for v in (c if q != 1 else c2)))
    L = L.resize(im.size, Image.BOX); return Image.fromarray(np.maximum(np.asarray(im), np.asarray(L)))
def job(a):
    s, k, T, C = a
    if s == "b1": return finish(put("b1", k, Image.open(UI + "ui_ask.png").convert("RGB"), T), s, k, C)
    if s == "h3":
        t = (k - .5) / 30
        if t < .45: im = raw(s, k)
        else: im = put(s, k, Image.open(UI + ("ui_call.png" if t < PRESS else "ui_press.png")).convert("RGB") if t < CALL0 else call(round((t - CALL0) * 30) + 1), T)
        return finish(im, s, k, C)
    i = N0 + k; t = k / 30; q = corners("h3", 64); g = min(1, k / NJ); z = 1.27 + .08 * (1 - (1 - g) ** 2); cx = sum(p[0] for p in q) / 4; cy = sum(p[1] for p in q) / 4; wx, wy = 540, 800; ox, oy = 2.2 * math.sin(t * 5.1) + 1.2 * math.sin(t * 11), 2.0 * math.sin(t * 4.3 + 1)
    if t < .16: oy += 9 * math.sin(t * 40) * (1 - t / .16)
    B = fireworks(PLATE, t + .25); M = Image.open(f"{MK}h3/0064.png").convert("L"); x0, y0 = cx - (wx + ox) / z, cy - (wy + oy) / z; box = (1 / z, 0, x0, 0, 1 / z, y0); B = B.transform((1080, 1920), Image.AFFINE, box, Image.BICUBIC); B = B.filter(ImageFilter.UnsharpMask(1.6, 60, 2)); m = M.transform((1080, 1920), Image.AFFINE, box, Image.BICUBIC); q2 = [((x - x0) * z, (y - y0) * z) for x, y in q]
    finish(Image.composite(warp(call(i).point(T), q2), B, m), s, k, C)
N0 = 14; NJ = 73      # her first pictures are seen in h3
PLATE = plate()
if __name__ == "__main__":
    Tb = fit("b1", 40, SCR + "closes.png"); Th = fit("h3", 60, SCR + "sent.png"); Tw = fit("h3", 28, SCR + "submit.png"); Cb, Ch = P.curve("b1"), P.curve("h3")
    J = [("b1", k, Tb, Cb) for k in ((5, 40, 60) if TEST else range(1, 70))] + [("h3", k, Tw, Ch) for k in ((10, 28, 37, 48) if TEST else range(1, 65))] + [("j1", k, Tw, Ch) for k in ((1, 20, 45, 73) if TEST else range(1, NJ + 1))]
    if not TEST: [os.remove(f) for f in glob.glob("/tmp/e11/film/j1/graded/*")]
    with ProcessPoolExecutor(4) as ex: list(ex.map(job, J, chunksize=2))
