"""texb.py - DESIGN B texture prep (PIL/numpy only, no bpy). Everything is cut from, or colour-sampled from, the user's
own sheets (assets/sheet_A/B.png) and original frames (look4/target). Output: assets/texb/*.png.   python texb.py"""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(R, "assets", "texb"); os.makedirs(OUT, exist_ok=True)
TG = os.environ.get("BRICK_TARGET", os.path.join(R, "..", "..", "target"))
SH = {k: Image.open(os.path.join(R, "assets", f"sheet_{k}.png")).convert("RGB") for k in "AB"}
FN = lambda f, s: ImageFont.truetype("C:/Windows/Fonts/" + f, s)

def arr(i): return np.asarray(i).astype(np.float32)
def img(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def save(i, n): i.save(os.path.join(OUT, n))
def blur(a, r): return np.stack([arr(Image.fromarray(np.clip(a[..., c], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))) for c in range(a.shape[2])], -1)

def homog(src, dst):   # maps dst->src for PIL PERSPECTIVE
    A = []; b = []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float))

# torso silhouettes on the sheets: (sheet, [(y, x0, x1), ...]) top -> bottom, sheet px
TORSO = {
    "TEEN": ("A", [(322, 124, 289), (500, 123, 290)]),
    "GRANDPA": ("A", [(322, 1055, 1221), (500, 1054, 1222)]),
    "GRANDMA": ("A", [(383, 763, 894), (430, 757, 900), (455, 756, 902), (470, 755, 903), (500, 751, 906), (525, 748, 908)]),
    "MOM": ("A", [(323, 452, 603), (380, 452, 604), (410, 456, 600), (440, 458, 598), (476, 450, 605)]),
    "GIRL": ("B", [(457, 1084, 1200), (480, 1082, 1204), (566, 1073, 1211)]),
}
def torsos():
    S = 5
    for cid, (sh, prof) in TORSO.items():
        im = SH[sh]; y0, y1 = prof[0][0], prof[-1][0]
        big = im.crop((0, y0, im.width, y1)).resize((im.width * S, (y1 - y0) * S), Image.LANCZOS)
        a = arr(big); W = 1024; out = np.zeros((a.shape[0], W, 3), np.float32)
        ys = [p[0] for p in prof]
        for r in range(a.shape[0]):
            y = y0 + r / S; x0 = np.interp(y, ys, [p[1] for p in prof]) + 2.5; x1 = np.interp(y, ys, [p[2] for p in prof]) - 2.5
            xs = np.clip(np.linspace(x0, x1, W) * S, 0, a.shape[1] - 2); i = xs.astype(int); f = (xs - i)[:, None]
            out[r] = a[r, i] * (1 - f) + a[r, i + 1] * f
        if cid == "GRANDPA":   # keep the sheet's tweed, lift shadow under chin
            pass
        # flatten baked light: divide out the very low frequency luminance, 60%
        l = out.mean(-1, keepdims=True); 
        e = np.linspace(0, 1, W); edge = 1 + 0.12 * (np.exp(-e / 0.03) + np.exp(-(1 - e) / 0.03)); out *= edge[None, :, None]
        im2 = img(out).filter(ImageFilter.UnsharpMask(4, 80, 2)).resize((W, 1024), Image.LANCZOS)
        if cid == "TEEN":      # jacket to the royal blue of the original frames (linear gain on the blue pixels only)
            o = arr(im2) / 255; bl = np.clip((o[..., 2] - o[..., 0] - .08) / .15, 0, 1)[..., None]; im2 = img(255 * (o * (1 - bl) + bl * np.clip(o ** 2.2 * np.array([1.75, 1.0, 1.22]), 0, 1) ** (1 / 2.2)))
        save(im2, f"torso_{cid}.png")
    a = SH["A"].crop((997, 336, 1049, 400)); a = a.resize((a.width * 5, a.height * 5), Image.LANCZOS)
    A = arr(a); A /= np.maximum(blur(A, 60).mean(-1, keepdims=True), 1); A *= 92 / A.mean() * 1.0
    n = 70; H = A.shape[0]; w = np.linspace(0, 1, n)[:, None, None]; T = A[:H - n].copy(); T[:n] = A[:n] * w + A[H - n:] * (1 - w)
    T = np.concatenate([T, T[:, ::-1]], 1); save(img(T).filter(ImageFilter.UnsharpMask(3, 60, 1)), "tweed.png")
    print("tweed", T.shape, T.reshape(-1, 3).mean(0))

