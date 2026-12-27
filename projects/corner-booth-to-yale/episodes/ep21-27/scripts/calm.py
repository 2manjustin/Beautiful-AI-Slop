"""calm.py : 22 a1, the FIRED screen flips once instead of five times (too fast flashes for the eye). White pictures after the first flash get the red screen: red and white change places inside the screen."""
import numpy as np, io, zipfile, glob
from PIL import Image
D = "/tmp/e22/film/a1/graded/"; z = zipfile.ZipFile("/mnt/project-files/ep22_a1.zip"); seen = [0, 0]; out = []
for k in range(1, 27):
    raw = z.read(f"{k:04d}.jpg"); a = np.asarray(Image.open(io.BytesIO(raw)).convert("RGB")).astype(np.float32); white = a[725, 100, 1] > 150
    if white and seen[1] == 0: seen[0] += 1
    if not white and seen[0]: seen[1] = 1
    if white and seen[1]:
        ok = (a[..., 0] > 105); y0 = 725; col = ok[:, 100]
        t = y0; 
        while col[t - 1]: t -= 1
        b = y0
        while col[b + 1]: b += 1
        row = ok[y0]; l = r = 100
        while row[l - 1]: l -= 1
        while row[r + 1]: r += 1
        t, b, l, r = t - 6, b + 6, l - 6, r + 6; p = a[t:b, l:r]; W = np.array([225, 222, 225.]); R = np.array([196, 24, 32.]); m = ok[t:b, l:r]
        g = np.clip((p[..., 1] / np.maximum(p[..., 0], 1) - .13) / .85, 0, 1)[..., None]; lum = p[..., :1] / (g * W[0] + (1 - g) * R[0]); q = lum * (g * R + (1 - g) * W); p[m] = q[m]; a[t:b, l:r] = p
        i = io.BytesIO(); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(i, "PNG"); raw = i.getvalue(); out.append((k, t, b, l, r))
    elif white: out.append((k, "white kept"))
    open(D + f"{k:04d}.png", "wb").write(raw)
print(out)
