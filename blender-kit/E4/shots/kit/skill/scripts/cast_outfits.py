"""cast_outfits.py - torso pictures for new clothes, in the drawing style of the cast's sheets (dark outlines, stitches, soft folds).
front(kind, colours) -> file name in assets/texb (made once, then reused). Five kinds recolour the approved sheets, the others are drawn."""
import hashlib, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import texb as TB
OUT = TB.OUT; N = 1024
SHEET = {"jacket": "TEEN", "blazer": "GRANDPA", "apron": "MOM", "sweater": "GIRL", "cardigan": "GRANDMA"}
DRAWN = ("tshirt", "hoodie", "shirt", "polo", "suit", "labcoat", "chef", "overalls", "dress", "vest", "coat", "scrubs", "turtleneck", "jersey")
KINDS = tuple(SHEET) + DRAWN
def hx(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(int(v) for v in c[:3])
def hexs(c): return "#%02X%02X%02X" % tuple(int(max(0, min(255, round(v)))) for v in c)
def mul(c, k): return tuple(max(0, min(255, int(v * k))) for v in hx(c))
def mix(a, b, t): return tuple(int(round(x + (y - x) * t)) for x, y in zip(hx(a), hx(b)))
def lum(c): r, g, b = hx(c); return (.3 * r + .59 * g + .11 * b) / 255
def line_of(c): return mix(mul(c, .42), (36, 28, 26), .25) if lum(c) > .16 else mix(c, (150, 150, 158), .30)     # outlines get lighter on near-black cloth
def edge_soft(a, sig): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sig))).astype(np.float32) / 255


def tint(im, mask, col, ref=None):
    """recolour masked pixels, keeping their shading: target colour x (luminance / median luminance)"""
    a = im; L = a @ np.array([.3, .59, .11]); m = mask > .5; r = ref or float(np.median(L[m])) if m.any() else 128.; k = (L / r)[..., None]; c = np.array(hx(col), np.float32); dk = c * np.minimum(k, 1) ** 1.05; lt = c + (255 - c) * np.clip(k - 1, 0, 1) * .55; new = np.where(k <= 1, dk, lt)
    if lum(col) < .2: new = new + np.clip(1 - k, 0, 1) * 34      # keep outlines visible on dark cloth
    w = mask[..., None]; return a * (1 - w) + new * w


