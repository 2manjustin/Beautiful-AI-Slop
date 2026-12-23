"""flash4.py FOLDER : counts flashes in FOLDER/*.png (24 fps, in order), method of places/flash.py: a flash = two opposite changes of relative luminance of at least .10 in a small area; limit 3 in any second"""
import sys, glob, numpy as np; from PIL import Image
F = [f for f in sorted(glob.glob(sys.argv[1] + "/*.png")) if "raw" not in f]; A = np.stack([np.asarray(Image.open(f).convert("RGB").resize((216, 384)), float) / 255 for f in F]); lin = np.where(A <= .04045, A / 12.92, ((A + .055) / 1.055) ** 2.4); L = lin @ np.array([.2126, .7152, .0722])
def swings(x, th=.10):
    n = 0; lo = hi = x[0]; d = 0
    for v in x:
        if d >= 0:
            hi = max(hi, v)
            if hi - v >= th: n += 1; d = -1; lo = v
        if d <= 0:
            lo = min(lo, v)
            if v - lo >= th: n += 1; d = 1; hi = v
    return n
def worst(M, th): g = M.reshape(len(M), 48, 8, 27, 8).mean((2, 4)).reshape(len(M), -1); return np.array([max(swings(g[i:i + 25, k], th) / 2 for i in range(max(1, len(g) - 24))) for k in range(g.shape[1])])
w = worst(L, .10); R = lin[..., 0] / np.maximum(lin.sum(-1), 1e-3); red = worst(np.maximum(0, (lin[..., 0] - lin[..., 1] - lin[..., 2]) * 320 / 320), .20); D = (lin[..., 0] - lin[..., 2]).mean((1, 2))[24:]; s = np.sign(D - D.mean()); c = int((s[1:] != s[:-1]).sum())
print(len(F), "frames | colour changes a second", round(c / (len(D) / 24), 2), "| most flashes in any second, small areas:", w.max(), "| share of the picture that flashes:", round(float((w >= .5).mean()), 2), "| red changes, most in any second:", red.max())
