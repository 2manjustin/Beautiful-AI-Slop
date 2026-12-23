#!/usr/bin/env python3
"""Build per-character face decal atlases (expressions, blinks, mouth shapes / visemes).

Faces are 2-D decals projected on the rigid head front, exactly like the reference
figures' printed faces. Expressions only move/reshape the EXISTING features
(eyes, brows, mouth); positions, sizes and colours come from canon/characters.json,
so identity cannot drift.

Outputs  assets/characters/<ID>/face/upper_atlas.png  (eyes+brows+wrinkles, per expression; row 2 = blink)
         assets/characters/<ID>/face/mouth_atlas.png  (expression mouths + Rhubarb visemes A-H,X)
         assets/characters/<ID>/face/atlas_index.json (cell lookup used by engine/face.py)
usage:   python3 scripts/build_face_atlas.py [CHAR_ID ...]
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELL = 512          # final cell size
SS = 2              # supersampling
EXPRESSIONS = ["neutral", "happy", "excited", "sad", "worried", "angry", "frustrated", "surprised",
               "disappointed", "confused", "embarrassed", "determined", "exhausted", "proud",
               "crying", "laughing", "talking", "thinking", "listening"]
VISEMES = ["X", "A", "B", "C", "D", "E", "F", "G", "H"]   # Rhubarb Lip Sync mouth set

# expression -> (eye_shape, brow_inner_dy, brow_outer_dy, brow_tilt_extra, mouth)
#  eye shapes: open, wide, happy(^), closed(-), half(sleepy), squint, look_up
#  brow dy is in units of head height (negative = up)
EXPR = {
    "neutral":      ("open", 0.0, 0.0, "smile_small"),
    "happy":        ("happy", -0.02, -0.01, "smile_open"),
    "excited":      ("wide", -0.05, -0.03, "grin_open"),
    "sad":          ("open", -0.04, 0.03, "frown"),
    "worried":      ("open", -0.05, 0.02, "wavy"),
    "angry":        ("squint", 0.04, -0.03, "frown_tight"),
    "frustrated":   ("squint", 0.03, -0.01, "grit"),
    "surprised":    ("wide", -0.07, -0.06, "o_open"),
    "disappointed": ("half", -0.02, 0.03, "flat_down"),
    "confused":     ("open", -0.06, 0.02, "side_twist"),   # asymmetric brows handled below
    "embarrassed":  ("happy", -0.03, 0.01, "small_wavy"),
    "determined":   ("squint", 0.03, -0.02, "flat"),
    "exhausted":    ("half", 0.0, 0.03, "flat_open"),
    "proud":        ("happy", -0.01, -0.02, "smile_closed_wide"),
    "crying":       ("closed_tears", -0.05, 0.03, "cry_open"),
    "laughing":     ("happy", -0.04, -0.02, "laugh_open"),
    "talking":      ("open", -0.01, -0.01, "talk_mid"),
    "thinking":     ("look_up", -0.03, 0.0, "side_twist"),
    "listening":    ("open", -0.02, 0.0, "smile_small"),
}


def hexrgb(h, a=255):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


class Painter:
    def __init__(self, spec):
        self.S = CELL * SS
        self.spec = spec
        self.f = spec["face"]; self.p = spec["palette"]

    def new(self):
        im = Image.new("RGBA", (self.S, self.S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

    def X(self, u): return u * self.S
    # face-space coordinates: u in [0,1] across head width, v in [0,1] head_top->chin

    def line(self, d, pts, w, col):
        P = [(self.X(u), self.X(v)) for u, v in pts]
        d.line(P, fill=col, width=int(w * self.S), joint="curve")
        r = w * self.S / 2
        for x, y in (P[0], P[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def curve(self, d, x0, x1, y, bend, w, col, n=24, tilt=0.0):
        pts = []
        for i in range(n + 1):
            t = i / n; x = x0 + (x1 - x0) * t
            pts.append((x, y + bend * (1 - (2 * t - 1) ** 2) + tilt * (t - 0.5)))
        self.line(d, pts, w, col)

    # ---------------- upper face ----------------
    def upper(self, expr, blink=False):
        im, d = self.new(); f = self.f
        eye_col = hexrgb(self.p["eye"]); brow_col = hexrgb(self.p["brow"])
        shape, bin_, bout, _ = EXPR[expr]
        if blink and shape not in ("closed_tears", "happy"): shape = "closed"
        ew, eh, ey = f["eye_w"], f["eye_h"], f["eye_y"]
        look = (0.0, -0.025) if shape == "look_up" else (0.0, 0.0)
        for side in (-1, 1):
            cx = 0.5 + side * f["eye_dx"] + look[0]; cy = ey + look[1]
            if shape in ("open", "look_up", "wide", "squint", "half"):
                h = eh * {"open": 1, "look_up": 1, "wide": 1.18, "squint": 0.62, "half": 0.55}[shape]
                w = ew * (1.12 if shape == "wide" else 1)
                top = cy - h / 2 + (eh * 0.35 if shape == "half" else 0)
                d.ellipse([self.X(cx - w / 2), self.X(top), self.X(cx + w / 2), self.X(cy + h / 2)], fill=eye_col)
                if shape == "half":   # heavy lid line
                    self.line(d, [(cx - w * 0.7, top + 0.005), (cx + w * 0.7, top + 0.005)], 0.018, eye_col)
                # specular highlight (upper outer)
                hr = w * 0.22
                hx, hy = cx + w * 0.12, cy - h * 0.18
                d.ellipse([self.X(hx - hr), self.X(hy - hr), self.X(hx + hr), self.X(hy + hr)], fill=(255, 255, 255, 235))
                if f["lashes"]:
                    ox = cx + side * w * 0.45
                    self.line(d, [(ox, cy - h * 0.25), (ox + side * w * 0.45, cy - h * 0.5)], 0.012, eye_col)
                    self.line(d, [(ox - side * w * 0.05, cy - h * 0.42), (ox + side * w * 0.25, cy - h * 0.72)], 0.010, eye_col)
            elif shape == "happy":
                self.curve(d, cx - ew * 0.75, cx + ew * 0.75, cy + eh * 0.1, -eh * 0.55, 0.022, eye_col)
            elif shape in ("closed", "closed_tears"):
                self.curve(d, cx - ew * 0.75, cx + ew * 0.75, cy + eh * 0.05, eh * 0.25, 0.02, eye_col)
                if shape == "closed_tears":
                    tc = (120, 190, 240, 220)
                    d.polygon([(self.X(cx - ew * 0.15), self.X(cy + eh * 0.3)), (self.X(cx + ew * 0.15), self.X(cy + eh * 0.3)),
                               (self.X(cx + ew * 0.05), self.X(cy + eh * 1.6)), (self.X(cx - ew * 0.05), self.X(cy + eh * 1.6))], fill=tc)
            # brows
            by = f["brow_y"]
            inner = (0.5 + side * (f["eye_dx"] - ew * 0.75), by + bin_)
            outer = (0.5 + side * (f["eye_dx"] + ew * 0.95), by + bout)
            if expr == "confused" and side == 1: inner, outer = (inner[0], by + 0.02), (outer[0], by + 0.01)
            style = f["brow_style"]
            if style == "thick_dark_straight":
                self.line(d, [inner, outer], 0.04, brow_col)
            elif style == "thin_arched":
                mid = ((inner[0] + outer[0]) / 2, min(inner[1], outer[1]) - 0.018)
                self.line(d, [inner, mid, outer], 0.016, brow_col)
            elif style == "thin_grey":
                mid = ((inner[0] + outer[0]) / 2, min(inner[1], outer[1]) - 0.012)
                self.line(d, [inner, mid, outer], 0.018, brow_col)
            elif style == "bushy_white":
                mid = ((inner[0] + outer[0]) / 2, min(inner[1], outer[1]) - 0.02)
                self.line(d, [inner, mid, outer], 0.058, (150, 140, 135, 255))   # soft outline
                self.line(d, [inner, mid, outer], 0.046, brow_col)
        if f["wrinkles"]:
            wc = (190, 120, 90, 120)
            for side in (-1, 1):   # crow's feet + cheek lines
                cx = 0.5 + side * (f["eye_dx"] + ew * 1.1)
                for k in (-1, 0, 1):
                    self.line(d, [(cx, ey + k * 0.025), (cx + side * 0.04, ey + k * 0.04)], 0.008, wc)
                self.curve(d, 0.5 + side * 0.20, 0.5 + side * 0.25, ey + 0.17, 0.02, 0.008, wc)
        if f["blush"] or expr == "embarrassed":
            a = 150 if expr == "embarrassed" else 70
            blush = Image.new("RGBA", im.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(blush)
            for side in (-1, 1):
                cx = 0.5 + side * (f["eye_dx"] + 0.06); cy = ey + 0.15
                bd.ellipse([self.X(cx - 0.06), self.X(cy - 0.035), self.X(cx + 0.06), self.X(cy + 0.035)], fill=(235, 120, 110, a))
            blush = blush.filter(ImageFilter.GaussianBlur(self.S * 0.02))
            im = Image.alpha_composite(blush, im)
        return im

    # ---------------- mouth ----------------
    def mouth(self, kind):
        im, d = self.new(); f = self.f
        col = hexrgb(self.p["mouth"]); dark = (60, 20, 20, 255); tongue = (215, 100, 100, 255); teeth = (255, 255, 255, 255)
        mx, my, mw = 0.5, f["mouth_y"], f["mouth_w"]
        lw = 0.016
        lip = hexrgb(f["lip_color"]) if f["lip_color"] else None

        def open_shape(w, h, y_off=0.0, smile=0.0, show_teeth=True, show_tongue=True):
            x0, x1 = mx - w / 2, mx + w / 2; y0 = my - h * 0.3 + y_off; y1 = my + h * 0.7 + y_off
            pts = []
            n = 28
            for i in range(n + 1):   # upper edge (slight smile)
                t = i / n; pts.append((x0 + (x1 - x0) * t, y0 + smile * 0.012 * (1 - (2 * t - 1) ** 2)))
            for i in range(n + 1):   # lower edge (curve down)
                t = 1 - i / n; pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * (1 - (2 * t - 1) ** 2) ** 0.8 + 0.004))
            P = [(self.X(u), self.X(v)) for u, v in pts]
            d.polygon(P, fill=dark)
            if show_teeth:
                d.rectangle([self.X(x0 + w * 0.12), self.X(y0), self.X(x1 - w * 0.12), self.X(y0 + h * 0.22)], fill=teeth)
            if show_tongue and h > 0.04:
                d.ellipse([self.X(mx - w * 0.28), self.X(y1 - h * 0.45), self.X(mx + w * 0.28), self.X(y1 + h * 0.1)], fill=tongue)
            # re-trace the outline so teeth/tongue stay inside
            mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).polygon(P, fill=255)
            return mask

        def finish(mask=None):
            nonlocal im
            if mask is not None:
                clipped = Image.new("RGBA", im.size, (0, 0, 0, 0)); clipped.paste(im, (0, 0), mask); im = clipped
                if lip:
                    ring = mask.filter(ImageFilter.MaxFilter(9)); edge = Image.new("RGBA", im.size, lip); out = Image.new("RGBA", im.size, (0, 0, 0, 0))
                    out.paste(edge, (0, 0), ring); im = Image.alpha_composite(out, im)
            return im

        k = kind
        if k in ("smile_small", "X", "listening"):
            self.curve(d, mx - mw * 0.45, mx + mw * 0.45, my, mw * 0.28, lw, col); return finish()
        if k == "smile_closed_wide":
            self.curve(d, mx - mw * 0.6, mx + mw * 0.6, my, mw * 0.35, lw * 1.1, col); return finish()
        if k == "frown":
            self.curve(d, mx - mw * 0.4, mx + mw * 0.4, my + 0.02, -mw * 0.3, lw, col); return finish()
        if k == "frown_tight":
            self.curve(d, mx - mw * 0.35, mx + mw * 0.35, my + 0.015, -mw * 0.2, lw * 1.2, col); return finish()
        if k == "flat":
            self.line(d, [(mx - mw * 0.35, my), (mx + mw * 0.35, my)], lw, col); return finish()
        if k == "flat_down":
            self.curve(d, mx - mw * 0.35, mx + mw * 0.35, my + 0.01, -mw * 0.12, lw, col); return finish()
        if k in ("wavy", "small_wavy"):
            s = 0.6 if k == "wavy" else 0.45
            pts = [(mx - mw * s + mw * 2 * s * i / 24, my + 0.012 * math.sin(i / 24 * math.pi * 3)) for i in range(25)]
            self.line(d, pts, lw, col); return finish()
        if k == "side_twist":
            self.curve(d, mx - mw * 0.3, mx + mw * 0.4, my, mw * 0.08, lw, col, tilt=-0.03); return finish()
        if k == "grit":
            m = open_shape(mw * 0.8, 0.045, show_tongue=False)
            d.rectangle([self.X(mx - mw * 0.32), self.X(my - 0.01), self.X(mx + mw * 0.32), self.X(my + 0.02)], fill=teeth)
            return finish(m)
        if k == "A":   # M B P closed, lips pressed
            self.line(d, [(mx - mw * 0.32, my), (mx + mw * 0.32, my)], lw * 1.3, col); return finish()
        if k == "B": return finish(open_shape(mw * 0.62, 0.03, show_tongue=False))
        if k in ("C", "talk_mid"): return finish(open_shape(mw * 0.7, 0.06))
        if k == "D": return finish(open_shape(mw * 0.8, 0.1))
        if k in ("smile_open",): return finish(open_shape(mw * 0.85, 0.07, smile=1))
        if k in ("grin_open", "laugh_open"): return finish(open_shape(mw * 1.05, 0.11 if k == "laugh_open" else 0.09, smile=1))
        if k == "flat_open": return finish(open_shape(mw * 0.5, 0.035, show_teeth=False))
        if k == "cry_open":
            m = open_shape(mw * 0.8, 0.07, y_off=0.01, show_teeth=False)
            return finish(m)
        if k in ("E", "o_open"):
            h = 0.085 if k == "o_open" else 0.07; w = mw * 0.42
            d.ellipse([self.X(mx - w / 2), self.X(my - h * 0.3), self.X(mx + w / 2), self.X(my + h * 0.7)], fill=dark)
            d.ellipse([self.X(mx - w * 0.3), self.X(my + h * 0.25), self.X(mx + w * 0.3), self.X(my + h * 0.7)], fill=tongue)
            m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse([self.X(mx - w / 2), self.X(my - h * 0.3), self.X(mx + w / 2), self.X(my + h * 0.7)], fill=255)
            return finish(m)
        if k == "F":   # oo / w pucker
            w = mw * 0.26; h = 0.04
            d.ellipse([self.X(mx - w / 2), self.X(my - h / 2), self.X(mx + w / 2), self.X(my + h / 2)], fill=dark)
            m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse([self.X(mx - w / 2), self.X(my - h / 2), self.X(mx + w / 2), self.X(my + h / 2)], fill=255)
            return finish(m)
        if k == "G":   # f / v: upper teeth on lower lip
            m = open_shape(mw * 0.6, 0.035, show_tongue=False)
            d.rectangle([self.X(mx - mw * 0.22), self.X(my - 0.012), self.X(mx + mw * 0.22), self.X(my + 0.012)], fill=teeth)
            return finish(m)
        if k == "H":   # L: tongue up
            m = open_shape(mw * 0.7, 0.07, show_tongue=False)
            d.ellipse([self.X(mx - mw * 0.18), self.X(my - 0.01), self.X(mx + mw * 0.18), self.X(my + 0.04)], fill=tongue)
            return finish(m)
        raise ValueError(k)


def build(cid, spec):
    out = os.path.join(ROOT, "assets", "characters", cid, "face"); os.makedirs(out, exist_ok=True)
    P = Painter(spec)
    cols = 8
    # upper atlas: rows 0..2 = expressions (open), rows 3..5 = blink versions
    n = len(EXPRESSIONS); rows_e = math.ceil(n / cols)
    up = Image.new("RGBA", (cols * CELL, rows_e * 2 * CELL), (0, 0, 0, 0))
    idx = {"cell": CELL, "cols": cols, "upper_rows": rows_e * 2, "upper": {}, "upper_blink": {}, "mouth": {}}
    for i, e in enumerate(EXPRESSIONS):
        for blink in (False, True):
            r = i // cols + (rows_e if blink else 0); c = i % cols
            up.paste(P.upper(e, blink).resize((CELL, CELL), Image.LANCZOS), (c * CELL, r * CELL))
            idx["upper_blink" if blink else "upper"][e] = [c, r]
    up.save(os.path.join(out, "upper_atlas.png"))
    mouths = [("expr:" + e, EXPR[e][3]) for e in EXPRESSIONS] + [("viseme:" + v, v) for v in VISEMES]
    rows_m = math.ceil(len(mouths) / cols)
    mo = Image.new("RGBA", (cols * CELL, rows_m * CELL), (0, 0, 0, 0))
    for i, (key, kind) in enumerate(mouths):
        c, r = i % cols, i // cols
        mo.paste(P.mouth(kind).resize((CELL, CELL), Image.LANCZOS), (c * CELL, r * CELL)); idx["mouth"][key] = [c, r]
    idx["mouth_rows"] = rows_m
    mo.save(os.path.join(out, "mouth_atlas.png"))
    json.dump(idx, open(os.path.join(out, "atlas_index.json"), "w"), indent=1)
    print(cid, "atlas ok", up.size, mo.size)


if __name__ == "__main__":
    canon = json.load(open(os.path.join(ROOT, "canon", "characters.json")))
    ids = sys.argv[1:] or list(canon["characters"])
    for cid in ids: build(cid, canon["characters"][cid])