def recolour(kind, main, under, accent, skin, tie):
    a = np.asarray(Image.open(os.path.join(OUT, f"torso_{SHEET[kind]}.png")).convert("RGB")).astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]; y = np.linspace(0, 1, a.shape[0])[:, None] * np.ones((1, a.shape[1])); x = np.linspace(0, 1, a.shape[1])[None] * np.ones((a.shape[0], 1)); sat = (a.max(-1) - a.min(-1)) / np.maximum(a.max(-1), 1); s = lambda v, lo, hi: np.clip((v - lo) / (hi - lo), 0, 1)
    if kind == "jacket":
        mm = s(b - r, 8, 34); sk = (y < .12) & (np.abs(x - .5) < .16) & (r - b > 34); band = (y > .855) & (y < .955) & (r - b > 22) & (mm < .5); und = (np.abs(x - .47) < .19) & (mm < .5) & ~sk
        out = tint(a, mm, main); out = tint(out, edge_soft(und.astype(np.float32), 1.2), under); out = tint(out, edge_soft(band.astype(np.float32), 1), accent)
    elif kind == "blazer":
        q = (sat < .20) & (r > 118); sh = Image.fromarray((q * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)); sh = np.asarray(sh) / 255.; cx = np.abs(x - .505); shirt = sh * (cx < .20) * (y < .80); red = s(r - g, 45, 70) * (y < .22) * (cx < .2); belt = (y > .775) & (cx < .13); sk = (y < .03) & (cx < .15) & (sat > .3) & (red < .5); cloth = 1 - np.clip(shirt + red + belt + sk, 0, 1)
        out = tint(a, edge_soft(cloth.astype(np.float32), 1.0), main); out = tint(out, edge_soft(shirt.astype(np.float32), 1), under) if under else out; out = tint(out, red, tie or "#8E1C22")
    elif kind == "apron":
        mm = s(r - g, 42, 78) * s(sat, .42, .56); sk = (y < .24) & (np.abs(x - .5) < .22) & (sat > .22) & (mm < .4) & (r - b > 40); out = tint(a, mm, accent); out = tint(out, edge_soft(((mm < .35) & ~sk).astype(np.float32), 1.2), main)
    elif kind == "sweater":
        rb = b / np.maximum(r, 1); sk = (y < .20) & (((x - .505) / .27) ** 2 + (y / .165) ** 2 < 1) & (rb > .40); out = tint(a, 1 - edge_soft(sk.astype(np.float32), 1.5), main)
    else:
        mm = s(g - r, -2, 14); mm = np.asarray(Image.fromarray((mm * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(7))) / 255.; sk = (y < .05) & (np.abs(x - .5) < .2) & (r - g > 36); col = (y < .42) & (np.abs(x - .485) < .30 * (1 - y / .46)) & (mm < .5) & ~sk; out = tint(a, edge_soft((~col & ~sk).astype(np.float32), 1.), main); out = tint(out, edge_soft(col.astype(np.float32), 1.), under)
    out = tint(out, edge_soft(sk.astype(np.float32), 1.5), skin); return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


class Art:
    """drawing board: u 0..1 left to right, v 0..1 top to bottom"""
    def __init__(s, base): s.k = 2 * N; s.base = hx(base); s.im = Image.new("RGB", (s.k, s.k), s.base); s.d = ImageDraw.Draw(s.im)
    def P(s, pts): return [(u * s.k, v * s.k) for u, v in pts]
    def poly(s, pts, c, line=None, w=.0065):
        s.d.polygon(s.P(pts), fill=hx(c))
        if line: s.line(list(pts) + [pts[0]], line, w)
    def line(s, pts, c, w=.0065):
        Q = s.P(pts); r = w * s.k / 2; s.d.line(Q, fill=hx(c), width=max(1, int(2 * r)), joint="curve")
        for x, y in Q: s.d.ellipse((x - r, y - r, x + r, y + r), fill=hx(c))
    def curve(s, pts, c, w=.0065): s.line(cr(pts), c, w)
    def stitch(s, pts, c, w=.0045, dash=.017):
        Q = np.array(cr(pts, 200) if len(pts) > 2 else [(pts[0][0] + (pts[1][0] - pts[0][0]) * i / 200, pts[0][1] + (pts[1][1] - pts[0][1]) * i / 200) for i in range(201)]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); t = 0
        while t < L[-1]: a, b = [(np.interp(q, L, Q[:, 0]), np.interp(q, L, Q[:, 1])) for q in (t, min(L[-1], t + dash * .6))]; s.line([a, b], c, w); t += dash
    def button(s, u, v, r=.017, c="#E8E4DA"): k = s.k; l = line_of(c); s.d.ellipse(((u - r) * k, (v - r) * k, (u + r) * k, (v + r) * k), fill=hx(c), outline=l, width=int(.0045 * k)); [s.d.ellipse(((u + d - .003) * k, (v - .003) * k, (u + d + .003) * k, (v + .003) * k), fill=l) for d in (-.005, .005)]
    def ell(s, u, v, a, b, c, line=None, w=.0065): k = s.k; s.d.ellipse(((u - a) * k, (v - b) * k, (u + a) * k, (v + b) * k), fill=hx(c), outline=line and hx(line), width=int(w * k))
    def soft(s, pts, amt, blur=.02):
        """soft fold: negative amt = shadow, positive = light"""
        m = Image.new("L", (N // 2, N // 2), 0); ImageDraw.Draw(m).polygon([(u * N / 2, v * N / 2) for u, v in pts], fill=255); m = m.filter(ImageFilter.GaussianBlur(blur * N / 2)).resize(s.im.size, Image.BILINEAR).point(lambda x: int(x * abs(amt))); s.im.paste(Image.new("RGB", s.im.size, (0, 0, 0) if amt < 0 else (255, 255, 255)), (0, 0), m); s.d = ImageDraw.Draw(s.im)
    def folds(s, seed=1, amt=1.0):
        r = random.Random(seed)
        for x in (.12, .88):
            for v in (.42, .62, .78): w = r.uniform(.10, .18) * (1 if x < .5 else -1); y = v + r.uniform(-.04, .04); s.soft([(x - w * .4, y - .012), (x + w, y + .045), (x + w * .9, y + .058), (x - w * .4, y + .018)], -.15 * amt, .013); s.soft([(x - w * .4, y - .030), (x + w, y + .025), (x + w * .9, y + .036), (x - w * .4, y - .012)], .13 * amt, .013)
        s.soft([(0, 0), (1, 0), (1, .05), (0, .05)], -.22 * amt, .04); s.soft([(.28, .0), (.72, 0), (.66, .10), (.34, .10)], -.14 * amt, .03)
    def done(s, weave=3.0, seed=3):
        a = np.asarray(s.im.resize((N, N), Image.LANCZOS)).astype(np.float32); g = np.random.default_rng(seed).normal(0, 1, (N, N)).astype(np.float32); f = np.asarray(Image.fromarray((np.clip(g * 40 + 128, 0, 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))).astype(np.float32) - 128; a = a * (1 + weave * f[..., None] / 1300); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def cr(P, n=80):
    P = [np.array(p, float) for p in P]; m = len(P) - 1; out = []
    for i in range(n + 1):
        f = min(i / n * m, m - 1e-6); k = int(f); u = f - k; a, b, c, d = P[max(0, k - 1)], P[k], P[k + 1], P[min(m, k + 2)]; out.append(tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
    return out
def neck(rx, d): return [(.5 + rx * math.cos(t), d * math.sin(t)) for t in [math.pi * i / 40 for i in range(41)]]


def collar(A, c, l, open_=.10, w=.17, drop=.135, gap=.012):
    """two shirt collar flaps meeting under the chin"""
    for s in (-1, 1): A.poly([(.5 + s * gap, open_), (.5 + s * (gap + .20), -.01), (.5 + s * (gap + .27), -.01), (.5 + s * (gap + w), drop + .015), (.5 + s * (gap + .07), drop + .03)], c, l); A.stitch([(.5 + s * (gap + .075), drop + .012), (.5 + s * (gap + w - .008), drop - .0)], mix(c, l, .45), .0035)
def pocket(A, u, v, w, h, c, l, flap=False):
    A.poly([(u, v), (u + w, v), (u + w, v + h * .82), (u + w / 2, v + h), (u, v + h * .82)], c, l, .0055); A.stitch([(u + .01, v + .022), (u + w - .01, v + .022)], mix(c, l, .5), .0035)
def tie_(A, c, v0=.055, v1=.80, w=.062):
    l = line_of(c); A.poly([(.5 - .030, v0 + .075), (.5 + .030, v0 + .075), (.5 + w, v1 - .07), (.5, v1), (.5 - w, v1 - .07)], c, l); A.poly([(.5 - .050, v0), (.5 + .050, v0), (.5 + .032, v0 + .08), (.5 - .032, v0 + .08)], mix(c, (255, 255, 255), .08), l)
    for k in range(5):
        y = v0 + .16 + k * .115
        if y > v1 - .09: break
        q = .03 + (w - .03) * (y - v0) / (v1 - v0); A.line([(.5 - q * .92, y + .045), (.5 + q * .92, y - .012)], mix(c, (255, 255, 255), .35), .010)
def lapels(A, c, l, v=.62, notch=.21, out=.34):
    for s in (-1, 1): A.poly([(.5 + s * .015, v), (.5 + s * .125, -.01), (.5 + s * .30, -.01), (.5 + s * (out - .03), notch - .06), (.5 + s * (out - .11), notch - .035), (.5 + s * out, notch + .02), (.5 + s * .20, v * .72)], mix(c, (255, 255, 255), .05), l, .0075)
def shield(A, u, v, r, c, l): A.poly([(u - r, v - r), (u + r, v - r), (u + r, v + r * .2), (u, v + r * 1.25), (u - r, v + r * .2)], c, l, .004)


def draw(kind, main, under, accent, skin, tie, text, pattern):
    l = line_of(main); W = "#F0EDE6"; A = Art(main); ul = line_of(under); al = line_of(accent)
    def pat(v0=0, v1=1):
        if pattern == "stripes":
            for k in range(7): y = .19 + k * .125; A.d.rectangle((0, y * A.k, A.k, (y + .058) * A.k), fill=hx(accent))
        elif pattern == "band": A.d.rectangle((0, .42 * A.k, A.k, .60 * A.k), fill=hx(accent)); A.line([(0, .42), (1, .42)], al, .004); A.line([(0, .60), (1, .60)], al, .004)
        elif pattern == "check":
            for k in range(7): x = (k + .5) / 7; m = Image.new("L", A.im.size, 0); d = ImageDraw.Draw(m); d.rectangle(((x - .032) * A.k, 0, (x + .032) * A.k, A.k), fill=95); d.rectangle((0, (x - .032) * A.k, A.k, (x + .032) * A.k), fill=95); A.im.paste(Image.new("RGB", A.im.size, hx(accent)), (0, 0), m); A.d = ImageDraw.Draw(A.im)
        elif pattern == "dots":
            for j in range(9):
                for i in range(9): A.ell((i + .5 * (j % 2)) / 8, .04 + j / 8.6, .016, .016, accent)
        elif pattern == "flowers":
            for j in range(7):
                for i in range(6):
                    u, v = (i + .5 * (j % 2) + .2) / 5.6, .06 + j / 6.8
                    for t in range(5): A.ell(u + .017 * math.cos(t * 1.257), v + .017 * math.sin(t * 1.257), .0125, .0125, accent)
                    A.ell(u, v, .008, .008, "#F2C94C")
    def word(v, size, c):
        if not text: return
        f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", int(size * A.k)); w = A.d.textlength(text, font=f)
        if w > .74 * A.k: f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", int(size * A.k * .74 * A.k / w))
        A.d.text((A.k / 2, v * A.k), text, font=f, fill=hx(c), anchor="mm", stroke_width=int(.004 * A.k), stroke_fill=line_of(c))
    def crew(rx=.225, d=.135, c=None, rib=.045):
        c = c or main; A.poly([(.5 - rx - rib, -.01)] + neck(rx + rib, d + rib)[::-1] + [(.5 + rx + rib, -.01)], mul(c, .93), line_of(c)); A.poly([(.5 - rx, -.01)] + neck(rx, d)[::-1] + [(.5 + rx, -.01)], skin, line_of(c))
        for i in range(1, 14): t = math.pi * i / 14; A.line([(.5 + rx * math.cos(t), d * math.sin(t)), (.5 + (rx + rib) * math.cos(t), (d + rib) * math.sin(t))], mix(c, line_of(c), .45), .0035)
    def vneck(w, d, c, inner=skin): A.poly([(.5 - w, -.01), (.5, d), (.5 + w, -.01)], inner, l); [A.poly([(.5 + s * w, -.01), (.5, d), (.5, d + .06), (.5 + s * (w + .05), -.01)], c, l) for s in (-1, 1)]
    if kind == "pattern": pat(); return A.done()
    if kind in ("tshirt", "jersey"):
        pat(); A.folds(2); crew(c=accent if kind == "jersey" or pattern == "stripes" else None); A.stitch([(0, .945), (1, .945)], mix(main, l, .5)); word(.46, .17 if kind == "tshirt" else .30, under if text else accent)
        if kind == "jersey": [A.poly([(.5 + s * .5, -.01), (.5 + s * .42, -.01), (.5 + s * .44, 1), (.5 + s * .5, 1)], accent, al, .005) for s in (-1, 1)]
    elif kind == "hoodie":
        pat(); A.folds(4); dk = mul(main, .62); crew(.17, .10, under, .03); [A.poly(cr([(.5 + s * .02, .235), (.5 + s * .18, .12), (.5 + s * .245, -.02)], 24) + cr([(.5 + s * .36, -.02), (.5 + s * .30, .16), (.5 + s * .02, .32)], 24), mix(main, (255, 255, 255), .07), l) for s in (-1, 1)]
        for s in (-1, 1): A.curve([(.5 + s * .075, .235), (.5 + s * .085, .34), (.5 + s * .070, .46)], l, .017); A.curve([(.5 + s * .075, .235), (.5 + s * .085, .34), (.5 + s * .070, .46)], W, .010); A.ell(.5 + s * .075, .235, .013, .013, "#B9BCC0", l, .004); A.line([(.5 + s * .070, .455), (.5 + s * .068, .485)], "#B9BCC0", .015)
        A.poly([(.26, .60), (.74, .60), (.84, .74), (.84, .865), (.16, .865), (.16, .74)], mix(main, (255, 255, 255), .03), l); [A.stitch([(.5 + s * .245, .615), (.5 + s * .325, .735), (.5 + s * .325, .85)], mix(main, l, .55)) for s in (-1, 1)]; word(.53, .10, accent)
        A.line([(0, .885), (1, .885)], l); [A.line([(k / 30, .892), (k / 30, 1)], mix(main, l, .5), .005) for k in range(31)]
    elif kind in ("shirt", "polo"):
        pat(); A.folds(5); A.poly([(.5 - .16, -.01), (.5, .13), (.5 + .16, -.01)], skin, l); e = 1.0 if kind == "shirt" else .40; A.poly([(.468, .10), (.532, .10), (.532, e), (.468, e)], mix(main, (255, 255, 255), .06), l, .0045); [A.button(.5, v) for v in ((.20, .345, .49, .635, .78, .92) if kind == "shirt" else (.20, .31))]
        pocket(A, .64, .30, .19, .21, mix(main, (255, 255, 255), .03), l) if kind == "shirt" else (shield(A, .74, .30, .035, accent, al), [A.line([(0, y), (1, y)], accent, .02) for y in ((.53, .58) if not pattern else ())])
        if tie: tie_(A, tie)
        collar(A, mix(main, (255, 255, 255), .08) if kind == "shirt" else accent, l)
        if text: A.poly([(.13, .335), (.36, .335), (.36, .425), (.13, .425)], W, "#5A5550", .0045); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", int(.05 * A.k)); A.d.text((.245 * A.k, .38 * A.k), text[:8], font=f, fill=(50, 50, 60), anchor="mm")
    elif kind in ("suit", "vest"):
        if pattern == "check": pat()
        A.folds(6, .8); bot = .60; A.poly([(.5 - .20, -.01), (.5 + .20, -.01), (.5 + .015, bot), (.5 - .015, bot)], under, l); [A.button(.5, v, .011, mix(under, (120, 120, 120), .15)) for v in (.25, .37, .49)]
        A.poly([(.5 - .13, -.01), (.5, .08), (.5 + .13, -.01)], skin, ul, .004)
        if tie: tie_(A, tie, v1=.60, w=.052)
        collar(A, mix(under, (255, 255, 255), .2), ul, .075, .15, .12)
        if kind == "suit":
            lapels(A, main, l, bot + .02); A.line([(.5, bot + .02), (.515, .80), (.56, 1)], l); [A.button(.53, v, .018, mix(main, l, .7)) for v in (.70, .84)]; [A.poly([(.5 + s * .22, .76), (.5 + s * .42, .755), (.5 + s * .42, .815), (.5 + s * .225, .82)], mix(main, (255, 255, 255), .05), l) for s in (-1, 1)]; A.poly([(.70, .335), (.85, .315), (.852, .35), (.702, .37)], main, l, .005); A.poly([(.725, .335), (.745, .285), (.768, .315), (.79, .275), (.815, .322)], W, "#A9A59E", .004)
        else:
            [A.poly([(.5 + s * .015, bot), (.5 + s * .20, -.01), (.5 + s * .255, -.01), (.5 + s * .015, bot + .055)], mix(main, (255, 255, 255), .08), l) for s in (-1, 1)]; A.line([(.5, bot + .05), (.5, .96)], l); [A.button(.5, v, .017, mix(main, l, .7)) for v in (.68, .79, .90)]; [A.poly([(.5 + s * .18, .74), (.5 + s * .38, .725), (.5 + s * .38, .765), (.5 + s * .18, .78)], main, l, .005) for s in (-1, 1)]
    elif kind == "labcoat":
        A.folds(7, .55); A.poly([(.30, -.01), (.70, -.01), (.60, .62), (.565, 1), (.435, 1), (.40, .62)], under, l); [A.line([(.5, .12), (.5, 1)], ul, .004)]; [A.button(.5, v, .012) for v in (.22, .35, .48, .61, .74, .87)]; A.poly([(.38, -.01), (.5, .10), (.62, -.01)], skin, ul, .004); tie and tie_(A, tie, v1=.74); collar(A, mix(under, (255, 255, 255), .15), ul, .09, .13, .115)
        for s in (-1, 1): A.poly([(.5 + s * .10, .64), (.5 + s * .155, -.01), (.5 + s * .33, -.01), (.5 + s * .31, .16), (.5 + s * .24, .19), (.5 + s * .32, .245), (.5 + s * .165, .52)], mix(main, (255, 255, 255), .3), l); pocket(A, .5 + s * .30 - .10, .70, .20, .21, mix(main, (255, 255, 255), .2), l)
        pocket(A, .70, .34, .17, .19, mix(main, (255, 255, 255), .2), l); [A.line([(u, .30), (u, .40)], c, .013) for u, c in ((.755, "#2F5FB0"), (.79, "#B5342B"))]
    elif kind == "chef":
        A.folds(8, .45); g = mix(main, (90, 86, 84), .55); A.poly([(.38, -.01), (.5, .13), (.62, -.01)], skin, g); A.poly([(.27, .20), (.62, .13), (.66, .0), (.73, .04), (.73, .66), (.27, .66)], mix(main, (255, 255, 255), .25), g); [A.poly([(.5 + s * .02, .11), (.5 + s * .13, -.01), (.5 + s * .21, -.01), (.5 + s * .17, .13), (.5 + s * .05, .155)], mix(main, (255, 255, 255), .3), g) for s in (-1, 1)]
        [A.button(u, v, .022, "#CFCBC6") for u in (.335, .665) for v in (.27, .43, .59)]; [A.line([(x, .02), (x, .66)], g, .005) for x in (.13, .87)]; A.poly([(.06, .68), (.94, .68), (.94, 1.01), (.06, 1.01)], mix(main, accent, .10) if accent else main, g); A.stitch([(.08, .705), (.92, .705)], g)
    elif kind == "overalls":
        A.im.paste(hx(under), (0, 0, A.k, A.k)); l2 = ul; keep = main; main_ = under
        if pattern: A.base = hx(under); pat()
        A.folds(9, .7); A.poly([(.5 - .25, -.01)] + neck(.25, .15)[::-1] + [(.75, -.01)], mul(under, .92), ul); A.poly([(.5 - .21, -.01)] + neck(.21, .11)[::-1] + [(.71, -.01)], skin, ul)
        for s in (-1, 1): A.poly([(.5 + s * .25, -.01), (.5 + s * .37, -.01), (.5 + s * .33, .36), (.5 + s * .22, .36)], keep, l); A.stitch([(.5 + s * .27, .0), (.5 + s * .24, .33)], accent)
        A.poly([(.20, .33), (.80, .33), (.82, .62), (1.01, .72), (1.01, 1.01), (-.01, 1.01), (-.01, .72), (.18, .62)], keep, l); A.stitch([(.22, .355), (.78, .355)], accent); A.stitch([(.02, .745), (.98, .745)], accent); pocket(A, .37, .44, .26, .22, mix(keep, (255, 255, 255), .06), l); [A.button(.5 + s * .275, .385, .026, "#D9B24A") for s in (-1, 1)]
    elif kind == "dress":
        pat(); A.folds(10); A.poly([(.5 - .2, -.01)] + neck(.2, .10)[::-1] + [(.7, -.01)], skin, l)
        for s in (-1, 1): A.poly(cr([(.5 + s * .012, .115), (.5 + s * .13, .20), (.5 + s * .27, .14), (.5 + s * .30, -.01)], 30) + cr([(.5 + s * .2, -.01), (.5 + s * .15, .075), (.5 + s * .012, .108)], 30), under, ul)
        A.poly([(-.01, .80), (1.01, .80), (1.01, .90), (-.01, .90)], accent, al); [A.button(.5, v, .013, under) for v in (.27, .41, .55, .69)]
    elif kind == "coat":
        A.folds(11, .9); A.poly([(.36, -.01), (.64, -.01), (.5, .34)], under, l); A.poly([(.42, -.01), (.5, .10), (.58, -.01)], skin, ul, .004); tie and tie_(A, tie, v1=.5, w=.04); collar(A, mix(under, (255, 255, 255), .12), ul, .09, .12, .11); lapels(A, main, l, .36, .15, .33); A.line([(.5, .36), (.5, 1)], l); [A.button(u, v, .023, mix(main, l, .6)) for u in ((.41, .59) if pattern == "double" else (.53,)) for v in (.44, .60, .90)]
        A.poly([(-.01, .70), (1.01, .70), (1.01, .79), (-.01, .79)], mix(main, (255, 255, 255), .05), l); A.poly([(.43, .685), (.57, .685), (.57, .805), (.43, .805)], main, "#B79245", .014); [A.poly([(.5 + s * .20, .84), (.5 + s * .24, .83), (.5 + s * .34, .97), (.5 + s * .30, .985)], main, l, .005) for s in (-1, 1)]
    elif kind == "scrubs":
        pat(); A.folds(12); vneck(.17, .22, mix(main, (255, 255, 255), .08)); pocket(A, .62, .36, .22, .23, mix(main, (255, 255, 255), .05), l); A.stitch([(0, .95), (1, .95)], mix(main, l, .5))
        if text: A.poly([(.14, .37), (.38, .37), (.38, .47), (.14, .47)], W, "#5A5550", .0045); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", int(.05 * A.k)); A.d.text((.26 * A.k, .42 * A.k), text[:8], font=f, fill=(50, 50, 60), anchor="mm")
    return A.done()


def front(kind, main="#3265C8", under="#EDE9E1", accent="#B07C2E", skin="#E0AA82", tie=None, text=None, pattern=None):
    if kind == "turtleneck": kind = "sweater"
    key = hashlib.md5(repr((kind, hx(main), hx(under), hx(accent), hx(skin), tie and hx(tie), text, pattern, "v4")).encode()).hexdigest()[:10]; fn = f"torso_kit_{kind}_{key}.png"; p = os.path.join(OUT, fn)
    if not os.path.exists(p): (recolour(kind, main, under, accent, skin, tie) if kind in SHEET else draw(kind, main, under, accent, skin, tie, text, pattern)).save(p)
    return fn


def pattern_cloth(main, accent, pattern):
    """plain field of a pattern for sleeves; one tile = the width of a torso"""
    p = f"pat_kit_{pattern}_{hexs(hx(main))[1:]}_{hexs(hx(accent))[1:]}.png"; q = os.path.join(OUT, p)
    if not os.path.exists(q): draw("pattern", main, main, accent, main, None, None, pattern).save(q)
    return p


def cloth(kind, main):
    """tiling cloth picture for sleeves: knit, rib or tweed in any colour"""
    c = hx(main); fn = f"{kind}_kit_{hexs(c)[1:]}.png"; p = os.path.join(OUT, fn)
    if not os.path.exists(p):
        src = {"knit": "knit_yellow.png", "rib": "rib_yellow.png", "tweed": "tweed.png"}[kind]; a = np.asarray(Image.open(os.path.join(OUT, src)).convert("RGB")).astype(np.float32); Image.fromarray(np.clip(tint(a, np.ones(a.shape[:2], np.float32), main), 0, 255).astype(np.uint8)).save(p)
    return fn
def cable(main):
    """sleeve knit with the same columns of V stitches as the knitted fronts; tile = 4 columns x 8 rows"""
    c = hx(main); fn = f"cable_kit_{hexs(c)[1:]}.png"; p = os.path.join(OUT, fn)
    if not os.path.exists(p):
        W_, H_ = 512, 470; y, x = np.mgrid[0:H_, 0:W_].astype(np.float32); u = (x / 128) % 1; d = np.abs(u - .5) * 2; ph = (y / (H_ / 8) + d * .95) % 1; st = np.sin(np.pi * ph) ** .7; col = 1 - .34 * np.exp(-((1 - d) / .10) ** 2) - .16 * np.exp(-(d / .07) ** 2); v = (.74 + .34 * st) * col; r_ = np.random.default_rng(1).normal(0, .012, (H_, W_)); a = np.clip(np.array(c, np.float32)[None, None] * (v + r_)[:, :, None] * 1.04, 0, 255); Image.fromarray(a.astype(np.uint8)).save(p)
    return fn
if __name__ == "__main__":
    import sys
    C = [("tshirt", dict(main="#D9483B", under="#FFFFFF", text="ROCKET")), ("tshirt", dict(main="#F0EDE6", accent="#2F6FB5", pattern="stripes")), ("hoodie", dict(main="#6B4FA0", under="#E8E4DA")), ("shirt", dict(main="#A9C6E6", tie="#8E2430")), ("polo", dict(main="#2E7D5B", accent="#F0EDE6")), ("suit", dict(main="#2B3550", under="#F0EDE6", tie="#B5342B")), ("labcoat", dict(main="#EDEBE6", under="#8FB6D9")), ("chef", dict(main="#EDEAE6", accent="#EDEAE6")), ("overalls", dict(main="#3E5F96", under="#E2B23C", accent="#E9C57A")), ("dress", dict(main="#C9466B", accent="#F6D9E0", pattern="dots", under="#F6F1EA")), ("vest", dict(main="#5B3A2E", under="#EFE9DC", tie="#2E6B4F")), ("coat", dict(main="#A8814F", under="#D9D2BE")), ("scrubs", dict(main="#3FA7A0", text="AMY")), ("jersey", dict(main="#1F4FA8", accent="#F2C230", under="#FFFFFF", text="23")),
         ("jacket", dict(main="#2F7A4B", under="#F2E6C8", accent="#D8D2C4")), ("jacket", dict(main="#2A2A30", under="#C8402F", accent="#9A9AA2")), ("blazer", dict(main="#4A5A78", under="#F0EDE6", tie="#D2A23A")), ("apron", dict(main="#E9E4DA", accent="#2F6B57")), ("sweater", dict(main="#B5413A")), ("sweater", dict(main="#33435F")), ("cardigan", dict(main="#8A5AA0", under="#F0E9DA")), ("shirt", dict(main="#B5382F", accent="#2A2526", pattern="check"))]
    s = Image.new("RGB", (8 * 300, 3 * 300))
    for i, (k, o) in enumerate(C): s.paste(Image.open(os.path.join(OUT, front(k, **o))).resize((294, 294), Image.LANCZOS), (i % 8 * 300, i // 8 * 300))
    s.save(sys.argv[1])
