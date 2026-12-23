"""Texture images for the 3D scene (poster, night city, wall art)."""
import os, random
from PIL import Image
import render as R

os.makedirs("tex", exist_ok=True)

# Poster: reuse the 2D design, unrotated, on an opaque card
k = 6
pw, ph = 180, 172
im = Image.new("RGB", (pw * k, ph * k), (246, 234, 204)); p = R.P(im, k)
p.rect((0, 0, pw, ph), fill=(246, 234, 204), outline=(168, 30, 30), w=6)
p.rect((6, 6, pw - 6, 34), fill=(168, 30, 30))
p.text((pw / 2, 21), "GRAND PRIZE", R.F("arialbd.ttf", 16 * k), (255, 240, 200), "mm")
p.text((pw / 2, 64), "CHEF", R.F("impact.ttf", 54 * k), (150, 24, 24), "mm")
p.text((pw / 2, 104), "CHAMPIONSHIP", R.COND(26 * k), (40, 30, 30), "mm")
cx = pw / 2
p.ell((cx - 34, 120, cx - 14, 142), outline=R.GOLD, w=5)
p.ell((cx + 14, 120, cx + 34, 142), outline=R.GOLD, w=5)
p.poly([(cx - 24, 116), (cx + 24, 116), (cx + 14, 146), (cx - 14, 146)], fill=R.GOLD)
p.rect((cx - 5, 146, cx + 5, 156), fill=R.GOLD)
p.rect((cx - 18, 156, cx + 18, 164), fill=(190, 140, 40))
im.save("tex/poster.png")

# Night city seen through the windows
cw, ch = 600, 500
im = Image.new("RGB", (cw, ch)); p = R.P(im, 1)
for y in range(ch):
    f = y / ch
    p.rect((0, y, cw, y + 1), fill=(int(14 + 20 * f), int(20 + 24 * f), int(52 + 40 * f)))
rng = random.Random(5)
for layer, col in [(0, (30, 36, 70)), (1, (16, 20, 44))]:
    x = -10
    while x < cw:
        bw = rng.randint(40, 90); bh = rng.randint(150, 420) - layer * 60
        p.rect((x, ch - bh, x + bw, ch), fill=col)
        if layer:
            for wy in range(ch - bh + 12, ch - 8, 20):
                for wx in range(x + 6, x + bw - 8, 15):
                    if rng.random() < .45:
                        p.rect((wx, wy, wx + 7, wy + 10),
                               fill=rng.choice([(255, 205, 120), (255, 175, 90), (170, 210, 255)]))
        x += bw + rng.randint(0, 10)
im.save("tex/city.png")

# Wall art
im = Image.new("RGB", (400, 420), (214, 186, 136)); p = R.P(im, 1)
p.ell((230, 60, 330, 160), fill=(200, 60, 40))
p.poly([(0, 420), (120, 170), (240, 420)], fill=(120, 90, 70))
p.poly([(170, 420), (290, 220), (400, 340), (400, 420)], fill=(90, 70, 60))
im.save("tex/art.png")
print("textures ok")
