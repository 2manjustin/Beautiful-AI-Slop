"""post.py - grade for the beauty versions. grade(src, dst, level): base = E2/grade_a.py exactly; richer / allout = wider warm glow round lamps, soft S-curve, cooler shadows against warm lights, fuller colour, softer corners, very fine grain (all-out only).
  python post.py LEVEL in.png out.png [more pairs]
Order as in the approved grade; skin is protected from the colour push (measured hue window), so faces stay as approved."""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
F = np.float32
K = dict(richer=dict(bloom=.50, wide=.16, knee=.78, s=.12, sat=1.00, cool=.010, lift=.012, vig=.24, grain=0.0), allout=dict(bloom=.60, wide=.30, knee=.74, s=.18, sat=1.06, cool=.018, lift=.014, vig=.30, grain=.007), look=dict(bloom=.62, wide=.22, knee=.76, s=.14, sat=1.02, cool=.012, lift=.016, vig=.26, grain=0.0))
W = np.array([.3, .59, .11], F)


def blur(a, r, q=4):
    h, w = a.shape[:2]; im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).resize((max(2, w // q), max(2, h // q)), Image.BOX).filter(ImageFilter.GaussianBlur(r / q)); return np.asarray(im.resize((w, h), Image.BICUBIC), F) / 255


def skin(a):
    """1 on the figures' skin tones (light orange, medium saturation), 0 on walls, wood, lanterns"""
    m, n = a.max(-1), a.min(-1); s = (m - n) / np.maximum(m, 1e-4); hue = (a[..., 1] - a[..., 2]) / np.maximum(m - n, 1e-4); w = lambda x, c, r: np.clip(1.6 - abs(x - c) / r, 0, 1); return (w(s, .40, .13) * w(hue, .45, .14) * np.clip((m - .5) / .15, 0, 1))[..., None]


def grade(src, dst, level="richer", seed=0):
    if level == "base":
        sys.path.append("C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/E2"); import grade_a; return grade_a.grade(src, dst)
    k = K[level]; a = np.asarray(Image.open(src).convert("RGB"), F) / 255; h, w, _ = a.shape; sk = blur(np.repeat(skin(a), 3, -1), w * .004, 2)[..., :1]; m = a.max(-1, keepdims=True); hi = np.clip((m - k["knee"]) / (1 - k["knee"]), 0, 1) ** 1.3 * a * (1 - .85 * sk); G = np.array([1, .66, .42], F)
    a = a + k["bloom"] * .5 * (blur(hi, w * .010, 2) + blur(hi, w * .035)) * G + k["wide"] * blur(hi, w * .11, 8) * np.array([1, .50, .26], F)      # third, wide ring = the haze of a warm room
    a = np.clip(a * np.array([1.01, 1.0, .99], F), 0, 1); L = (a @ W)[..., None]; c = L + k["s"] * (L - L * L) * (2 * L - 1) * 1.6; a = a * (c / np.maximum(L, 1e-4)); L = (a @ W)[..., None]
    sat = k["sat"] + (.90 - k["sat"]) * sk; a = L + sat * (a - L); d = np.clip(1 - L / .35, 0, 1) ** 1.5; a = a + k["cool"] * d * np.array([-.7, .15, 1.0], F) + k["lift"] * np.clip(1 - a, 0, 1) ** 3 * np.array([1.05, .95, .95], F)
    yy, xx = np.mgrid[0:h, 0:w].astype(F); q = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h * .47) / (h / 2)) ** 2) / 1.414; a = a * (1 - k["vig"] * np.clip((q - .38) / .62, 0, 1) ** 1.6)[..., None]
    if k["grain"]: n = np.random.default_rng(1000 + seed).normal(0, 1, (h, w)).astype(F); L = np.clip(a.mean(-1), 0, 1); a = a + (n * k["grain"] * (.35 + 2.6 * L * (1 - L)))[..., None]
    a = a + (np.random.default_rng(7).random((h, w, 1)).astype(F) - .5) / 255; Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(dst)


if __name__ == "__main__":
    for i in range(2, len(sys.argv), 2): grade(sys.argv[i], sys.argv[i + 1], sys.argv[1]); print("POST", sys.argv[1], sys.argv[i + 1])
