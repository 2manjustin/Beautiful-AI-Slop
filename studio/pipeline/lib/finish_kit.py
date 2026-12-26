"""finish_kit.py - everything after rendering, for any video. Works on numbered frames; every frame gets exactly the same treatment, so nothing flickers.

    finish("raw", "out", look="evening", fps=24, start=0, subs=[...], panels=[...], track="track.json", workers=5)      1080x1920 in -> out/9x16
    rep = check("out/9x16", track="track.json", sheet="qc.jpg", opening="opening.jpg", fps=24)        rep["ok"], rep["problems"]
    encode("out/9x16", "video.mp4", fps=24, audio="voice.wav")
    card(["CHAPTER TWO", "The big order"], "cards", seconds=3, bar=(.25, .5))       full-screen title card frames

subs   [{"t0", "t1", "text", "who"?, "color"?}]            seconds of the shot (start = frame number that is second 0)
       captions("long line", t0, t1, who="Anna") cuts a long line into short phone-size subtitles; words=[(word, t0, t1)] uses real speech times
panels [{"title", "lines"?, "bar"? (number, or [[t, value], ..] keys), "percent"? True = show the bar's number, "count"? [from, to, "TIME {mm}:{ss}"],
         "color"? cyan gold red orange green pink white or "#hex", "t0", "t1", "tilt"?, "size"?, "flash"? True = alarm: pulses and tints the picture's edge,
         "pos"? "auto" (default: a free place that covers no face, thing or writing of the track) | left right top topleft topright bottomleft bottomright center}]
         A title may start with a warning sign (U+26A0); it is drawn, so no font needs it.
Only numpy and Pillow."""
import glob, json, math, os, re, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
F32 = np.float32
# upright pictures (1080x1920 Reels / Shorts): what the app covers. fractions of the picture
SAFE = dict(top=.125, sub_base=.83, sub_width=.76, face_low=.74, low=.80, side=.055, buttons=(.86, .52))
MINTEXT = (.0165, .023)          # letter height / picture height: below the first = unreadable on a phone, below the second = tight
FLOOR = os.environ.get("BRICK_FLOOR", "")          # setting quality_floor in machine.local.json

# bloom, vig, warm, gain, contrast, sat = the F1-F3 grade (grade_a.py); lift = warm haze in the blacks; grain = film grain (0 = off)
BASE = dict(bloom=.42, vig=.22, warm=(1.01, 1.0, .99), gain=1.0, contrast=.08, sat=.90, lift=.020, haze=(1.25, .95, .70), glow=(1, .72, .5), grain=0.0)
LOOKS = {"evening": {}, "bright": dict(lift=.018, vig=.19), "day": dict(warm=(1.005, 1.0, .995), vig=.19, lift=.018, bloom=.38),
         "rush": dict(lift=.018, vig=.20), "closed": dict(vig=.26, lift=.022, bloom=.45),
         "night": dict(gain=1.05, warm=(1.0, 1.0, 1.015), vig=.28, lift=.024, haze=(.95, .95, 1.1), bloom=.50, sat=.88), "tense": dict(contrast=.16, vig=.32, sat=.86, lift=.016), "plain": dict(bloom=0, vig=0, warm=(1, 1, 1), contrast=0, sat=1, lift=0)}


def look_of(look):
    if isinstance(look, dict): d = dict(BASE); d.update(LOOKS.get(look.get("base", "evening"), {})); d.update({k: v for k, v in look.items() if k != "base"}); return d
    d = dict(BASE); d.update(LOOKS.get(look, {})); return d


# ------------------------------------------------------------------ grade
@lru_cache(8)
def _vig(w, h, k):
    yy, xx = np.mgrid[0:h, 0:w].astype(F32); q = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
    return (1 - k * np.clip((q - .4) / .6, 0, 1) ** 1.6).astype(F32)[..., None]


@lru_cache(4)
def _dither(w, h): return (np.random.default_rng(7).random((h, w, 1), F32) - .5).astype(F32) / 255


