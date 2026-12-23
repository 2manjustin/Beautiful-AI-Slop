"""Leo's Quest - Part 1 (20 s, 1080x1920, visuals only).

A wide 16:9 "panel" is animated in the middle of a vertical frame, with a
blurred zoom of the same shot filling the top and bottom, plus game-style
quest pop-ups.

Usage:
  python render.py out.mp4                 # full render
  PREVIEW=1,5,10 python render.py outdir   # write PNG stills at those seconds
"""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H, S = 1080, 608, 2          # panel size, supersampling factor
VW, VH = 1080, 1920             # vertical output
PY = (VH - H) // 2              # panel top in the vertical frame
FPS, DUR = 24, 20.0
N = int(FPS * DUR)
FD = "C:/Windows/Fonts/"

# ---------------------------------------------------------------- helpers
_fc = {}
def F(name, size, var=None):
    key = (name, int(size), var)
    if key not in _fc:
        f = ImageFont.truetype(FD + name, max(1, int(size)))
        if var:
            try: f.set_variation_by_name(var)
            except Exception: pass
        _fc[key] = f
    return _fc[key]

def COND(size): return F("bahnschrift.ttf", size, "Bold Condensed")

def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def lerp(a, b, t): return a + (b - a) * t
def prog(t, t0, t1): return clamp((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t0)
def ease_io(p): return p * p * (3 - 2 * p)
def ease_back(p, s=1.9):
    p -= 1; return 1 + p * p * ((s + 1) * p + s)
def ease_bounce(p):
    n1, d1 = 7.5625, 2.75
    if p < 1 / d1: return n1 * p * p
    if p < 2 / d1: p -= 1.5 / d1; return n1 * p * p + .75
    if p < 2.5 / d1: p -= 2.25 / d1; return n1 * p * p + .9375
    p -= 2.625 / d1; return n1 * p * p + .984375

def seg(t, keys):
    """Piecewise eased interpolation over [(time, value), ...]; values may be tuples."""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            p = ease_io(prog(t, t0, t1))
            if isinstance(v0, tuple): return tuple(lerp(a, b, p) for a, b in zip(v0, v1))
            return lerp(v0, v1, p)
    return keys[-1][1]

class P:
    """ImageDraw wrapper working in panel units, scaled by k."""
    def __init__(s, img, k=S):
        s.img, s.k = img, k
        s.d = ImageDraw.Draw(img, "RGBA")
    def _b(s, b): return [v * s.k for v in b]
    def rect(s, b, fill=None, r=0, outline=None, w=0):
        b = s._b(b)
        if b[2] <= b[0] or b[3] <= b[1]: return
        r = min(r * s.k, (b[2] - b[0]) / 2 - 0.5, (b[3] - b[1]) / 2 - 0.5)
        if r >= 1: s.d.rounded_rectangle(b, r, fill=fill, outline=outline, width=int(w * s.k))
        else: s.d.rectangle(b, fill=fill, outline=outline, width=int(w * s.k))
    def poly(s, pts, fill): s.d.polygon([(x * s.k, y * s.k) for x, y in pts], fill=fill)
    def ell(s, b, fill=None, outline=None, w=0):
        s.d.ellipse(s._b(b), fill=fill, outline=outline, width=int(w * s.k))
    def line(s, pts, fill, w):
        s.d.line([(x * s.k, y * s.k) for x, y in pts], fill=fill, width=max(1, int(w * s.k)), joint="curve")
    def arc(s, b, a0, a1, fill, w): s.d.arc(s._b(b), a0, a1, fill=fill, width=int(w * s.k))
    def text(s, xy, txt, font, fill, anchor="la", stroke=0, sfill=None):
        s.d.text((xy[0] * s.k, xy[1] * s.k), txt, font=font, fill=fill, anchor=anchor,
                 stroke_width=int(stroke * s.k), stroke_fill=sfill)

def rot_rect(px, py, ang, length, width, start=0.0):
    """Rectangle from a pivot along a direction (deg; 0 = down, 90 = right)."""
    a = math.radians(ang); dx, dy = math.sin(a), math.cos(a); nx, ny = dy, -dx
    hw = width / 2
    p0 = (px + dx * start, py + dy * start); p1 = (px + dx * length, py + dy * length)
    return [(p0[0] + nx * hw, p0[1] + ny * hw), (p1[0] + nx * hw, p1[1] + ny * hw),
            (p1[0] - nx * hw, p1[1] - ny * hw), (p0[0] - nx * hw, p0[1] - ny * hw)]

# ---------------------------------------------------------------- palette
SKIN, SKIN_D = (246, 214, 170), (222, 182, 138)
HAIR, HAIR_H = (36, 29, 27), (78, 64, 58)
JACK, JACK_D = (44, 98, 214), (30, 68, 165)
SHIRT, GOLD = (238, 238, 242), (232, 180, 60)
INK = (24, 20, 22)
LAMPS = [(170, 112), (460, 78), (1000, 100)]

# ---------------------------------------------------------------- static set
def window(p, x0, y0, x1, y1, seed):
    rng = random.Random(seed)
    p.rect((x0 - 10, y0 - 10, x1 + 10, y1 + 10), fill=(58, 28, 16), r=6)
    p.rect((x0, y0, x1, y1), fill=(22, 32, 72))
    p.rect((x0, y0 + (y1 - y0) * .55, x1, y1), fill=(36, 46, 96))
    x = x0
    while x < x1:
        bw = rng.randint(26, 50); bh = rng.randint(60, int((y1 - y0) * .8))
        p.rect((x, y1 - bh, min(x + bw, x1), y1), fill=(16, 20, 44))
        for wy in range(int(y1 - bh + 8), int(y1 - 6), 14):
            for wx in range(x + 5, min(x + bw, x1) - 6, 11):
                if rng.random() < .45:
                    p.rect((wx, wy, wx + 5, wy + 7), fill=rng.choice([(255, 205, 120), (255, 180, 90), (170, 210, 255)]))
        x += bw + rng.randint(2, 8)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    p.rect((mx - 4, y0, mx + 4, y1), fill=(58, 28, 16))
    p.rect((x0, my - 4, x1, my + 4), fill=(58, 28, 16))

def build_bg():
    g = np.linspace(0, 1, H * S)[:, None, None]
    top, bot = np.array([60, 25, 17]), np.array([128, 62, 36])
    arr = (top + (bot - top) * g) * np.ones((1, W * S, 1))
    img = Image.fromarray(arr.astype("uint8"))
    p = P(img)
    for i in range(0, W, 56): p.rect((i, 0, i + 3, 410), fill=(30, 12, 8, 70))     # wall slats
    p.rect((0, 0, W, 26), fill=(50, 22, 14))                                          # ceiling beam
    window(p, 40, 100, 290, 330, 1)
    window(p, 940, 110, 1060, 320, 2)
    # wall art
    p.rect((330, 120, 440, 236), fill=(92, 50, 26), r=4)
    p.rect((342, 132, 428, 224), fill=(214, 186, 136))
    p.ell((390, 146, 416, 172), fill=(200, 60, 40))
    p.poly([(342, 224), (372, 168), (398, 224)], fill=(120, 90, 70))
    p.poly([(380, 224), (408, 182), (428, 210), (428, 224)], fill=(90, 70, 60))
    # back counter + far diners
    p.rect((300, 318, 650, 410), fill=(74, 36, 20))
    p.rect((300, 312, 650, 324), fill=(110, 58, 32))
    for bx, col in [(380, (70, 110, 90)), (470, (120, 80, 140)), (575, (150, 110, 60))]:
        p.rect((bx - 26, 300, bx + 26, 410), fill=col, r=10)
        p.rect((bx - 20, 252, bx + 20, 294), fill=(214, 180, 140), r=8)
        p.rect((bx - 22, 246, bx + 22, 262), fill=(40, 30, 28), r=6)
    # wooden pillar
    rng = random.Random(7)
    p.rect((640, 0, 920, 430), fill=(118, 62, 34))
    for _ in range(26):
        gx = rng.uniform(650, 910); pts = []
        for y in range(0, 431, 30): pts.append((gx + 4 * math.sin(y / 40 + gx), y))
        p.line(pts, fill=(84, 42, 22, 140), w=rng.uniform(1.5, 3))
    p.rect((640, 0, 652, 430), fill=(156, 90, 52))
    p.rect((904, 0, 920, 430), fill=(78, 38, 20))
    # booth seats
    p.rect((0, 398, W, 414), fill=(92, 46, 24))
    p.rect((0, 412, W, H), fill=(136, 26, 24))
    for i in range(-20, W, 96):
        p.rect((i + 4, 452, i + 92, H), fill=(152, 32, 28), r=18)
        p.rect((i + 10, 460, i + 34, H), fill=(176, 50, 40, 160), r=10)
        p.rect((i + 88, 452, i + 96, H), fill=(84, 14, 14))
    p.rect((0, 414, W, 456), fill=(168, 40, 34), r=20)
    p.rect((0, 418, W, 426), fill=(220, 110, 90, 110))
    # lamps
    for lx, ly in LAMPS:
        p.line([(lx, 0), (lx, ly - 30)], fill=(30, 20, 15), w=3)
        p.poly([(lx - 18, ly - 34), (lx + 18, ly - 34), (lx + 48, ly), (lx - 48, ly)], fill=(205, 72, 36))
        p.ell((lx - 48, ly - 6, lx + 48, ly + 8), fill=(255, 220, 150))
    img = img.filter(ImageFilter.GaussianBlur(2.2 * S))       # depth of field
    glow = Image.new("RGB", img.size); gp = P(glow)
    for lx, ly in LAMPS:
        gp.ell((lx - 150, ly - 100, lx + 150, ly + 190), fill=(110, 54, 18))
        gp.ell((lx - 60, ly - 30, lx + 60, ly + 60), fill=(255, 170, 80))
    glow = glow.filter(ImageFilter.GaussianBlur(36 * S))
    return ImageChops.add(img, glow)

def build_poster():
    pw, ph = 180, 172
    im = Image.new("RGBA", (pw * S, ph * S), (0, 0, 0, 0)); p = P(im)
    p.rect((0, 0, pw, ph), fill=(246, 234, 204), r=4, outline=(168, 30, 30), w=6)
    p.rect((6, 6, pw - 6, 34), fill=(168, 30, 30))
    p.text((pw / 2, 21), "GRAND PRIZE", F("arialbd.ttf", 16 * S), (255, 240, 200), "mm")
    p.text((pw / 2, 64), "CHEF", F("impact.ttf", 54 * S), (150, 24, 24), "mm")
    p.text((pw / 2, 104), "CHAMPIONSHIP", COND(26 * S), (40, 30, 30), "mm")
    cx = pw / 2
    p.ell((cx - 34, 120, cx - 14, 142), outline=GOLD, w=5)
    p.ell((cx + 14, 120, cx + 34, 142), outline=GOLD, w=5)
    p.poly([(cx - 24, 116), (cx + 24, 116), (cx + 14, 146), (cx - 14, 146)], fill=GOLD)
    p.rect((cx - 5, 146, cx + 5, 156), fill=GOLD)
    p.rect((cx - 18, 156, cx + 18, 164), fill=(190, 140, 40))
    return im.rotate(4, resample=Image.BICUBIC, expand=True)

def build_vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    r = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
    return r.astype("float32")

def build_title():
    im = Image.new("RGBA", (VW, PY), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((540, 380), "LEO'S QUEST", font=F("impact.ttf", 170), fill=(255, 255, 255),
           anchor="mm", stroke_width=11, stroke_fill=(0, 0, 0))
    d.rounded_rectangle((420, 482, 660, 566), 18, fill=(255, 206, 0), outline=(0, 0, 0), width=6)
    d.text((540, 524), "PART 1", font=F("impact.ttf", 60), fill=(0, 0, 0), anchor="mm")
    return im

BG = build_bg()
POSTER = build_poster()
POSTER_POS = (696, 140)
VIG = build_vignette()
TITLE = build_title()

# ---------------------------------------------------------------- character
def arm_from(pivot, target):
    dx, dy = target[0] - pivot[0], target[1] - pivot[1]
    return math.degrees(math.atan2(dx, dy)), clamp(math.hypot(dx, dy), 150, 245)

def draw_arm(p, pivot, target, tape=False):
    ang, L = arm_from(pivot, target)
    p.ell((pivot[0] - 34, pivot[1] - 34, pivot[0] + 34, pivot[1] + 34), fill=JACK)
    p.poly(rot_rect(*pivot, ang, L - 40, 66), fill=JACK)
    p.poly(rot_rect(*pivot, ang, L - 40, 22, start=0), fill=(255, 255, 255, 18))
    p.poly(rot_rect(*pivot, ang, L - 40, 66, start=L - 54), fill=GOLD)
    p.poly(rot_rect(*pivot, ang, L, 54, start=L - 44), fill=SKIN)
    a = math.radians(ang)
    hx, hy = pivot[0] + math.sin(a) * (L - 20), pivot[1] + math.cos(a) * (L - 20)
    if tape:
        p.ell((hx - 28, hy - 28, hx + 28, hy + 28), fill=(236, 226, 196))
        p.ell((hx - 13, hy - 13, hx + 13, hy + 13), fill=(120, 86, 56))

def draw_head(p, x, ty, c):
    t = c["turn"]; hb = ty - 14; hh, hw = 168, 178
    hx = x + (1 - t) * 14; top = hb - hh
    p.rect((hx - hw / 2, top, hx + hw / 2, hb), fill=SKIN, r=34)
    p.rect((hx + hw / 2 - 22, top + 12, hx + hw / 2, hb - 8), fill=SKIN_D, r=16)
    # hair
    p.rect((hx - hw / 2 - 8, top - 14, hx + hw / 2 + 8, top + 34), fill=HAIR, r=22)
    rng = random.Random(3)
    for i in range(7):
        cx = hx - hw / 2 + 8 + i * (hw - 16) / 6; h_ = rng.randint(8, 20)
        p.rect((cx - 22, top - 14 - h_ + 10, cx + 22, top + 4), fill=HAIR, r=12)
    p.rect((hx - 40, top - 16, hx + 4, top - 10), fill=HAIR_H + (150,), r=3)
    fx = (1 - t) * 48
    for ox, ln in [(-52, 20), (-16, 26), (22, 20), (56, 16)]:
        lx = hx + ox + fx * .6
        p.poly([(lx - 22, top + 30), (lx + 22, top + 30), (lx + 8, top + 30 + ln), (lx - 6, top + 26 + ln)], fill=HAIR)
    p.rect((hx - hw / 2 - 10, top + 20, hx - hw / 2 + 14 + (1 - t) * 50, top + 96 - t * 22), fill=HAIR, r=10)
    p.rect((hx + hw / 2 - 12, top + 20, hx + hw / 2 + 10, top + 70), fill=HAIR, r=10)
    # face
    expr, blink = c["expr"], c["blink"]
    ey = top + hh * .56
    eyes = ([-36] if t > .4 else []) + [36]
    for ex in eyes:
        sg = 1 if ex > 0 else -1
        cx = hx + ex * (.55 + .45 * t) + fx
        if expr == "shock":
            p.ell((cx - 18, ey - 24, cx + 18, ey + 24), fill=(255, 255, 255), outline=INK, w=3)
            p.ell((cx - 6, ey - 4, cx + 6, ey + 8), fill=INK)
        else:
            eh = max(2, 19 * blink)
            p.rect((cx - 10, ey - eh, cx + 10, ey + eh), fill=INK, r=8 if eh > 9 else 0)
            if blink > .5: p.ell((cx - 6, ey - 14, cx + 1, ey - 7), fill=(255, 255, 255))
        by = ey - 34 - (14 if expr == "shock" else 0)
        tilt = {"det": 9, "smile": -4, "shock": -8}.get(expr, 0)
        p.line([(cx + sg * 22, by - tilt / 2), (cx - sg * 16, by + tilt / 2)], fill=HAIR, w=10)
    mx, my = hx + fx * 1.05, top + hh * .82
    if expr == "smile":
        p.arc((mx - 26, my - 22, mx + 26, my + 10), 20, 160, (70, 30, 30), 6)
    elif expr == "det":
        p.line([(mx - 18, my), (mx + 12, my - 3), (mx + 22, my - 10)], (70, 30, 30), 6)
    elif expr == "shock":
        p.ell((mx - 16, my - 14, mx + 16, my + 22), fill=(70, 24, 30))
        p.ell((mx - 9, my + 6, mx + 9, my + 18), fill=(220, 90, 100))
    else:
        p.line([(mx - 14, my - 2), (mx + 14, my - 2)], (70, 30, 30), 6)
    if c["gloom"] > 0:
        a = int(150 * c["gloom"])
        for gx in (-40, -14, 12, 38):
            p.line([(hx + gx, top + 36), (hx + gx, top + 64)], (90, 60, 160, a), 5)
    if c["sweat"] > 0:
        sx = hx + hw / 2 + 2; sy = top + 50 + 26 * c["sweat"]
        p.poly([(sx, sy - 26), (sx - 13, sy), (sx + 13, sy)], fill=(150, 210, 255))
        p.ell((sx - 13, sy - 12, sx + 13, sy + 14), fill=(150, 210, 255))
        p.ell((sx - 6, sy - 6, sx, sy + 2), fill=(255, 255, 255))

def draw_char(p, c):
    x, ty, tw = c["x"], c["ty"], 230
    p.rect((x - tw / 2, ty, x + tw / 2, ty + 340), fill=JACK, r=26)
    p.rect((x + tw / 2 - 34, ty + 10, x + tw / 2, ty + 340), fill=JACK_D, r=14)
    p.rect((x - 22, ty + 4, x + 22, ty + 340), fill=SHIRT)
    p.poly([(x - 22, ty), (x - 62, ty), (x - 30, ty + 96), (x - 22, ty + 96)], fill=JACK_D)
    p.poly([(x + 22, ty), (x + 62, ty), (x + 30, ty + 96), (x + 22, ty + 96)], fill=JACK_D)
    p.line([(x - 70, ty + 150), (x - 70, ty + 260)], JACK_D, 4)
    p.rect((x - 28, ty - 22, x + 28, ty + 8), fill=SKIN_D)
    draw_head(p, x, ty, c)
    draw_arm(p, (x - 128, ty + 30), c["lh"], tape=c["tape"])
    draw_arm(p, (x + 128, ty + 30), c["rh"])

BLINKS = [1.6, 9.7, 12.3]
DOWN_R, DOWN_L = (663, 570), (377, 570)
TOWERS = [(130, 20, 14.6), (235, 27, 15.0), (335, 17, 15.4)]   # x, plates, settle time
LANDS = [lt - 0.6 + 0.6 / 2.75 for _, _, lt in TOWERS]

def char_state(t):
    c = dict(ty=350 + 2 * math.sin(t * math.pi), turn=0.0, expr="det", tape=False,
             sweat=0.0, gloom=0.0, blink=1.0)
    c["blink"] = max(0.08, min(1 - clamp(1 - abs(t - b) / 0.08) for b in BLINKS))
    if t < 8:
        c["tape"] = True
        c["x"] = seg(t, [(0, 560), (4.0, 560), (4.8, 610), (7.0, 610), (7.8, 520)])
        if t < 5.3:
            c["rh"] = seg(t, [(0, (712, 232)), (3.0, (712, 232)), (3.6, (716, 170)), (4.0, (716, 170)),
                              (4.8, (856, 168)), (5.3, (840, 222))])
        elif t < 6.8:
            c["rh"] = (790 + 50 * math.cos((t - 5.3) * 2 * math.pi / .75), 222 + 4 * math.sin((t - 5.3) * 9))
        else:
            c["rh"] = seg(t, [(6.8, (840, 222)), (7.8, DOWN_R)])
        c["lh"] = (c["x"] - 70, 540)
    elif t < 13:
        c["x"] = 520
        c["turn"] = seg(t, [(8.0, 0.0), (8.5, 1.0)])
        c["expr"] = "smile" if t < 10.6 else "det"
        pump = ease_back(prog(t, 10.8, 11.15))
        c["rh"] = (lerp(DOWN_R[0], 705, pump), lerp(DOWN_R[1], 175, pump))
        if t > 12.6: c["rh"] = seg(t, [(12.6, (705, 175)), (13.0, DOWN_R)])
        c["lh"] = DOWN_L
    else:
        c["x"] = 520; c["turn"] = 1.0
        shock = t >= LANDS[0]
        c["expr"] = "shock" if shock else ("smile" if t < 13.6 else "neutral")
        tr = 3 * math.sin(t * 55) if shock else 0
        r = seg(t, [(LANDS[0], DOWN_R), (LANDS[0] + .2, (735, 205))])
        l = seg(t, [(LANDS[0], DOWN_L), (LANDS[0] + .2, (300, 245))])
        c["rh"], c["lh"] = (r[0] + tr, r[1]), (l[0] - tr, l[1])
        c["sweat"] = prog(t, 15.4, 17.0)
        c["gloom"] = prog(t, 17.6, 18.4)
    return c

# ---------------------------------------------------------------- props
def draw_tapes(p, t):
    for (tx, ty_, ang), t0 in [((712, 150, 45), 3.8), ((870, 146, -45), 5.0)]:
        if t < t0: continue
        sc = ease_back(prog(t, t0, t0 + .18))
        p.poly(rot_rect(tx - 23 * sc * math.sin(math.radians(ang)), ty_ - 23 * sc * math.cos(math.radians(ang)),
                        ang, 46 * sc, 18 * sc), fill=(238, 228, 196, 215))

def draw_dishes(p, t):
    for cx, n, lt in TOWERS:
        if t < lt - .6: continue
        off = -720 * (1 - ease_bounce(prog(t, lt - .6, lt)))
        rng = random.Random(cx)
        for i in range(n):
            jx = rng.uniform(-4, 4); dirty = rng.random() < .35
            y = 600 - i * 13 + off
            if y < -30 or y > H + 30: continue
            p.ell((cx - 56 + jx, y - 12, cx + 56 + jx, y + 14), fill=(190, 198, 212))
            p.ell((cx - 56 + jx, y - 16, cx + 56 + jx, y + 8), fill=(246, 248, 252), outline=(90, 130, 200), w=2)
            p.ell((cx - 36 + jx, y - 11, cx + 36 + jx, y + 3), outline=(175, 188, 208), w=2)
            if dirty: p.ell((cx - 14 + jx, y - 9, cx + 6 + jx, y - 2), fill=(160, 120, 60, 170))

# ---------------------------------------------------------------- camera
def camera(t):
    if t < 3: p = t / 3; cx, cy, z = 540 + 20 * p, 304, 1.0 + .07 * ease_io(p)
    elif t < 8: p = (t - 3) / 5; cx, cy, z = 710 + 20 * p, 250, 1.5 + .06 * p
    elif t < 13: p = (t - 8) / 5; cx, cy, z = 600, 300, 1.22 + .06 * p
    elif t < 17.5: p = (t - 13) / 4.5; cx, cy, z = 520, 304, 1.0 + .04 * p
    else:
        p = ease_io(prog(t, 17.5, 19.2))
        cx, cy, z = lerp(520, 525, p), lerp(304, 262, p), lerp(1.04, 1.85, p) + .06 * prog(t, 19.2, 20)
    amp = sum(11 * math.exp(-(t - lt) * 11) for lt in LANDS if t >= lt)
    rng = random.Random(int(t * FPS))
    cx += rng.uniform(-amp, amp); cy += rng.uniform(-amp, amp)
    cw, ch = W / z, H / z
    x0 = clamp(cx - cw / 2, 0, W - cw); y0 = clamp(cy - ch / 2, 0, H - ch)
    return (x0 * S, y0 * S, (x0 + cw) * S, (y0 + ch) * S)

# ---------------------------------------------------------------- HUD
FLICK = [0.3, 1, 0.15, 0.9, 0.5, 1]
MAIN_BOX = (600, 70, 1040, 300)   # where the main-quest card sits on the panel

def draw_quest(layer, glow, box, col, head, l1, l2, status, filled, sc, status_dx=0):
    x0, y0, x1, y1 = box
    qx, qy = (x0 + x1) / 2, (y0 + y1) / 2
    T = lambda x, y: (qx + (x - qx) * sc, qy + (y - qy) * sc)
    def R(a, b, c_, d): (u, v), (w_, z) = T(a, b), T(c_, d); return (u, v, w_, z)
    p, g = P(layer), P(glow, 1)
    p.rect(R(x0, y0, x1, y1), fill=(8, 22, 48, 244), r=14 * sc)
    for yy in range(int(y0 + 6), int(y1 - 6), 5):
        p.line([T(x0 + 6, yy), T(x1 - 6, yy)], col + (16,), 1)
    p.rect(R(x0, y0, x1, y1), outline=col + (255,), w=3 * sc, r=14 * sc)
    g.rect(R(x0, y0, x1, y1), outline=col + (255,), w=10 * sc, r=14 * sc)
    for cx, cy, sx, sy in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        ox, oy = cx - 7 * sx, cy - 7 * sy
        p.line([T(ox, oy + 36 * sy), T(ox, oy), T(ox + 36 * sx, oy)], col + (255,), 6 * sc)
    for i in range(3): p.rect(R(x1 - 70 + i * 16, y0 + 18, x1 - 60 + i * 16, y0 + 26), fill=col + (200,))
    k = S * sc
    p.text(T(x0 + 28, y0 + 34), head, COND(32 * k), col + (255,), "lm")
    hw_ = COND(32 * k).getlength(head) / k
    p.line([T(x0 + 40 + hw_, y0 + 34), T(x1 - 90, y0 + 34)], col + (200,), 2 * sc)
    p.text(T(x0 + 28, y0 + 80), l1, COND(48 * k), (255, 255, 255, 255), "lm")
    p.text(T(x0 + 28, y0 + 128), l2, COND(48 * k), (255, 255, 255, 255), "lm")
    p.text(T(x0 + 28 + status_dx, y0 + 172), status, COND(30 * k), col + (255,), "lm")
    bx0, bx1, by0, by1 = x0 + 28, x1 - 28, y1 - 40, y1 - 18
    p.rect(R(bx0, by0, bx1, by1), outline=col + (255,), w=2 * sc)
    n = 18; sw = (bx1 - bx0 - 6) / n
    for i in range(n):
        a = 235 if i < filled else 34
        p.rect(R(bx0 + 3 + i * sw + 2, by0 + 4, bx0 + 3 + (i + 1) * sw - 2, by1 - 4), fill=col + (a,))

def hud(t):
    show_main = 9.0 <= t < 13.0
    show_side = 13.3 <= t < 17.9
    if not (show_main or show_side): return None
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if show_main:
        t0 = 9.0; sc = .7 + .3 * ease_back(prog(t, t0, t0 + .3))
        pct = int(round(5 * prog(t, 9.4, 10.2)))
        draw_quest(layer, glow, MAIN_BOX, (100, 225, 255), "MAIN QUEST:",
                   "WIN THE CHEF", "CHAMPIONSHIP", f"\u2014 {pct}% COMPLETE \u2014", 1 if pct >= 5 else 0, sc)
        a0 = FLICK[min(int((t - t0) * FPS), len(FLICK) - 1)]
    else:
        t0 = 13.3; sc = .7 + .3 * ease_back(prog(t, t0, t0 + .3))
        amp = sum(9 * math.exp(-(t - lt) * 10) for lt in LANDS if t >= lt)
        dx = random.Random(int(t * FPS) + 99).uniform(-amp, amp)
        draw_quest(layer, glow, (-24, -4, 416, 226), (255, 172, 50), "SIDE QUEST:",
                   "WASH 300", "DIRTY DISHES", "\u2014 0 / 300 \u2014", 0, sc * .8, dx)
        a0 = FLICK[min(int((t - t0) * FPS), len(FLICK) - 1)] * (1 - prog(t, 17.5, 17.9))
    layer = layer.resize((W, H), Image.LANCZOS)
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    glow.putalpha(glow.getchannel("A").point(lambda v: int(v * .55)))
    out = Image.alpha_composite(glow, layer)
    if a0 < 1: out.putalpha(out.getchannel("A").point(lambda v: int(v * a0)))
    return out

# ---------------------------------------------------------------- frame
def render(t):
    world = BG.copy()
    p = P(world)
    world.paste(POSTER, (POSTER_POS[0] * S, POSTER_POS[1] * S), POSTER)
    draw_tapes(p, t)
    draw_dishes(p, t)
    draw_char(p, char_state(t))
    panel = world.resize((W, H), Image.LANCZOS, box=camera(t))
    strength = .32 + .35 * prog(t, 17.5, 19.0)
    arr = np.asarray(panel).astype("float32") * np.clip(1 - strength * VIG, 0, 1)[..., None]
    arr *= np.array([1.0, .97, .93], dtype="float32")
    panel = Image.fromarray(arr.clip(0, 255).astype("uint8"))
    return finish(panel, t)

def finish(panel, t):
    """Quest HUD + vertical layout + title/ending text, on a finished 1080x608 panel."""
    h = hud(t)
    if h is not None:
        panel = Image.alpha_composite(panel.convert("RGBA"), h).convert("RGB")
    # vertical frame: blurred zoom of the shot behind the panel
    small = panel.resize((60, 107), Image.BILINEAR, box=(W / 2 - 171, 0, W / 2 + 171, H))
    small = small.filter(ImageFilter.GaussianBlur(2.2))
    frame = small.resize((VW, VH), Image.BICUBIC)
    frame = Image.fromarray((np.asarray(frame).astype("float32") * .68).astype("uint8"))
    frame.paste(panel, (0, PY))
    # series title (pops in, then stays)
    sc = ease_back(prog(t, .1, .55))
    if sc > .01:
        if sc < .999 or sc > 1.001:
            tl = TITLE.resize((max(1, int(VW * sc)), max(1, int(PY * sc))), Image.BICUBIC)
            frame.paste(tl, (int(540 - 540 * sc), int(400 - 400 * sc)), tl)
        else:
            frame.paste(TITLE, (0, 0), TITLE)
    # ending card
    if t >= 18.0:
        d = ImageDraw.Draw(frame)
        msg = "TO BE CONTINUED..."
        n = int(len(msg) * prog(t, 18.0, 18.9) + .999)
        d.text((540, 1460), msg[:n], font=F("impact.ttf", 104), fill=(255, 214, 0), anchor="mm",
               stroke_width=9, stroke_fill=(0, 0, 0))
        a = prog(t, 19.0, 19.4)
        if a > 0:
            ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
            ImageDraw.Draw(ov).text((540, 1575), "PART 2 SOON", font=F("arialbd.ttf", 54),
                                    fill=(255, 255, 255, int(255 * a)), anchor="mm",
                                    stroke_width=5, stroke_fill=(0, 0, 0, int(255 * a)))
            frame = Image.alpha_composite(frame.convert("RGBA"), ov).convert("RGB")
    return frame

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "leos_quest_part1.mp4"
    prev = os.environ.get("PREVIEW")
    if prev:
        os.makedirs(out, exist_ok=True)
        for s in prev.split(","):
            render(float(s)).save(os.path.join(out, f"t{float(s):05.2f}.png"))
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(render(i / FPS).tobytes())
        if i % 48 == 0: print(f"frame {i}/{N}", flush=True)
    ff.stdin.close(); ff.wait()
    print("done", out)

if __name__ == "__main__":
    main()
