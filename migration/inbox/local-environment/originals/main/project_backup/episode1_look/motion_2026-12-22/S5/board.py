"""python board.py stills|quick story_folder : every still beside the user's floor pictures -> boards/<shot>.jpg and boards_<mode>.jpg (contact sheet)"""
import json, os, sys, glob
from PIL import Image, ImageDraw
Q = "C:/Users/justi/OneDrive/Desktop/AI slop for claude/quality_benchmark"; tag, D = sys.argv[1], sys.argv[2]; want = sys.argv[3].split(",") if len(sys.argv) > 3 else None
P = json.load(open(f"{D}/plan.json")); H = 960; os.makedirs(f"{D}/boards", exist_ok=True); fl = [Image.open(f"{Q}/floor_{n}.png").convert("RGB") for n in ("F1", "F3")]; fl = [i.resize((int(i.width * H / 2 / i.height), H // 2), Image.LANCZOS) for i in fl]; T = []
for s in P["shots"]:
    g = glob.glob(f"{D}/shots/{s.get('key')}/{tag}/*.png")
    if not g or want and s["id"] not in want: continue
    a = Image.open(g[0]).convert("RGB"); a = a.resize((int(a.width * H / a.height), H), Image.LANCZOS); B = Image.new("RGB", (a.width + fl[0].width + 6, H)); B.paste(a, (0, 0)); [B.paste(f, (a.width + 6, k * H // 2)) for k, f in enumerate(fl)]; B.save(f"{D}/boards/{s['id']}.jpg", quality=92); T.append((s["id"], a))
if T:
    n = min(6, len(T)); w = T[0][1].width; C = Image.new("RGB", (n * (w + 4), -(-len(T) // n) * (H + 4)))
    for k, (i, a) in enumerate(T): x, y = k % n * (w + 4), k // n * (H + 4); C.paste(a, (x, y)); ImageDraw.Draw(C).text((x + 8, y + 6), i, fill="white", stroke_width=2, stroke_fill="black", font_size=26)
    C.save(f"{D}/raw_{tag}.jpg", quality=90); print(len(T), C.size)
