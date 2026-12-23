"""flickm.py DIR : flicker with a moving camera.  Every frame is compared with the mean of its two neighbours after both are shifted onto it (camera push), in 16x9 tiles; prints how big the unexplained change is in still parts and which frames stand out"""
import sys, glob, numpy as np
from PIL import Image

F = sorted(glob.glob(sys.argv[1] + "/*.png")); L = lambda p: np.asarray(Image.open(p).convert("L").resize((540, 960), Image.BOX)).astype(np.float32); A = [L(F[0]), L(F[1])]; T = []
for k in range(2, len(F)):
    c = L(F[k]); a, b = A; d = ((a + c) / 2 - b).reshape(240, 4, 135, 4).mean((1, 3)); T.append(np.abs(d).reshape(16, 15, 9, 15).mean((1, 3))); A = [b, c]
T = np.stack(T); md = np.median(T, 0); print("median change per tile (levels): quiet half %.3f, busiest %.3f" % (np.sort(md.ravel())[:72].mean(), md.max())); g = np.sort(T.reshape(len(T), -1), 1)[:, :100].mean(1); print("whole picture: median %.3f, worst frame %.3f (f%d)" % (np.median(g), g.max(), g.argmax() + 2)); q = np.argwhere(T > np.maximum(md * 6, .8)); print("tiles that stand out:", len(q), sorted({(int(f) + 2) for f, y, x in q})[:40])
print("tiles that stand out per place (rows top to bottom, 16x9):"); [print(" ".join(f"{int(((q[:, 1] == y) & (q[:, 2] == x)).sum()):3d}" for x in range(9))) for y in range(16)]
