"""lipsync.py - mouth shapes from a voice wav + its text (no bpy, offline).
visemes(wav, text, fps, t0, dur) -> [(open 0..1, wide -1 round .. +1 spread, speaking 0..1, loud 0..1)] one per video frame.
Phonemes come from the same espeak phonemiser Kokoro uses; a small segmental DP lines them up with the sound (loudness + hiss),
so vowels open where the voice is loud, S/T close to the teeth where it hisses, and M/B/P really shut the lips."""
import math, subprocess, sys
import numpy as np
SR = 16000; HOP = 160; LEAD = .055       # the lips lead the sound by ~1.3 frames, as in the user's own clips
V = {  # phoneme -> (class, seconds, open, wide)
    "æ": ("v", .15, 1., .30), "ɑ": ("v", .15, 1., .10), "a": ("v", .14, .95, .20), "ʌ": ("v", .10, .62, .10), "ə": ("v", .06, .38, .10), "ɐ": ("v", .07, .5, .1), "ɛ": ("v", .11, .68, .45),
    "e": ("v", .10, .92, .45), "ɪ": ("v", .07, .34, .60), "i": ("v", .10, .26, .95), "ɔ": ("v", .13, .72, -.65), "o": ("v", .12, .60, -.75), "ʊ": ("v", .08, .34, -.85), "u": ("v", .11, .28, -1.),
    "ɜ": ("v", .13, .42, -.35), "ɚ": ("v", .10, .36, -.35), "ᵻ": ("v", .06, .34, .5),
    "s": ("s", .11, .20, .60), "z": ("s", .09, .20, .55), "ʃ": ("s", .11, .28, -.55), "ʒ": ("s", .09, .28, -.5),
    "f": ("f", .09, .04, .2), "v": ("f", .06, .04, .2), "θ": ("f", .08, .22, .25), "ð": ("f", .05, .22, .25), "h": ("f", .06, .45, .15),
    "p": ("b", .07, 0, .1), "b": ("b", .06, 0, .1), "m": ("m", .08, 0, .1), "t": ("t", .06, .20, .45), "d": ("t", .05, .22, .45), "k": ("t", .07, .36, .3), "ɡ": ("t", .06, .36, .3), "ɾ": ("t", .03, .3, .4),
    "L": ("n", .08, .42, -.70), "n": ("n", .07, .24, .40), "ŋ": ("n", .08, .28, .35), "l": ("n", .07, .40, .25), "ɹ": ("n", .07, .30, -.55), "w": ("n", .07, .16, -1.), "j": ("n", .05, .24, .85)}
def phonemes(text):
    from kokoro_onnx.tokenizer import Tokenizer
    out = [("_", .05, None)]; st = 1.
    for c in Tokenizer().phonemize(text, "en-us"):
        if c == "ˈ": st = 1.35
        elif c == "ː" and out[-1][0] != "_": p, d, x = out[-1]; out[-1] = (p, d * 1.35, x)
        elif c in ",.?!;:—…": out.append(("_", .15, None)) if out[-1][0] != "_" else None
        elif c in V: out.append((c, V[c][1] * (st if V[c][0] == "v" else 1), V[c])); st = 1. if V[c][0] == "v" else st
    for i in range(1, len(out) - 1):       # dark l after a vowel ("Yale") rounds the lips
        if out[i][0] == "l" and (out[i + 1][2] is None or out[i + 1][2][0] != "v"): out[i] = ("L", V["L"][1], V["L"])
    if out[-1][0] != "_": out.append(("_", .15, None))
    return out
