"""melt14.py: scr/call.png -> melt1..melt8, the interviewer's window runs down into wonton soup"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, math, random
A = np.asarray(Image.open("scr/call.png").convert("RGB")); H, W = A.shape[:2]; r = random.Random(3)
soup = Image.new("RGB", (W, H), "#DE9A34"); d = ImageDraw.Draw(soup)
for i in range(46): x, y, q = r.randrange(W), r.randrange(H), r.randrange(14, 46); d.ellipse((x - q, y - q * .7, x + q, y + q * .7), fill="#EDB555", outline="#C98222", width=4)
for x, y in ((330, 300), (800, 520), (1230, 280), (430, 680), (1180, 700), (780, 190)):
    d.ellipse((x - 175, y - 95, x + 175, y + 120), fill="#F3DFB4", outline="#C79A5A", width=8); d.ellipse((x - 85, y - 45, x + 85, y + 60), fill="#E3B98A"); [d.arc((x - 170 + k * 40, y - 88, x - 20 + k * 40, y + 100), 200, 330, fill="#D2AC72", width=7) for k in range(5)]
for i in range(60): x, y = r.randrange(W), r.randrange(H); d.ellipse((x - 13, y - 9, x + 13, y + 9), fill="#4F9A3A")
S = np.asarray(soup); Y, X = np.mgrid[:H, :W].astype(np.float32); ph = [r.uniform(0, 6) for _ in range(4)]; col = .5 + .25 * np.sin(X / 70 + ph[0]) + .15 * np.sin(X / 31 + ph[1]) + .10 * np.sin(X / 150 + ph[2])
for n in range(1, 9):
    u = n / 8; fall = u ** 1.3 * H * 1.35 * col; sx = X + 60 * u * np.sin(Y / 80 + n) * (1 - Y / H * .3); sy = Y / (1 + 1.2 * u * col) - fall * .55; ok = sy >= 0; im = A[np.clip(sy, 0, H - 1).astype(int), np.clip(sx, 0, W - 1).astype(int)]; k = np.clip((u - .45) / .45, 0, 1); im = (im * (1 - k * .85) + np.array([222, 154, 52]) * k * .85); out = np.where(ok[..., None], im, S)
    e = np.abs(sy) < 9; out[e & (u < .98)] = (196, 128, 34); Image.fromarray((S if n == 8 else out).astype(np.uint8)).save(f"scr/melt{n}.png")
