"""lays the user's loudness curve on takes, volume only (no change of pitch or timing): loud.py OUTDIR STRENGTH(0-1) PRESENCE_dB take.wav..   line from the file name; times are matched word by word"""
import sys, os; A = [os.path.abspath(f).replace("\\", "/") for f in sys.argv[4:]]; O = os.path.abspath(sys.argv[1]).replace("\\", "/"); K = float(sys.argv[2]); PR = float(sys.argv[3]); os.makedirs(O, exist_ok=True)
H = "D:/AI slop for claude/render_work/swarm/look4/E3_v3"; os.chdir(H + "/scream_s4"); sys.path.insert(0, "."); from kit import *; from takes_src import src; import subprocess as sp
SAY = {"1_leo": "Getting geeked to write my Yale essay just ruined my entire life.", "4_leo": "Twelve minutes. Six hundred fifty words. Zero backspace. Pure fucking Shakespeare. I literally told New Haven to build my statue.", "6_leo": "Why are there three paragraphs claiming I'm a Crab Rangoon deep-fried at 375 degrees?!"}
db = lambda v: 20 * np.log10(np.maximum(v, 1e-6)); H2 = np.hanning(9); H2 /= H2.sum()
def env10(x): e = (x[:len(x) // 480 * 480].reshape(-1, 480) ** 2).mean(1); return db(np.sqrt(np.convolve(e, H2, "same") + 1e-12))      # 10 ms steps, about 45 ms smooth
for f in A:
    i = os.path.basename(f)[0] + "_leo"; u = src(f"{H}/user_mad/{i}_user.wav"); x = src(f); x = x / np.abs(x).max() * .8; eu, ex = env10(u), env10(x); tx = np.arange(len(ex)) / 100
    if abs(len(x) - len(u)) < 4800 and "leo_user" in f + os.path.basename(f) or "/grid/" in f or "/cbg/" in f: tu = tx
    else:
        wu, wx = words(u, SAY[i]), words(x, SAY[i]); a, b = [0.], [0.]
        for p, q in zip(wx, wu):
            for s, t in ((p[1], q[1]), (p[2], q[2])):
                if s > a[-1] + .02 and t > b[-1] + .005: a.append(s); b.append(t)
        tu = np.interp(tx, a + [len(x) / SR], b + [len(u) / SR])
    g = np.interp(tu, np.arange(len(eu)) / 100, eu); act = (ex > ex.max() - 30) & (g > eu.max() - 32); d = (g - np.median(g[act])) - (ex - np.median(ex[act])); d = np.clip(d, -8, 8) * K * act; d = np.convolve(d, H2, "same"); G = 10 ** (np.interp(np.arange(len(x)) / SR, tx + .005, d) / 20); y = x * G
    if PR: y = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"equalizer=f=3200:t=q:w=0.9:g={PR}", "-f", "f32le", "-"], input=y.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).copy()
    e = np.sqrt((y[:len(y) // 960 * 960].reshape(-1, 960) ** 2).mean(1)); y *= .13 / np.sqrt((e[e > .1 * e.max()] ** 2).mean()); y = np.where(np.abs(y) > .6, np.sign(y) * (.6 + .32 * np.tanh((np.abs(y) - .6) / .32)), y); o = f"{O}/{os.path.basename(f)}"; sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", o], input=y.astype(np.float32).tobytes(), check=True)
    n = min(len(eu), len(ex)); e2 = env10(y); print("LOUD", os.path.basename(o), "curve match before", round(np.corrcoef(g[act], ex[act])[0, 1], 2), "after", round(np.corrcoef(g[act], e2[act])[0, 1], 2), "clarity", round(clarity(x, SAY[i]), 2), "->", round(clarity(y, SAY[i]), 2), "limited samples", int((np.abs(y) > .6).sum()), flush=True)
print("RESULT")
