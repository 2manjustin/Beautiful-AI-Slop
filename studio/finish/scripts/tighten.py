"""tighten.py IN.json WAVDIR OUT.json OUTDIR [cap] : shortens pauses inside a take to `cap` seconds (words are not touched, pitch and speed stay). Cut in the quietest 30 ms of the pause, 8 ms crossfade"""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/lib"); import numpy as np, sound_kit as S
A, WD, B, OD = sys.argv[1:5]; CAP = float(sys.argv[5]) if len(sys.argv) > 5 else .14; KEEP = {"1109": .26, "1208": .22}; os.makedirs(OD, exist_ok=True); D = json.load(open(A, encoding="utf8")); n = lambda t: int(round(t * S.SR)); f = n(.008)
for k, v in D.items():
    x = S.load(f"{WD}/{k}.wav"); W = [list(w) for w in v["words"]]; L = v["lead"]; cap = KEEP.get(k[:4], CAP); cut = 0.; out = [list(W[0])]
    for a, b in zip(W, W[1:]):
        g = b[1] - a[2]; c = 0.
        if g > cap + .03:
            c = g - cap; p, q = n(L + a[2] - cut + cap * .6), n(L + b[1] - cut - cap * .4); p, q = min(p, q), max(p, q)
            if q - p > 2 * f:
                r = np.linspace(0, 1, f)[:, None]; m = x[p:p + f] * (1 - r) + x[q - f:q] * r; x = np.concatenate([x[:p], m, x[q:]]); c = (q - p - f) / S.SR
            else: c = 0.
        cut += c; out.append([b[0], round(b[1] - cut, 3), round(b[2] - cut, 3)])
    S.save(f"{OD}/{k}.wav", x); v.update(words=out, end=round(v["end"] - cut, 3)); print(k, "shorter by", round(cut, 2))
json.dump(D, open(B, "w", encoding="utf8"), ensure_ascii=False, indent=1)
