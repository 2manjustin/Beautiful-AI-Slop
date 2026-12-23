"""qa_sheet.py EP SHOT [n=6] -> final/qa/EP_sNN.jpg : n evenly spaced frames (640x360, frame numbers) + flicker stat."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

R = "C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/final"; OUT = "C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/final_B"
ep, shot = sys.argv[1], int(sys.argv[2])
n = int(sys.argv[3]) if len(sys.argv) > 3 else 6
d = os.path.join(R, ep, "shots", f"s{shot:02d}")
fr = sorted(f for f in os.listdir(d) if f.endswith(".png"))
idx = [round(k * (len(fr) - 1) / (n - 1)) for k in range(n)]
font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)
cols = 3
sheet = Image.new("RGB", (640 * cols, 360 * ((n + cols - 1) // cols)), (20, 20, 20))
for k, j in enumerate(idx):
    im = Image.open(os.path.join(d, fr[j])).convert("RGB").resize((640, 360), Image.LANCZOS)
    ImageDraw.Draw(im).text((8, 6), f"{ep} s{shot:02d} f{j + 1}/{len(fr)}", font=font, fill=(255, 255, 0))
    sheet.paste(im, ((k % cols) * 640, (k // cols) * 360))
# flicker: mean abs diff between consecutive frames in the static background (top 15% band), worst pair
prev, worst = None, (0, 0)
for j, f in enumerate(fr[::2]):
    a = np.asarray(Image.open(os.path.join(d, f)).convert("L").resize((480, 270)), np.float32)[:40]
    if prev is not None:
        v = float(np.abs(a - prev).mean())
        worst = max(worst, (v, j * 2 + 1))
    prev = a
os.makedirs(os.path.join(OUT, "qa"), exist_ok=True)
out = os.path.join(OUT, "qa", f"{ep}_s{shot:02d}.jpg")
sheet.save(out, quality=88)
print(out, "frames", len(fr), "worst top-band diff %.2f at f%d" % worst)
