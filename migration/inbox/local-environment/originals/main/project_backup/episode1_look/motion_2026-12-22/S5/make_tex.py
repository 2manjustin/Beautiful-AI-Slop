"""make_tex.py - every painted texture of design A, drawn from scratch with PIL/numpy (eyes lifted from the cast's approved decals)."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, "tex"); CH = os.path.join(H, "skill", "characters")
W_ = "C:/Windows/Fonts/"
def F(n, s): return ImageFont.truetype(W_ + n, s)
rnd = random.Random(4)

# ---------------------------------------------------------------- weaves
def herring():
    S = 512; yy, xx = np.mgrid[0:S, 0:S].astype(float)
    cols = 4; cw = S / cols; c = np.floor(xx / cw); u = (xx % cw) / cw
    d = np.where(c % 2 == 0, u, 1 - u)
    ph = (yy / S * 16 + d * 3.0) % 1.0
    line = np.clip(1.6 * np.abs(ph - 0.5) * 2 - 0.35, 0, 1)
    seam = np.clip(np.minimum(u, 1 - u) / 0.05, 0.55, 1)
    r = np.random.RandomState(2); n = r.rand(S, S)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))).astype(float) / 255
    k = (line * 0.75 + (n - .5) * 1.0 + .12) * seam
    k = np.clip(k, 0, 1)[..., None]
    a = np.array([62, 46, 34.]); b = np.array([146, 116, 86.])
    Image.fromarray((a + (b - a) * k).astype(np.uint8)).save(f"{T}/herring.png")
def knit(name, base, dark, light):
    S = 512; yy, xx = np.mgrid[0:S, 0:S].astype(float)
    cols = 4; cw = S / cols; u = (xx % cw) / cw
    a = np.abs(u - .5) * 2                      # 0 centre of the cable, 1 = gutter
    ph = (yy / S * 9 + a * 0.75) % 1.0           # V stitches
    st = np.sin(ph * math.pi) ** 0.6
    h = st * np.clip((1 - a) / .22, 0, 1) * (0.55 + .45 * np.clip(a / .12, 0, 1))
    h = h * .8 + .2 * (1 - a)
    im = Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)); im.save(f"{T}/{name}_h.png")
    h = np.asarray(im).astype(float)[..., None] / 255
    d, l = np.array(dark, float), np.array(light, float)
    Image.fromarray((d + (l - d) * np.clip(h * 1.5, 0, 1)).astype(np.uint8)).save(f"{T}/{name}.png")

# ---------------------------------------------------------------- pennant
# ---------------------------------------------------------------- set textures (background pass): baked, so the shaders stay cheap
FELT = (46, 60, 92); CREAM = (236, 228, 216)
def _stretch(rs, w, h, nx, ny): return np.asarray(Image.fromarray((rs.rand(ny, nx) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(float) / 255 - .5
def wood_col(name="wood_col", base=(108, 64, 41), S_=1536, seed=3):
    """veneer, grain along v, 3.2 world units wide: soft tone bands + fine wavy dark streaks, seams barely visible"""
    rs = np.random.RandomState(seed); n = .12 * _stretch(rs, S_, S_, 14, 2) + .20 * _stretch(rs, S_, S_, 40, 3) + .09 * _stretch(rs, S_, S_, 110, 4) + .05 * _stretch(rs, S_, S_, 380, 7)
    st = _stretch(rs, S_, S_, 120, 5); n -= np.clip(st - .26, 0, 1) * .8; yy, xx = np.mgrid[0:S_, 0:S_]
    dx = (_stretch(rs, S_, S_, 9, 12) * 16).astype(int); n = n[yy, (xx + dx) % S_]; x = 0
    while x < S_:
        w = rs.randint(200, 330); n[:, x:x + w] += rs.uniform(-.035, .035); n[:, max(0, x - 1):x + 2] -= .09; x += w
    f_ = np.linspace(0, 1, 300)[:, None]; n[:300] = n[:300] * f_ + n[-300:][::-1] * (1 - f_)          # tiles along the grain
    a = np.array(base) * (1 + n * 1.25)[..., None]; a[..., 0] *= 1 + .05 * _stretch(rs, S_, S_, 20, 3)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)).save(f"{T}/{name}.png")
def ceil_tile():
    """2x2 acoustic tiles, neutral (multiplied by the ceiling's painted light). vertical joints thin, horizontal ones wider"""
    S_ = 1024; rs = np.random.RandomState(5); a = .93 + .05 * _stretch(rs, S_, S_, 9, 9) + .06 * _stretch(rs, S_, S_, 260, 260); h = S_ // 2
    for i in (0, 1):
        for j in (0, 1): a[i * h:(i + 1) * h, j * h:(j + 1) * h] *= rs.uniform(.97, 1.03)
    m = np.zeros((S_, S_)); 
    for k in (0, h): m[:, k:k + 26] = .34; m[k:k + 38, :] = np.maximum(m[k:k + 38, :], .42)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(float) / 255
    Image.fromarray(np.clip(a * (1 - m) * 255, 0, 255).astype(np.uint8)).convert("RGB").save(f"{T}/ceil_tile.png")
def floor_tex():
    """8x8 tiles: cream on the checker's even squares, two worn browns on the odd ones"""
    S_ = 1024; q = S_ // 8; rs = np.random.RandomState(9); a = np.zeros((S_, S_, 3))
    for i in range(8):
        for j in range(8):
            c = (212, 182, 140) if (i + j) % 2 == 0 else ((84, 66, 52), (66, 52, 42), (98, 78, 60))[rs.randint(3)]
            a[i * q:(i + 1) * q, j * q:(j + 1) * q] = np.array(c) * rs.uniform(.94, 1.04)
    a *= (1 + .10 * _stretch(rs, S_, S_, 40, 40) + .07 * _stretch(rs, S_, S_, 260, 260))[..., None]
    for k in range(8): a[:, k * q:k * q + 2] *= .6; a[k * q:k * q + 2, :] *= .6
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{T}/floor.png")
def _script(d, x, y, sz, n, ink, seed, step=1.02):
    """a column of brush characters, small and never meant to be read"""
    r = random.Random(seed); f = F("simkai.ttf", sz)
    for i in range(n): d.text((x + r.uniform(-.05, .05) * sz, y + i * sz * step), r.choice("永和春山水茶香竹雲月風花安樂壽喜福長年"), font=f, fill=ink, stroke_width=max(1, sz // 26), stroke_fill=ink)
def notes():
    def paper(w, h, c):
        rs = np.random.RandomState(w + h); a = np.array(c) * (1 + .06 * _stretch(rs, w, h, 5, 7) + .04 * _stretch(rs, w, h, 60, 80))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    def out(im, n, b=2.2): b *= 1.7; im.filter(ImageFilter.GaussianBlur(b)).save(f"{T}/{n}.png")
    im = paper(260, 680, (204, 38, 18)); d = ImageDraw.Draw(im); _script(d, 138, 30, 92, 6, (62, 16, 10), 1); _script(d, 34, 120, 74, 5, (70, 18, 12), 2); out(im, "scroll_red", 3)
    im = paper(260, 600, (224, 188, 148)); d = ImageDraw.Draw(im); _script(d, 86, 30, 78, 7, (96, 78, 64), 3); out(im, "scroll_cream", 3)
    im = paper(300, 460, (228, 192, 156)); d = ImageDraw.Draw(im); d.ellipse([34, 96, 130, 192], fill=(176, 92, 48)); d.ellipse([34, 246, 134, 346], fill=(104, 88, 74)); _script(d, 176, 30, 84, 5, (80, 64, 54), 4, .92); out(im, "note_circ", 3)
    im = paper(260, 420, (228, 194, 160)); d = ImageDraw.Draw(im); _script(d, 146, 26, 66, 5, (92, 76, 64), 5); _script(d, 44, 120, 56, 4, (110, 92, 80), 6); out(im, "note_text", 3); im.save(f"{T}/scroll_art.png")
    im = paper(260, 520, (222, 190, 158)); d = ImageDraw.Draw(im)
    for k in range(6): a = k * math.pi / 3; d.ellipse([130 + 40 * math.cos(a) - 34, 150 + 40 * math.sin(a) - 34, 130 + 40 * math.cos(a) + 34, 150 + 40 * math.sin(a) + 34], fill=(196, 84, 48))
    for x, y, r in ((90, 320, 46), (160, 370, 40), (100, 430, 34)): d.ellipse([x - r, y - r * .7, x + r, y + r * .7], fill=(120, 116, 96))
    out(im, "note_flower", 4)
    im = paper(240, 460, (150, 132, 92)); d = ImageDraw.Draw(im)
    for k in range(9): d.rectangle([34, 40 + k * 34, 34 + (150, 120, 170, 90)[k % 4], 50 + k * 34], fill=(104, 92, 66))
    d.rectangle([10, 370, 230, 446], fill=(104, 116, 124)); out(im, "note_green", 3)
    im = paper(200, 420, (74, 44, 40)); d = ImageDraw.Draw(im); d.ellipse([50, 60, 150, 170], fill=(110, 70, 52)); d.rectangle([40, 240, 160, 330], fill=(98, 62, 50)); out(im, "note_dark", 5)
def landscape():
    """muted ink landscape: dusky sky, a crane, pale mist, dark pines and a stone-coloured pond"""
    W, H_ = 900, 860; rs = np.random.RandomState(8); im = Image.new("RGB", (W, H_)); d = ImageDraw.Draw(im)
    for y in range(H_): k = y / H_; d.line([(0, y), (W, y)], fill=(int(120 - 18 * k), int(92 - 14 * k), int(80 - 22 * k)))
    d.polygon([(110, 230), (190, 205), (250, 222), (310, 214), (250, 240), (180, 246)], fill=(58, 44, 38))
    def blob(p, c): d.polygon(p, fill=c)
    blob([(0, 420), (120, 370), (260, 400), (330, 460), (470, 440), (620, 470), (900, 420), (900, 520), (0, 520)], (150, 124, 104))
    blob([(0, 500), (200, 470), (420, 520), (640, 480), (900, 520), (900, 860), (0, 860)], (66, 66, 40))
    for x, y, a, b, c in ((250, 560, 280, 62, (36, 34, 24)), (700, 540, 190, 40, (92, 86, 54)), (560, 700, 330, 92, (122, 112, 80)), (470, 690, 90, 40, (150, 124, 96)), (160, 780, 250, 90, (48, 50, 32)), (820, 800, 200, 60, (140, 128, 100))): d.ellipse([x - a, y - b, x + a, y + b], fill=c)
    im = im.filter(ImageFilter.GaussianBlur(7)); a = np.asarray(im).astype(float) * (1 + .16 * _stretch(rs, W, H_, 70, 60))[..., None]; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{T}/landscape.png")
def menu():
    """seven small lit boards in red frames: food photos alternate with text boards"""
    n, pw, H_ = 7, 400, 336; W = n * pw; im = Image.new("RGB", (W, H_), (150, 20, 18)); d = ImageDraw.Draw(im); ink = (120, 92, 84); r = random.Random(6)
    def plate(cx, cy, a): d.ellipse([cx - a, cy - a * .22, cx + a, cy + a * .30], fill=(204, 196, 186)); d.ellipse([cx - a * .9, cy - a * .20, cx + a * .9, cy + a * .2], fill=(232, 226, 216))
    def burger(cx, cy, k):
        plate(cx, cy + 66 * k, 150 * k); d.rounded_rectangle([cx - 104 * k, cy + 24 * k, cx + 104 * k, cy + 74 * k], 24 * k, fill=(206, 134, 58)); d.rounded_rectangle([cx - 112 * k, cy + 6 * k, cx + 112 * k, cy + 36 * k], 14 * k, fill=(110, 58, 32))
        d.polygon([(cx - 114 * k, cy + 4 * k), (cx + 114 * k, cy + 4 * k), (cx + 60 * k, cy + 28 * k), (cx + 6 * k, cy + 8 * k), (cx - 54 * k, cy + 28 * k)], fill=(246, 186, 56)); d.rounded_rectangle([cx - 110 * k, cy - 10 * k, cx + 110 * k, cy + 8 * k], 8 * k, fill=(204, 62, 40))
        for i in range(9): x = cx - 116 * k + i * 27 * k; d.ellipse([x, cy - 24 * k, x + 34 * k, cy - 2 * k], fill=(122, 160, 62))
        d.pieslice([cx - 108 * k, cy - 104 * k, cx + 108 * k, cy + 72 * k], 180, 360, fill=(216, 142, 62)); d.ellipse([cx - 66 * k, cy - 92 * k, cx + 34 * k, cy - 46 * k], fill=(234, 170, 92))
    def food(cx, cy, k, pal):
        plate(cx, cy + 50 * k, 150 * k)
        for i in range(34): a = r.uniform(0, 6.28); q = r.random() ** .5; x, y = cx + 104 * k * q * math.cos(a), cy + 18 * k + 34 * k * q * math.sin(a); w = r.uniform(16, 32) * k; d.ellipse([x - w, y - w * .6, x + w, y + w * .6], fill=r.choice(pal))
    for i in range(n):
        x0, x1 = i * pw + 13, (i + 1) * pw - 13; d.rectangle([x0, 20, x1, H_ - 20], fill=(246, 232, 216)); cx = (x0 + x1) / 2; f = F("msyhbd.ttc", 34)
        if i in (0, 2, 4, 6):
            d.text((cx - 88, 32), ("海鲜 小炒", "", "什锦 炒饭", "", "招牌 汉堡", "", "香脆 春卷")[i], font=f, fill=ink)
            burger(cx, 196, 1.0) if i == 4 else food(cx, 196, 1.05, [(232, 160, 60), (214, 104, 52), (134, 164, 74), (240, 200, 110)] if i != 2 else [(236, 206, 130), (226, 180, 90), (150, 170, 90), (206, 90, 60)])
        else:
            d.rectangle([x0 + 26, 38, x0 + 190, 52], fill=(190, 84, 70))
            for q in range(8): y = 76 + q * 27; d.rectangle([x0 + 26, y, x0 + 26 + r.randint(90, 190), y + 7], fill=(172, 146, 134)); d.rectangle([x1 - 76, y - 3, x1 - r.randint(28, 42), y + 9], fill=(150, 122, 112))
    im.filter(ImageFilter.GaussianBlur(1.6)).save(f"{T}/menu.png")
def lantern_orn():
    """one sixth of the paper: u centred on a rib with the painted motif, plain rib on the tile edge. white = paper, dark = ink"""
    s = 2; W, H_ = 512 * s, 1024 * s; im = Image.new("L", (W, H_), 255); d = ImageDraw.Draw(im); c = W / 2; q = .80
    for y in range(0, H_, 46 * s): d.line([(0, H_ - y), (W, H_ - y)], fill=236, width=5 * s)         # paper hoops
    d.line([(c, 0), (c, H_)], fill=40, width=17 * s); d.rectangle([0, 0, 8 * s, H_], fill=50); d.rectangle([W - 8 * s, 0, W, H_], fill=50)
    Y = lambda v: H_ - (v * q + 8) * s                                     # v = height above the bottom ring
    def dot(x, v, r, e=1.0): d.ellipse([c + (x - r) * q * s, Y(v) - r * q * e * s, c + (x + r) * q * s, Y(v) + r * q * e * s], fill=0)
    def curl(sg, pts, w0, w1):
        n = 40; P = [(np.interp(t, np.linspace(0, 1, len(pts)), [p[0] for p in pts]), np.interp(t, np.linspace(0, 1, len(pts)), [p[1] for p in pts])) for t in np.linspace(0, 1, n)]
        for i, (x, v) in enumerate(P): dot(sg * x, v, w0 + (w1 - w0) * i / n)
    for sg in (-1, 1):
        curl(sg, [(0, 252), (34, 292), (74, 296), (104, 268), (108, 236), (88, 222), (70, 236)], 20, 11)
        curl(sg, [(0, 150), (30, 182), (66, 184), (88, 160), (76, 138)], 18, 9); curl(sg, [(0, 70), (40, 92), (84, 84), (112, 58), (98, 40)], 18, 10); dot(sg * 36, 224, 12); dot(sg * 40, 124, 13)
    curl(1, [(0, 20), (0, 320)], 17, 13); dot(0, 318, 26, 1.1); dot(0, 212, 24); dot(0, 118, 22)
    im.resize((512, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)).save(f"{T}/lantern_orn.png")
def pennant():
    """felt sheet; u = length, v = hoist height. Crest and YALE sized and placed from the original (letters .29-.68 of the length)"""
    s = 2; W, Hh = 1500, 800; im = Image.new("RGB", (W * s, Hh * s), FELT); d = ImageDraw.Draw(im); wh = CREAM
    LW, LH = 640, 232; t = Image.new("L", (LW * s, LH * s), 0); q = ImageDraw.Draw(t); st, sf = 46, 27
    R = lambda a, b, c, e: q.rectangle([a * s, b * s, c * s, e * s], fill=255); G = lambda *p: q.polygon([(a * s, b * s) for a, b in p], fill=255); h = LH
    x = 0; G((x + 26, 8), (x + 80, 8), (x + 114, h * .58), (x + 68, h * .60)); G((x + 118, 8), (x + 156, 8), (x + 114, h * .62), (x + 76, h * .56)); R(x + 66, h * .54, x + 66 + st, h); R(x, 0, x + 88, sf); R(x + 104, 0, x + 174, sf); R(x + 40, h - sf, x + 138, h)          # Y
    x = 146; G((x + 72, 0), (x + 118, 0), (x + 170, h - 6), (x + 118, h - 6)); G((x + 72, 0), (x + 96, 0), (x + 50, h - 6), (x + 20, h - 6)); R(x + 46, h * .60, x + 128, h * .72); R(x + 2, h - sf, x + 72, h); R(x + 98, h - sf, x + 190, h)                                       # A
    x = 344; R(x + 20, 0, x + 20 + st, h); R(x, 0, x + 88, sf); R(x, h - sf * 1.15, x + 138, h); R(x + 112, h * .62, x + 138, h)                                                                                                                                                       # L
    x = 492; R(x + 20, 0, x + 20 + st, h); R(x, 0, x + 148, sf * 1.1); R(x, h - sf * 1.15, x + 148, h); R(x + 122, 0, x + 148, h * .32); R(x + 122, h * .66, x + 148, h); R(x + 60, h * .42, x + 104, h * .55); R(x + 90, h * .34, x + 108, h * .64)                                     # E
    t = t.resize((int(588 * s), int(212 * s)), Image.LANCZOS).rotate(4.2, Image.BICUBIC, expand=True); im.paste(Image.new("RGB", t.size, wh), (int(430 * s), int(196 * s)), t); d = ImageDraw.Draw(im)
    cx, cy, kx, ky = 216, 374, 1.26, 1.34      # crest, drawn on a 260 x 340 field and stretched the way the original's is
    def L(p, w): d.line([((cx + a * kx) * s, (cy + b * ky) * s) for a, b in p], fill=wh, width=int(w * s), joint="curve")
    sh = [(-78, -84), (78, -84), (78, 4)] + [(78 * math.cos(a) ** .8, 4 + 104 * math.sin(a)) for a in [i / 14 * math.pi / 2 for i in range(1, 14)]] + [(0, 112)] + [(-78 * math.cos(a) ** .8, 4 + 104 * math.sin(a)) for a in [i / 14 * math.pi / 2 for i in range(13, 0, -1)]] + [(-78, 4), (-78, -84)]
    L(sh, 7); L([(a * .88, b * .88 + 1) for a, b in sh], 3)
    d.polygon([((cx + a * kx) * s, (cy + b * ky) * s) for a, b in ((-56, -52), (-10, -56), (0, -48), (10, -56), (56, -52), (56, 32), (10, 28), (0, 38), (-10, 28), (-56, 32))], fill=wh)
    for sg in (-1, 1):
        for r in range(5): y0 = -42 + 14 * r; d.line([((cx + sg * 10 * kx) * s, (cy + y0 * ky) * s), ((cx + sg * 48 * kx) * s, (cy + (y0 + 2) * ky) * s)], fill=FELT, width=int((7 if r % 2 else 5) * s))
        d.line([(cx * s, (cy - 46 * ky) * s), (cx * s, (cy + 34 * ky) * s)], fill=FELT, width=5 * s)
        arc = [(sg * 116 * math.cos(math.radians(a)), 128 * math.sin(math.radians(a))) for a in range(-52, 64, 6)]; L(arc, 4)
        for i, a in enumerate(range(-50, 62, 9)):
            x, y = sg * 116 * math.cos(math.radians(a)), 128 * math.sin(math.radians(a))
            for off, ln in ((-.75, 26), (.75, 24)): b = math.radians(a) - math.pi / 2 + off; ex, ey = x + sg * ln * math.cos(b), y + ln * math.sin(b); mx, my = (x + ex) / 2, (y + ey) / 2; nx, ny = -(ey - y) * .22, (ex - x) * .22; L([(x, y), (mx + nx, my + ny), (ex, ey), (mx - nx, my - ny), (x, y)], 3.4)
    for sy in (-1, 1):       # ribbons with folded ends
        y = sy * 140; bw = 17; top = [(-74, y + 10 - bw), (-38, y - 1 - bw), (0, y - 5 - bw), (38, y - 1 - bw), (74, y + 10 - bw)]; band = top + [(a, b + 2 * bw) for a, b in top[::-1]]
        for sg in (-1, 1): e = [(sg * 66, y + 2), (sg * 104, y + 16), (sg * 92, y + 28), (sg * 106, y + 44), (sg * 70, y + 32)]; d.polygon([((cx + a * kx) * s, (cy + b * ky) * s) for a, b in e], fill=FELT); L(e + e[:1], 4)
        d.polygon([((cx + a * kx) * s, (cy + b * ky) * s) for a, b in band], fill=FELT); L(band + band[:1], 5); ft = F("georgiab.ttf", 23 * s); tw = d.textlength("UNIVERSITY", ft); d.text((cx * s - tw / 2, (cy + (y - 3) * ky) * s - 14 * s), "UNIVERSITY", font=ft, fill=wh)
    im = im.resize((W, Hh), Image.LANCZOS); rs = np.random.RandomState(1); a = np.asarray(im).astype(float) * (1 + .10 * _stretch(rs, W, Hh, 24, 14) + .08 * _stretch(rs, W, Hh, 420, 230))[..., None] + rs.normal(0, 3.5, (Hh, W))[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{T}/pennant.png")
def set_textures(): wood_col(); ceil_tile(); floor_tex(); notes(); landscape(); menu(); lantern_orn(); pennant()

def test():
    W, H_ = 640, 900; im = Image.new("RGB", (W, H_), (246, 240, 178)); d = ImageDraw.Draw(im); k = (30, 26, 22)
    f = F("segoeprb.ttf", 130); d.text((60, 60), "TEST", font=f, fill=k, stroke_width=4, stroke_fill=k); d.line([(440, 60), (580, 40)], fill=k, width=9)
    d.line([(60, 280), (580, 280)], fill=k, width=10); d.line([(60, 310), (580, 310)], fill=k, width=4)
    for i, y in enumerate((390, 470, 560, 660)): d.line([(70, y), (110, y)], fill=k, width=8); d.line([(140, y), (300 + 60 * (i % 2), y)], fill=k, width=8)
    d.text((390, 590), "A+", font=F("segoeprb.ttf", 110), fill=(190, 40, 30))
    for i in range(9): d.line([(70 + i * 56, 820), (92 + i * 56, 836)], fill=k, width=12)
    im.save(f"{T}/test.png")
# ---------------------------------------------------------------- faces (whole head front, 10 px per sheet px)
K = 10
D = {  # head size, face rect offset inside head, decal size, eye boxes in decal px, mouth centre + width, brows
 "TEEN": dict(h=(130, 118), f=(5, 26), eyes=[(118, 60, 186, 156), (262, 60, 330, 156)], m=(61, 79, 22), brow=[(30, 53), (70, 92)], by=30, bw=5.2, col=(32, 27, 24)),
 "GRANDPA": dict(h=(130, 122), f=(7, 30), eyes=[(140, 60, 208, 150), (290, 60, 358, 150)], m=(69, 91, 27), brow=[(27, 53), (76, 103)], by=36, bw=7, col=(214, 220, 226)),
 "GRANDMA": dict(h=(123, 124), f=(3, 10), eyes=[(104, 140, 180, 228), (280, 140, 360, 228)], m=(60.5, 92, 27), brow=[(28, 50), (72, 95)], by=36, bw=4.6, col=(142, 142, 146)),
 "MOM": dict(h=(122, 122), f=(3, 30), eyes=[(102, 62, 180, 156), (264, 62, 342, 156)], m=(58.5, 93, 34), brow=[(27, 50), (68, 92)], by=36, bw=2.6, col=(34, 28, 26)),
 "GIRL": dict(h=(131, 128), f=(4, 36), eyes=[(108, 78, 202, 178), (316, 78, 402, 178)], m=(68, 96, 42), brow=[(31, 55), (80, 104)], by=48, bw=3.2, col=(30, 25, 22)),
}
EXPR = ["smile", "grin", "open", "frown", "flat", "smirk", "worried", "sad", "shock", "angry", "squint"]
def fill_holes(m):
    im = Image.fromarray((np.pad(m, 1) * 255).astype(np.uint8)).copy(); ImageDraw.floodfill(im, (0, 0), 128)
    return (np.asarray(im)[1:-1, 1:-1] != 128)
def eye_layer(cid, e):
    c = D[cid]; src = np.asarray(Image.open(f"{CH}/{cid}/tex/face_smile.png").convert("RGBA")).astype(float)
    Wc, Hc = c["h"][0] * K, c["h"][1] * K
    out = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    for (x0, y0, x1, y1) in c["eyes"]:
        p = src[y0:y1, x0:x1]; lum = p[..., :3].mean(-1); a = p[..., 3] > 128
        dark = a & (lum < 88)
        im = Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
        if cid == "GRANDMA": im = im.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
        m = fill_holes(np.asarray(im) > 128)
        # largest blob only
        best = None; seen = np.zeros(m.shape, bool)
        for sy, sx in zip(*np.nonzero(m)):
            if seen[sy, sx]: continue
            t = Image.fromarray((m * 255).astype(np.uint8)).copy(); ImageDraw.floodfill(t, (int(sx), int(sy)), 100); b = np.asarray(t) == 100; seen |= b
            if best is None or b.sum() > best.sum(): best = b
        m = best; gl = m & a & (lum > 150)
        if gl.sum(): gy, gx = np.nonzero(gl); g = (gx.mean(), gy.mean(), max(5.5, math.sqrt(gl.sum() / math.pi) * 1.15))
        else: g = (m.shape[1] * .58, m.shape[0] * .34, 8)
        if cid == "GRANDMA": g = (g[0], np.nonzero(m)[0].min() + (np.nonzero(m)[0].max() - np.nonzero(m)[0].min()) * .3, 8.5)
        s = K / 4; w, h = int(m.shape[1] * s * 2), int(m.shape[0] * s * 2)
        M = Image.fromarray((m * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5)).point(lambda v: max(0, min(255, int((v - 110) * 8))))
        E = Image.new("RGBA", (w, h), (30, 25, 22, 0)); g2 = np.linspace(0, 1, h)[:, None]
        col = np.zeros((h, w, 3)) + np.array([24, 20, 18]) + g2[..., None] * np.array([26, 22, 20])
        E = Image.fromarray(np.dstack([col, np.asarray(M)]).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(E)
        gx, gy, gr = [v * s * 2 for v in g]; d.ellipse([gx - gr, gy - gr * 1.15, gx + gr, gy + gr * 1.15], fill=(252, 250, 246, 255))
        E = E.resize((w // 2, h // 2), Image.LANCZOS)
        px, py = int((c["f"][0] + x0 / 4) * K), int((c["f"][1] + y0 / 4) * K)
        if e == "shock":
            n = E.resize((int(E.width * 1.12), int(E.height * 1.15)), Image.LANCZOS); px -= (n.width - E.width) // 2; py -= (n.height - E.height) // 2; E = n
        if e == "squint":
            n = E.resize((E.width, int(E.height * .34)), Image.LANCZOS); py += int(E.height * .36); E = n
            d = ImageDraw.Draw(out); d.arc([px - 4, py - 16, px + E.width + 4, py + 50], 200, 340, fill=(150, 92, 66, 255), width=9)
        out.alpha_composite(E, (max(0, px), max(0, py)))
    return out
def face(cid, e, talk):
    c = D[cid]; Wc, Hc = c["h"][0] * K, c["h"][1] * K; s = 2
    im = Image.new("RGBA", (Wc * s, Hc * s), (200, 120, 90, 0)); d = ImageDraw.Draw(im); q = K * s
    def line(p, w, col):
        p = [(x * q, y * q) for x, y in p]; r = w * q / 2; d.line(p, fill=col, width=int(w * q), joint="curve")
        for x, y in (p[0], p[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    def bez(a, b, c_, n=24): return [((1-t)**2*a[0] + 2*t*(1-t)*b[0] + t*t*c_[0], (1-t)**2*a[1] + 2*t*(1-t)*b[1] + t*t*c_[1]) for t in [i / n for i in range(n + 1)]]
    def taper(p, w0, w1, col):
        n = len(p)
        for i in range(n - 1):
            u = i / (n - 1); w = w0 + (w1 - w0) * abs(2 * u - 1) ** 2; line([p[i], p[i + 1]], w, col)
    wr = (176, 112, 80, 235) if cid == "GRANDPA" else (168, 108, 76, 225)
    if cid in ("GRANDPA", "GRANDMA"):   # wrinkles
        cx = c["h"][0] / 2; y0 = 17 if cid == "GRANDPA" else 20
        for k, (w, y) in enumerate(((40, y0), (50, y0 + 5.5), (34, y0 + 11))): taper(bez((cx - w / 2, y + 1), (cx - 2, y - 2.6 + k), (cx + w / 2, y + 1)), 1.0, .25, wr)
        (ex0, ey), (ex1, _) = [((c["f"][0] + (b[0] + b[2]) / 8), c["f"][1] + (b[1] + b[3]) / 8) for b in c["eyes"]]
        for sx, ex in ((-1, ex0), (1, ex1)):
            taper(bez((ex - 6, ey + 14), (ex, ey + 17.5), (ex + 6, ey + 14)), 1.0, .3, wr)
            o = 15 if cid == "GRANDPA" else 20
            for dy, r in ((-1, -2.4), (4, .3), (9, 3)): taper(bez((ex + sx * o, ey + dy), (ex + sx * (o + 3), ey + dy + r * .4), (ex + sx * (o + 6), ey + dy + r)), .8, .3, wr)
        mx, my, mw = c["m"]
        if cid == "GRANDPA":
            for sx in (-1, 1): taper(bez((cx + sx * 45, 75), (cx + sx * 50, 80), (cx + sx * 49.5, 90)), 1.5, .3, wr)
            taper(bez((mx - 6, my + 12), (mx, my + 13.5), (mx + 6, my + 12)), 1.0, .4, wr)
        else:
            for sx in (-1, 1): taper(bez((cx + sx * 15, my - 14), (cx + sx * 24, my - 10), (cx + sx * 24, my + 3)), 1.4, .3, wr)
    # brows
    tilt = {"worried": -3.2, "sad": -4, "angry": 4.5, "frown": 2.0 if cid == "TEEN" else -2, "shock": -.5, "open": -.5, "grin": -.5}.get(e, 0.0)
    lift = {"shock": -3, "open": -1.5, "grin": -1.0, "angry": 2}.get(e, 0)
    if cid == "GIRL": tilt = {"smile": 4, "smirk": 5, "angry": 6, "grin": 1.0}.get(e, tilt)
    col = c["col"] + (255,)
    if cid == "GRANDPA":
        src = Image.open(f"{CH}/{cid}/tex/face_smile.png").convert("RGBA")
        for (x0, x1), sgn in (((88, 218), 1), ((282, 408), -1)):
            b = src.crop((x0, 5, x1, 68)); a = np.asarray(b).astype(float); sk = (a[..., 0] - a[..., 2]) > 34
            al = Image.fromarray(np.where(sk, 0, a[..., 3]).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)); rgb = a[..., :3] * .55 + np.array([226, 230, 236]) * .45
            b = Image.fromarray(np.dstack([rgb, np.asarray(al)]).astype(np.uint8), "RGBA").resize(((x1 - x0) * K * s // 4, 63 * K * s // 4), Image.BICUBIC).rotate(-sgn * tilt * 2.2, Image.BICUBIC)
            im.alpha_composite(b, (int((c["f"][0] + x0 / 4) * q), int((c["f"][1] + 5 / 4 + lift) * q)))
    else:
        for (x0, x1), sgn in zip(c["brow"], (1, -1)):
            y = c["by"] + lift + (-2.4 if e == "smirk" and sgn < 0 else 0); xi, xo = (x1, x0) if sgn > 0 else (x0, x1)
            arch = 1.2 if cid == "TEEN" else 5.5 if cid in ("MOM",) else 3.5
            p = bez((xi, y + tilt), ((xi + xo) / 2 + sgn * -2, y - arch * 1.3), (xo, y + (1.5 if cid == "MOM" else 0) - tilt * .3))
            if cid == "TEEN": line(p, c["bw"] * .82, col)
            else: taper(p, c["bw"], c["bw"] * .35, col)
    # mouth
    mx, my, mw = c["m"]; k = (34, 24, 21, 255); lw = {"TEEN": 2.5, "GIRL": 2.3, "MOM": 1.6, "GRANDMA": 2.2, "GRANDPA": 2.6}[cid]
    lip = (206, 112, 104, 255) if cid == "MOM" else (178, 88, 72, 235)
    def openm(w, h, teeth=True, flat=.18):
        up = bez((mx - w / 2, my - h * .4), (mx, my - h * (.4 - flat)), (mx + w / 2, my - h * .4)); lo = bez((mx + w / 2, my - h * .4), (mx, my + h * 1.55), (mx - w / 2, my - h * .4))
        if cid == "MOM": d.polygon([((x - mx) * q * 1.12 + mx * q, (y - my) * q * 1.22 + my * q) for x, y in up + lo], fill=lip)
        d.polygon([(x * q, y * q) for x, y in up + lo], fill=(48, 16, 16, 255))
        msk = Image.new("L", im.size, 0); ImageDraw.Draw(msk).polygon([(x * q, y * q) for x, y in up + lo], fill=255)
        o = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(o)
        od.ellipse([(mx - w * .3) * q, (my + h * .25) * q, (mx + w * .3) * q, (my + h * 1.0) * q], fill=(208, 78, 76, 255))
        if teeth: od.rectangle([(mx - w) * q, (my - h) * q, (mx + w) * q, (my - h * .08) * q], fill=(250, 248, 242, 255))
        o.putalpha(Image.fromarray(np.minimum(np.asarray(o)[..., 3], np.asarray(msk)))); im.alpha_composite(o)
        line(up + lo[1:], lw * .8, k)
    def oval(w, h): d.ellipse([(mx - w / 2 - 1) * q, (my - h / 2 - 1) * q, (mx + w / 2 + 1) * q, (my + h / 2 + 1) * q], fill=k); d.ellipse([(mx - w * .3) * q, (my + h * .05) * q, (mx + w * .3) * q, (my + h * .48) * q], fill=(190, 70, 66, 255))
    if e == "shock": oval(9, 13)
    elif talk: openm(mw * (.95 if e in ("grin", "open") else .72), 9 if e in ("grin", "open") else 7, e in ("grin", "open", "smile"))
    elif e == "open": openm(mw * .95, 11)
    elif e == "grin":
        if cid in ("GIRL",):
            up = bez((mx - mw * .5, my - 5), (mx, my + 1.5), (mx + mw * .5, my - 6)); lo = bez((mx + mw * .5, my - 6), (mx + 2, my + 14), (mx - mw * .5, my - 5))
            d.polygon([(x * q, y * q) for x, y in up + lo], fill=(252, 250, 244, 255)); line(up, lw, k); line(lo, lw, k)
            line(bez((mx + mw * .5 - 2.5, my - 9), (mx + mw * .5 + 1, my - 8), (mx + mw * .5 + 2, my - 4)), lw * .8, k); line(bez((mx - mw * .5 + 2, my - 8), (mx - mw * .5 - 1.5, my - 7), (mx - mw * .5 - 2, my - 3)), lw * .8, k)
        else: openm(mw * 1.05, 9)
    elif e in ("frown", "sad", "angry", "worried"):
        w = mw * (.8 if e != "worried" else .6)
        p = bez((mx - w / 2, my + 3), (mx, my - 5), (mx + w / 2, my + 3))
        if cid == "MOM": d.polygon([(x * q, y * q) for x, y in p[3:-3] + bez((mx + w * .35, my + 1), (mx, my + 6), (mx - w * .35, my + 1))], fill=lip); 
        line(p, lw, k)
    elif e == "flat":
        w = mw * .8
        if cid in ("MOM", "GRANDMA"):
            up = bez((mx - w / 2, my), (mx - w * .2, my - 5), (mx, my - 2.4)) + bez((mx, my - 2.4), (mx + w * .2, my - 5), (mx + w / 2, my)); lo = bez((mx + w / 2, my), (mx, my + 7), (mx - w / 2, my))
            d.polygon([(x * q, y * q) for x, y in up + lo], fill=lip)
        taper(bez((mx - w / 2, my + .4), (mx, my - .4), (mx + w / 2, my + .4)), lw * .8, lw * .4, k)
    else:   # smile / smirk / squint
        r = {"smirk": 1}.get(e, 0); w = mw
        a, b, z = (mx - w / 2, my - 3 + 4 * r), (mx + 1 + 2 * r, my + 8), (mx + w / 2, my - 3 - 3 * r)
        if cid == "TEEN": a, b, z = (mx - 9, my + 1), (mx + 3, my + 7), (mx + 12, my - 6 - 2 * r)
        if cid == "GRANDPA": openm(mw * .95, 6, e == "squint")
        else:
            p = bez(a, b, z)
            if cid == "MOM":
                up = bez((mx - w * .38, my - .5), (mx - w * .16, my - 6.5), (mx, my - 3.6)) + bez((mx, my - 3.6), (mx + w * .16, my - 6.5), (mx + w * .38, my - .5)); lo = bez((mx + w * .38, my - .5), (mx, my + 13), (mx - w * .38, my - .5))
                d.polygon([(x * q, y * q) for x, y in up + lo], fill=lip)
            line(p, lw, k)
            if cid == "GIRL": line([(z[0] - 1.8, z[1] - 2), (z[0] + 2.2, z[1] + 1.2)], lw, k)
    im = im.resize((Wc, Hc), Image.LANCZOS)
    if cid == "GIRL":
        bl = Image.new("L", (Wc, Hc), 0); bd = ImageDraw.Draw(bl)
        for bx in (28, 107): bd.ellipse([(bx - 13) * K, 76 * K, (bx + 13) * K, 94 * K], fill=90)
        bl = bl.filter(ImageFilter.GaussianBlur(50)); B = Image.new("RGBA", (Wc, Hc), (226, 110, 92, 0)); B.putalpha(bl); B.alpha_composite(im); im = B
    return im
def faces():
    for cid in D:
        for e in EXPR:
            el = eye_layer(cid, e)
            for t in (False, True):
                im = face(cid, e, t); im.alpha_composite(el); im.save(f"{T}/{cid}_{e}{'_talk' if t else ''}.png")
if __name__ == "__main__":
    herring(); knit("knitG", 0, (58, 94, 62), (92, 140, 94)); knit("knitY", 0, (178, 124, 46), (238, 190, 86))
    set_textures(); test()
    faces()
    S = Image.new("RGB", (1500, 1500), (236, 182, 142))
    for i, c in enumerate(D):
        for j, e in enumerate(["smile", "grin", "flat", "smirk", "squint"]):
            f = Image.open(f"{T}/{c}_{e}.png").resize((300, 285), Image.LANCZOS); S.paste(f, (i * 300, j * 300), f)
    S.save(f"{H}/work/faces2.png")
    S = Image.new("RGB", (2000, 1500)); x = 0
    for i, n in enumerate(["pennant", "menu", "landscape", "test", "scroll_red", "scroll_cream", "scroll_art", "herring", "knitG", "knitY", "lantern_orn"]):
        t = Image.open(f"{T}/{n}.png").convert("RGB"); t.thumbnail((660, 360)); S.paste(t, (i % 3 * 660, i // 3 * 370))
    S.save(f"{H}/work/tex2.png")
