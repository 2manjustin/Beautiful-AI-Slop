"""mean RGB of matching patches, target vs ours"""
import os, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); d = len(sys.argv) > 1
Q = {"F1": ("t197.5", dict(gp_cheek=(420, 560), gp_fore=(560, 400), gp_hair=(420, 330), leo_face=(1430, 440), jacket=(1760, 640), pot=(1450, 700), tweed=(230, 780), wall=(100, 560), ceil=(560, 60), column=(1200, 560), table=(850, 1030), booth=(900, 800))),
     "F2": ("t211", dict(nn_cheek=(400, 540), nn_hair=(430, 300), gp_face=(960, 560), leo_side=(1620, 500), jacket=(1720, 760), green=(270, 700), wall=(1310, 230), ceil=(700, 60), table=(700, 930), bao=(900, 830))),
     "F3": ("t44.5", dict(mom_cheek=(300, 440), mei=(900, 590), nn=(1700, 480), apron=(360, 680), wall=(1500, 150), table=(1000, 860), booth=(1150, 640), green=(1700, 700)))}
for f, (t, P) in Q.items():
    a = Image.open(f"{H}/../target/{t}.png").convert("RGB"); p = f"{H}/work/{f}_d.png" if d else f"{H}/{f}.png"
    if not os.path.exists(p): continue
    b = Image.open(p).convert("RGB").resize(a.size)
    for k, (x, y) in P.items(): g = lambda i: i.crop((x - 12, y - 12, x + 12, y + 12)).resize((1, 1), Image.BOX).getpixel((0, 0)); print(f"{f} {k:10s} target {g(a)}  ours {g(b)}")