def cables():
    """sleeve knit and cuff rib for the two knitted garments: the same columns of V stitches, line colour and brightness as the painted fronts (tile = 4 columns x 8 rows)"""
    for n, dk, md, lt in (("green", (62, 90, 56), (84, 123, 80), (100, 140, 96)), ("yellow", (178, 122, 40), (212, 169, 73), (220, 180, 84))):
        W_, H_ = 512, 470; y, x = np.mgrid[0:H_, 0:W_].astype(np.float32); u = (x / 128) % 1; d = np.abs(u - .5) * 2; ph = (y / (H_ / 8) + d * .95) % 1
        st = np.minimum(ph, 1 - ph) * 2; ln = np.maximum(np.exp(-(st / .20) ** 2) * .75, np.maximum(np.exp(-((1 - d) / .09) ** 2) * .9, np.exp(-(d / .06) ** 2) * .45)); hi = np.clip(st * 1.3 - .45, 0, 1) * (1 - ln)
        c = lambda q: np.array(q, np.float32)[None, None]; g = np.random.default_rng(1).normal(0, 2.0, (H_, W_, 1)); a = c(md) + (c(lt) - c(md)) * hi[..., None] + (c(dk) - c(md)) * ln[..., None] + g; save(img(a), f"knit_{n}.png")
        x = np.arange(256, dtype=np.float32); q = (x / 32) % 1; l = np.exp(-(np.minimum(q, 1 - q) / .10) ** 2)[None, :, None]; h = np.exp(-((q - .5) / .22) ** 2)[None, :, None]; save(img(np.repeat(c(md) + (c(lt) - c(md)) * h + (c(dk) - c(md)) * l, 64, 0)), f"rib_{n}.png")

def knit(name, base, dark, light):   # seamless V-stitch tile, 4 columns x 6 rows, palette sampled from the sheets
    cw, rh, nx, ny = 64, 44, 4, 6; S = 2
    im = Image.new("RGB", (cw * nx * S, rh * ny * S), base); d = ImageDraw.Draw(im)
    for c in range(-1, nx + 1):
        for r in range(-2, ny + 2):
            x = (c + .5) * cw * S; y = r * rh * S
            for s in (-1, 1):
                pts = [(x, y + rh * S * 1.0), (x + s * cw * S * .42, y + rh * S * .25), (x + s * cw * S * .42, y - rh * S * .25), (x, y + rh * S * .45)]
                d.polygon(pts, fill=light if r % 2 == 0 else base); d.line(pts[:2], fill=dark, width=5); d.line([pts[3], pts[2]], fill=base, width=3)
        d.line([((c + 1) * cw * S, 0), ((c + 1) * cw * S, rh * ny * S)], fill=dark, width=6)
    save(im.filter(ImageFilter.GaussianBlur(1.6)).resize((cw * nx, rh * ny), Image.LANCZOS), name)
    g = Image.new("RGB", (256, 64), base); d = ImageDraw.Draw(g)      # rib for cuffs / hems
    for x in range(0, 256, 32): d.rectangle((x, 0, x + 5, 64), fill=dark); d.rectangle((x + 14, 0, x + 22, 64), fill=light)
    save(g.filter(ImageFilter.GaussianBlur(2)), name.replace("knit", "rib"))

def pennant():
    f = Image.open(os.path.join(TG, "t44.5.png")).convert("RGB")
    W, H = 1536, 900
    P0, P1, P2 = np.array([826, 40.]), np.array([826, 340.]), np.array([1390, 140.])      # affine: strip top, strip bottom, tip
    ex, ey = (P2 - (P0 + P1) / 2) / W, (P1 - P0) / H
    im = f.transform((W, H), Image.AFFINE, (ex[0], ey[0], P0[0], ex[1], ey[1], P0[1]), Image.BICUBIC); a = arr(im)
    lum = a.mean(-1); navy = np.array([30, 44, 80.]); white = np.array([238, 232, 222.])
    t = np.clip((lum - 72) / 105, 0, 1); t = t * t * (3 - 2 * t)          # flatten light: re-ink with two clean inks
    X, Y = np.meshgrid(np.linspace(0, 1, W), np.abs(np.linspace(-1, 1, H))); t[(Y > (1 - X) * .93) | (X > .74) | (X < .02)] = 0
    felt = 1 + 0.10 * (np.random.RandomState(1).rand(H, W) - .5)
    out = navy * (1 - t[..., None]) * felt[..., None] + white * t[..., None]
    save(img(out).filter(ImageFilter.GaussianBlur(.8)), "pennant.png")

def wood():
    f = Image.open(os.path.join(TG, "t197.5.png")).convert("RGB").crop((850, 6, 1310, 185))
    a = arr(f); a = a / np.maximum(blur(a, 45), 1); a *= np.array([98, 58, 38.])
    im = img(a).resize((1100, 1100), Image.BICUBIC); a = arr(im)
    a = np.concatenate([a, a[:, ::-1]], 1); a = np.concatenate([a, a[::-1]], 0)
    # fine streaks on top
    rs = np.random.RandomState(4); n = np.repeat(blur(rs.rand(1, 2200, 1).astype(np.float32) * 255, 1.2), 2200, 0) / 127 - 1
    m = arr(Image.fromarray((rs.rand(40, 700) * 255).astype(np.uint8)).resize((2200, 2200), Image.BICUBIC))[..., None] / 127 - 1
    a *= 1 + .10 * n + .13 * m
    im = img(a).resize((1024, 1024), Image.LANCZOS); save(im, "wood_v.png"); save(im.rotate(90), "wood_h.png")
    b = arr(im.rotate(90)); b = b / b.reshape(-1, 3).mean(0); b = 1 + (b - 1) * .4
    save(img(b * np.array([156, 100, 60.])), "table_wood.png")

