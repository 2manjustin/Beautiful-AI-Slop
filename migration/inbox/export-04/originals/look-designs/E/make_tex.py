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
def pennant():
    s = 2; W, Hh = 1500 * s, 800 * s
    im = Image.new("RGB", (W, Hh), (27, 44, 92)); d = ImageDraw.Draw(im)
    wh = (236, 230, 220)
    f = F("georgiab.ttf", 235 * s)
    # slab-serif YALE built from strokes so it reads like felt letters
    x = 520 * s; y0, y1 = 285 * s, 510 * s; st = 46 * s; sf = 26 * s; h = y1 - y0
    def rect(a, b, c, e): d.rectangle([a, b, c, e], fill=wh)
    def poly(p): d.polygon(p, fill=wh)
    def serif(cx, y, w): rect(cx - w / 2, y, cx + w / 2, y + sf)
    w = 175 * s   # Y
    poly([(x + 22*s, y0), (x + 74*s, y0), (x + w/2 + 24*s, y0 + h*.55), (x + w/2 - 24*s, y0 + h*.55)]); poly([(x + w - 60*s, y0), (x + w - 20*s, y0), (x + w/2 + 24*s, y0 + h*.6), (x + w/2 - 14*s, y0 + h*.5)])
    rect(x + w/2 - st/2, y0 + h*.5, x + w/2 + st/2, y1); serif(x + w/2, y1 - sf, 100*s); serif(x + 46*s, y0, 92*s); serif(x + w - 40*s, y0, 80*s)
    x += 158 * s; w = 185 * s   # A
    poly([(x + w/2 - 34*s, y0), (x + w/2 + 20*s, y0), (x + w - 14*s, y1), (x + w - 68*s, y1)]); poly([(x + w/2 - 20*s, y0), (x + w/2 + 6*s, y0), (x + 52*s, y1), (x + 22*s, y1)])
    rect(x + 48*s, y0 + h*.6, x + w - 50*s, y0 + h*.72); serif(x + 40*s, y1 - sf, 80*s); serif(x + w - 40*s, y1 - sf, 92*s)
    x += 204 * s; w = 150 * s   # L
    rect(x + 22*s, y0, x + 22*s + st, y1); serif(x + 45*s, y0, 92*s); rect(x, y1 - sf*1.25, x + w, y1); rect(x + w - 26*s, y1 - h*.36, x + w, y1)
    x += 166 * s; w = 158 * s   # E
    rect(x + 22*s, y0, x + 22*s + st, y1); rect(x, y0, x + w, y0 + sf*1.2); rect(x, y1 - sf*1.2, x + w, y1); rect(x + w - 26*s, y0, x + w, y0 + h*.3); rect(x + w - 26*s, y1 - h*.32, x + w, y1)
    rect(x + 60*s, y0 + h*.44, x + w*.72, y0 + h*.56); rect(x + w*.66, y0 + h*.34, x + w*.76, y0 + h*.66)
    k_ = .84; box = (500 * s, 270 * s, 1260 * s, 530 * s); t_ = im.crop(box); d.rectangle(box, fill=(27, 44, 92)); t_ = t_.resize((int(t_.width * k_), int(t_.height * k_)), Image.LANCZOS); m_ = Image.new('L', t_.size, 255).rotate(4, Image.BICUBIC, expand=True); im.paste(t_.rotate(4, Image.BICUBIC, expand=True), (474 * s, 276 * s), m_); d = ImageDraw.Draw(im)
    # crest
    cx, cy = 280 * s, 398 * s; lw = 7 * s
    def L(p, w=lw): d.line([(cx + a * s, cy + b * s) for a, b in p], fill=wh, width=w, joint="curve")
    def shield(k):
        p = [(-92*k, -105*k), (92*k, -105*k), (92*k, 20*k)] + [(92*k*math.cos(t), 20*k + 125*k*math.sin(t)**.9) for t in [i/16*math.pi for i in range(1, 16)]] + [(-92*k, 20*k), (-92*k, -105*k)]
        return p
    L(shield(1.0)); L(shield(.86), 3 * s)
    L([(0, -48), (-18, -58), (-62, -58), (-62, 34), (-18, 34), (0, 44), (18, 34), (62, 34), (62, -58), (18, -58), (0, -48), (0, 44)], 6 * s)
    for r in range(5):
        for sx in (-1, 1): L([(sx * 14, -42 + 15 * r), (sx * 52, -42 + 15 * r)], 4 * s)
    for sx in (-1, 1):     # laurel
        for i in range(17):
            t = math.radians(-52 + i * 7.2); r = 142
            x_, y_ = sx * r * math.cos(t) * .92, r * 1.12 * math.sin(t)
            for off in (-1, 1):
                a = t + off * .9 + math.pi / 2 * (-1)
                ex, ey = x_ + sx * 24 * math.cos(a), y_ + 24 * math.sin(a)
                d.line([(cx + x_ * s, cy + y_ * s), (cx + ex * s, cy + ey * s)], fill=wh, width=6 * s)
        L([(sx * 142 * .92 * math.cos(math.radians(q)), 142 * 1.12 * math.sin(math.radians(q))) for q in range(-54, 74, 6)], 4 * s)
    for sy, txt in ((-1, "UNIVERSITY"), (1, "UNIVERSITY")):   # ribbons
        top = [(-105, sy * 142 + 14), (-60, sy * 158), (0, sy * 164), (60, sy * 158), (105, sy * 142 + 14)]
        band = top + [(a, b + 36) for a, b in top[::-1]]
        d.polygon([(cx + a * s, cy + (b - 18) * s) for a, b in band], fill=(27, 44, 92)); L([(a, b - 18) for a, b in band + band[:1]], 5 * s)
        ft = F("georgiab.ttf", 25 * s); tw = d.textlength(txt, ft); d.text((cx - tw / 2, cy + (sy * 162 - 12) * s), txt, font=ft, fill=wh)
    im = im.resize((W // s, Hh // s), Image.LANCZOS)
    a = np.asarray(im).astype(float); n = np.random.RandomState(1).normal(0, 4.0, a.shape[:2])[..., None]
    Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8)).save(f"{T}/pennant.png")

