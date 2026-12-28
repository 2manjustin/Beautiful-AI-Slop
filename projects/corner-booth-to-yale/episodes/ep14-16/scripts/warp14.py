"""warp14.py SRC_DIR OUT_DIR [amount] : Episode 14, shot b3. The wood walls of the booth wave and melt like Jell-O; Leo and the table stay firm.
Finished pictures 0001.png.. in, the same names out. Leo's place is a soft oval, so his outline never bends."""
import glob, os, sys
import numpy as np; from PIL import Image
FPS = 30
def field(w, h, t, amount, x, y):
    u, v = x / w, y / h
    grow = min(1., .35 + t / .7) * amount * w
    dx = grow * (.030 * np.sin(2 * np.pi * (v * 3.1 - t * 1.1)) + .014 * np.sin(2 * np.pi * (v * 6.3 + u * .8 + t * 1.7)))
    dy = grow * (.022 * np.sin(2 * np.pi * (u * 2.4 + t * .9)) + .012 * np.sin(2 * np.pi * (u * 5.2 - v * 1.1 - t * 1.4)))
    r = np.sqrt(((u - .53) / .36) ** 2 + ((v - .60) / .27) ** 2)          # 1 = edge of the oval round Leo
    keep = np.clip((r - .95) / .45, 0, 1); keep = keep * keep * (3 - 2 * keep)
    down = np.clip((.70 - v) / .10, 0, 1); keep = keep * down * down * (3 - 2 * down)          # the table and everything below stands still
    rim = np.clip(np.minimum(np.minimum(u, 1 - u), v) / .09, 0, 1)
    return np.clip(x + dx * keep * rim, 0, w - 1), np.clip(y + dy * keep * rim, 0, h - 1)
if __name__ == "__main__":
    src, out = sys.argv[1:3]; amount = float(sys.argv[3]) if len(sys.argv) > 3 else 1.; os.makedirs(out, exist_ok=True)
    for p in sorted(glob.glob(src + "/[0-9]*.png")):
        im = Image.open(p).convert("RGB"); w, h = im.size; s = w // 54; gx, gy = np.meshgrid(np.arange(0, w + 1, s), np.arange(0, h + 1, s)); q = np.linspace(0, w, gx.shape[1]), np.linspace(0, h, gy.shape[0])
        mx, my = field(w, h, (int(os.path.basename(p)[:-4]) - 1) / FPS, amount, *np.meshgrid(*q)); X, Y = [np.round(v).astype(int) for v in q]
        mesh = [((int(X[i]), int(Y[j]), int(X[i + 1]), int(Y[j + 1])), tuple(float(m[a, b]) for a, b in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)) for m in (mx, my))) for j in range(len(Y) - 1) for i in range(len(X) - 1)]
        im.transform((w, h), Image.MESH, mesh, Image.BICUBIC).save(f"{out}/{os.path.basename(p)}", compress_level=1)
