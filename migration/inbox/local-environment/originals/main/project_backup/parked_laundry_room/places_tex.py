"""places_tex.py - painted pictures for places_kit (tiles, worn paint, drum steel, cork, labels). Made once, cached in tex/pl_*.png; *_h = height for bump."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import set_tex as X
T = X.T


def _n(rs, n, k): 
    a = rs.rand(k, k); a = np.pad(a, 2, mode="wrap"); m = Image.fromarray((a * 255).astype(np.uint8)).resize((int(n * (k + 4) / k),) * 2, Image.BICUBIC); o = int(2 * n / k); return np.asarray(m).astype(float)[o:o + n, o:o + n] / 255 - .5
def _out(n, a, h=None):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(T, f"{n}.png"))
    if h is not None: Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).save(os.path.join(T, f"{n}_h.png"))
    return n


def tiles(name, cols, nx, ny, grout, line=.05, brick=False, checker=False, var=.10, wear=.10, seed=1, n=1536):
    """repeating glazed tiles. cols = one colour, or two for a checker board"""
    f = "pl_" + name
    if X._have(f): return f
    rs = np.random.RandomState(seed); y, x = np.mgrid[0:n, 0:n] / n; v = y * ny; j = np.floor(v).astype(int); u = x * nx + (.5 * (j % 2) if brick else 0); i = np.floor(u).astype(int) % nx; fu, fv = u % 1, v % 1; asp = nx / ny
    d = np.minimum(np.minimum(fu, 1 - fu) / asp, np.minimum(fv, 1 - fv)) if asp < 1 else np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv) * asp); e = np.clip((d - line * .5) / (line * .9), 0, 1); e = e * e * (3 - 2 * e)
    c = np.array(cols[0], float) * np.ones((n, n, 1)) if not checker else np.where(((i + j) % 2)[..., None] == 0, np.array(cols[0], float), np.array(cols[1], float)); r = rs.rand(ny, nx); r2 = rs.rand(ny, nx, 3)
    c = c * (1 + var * (r[j, i] - .5) * 2)[..., None] * (1 + .05 * (r2[j, i] - .5)); m = _n(rs, n, 9) + .6 * _n(rs, n, 31) + .4 * _n(rs, n, 120); c = c * (1 + wear * m)[..., None]; c *= (1 - .10 * np.clip(1 - (d - line) / .12, 0, 1))[..., None]
    for _ in range(int(n * wear * .5)):      # small scuffs
        a, b = rs.randint(0, n, 2); w, h = rs.randint(2, 14), rs.randint(1, 4); c[b:b + h, a:a + w] *= .90 + .16 * rs.rand()
    g = np.array(grout, float) * (1 + .25 * _n(rs, n, 60))[..., None]; return _out(f, g * (1 - e[..., None]) + c * e[..., None], .25 + .7 * e + .05 * _n(rs, n, 9))


def worn(name="worn", seed=3, n=1024):
    """light grey multiplier: brushed plaster with patches and hairline cracks, for painted walls and ceilings"""
    f = "pl_" + name
    if X._have(f): return f
    rs = np.random.RandomState(seed); a = 1 - .02 + .085 * _n(rs, n, 5) + .07 * _n(rs, n, 17) + .05 * _n(rs, n, 60) + .035 * _n(rs, n, 250); im = Image.fromarray(np.clip(a * 238, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(5):
        x, y, t = r.uniform(.1, .9) * n, r.uniform(.1, .9) * n, r.uniform(0, 6.28)
        for _ in range(r.randint(10, 26)): t += r.uniform(-.6, .6); q = (x + 11 * math.cos(t), y + 11 * math.sin(t)); d.line([(x, y), q], fill=196, width=2); x, y = q
    im = im.filter(ImageFilter.GaussianBlur(.8)); return _out(f, np.repeat(np.asarray(im).astype(float)[..., None], 3, 2))


def drum(n=1024):
    """perforated steel"""
    f = "pl_drum"
    if X._have(f): return f
    rs = np.random.RandomState(2); y, x = np.mgrid[0:n, 0:n] / n * 16; j = np.floor(y).astype(int); u = (x + .5 * (j % 2)) % 1 - .5; v = y % 1 - .5; h = np.clip((np.hypot(u, v) - .20) / .07, 0, 1); a = np.array([176, 166, 152.]) * (1 + .10 * _n(rs, n, 6) + .05 * _n(rs, n, 200))[..., None]; return _out(f, a * (.16 + .84 * h)[..., None], h)


def cork(n=1024):
    f = "pl_cork"
    if X._have(f): return f
    rs = np.random.RandomState(6); a = np.array([176, 118, 70.]) * (1 + .10 * _n(rs, n, 8) + .30 * _n(rs, n, 110) + .30 * _n(rs, n, 250))[..., None]; return _out(f, a)


def terry(n=512):
    """towel loops, light grey"""
    f = "pl_terry"
    if X._have(f): return f
    rs = np.random.RandomState(9); m = _n(rs, n, 90) + .7 * _n(rs, n, 170); a = np.repeat((214 * (1 + .22 * m))[..., None], 3, 2); return _out(f, a, .5 + .5 * m)


def label(text, sub, bg, fg, w=420, h=460):
    """round-cornered product label with an invented name"""
    f = "pl_lab_" + X._key(text, sub, bg, fg, w, h)
    if X._have(f): return f
    im = X._paper(w, h, bg, 1, .03); d = ImageDraw.Draw(im); d.ellipse([w * .08, h * .10, w * .92, h * .66], fill=fg); q, L, s = X.fit(d, text, w * .66, h * .30, ("ROCKB.TTF",))
    for i, t in enumerate(L): d.text((w / 2, h * .38 + (i - (len(L) - 1) / 2) * s * 1.1), t, font=q, fill=bg, anchor="mm")
    q, L, s = X.fit(d, sub, w * .8, h * .16, ("ROCKB.TTF",)); d.text((w / 2, h * .80), L[0], font=q, fill=fg, anchor="mm"); return X._save(im, f)


def marker(text, bg=(244, 226, 150), ink=(60, 44, 38)):
    """a hand-written place marker"""
    f = "pl_mark_" + X._key(text, bg, ink)
    if X._have(f): return f
    im = X._paper(420, 520, bg, 4, .05); d = ImageDraw.Draw(im); q, L, s = X.fit(d, text, 340, 300, ("segoeprb.ttf", "comicbd.ttf")); s = min(s, 150); q = X.font(s, "segoeprb.ttf", "comicbd.ttf")
    for i, t in enumerate(L): d.text((210, 285 + (i - (len(L) - 1) / 2) * s * 1.1), t, font=q, fill=ink, anchor="mm")
    d.line([(70, 440), (350, 432)], fill=(196, 84, 60), width=9); return X._save(im, f)


def strip(title="NEXT IN LINE", n=4, w=1800, h=640):
    """the queue board: title and numbered places"""
    f = "pl_strip_" + X._key(title, n, w, h)
    if X._have(f): return f
    im = X._paper(w, h, (112, 66, 40), 2, .10); d = ImageDraw.Draw(im); q, L, s = X.fit(d, title, w * .8, h * .17, ("ROCKB.TTF",)); d.text((w / 2, h * .12), L[0], font=q, fill=(246, 224, 178), anchor="mm")
    for i in range(n):
        x = w * (i + .5) / n; d.rounded_rectangle([x - w / n * .40, h * .25, x + w / n * .40, h * .95], 26, fill=(86, 48, 28), outline=(206, 160, 104), width=6); d.text((x, h * .60), str(i + 1), font=X.font(h * .36, "ROCKB.TTF"), fill=(168, 118, 74), anchor="mm")
    return X._save(im, f)