# ---------------------------------------------------------------- wall art
def scroll(name, bg, ink, txt, w=260, h=900, art=False):
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    d.rectangle([10, 10, w - 10, h - 10], outline=tuple(int(c * .75) for c in bg), width=4)
    f = F("simkai.ttf", int(w * .62)); y = h * .06
    for ch in txt:
        d.text((w * .19, y), ch, font=f, fill=ink, stroke_width=4, stroke_fill=ink); y += w * .7
    if art:
        d.ellipse([w*.2, h*.62, w*.55, h*.62 + w*.35], fill=(190, 80, 50)); d.ellipse([w*.45, h*.76, w*.75, h*.76 + w*.3], fill=(70, 66, 60))
    im.save(f"{T}/{name}.png")
def landscape():
    W, H_ = 1200, 860; im = Image.new("RGB", (W, H_), (150, 112, 84)); d = ImageDraw.Draw(im)
    for y in range(H_): d.line([(0, y), (W, y)], fill=(int(158 - y * .03), int(116 + y * .01), int(92 - y * .02)))
    layers = [(300, 90, (118, 96, 78)), (400, 80, (92, 88, 66)), (500, 70, (64, 72, 52)), (610, 70, (120, 112, 74)), (700, 60, (54, 60, 46)), (780, 40, (38, 42, 34))]
    for b, a, c in layers:
        p = rnd.random() * 6; q = rnd.random() * 6
        pts = [(x, b - a * math.sin(x / 210 + p) - a * .5 * math.sin(x / 90 + q)) for x in range(0, W + 20, 20)]
        d.polygon(pts + [(W, H_), (0, H_)], fill=c)
    for cx, cy in ((240, 640), (820, 560), (980, 720)): d.ellipse([cx - 110, cy - 34, cx + 110, cy + 34], fill=(168, 150, 110))
    for k in range(5): d.line([(300 + k*60, 150 + k*13), (325 + k*60, 140 + k*13), (350 + k*60, 150 + k*13)], fill=(50, 40, 34), width=5)
    im.filter(ImageFilter.GaussianBlur(2)).save(f"{T}/landscape.png")
