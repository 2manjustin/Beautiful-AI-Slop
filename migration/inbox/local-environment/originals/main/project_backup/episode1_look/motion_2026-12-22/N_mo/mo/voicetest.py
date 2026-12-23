"""voicetest.py : lines spoken by the local voice, then ruined like a phone recording; the mouth curves are compared with those of the clean sound"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../skill/scripts")
import numpy as np, soundfile as sf, lipsync as LS, phonevoice as PV
from speech import Speech
from kokoro_onnx import Kokoro
m = os.path.expanduser("~/.cache/brick-sitcom/models"); K = Kokoro(m + "/kokoro-v1.0.onnx", m + "/voices-v1.0.bin"); r = np.random.default_rng(4); SR = 16000
T = [("I'm using that.", "am_michael"), ("When it rings, you lose your spot.", "am_michael"), ("Next person?", "af_bella"), ("Yeah. Go ahead.", "am_michael")]
def rs(x, sr): n = int(len(x) * SR / sr); X = np.fft.rfft(x); return np.fft.irfft(X[:n // 2 + 1], n) * n / len(x)
def noise(n, p): X = np.fft.rfft(r.normal(size=n)); f = np.fft.rfftfreq(n, 1 / SR); X *= np.maximum(f, 40) ** -p; x = np.fft.irfft(X, n); return x / x.std()
def band(n, a, b): X = np.fft.rfft(r.normal(size=n)); f = np.fft.rfftfreq(n, 1 / SR); X *= np.exp(-((f - (a + b) / 2) / (b - a)) ** 2 * 2); x = np.fft.irfft(X, n); return x / x.std()
def curve(x, tx, n): s = Speech(0, x.astype(np.float32), tx, pause=(0., .3)); return np.array([s.at(i / 24) for i in range(n)]), s
def old(x, tx, n): v, _ = LS.visemes(x.astype(np.float32), tx, 24, 0, n); return np.array(v)
bad = {}
for tx, v in T:
    x, sr = K.create(tx, voice=v, speed=1., lang="en-us"); x = rs(x, sr); on = np.nonzero(np.abs(x) > .02)[0]; x = x[max(0, on[0] - 300):on[-1] + 1500]; a = np.zeros(int(1.4 * SR)); b = np.zeros(int(1.0 * SR)); clean = np.concatenate([a, x, b]); n = int(len(clean) / SR * 24); sg = x[np.abs(x) > .01].std(); L = len(clean); t0, t1 = 1.4, 1.4 + len(x) / SR
    breath = np.zeros(L); w = int(.45 * SR)
    for i in (int(.75 * SR), int((t1 + .25) * SR)): breath[i:i + w] = band(w, 500, 3500) * np.hanning(w) * sg * .30
    click = np.zeros(L); click[int(.4 * SR):int(.4 * SR) + 60] = .8
    room = np.exp(-np.arange(int(.35 * SR)) / (.07 * SR)) * r.normal(size=int(.35 * SR)) * .06; room[0] = 1; q = np.arange(L) / SR; hum = np.sin(2 * np.pi * 100 * q) + .5 * np.sin(2 * np.pi * 200 * q)
    V = {"clean": clean, "breaths+click": clean + breath + click, "fan 20 dB": clean + breath + noise(L, .5) * sg / 10, "fan 10 dB": clean + breath + noise(L, .5) * sg / 3.2, "street 10 dB": clean + breath + noise(L, 1.) * sg / 3.2, "mains hum": clean + breath + hum * sg * .25, "very quiet": (clean + breath) * .02 + noise(L, .5) * sg * .02 / 10, "clipped": np.clip((clean + breath) * 6, -.9, .9), "echo": np.convolve(clean + breath, np.r_[1, room[1:] * .35])[:L], "very strong echo": np.convolve(clean + breath, room)[:L], "phone moves away": (clean + breath) * np.linspace(1.6, .25, L) + noise(L, .5) * sg / 25}
    ref, S0 = curve(clean, tx, n); f = np.arange(n) / 24; quiet = (f < t0 - .12) | (f > t1 + .10); say = ~quiet; P0 = np.array([q[1] for q in S0.seg if q[0] != "_"])
    for k, y in V.items():
        c, s = curve(y, tx, n); P1 = np.array([q[1] for q in s.seg if q[0] != "_"]); o = old(y, tx, n); bad.setdefault(k, []).append((np.corrcoef(ref[say, 0] * ref[say, 2], c[say, 0] * c[say, 2])[0, 1], np.median(np.abs(P1 - P0)) * 1000, np.percentile(np.abs(P1 - P0), 90) * 1000, (c[quiet, 0] * c[quiet, 2]).max(), (o[quiet, 0] * o[quiet, 2]).max(), abs(s.start - S0.start) * 1000, abs(s.end - S0.end) * 1000, s.snr))
        if "-v" in sys.argv and k in ("clean", "fan 10 dB"): print(k, " ".join("%s%.2f" % (q[0], q[1]) for q in s.seg).encode("ascii", "replace").decode())
        if k == "clean": print(f"{tx:36s} real voice {t0:.2f}-{t1:.2f}  found {s.start:.2f}-{s.end:.2f}")
print("%-18s %s" % ("", "same mouth  timing error ms (median, 90 %)  mouth open in silence: new / old code   start, end error ms"))
for k, v in bad.items(): v = np.array(v); print("%-18s %.2f (worst %.2f)  %3.0f %4.0f     %.2f / %.2f    %3.0f %3.0f   snr %.0f" % (k, v[:, 0].mean(), v[:, 0].min(), v[:, 1].mean(), v[:, 2].mean(), v[:, 3].max(), v[:, 4].max(), v[:, 5].max(), v[:, 6].max(), v[:, 7].mean()))
