"""text_layers.py: headline, counters (HUD) and captions, drawn straight into the pixel boxes of rules.py. One look for every episode."""
import os
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import rules as R
FONTS = [os.environ.get("LEO_FONT", ""), os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../fonts/Inter-ExtraBold.otf"), "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"]
HUDC = dict(cyan="#00E5FF", gold="#FFD400", red="#FF3B30", orange="#FF9A55", green="#4BE37A", pink="#FF86C8", white="#FFFFFF")
rgb = lambda c: tuple(int(HUDC.get(c, c).lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
@lru_cache(256)
def font(size):
    for p in FONTS:
        if p and os.path.exists(p): return ImageFont.truetype(p, size)
    raise SystemExit("STOP: Inter ExtraBold is missing. Set LEO_FONT to Inter-ExtraBold.otf (free, in the episode folders under fonts/)")
def ink(lines, size, stroke, gap=1.12):
    """drawn size of centred lines including the outline: width, height, baselines from the top"""
    f = font(size); B = [f.getbbox(l, anchor="ls", stroke_width=stroke) for l in lines]; step = round(size * gap); up = -B[0][1]
    return max(b[2] - b[0] for b in B), up + step * (len(lines) - 1) + max(0, B[-1][3]), [up + step * i for i in range(len(lines))]
def splits(text, most):
    w = text.split(); out = [[text]]
    if most > 1: out += [[" ".join(w[:i]), " ".join(w[i:])] for i in range(1, len(w))]
    return out
def fit(text, w, h, biggest, stroke, lines=2, one_line_from=0):
    """largest size at which the text fits the box, on one or two lines -> lines, size, outline"""
    best = None
    for L in splits(text, lines):
        lo, hi = 12, biggest
        while lo < hi:
            m = (lo + hi + 1) // 2; iw, ih, _ = ink(L, m, stroke(m)); lo, hi = (m, hi) if iw <= w and ih <= h else (lo, m - 1)
        if len(L) == 1 and one_line_from and lo >= one_line_from: return L, lo, stroke(lo)
        if best is None or lo > best[1]: best = (L, lo, stroke(lo))
    return best
@lru_cache(256)
def words(text, box, colors, biggest, stroke_px, one_line_from=0, lines=2):
    """text in the middle of a pixel box, black outline and a soft shadow that also stays inside -> picture, left, top"""
    m = 6; x0, y0, x1, y1 = box; st = lambda s: stroke_px; L, size, sw = fit(text, x1 - x0 - 2 * m, y1 - y0 - 2 * m, biggest, st, lines, one_line_from); iw, ih, base = ink(L, size, sw); W, H = iw + 2 * m, ih + 2 * m; f = font(size)
    sh = Image.new("L", (W, H)); im = Image.new("RGBA", (W, H)); a, b = ImageDraw.Draw(sh), ImageDraw.Draw(im)
    for l, y in zip(L, base): a.text((W / 2 + 2, m + y + 3), l, font=f, anchor="ms", fill=210, stroke_width=sw)
    s = Image.new("RGBA", (W, H), (0, 0, 0, 255)); s.putalpha(sh.filter(ImageFilter.GaussianBlur(3)))
    for i, (l, y) in enumerate(zip(L, base)): b.text((W / 2, m + y), l, font=f, anchor="ms", fill=rgb(colors[min(i, len(colors) - 1)]) + (255,), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    return Image.alpha_composite(s, im), round((x0 + x1 - W) / 2), round((y0 + y1 - H) / 2)
def caption(q): return words(q["text"], tuple(q.get("box") or R.CAPTION), (q["color"],), 100, 9, 74)
def headline(text): return words(text, R.HEADLINE, ("#FFFFFF", "#FFD400"), 108, 9)
@lru_cache(128)
def pill(title, color, row, bar=None, left=None):
    """counter in its row, right edge at x 1000 (left=x: that left edge instead)"""
    y0, y1 = row; h = y1 - y0; warn = "\u26a0" in title; title = " ".join(title.replace("\u26a0", "").replace("\ufe0f", "").split()) + (" \u26a0" if warn else ""); c = rgb(color); size = round(h * .60); most = R.HUD_X[1] - R.HUD_X[0]
    while font(size).getlength(title) + h * .9 > most: size -= 1
    f = font(size); w = round(f.getlength(title) + h * .9); im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), h // 3, fill=(10, 14, 24, 226), outline=c + (255,), width=4)
    if bar is not None: d.rounded_rectangle((h * .4, h - 11, h * .4 + (w - h * .8) * max(.02, min(1, bar)), h - 7), 2, fill=c + (255,))
    b = f.getbbox("H0%", anchor="ls"); d.text((w / 2, (h - b[1] - b[3]) / 2 - (3 if bar is not None else 0)), title, font=f, anchor="ms", fill=tuple(min(255, int(v * .75 + 64)) for v in c) + (255,)); return im, R.HUD_X[1] - w if left is None else left, y0
def huds(items, t, head):
    """every counter that shows at film second t -> [(picture, x, y, item)]. Two at once: one right, one left; too wide for that: under each other"""
    row = R.HUD_Y_HEADLINE if head and t < R.HEADLINE_TO else R.HUD_Y; out = []
    for p in [p for p in items if p["t0"] <= t < p["t1"]][:2]:
        v = p.get("bar"); L = pill(p["title"], p.get("color", "cyan"), row, v)
        if out:
            if out[0][1] - R.HUD_X[0] - L[0].width >= 20: L = pill(p["title"], p.get("color", "cyan"), row, v, R.HUD_X[0])
            else: L = pill(p["title"], p.get("color", "cyan"), (row[1] + 10, row[1] + 10 + row[1] - row[0]), v)
        out.append((*L, p))
    return out
def pop(L, x, y, age):
    """captions pop in over 0.1 s and never grow past their place"""
    k = min(1., .80 + 2. * age)
    if k >= 1: return L, x, y
    q = L.resize((max(1, round(L.width * k)), max(1, round(L.height * k))), Image.BICUBIC); return q, x + (L.width - q.width) // 2, y + (L.height - q.height) // 2
def box(L, x, y, seen=24): b = L.getchannel("A").point(lambda v: 255 * (v > seen)).getbbox(); return x + b[0], y + b[1], x + b[2], y + b[3]
def self_place(g, im): w = round(R.W * g["w"]); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); return im, round(g["xy"][0] * R.W - w / 2), round(g["xy"][1] * R.H - im.height / 2)
@lru_cache(16)
def _pic(file, w, xy): return self_place(dict(w=w, xy=xy), Image.open(file).convert("RGBA"))
def graphic(g): return _pic(g["file"], g["w"], tuple(g["xy"]))