RED, INK, CREAM = (190, 38, 24), (38, 20, 16), (232, 212, 178)
def vtext(d, x, y, s, size, fill, step=1.05, font="simkai.ttf"):
    f = FN(font, size)
    for i, ch in enumerate(s): d.text((x, y + i * size * step), ch, font=f, fill=fill, anchor="mt")
def art():
    im = Image.new("RGB", (256, 800), RED); d = ImageDraw.Draw(im); d.rectangle((8, 8, 247, 791), outline=(150, 24, 16), width=4); vtext(d, 128, 40, "恭喜發財", 180, INK); save(im, "scroll_red.png")
    im = Image.new("RGB", (256, 800), RED); d = ImageDraw.Draw(im); vtext(d, 128, 40, "福壽安康", 180, INK); save(im, "scroll_red2.png")
    im = Image.new("RGB", (256, 620), CREAM); d = ImageDraw.Draw(im); vtext(d, 128, 40, "家和萬事興", 104, INK); save(im, "scroll_cream.png")
    im = Image.new("RGB", (400, 600), CREAM); d = ImageDraw.Draw(im); d.ellipse((40, 130, 180, 270), fill=(196, 104, 50)); d.ellipse((40, 340, 180, 480), fill=(96, 84, 76))
    vtext(d, 290, 40, "茶香滿堂春", 96, (70, 56, 46)); save(im, "poster_dots.png")
    im = Image.new("RGB", (400, 700), (214, 170, 120)); d = ImageDraw.Draw(im)
    for k in range(12): a = k * math.pi / 6; d.ellipse((200 + 80 * math.cos(a) - 36, 190 + 80 * math.sin(a) - 36, 200 + 80 * math.cos(a) + 36, 190 + 80 * math.sin(a) + 36), fill=(244, 206, 140))
    d.ellipse((140, 130, 260, 250), fill=(200, 100, 44)); d.rectangle((90, 380, 310, 600), fill=(150, 140, 98)); d.rectangle((90, 620, 310, 670), fill=(96, 92, 80)); save(im, "poster_flower.png")
    # ink landscape: same bands and palette as the framed picture in t197.5 / t8
    W, H = 1000, 720; im = Image.new("RGB", (W, H), (150, 112, 92)); d = ImageDraw.Draw(im); rs = random.Random(2)
    def hill(y, amp, col, n=7, seed=1):
        q = random.Random(seed); p = [(0, H)]; ph = [q.uniform(0, 6) for _ in range(3)]
        for x in range(0, W + 1, 10): p.append((x, y - amp * (math.sin(x / W * n + ph[0]) * .6 + .4 * math.sin(x / W * n * 2.3 + ph[1]))))
        d.polygon(p + [(W, H)], fill=col)
    d.polygon([(0, 0), (W, 0), (W, 160), (0, 210)], fill=(122, 88, 78))
    hill(330, 46, (196, 164, 132), 8, 3); hill(380, 50, (104, 96, 66), 7, 5); hill(450, 34, (206, 180, 142), 9, 8); hill(480, 46, (62, 62, 44), 6, 2); hill(560, 34, (150, 142, 98), 8, 6); hill(610, 40, (58, 56, 38), 7, 9)
    for x, y in ((230, 120), (330, 90), (420, 140)): d.arc((x, y, x + 60, y + 30), 180, 360, fill=INK, width=6)
    save(im.filter(ImageFilter.GaussianBlur(2)), "landscape.png")
    im = Image.new("RGB", (600, 600), (62, 30, 24)); d = ImageDraw.Draw(im); d.text((300, 300), "茶", font=FN("simkai.ttf", 380), fill=(150, 96, 60), anchor="mm"); save(im, "print_dark.png")

def menus():
    f = Image.open(os.path.join(TG, "t211.png")).convert("RGB")
    burger = f.crop((742, 282, 832, 344)).resize((360, 248), Image.LANCZOS)
    for i in range(5):
        im = Image.new("RGB", (640, 480), (176, 24, 28)); d = ImageDraw.Draw(im); d.rectangle((26, 40, 614, 440), fill=(250, 240, 226))
        d.text((320, 84), ["家常小炒", "招牌套餐", "漢堡套餐", "點心拼盤", "湯麵飯類"][i], font=FN("simhei.ttf", 54), fill=(150, 30, 26), anchor="mm")
        if i == 2: 
            a = np.zeros((248, 360), np.uint8); a[10:-10, 10:-10] = 255; im.paste(burger, (140, 150), Image.fromarray(a).filter(ImageFilter.GaussianBlur(9)))
        elif i in (0, 3):
            d.ellipse((130, 200, 510, 410), fill=(228, 226, 214)); cols = [(222, 120, 40), (232, 176, 60), (120, 150, 60), (206, 80, 40)] if i == 0 else [(238, 224, 190), (222, 200, 160)]
            q = random.Random(i)
            for k in range(26): x, y = 320 + q.gauss(0, 62), 290 + q.gauss(0, 26); d.ellipse((x - 34, y - 24, x + 34, y + 24), fill=q.choice(cols))
        else:
            for k in range(6): d.rectangle((70, 150 + k * 44, 70 + [260, 300, 220, 280, 240, 300][k], 168 + k * 44), fill=(196, 110, 90) if k % 2 else (120, 100, 90)); d.rectangle((500, 150 + k * 44, 570, 168 + k * 44), fill=(180, 60, 50))
        save(im, f"menu{i}.png")

