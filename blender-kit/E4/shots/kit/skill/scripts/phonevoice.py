"""phonevoice.py - makes lip sync work on a line recorded with a phone (no bpy, offline, nothing is downloaded).
analyse(x) -> dict(loud 0..1, hiss 0..1, talk 0/1, start, end, snr)   one value per 10 ms, same grid as lipsync.features
  1. steady background (fan, fridge, street) is measured per frequency band and taken off; 2. loudness is levelled, so whispers, shouts and a moving phone open the mouth alike;
  3. talk = 1 only near voiced sound (a pitch), so breaths, clicks, bumps and room noise between words leave the lips closed.
phonemes(text) = lipsync.phonemes + a possible pause at every word gap, because people pause where the text has no comma."""
import numpy as np
import lipsync as LS
SR, HOP, W = LS.SR, LS.HOP, 400
def _runs(m):
    d = np.diff(np.r_[0, m.astype(int), 0]); return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))
def _med(v, k): return np.median(np.lib.stride_tricks.sliding_window_view(np.pad(v, k, "edge"), 2 * k + 1), 1)
def analyse(x):
    x = np.asarray(x, np.float64); x = x - x.mean(); x = x / (np.abs(x).max() + 1e-9); x = np.pad(x, (0, max(0, W + HOP - len(x)))); n = (len(x) - W) // HOP + 1; f = np.fft.rfftfreq(W, 1 / SR)
    S = np.abs(np.fft.rfft(np.stack([x[i * HOP:i * HOP + W] for i in range(n)]) * np.hanning(W))) ** 2; sp = (f > 180) & (f < 4200); K = np.hanning(9); K /= K.sum(); sm = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 4, "edge"), K, "valid"), 0, S)
    e0 = sm[:, sp].sum(1); quiet = np.argsort(e0)[:max(6, n // 10)]; N = np.median(sm[quiet], 0) + 1e-9; C = np.maximum(S - 1.6 * N, 0)      # background spectrum = the quietest tenth
    E = C[:, sp].sum(1); base = N[sp].sum(); db = 10 * np.log10(E + .02 * base + 1e-9); fl = 10 * np.log10(.02 * base + 1e-9)
    # pitch: normalised autocorrelation of the 80-1000 Hz part, 75-400 Hz
    w0 = 1024; h0 = 256; win = np.sqrt(np.hanning(w0 + 1)[:-1]); xp = np.pad(x, (w0, 2 * w0)); m = (len(xp) - w0) // h0; Z = np.fft.rfft(np.stack([xp[i * h0:i * h0 + w0] for i in range(m)]) * win); A = np.abs(Z) ** 2; qi = np.unique(np.clip(((quiet * HOP + W / 2 + w0 / 2) / h0).round().astype(int), 0, m - 1)); Nz = A[qi].mean(0) * 2.5; Z *= np.clip(1 - Nz / (A + 1e-12), 0, 1); y = np.zeros(len(xp)); T_ = np.fft.irfft(Z) * win / 2
    for i in range(m): y[i * h0:i * h0 + w0] += T_[i]
    def pitch(y):      # how periodic (75-400 Hz) the 80-1000 Hz part is
        X = np.fft.rfft(y); fx = np.fft.rfftfreq(len(y), 1 / SR); X[(fx < 80) | (fx > 1000)] = 0; y = np.fft.irfft(X, len(y)); w = 640; y = y + 1e-4 * np.random.default_rng(0).normal(size=len(y)) * (np.abs(y).max() + 1e-9); hw = np.hanning(w); y = np.pad(y, (120, w)); fr = np.stack([y[i * HOP:i * HOP + w] for i in range(n)]); fr = (fr - fr.mean(1, keepdims=True)) * hw
        ac = np.fft.irfft(np.abs(np.fft.rfft(fr, 2048)) ** 2)[:, :260]; wa = np.fft.irfft(np.abs(np.fft.rfft(hw, 2048)) ** 2)[:260]; return _med((ac / (ac[:, :1] + 1e-12) / (wa / wa[0]))[:, 40:214].max(1), 2)
    pit = np.minimum(pitch(x), pitch(y[w0:w0 + len(x)])); lowb = (f > 180) & (f < 1100); above = 10 * np.log10(sm[:, lowb].sum(1) / N[lowb].sum())      # the voice must be periodic before AND after cleaning, and stand out of the background
    pk = np.percentile(db, 95); snr = pk - 10 * np.log10(base + 1e-9); gate = max(fl + 9, pk - 27); voiced = (pit > .52) & (db > gate + 3) & (above > 4)
    for a, b in _runs(voiced):      # a click or a bump is too short to be a voice
        if b - a < 4: voiced[a:b] = False
    hf = f > 3000; hs = C[:, hf].sum(1) / (C[:, f > 180].sum(1) + 1e-9); hl = 10 * np.log10(C[:, hf].sum(1) + 1e-9) - 10 * np.log10(N[hf].sum() * .3 + 1e-9); hiss = np.clip((_med(hs, 1) - .25) / .45, 0, 1) * (hl > 6) * (db > gate)
    talk = np.zeros(n, bool); act = db > gate
    for a, b in _runs(voiced):      # unvoiced consonants live right beside voiced sound; anything longer is breath
        i = a
        while i > 0 and act[i - 1] and a - i < (17 if hiss[i - 1] > .5 else 9): i -= 1
        j = b
        while j < n and act[j] and j - b < (22 if hiss[j] > .5 else 10): j += 1
        talk[i:j] = True
    for a, b in _runs(~talk):
        if a > 0 and b < n and b - a < 12: talk[a:b] = True       # stop consonants are not pauses
    for a, b in _runs(talk):
        if voiced[a:b].sum() < 7: talk[a:b] = False
    # levelling: the local peak (about 1.5 s) becomes 1, but never more than 14 dB of lift
    d = np.where(talk, db, -1e9); k = 75; q = np.pad(d, k, constant_values=-1e9); top = np.lib.stride_tricks.sliding_window_view(q, 2 * k + 1).max(1); top = np.maximum(top, pk - 14); Kt = np.hanning(61); Kt /= Kt.sum(); top = np.convolve(np.pad(top, 30, "edge"), Kt, "valid")
    loud = np.clip((db - (top - 26)) / 24, 0, 1) * talk; on = np.nonzero(talk)[0]; return dict(loud=loud, hiss=hiss * talk, talk=talk.astype(float), start=(on[0] * HOP + W / 2) / SR if len(on) else 0., end=(on[-1] * HOP + W / 2) / SR if len(on) else 0., snr=float(snr))
def phonemes(text):
    from kokoro_onnx.tokenizer import Tokenizer
    out = []; cuts = set(); c = 0
    for ch in Tokenizer().phonemize(text, "en-us"):      # number of phonemes before every blank
        if ch in LS.V: c += 1
        elif ch == " ": cuts.add(c)
    c = 0
    for p in LS.phonemes(text):
        if p[2]:
            if c in cuts and out and out[-1][0] != "_": out.append(("_", .02, None))
            c += 1
        out.append(p)
    return out
