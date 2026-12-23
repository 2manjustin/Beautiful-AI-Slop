"""set_tex.py - pictures for set_kit: text signs, pennants with any word, windows per mood, sharp posters. Each file is made once and cached in tex/kit_*.png."""
import os, math, random, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, "tex"); FD = "C:/Windows/Fonts/"
FELT = (46, 60, 92); CREAM = (236, 228, 216)


def font(sz, *names):
    for n in names + ("georgiab.ttf", "arialbd.ttf"):
        try: return ImageFont.truetype(FD + n, int(sz))
        except OSError: pass
    return ImageFont.load_default(int(sz))


def _noise(rs, w, h, nx, ny): return np.asarray(Image.fromarray((rs.rand(ny, nx) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(float) / 255 - .5
def _save(im, n): p = os.path.join(T, n + ".png"); im.convert("RGB").save(p); return n
def _have(n): return os.path.exists(os.path.join(T, n + ".png"))
def _key(*a): return hashlib.md5(repr(a).encode()).hexdigest()[:8]
def _paper(w, h, c, seed=0, k=.06):
    rs = np.random.RandomState(w + h + seed); a = np.array(c) * (1 + k * _noise(rs, w, h, 5, 7) + .03 * _noise(rs, w, h, 60, 80) + .03 * _noise(rs, w, h, 300, 300))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def fit(d, text, w, h, names, lo=8):
    """largest font (and line breaks) that fits text in w x h"""
    words = text.split(); best = None
    for n in range(1, len(words) + 1) if "\n" not in text else [0]:
        if n == 0: L = text.split("\n")
        else:      # n lines, balanced
            L, cur, tgt = [], "", len(text) / n
            for q in words:
                if cur and len(cur) + len(q) / 2 > tgt and len(L) < n - 1: L.append(cur); cur = q
                else: cur = (cur + " " + q).strip()
            L.append(cur)
        s = 10.0; f = font(100, *names); tw = max(d.textlength(x, f) for x in L) or 1; s = min(100 * w / tw, h / len(L) / 1.18)
        if not best or s > best[0]: best = (max(lo, s), L)
    return font(best[0], *names), best[1], best[0]


def pennant(text="YALE"):
    """the felt pennant with its crest and any word on it (long words shrink into the taper)"""
    if text == "YALE": return "pennant"
    n = "kit_pennant_" + _key(text)
    if _have(n): return n
    im = Image.open(os.path.join(T, "pennant.png")).convert("RGB"); W, Hh = im.size; rs = np.random.RandomState(2); fl = np.array(FELT) * (1 + .10 * _noise(rs, W, Hh, 24, 14) + .08 * _noise(rs, W, Hh, 420, 230))[..., None] + rs.normal(0, 3.5, (Hh, W))[..., None]
    fl = Image.fromarray(np.clip(fl, 0, 255).astype(np.uint8)); im.paste(fl.crop((405, 0, W, Hh)), (405, 0)); s = 2; t = Image.new("L", (W * s, 400 * s), 0); q = ImageDraw.Draw(t); best = 0
    for size in range(300, 40, -6):      # the word must stay inside the narrowing felt
        f = font(size * s, "ROCKB.TTF", "ROCK.TTF"); b = q.textbbox((0, 0), text, f); w, h = (b[2] - b[0]) / s, (b[3] - b[1]) / s
        if 435 + w < 1330 and h < .74 * 800 * (1 - .90 * (435 + w) / W): best = size; break
    q.text((-b[0], -b[1]), text, font=f, fill=255, stroke_width=3 * s, stroke_fill=255); t = t.crop((0, 0, int(w * s) + 8, int(h * s) + 8)); t = t.rotate(3.2, Image.BICUBIC, expand=True).resize((int(w * 1.0) + 10, int(h) + 30), Image.LANCZOS)
    u = (435 + w / 2) / W; cy = 800 * (1 - (.5 + (.685 - .5) * u)); im.paste(Image.new("RGB", t.size, CREAM), (435, int(cy - t.size[1] / 2)), t); return _save(im, n)


STYLE = dict(     # (background, ink, border, fonts)
    paper=((226, 194, 156), (66, 46, 36), None, ("ROCKB.TTF",)), red=((188, 34, 20), (244, 206, 130), (232, 178, 88), ("ROCKB.TTF",)), wood=((92, 52, 32), (240, 208, 146), (190, 132, 70), ("ROCKB.TTF",)),
    screen=((18, 26, 38), (150, 226, 255), None, ("bahnschrift.ttf", "arialbd.ttf")), menu=((246, 232, 216), (150, 30, 24), (150, 20, 18), ("ROCKB.TTF",)), chalk=((38, 46, 42), (232, 230, 216), None, ("segoeprb.ttf",)), neon=((30, 12, 14), (255, 92, 60), None, ("bahnschrift.ttf", "arialbd.ttf")))


def sign(text, w=1000, h=400, style="wood"):
    """any text on paper / red / wood / screen / menu / chalk / neon"""
    n = "kit_sign_" + _key(text, w, h, style)
    if _have(n): return n
    bg, ink, bd, fn = STYLE[style]; im = _paper(w, h, bg, 3, .10 if style in ("wood", "chalk") else .05); d = ImageDraw.Draw(im); m = int(min(w, h) * .05)
    if bd: d.rectangle([m, m, w - m, h - m], outline=bd, width=max(3, m // 2))
    f, L, s = fit(d, text, w - 5 * m, h - 5 * m, fn); y = h / 2 - s * 1.18 * len(L) / 2
    def put(dr, col, k=0):
        for i, l in enumerate(L): dr.text((w / 2, y + (i + .5) * s * 1.18), l, font=f, fill=col, anchor="mm", stroke_width=k, stroke_fill=col)
    if style in ("neon", "screen"):
        g = Image.new("RGB", im.size); put(ImageDraw.Draw(g), ink, 4); g = np.asarray(g.filter(ImageFilter.GaussianBlur(s * .10))).astype(float); im = Image.fromarray(np.clip(np.asarray(im) + g * .7, 0, 255).astype(np.uint8)); put(ImageDraw.Draw(im), tuple(min(255, c + 60) for c in ink))
    else: put(d, ink)
    return _save(im, n)


def picture(path, name=None):
    """bring any image file in as a texture"""
    n = "kit_pic_" + _key(path, os.path.getmtime(path))
    return n if _have(n) else _save(Image.open(path), n)


def poster(kind):
    """fu | landscape | landscape2 | red | cream | text | circ | flower : sharp enough for a close camera"""
    n = "kit_p_" + kind
    if _have(n): return n
    ch = "永和春山水茶香竹雲月風花安樂壽喜福長年"; r = random.Random(kind)
    def col(d, x, y, sz, k, ink):
        f = font(sz, "simkai.ttf")
        for i in range(k): d.text((x + r.uniform(-.04, .04) * sz, y + i * sz * 1.04), r.choice(ch), font=f, fill=ink, stroke_width=max(1, sz // 30), stroke_fill=ink)
    if kind == "fu":
        im = _paper(700, 700, (178, 34, 20)); d = ImageDraw.Draw(im); g = (92, 20, 12)
        for q, w in ((335, 16), (300, 6), (225, 8)): d.ellipse([350 - q, 350 - q, 350 + q, 350 + q], outline=g, width=w)
        for i in range(16): a = i * math.pi / 8; x, y = 350 + 262 * math.cos(a), 350 + 262 * math.sin(a); d.ellipse([x - 24, y - 24, x + 24, y + 24], outline=g, width=8)
        d.text((350, 350), "福", font=font(300, "simkai.ttf"), fill=(70, 14, 8), anchor="mm", stroke_width=6, stroke_fill=(70, 14, 8))
    elif kind.startswith("landscape"):
        v2 = kind.endswith("2"); W, Q = 1200, 860; rs = np.random.RandomState(5 + v2); yy = np.linspace(0, 1, Q)[:, None, None]; a = np.array([150, 116, 92.]) * (1 - yy) + np.array([186, 150, 118.]) * yy; a = np.repeat(a, W, 1); xs = np.arange(W)
        for k in range(5):         # misty ridges, darker towards the viewer
            base = Q * (.40 + .11 * k); amp = Q * (.17 - .022 * k); rd = base - amp * (_noise(rs, W, 1, 7 + 3 * k, 1)[0] * 2.0 + _noise(rs, W, 1, 28 + 9 * k, 1)[0] * .5); c = np.array([128 - 20 * k, 102 - 15 * k, 82 - 13 * k.__float__()]) if not v2 else np.array([112 - 19 * k, 100 - 14 * k, 74 - 12. * k]); Y = np.arange(Q)[:, None]
            m = np.clip((Y - rd[None]) / 3, 0, 1)[..., None]; fade = np.clip(1 - (Y - rd[None]) / (Q * .20), .25, 1)[..., None]; a = a * (1 - m * fade) + c * m * fade
        im = Image.fromarray(np.clip(a * (1 + .05 * _noise(rs, W, Q, 200, 160))[..., None], 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); q = r.uniform(.62, .8) * W; d.ellipse([q - 52, 110, q + 52, 214], fill=(196, 96, 56))
        for i in range(5): x, y = 200 + i * 62, 210 + (i % 2) * 34 - i * 9; d.line([(x - 24, y - 9), (x, y), (x + 24, y - 11)], fill=(62, 48, 40), width=5)
        for i in range(9 if not v2 else 4): x = r.uniform(.02, .34) * W; y0 = Q * r.uniform(.72, .9); [d.polygon([(x - (18 + 15 * j), y0 - 120 + 40 * j), (x, y0 - 165 + 40 * j), (x + 18 + 15 * j, y0 - 120 + 40 * j)], fill=(44, 42, 32)) for j in range(4)]
        im = im.filter(ImageFilter.GaussianBlur(1.4))
    elif kind == "red": im = _paper(260, 680, (196, 36, 18)); d = ImageDraw.Draw(im); col(d, 84, 30, 96, 6, (48, 12, 8)); d.rectangle([8, 8, 252, 672], outline=(120, 22, 12), width=5)
    elif kind == "cream": im = _paper(260, 640, (222, 188, 150)); d = ImageDraw.Draw(im); col(d, 90, 34, 78, 7, (74, 56, 46)); d.rectangle([196, 560, 230, 594], fill=(170, 44, 28))
    elif kind == "text": im = _paper(300, 460, (226, 194, 160)); d = ImageDraw.Draw(im); col(d, 176, 28, 74, 5, (78, 60, 50)); col(d, 60, 130, 60, 4, (96, 76, 64))
    elif kind == "circ": im = _paper(300, 460, (228, 194, 160)); d = ImageDraw.Draw(im); d.ellipse([30, 70, 136, 176], fill=(182, 88, 46)); d.ellipse([30, 230, 136, 336], fill=(108, 88, 74)); col(d, 176, 30, 80, 5, (70, 54, 46))
    else:
        im = _paper(300, 460, (224, 192, 160)); d = ImageDraw.Draw(im); d.line([(150, 430), (140, 300), (156, 170)], fill=(92, 96, 66), width=9)
        for cx, cy, R in ((156, 140, 46), (92, 236, 34), (216, 250, 34)):
            for k in range(6): a = k * math.pi / 3; x, y = cx + R * .72 * math.cos(a), cy + R * .72 * math.sin(a); d.ellipse([x - R * .5, y - R * .5, x + R * .5, y + R * .5], fill=(196, 78, 44))
            d.ellipse([cx - R * .28, cy - R * .28, cx + R * .28, cy + R * .28], fill=(232, 178, 92))
    return _save(im.filter(ImageFilter.GaussianBlur(1.0)), n)


def street(mood):
    """what is outside: soft street with bokeh (evening, night) or bright facades (day)"""
    n = "kit_street2_" + mood
    if _have(n): return n
    W, Q = 1400, 800; rs = np.random.RandomState(4); r = random.Random(4); top, bot, wall = {"evening": ((44, 52, 86), (104, 84, 104), (40, 40, 60)), "night": ((18, 26, 48), (44, 50, 76), (18, 20, 34)), "day": ((178, 210, 236), (232, 236, 232), (188, 168, 148))}[mood]
    y = np.linspace(0, 1, Q)[:, None, None]; im = Image.fromarray(np.repeat(np.array(top) * (1 - y) + np.array(bot) * y, W, 1).astype(np.uint8)); d = ImageDraw.Draw(im); x = -40
    while x < W:
        w = r.randint(150, 280); h = r.randint(330, 620); k = r.uniform(.8, 1.25); d.rectangle([x, Q - h, x + w, Q], fill=tuple(int(min(255, c * k)) for c in wall))
        for i in range(3):
            for j in range(5):
                wx, wy = x + 22 + i * (w - 40) / 3, Q - h + 34 + j * 96; on = r.random() < .45; d.rectangle([wx, wy, wx + 34, wy + 48], fill=((236, 176, 96) if mood != "day" else (150, 170, 186)) if on else tuple(int(c * k * .75) for c in wall))
        x += w + r.randint(-10, 30)
    im = im.filter(ImageFilter.GaussianBlur(9))
    if mood != "day":
        a = np.asarray(im).astype(float); yy, xx = np.mgrid[0:Q, 0:W]
        for i in range(34): cx, cy, R = r.uniform(0, W), r.uniform(.3, .95) * Q, r.uniform(9, 30); c = np.array(r.choice(((255, 150, 70), (255, 90, 60), (120, 170, 255), (255, 210, 140)))); a += (np.clip((R - np.hypot(xx - cx, yy - cy)) / 5, 0, 1) * r.uniform(.25, .6))[..., None] * c
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return _save(im, n)


def table_wood(tone="tan"):
    """calm table veneer with a grain that still reads from very near"""
    n = "kit_table3_" + tone
    if _have(n): return n
    a = np.asarray(Image.open(os.path.join(T, "wood_col.png")).convert("RGB")).astype(float); L = a.mean(-1); L = (L / L.mean()) ** (.85 if tone == "tan" else .6); rs = np.random.RandomState(7); Q = L.shape[0]
    pores = np.clip(_noise(rs, Q, Q, 420, 26) - .30, 0, 1) * .9; k = L * (1 + .05 * _noise(rs, Q, Q, 7, 5)) - pores; c = np.array(dict(tan=(146, 108, 78), brown=(158, 104, 70))[tone])
    return _save(Image.fromarray(np.clip(c * k[..., None], 0, 255).astype(np.uint8)), n)