def lantern():   # equirect ink mask: seams, wires, filigree (white = paper)
    W, H = 2048, 1024; im = Image.new("L", (W, H), 255); d = ImageDraw.Draw(im); n = 8
    for k in range(26): y = H * (k + .5) / 26; d.line((0, y, W, y), fill=222, width=3)
    for k in range(n):
        x = (k + .5) * W / n; d.line((x, 0, x, H), fill=70, width=9)
        for s in (-1, 1):                    # curled cloud brackets near the bottom (v small = bottom -> image bottom)
            for cx, cy, r, a0, a1 in ((44, 800, 30, 0, 300), (84, 770, 22, 60, 380), (40, 862, 26, -60, 200), (96, 838, 17, 0, 330)):
                X = x + s * cx; box = (X - r, cy - r, X + r, cy + r); a = (a0, a1) if s > 0 else (180 - a1, 180 - a0); d.arc(box, a[0], a[1], fill=80, width=11)
            d.line((x, 880, x + s * 110, 800), fill=85, width=10)
    save(im.filter(ImageFilter.GaussianBlur(2)), "lantern_ink.png")

def paper():
    W, H = 480, 720; im = Image.new("RGB", (W, H), (240, 232, 178)); d = ImageDraw.Draw(im); ink = (58, 46, 36)
    d.text((56, 62), "TEST", font=FN("comicbd.ttf" if os.path.exists("C:/Windows/Fonts/comicbd.ttf") else "arialbd.ttf", 92), fill=ink)
    d.line((330, 60, 430, 60), fill=ink, width=7); d.line((360, 170, 440, 170), fill=ink, width=9); d.line((50, 215, 440, 215), fill=ink, width=7)
    for y, w in ((300, 190), (375, 240), (450, 330), (530, 220)): d.line((60, y, 60 + w, y), fill=ink, width=7)
    d.text((330, 500), "A+", font=FN("arialbd.ttf", 70), fill=(170, 40, 34))
    for x in range(56, 440, 44): d.ellipse((x, 648, x + 16, 662), fill=ink)
    save(im, "test.png")

# ---------------------------------------------------------------- faces, drawn at 8 px per sheet px, measured off the sheets
S = 8; FW, FH = 132, 118     # decal covers the whole head front (sheet px); origin: x centre, y = height above chin
SKL = (196, 128, 92)
class Pen:
    def __init__(s): s.im = Image.new("RGBA", (FW * S, FH * S), (222, 160, 122, 0)); s.d = ImageDraw.Draw(s.im)
    def p(s, x, y): return ((x + FW / 2) * S, (FH - y) * S)
    def layer(s, fn, bl=0):
        l = Image.new("RGBA", s.im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l); fn(d)
        if bl: l = l.filter(ImageFilter.GaussianBlur(bl * S))
        s.im = Image.alpha_composite(s.im, l); s.d = ImageDraw.Draw(s.im)
    def ell(s, x, y, rx, ry, c, bl=0):
        a, b = s.p(x - rx, y + ry), s.p(x + rx, y - ry); s.layer(lambda d: d.ellipse((*a, *b), fill=c), bl)
    def stroke(s, pts, w, c, taper=0.0, bl=0):   # smooth round-capped stroke through points
        P = [np.array(s.p(*q)) for q in pts]; n = 60; Q = []
        for i in range(n + 1):
            t = i / n * (len(P) - 1); k = min(int(t), len(P) - 2); u = t - k
            a, b, c1, d1 = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]
            Q.append(.5 * (2 * b + (c1 - a) * u + (2 * a - 5 * b + 4 * c1 - d1) * u * u + (3 * b - a - 3 * c1 + d1) * u ** 3))
        def f(d):
            for i, q in enumerate(Q):
                e = i / n; r = w * S / 2 * (1 - taper * abs(2 * e - 1) ** 2); d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=c)
            for i in range(n):
                e = i / n; r = w * S / 2 * (1 - taper * abs(2 * e - 1) ** 2); d.line((*Q[i], *Q[i + 1]), fill=c, width=max(1, int(2 * r)))
        s.layer(f, bl)
    def poly(s, pts, c): s.layer(lambda d: d.polygon([s.p(*q) for q in pts], fill=c))

