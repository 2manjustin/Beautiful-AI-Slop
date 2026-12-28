"""fit11.py NN [cap]: ElevenLabs takes of one episode -> voice cache. Cuts the line that is broken off, shortens only true silence (measured in the sound, not taken from the word times) to `cap` seconds, keeps speed and pitch."""
import sys, os, json, glob, subprocess, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", H]; import sound_kit as S
N = sys.argv[1]; CAP = float(sys.argv[2]) if len(sys.argv) > 2 else .14; SRC = os.environ.get("VOICE_SRC", f"/mnt/project-files/leo-21-27/voice/ep{N}"); OUT = f"{H}/../real/ep{N}"; os.makedirs(OUT, exist_ok=True)
ALT = {"2705_leo"}; STOP = {("2209" if "VOICE_SRC" in os.environ else "2208"): "Just", "2308": "hundred", "2708": "did", "2408": "Mom", "2508": "finally"}; n = lambda t: int(round(t * S.SR)); D = {}; tot = 0
for p in sorted(glob.glob(SRC + "/w_*.json")):
    k = os.path.basename(p)[2:-5]; d_ = SRC + "/alt" if k in ALT else SRC; v =  json.load(open(f"{d_}/w_{k}.json", encoding="utf8")); x = S.load(f"{d_}/{k}.wav"); L = v["lead"]; W = [[w, a + L, b + L] for w, a, b in v["words"]]; end = v["end"]
    Z = []
    for w, a, b in [["AP" if w.strip(".,") == "A-Pee" else w, a, b] for w, a, b in W]:      # the loader counts "ninety-eight" as two words
        q = [z for z in w.replace("—", "-").split("-") if z.strip(".,!?'")]; c = [len(z) + 1 for z in q]; u = a
        for z, l in zip(q, c): e = u + (b - a) * l / sum(c); Z.append([z, u, e]); u = e
    W = Z
    for a, b in zip(W, W[1:]): a[2] = min(a[2], max(a[1] + .04, b[1]))      # estimated times overlap a little
    if k[:4] in STOP: j = max(i for i, w in enumerate(W) if w[0].strip(".,!?—-'").lower().endswith(STOP[k[:4]].lower())); W = W[:j + 1]; end = W[-1][2] + .02; x = x[:n(end + .03)]
    m = np.abs(x).max(1); h = n(.01); q = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)]); quiet = q < np.percentile(q, 95) * .035; cuts = []; i = 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            a, b = i * .01, j * .01
            if k != "2301_mom" and a > W[0][1] + .05 and b < end - .05 and b - a > CAP + .03: cuts.append((a + CAP * .5, b - CAP * .5))
            i = j
        else: i += 1
    f = n(.008); y = x; r = np.linspace(0, 1, f)[:, None]
    for a, b in reversed(cuts): a_, b_ = n(a), n(b); y = np.concatenate([y[:a_], y[a_:a_ + f] * (1 - r) + y[b_ - f:b_] * r, y[b_:]])
    mp = lambda t: t - sum(min(max(t - a, 0), b - a - .008) for a, b in cuts); W = [[w, round(mp(a) - L, 3), round(mp(b) - L, 3)] for w, a, b in W]; end = round(mp(end), 3)
    S.save(f"{OUT}/{k}.wav", y); D[k] = dict(wav=k + ".wav", lead=L, end=end, words=W); ln = end - L; tot += ln; print(k, f"{v['end'] - L:.2f} -> {ln:.2f} s, {len(cuts)} pauses, {len(W) / ln:.2f} words/s")
json.dump(D, open(f"{OUT}/raw{N}.json", "w", encoding="utf8"), ensure_ascii=False, indent=1); print(N, "total", round(tot, 2))
