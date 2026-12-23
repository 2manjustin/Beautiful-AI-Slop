"""cmp3.py OUT FRAME APPROVED_DIR BEAUTY_DIR|- LOOK3_DIR GRADE : graded side by side; prints face/lid/table numbers"""
import sys, os; sys.path.insert(0, "."); sys.path.append("C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/E2"); import grade_a, post, post3, numpy as np
from PIL import Image
out, f, a, b, c, g = sys.argv[1:7]; f = int(f); os.makedirs("tmp3", exist_ok=True); L = []
for k, d in (("a", a), ("b", b), ("c", c)):
    if d == "-": continue
    s = f"{d}/still/{f:04d}.png"; o = f"tmp3/{k}.png"; {"a": lambda: grade_a.grade(s, o), "b": lambda: post.grade(s, o, "look"), "c": lambda: post3.grade(s, o, g)}[k](); L.append(Image.open(o).convert("RGB"))
W = Image.new("RGB", (len(L) * 650 - 10, 1147)); [W.paste(i.resize((640, 1138), 3), (n * 650, 0)) for n, i in enumerate(L)]; W.save(out, quality=93)
