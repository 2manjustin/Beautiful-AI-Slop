import sys, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); d = len(sys.argv) > 1 and sys.argv[1] == "draft"; S = Image.new("RGB", (2880, 1080))
for i, (n, t) in enumerate((("F1", "t197.5"), ("F2", "t211"), ("F3", "t44.5"))):
    S.paste(Image.open(f"{H}/../target/{t}.png").convert("RGB").resize((960, 540), 3), (i * 960, 0)); p = f"{H}/work/{n}_d.png" if d else f"{H}/{n}.png"
    if os.path.exists(p): S.paste(Image.open(p).convert("RGB").resize((960, 540), 3), (i * 960, 540))
S.save(f"{H}/work/cmp_d.png" if d else f"{H}/compare.jpg", quality=92)
