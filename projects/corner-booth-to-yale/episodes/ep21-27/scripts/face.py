"""face.py : gives a filmed figure other flat face parts, frame by frame, for a line that was written after filming (Episodes 22 and 23, new openings).
The old parts are painted over with the skin around them; the new mouth follows the loudness of the voice. Nothing else in the picture changes."""
import sys, os, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", H]
from PIL import Image, ImageDraw, ImageFilter
import sound_kit as S
INK, WHITE, DEEP, TONGUE = (20, 13, 12), (226, 207, 198), (30, 9, 9), (158, 42, 32)
lum = lambda a: a.astype(np.float32).mean(2)
def loud(wav, lead, n, start=0.):
    """opening of the mouth, 0 to 1, for n pictures; the voice starts `lead` seconds into the shot"""
    x = np.abs(S.load(wav)).max(1); h = S.SR / 30; o = []
    for k in range(n):
        a = int((k / 30 - lead + start) * S.SR); q = x[max(a, 0):max(a + int(h), 0)]; o.append(float(np.sqrt((q ** 2).mean())) if len(q) else 0.)
    o = np.array(o); o /= np.percentile(o[o > 0], 92) if (o > 0).any() else 1
    o = np.clip(o, 0, 1) ** .7; return np.repeat(o[::2], 2)[:n]      # shapes are held for two pictures, like the filmed ones
def heal(im, mask, box, r=9, bad=None):
    """paints the mask over with the skin around it"""
    x0, y0, x1, y1 = box; a = np.asarray(im.crop(box)).astype(np.float32); m = mask[y0:y1, x0:x1]; known = ~m
    if bad is not None: known &= ~bad[y0:y1, x0:x1]
    o = a.copy(); left = m.copy()
    for q in (r, r * 2, r * 4):
        b = lambda c: np.asarray(Image.fromarray(c.astype(np.float32), "F").filter(ImageFilter.GaussianBlur(q)) if False else Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(q))).astype(np.float32)
        w = b(known * 255.); ok = left & (w > 24)
        for c in range(3): o[..., c][ok] = (b(a[..., c] * known) / np.maximum(w, 1) * 255)[ok]
        left &= ~ok
    f = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)); im.paste(Image.composite(Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)), im.crop(box), f), box[:2])
def grow(m, r): return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))) > 0
class Pen:
    """drawing in face measures: origin o, one unit u pixels, turned by t; four times larger, then scaled down"""
    def __init__(s, im, o, u, t, half=1.8): s.im, s.o, s.u, s.t = im, o, u, t; s.R = int(u * half); s.K = 4; s.L = Image.new("RGBA", (2 * s.R * 4,) * 2, (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.L); s.fx, s.fy = o[0] - int(o[0]), o[1] - int(o[1])
    def p(s, x, y): c, q = math.cos(s.t), math.sin(s.t); return ((s.R + s.fx + s.u * (x * c - y * q)) * 4, (s.R + s.fy + s.u * (x * q + y * c)) * 4)
    def oval(s, x, y, w, h, n=48): return [s.p(x + w * math.cos(a) / 2, y + h * math.sin(a) / 2) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    def fill(s, P, c): s.d.polygon(P, fill=c)
    def line(s, P, w, c=INK, close=False):
        w = max(4, int(w * s.u * 4)); P = P + P[:2] if close else P; s.d.line(P, fill=c, width=w, joint="curve"); [s.d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=c) for x, y in (P[0], P[-1])]
    def done(s): q = s.L.resize((2 * s.R,) * 2, Image.LANCZOS); s.im.paste(q, (int(s.o[0]) - s.R, int(s.o[1]) - s.R), q)
def mouth(p, x, y, k, w=.42, lip=None, frown=.05, t=.035, arch=.03):
    """k 0..1; y is the upper lip line"""
    if k < .16:
        P = [p.p(x + w * .5 * q, y + frown * (q * q)) for q in np.linspace(-1, 1, 15)]
        if lip: p.line([(a, b + t * p.u * 3) for a, b in P[3:-3]], t * .8, lip)
        return p.line(P, t)
    W = w * (.78 + .34 * k); h = w * (.24 + .92 * k); T = [(-.5 + a, -arch * (1.5 + k) * math.sin(a * math.pi)) for a in np.linspace(0, 1, 13)]
    B = [(.5 * math.cos(a) * (1 - .12 * math.sin(a)), math.sin(a)) for a in np.linspace(0, math.pi, 25)][1:-1]; P = [p.p(x + a * W, y + b * W) for a, b in T] + [p.p(x + a * W, y + b * h) for a, b in B]
    if lip: p.line(P, t * 2.3, lip, True)
    p.fill(P, DEEP)
    if k > .4: p.fill([p.p(x + W * .30 * math.cos(a), y + h * .93 - h * .26 * math.sin(a)) for a in np.linspace(0, math.pi, 21)], TONGUE)
    if k > .28: e = min(.20 * h, .1 * w + .02); p.fill([p.p(x + a * W * .92, y + b * W) for a, b in T] + [p.p(x + W * .43, y + e), p.p(x - W * .43, y + e)], WHITE)
    p.line(P, t, INK, True)
def eyes(p, look=(0, 0), wide=1.):
    for s in (-.5, .5):
        O = p.oval(s, 0, .56 * wide, .70 * wide); p.fill(O, WHITE); p.line(O, .035, INK, True); p.fill(p.oval(s + look[0], .02 + look[1], .17, .20), INK); p.fill(p.oval(s + look[0] - .03, -.03 + look[1], .055, .06), WHITE)
        p.line([p.p(s + math.copysign(1, s) * (.30 - .55 * q), -.50 - .24 * math.sin(q * 1.35)) for q in np.linspace(0, 1, 13)], .06)
