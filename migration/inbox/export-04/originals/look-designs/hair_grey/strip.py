"""strip.py - strip.jpg: original crop | same frame region in D's scene with our hair. Renders come from strip.sh (shot.py)."""
from PIL import Image, ImageDraw
import os
H = os.path.dirname(os.path.abspath(__file__)); W = 560; J = [l.split() for l in open(H + "/strip.txt")]; o = Image.new("RGB", (W * len(J), W * 2), (20, 20, 20)); d = ImageDraw.Draw(o); T = {"F1": "t197.5", "F2": "t211", "F3": "t44.5"}
for i, (n, sh, b) in enumerate(J):
    b = [int(v) for v in b.split(",")]
    for r, m in enumerate((Image.open(f"{H}/../target/{T[sh]}.png").convert("RGB").crop(b), Image.open(f"{H}/work/s_{n}.png").convert("RGB"))): o.paste(m.resize((W, W), 3), (i * W, r * W))
    d.text((i * W + 6, 4), "ORIGINAL " + n, fill="yellow", font_size=20); d.text((i * W + 6, W + 4), "OURS " + n, fill="yellow", font_size=20)
o.save(H + "/strip.jpg", quality=92)
