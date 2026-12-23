"""converted takes against the user's own recording: pitch, loudness curve, stress per word, effort, clarity : cmp.py DIR"""
import sys, os, json, glob; D = os.path.abspath(sys.argv[1]).replace("\\", "/"); H = "D:/AI slop for claude/render_work/swarm/look4/E3_v3"; os.chdir(H + "/scream_s4"); sys.path.insert(0, "."); from kit import *; from takes_src import src
SAY = {"1_leo": "Getting geeked to write my Yale essay just ruined my entire life.", "4_leo": "Twelve minutes. Six hundred fifty words. Zero backspace. Pure fucking Shakespeare. I literally told New Haven to build my statue.", "6_leo": "Why are there three paragraphs claiming I'm a Crab Rangoon deep-fried at 375 degrees?!"}
db = lambda v: 20 * np.log10(np.maximum(v, 1e-7)); lev = lambda x, n=2400: np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-14)
def eff(x): X = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); return 10 * np.log10(X[(f > 1000) & (f < 4000)].sum() / X[(f > 80) & (f < 1000)].sum())
for i in SAY:
    if not glob.glob(f"{D}/{i}*.wav"): continue
    u = src(f"{H}/user_mad/{i}_user.wav"); W = [w for w in words(u, SAY[i]) if w[2] - w[1] > .05]; tu = dict((round(t, 2), f) for t, f in track(u)); eu = db(lev(u)); on = eu > eu.max() - 25
    st = lambda x: np.array([db(np.percentile(lev(x[int(w[1] * SR):int(w[2] * SR)], 480), 90)) for w in W]); su = st(u); vu = [f for f in tu.values() if f]; print(f"\n{i} YOU pitch {np.median(vu):.0f} effort {eff(u):+.1f} clar {clarity(u, SAY[i]):.2f}")
    for f in sorted(glob.glob(f"{D}/{i}*.wav")):
        x = src(f)[:len(u)]; x = np.pad(x, (0, len(u) - len(x))); tx = dict((round(t, 2), q) for t, q in track(x)); v = [q for q in tx.values() if q]; both = [(tu[t], tx[t]) for t in tu if tu[t] and tx.get(t)]; r = 12 * np.log2(np.array(both)); ok = np.abs(r[:, 0] - r[:, 1] - np.median(r[:, 0] - r[:, 1])) < 9; ex = db(lev(x)); s = st(x)
        print(f"{os.path.basename(f)[:-4]:18} pitch {np.median(v):.0f} ({np.median(r[:, 1] - r[:, 0]):+.1f} st) pitch curve match {np.corrcoef(r[ok].T)[0, 1]:.2f} | loudness curve match {np.corrcoef(eu[on], ex[on])[0, 1]:.2f} word stress match {np.corrcoef(su, s)[0, 1]:.2f} | effort {eff(x):+.1f} peak {np.abs(x).max():.2f} clar {clarity(x, SAY[i]):.2f} | {hear(x)['text'].strip()}", flush=True)
print("RESULT")
