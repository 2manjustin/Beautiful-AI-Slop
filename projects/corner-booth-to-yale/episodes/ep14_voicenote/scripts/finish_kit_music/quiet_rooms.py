"""quiet_rooms.py [SOURCE_DIR] [OUT_DIR]: place sounds without people. booth4: the wok in the kitchen, heard through the wall, over soft air; school: only the air of an empty hallway. 30 s, the end runs into the start."""
import subprocess, sys, numpy as np
SR = 48000; N = SR * 30; S, O = sys.argv[1], sys.argv[2]
def load(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def shape(x, g): f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x, axis=0) * g(np.maximum(f, 1))[:, None], len(x), axis=0)      # the whole length at once, so the loop has no seam
lp = lambda f, c, n=2: 1 / np.sqrt(1 + (f / c) ** (2 * n)); hp = lambda f, c, n=2: 1 / np.sqrt(1 + (c / f) ** (2 * n)); bell = lambda f, c, w, a: 1 + a * np.exp(-(np.log2(f / c) / w) ** 2)
rms = lambda x: x / np.sqrt((x ** 2).mean()); r = np.random.default_rng(14)
def air(c): m = r.normal(size=(N, 1)); return rms(shape(.6 * m + .4 * r.normal(size=(N, 2)), lambda f: hp(f, 130) * lp(f, c, 1) / np.sqrt(f)))
def save(y, n): y = rms(y) * 10 ** (-24 / 20); assert np.abs(y).max() < .95, np.abs(y).max(); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "5", f"{O}/{n}.ogg"], input=y.astype(np.float32).tobytes(), check=True)
k = load(S + "/kitchen.ogg"); k = np.pad(k, ((0, max(0, N - len(k))), (0, 0)))[:N]
save(rms(shape(k, lambda f: hp(f, 160) * lp(f, 2200))) + .7 * air(900), "restaurant_quiet")
save(shape(air(700), lambda f: bell(f, 240, .25, .5) * bell(f, 610, .2, .35)), "school_quiet")
