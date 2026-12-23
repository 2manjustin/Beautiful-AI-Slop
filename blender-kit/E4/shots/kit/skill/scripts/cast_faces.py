"""cast_faces.py - parametric printed faces for new characters, drawn with texb's pen so they match the existing cast.
register(cid, F) makes texb.face / facepaint.paint understand the character; paint() = continuous face (lid, gaze, mouth) for talking."""
import math, os, random, sys
import texb as TB, facepaint as FP
from PIL import Image
BK = TB.BK; REG = {}; Pen0 = TB.Pen; _face0, _paint0 = TB.face, FP.paint
EXPRS = TB.EXPRS
# mouth shapes for talking: name -> (open, wide), smile is added by the caller
VISEMES = {"rest": (0, .5), "MBP": (0, .2), "FV": (.10, .2), "ST": (.20, .7), "EE": (.28, 1.), "EH": (.55, .5), "AH": (1., .15), "OH": (.62, -.7), "OO": (.32, -1.), "L": (.40, .3)}


def hx(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(c[:3])
def mixc(a, b, t): return tuple(int(round(x + (y - x) * t)) for x, y in zip(hx(a), hx(b)))


def register(cid, F):
    """F: ex ey rx ry (eyes), by (brow y), my mw (mouth), brow kind, brow_col, brow_w, lash, blush, lips, freckles, wrinkles, stubble, tash, skin (sRGB)"""
    sk = hx(F.get("skin", (222, 160, 122))); d = dict(ex=19, ey=64, rx=6.4, ry=10.2, by=84, my=36, mw=14, brow="bar", brow_col=BK, brow_w=1.0, skin=sk); d.update(F); d["line"] = tuple(int(c * k) for c, k in zip(sk, (.80, .72, .68))); REG[cid] = d
    TB.FACE[cid] = d; TB.face = face; FP.paint = paint
    if d.get("tash"): FP.EDGE[cid] = dict(w=d["mw"] * 1.12, h=15., dy=-1.5)
    return d


def _marks(q, F):
    """skin lines, freckles, stubble, blush: always kept, whatever the recording pen filters"""
    S = lambda *a, **k: Pen0.stroke(q, *a, **k); L = lambda *a, **k: Pen0.ell(q, *a, **k); c = F["line"] + (170,); e, ey = F["ex"], F["ey"]
    if F.get("blush"):
        b = mixc(F["skin"], (236, 92, 74), .62) + (90,)
        for s in (-1, 1): L(s * min(40, e + 17), (ey + F["my"]) / 2 - 2, 9, 7, b, 3)
    w = F.get("wrinkles", 0)
    if w:
        for y, k in ((103, 15), (99, 22)): S([(-k, y - 1.4), (-k * .3, y + .6), (k * .4, y - .4), (k, y - 1.5)], .9, c, .6)
        for s in (-1, 1):
            for dy in ((-4, 0, 4) if w > 1 else (-2, 2)): S([(s * (e + 13), ey + dy * .6), (s * (e + 18.5), ey + dy * 1.4)], .9, c, .5)
            S([(s * (e - 9), ey - 11.5), (s * e, ey - 15), (s * (e + 9), ey - 10.5)], 1.0, c, .6)
            if not F.get("tash"): S([(s * (F["mw"] + 7), F["my"] + 11), (s * (F["mw"] + 10), F["my"] + 3), (s * (F["mw"] + 9), F["my"] - 6)], 1.1, c, .5)
    if F.get("freckles"):
        r = random.Random(5)
        for s in (-1, 1):
            for _ in range(8): a = .75 + r.random() * .35; L(s * (e + 5 + r.uniform(-9, 11)), ey - 18 + r.uniform(-4.5, 4.5), a, a, F["line"] + (215,))
    if F.get("stubble"):
        r = random.Random(9); g = mixc(F["skin"], F.get("beard_col", "#2A2420"), .55) + (120,)
        for _ in range(620):
            x = r.uniform(-60, 60); y = r.uniform(2, 46)
            if y < 12 + (abs(x) / 60) ** 2 * 34 or (abs(x) < 24 and 9 < y - F["my"] < 14): L(x, y, .55, .55, g)


def _mouth(q, F, m, talk):
    my, mw = F["my"], F["mw"]; W = 2.2; LIP = hx(F["lips"]) + (255,) if F.get("lips") else None; sk = F["line"] + (180,)
    def openm(w, h, smile=6, teeth=True):
        n = 24; top = [(-w + 2 * w * i / n, my + smile * (2 * i / n - 1) ** 2) for i in range(n + 1)]; bot = [(w - 2 * w * i / n, my + smile * (1 - 2 * i / n) ** 2 - h * (1 - (1 - 2 * i / n) ** 2) ** .6) for i in range(n + 1)]
        if LIP: q.stroke([bot[0], *[(b[0] * 1.03, b[1] - 1.4) for b in bot[3:-3:3]], bot[-1]], 4.6, LIP)
        q.poly(top + bot, (74, 22, 20, 255))
        if h > 7: q.poly([b for b in bot if b[1] < my + smile * .1 - h * .62] or bot[:3], (198, 72, 62, 255))
        if teeth: q.poly(top[1:-1] + [(b[0] * .97, max(b[1], t[1] - min(4.6, h * .5))) for b, t in zip(bot[1:-1], top[1:-1][::-1])], (252, 248, 240, 255))
        q.stroke(top[::3], 1.9, BK); q.stroke(bot[::3], 1.6, BK)
        if smile > 0: q.stroke([(-w - 2.2, my + smile + 1.5), (-w, my + smile)], 1.9, BK); q.stroke([(w, my + smile), (w + 2.2, my + smile + 1.5)], 1.9, BK)
    down = m in ("frown", "sad", "worried", "angry")
    if F.get("tash"):
        if talk or m in ("grin", "grin_closed", "open", "shock"): openm(mw * .8, 9 if talk else 7.5, -2 if down else 3, m != "shock")
        elif down: q.stroke([(-mw * .6, my - 2.6), (0, my), (mw * .6, my - 2.6)], 2.8, BK, .2)
        else: q.stroke([(-mw * .8, my + 2.4), (0, my - 1.2), (mw * .8, my + 2.4)], 2.8, BK, .2)
        return
    if talk: openm(mw * .74, 7 if m in ("flat", "frown", "sad", "angry") else 11, -2 if down else 3)
    elif m == "angry": openm(mw * .72, 6, -2.5)                     # gritted teeth
    elif m in ("grin", "grin_closed"): openm(mw, 9.5, 7)
    elif m == "open": openm(mw * .85, 12, 5)
    elif m == "shock": q.ell(0, my, 5, 7, (74, 22, 20, 255)); q.ell(0, my - 3.6, 3.4, 2.6, (198, 72, 62, 255))
    elif m == "flat": q.stroke([(-mw * .55, my), (mw * .55, my)], W, BK)
    elif down: q.stroke([(-mw * .6, my - 3), (0, my + 1.4), (mw * .6, my - 3)], W, BK)
    elif m == "lips":
        c = LIP or F["line"] + (255,); q.stroke([(-12, my), (-4, my + 2.), (0, my + 1.3), (4, my + 2.), (12, my)], 3., c, .7); q.stroke([(-11, my), (0, my - 2.2), (11, my)], 3.4, c, .7); q.stroke([(-13, my + .3), (0, my - .2), (13, my + .3)], 1.5, BK, .4)
    elif m == "smirk" or F.get("smile") == "lop": q.stroke([(-11, my - 1.6), (-4, my - 3.6), (4, my - 1), (10.2, my + 4.8)], W, BK, .1); Pen0.stroke(q, [(-6, my - 7.4), (0, my - 7.8)], .9, sk, .5)
    else:
        if LIP: q.stroke([(-13, my + 1.6), (-4, my + 2.6), (0, my + 1.4), (4, my + 2.6), (13, my + 1.6)], 3.6, LIP, .7); q.stroke([(-12, my - .5), (0, my - 5), (12, my - .5)], 5.6, LIP, .7)
        q.stroke([(-mw, my + 3.6), (-mw * .5, my - .7), (0, my - 2.2), (mw * .5, my - .7), (mw, my + 3.6)], W, BK, .1)


def _brows(q, F, ex):
    k = F["brow"]; e, ry = F["ex"], F["ry"]
    if not k: return
    tilt = {"angry": -6, "worried": 4, "sad": 5, "frown": 1.5}.get(ex, 0); up = {"shock": 5, "open": 3, "grin": 2, "worried": 2, "sad": 1, "angry": -2.5}.get(ex, 0); c = hx(F["brow_col"]) + (255,); w = F["brow_w"]
    for s in (-1, 1):
        by = F["by"] + up; i, o = by + tilt, by - tilt * .7; one = 3 if ex == "smirk" and s > 0 else 0; i += one; o += one
        if k == "bar": q.stroke([(s * (e - 9), i), (s * e, (i + o) / 2 + .8), (s * (e + 10), o - .3)], 3.6 * w, c, .15)
        elif k == "arc": q.stroke([(s * (e - 9), i - .8), (s * (e + 1), (i + o) / 2 + 1.7), (s * (e + 10), o - .8)], 3.1 * w, c, .5)
        elif k == "thin": q.stroke([(s * (e - 8), i - .6), (s * (e + 1), (i + o) / 2 + 2.2), (s * (e + 10), o - 1.2)], 2.0 * w, c, .5)
        elif k == "thick": q.stroke([(s * (e - 10), i - 1), (s * (e - 1), (i + o) / 2 + 1.6), (s * (e + 11), o + .4)], 6.2 * w, c, .35)
        elif k == "bushy":
            for d, z, ww in ((0, 0, 4.6), (-3, 1.4, 3.6), (4, .6, 3.8)): q.stroke([(s * (e - 9 + d), i - .4 + z), (s * (e + d * .6), (i + o) / 2 + 2.2 + z * .6), (s * (e + 10 + d * .5), o - 1.8)], ww * w, c, .5)


def face(cid, ex, talk=False):
    if cid not in REG: return _face0(cid, ex, talk)
    F = REG[cid]; q = TB.Pen()
    if F.get("robot"): return _robot(F, ex, .8 if talk else None, 0., (0, 0))
    _marks(q, F); e, ey, rx, ry = F["ex"], F["ey"], F["rx"], F["ry"]; rr = ry * (1.12 if ex == "shock" else .86 if ex == "angry" else 1)
    for s in (-1, 1):
        x = s * e
        if ex == "grin_closed": q.stroke([(x - 7.5, ey - 1.6), (x - 4.6, ey + 1.2), (x, ey + 2.4), (x + 4.6, ey + 1.2), (x + 7.5, ey - 1.6)], 3.2, BK)
        elif ex == "squint": q.stroke([(x - 6.2, ey + .9), (x, ey + 1.7), (x + 6.2, ey + .9)], 4.6, BK)
        elif ex == "blink": q.stroke([(x - 6.6, ey - 2.4), (x, ey - 1.4), (x + 6.6, ey - 2.4)], 2.4, BK, .2)
        elif ex == "half": q.ell(x, ey - 2.5, rx * 1.02, 3.4, BK); q.stroke([(x - 7, ey + .6), (x, ey + 1.6), (x + 7, ey + .4)], 1.6, BK, .3)
        else: q.ell(x, ey, rx, rr, BK); q.ell(x + 1.9, ey + rr * .42, 2.0, 3.1, (255, 252, 246, 255))
        if F.get("lash") and ex not in ("blink", "grin_closed", "squint"):
            for k, (dx, dy) in enumerate(((8.5, 6.8), (10.2, 3.4))): q.stroke([(x + s * rx * .75, ey + rr * (.62 - .25 * k)), (x + s * dx, ey + dy + 1.4)], 1.5, BK, .2)
    _brows(q, F, ex); _mouth(q, F, ex, talk); return q.im


def paint(cid, ex, lid=0., gaze=(0, 0), mo=None, browup=0.):
    """same call as facepaint.paint; mo = (open, wide, smile) or None to keep the expression's own mouth"""
    if cid not in REG: return _paint0(cid, ex, lid, gaze, mo, browup, **({"mix": ((ex, 1.),)} if "mix" in _paint0.__code__.co_varnames else {}))      # the expression's own brows
    F = REG[cid]
    if F.get("robot"): return _robot(F, ex, mo and mo[0], lid, gaze)
    q = Pen0(); _marks(q, F); by = F["by"]; F["by"] = by + browup; _brows(q, F, ex); F["by"] = by; FP.eyes(q, cid, lid, gaze)
    if mo is None: _mouth(q, F, ex, False); return q.im
    if F.get("lips"):      # lip colour under the continuous mouth
        op, wd, sm = mo; ro, sp = max(0., -wd), max(0., wd); w = F["mw"] * .80 * (1 + .14 * sp - .54 * ro); h = 14.5 * op ** .9 * (1 + .45 * ro); y = F["my"] + 2; c = hx(F["lips"]) + (255,); k = 4.2 * sm * (.25 + .75 * sp) * (1 - ro)
        q.stroke([(-w, y + k), (0, y + 1.8), (w, y + k)], 3.6, c, .6); q.stroke([(-w, y + k), (-w * .6, y - h * .8 - .6), (0, y - h - 1.4), (w * .6, y - h * .8 - .6), (w, y + k)], 4.8, c, .5)
    FP.mouth(q, cid, *mo); return q.im


def _robot(F, ex, op, lid, gaze):
    """glowing eyes and mouth on the dark screen (opaque picture, used as emission)"""
    q = Pen0(); q.im = Image.new("RGBA", q.im.size, (13, 16, 22, 255)); C = hx(F.get("glow", "#45E0F5")) + (255,); G = C[:3] + (110,); e, y = 31, 64; cl = ex in ("blink",) or lid > .8
    def g(f):
        f(q, G, 3.2); f(q, C, 0)
    for s in (-1, 1):
        x = s * e + gaze[0] * 1.5; yy = y + gaze[1] * 1.5
        if ex in ("grin_closed", "squint", "grin", "open") and not cl: g(lambda q, c, b: q.stroke([(x - 11, yy - 5), (x, yy + 7), (x + 11, yy - 5)], 7, c, bl=b))
        elif cl: g(lambda q, c, b: q.stroke([(x - 11, yy), (x + 11, yy)], 4, c, bl=b))
        elif ex == "half" : g(lambda q, c, b: q.stroke([(x - 9, yy), (x + 9, yy)], 9, c, bl=b))
        else: k = {"shock": 1.25, "sad": .85, "worried": .9}.get(ex, 1); g(lambda q, c, b: q.ell(x, yy, 11 * k, 12.5 * k * (1 - .9 * lid), c, b))
        if ex == "angry": q.poly([(x - s * 16, yy + 2), (x + s * 14, yy + 20), (x - s * 16, yy + 20)], (13, 16, 22, 255))
        if ex in ("sad", "worried"): q.poly([(x + s * 16, yy + 2), (x - s * 14, yy + 18), (x + s * 16, yy + 18)], (13, 16, 22, 255))
    if op is not None and op > .05: g(lambda q, c, b: q.ell(0, 27, 13, 2 + 8 * op, c, b)); q.ell(0, 27, 9.5, max(.1, 8 * op - 2), (13, 16, 22, 255))
    elif ex in ("smile", "grin", "open", "smirk", "grin_closed", "lips"): g(lambda q, c, b: q.stroke([(-11, 31), (0, 26), (11, 31)], 3.2, c, bl=b))
    elif ex in ("sad", "frown", "worried", "angry"): g(lambda q, c, b: q.stroke([(-10, 25), (0, 29), (10, 25)], 3.2, c, bl=b))
    elif ex == "shock": g(lambda q, c, b: q.ell(0, 27, 5, 6, c, b))
    return q.im


# ---------------------------------------------------------------- acting faces: extra expression names for EVERY character, old and new
# base = the expression that supplies brows and skin; eye: None | "cut" (heavy lid) | "wide" (white eyeball, small pupil); mouth None = base's own
MOODS = {
    "focused": dict(base="flat", eye="cut", lid=.24, gaze=(0, -2.2), browup=-2.4, mouth="press"),
    "frantic": dict(base="worried", eye="big", gaze=(2.6, .4), browup=1.6, mouth="wavy", sweat=1),
    "manic": dict(base="shock", eye="wide", browup=-1.6, mouth="clench", sweat=1),
    "manic_closed": dict(base="shock", eye="wide", browup=-1.6, mouth="strain", sweat=1),      # for voice-over: lips shut
    "exhausted": dict(base="sad", eye="cut", lid=.50, gaze=(0, -1.2), browup=-1.2, mouth="droop", bags=1),
    "proud": dict(base="smile", eye="shine", gaze=(0, 1.6), browup=1.8, mouth="beam"),
    "deadpan": dict(base="flat", eye="cut", lid=.44, browup=-1.6, mouth="flat", bags=.6),
    "shouting": dict(base="angry", eye="big", mouth=(1.0, .55, -.35)),
    "huge_grin": dict(base="grin", eye="shine", browup=1.6, mouth="bigsmile"),
    "sipping": dict(base="flat", eye="cut", lid=.52, browup=.6, mouth=(.10, -1., 0)),
    "sipping_closed": dict(base="flat", eye="cut", lid=.52, browup=.6, mouth="press")}
_faceM, _paintP, _eyes0 = TB.face, FP.paint, FP.eyes
def _paintM(cid, ex, *a):
    """the painter below; the family also gets the brows of this expression (facepaint would draw the brows of "smile")"""
    own = cid in getattr(TB, "FAMILY", ()) and "mix" in _paintP.__code__.co_varnames; return _paintP(cid, ex, *a, **({"mix": ((ex, 1.),)} if own else {}))


def _eyesM(q, F, M, lid, gaze):
    k = M.get("eye"); e, ey, rx, ry = F["ex"], F["ey"], F["rx"], F["ry"]; gx, gy = gaze; W = (255, 252, 246, 255); own = any(F is TB.FACE[c] for c in getattr(TB, "FAMILY", ()))      # own = the family: glint and lashes as in texb.face
    for s in (-1, 1):
        x, y = s * e + (0 if k == "wide" else gx), ey + (0 if k == "wide" else gy); up = ey + ry * .7
        if k == "wide":
            a, b = rx * 1.62, ry * 1.20 * (1 - lid); q.ell(s * e, ey, a + 1.1, b + 1.1, BK); q.ell(s * e, ey, a, b, W); q.ell(s * e + gx, ey + gy, rx * .52, min(b, ry * .36), BK); q.ell(s * e + gx + 1.0, ey + gy + 1.3, .9, 1.2, W)
        elif k == "cut":      # heavy upper lid: the lower part of the eye under a straight lid line
            c = ey + ry * (1 - 2 * max(lid, M.get("lid", 0))); n = 40; P = [(x + rx * 1.06 * math.cos(t), y + ry * math.sin(t)) for t in [2 * math.pi * i / n for i in range(n)]]; P = [(px, min(py, c)) for px, py in P]; q.poly(P, BK); h = rx * 1.06 * max(0, 1 - ((c - y) / ry) ** 2) ** .5; q.stroke([(x - h - 1.6, c - .4), (x, c + .5), (x + h + 1.6, c - .4)], 2.0, BK, .2); up = c
            if M["base"] == "flat" and not M.get("bags"): q.ell(x + 1.8, c - 3.6, 1.6, 2.0, W)
        else:
            g = 1.10 if k == "big" else 1.03; r = ry * g * (1 - lid); q.ell(x, y, rx * g, r, BK); q.ell(x + 1.5, y + r * .46, 1.65 * g, 2.3 * g * (1 - lid), (250, 244, 236, 245), .16) if own else q.ell(x + 1.9, y + r * .42, 2.1, 3.2 * (1 - lid), W)
            if k == "shine": q.ell(x - 2.2, y - r * .42, 1.2, 1.5, W)
        if F.get("lash") and own:
            ax, ay = rx * (1.62 if k == "wide" else 1), ry * (1.20 if k == "wide" else 1); top = up - ey
            for (a_, b_), (dx, dy), w in (((.62, .72), (4.6, 5.2), 1.5), ((.86, .42), (4.4, 3.0), 1.2)):
                u, v = s * (e + ax * a_), ey + ay * b_ * (1 - lid if k != "cut" else 1)
                if k == "wide": dy *= .5
                if k == "cut": v = min(v, ey + top - .6 - (w < 1.4) * 1.6); dy *= .55
                q.stroke([(u, v), (u + s * dx * .55, v + dy * .30), (u + s * dx, v + dy)], w, BK, .35)
        elif F.get("lash"):
            for j, (dx, dy) in enumerate(((8.5, 6.8), (10.2, 3.4))): b = min(ey + dy, up + 1.5 - j * 1.5); q.stroke([(s * (e + rx * (1.3 if k == "wide" else .8)), b - 1.6), (s * (e + dx + (3 if k == "wide" else 0)), b + 1.2)], 1.5, BK, .2)


def _mouthM(q, cid, F, k):
    g = FP.EDGE.get(cid); y = F["my"] + (-1.5 if g else 1.); w = F["mw"]; W = 2.3; lip = F.get("lips") or {"MOM": (222, 118, 106), "GRANDMA": (178, 84, 66)}.get(cid)
    if k == "press": P = [(-w * .50, y - .4), (0, y + .5), (w * .50, y - .4)]
    elif k == "flat": P = [(-w * .66, y), (w * .66, y)]
    elif k == "droop": P = [(-w * .58, y - 2.4), (-w * .2, y - .2), (w * .2, y - .2), (w * .58, y - 2.4)]
    elif k == "strain": P = [(w * 1.0 * t, y + .4 + (1.8 * t * t if abs(t) < .8 else 1.15 - 9 * (abs(t) - .8)) + .7 * math.sin(t * 11)) for t in [-1 + i / 16 for i in range(33)]]
    elif k == "wavy": P = [(w * .84 * (i / 24 - 1), y + 1.7 * math.sin(i * math.pi / 8)) for i in range(0, 49, 2)]
    elif k == "beam": P = [(w * 1.12 * t, y - 3.2 + 6.8 * t * t) for t in (-1, -.75, -.5, -.25, 0, .25, .5, .75, 1)]
    elif k == "bigsmile":
        a = w * 1.22; T = [-1 + i / 16 for i in range(33)]; top = [(a * t, y + 1.6 + 3.8 * t * t) for t in T]; bot = [(px, py - 15.5 * max(0, 1 - (px / a) ** 2) ** .62) for px, py in top]; q.poly(top + bot[::-1], (34, 14, 13, 255)); lo = min(b[1] for b in bot)
        q.poly([b for b in bot if b[1] < lo + 5.2] + [(0, lo + 6.4)], (150, 56, 48, 255)); q.poly(top[1:-1] + [(b[0], max(b[1], t[1] - 5.2)) for t, b in zip(top[1:-1], bot[1:-1])][::-1], (250, 246, 238, 255))
        if lip: c = tuple(hx(lip) if isinstance(lip, str) else lip)[:3] + (255,); q.stroke([(px * 1.02, py - 1.3) for px, py in bot[1:-1:2]], 3., c)
        q.stroke(top[::2], 1.9, BK); q.stroke(bot[::2], 1.7, BK); [q.stroke([(d * a, y + 5.4), (d * (a + 2.6), y + 7.0)], 1.9, BK) for d in (-1, 1)]; return
    else:                  # clench: forced grin with the teeth pressed together
        a = w * 1.08; h = 4.6; top = [(a * t, y + 3.6 + 2.2 * t * t) for t in [-1 + i / 12 for i in range(25)]]; bot = [(px, py - 2 * h * (1 - (px / a) ** 6)) for px, py in top]; q.poly(top + bot[::-1], (250, 246, 238, 255))
        for i in range(3, 24, 3): q.stroke([top[i], bot[i]], .8, (150, 134, 124, 255))
        q.stroke([(px * .97, (py + b[1]) / 2) for (px, py), b in zip(top, bot)], .9, (120, 104, 96, 255)); q.stroke(top, 1.9, BK); q.stroke(bot, 1.7, BK); return
    if lip: c = tuple(hx(lip) if isinstance(lip, str) else lip)[:3] + (255,); q.stroke([(px * .92, py - .8) for px, py in P], 5.0, c, .7)
    q.stroke(P, W, BK, .1)


def _paintX(cid, ex, lid=0., gaze=(0, 0), mo=None, browup=0.):
    M = MOODS.get(ex)
    if not M: return _paintM(cid, ex, lid, gaze, mo, browup)
    F = REG.get(cid) or TB.FACE[cid]; g0 = M.get("gaze", (0, 0)); gz = (g0[0] + gaze[0], g0[1] + gaze[1]); m = mo or M["mouth"]; base = M["base"]
    if F.get("robot"): return _paintM(cid, {"shouting": "angry", "manic": "shock", "proud": "grin", "huge_grin": "grin"}.get(ex, base), lid, gz, mo, browup)
    if lid < .8: FP.eyes = lambda q, c, l, g, *_: _eyesM(q, F, M, l, g)
    try: im = _paintM(cid, base, lid, gz, m if isinstance(m, tuple) else (0., 0., 0.), browup + M.get("browup", 0)) if isinstance(m, tuple) else _nomouth(cid, base, lid, gz, browup + M.get("browup", 0))
    finally: FP.eyes = _eyes0
    q = Pen0(); q.im = im
    if not isinstance(m, tuple): _mouthM(q, cid, F, m)
    e, ey, ry = F["ex"], F["ey"], F["ry"]
    if M.get("bags"):
        c = tuple(int(v * .62) for v in (F["skin"] if "skin" in F else (214, 150, 118))) + (int(150 * M["bags"]),)
        for s in (-1, 1): q.stroke([(s * e - 6.6, ey - ry - 1.6), (s * e, ey - ry - 4.2), (s * e + 6.6, ey - ry - 1.6)], 1.7, c, .4)
    if M.get("sweat"):
        for x, y, r in ((e + 17.5, ey + 9, 2.7), (-e - 18.5, ey + 1, 2.1)):
            D = [(x + r * math.sin(t) * (math.sin(t / 2) ** 1.2), y + r * 1.75 * math.cos(t)) for t in [2 * math.pi * i / 30 for i in range(30)]]; q.poly(D, (150, 205, 232, 235)); q.ell(x - r * .25, y - r * .7, r * .22, r * .4, (255, 255, 255, 235))
    return q.im


def _nomouth(cid, base, lid, gz, up):
    keep = FP.mouth; FP.mouth = lambda *a, **k: None
    if cid in REG: F = REG[cid]; lp = F.get("lips"); F["lips"] = None
    try: return _paintM(cid, base, lid, gz, (0., 0., 0.), up)
    finally:
        FP.mouth = keep
        if cid in REG: F["lips"] = lp


def _faceX(cid, ex, talk=False): return _paintX(cid, ex, 0., (0, 0), (.5, .35, .3) if talk else None) if ex in MOODS else _faceM(cid, ex, talk)
TB.face = face = _faceX; FP.paint = paint = _paintX

import hashlib
VER = hashlib.md5(open(__file__, "rb").read()).hexdigest()[:6]      # new pictures whenever this file changes
