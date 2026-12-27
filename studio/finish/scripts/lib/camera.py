"""camera.py: the camera moves that are added after filming. Slow push on every shot, snap-zoom on punchlines, short shake on impacts."""
import math
from PIL import Image
import rules as R
PUSH, SNAP, SNAP_T, SHAKE_T, SHAKE_PX = (.03, .06), .13, .18, .15, 12
def plan(E):
    """moves of every shot in shot seconds. "camera": false in a shot switches them off except its own "snap", "snap": [..] sets own moments (times as everywhere), "focus": [x, y] what the zoom aims at"""
    out = {c["id"]: dict(push=min(PUSH[1], max(PUSH[0], .025 * c["length"])), snap=[], shake=[], focus=c.get("focus", (.5, .42)), length=c["length"], own=c.get("camera") is False, asked=bool(c.get("snap"))) for c in E.shots}
    def at(t, k):
        for c in E.shots:
            if c["start"] - 1e-3 <= t < c["start"] + c["length"] - 1e-3: out[c["id"]][k].append(round(t - c["start"], 4))
    for s in E.d["sfx"]:
        t = E.t(s["at"])
        if s["sound"] in R.IMPACT and s.get("shake", True): at(t, "shake")
        if s["sound"] == "vine_boom" and s.get("snap", True): at(t, "snap")
    for c in E.shots:
        if "snap" in c: out[c["id"]]["snap"] = []
        for x in c.get("snap", []): at(E.t(x), "snap")
    for m in out.values(): m["snap"] = sorted(m["snap"])[:1]
    return out
def state(m, t):
    """zoom and shift in pixels at shot second t"""
    if m["own"] and not m["asked"]: return 1., 0., 0.
    if m["own"]: m = dict(m, push=0, shake=[])      # a shot with its own moves gets only the snap that its table asks for
    z = 1 + m["push"] * min(1, t / max(.1, m["length"]))
    for a in m["snap"]:
        u = max(0, min(1, (t - a) / SNAP_T)); z *= 1 + SNAP * (1 - (1 - u) ** 3)
    dx = dy = 0.
    if m["shake"]: z = max(z * 1.0, 1.024 + .4 * (z - 1))      # room for the shake, for the whole shot, so nothing jumps
    for a in m["shake"]:
        u = t - a
        if 0 <= u < SHAKE_T: k = SHAKE_PX * (1 - u / SHAKE_T); dx += k * math.cos(2 * math.pi * 13 * u); dy += k * .8 * math.sin(2 * math.pi * 11 * u + 1.2)
    return z, dx, dy
def apply(im, m, t):
    z, dx, dy = state(m, t)
    if z < 1.0005: return im
    w, h = im.size; k = w / R.W; cw, ch = w / z, h / z; fx, fy = m["focus"]; x = min(max(0, (w - cw) * fx + dx * k), w - cw); y = min(max(0, (h - ch) * fy + dy * k), h - ch)
    return im.resize((w, h), Image.BICUBIC, box=(x, y, x + cw, y + ch))
def cool(src):
    """school pictures are cool blue-gray against the warm restaurant: gain per colour for the whole shot, measured on its first picture; a picture that is cool already stays as it is"""
    r, g, b = Image.open(src).convert("RGB").resize((27, 48), Image.BOX).resize((1, 1), Image.BOX).getpixel((0, 0)); k = max(1., min(1.55, (r / max(1, b)) / R.SCHOOL_RB)) ** .5
    return None if k < 1.02 else (1 / k ** .9, 1., k ** .9)
def tone(im, g):
    if not g: return im
    im = im.point([min(255, round(v * q)) for q in g for v in range(256)]); return Image.blend(im, im.convert("L").convert("RGB"), .14)