def menu():
    W, H_ = 2400, 560; im = Image.new("RGB", (W, H_), (190, 24, 24)); d = ImageDraw.Draw(im)
    f1 = F("msyhbd.ttc", 52); f2 = F("msyh.ttc", 24); n = 4; pw = W / n
    names = ["招牌套餐", "包子 点心", "经典汉堡", "饮料 小吃"]
    for i in range(n):
        x0, x1 = i * pw + 16, (i + 1) * pw - 16
        d.rectangle([x0, 26, x1, H_ - 26], fill=(255, 246, 236))
        d.text((x0 + 120, 40), names[i], font=f1, fill=(60, 30, 26))
        def burger(cx, cy, k):
            d.ellipse([cx-150*k, cy+50*k, cx+150*k, cy+92*k], fill=(214, 206, 200))
            d.rounded_rectangle([cx-112*k, cy+22*k, cx+112*k, cy+64*k], 18*k, fill=(214, 140, 58))
            d.rounded_rectangle([cx-118*k, cy+2*k, cx+118*k, cy+30*k], 12*k, fill=(104, 54, 28))
            d.polygon([(cx-120*k, cy+2*k), (cx+120*k, cy+2*k), (cx+60*k, cy+24*k), (cx+10*k, cy+4*k), (cx-50*k, cy+24*k)], fill=(250, 196, 44))
            d.rounded_rectangle([cx-122*k, cy-12*k, cx+122*k, cy+4*k], 8*k, fill=(206, 44, 34)); d.rounded_rectangle([cx-128*k, cy-24*k, cx+128*k, cy-8*k], 8*k, fill=(94, 160, 52))
            d.pieslice([cx-116*k, cy-100*k, cx+116*k, cy+56*k], 180, 360, fill=(226, 150, 62))
        if i == 2: burger((x0 + x1) / 2, 320, 1.45)
        elif i == 0:
            cx = (x0 + x1) / 2; d.ellipse([cx-190, 300, cx+190, 440], fill=(220, 214, 208))
            for k in range(26):
                a_, b_ = cx + rnd.uniform(-140, 100), 260 + rnd.uniform(0, 90); d.ellipse([a_, b_, a_ + rnd.uniform(40, 80), b_ + rnd.uniform(30, 60)], fill=rnd.choice([(232, 150, 50), (216, 90, 40), (120, 170, 60), (244, 200, 90)]))
        else:
            for r in range(7):
                y = 130 + r * 54; d.rectangle([x0 + 40, y, x0 + 40 + rnd.randint(180, 300), y + 14], fill=(110, 80, 72)); d.rectangle([x0 + 40, y + 22, x0 + 40 + rnd.randint(120, 240), y + 30], fill=(180, 160, 150)); d.rectangle([x1 - 110, y, x1 - 50, y + 14], fill=(196, 60, 40))
    im.save(f"{T}/menu.png")
def test():
    W, H_ = 640, 900; im = Image.new("RGB", (W, H_), (246, 240, 178)); d = ImageDraw.Draw(im); k = (30, 26, 22)
    f = F("segoeprb.ttf", 130); d.text((60, 60), "TEST", font=f, fill=k, stroke_width=4, stroke_fill=k); d.line([(440, 60), (580, 40)], fill=k, width=9)
    d.line([(60, 280), (580, 280)], fill=k, width=10); d.line([(60, 310), (580, 310)], fill=k, width=4)
    for i, y in enumerate((390, 470, 560, 660)): d.line([(70, y), (110, y)], fill=k, width=8); d.line([(140, y), (300 + 60 * (i % 2), y)], fill=k, width=8)
    d.text((390, 590), "A+", font=F("segoeprb.ttf", 110), fill=(190, 40, 30))
    for i in range(9): d.line([(70 + i * 56, 820), (92 + i * 56, 836)], fill=k, width=12)
    im.save(f"{T}/test.png")
def lantern_orn():
    """ornament ring: u = one pleated panel pair, v = 0 bottom .. 1 top. white = paper, black = painted scrollwork"""
    W, H_ = 512, 1024; im = Image.new("L", (W, H_), 255); d = ImageDraw.Draw(im)
    for flip in (0, 1):
        def P(x, y): return (x, y if not flip else H_ - y)
        def arc(cx, cy, r, a0, a1, w=17):
            d.line([P(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 8)], fill=0, width=w, joint="curve")
        c = W / 2
        arc(c - 58, 850, 46, -30, 280); arc(c + 58, 850, 46, -100, 210); arc(c, 800, 40, 180, 360); arc(c - 120, 905, 34, -90, 200); arc(c + 120, 905, 34, -20, 270)
        d.line([P(c, 760), P(c, 1000)], fill=0, width=18); d.line([P(40, 960), P(W - 40, 960)], fill=0, width=14)
    im.filter(ImageFilter.GaussianBlur(1.5)).save(f"{T}/lantern_orn.png")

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
    pennant(); landscape(); menu(); test(); lantern_orn()
    scroll("scroll_red", (178, 34, 24), (44, 14, 12), "福满人间"); scroll("scroll_cream", (226, 206, 170), (52, 44, 38), "春和景明"); scroll("scroll_art", (228, 210, 178), (60, 50, 42), "茶香", art=True)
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