def features(x):
    w = 400; n = max(1, (len(x) - w) // HOP + 1); H = np.hanning(w); f = np.fft.rfftfreq(w, 1 / SR); S = np.abs(np.fft.rfft(np.stack([x[i * HOP:i * HOP + w] for i in range(n)]) * H)) ** 2
    b = lambda l, u: 10 * np.log10(S[:, (f >= l) & (f < u)].sum(1) + 1e-6); db = b(80, 8000); lo = np.percentile(db, 8); hi = np.percentile(db, 96); loud = np.clip((db - lo - 5) / max(6., hi - lo - 5), 0, 1)
    hf = np.clip((b(3500, 8000) - b(350, 1000) + 8) / 20, 0, 1) * (loud > .12); return loud, hf
def align(loud, hf, ph):
    n = len(loud); C = {"v": 2.2 * (1 - loud) ** 2 + 1.5 * hf, "s": 1.8 * (1 - hf), "f": .9 * np.abs(loud - .45) + .25 * (1 - hf), "b": 1.3 * np.maximum(loud - .25, 0) + .15, "t": 1.2 * np.maximum(loud - .3, 0) * (1 - .7 * hf) + .15, "m": 1.1 * np.abs(loud - .55) + .8 * hf, "n": 1.0 * np.abs(loud - .62) + .8 * hf, "_": 3.5 * loud}
    D = np.full((len(ph) + 1, n + 1), 1e9); B = np.zeros((len(ph) + 1, n + 1), int); D[0, 0] = 0
    for k, (p, d, v) in enumerate(ph):
        c = np.concatenate([[0], np.cumsum(C[v[0] if v else "_"])]); e = max(1, d * SR / HOP); mx = n if p == "_" else int(e * 4) + 4
        for L in range(0 if p == "_" else 2, min(mx, n) + 1):
            pen = 0 if p == "_" else 1.4 * math.log(L / e) ** 2; q = D[k, :n + 1 - L] + c[L:] - c[:n + 1 - L] + pen; m = q < D[k + 1, L:]; D[k + 1, L:][m] = q[m]; B[k + 1, L:][m] = L
    j = n; seg = []
    for k in range(len(ph), 0, -1): L = B[k, j]; seg.append((ph[k - 1], (j - L) * HOP / SR, j * HOP / SR)); j -= L
    return seg[::-1]
def load(path, a=None, d=None):
    c = ["ffmpeg", "-v", "error"] + (["-ss", str(a)] if a is not None else []) + (["-t", str(d)] if d else []) + ["-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.check_output(c), np.float32)
def visemes(x, text, fps, t0, N, pause=(0., .3)):
    """x = mono samples of the line (starts at shot time t0). pause = mouth between phrases (open, wide)."""
    loud, hf = features(x); seg = align(loud, hf, phonemes(text)); q = 5; n = len(loud) * 2 + 200; o = np.full(n, pause[0]); w = np.full(n, pause[1]); s = np.zeros(n); l = np.zeros(n); shut = np.zeros(n); off = 100       # 200 Hz curves
    li = np.interp(np.arange(len(loud) * 2) / 2, np.arange(len(loud)), np.convolve(loud, np.ones(5) / 5, "same")); l[off:off + len(li)] = li
    on = [(a, b) for (p, _, v), a, b in seg if v]; T = lambda t: off + int(round(t * 200))
    for (p, _, v), a, b in seg:
        if v: o[T(a):T(b)] = v[2]; w[T(a):T(b)] = v[3]; s[T(a):T(b)] = 1; shut[T(a):T(b)] = p in "pbm"
        elif 0 < b - a < .12 and a > on[0][0] and b < on[-1][1]: s[T(a):T(b)] = 1
    o = np.where(shut > 0, 0, o * np.where(s > 0, .62 + .42 * l, 1))
    g = lambda y, sg: np.convolve(np.pad(y, 60, "edge"), (lambda k: k / k.sum())(np.exp(-.5 * (np.arange(-60, 61) / sg) ** 2)), "same")[60:-60]
    o2 = g(o, 4.6) * (1 - .97 * np.clip(g(shut, 3.4) * 1.5, 0, 1)); w2 = g(w, 6.5); s2 = g(s, 7); out = []
    for i in range(N):
        k = off + (i / fps - t0 + LEAD) * 200; f = lambda y: float(np.interp(k, np.arange(n), y)); out.append((f(o2), f(w2), f(s2), float(np.interp(k - LEAD * 200, np.arange(n), g(l, 8)))))
    return out, [(p[0], round(a + t0, 3), round(b + t0, 3)) for p, a, b in seg]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); v, seg = visemes(load(sys.argv[1], float(sys.argv[3]), float(sys.argv[4])), sys.argv[2], 24, float(sys.argv[5]), int(sys.argv[6]), (.16, .9))
    for s in seg: print(s[0], "f%.1f-%.1f" % (s[1] * 24 + 1, s[2] * 24 + 1))
    for i, q in enumerate(v): print(i + 1, "open %.2f wide %+.2f speak %.2f loud %.2f" % q, "#" * int(q[0] * 30)) if q[2] > .02 else None
