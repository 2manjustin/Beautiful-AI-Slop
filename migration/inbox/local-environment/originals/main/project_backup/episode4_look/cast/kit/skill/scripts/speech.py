"""speech.py - mouth curves for any line (no bpy, offline).
Speech(t0, wav=path or samples, text=str)      real voice + its words: phonemes are aligned to the sound (lipsync.align)
Speech(t0, wav=...)                            voice without a transcript: loudness opens the mouth, hiss shows the teeth
Speech(t0, words=[(word, start, end), ..])     word timings in seconds, relative to t0
Speech(t0, text=str, rate=1.0)                 no audio at all: natural phoneme lengths, pauses at punctuation
A phone recording is fine: see phonevoice.py.  .lead = seconds of silence before the first sound of the recording
.at(t) -> (open 0..1, wide -1..1, speaking 0..1, loud 0..1);  .start/.end in shot seconds;  .seg = [(phoneme, start, end)]"""
import math
import numpy as np
import lipsync as LS, phonevoice as PV
Q = 200
class Speech:
    def __init__(s, t0, wav=None, text=None, words=None, rate=1., pause=(.12, .75), offset=0., dur=None):
        s.t0 = t0; loud = None; s.lead = 0.
        if wav is not None: x = LS.load(wav, offset or None, dur) if isinstance(wav, str) else np.asarray(wav, np.float32); A = PV.analyse(x); loud, hf = A["loud"], A["hiss"]; s.lead, s.snr = A["start"], A["snr"]
        if wav is not None and text: seg = LS.align(loud, hf, PV.phonemes(text))
        elif wav is not None: seg = None
        elif words:
            seg = []; last = 0.
            for w, a, b in words:
                ph = [p for p in LS.phonemes(w) if p[2]]; k = (b - a) / max(1e-6, sum(p[1] for p in ph)); a > last and seg.append((("_", 0, None), last, a)); c = a
                for p in ph: seg.append((p, c, c + p[1] * k)); c += p[1] * k
                last = b
        else:
            seg = []; c = 0.
            for p in LS.phonemes(text): d = p[1] / rate * (1. if p[2] else 1.5); seg.append((p, c, c + d)); c += d
        T = (seg[-1][2] if seg else len(loud) * LS.HOP / LS.SR); n = int(T * Q) + 240; s.off = 120; t = lambda v: s.off + int(round(v * Q)); g = lambda y, sg: np.convolve(np.pad(y, 60, "edge"), (lambda k: k / k.sum())(np.exp(-.5 * (np.arange(-60, 61) / sg) ** 2)), "same")[60:-60]; l = np.zeros(n)
        if loud is not None: v = np.convolve(loud, np.ones(5) / 5, "same"); v = np.interp(np.arange(len(v) * 2) / 2, np.arange(len(v)), v)[:n - s.off]; l[s.off:s.off + len(v)] = v
        if seg is None:
            h = np.zeros(n); tk = np.zeros(n); v = np.repeat(A["talk"], 2)[:n - s.off]; tk[s.off:s.off + len(v)] = v; v = np.interp(np.arange(len(hf) * 2) / 2, np.arange(len(hf)), hf)[:n - s.off]; h[s.off:s.off + len(v)] = v; sp = g(tk, 8); s.o = g(l ** 1.3 * .85 * (1 - .8 * h), 5); s.w = g(.25 + .5 * h, 6); s.s = sp; s.l = g(l, 8); s.seg = []; on = np.nonzero(sp > .5)[0]; s.start = t0 + (on[0] - s.off) / Q if len(on) else t0; s.end = t0 + (on[-1] - s.off) / Q if len(on) else t0; return
        if loud is None:      # synthetic loudness: vowels carry the voice, first vowel of the phrase is stressed
            for (p, d, v), a, b in seg:
                if v: l[t(a):t(b)] = {"v": .62 + .9 * max(0, d - .10), "n": .5, "m": .4, "s": .3}.get(v[0], .2)
        o = np.full(n, pause[0]); w = np.full(n, pause[1]); sp = np.zeros(n); shut = np.zeros(n); on = [(a, b) for (p, _, v), a, b in seg if v]
        for (p, _, v), a, b in seg:
            if v: o[t(a):t(b)] = v[2]; w[t(a):t(b)] = v[3]; sp[t(a):t(b)] = 1; shut[t(a):t(b)] = p in "pbm"
            elif 0 < b - a < .16 and a > on[0][0] and b < on[-1][1]: sp[t(a):t(b)] = 1
        if loud is not None:      # the sound has the last word: where nobody speaks for more than a moment, the lips are closed
            tk = np.zeros(n); v = np.repeat(A["talk"], 2)[:n - s.off]; tk[s.off:s.off + len(v)] = v
            for a, b in PV._runs(tk < .5):
                if b - a > 26: a += 3; b -= 3; o[a:b] = pause[0]; w[a:b] = pause[1]; sp[a:b] = 0; shut[a:b] = 0
        o = np.where(shut > 0, 0, o * np.where(sp > 0, .62 + .42 * l, 1)); s.o = g(o, 4.6) * (1 - .97 * np.clip(g(shut, 3.4) * 1.5, 0, 1)); s.w = g(w, 6.5); s.s = g(sp, 7); s.l = g(l, 8); s.start = t0 + on[0][0]; s.end = t0 + on[-1][1]; s.seg = [(p[0], a + t0, b + t0) for p, a, b in seg]
    def at(s, t):
        k = s.off + (t - s.t0) * Q; x = np.arange(len(s.o)); f = lambda y, d: float(np.interp(k + d * Q, x, y, left=0., right=0.)); return f(s.o, LS.LEAD), f(s.w, LS.LEAD), f(s.s, LS.LEAD), f(s.l, 0)
