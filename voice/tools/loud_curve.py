"""Shouting, step 3: give a take the loud and quiet moments of the recording. Pitch and timing stay as they are.

  python loud_curve.py recording.wav take.wav result.wav "The exact words, the same in both files"  [strength 0-1, default .8]

Words are matched one by one. At most 8 dB up or down, plus 2 dB of clearness around 3200 Hz, as in Episode 3."""
import subprocess, sys, numpy as np, speech
from speech import SR
if len(sys.argv) not in (5, 6): raise SystemExit(__doc__)
rec, take, out, text = sys.argv[1:5]; K = float(sys.argv[5]) if len(sys.argv) > 5 else .8
H = np.hanning(9); H /= H.sum(); db = lambda v: 20 * np.log10(np.maximum(v, 1e-6))
def curve(x): return db(np.sqrt(np.convolve((x[:len(x) // 480 * 480].reshape(-1, 480) ** 2).mean(1), H, "same") + 1e-12))      # every 10 ms
u, x = speech.rd(rec), speech.rd(take); x = x / np.abs(x).max() * .8; eu, ex = curve(u), curve(x); t = np.arange(len(ex)) / 100; a, b = [0.], [0.]
for p, q in zip(speech.words(x, text), speech.words(u, text)):
    for s, r in ((p[1], q[1]), (p[2], q[2])):
        if s > a[-1] + .02 and r > b[-1] + .005: a.append(s); b.append(r)
g = np.interp(np.interp(t, a + [max(len(x) / SR, a[-1] + .01)], b + [max(len(u) / SR, b[-1] + .01)]), np.arange(len(eu)) / 100, eu); on = (ex > ex.max() - 30) & (g > eu.max() - 32)
d = np.clip((g - np.median(g[on])) - (ex - np.median(ex[on])), -8, 8) * K * on; y = x * 10 ** (np.interp(np.arange(len(x)) / SR, t + .005, np.convolve(d, H, "same")) / 20)
y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "equalizer=f=3200:t=q:w=0.9:g=2", "-f", "f32le", "-"], input=y.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).copy()
y = speech.soft(y * 10 ** ((-17.7 - speech.level(y)) / 20)); speech.wr(out, y); e = curve(y)[:len(g)]; n = on[:len(e)]
print("match with the recording's loudness, 1 = same: before", round(float(np.corrcoef(g[on], ex[on])[0, 1]), 2), "after", round(float(np.corrcoef(g[:len(e)][n], e[n])[0, 1]), 2))
