"""Shouting, step 4: normal talking, one screamed phrase, normal talking again.

  python join_scream.py line4.wav talk=calm_t5.wav@0-3.80 scream=mad_loud.wav@3.42-4.78 talk=calm_t5.wav@5.56-end

Times are seconds; each cut moves to the quietest spot within 0.13 s. Talking gets -23 dB, the scream -16.5 dB (6.5 dB louder), one fixed gain a piece."""
import sys, numpy as np, speech
from speech import SR
if len(sys.argv) < 3: raise SystemExit(__doc__)
LEVEL = {"talk": -23., "scream": -16.5}; F = {}; o = None; n = int(.012 * SR)
def quiet(x, t):
    h = n; s = range(max(0, int((t - .13) * SR)), min(len(x) - h, int((t + .13) * SR)), h // 4)
    if not len(s): raise SystemExit(f"{t} s is outside the file ({len(x) / SR:.2f} s)")
    i = min(s, key=lambda i: float(np.sum(x[i:i + h] ** 2))); return i + h // 2
for p in sys.argv[2:]:
    kind, rest = p.split("=", 1); f, cut = rest.rsplit("@", 1); a, b = cut.split("-"); x = F.setdefault(f, speech.rd(f)); i = 0 if float(a) == 0 else quiet(x, float(a)); j = len(x) if b == "end" else quiet(x, float(b))
    y = x[i:j].copy(); y = y * 10 ** ((LEVEL[kind] - speech.level(y)) / 20); print(f"{kind:6} {i / SR:5.2f}-{j / SR:5.2f} s  gain set to {LEVEL[kind]} dB, peak {np.abs(y).max():.2f}")
    if o is None: o = y
    else: r = np.linspace(0, 1, n); o = np.concatenate([o[:-n], o[-n:] * (1 - r) + y[:n] * r, y[n:]])
speech.wr(sys.argv[1], speech.soft(o, .7, .9)); print("written", sys.argv[1], round(len(o) / SR, 2), "s")