def _blur(im, r, q):
    """blur done at 1/q size: same look, a fraction of the time"""
    w, h = im.size; s = im.resize((max(2, w // q), max(2, h // q)), Image.BOX).filter(ImageFilter.GaussianBlur(r / q)); return np.asarray(s.resize((w, h), Image.BICUBIC), F32) / 255


def grade(im, look="evening", seed=0):
    """PIL image or path -> graded uint8 array. seed = frame number (only used by the grain)"""
    k = look_of(look); im = Image.open(im) if isinstance(im, str) else im; im = im.convert("RGB"); w, h = im.size; a = np.asarray(im, F32) / 255 * F32(k["gain"])
    if k["bloom"]:
        m = a.max(-1, keepdims=True); hi = np.clip((m - .80) / .20, 0, 1) * a; H = Image.fromarray((np.clip(hi, 0, 1) * 255).astype(np.uint8)); q = max(1, w // 480); g = np.array(k["glow"], F32)
        a = a + F32(k["bloom"] * .5) * (_blur(H, w * .010, max(1, q // 2)) + _blur(H, w * .035, q)) * g
    a = np.clip(a * np.array(k["warm"], F32), 0, 1); a += F32(k["contrast"]) * (a - a * a) * (2 * a - 1); L = (a @ np.array([.3, .59, .11], F32))[..., None]; a = np.clip(L + F32(k["sat"]) * (a - L), 0, 1)
    if k["lift"]: i = 1 - a; a = a + F32(k["lift"]) * i * i * i * np.array(k["haze"], F32)
    if k["vig"]: a = a * _vig(w, h, k["vig"])
    if k["grain"]:
        r = np.random.default_rng(1000 + seed); n = Image.fromarray(np.clip(r.normal(128, 42, (h, w)), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(.45, w / 2600))); n = (np.asarray(n, F32) - 128) / 42; L = a.mean(-1); a = a + (n * F32(k["grain"]) * (.35 + 2.6 * L * (1 - L)))[..., None]
    return (np.clip(a + _dither(w, h), 0, 1) * 255 + .5).astype(np.uint8)


def streak(a, w, shutter=.62):
    """motion blur of a fast camera swing: w = share of the picture width travelled in this frame. Box blur along the row, done with a running sum"""
    H, W = a.shape[:2]; n = int(min(.9, abs(w) * shutter) * W)
    if n < 3: return a
    h = n // 2; x = np.pad(a.astype(np.int32), ((0, 0), (h + 1, h), (0, 0)), mode="reflect" if h + 1 < W else "edge"); c = np.cumsum(x, 1); m = 2 * h; return ((c[:, m:m + W] - c[:, :W] + m // 2) // m).astype(np.uint8)


# ------------------------------------------------------------------ text and panels
FD = "C:/Windows/Fonts/" if os.name == "nt" else "/System/Library/Fonts/Supplemental/"
@lru_cache(64)
def font(size, kind="semi"):
    own = os.environ.get("STUDIO_FONT_" + kind.upper())       # setting font_semi / font_bold
    if own: return ImageFont.truetype(own, int(size))
    for f in {"semi": ("seguisb.ttf", "Arial Bold.ttf"), "bold": ("segoeuib.ttf", "Arial Bold.ttf")}[kind] + ("/usr/share/fonts/opentype/inter/Inter-Bold.otf", "DejaVuSans-Bold.ttf"):
        for p in (FD + f, f):
            try: return ImageFont.truetype(p, int(size))
            except OSError: pass
    raise SystemExit("STOP: no usable font found. Set font_semi and font_bold in studio/pipeline/machine.local.json to .ttf files")
COL = {"cyan": "#4FE0F5", "gold": "#FFD84A", "red": "#FF4F62", "orange": "#FF9A55", "green": "#74EE8C", "pink": "#FF86C8", "white": "#EAF4FA"}
def _rgb(c): c = COL.get(c, c).lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def _ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)


def wrap(text, f, width):
    """balanced lines: as few as needed, all about the same length"""
    ws = text.split(); m = lambda t: f.getlength(t)
    if not ws: return []
    def go(w):
        out = [ws[0]]
        for q in ws[1:]:
            if m(out[-1] + " " + q) <= w: out[-1] += " " + q
            else: out.append(q)
        return out
    n = len(go(width)); lo, hi = width * .2, width
    for _ in range(12):
        c = (lo + hi) / 2; o = go(c); lo, hi = (lo, c) if len(o) <= n and max(map(m, o)) <= c * 1.001 else (c, hi)
    return go(hi)


def captions(text, t0, t1, who=None, words=None, chars=38, **k):
    """one spoken line -> short subtitles that follow each other. Breaks at punctuation first; time shared by length, or taken from words=[(w, t0, t1)]"""
    W = text.split(); n = len(W)
    def cost(i, j):       # words i..j-1 as one subtitle
        l = len(" ".join(W[i:j])); e = W[j - 1]
        if l > chars and j - i > 1: return 1e6
        return ((chars * .72 - l) / 9) ** 2 + (0 if j == n else -2.6 if e[-1] in '.?!"' else -1.4 if e[-1] in ",;:" else 1.2) + (3 if j - i == 1 and j < n and e[-1] not in ".?!" else 0)
    best = [0] + [1e9] * n; fr = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(j):
            c = best[i] + cost(i, j)
            if c < best[j]: best[j], fr[j] = c, i
    cut = []; j = n
    while j: cut.append((fr[j], j)); j = fr[j]
    cut = cut[::-1]; L = [sum(len(w) + 1 + (3 if w[-1] in ".?!" else 1.5 if w[-1] in ",;:" else 0) for w in W[a:b]) for a, b in cut]; T = np.concatenate([[0], np.cumsum(L)]) / sum(L); out = []
    for q, (a, b) in enumerate(cut):
        if words and len(words) == n: s0, s1 = words[a][1], words[b][1] if b < n else max(t1, words[-1][2] + .25); s1 = min(s1, words[b - 1][2] + .6)
        else: s0, s1 = t0 + (t1 - t0) * T[q], t0 + (t1 - t0) * T[q + 1]
        out.append(dict(t0=round(float(s0), 3), t1=round(float(s1), 3), text=" ".join(W[a:b]), who=who, **k))
    return out


@lru_cache(32)
def sub_layer(text, W, H, col="#FFFFFF", who=None):
    """subtitle picture (RGBA) + place: white semi-bold, dark outline, soft shadow, inside the safe area"""
    tall = H > W; s = round((.0405 if W > H else .0325 if tall else .036) * H); f = font(s); L = wrap(text, f, W * (SAFE["sub_width"] if tall else .78)); lh = round(s * 1.26); base = .935 if W > H else SAFE["sub_base"] if tall else .90
    if who: L = [f"{who}: {L[0]}"] + L[1:] if L else L
    h = lh * len(L); y0 = round(H * base) - h; p = s; im = Image.new("RGBA", (W, h + 2 * p)); sh = Image.new("L", im.size); d, e = ImageDraw.Draw(im), ImageDraw.Draw(sh); sw = max(2, round(s * .075))
    for i, t in enumerate(L):
        x = (W - f.getlength(t)) / 2; y = p + i * lh; e.text((x, y + s * .05), t, font=f, fill=200, stroke_width=sw * 2); d.text((x, y), t, font=f, fill=_rgb(col) + (255,), stroke_width=sw, stroke_fill=(18, 14, 12, 255))
    b = Image.new("RGBA", im.size, (0, 0, 0, 255)); b.putalpha(sh.filter(ImageFilter.GaussianBlur(s * .16))); return Image.alpha_composite(b, im), y0 - p


def _val(v, t):
    if isinstance(v, (int, float)): return v
    k = sorted(v); return k[0][1] if t <= k[0][0] else next((a[1] + (b[1] - a[1]) * _ease((t - a[0]) / max(1e-6, b[0] - a[0])) for a, b in zip(k, k[1:]) if t <= b[0]), k[-1][1])


@lru_cache(64)
def panel_layer(title, lines, bar, color, size, tilt, H, maxw, warn=False, percent=False, hot=0, alpha=206):
    """glowing game panel (RGBA with padding), cut corners, bright corner brackets. Drawn at 2x and shrunk; shown with a slight tilt"""
    tick = title.endswith("\u2713"); title = title[:-1].rstrip() + "     " if tick else title      # the font has no tick: drawn below
    q = 2; u = H / 1080 * size * q; c = _rgb(color); ft, fl = font(44 * u), font(33 * u); L = [l for l in lines if l]; pc = f"{round((bar or 0) / 10)}%" if percent and bar is not None else ""; ww = 58 * u if warn else 0; mw = max([ft.getlength(title) + ww] + [fl.getlength(l) for l in L] + [300 * u if bar is not None else 0]); pw = fl.getlength("100%") + 18 * u if pc else 0; k = min(1, (maxw * q - 110 * u) / mw)
    if k < 1: ft, fl = font(44 * u * k), font(33 * u * k); mw *= k
    lt, ll = 54 * u * k, 43 * u * k; w = int(mw + 76 * u); h = int(26 * u + (lt if title else 0) + ll * len(L) + (36 * u if bar is not None else 0) + 24 * u); g = int(40 * u); W, H2 = w + 2 * g, h + 2 * g; x0, y0, x1, y1 = g, g, g + w, g + h; cut = 22 * u
    P = [(x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1 - cut), (x1 - cut, y1), (x0 + cut, y1), (x0, y1 - cut), (x0, y0 + cut)]; im = Image.new("RGBA", (W, H2), c + (0,)); gl = Image.new("L", (W, H2)); ImageDraw.Draw(gl).line(P + P[:2], fill=235, width=int((7 + hot * .9) * u), joint="curve"); gl = gl.filter(ImageFilter.GaussianBlur(11 * u))
    halo = Image.new("RGBA", im.size, c + (0,)); halo.putalpha(gl.point(lambda v: min(255, int(v * 1.25)))); im = Image.alpha_composite(im, halo); fill = Image.new("RGBA", im.size); d = ImageDraw.Draw(fill); d.polygon(P, fill=tuple(int(b_ + v * (.23 + .20 * hot / 10)) for v, b_ in zip(c, (12, 18, 34))) + (alpha,)); im = Image.alpha_composite(im, fill); d = ImageDraw.Draw(im)
    d.line(P + P[:2], fill=tuple(int(v * .82) for v in c) + (255,), width=max(2, int(3.2 * u)), joint="curve"); B = tuple(min(255, int(v * .6 + 110)) for v in c) + (255,); wd = max(3, int(7 * u)); r = 46 * u
    for A in (((x0 + cut + r, y0), (x0 + cut, y0), (x0, y0 + cut), (x0, y0 + cut + r)), ((x1 - cut - r, y1), (x1 - cut, y1), (x1, y1 - cut), (x1, y1 - cut - r))): d.line(A, fill=B, width=wd, joint="curve")
    y = y0 + 20 * u; cx = (x0 + x1) / 2
    if title:      # title with a soft glow
        if warn:       # drawn warning triangle
            sx = cx - (ft.getlength(title) + ww) / 2 + 22 * u * k; sy = y + 34 * u * k; z = 23 * u * k; d.polygon([(sx, sy - z), (sx + z * 1.12, sy + z * .86), (sx - z * 1.12, sy + z * .86)], outline=tuple(min(255, int(v * .85 + 38)) for v in c) + (255,), width=max(3, int(5 * u * k))); d.line([(sx, sy - z * .28), (sx, sy + z * .30)], fill=(255, 255, 255, 255), width=int(5 * u * k)); d.ellipse((sx - 3 * u * k, sy + z * .46, sx + 3 * u * k, sy + z * .46 + 6 * u * k), fill=(255, 255, 255, 255)); cx += ww / 2
        t = Image.new("L", im.size); ImageDraw.Draw(t).text((cx, y), title, font=ft, fill=255, anchor="ma"); o = Image.new("RGBA", im.size, c + (0,)); o.putalpha(t.filter(ImageFilter.GaussianBlur(7 * u)).point(lambda v: int(v * .6))); im = Image.alpha_composite(im, o); d = ImageDraw.Draw(im); d.text((cx, y), title, font=ft, fill=tuple(min(255, int(v * .85 + 38)) for v in c) + (255,), anchor="ma")
        if tick: z = u * k; sx = cx + ft.getlength(title) / 2 - 36 * z; sy = y + 30 * z; d.line([(sx, sy), (sx + 11 * z, sy + 13 * z), (sx + 33 * z, sy - 15 * z)], fill=tuple(min(255, int(v * .85 + 38)) for v in c) + (255,), width=max(3, int(7 * z)), joint="curve")
        y += lt; cx = (x0 + x1) / 2
    for l in L: d.text((cx, y), l, font=fl, fill=(244, 250, 252, 255), anchor="ma"); y += ll
    if bar is not None:
        y += 10 * u; a, b = x0 + 34 * u, x1 - 34 * u - pw; d.rectangle((a, y, b, y + 20 * u), fill=(10, 20, 28, 190), outline=c + (255,), width=max(2, int(2.4 * u))); m = 5 * u; e = a + m + (b - a - 2 * m) * max(0, min(1, bar / 1000))
        if e > a + m + 1: d.rectangle((a + m, y + m, e, y + 20 * u - m), fill=tuple(min(255, int(v * .8 + 45)) for v in c) + (255,))
        if pc: d.text((x1 - 34 * u, y + 10 * u), pc, font=fl, fill=(244, 250, 252, 255), anchor="rm")
    if tilt: im = im.rotate(tilt, Image.BICUBIC, expand=True)
    return im.resize((max(1, im.width // q), max(1, im.height // q)), Image.LANCZOS), g / q


def panel_at(p, t, W, H):
    """picture of a panel at time t and the size of its glow border"""
    t0 = p.get("t0", 0); lines = p.get("lines", ()); lines = [lines] if isinstance(lines, str) else list(lines); title = p.get("title", ""); warn = title.startswith("\u26a0"); title = title.lstrip("\u26a0\ufe0f ")
    if "count" in p:       # a running clock
        a0, a1, fm = p["count"]; s = a0 + (a1 - a0) * max(0, min(1, (t - t0) / max(1e-6, p.get("t1", t0 + abs(a1 - a0)) - t0))); s = math.ceil(s - 1e-6) if a1 < a0 else int(s + 1e-6); lines.append(fm.format(s=s, hh=f"{s // 3600:02d}", mm=f"{s // 60 % 60:02d}", ss=f"{s % 60:02d}"))
    pos = p.get("pos", "auto"); bar = p.get("bar"); bar = None if bar is None else round(1000 * _val(bar, t)); tilt = p.get("tilt", 0 if "center" in pos or pos == "top" else 1.5); size = p.get("size", 1) * p.get("_k", 1) * (1 if W > H else .92 if W == H else 1.5); hot = round(10 * (.5 - .5 * math.cos((t - t0) * 2 * math.pi * 2.0))) if p.get("flash") else 0
    return panel_layer(title, tuple(lines), bar, p.get("color", "red" if p.get("flash") else "cyan"), size, tilt, H if W >= H else W, int(W * (.86 if W <= H else .60)), warn, bool(p.get("percent")), hot, p.get("alpha", 206))


def place_panels(panels, W, H, boxes=None, fps=24, n=7):
    """decide a free place for every "auto" panel once for its whole life, so it never jumps. boxes(t) -> [(box, weight)] in 0..1"""
    out = []; top = .045 if W > H else SAFE["top"] if H > W else .05; mx = .035 if W > H else SAFE["side"]; low = .74 if W > H else .635
    for p in panels:
        p = dict(p)
        if p.get("pos", "auto") == "auto" and "xy" not in p:
            t0, t1 = p.get("t0", 0), min(p.get("t1", 1e9), p.get("t0", 0) + 60); T = [t0 + (t1 - t0) * (i + .5) / n for i in range(n)]; B = [q for t in T for q in (boxes(t) if boxes else [])]; best = None
            for k in (1, .88, .76):
                L, g = panel_at(dict(p, _k=k), t1 - .3, W, H); w, h = (L.width - 2 * g) / W, (L.height - 2 * g) / H
                for y in np.arange(top, max(top + .001, low - h), .02):
                    for x, nm in ((.5 - w / 2, 0), (1 - mx - w, .25), (mx, .25)):
                        c = 2.0 * (y - top) + nm * (.12 if W < H else -.2) + (1 - k) * 2.2; r = (x - .008, y - .006, x + w + .008, y + h + .006)
                        for b, z in B: ix = max(0, min(r[2], b[2]) - max(r[0], b[0])); iy = max(0, min(r[3], b[3]) - max(r[1], b[1])); c += z / len(T) * (ix * iy / (w * h) * 3 + (.25 if ix * iy > 1e-5 else 0))
                        for o in out:
                            if min(t1, o.get("t1", 1e9)) > max(t0, o.get("t0", 0)): b = o["_box"]; c += 40 * max(0, min(r[2], b[2]) - max(r[0], b[0])) * max(0, min(r[3], b[3]) - max(r[1], b[1])) / (w * h)
                        if best is None or c < best[0]: best = (c, x + w / 2, y + h / 2, k, r)
            p.update(xy=(best[1], best[2]), _k=best[3], _box=best[4])
        else: L, g = panel_at(p, p.get("t0", 0) + .5, W, H); b = _spot(p, L, g, W, H); p["_box"] = ((b[0] + g) / W, (b[1] + g) / H, (b[0] + L.width - g) / W, (b[1] + L.height - g) / H)
        out.append(p)
    return out


def _spot(p, L, g, W, H):
    if "xy" in p: return p["xy"][0] * W - L.width / 2, p["xy"][1] * H - L.height / 2
    pos = p.get("pos", "auto"); mx, my = W * (.035 if W > H else .05), H * (.045 if W > H else SAFE["top"] if H > W else .05); x = (W - L.width) / 2; y = my - g
    if "left" in pos: x = mx - g
    if "right" in pos: x = W - mx - L.width + g
    if pos in ("left", "right"): y = H * .36 - L.height / 2
    if pos == "center": y = H * .42 - L.height / 2
    if "bottom" in pos: y = H * (.80 if W >= H else .62) - L.height + g
    return x, y


def draw_panel(im, p, t, used=()):
    """pops in over .25 s, fades out over .2 s; moves down when another panel already sits there. returns its box"""
    W, H = im.size; t0, t1 = p.get("t0", 0), p.get("t1", 1e9)
    if not t0 <= t < t1: return
    a = min(_ease((t - t0 + .04) / .25), _ease((t1 - t) / .2)) if p.get("pop", True) else 1
    if p.get("flash"):       # alarm: the picture's edge pulses in the panel's colour
        q = a * (.5 - .5 * math.cos((t - t0) * 2 * math.pi * 2.0)); e = _edge(W, H); c = Image.new("RGB", (W, H), _rgb(p.get("color", "red"))); im.paste(c, (0, 0), e.point(lambda v: int(v * .42 * q)))
    L, g = panel_at(p, t, W, H); cx, cy = _spot(p, L, g, W, H); w0, h0 = L.size
    if a < 1: k = .88 + .12 * a; L = L.resize((max(1, round(L.width * k)), max(1, round(L.height * k))), Image.BICUBIC); L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    x, y = cx + (w0 - L.width) / 2, cy + (h0 - L.height) / 2
    for a0, b0, a1, b1 in used:
        if "xy" not in p and x + g < a1 and x + L.width - g > a0 and y + g < b1 and y + L.height - g > b0: y = b1 - g + H * .008
    im.paste(L, (round(x), round(y)), L); return x + g, y + g, x + L.width - g, y + L.height - g


@lru_cache(4)
def _edge(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(F32); m = min(W, H); d = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / (m * .20); return Image.fromarray((255 * np.clip(1 - d, 0, 1) ** 2).astype(np.uint8))


def _boxed(s, im, L, y):
    """a caption with a place of its own: y = lower edge, x = middle, w = widest line (parts of the picture)"""
    if "w" in s: keep = SAFE["sub_width"]; SAFE["sub_width"] = s["w"]; L, y = sub_layer.__wrapped__(s["text"], im.width, im.height, s.get("color", "#FFFFFF"), s.get("who")); SAFE["sub_width"] = keep
    return L, y + (round((s["y"] - SAFE["sub_base"]) * im.height) if "y" in s else 0)


def overlay(a, t, subs=(), panels=()):
    im = Image.fromarray(a) if isinstance(a, np.ndarray) else a
    used = []
    for p in panels:
        b = draw_panel(im, p, t, used)
        if b: used.append(b)
    for s in subs:
        if s["t0"] <= t < s["t1"] and s.get("text"): L, y = sub_layer(s["text"], im.width, im.height, s.get("color", "#FFFFFF"), s.get("who")); L, y = _boxed(s, im, L, y); im.paste(L, (round((s.get("x", .5) - .5) * im.width), y), L)
    return im


# ------------------------------------------------------------------ crops that follow the subjects
SIZES = {"16x9": (1920, 1080), "9x16": (1080, 1920), "1x1": (1080, 1080), "4x5": (1080, 1350)}


def crop_path(track, frames, fmt, src=16 / 9, talk=(), fps=24, start=0, smooth=.9):
    """centre of the crop for every frame along the axis that gets cut, + crop size (w, h) as fractions. Keeps the main faces whole; follows the
    speaker when they do not all fit; smooth in both time directions, so it never jitters or lags. talk = [{"t0", "t1", "who"}]"""
    W, H = SIZES[fmt]; q = W / H / src; cw, ch = min(1.0, q), min(1.0, 1 / q); k = 0 if cw < ch else 1; c = min(cw, ch); n = len(frames)
    if c >= .999 or not track or not track.get("faces"): return np.full(n, .5 if c >= .999 or k == 0 else min(.5, .10 + c / 2)), (cw, ch)
    F = track["faces"]; main = [m for m in track.get("main", []) if m in F] or list(F); up = .10 * c if k else 0
    def at(nm, f):
        d = F[nm]; q = str(f); return d[q] if q in d else d[min(d, key=lambda z: abs(int(z) - f))]
    X = np.zeros(n)
    for i, f in enumerate(frames):
        B = {m: at(m, f) for m in main}; t = (f - start) / fps; sp = next((s["who"] for s in talk if s.get("who") in F and s["t0"] - .15 <= t < s["t1"] + .3), None); lo, hi = min(b[k] for b in B.values()), max(b[k + 2] for b in B.values())
        if hi - lo <= c * .97 and (sp is None or sp in B): X[i] = (lo + hi) / 2 + up
        else: b = at(sp, f) if sp else B[main[0]]; X[i] = (b[k] + b[k + 2]) / 2 + up
    if n > 1:      # hold still for small shifts, glide over big ones
        dead = .03; Y = X.copy()
        for i in range(1, n): d = X[i] - Y[i - 1]; Y[i] = Y[i - 1] if abs(d) < dead else X[i] - math.copysign(dead, d)
        s = smooth * fps / 2.5; r = int(3 * s) + 1; g = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); X = np.convolve(np.pad(Y, r, mode="edge"), g / g.sum(), "valid")
    return np.clip(X, c / 2, 1 - c / 2), (cw, ch)


def crop(im, c, size, fmt):
    W, H = SIZES[fmt]; w, h = im.size; cw, ch = size; cx, cy = (c, .5) if cw < ch else (.5, c)
    if min(cw, ch) >= .999 and (w, h) == (W, H): return im.copy()
    x0, y0 = max(0, (cx - cw / 2) * w), max(0, (cy - ch / 2) * h); return im.resize((W, H), Image.LANCZOS, box=(x0, y0, min(w, x0 + cw * w), min(h, y0 + ch * h)))       # sub-pixel box: slow glides stay smooth


# ------------------------------------------------------------------ all frames
def frames_in(d, ext=("png", "exr", "jpg")):
    q = [(int(m.group(1)), f) for e in ext for f in glob.glob(os.path.join(d, "*." + e)) if (m := re.search(r"(\d+)\.\w+$", os.path.basename(f)))]; return sorted(q)


def _one(job):
    f, src, outs, look, t, subs, panels, sw = job
    try:
        a = grade(src, look, f); im = Image.fromarray(streak(a, sw) if sw else a)
        for fmt, cx, cw, dst in outs: q = im.copy() if fmt == "full" else crop(im, cx, cw, fmt); overlay(q, t, subs, panels[fmt]).save(dst, compress_level=1)
        return f, None
    except Exception as e: return f, f"{type(e).__name__}: {e}"


def finish(src, out, look="evening", fps=24, start=None, subs=(), panels=(), track=None, formats=None, workers=5, smooth=.9):
    """src = folder of numbered pictures -> out/<format>/<number>.png. formats: 16x9 9x16 1x1 4x5, or full (keeps the render size). Default: the shape it was rendered in.
    Render upright videos upright (1080x1920); a 9x16 cut from a wide render is only a second version"""
    if os.path.isfile(src): Image.fromarray(grade(src, look)).save(out, "PNG"); return out          # one picture: only the grade
    F = frames_in(src)
    if not F: raise FileNotFoundError(f"no numbered frames in {src}")
    track = json.load(open(track)) if isinstance(track, str) else track; fr = [f for f, _ in F]; start = fr[0] if start is None else start; w, h = Image.open(F[0][1]).size; formats = formats or (("9x16",) if h > w else ("1x1",) if h == w else ("16x9",)); paths = {}
    for m in formats: os.makedirs(os.path.join(out, m), exist_ok=True); paths[m] = (np.full(len(F), .5), (1.0, 1.0)) if m == "full" else crop_path(track, fr, m, w / h, [s for s in subs if s.get("who")], fps, start, smooth)
    PN = {}
    for m in formats:       # where the faces, things and writing are in this format -> free places for the panels
        W, H = (w, h) if m == "full" else SIZES[m]; cs, (cw, ch) = paths[m] if m != "full" else (paths[m][0], (1.0, 1.0))
        def boxes(t, cs=cs, cw=cw, ch=ch):
            i = max(0, min(len(fr) - 1, round(t * fps) + start - fr[0])); f = str(fr[i]); x0, y0 = (cs[i] - cw / 2, 0) if cw < ch else (0, cs[i] - ch / 2) if ch < cw else (0, 0); out = []
            for grp, z in (("faces", 14), ("things", 9)):
                for n, d in ((track or {}).get(grp) or {}).items():
                    b = d.get(f) or (next(iter(d.values())) if len(d) == 1 else None)
                    if b: out.append((((b[0] - x0) / cw, (b[1] - y0) / ch, (b[2] - x0) / cw, (b[3] - y0) / ch), z * (1 if grp == "things" or n in track["main"] else .5)))
            for d in ((track or {}).get("texts") or {}).values():
                b = d["boxes"].get(f)
                if b: out.append((((b[0] - x0) / cw, (b[1] - y0) / ch, (b[2] - x0) / cw, (b[3] - y0) / ch), 12))
            return out
        PN[m] = place_panels(panels, W, H, boxes if track else None, fps)
    say = [{k: v for k, v in s.items() if k != "who" or s.get("show_who")} for s in subs]; J = [(f, p, [(m, float(paths[m][0][i]), paths[m][1], os.path.join(out, m, f"{f:05d}.png")) for m in formats], look, (f - start) / fps, say, PN, float(((track or {}).get("swing") or {}).get(str(f), 0))) for i, (f, p) in enumerate(F)]; t0 = time.time()
    if workers <= 1 or len(J) < 3: R = [_one(j) for j in J]
    else:
        with ProcessPoolExecutor(min(5, workers, len(J))) as ex: R = list(ex.map(_one, J, chunksize=max(1, min(8, len(J) // 20))))
    bad = [r for r in R if r[1]]; print(f"finished {len(J) - len(bad)}/{len(J)} frames x {len(formats)} in {time.time() - t0:.1f}s", bad[:3] or "", flush=True)
    if bad: raise RuntimeError(f"{len(bad)} frames failed: {bad[:3]}")
    return {m: os.path.join(out, m) for m in formats}


def card(text, out, seconds=3.0, fps=24, bar=None, size=(1920, 1080), start=1, color="cyan", foot=None, fade=.3):
    """full-screen navy title card: first line small and coloured, second big, optional bar (from, to), optional foot line"""
    os.makedirs(out, exist_ok=True); W, H = size; u = min(W, H * 1.2) / 1296; n = round(seconds * fps); text = [text] if isinstance(text, str) else list(text); c = _rgb(color)
    yy, xx = np.mgrid[0:H, 0:W].astype(F32); q = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * .45) / H) ** 2); bg = np.array([10, 28, 56], F32) * (1.18 - .75 * q)[..., None]; last = key = None
    for i in range(n):
        t = i / fps; v = None if bar is None else round(_val([[.3, bar[0]], [min(seconds - .4, 1.5), bar[1]]], t), 3); a = min(_ease((t + 1 / fps) / fade), _ease((seconds - t) / fade))
        if key != (v, a):
            im = Image.new("RGB", (W, H)); L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L); y = H * .5 - (len(text) * 52 + (70 if bar else 0) + (60 if foot else 0)) * u
            for j, l in enumerate(text):
                f = font((50 if j == 0 and len(text) > 1 else 92 if j < 2 else 46) * u, "bold")
                while f.getlength(l) > W * .88: f = font(f.size * .94, "bold")
                d.text((W / 2, y), l, font=f, fill=(c if j == 0 and len(text) > 1 else (240, 246, 250)) + (255,), anchor="ma"); y += f.size * 1.28
            if v is not None: y += 34 * u; b = min(620 * u, W * .42); d.rectangle((W / 2 - b, y, W / 2 + b, y + 52 * u), outline=c + (255,), width=round(3 * u)); d.rectangle((W / 2 - b + 5 * u, y + 5 * u, W / 2 - b + 5 * u + (2 * b - 10 * u) * max(.001, v), y + 47 * u), fill=tuple(int(k * .82) for k in c) + (255,)); y += 86 * u
            if foot: d.text((W / 2, y + 8 * u), foot, font=font(34 * u), fill=(232, 238, 242, 255), anchor="ma")
            base = Image.fromarray((np.clip(bg + _dither(W, H) * 255, 0, 255) + .5).astype(np.uint8)); L.putalpha(L.getchannel("A").point(lambda k: int(k * a))); base.paste(L, (0, 0), L); last = base; key = (v, a)
        last.save(os.path.join(out, f"{start + i:05d}.png"), compress_level=1)
    return out


def encode(src, dst, fps=24, audio=None, crf=16):
    F = frames_in(src); a = F[0][0]; ext = F[0][1].rsplit(".", 1)[1]; dg = len(re.search(r"(\d+)\.\w+$", F[0][1]).group(1)); pre = os.path.basename(F[0][1])[:-(dg + 1 + len(ext))]
    if [f for f, _ in F] != list(range(a, a + len(F))): raise ValueError("frames are missing: " + str(sorted(set(range(a, F[-1][0] + 1)) - {f for f, _ in F})[:10]))
    c = ["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-start_number", str(a), "-i", os.path.join(src, f"{pre}%0{dg}d.{ext}")] + (["-i", audio] if audio else []) + ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart"] + (["-c:a", "aac", "-b:a", "192k"] if audio else []) + [dst]
    subprocess.run(c, check=True); return dst


# ------------------------------------------------------------------ quality checker
def stats(a):
    """numbers of one picture (array or path), always measured at 960 wide so sizes compare"""
    im = Image.open(a).convert("RGB") if isinstance(a, str) else Image.fromarray(a); w, h = im.size; k = 960 / max(w, h * 16 / 9 if w >= h else w * 960 / 540); s = im.resize((max(8, round(w * k)), max(8, round(h * k))), Image.BOX) if k != 1 else im
    x = np.asarray(s, F32) / 255; L = x @ np.array([.3, .59, .11], F32); mx, mn = x.max(-1), x.min(-1); g = lambda d: np.abs(d)
    lap = 4 * L[1:-1, 1:-1] - L[:-2, 1:-1] - L[2:, 1:-1] - L[1:-1, :-2] - L[1:-1, 2:]; b = 12; H, W = (lap.shape[0] // b) * b, (lap.shape[1] // b) * b; T = lap[:H, :W].reshape(H // b, b, W // b, b).transpose(0, 2, 1, 3).reshape(-1, b * b); sd = T.std(1); med = np.median(np.abs(T), 1)
    blk = (mx < .012); bh, bw = L.shape; B = blk[:bh // 20 * 20, :bw // 20 * 20].reshape(bh // 20, 20, bw // 20, 20).mean((1, 3)); mag = (x[..., 0] > .8) & (x[..., 2] > .8) & (x[..., 1] < .35)
    q = np.percentile(L, [1, 50, 90, 99]); lum = L[:bh // 9 * 9, :bw // 16 * 16].reshape(9, bh // 9, 16, bw // 16).mean((1, 3))
    return dict(size=(w, h), mean=float(L.mean()), p1=float(q[0]), p50=float(q[1]), p90=float(q[2]), p99=float(q[3]), sat=float(((mx - mn) / (mx + 1e-3)).mean()), warm=float((x[..., 0] - x[..., 2]).mean()), sharp=float(np.percentile(np.abs(lap), 99)),
                noise=float(np.percentile(med, 25)) * 1.4826 / 4.47, black=float((B > .97).mean()), magenta=float(mag.mean()), burnt=float((mn > .975).mean()), tiles=lum), x


def floor_range():
    """limits from the user's approved pictures (floor_F*.png and original_F*.png), read once"""
    f = [stats(p)[0] for p in sorted(glob.glob(os.path.join(FLOOR, "floor_F*.png")) + glob.glob(os.path.join(FLOOR, "original_F*.png")))]
    return {k: (min(s[k] for s in f), max(s[k] for s in f)) for k in ("mean", "p1", "p50", "p90", "p99", "sat", "warm", "sharp", "noise", "burnt")} if f else {}
# how far outside the floor pictures a mood may go: (lowest mean, highest mean, lowest warmth, lowest saturation) as factors
MOODF = {"evening": (.80, 1.22, .62, .82), "bright": (.88, 1.18, .55, .78), "day": (.86, 1.18, .50, .78), "rush": (.86, 1.18, .55, .80), "closed": (.68, 1.10, .60, .82), "night": (.48, 1.05, .25, .60), "tense": (.55, 1.10, .50, .72), "any": (.45, 1.6, .15, .45)}


HOT = (.0065, .036)      # floor pictures: at most .0043 of the picture above 245 and .028 nearly white outside the lanterns
RED = .32      # share of a face whose red is above 245: the lead in floor F1 has .32, everybody else far less
def light_gain(pic, track, look="evening", aim=.22):
    """small test still -> factor for cam_kit.light(gain=): below 1 when a face is hotter than the floor's faces, or a page, table or cup burns. Repeat until it returns 1"""
    _, x = stats(grade(pic, look)); T = json.load(open(track)) if isinstance(track, str) else track; w = [q[2] for b in T["faces"].values() for q in [_face(x, next(iter(b.values())))] if q]; g = 1.0 if not w or max(w) <= aim else max(.70, 1 - .5 * (max(w) - aim)); h = _hot(x)[0]; return round(min(g, 1.0 if h <= HOT[0] * .85 else max(.80, .97 - 4 * h)), 3)


def _hot(x):
    """burnt skin, paper or table: share of the picture above 245 of 255, share nearly white (lanterns, which are strongly coloured, do not count)"""
    L = x @ np.array([.3, .59, .11], F32); mx = x.max(-1); m = (mx - x.min(-1)) / (mx + 1e-3) < .62; return float(((L > 245 / 255) & m).mean()), float(((L > .90) & m).mean())


def _face(x, box):
    h, w = x.shape[:2]; x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0; c = x[max(0, int((y0 + .42 * bh) * h)):max(1, int((y0 + .92 * bh) * h)), max(0, int((x0 + .2 * bw) * w)):max(1, int((x0 + .8 * bw) * w))]
    if c.size < 60: return None
    L = c @ np.array([.3, .59, .11], F32); return float(np.median(L)), float((L > 245 / 255).mean()), float((c[..., 0] > 245 / 255).mean())


def _qc(job):
    f, p, boxes = job
    try: s, x = stats(p)
    except Exception as e: return f, dict(error=f"{type(e).__name__}: {e}")
    s["faces"] = {n: (b, _face(x, b)) for n, b in boxes.items()}; s["hot"] = _hot(x); return f, s


def check(src, track=None, mood="evening", main=None, sheet=None, report=None, workers=5, cuts=(), floor=True, opening=None, fps=24, subs=(), panels=()):
    """measure every frame and compare it with the user's floor pictures. track = json of cam_kit.export_track (faces). cuts = frame numbers where a new shot starts.
    -> {"ok", "problems": [{"frame", "what", "value", "limit", "hard"}], "floor": "above/equal" | "below", ...}. hard = must be rendered again.
    opening = picture for the muted-opening test (0, 1, 2, 3 s at phone size). The track's "texts" (plot writing) are checked for size, view and reading time."""
    F = frames_in(src) if isinstance(src, str) and os.path.isdir(src) else [(int(q[-1]) if (q := re.findall(r"\d+", os.path.basename(p))) and not isinstance(src, str) else i, p) for i, p in enumerate([src] if isinstance(src, str) else src)]; track = json.load(open(track)) if isinstance(track, str) else track; P = []; t0 = time.time()
    def add(f, what, v, lim, hard=True): P.append(dict(frame=f, what=what, value=round(float(v), 4), limit=round(float(lim), 4), hard=hard))
    if not F: return dict(ok=False, problems=[dict(frame=None, what="no frames", value=0, limit=1, hard=True)])
    nums = [f for f, _ in F]; gaps = isinstance(src, str); swing = {int(k) for k in ((track or {}).get("swing") or {})}
    for f in () if not gaps else sorted(set(range(nums[0], nums[-1] + 1)) - set(nums)): add(f, "missing frame", 0, 1)
    def bx(f):
        if not track: return {}
        out = {}
        for n, d in [*track["faces"].items(), *(track.get("things") or {}).items()]:
            if str(f) in d or len(d) == 1: out[n] = d.get(str(f)) or next(iter(d.values()))
        return out
    J = [(f, p, bx(f)) for f, p in F]
    if workers <= 1 or len(J) < 4: R = [_qc(j) for j in J]
    else:
        with ProcessPoolExecutor(min(5, workers)) as ex: R = list(ex.map(_qc, J, chunksize=max(1, min(16, len(J) // 20))))
    fl = floor_range() if floor else {}; mf = MOODF.get(mood, MOODF["evening"]); dim = mood in ("night", "tense", "closed"); main = main or (track or {}).get("main") or []; prev = None; ref = None; below = set(); good = {f: s for f, s in R if "error" not in s}
    for f, s in R:
        if "error" in s: add(f, "unreadable picture", 1, 0); prev = None; continue
        if ref is None: ref = s["size"]
        if s["size"] != ref: add(f, "wrong size", s["size"][0], ref[0])
        if s["black"] > .02: add(f, "black area", s["black"], .02)
        if s["magenta"] > .0015: add(f, "magenta area (missing picture)", s["magenta"], .0015)
        lim = max(.012, 1.5 * fl["burnt"][1]) if fl else .02
        if s["burnt"] > lim: add(f, "burnt-out highlights", s["burnt"], lim)
        ink = .010 if any(q["t0"] <= (f - nums[0]) / fps < q["t1"] for q in (*subs, *panels)) else 0      # white subtitles are allowed
        if f not in swing:
            if s["hot"][0] > HOT[0] + ink: add(f, "skin, paper or table burnt (above 245)", s["hot"][0], HOT[0] + ink)
            elif s["hot"][1] > HOT[1] + ink: add(f, "nearly white skin, paper or table", s["hot"][1], HOT[1] + ink, False)
        for n, (b, q) in (s["faces"].items() if f not in swing else ()):
            if n in ((track or {}).get("things") or {}):
                c = max(-b[0], -b[1], b[2] - 1, b[3] - 1)
                if c > .01: add(f, f"thing cut off: {n}", c, .01, False)
            elif n in main or not main:
                c = max(-b[0], -b[1], b[2] - 1, b[3] - 1)
                if c > .004: add(f, f"face cut off: {n}", c, .004)
                tall = s["size"][1] > s["size"][0]; low = SAFE["face_low"] if tall else .84
                if b[3] > low and b[1] < 1: add(f, f"face under subtitles: {n}", b[3], low, False)
                if tall and b[1] + .25 * (b[3] - b[1]) < SAFE["top"]: add(f, f"face under the app's top bar: {n}", b[1], SAFE["top"], False)
                if tall and (b[0] + b[2]) / 2 > SAFE["buttons"][0] and (b[1] + b[3]) / 2 > SAFE["buttons"][1]: add(f, f"face under the app's buttons: {n}", (b[0] + b[2]) / 2, SAFE["buttons"][0], False)
                if q and q[1] > .06: add(f, f"burnt face: {n}", q[1], .06)
                if q and q[2] > RED: add(f, f"skin too hot (red above 245): {n}", q[2], RED)
                if q and q[0] > .79: add(f, f"face too bright: {n}", q[0], .79)
                k = ((track or {}).get("covered") or {}).get(n, {}).get(str(f), 0)
                if k > .4: add(f, f"face covered: {n}", k, .4, False)
                if q and q[0] < (.33 if dim else .36): add(f, f"dark face: {n}", q[0], .33 if dim else .36, False)
        if f in swing: s["swing"] = 1; continue          # a whip-pan is meant to be a blur
        if fl:
            for what, v, lim, low in (("too dark", s["mean"], fl["mean"][0] * mf[0], 1), ("too bright", s["mean"], fl["mean"][1] * mf[1], 0), ("not warm enough", s["warm"], fl["warm"][0] * mf[2], 1), ("too warm", s["warm"], fl["warm"][1] * 1.4, 0), ("colours too weak", s["sat"], fl["sat"][0] * mf[3], 1), ("colours too strong", s["sat"], fl["sat"][1] * 1.22, 0),
                                       ("soft picture", s["sharp"], fl["sharp"][0] * .55, 1), ("grain or render noise", s["noise"], max(.0035, fl["noise"][1] * 1.6), 0), ("no real highlights", s["p99"], fl["p99"][0] * (.62 if dim else .74), 1)):
                if (v < lim) if low else (v > lim): add(f, what, v, lim, False); below.add(f)
    for n, q in ((track or {}).get("texts") or {}).items():      # writing the plot depends on
        tall = good and next(iter(good.values()))["size"]; tall = bool(tall and tall[1] > tall[0]); k = 1.0 if tall else .5625          # a wide video on a phone is shown smaller; judged at the same physical size
        ok = 0; fs_ = [f for f, _ in F]; best = (0, None, "")
        for f in fs_:
            b = q["boxes"].get(str(f)) or (next(iter(q["boxes"].values())) if len(q["boxes"]) == 1 else None)
            if not b: continue
            why = "cut off" if max(-b[0], -b[1], b[2] - 1, b[3] - 1) > .01 else "hidden" if b[5] > .3 else "seen too much from the side" if b[6] < .5 else "under the app's bars" if tall and (b[1] < SAFE["top"] - .03 or b[3] > SAFE["low"] + .02 or b[0] + (b[2] - b[0]) * .8 > SAFE["buttons"][0] + .06 and b[1] > SAFE["buttons"][1]) else "too small" if b[4] * k < MINTEXT[0] else ""
            ok += not why
            if b[4] * k > best[0]: best = (b[4] * k, f, why)
        if best[1] is not None:
            need = max(.8, .5 + .28 * len(q["text"].split()))
            if not ok: add(best[1], f"plot text {best[2]}: {n}", best[0], MINTEXT[0])
            else:
                if best[0] < MINTEXT[1]: add(best[1], f"plot text small: {n}", best[0], MINTEXT[1], False)
                if len(fs_) > 1 and ok / fps < need: add(best[1], f"plot text too short to read: {n}", ok / fps, need, False)
    for s_ in subs:
        need = .3 + .20 * len(s_["text"].split())
        if s_["t1"] - s_["t0"] < need: add(nums[0] + round(s_["t0"] * fps), "subtitle too short to read", s_["t1"] - s_["t0"], need, False)
    # flicker: a tile that jumps and comes back. Second difference, so camera moves and fades do not count
    fs = [f for f, _ in R]
    for a, b, c in zip(fs, fs[1:], fs[2:]):
        if a in good and b in good and c in good and c - a == 2 and not any(a < q <= c for q in cuts) and not {a - 1, a, b, c, c + 1} & swing:
            A, Q, C = good[a]["tiles"], good[b]["tiles"], good[c]["tiles"]; d = Q - (A + C) / 2; g = abs(float(np.median(d))); both = np.minimum(np.abs(Q - A), np.abs(Q - C)) * (np.sign(Q - A) == np.sign(Q - C)); k = float(np.sort(both.ravel())[-6:].mean())
            if g > .006: add(b, "flicker (whole picture)", g, .006)
            elif k > .035: add(b, "flicker (part of the picture)", k, .035, False)
    G = {}
    for p in P: G.setdefault(p["what"], []).append(p["frame"])
    rep = dict(ok=not any(p["hard"] for p in P) and not below, frames=len(F), mood=mood, floor="below" if below else "equal or above", below=sorted(below), summary={k: dict(count=len(v), first=v[:8]) for k, v in G.items()}, problems=P, fails=[f"frame {p['frame']}: {p['what']}" for p in P if p["hard"]], redo=sorted({p["frame"] for p in P if p["hard"] and p["frame"] is not None}),
               average={k: round(float(np.mean([s[k] for s in good.values()])), 4) for k in ("mean", "p50", "p99", "sat", "warm", "sharp", "noise", "burnt")} if good else {}, floor_range={k: [round(q, 4) for q in v] for k, v in fl.items()})
    if report: json.dump(rep, open(report, "w"), indent=1)
    if sheet: _sheet(F, P, sheet, track)
    if opening: phone_sheet(F, opening, fps)
    print(f"checked {len(F)} frames in {time.time() - t0:.1f}s: {'OK' if rep['ok'] else 'PROBLEMS'} | floor: {rep['floor']} | " + (", ".join(f"{k} x{v['count']}" for k, v in rep["summary"].items()) or "nothing found"), flush=True); return rep


def phone_sheet(F, dst, fps=24, times=(0, 1, 2, 3)):
    """the first seconds as they look on a phone, without sound. Top row: what a stranger sees. Bottom row: shaded = covered by the app"""
    F = frames_in(F) if isinstance(F, str) else F; pick = [F[min(len(F) - 1, round(t * fps))] for t in times]; im0 = Image.open(pick[0][1]); tall = im0.height > im0.width; W, H = (390, 693) if tall else (390, 219); g = 24; S = Image.new("RGB", ((W + g) * len(times) + g, 2 * (H + 34) + g), (28, 28, 32)); d = ImageDraw.Draw(S)
    for i, (t, (f, p)) in enumerate(zip(times, pick)):
        im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS); x = g + i * (W + g); d.text((x, 6), f"{t} s" + (" (video ends earlier)" if t * fps > len(F) else ""), font=font(17), fill=(255, 255, 255)); S.paste(im, (x, 34)); y = H + 34 + 34; S.paste(im, (x, y))
        if tall:
            o = Image.new("RGBA", (W, H)); e = ImageDraw.Draw(o); e.rectangle((0, 0, W, H * (SAFE["top"] - .02)), fill=(0, 0, 0, 130)); e.rectangle((0, H * SAFE["low"], W, H), fill=(0, 0, 0, 130)); e.rectangle((W * SAFE["buttons"][0], H * SAFE["buttons"][1], W, H * SAFE["low"]), fill=(0, 0, 0, 130)); S.paste(o, (x, y), o)
    S.save(dst, quality=92); return dst


def _sheet(F, P, dst, track=None, n=12):
    """worst frames with their notes and face boxes, for a human look"""
    by = {}
    for p in P: by.setdefault(p["frame"], []).append(p)
    pick = sorted(by, key=lambda f: -sum(2 if q["hard"] else 1 for q in by[f]))[:n] or [F[len(F) * i // min(n, len(F))][0] for i in range(min(n, len(F)))]; D = dict(F); W, H = 640, 400; S = Image.new("RGB", (W * 3, H * -(-len(pick) // 3)), (16, 16, 18)); d = ImageDraw.Draw(S)
    for i, f in enumerate(sorted(q for q in pick if q is not None)):
        x, y = W * (i % 3), H * (i // 3)
        if f in D:
            try: im = Image.open(D[f]).convert("RGB"); k = min(W / im.width, (H - 40) / im.height); im = im.resize((int(im.width * k), int(im.height * k))); S.paste(im, (x, y + 40))
            except Exception: im = None
            if im and track:
                for b in [q.get(str(f)) or (next(iter(q.values())) if len(q) == 1 else None) for q in track["faces"].values()]:
                    if b: d.rectangle([x + b[0] * im.width, y + 40 + b[1] * im.height, x + b[2] * im.width, y + 40 + b[3] * im.height], outline=(90, 240, 120))
        d.text((x + 6, y + 4), f"{f}: " + ", ".join(q["what"] for q in by.get(f, []))[:90], font=font(15), fill=(255, 220, 90) if f in by else (150, 230, 150))
    S.save(dst, quality=90)


if __name__ == "__main__":      # python finish_kit.py check FOLDER [track.json] [mood]   |   python finish_kit.py finish RAW OUT [look]
    a = sys.argv[1:]
    if a[0] == "check": r = check(a[1], a[2] if len(a) > 2 and a[2] != "-" else None, a[3] if len(a) > 3 else "evening", sheet="qc.jpg"); sys.exit(0 if r["ok"] else 1)
    if a[0] == "finish": finish(a[1], a[2], a[3] if len(a) > 3 else "evening")