BK = (24, 19, 18, 255)
FACE = {  # eye dx, eye y, rx, ry; brow y; mouth y, half width
    "TEEN": dict(ex=17.8, ey=65.5, rx=5.8, ry=9.2, by=86, my=43, mw=12, brow="bar"),
    "GRANDPA": dict(ex=18.6, ey=66, rx=5.9, ry=7.9, by=84, my=27, mw=15, brow=None),
    "GRANDMA": dict(ex=22.6, ey=62, rx=6.3, ry=8.9, by=84, my=28, mw=14, brow="grey", lash=1),
    "MOM": dict(ex=18.5, ey=63.5, rx=6.1, ry=9.2, by=81, my=33, mw=15, brow="arc", lash=1),
    "GIRL": dict(ex=23.6, ey=55.5, rx=6.7, ry=10.4, by=77, my=31, mw=17, brow="arc", lash=1, blush=1),
}
FAMILY = ("TEEN", "GRANDPA", "GRANDMA", "MOM", "GIRL")
def _face_kit(cid, ex, talk=False):
    """the strokes every other character was approved with (customers and custom people): do not restyle"""
    F = FACE[cid]; q = Pen(); e, ey, rx, ry = F["ex"], F["ey"], F["rx"], F["ry"]; my, mw = F["my"], F["mw"]; W = 2.5
    sk = SKL + (150,)
    if F.get("blush"):
        for s in (-1, 1): q.ell(s * 40, 41, 9, 7, (232, 104, 84, 55), 3)
    if cid == "GRANDPA":
        for y, w in ((103, 15), (99.5, 22), (96, 17)): q.stroke([(-w, y - 1.5), (-w * .3, y + .6), (w * .4, y - .4), (w, y - 1.6)], .9, sk, .6)
        for s in (-1, 1):
            for dy in (-5, 0, 4): q.stroke([(s * 32, ey + dy * .6), (s * 38, ey + dy * 1.3)], .9, sk, .5)
            q.stroke([(s * 10, ey - 11), (s * 17, ey - 15), (s * 27, ey - 10)], 1.0, sk, .6); q.stroke([(s * 40, 27), (s * 43, 40), (s * 49, 50)], 1.2, sk, .5)
            q.stroke([(s * 24, 9), (s * 27, 13), (s * 25, 18)], 1.0, sk, .6)
        for i in range(60): 
            r = random.Random(i); q.ell(-46 + r.gauss(0, 7), 26 + r.gauss(0, 7), .45, .45, (176, 112, 80, 110))
    if cid == "GRANDMA":
        for y, w in ((104, 17), (100, 22)): q.stroke([(-w, y - 1), (0, y + 1), (w, y - 1)], .9, sk, .6)
        for s in (-1, 1):
            q.stroke([(s * 18, 38), (s * 22, 31), (s * 22, 22)], 1.1, sk, .5); q.stroke([(s * 12, ey - 12), (s * 20, ey - 14.5), (s * 28, ey - 10)], 1.0, sk, .6)
            for dy in (-3, 1): q.stroke([(s * 30, ey + dy), (s * 35, ey + dy * 1.8)], .8, sk, .4)
    # eyes
    closed = ex in ("blink", "grin_closed"); half = ex == "half"
    rr = ry * (1.12 if ex == "shock" else 1)
    for s in (-1, 1):
        x = s * e
        if ex == "grin_closed": q.stroke([(x - 7.5, ey - 1.6), (x - 4.6, ey + 1.2), (x, ey + 2.4), (x + 4.6, ey + 1.2), (x + 7.5, ey - 1.6)], 3.2, BK)      # soft smiling arc
        elif ex == "squint": q.stroke([(x - 7.4, ey + .6), (x, ey + 1.8), (x + 7.4, ey + .6)], 5.8, BK)      # eyes lowered in a smile
        elif closed: q.stroke([(x - 7.5, ey - 1), (x, ey - 4 if ex == "blink" else ey + 3), (x + 7.5, ey - 1)], 2.4, BK)
        elif half: q.ell(x, ey - 2.5, rx * 1.02, 3.4, BK); q.stroke([(x - 7, ey + .6), (x, ey + 1.6), (x + 7, ey + .4)], 1.6, BK, .3)
        else:
            q.ell(x, ey, rx, rr, BK); q.ell(x + 1.9, ey + rr * .42, 2.0, 3.1, (255, 252, 246, 255))
        if F.get("lash") and not closed and ex != "squint":
            for k, (dx, dy) in enumerate(((8.5, 6.8), (10.2, 3.4))): q.stroke([(x + s * rx * .75, ey + rr * (.62 - .25 * k)), (x + s * dx, ey + dy + 1.4)], 1.5, BK, .2)
    # brows
    tilt = {"angry": -5, "smirk": 0 if cid != "GIRL" else -5, "worried": 4, "sad": 5, "frown": 1.5}.get(ex, 0); up = {"shock": 5, "open": 3, "grin": 2, "worried": 2, "sad": 1}.get(ex, 0)
    for s in (-1, 1):
        bx, by = s * (e + (0 if cid != "GIRL" else 1)), F["by"] + up
        inn, out = by + (tilt if tilt else 0) * 1.0, by - tilt * .7
        if F["brow"] == "bar": q.stroke([(bx - s * 9, inn), (bx, (inn + out) / 2 + .8), (bx + s * 10, out - .3)], 3.6, BK, .15)
        elif F["brow"] == "arc": q.stroke([(bx - s * 9, inn - .8), (bx + s * 1, (inn + out) / 2 + 1.7), (bx + s * 10, out - .8)], 3.1, BK, .5)
        elif F["brow"] == "grey": q.stroke([(bx - s * 9, inn + .5), (bx, (inn + out) / 2 + 2.6), (bx + s * 11, out - 2)], 4.6, (150, 148, 146, 255), .5)
    # mouth
    LIP = {"MOM": (222, 118, 106, 255), "GRANDMA": (178, 84, 66, 255)}.get(cid)
    def openm(w, h, smile=6, teeth=True):
        n = 24; top = [(-w + 2 * w * i / n, my + smile * (2 * i / n - 1) ** 2) for i in range(n + 1)]
        bot = [(w - 2 * w * i / n, my + smile * (1 - 2 * i / n) ** 2 - h * (1 - (1 - 2 * i / n) ** 2) ** .6) for i in range(n + 1)]
        if cid == "MOM": q.stroke([bot[0], *[(b[0] * 1.03, b[1] - 1.4) for b in bot[3:-3:3]], bot[-1]], 4.6, LIP)
        q.poly(top + bot, (74, 22, 20, 255))
        if h > 7: q.poly([b for b in bot if b[1] < my + smile * .1 - h * .62] or bot[:3], (198, 72, 62, 255))
        if teeth: q.poly(top[1:-1] + [(b[0] * .97, max(b[1], b2[1] - min(6.4 if cid == "GIRL" and not talk else 4.6, h * (.75 if cid == "GIRL" else .5)))) for b, b2 in zip(bot[1:-1], top[1:-1][::-1])], (252, 248, 240, 255))
        q.stroke(top[::3] if len(top[::3]) > 2 else top, 1.9, BK); q.stroke(bot[::3], 1.5, BK)
        q.stroke([(-w - 2.2, my + smile + 1.5), (-w, my + smile)], 1.9, BK); q.stroke([(w, my + smile), (w + 2.2, my + smile + 1.5)], 1.9, BK)
    m = ex
    if cid == "GRANDPA":     # small dark mouth peeking out under the moustache
        if talk or m in ("grin", "open", "shock"): openm(11, 9 if talk else 7, 3, m != "shock")
        elif m in ("frown", "sad", "worried", "angry"): q.stroke([(-9, my - 2.5), (0, my - .5), (9, my - 2.5)], 2.8, BK, .3)
        else: q.poly([(-13 + 26 * i / 24, my + 1.0 * (i / 12 - 1) ** 2) for i in range(25)] + [(13 - 26 * i / 24, my + 1.0 * (1 - i / 12) ** 2 - 4.0 * (1 - (1 - i / 12) ** 2)) for i in range(25)], (58, 24, 18, 255)); q.stroke([(-14.5, my + 1.8), (0, my), (14.5, my + 1.8)], 1.8, BK, .4)
        q.stroke([(-8, my - 7), (0, my - 8), (8, my - 7)], 1.0, sk, .6); return q.im
    if talk: openm(mw * .72, 11 if m not in ("flat", "frown", "sad", "angry") else 7, 3 if m not in ("frown", "sad", "angry") else -2)
    elif m in ("grin", "grin_closed"): openm(mw * (1.12 if cid == "GIRL" else 1.0), 8.6 if cid == "GIRL" else 9.5, 4.6 if cid == "GIRL" else 7)
    elif m == "open": openm(mw * .85, 12, 5)
    elif m == "shock": q.ell(0, my, 5, 7, (74, 22, 20, 255)); q.ell(0, my - 3.6, 3.4, 2.6, (198, 72, 62, 255))
    elif m == "lips":
        q.stroke([(-13, my), (-4, my + 2.0), (0, my + 1.3), (4, my + 2.0), (13, my)], 3.0, LIP or SKL + (255,), .7); q.stroke([(-12, my), (0, my - 2.2), (12, my)], 3.4, LIP or SKL + (255,), .7); q.stroke([(-14, my + .3), (0, my - .2), (14, my + .3)], 1.5, BK, .4)
    elif m == "flat": q.stroke([(-mw * .55, my), (mw * .55, my)], W, BK)
    elif m in ("frown", "sad", "worried", "angry"): q.stroke([(-mw * .6, my - 3), (0, my + 1.4), (mw * .6, my - 3)], W, BK)
    elif m == "smirk" or (cid == "TEEN" and m in ("smile", "half", "blink")):
        q.stroke([(-11, my - 1.6), (-4, my - 3.6), (4, my - 1), (10.2, my + 4.8)], W, BK, .1); q.stroke([(-6, my - 7.4), (0, my - 7.8)], .9, sk, .5)
        if cid == "GIRL": q.stroke([(8, my + 5.6), (12, my + 3.6)], 2.2, BK)
    else:
        if cid == "MOM":
            q.stroke([(-13, my + 1.6), (-4, my + 2.6), (0, my + 1.4), (4, my + 2.6), (13, my + 1.6)], 3.6, LIP, .7); q.stroke([(-12, my - .5), (0, my - 5), (12, my - .5)], 5.6, LIP, .7)
        q.stroke([(-mw, my + 3.6), (-mw * .5, my - .7), (0, my - 2.2), (mw * .5, my - .7), (mw, my + 3.6)], W, BK, .1)
    return q.im

