"""flash5.py FOLDER : flashes the way the broadcast rule counts them: a flash is a pair of opposite brightness changes (>= .10 relative luminance, darker side < .80), or of saturated red, that a large part of the picture makes AT THE SAME TIME (limit: 25 % of the picture, 3 flashes in any second). Small moving edges do not count. Prints also the result for 10 %."""
import sys, glob, numpy as np; from PIL import Image
F = [f for f in sorted(glob.glob(sys.argv[1] + "/*.png")) if "raw" not in f]; A = np.stack([np.asarray(Image.open(f).convert("RGB").resize((216, 384), 1), float) / 255 for f in F]); lin = np.where(A <= .04045, A / 12.92, ((A + .055) / 1.055) ** 2.4); L = lin @ np.array([.2126, .7152, .0722]); red = np.maximum(0, (lin[..., 0] - lin[..., 1] - lin[..., 2]) * 320) * (lin[..., 0] / np.maximum(lin.sum(-1), 1e-3) >= .8)
g = lambda M: M.reshape(len(M), 48, 8, 27, 8).mean((2, 4)).reshape(len(M), -1)
def events(M, th, dark):
    """+1 / -1 per cell at the frame where a change of at least th is complete"""
    E = np.zeros(M.shape, int)
    for k in range(M.shape[1]):
        x = M[:, k]; lo = hi = x[0]; d = 0
        for i, v in enumerate(x):
            if d >= 0 and (hi := max(hi, v)) - v >= th and v < dark: E[i, k] = -1; d = -1; lo = v; continue
            if d <= 0 and v - (lo := min(lo, v)) >= th and lo < dark: E[i, k] = 1; d = 1; hi = v
            if d == 0: hi = max(hi, v); lo = min(lo, v)
    return E
def count(E, share):
    s = []; W = 3; st = 0      # what was counted once is not counted again
    for i in range(len(E)):
        w = E[max(st, i - W + 1):i + 1]
        for sg in (1, -1):
            if (w == sg).any(0).mean() >= share and (not s or s[-1][1] != sg): s.append((i, sg)); st = i + 1; break
    return max([sum(a <= i < a + 24 for i, _ in s) / 2 for a in range(max(1, len(E) - 23))]), len(s)
for n, E in (("brightness", events(g(L), .10, .80)), ("red", events(g(red), 20, 1e9))): print(n, {f"{int(q * 100)} % of the picture": count(E, q) for q in (.25, .10)}, "(flashes in the worst second, changes in all)", "| largest share at once", round(max((E[max(0, i - 2):i + 1] == s).any(0).mean() for i in range(len(E)) for s in (1, -1)), 2))