def face(cid, ex, talk=False):
    if cid not in FAMILY: return _face_kit(cid, ex, talk)
    F = FACE[cid]; q = Pen(); e, ey, rx, ry = F["ex"], F["ey"], F["rx"], F["ry"]; my, mw = F["my"], F["mw"]; W = 2.0
    sk = SKL + (105,); arc = lambda x, y, w, dy, c, t=.7: q.stroke([(x + w * k / 3, y + dy * (1 - (k / 3) ** 2)) for k in (-3, -2, -1, 0, 1, 2, 3)], c, sk, t, .12)      # thin soft wrinkle, a flat arc
    if F.get("blush"):
        for s in (-1, 1): q.ell(s * 40, 41, 9, 7, (232, 104, 84, 42), 3)
    if cid == "GRANDPA":
        for y, w in ((102.5, 16), (99, 22), (95.5, 17)): arc(0, y - 1.2, w, 1.6, .9)
        for s in (-1, 1):
            for dy in (-4, 1): q.stroke([(s * 30.5, ey + dy * .5), (s * 36, ey + dy * 1.3)], .8, sk, .5, .12)
            arc(s * 18.6, ey - 9.6, 8.5, -2.6, 1.1); q.stroke([(s * 41, 28), (s * 43, 38), (s * 47.5, 47)], 1.0, sk, .6, .15)
    if cid == "GRANDMA":
        for y, w in ((103, 16), (99.5, 21)): arc(0, y - 1, w, 1.6, .9)
        for s in (-1, 1): q.stroke([(s * 18, 37), (s * 22, 31), (s * 23, 23)], 1.0, sk, .6, .15); arc(s * 22.6, ey - 11, 7.5, -2.2, 1.0)
    # eyes
    closed = ex in ("blink", "grin_closed"); half = ex == "half"
    rr = ry * (1.12 if ex == "shock" else 1)
    for s in (-1, 1):
        x = s * e
        if ex == "grin_closed": q.stroke([(x - 7.5, ey - 1.6), (x - 4.6, ey + 1.2), (x, ey + 2.4), (x + 4.6, ey + 1.2), (x + 7.5, ey - 1.6)], 3.2, BK)      # soft smiling arc
        elif ex == "squint": q.stroke([(x - 7.4, ey + .6), (x, ey + 1.8), (x + 7.4, ey + .6)], 5.8, BK)      # eyes lowered in a smile
        elif closed: q.stroke([(x - 7.5, ey - 1), (x, ey - 4 if ex == "blink" else ey + 3), (x + 7.5, ey - 1)], 2.4, BK)
        elif half: q.ell(x, ey - 2.5, rx * 1.02, 3.4, BK); q.stroke([(x - 7, ey + .6), (x, ey + 1.6), (x + 7, ey + .4)], 1.6, BK, .3)
        else:
            q.ell(x, ey, rx, rr, BK, .10); q.ell(x + 1.5, ey + rr * .46, 1.65, 2.3, (250, 244, 236, 245), .16)
        if F.get("lash") and not closed and ex != "squint":
            for (a, b), (dx, dy), w in (((.62, .72), (4.6, 5.2), 1.5), ((.86, .42), (4.4, 3.0), 1.2)): u, v = x + s * rx * a, ey + rr * b; q.stroke([(u, v), (u + s * dx * .55, v + dy * .30), (u + s * dx, v + dy)], w, BK, .35)
    # brows
    tilt = {"angry": -5, "smirk": 0 if cid != "GIRL" else -5, "worried": 4, "sad": 5, "frown": 1.5}.get(ex, 0); up = {"shock": 5, "open": 3, "grin": 2, "worried": 2, "sad": 1}.get(ex, 0)
    for s in (-1, 1):
        bx, by = s * (e + (0 if cid != "GIRL" else 1)), F["by"] + up
        inn, out = by + (tilt if tilt else 0) * 1.0, by - tilt * .7
        if F["brow"] == "bar": q.stroke([(bx - s * 9, inn), (bx, (inn + out) / 2 + .8), (bx + s * 10, out - .3)], 3.5, BK, .25)
        elif F["brow"] == "arc": q.stroke([(bx - s * 9, inn - .8), (bx + s * 1, (inn + out) / 2 + 1.7), (bx + s * 11, out - 1.4)], 3.3, BK, .55)
        elif F["brow"] == "grey": q.stroke([(bx - s * 9, inn + .5), (bx, (inn + out) / 2 + 2.6), (bx + s * 11, out - 1.6)], 4.8, (150, 146, 142, 215), .55, .2)
    # mouth
    LIP = {"MOM": (206, 122, 108, 235), "GRANDMA": (172, 100, 82, 235)}.get(cid)
    def openm(w, h, smile=6, teeth=True):
        n = 24; top = [(-w + 2 * w * i / n, my + smile * (2 * i / n - 1) ** 2) for i in range(n + 1)]
        bot = [(w - 2 * w * i / n, my + smile * (1 - 2 * i / n) ** 2 - h * (1 - (1 - 2 * i / n) ** 2) ** .6) for i in range(n + 1)]
        if cid == "MOM": q.stroke([bot[0], *[(b[0] * 1.03, b[1] - 1.4) for b in bot[3:-3:3]], bot[-1]], 4.6, LIP)
        q.poly(top + bot, (74, 22, 20, 255))
        if h > 7: q.poly([b for b in bot if b[1] < my + smile * .1 - h * .62] or bot[:3], (198, 72, 62, 255))
        if teeth: q.poly(top[1:-1] + [(b[0] * .97, max(b[1], b2[1] - min(6.4 if cid == "GIRL" and not talk else 4.6, h * (.75 if cid == "GIRL" else .5)))) for b, b2 in zip(bot[1:-1], top[1:-1][::-1])], (252, 248, 240, 255))
        q.stroke(top[::3] if len(top[::3]) > 2 else top, 1.9, BK); q.stroke(bot[::3], 1.5, BK)
        q.stroke([(-w - 2.2, my + smile + 1.5), (-w, my + smile)], 1.9, BK); q.stroke([(w, my + smile), (w + 2.2, my + smile + 1.5)], 1.9, BK)
    m = ex
    if cid == "GRANDPA":     # small dark mouth peeking out under the moustache
        if talk or m in ("grin", "open", "shock"): openm(11, 9 if talk else 7, 3, m != "shock")
        elif m in ("frown", "sad", "worried", "angry"): q.stroke([(-9, my - 2.5), (0, my - .5), (9, my - 2.5)], 2.8, BK, .3)
        else: q.poly([(-13 + 26 * i / 24, my + 1.0 * (i / 12 - 1) ** 2) for i in range(25)] + [(13 - 26 * i / 24, my + 1.0 * (1 - i / 12) ** 2 - 4.0 * (1 - (1 - i / 12) ** 2)) for i in range(25)], (58, 24, 18, 255)); q.stroke([(-14.5, my + 1.8), (0, my), (14.5, my + 1.8)], 1.8, BK, .4)
        q.stroke([(-8, my - 7), (0, my - 8), (8, my - 7)], 1.0, sk, .6); return q.im
    if talk: openm(mw * .72, 11 if m not in ("flat", "frown", "sad", "angry") else 7, 3 if m not in ("frown", "sad", "angry") else -2)
    elif m in ("grin", "grin_closed"): openm(mw * (1.12 if cid == "GIRL" else 1.0), 8.6 if cid == "GIRL" else 9.5, 4.6 if cid == "GIRL" else 7)
    elif m == "open": openm(mw * .85, 12, 5)
    elif m == "shock": q.ell(0, my, 5, 7, (74, 22, 20, 255)); q.ell(0, my - 3.6, 3.4, 2.6, (198, 72, 62, 255))
    elif m == "lips":
        q.stroke([(-13, my), (-4, my + 2.0), (0, my + 1.3), (4, my + 2.0), (13, my)], 3.0, LIP or SKL + (255,), .7); q.stroke([(-12, my), (0, my - 2.2), (12, my)], 3.4, LIP or SKL + (255,), .7); q.stroke([(-14, my + .3), (0, my - .2), (14, my + .3)], 1.2, (70, 40, 34, 255), .5)
    elif m == "flat": q.stroke([(-mw * .55, my), (mw * .55, my)], W, BK)
    elif m in ("frown", "sad", "worried", "angry"): q.stroke([(-mw * .6, my - 3), (0, my + 1.4), (mw * .6, my - 3)], W, BK)
    elif m == "smirk" or (cid == "TEEN" and m in ("smile", "half", "blink")):
        q.stroke([(-11, my - 1.6), (-4, my - 3.6), (4, my - 1.2), (9.6, my + 4.2)], W * 1.05, BK, .2); arc(-2.5, my - 7.6, 3.4, -.6, .9)
        if cid == "GIRL": q.stroke([(8, my + 5.6), (12, my + 3.6)], 2.2, BK)
    else:
        if cid == "MOM":
            q.stroke([(-13, my + 1.6), (-4, my + 2.6), (0, my + 1.4), (4, my + 2.6), (13, my + 1.6)], 3.0, LIP, .75, .1); q.stroke([(-12, my - .5), (0, my - 4.2), (12, my - .5)], 4.6, LIP, .75, .1)
        q.stroke([(-mw, my + 3.6), (-mw * .5, my - .7), (0, my - 2.2), (mw * .5, my - .7), (mw, my + 3.6)], W * (.8 if cid == "MOM" else 1), BK, .3)
    return q.im
EXPRS = ["smile", "grin", "open", "frown", "flat", "smirk", "worried", "sad", "shock", "angry", "half", "blink", "lips", "grin_closed", "squint"]
def faces():
    for c in FACE:
        for x in EXPRS:
            for t in (False, True): save(face(c, x, t), f"face_{c}_{x}{'_talk' if t else ''}.png")
if __name__ == "__main__":
    torsos(); cables()
    pennant(); wood(); art(); menus(); lantern(); paper(); faces()
    n = sorted(f for f in os.listdir(OUT) if f.endswith("png")); print(len(n))
