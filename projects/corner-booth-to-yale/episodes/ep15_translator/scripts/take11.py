"""ElevenLabs takes with word times -> tight takes for voices.py: python3 scripts/take11.py CODE FOLDER   (writes words_CODE.json and takes_CODE/)
Quiet stretches inside a line are cut to KEEP seconds (guide of 2026-12-27: no silence over about .12 s), after a sentence to STOP seconds. A line with cut_word ends after that word. Word times move along."""
import json, os, sys, glob
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", H]; import sound_kit as S, numpy as np
code, D = sys.argv[1:3]; R = os.path.dirname(H); OUT = f"{R}/takes_{code}"; os.makedirs(OUT, exist_ok=True); KEEP, STOP = .12, .20; J = {}
for f in sorted(glob.glob(D + "/w_*.json")):
    d = json.load(open(f, encoding="utf-8")); i = os.path.basename(f)[2:-5]; x = S.load(f"{D}/{i}.wav"); SR = S.SR; lead = d["lead"]; W = [[w, a + lead, b + lead] for w, a, b in d["words"]]; end = d["end"]
    if d.get("cut_word"): W = [w for w in W if w[1] <= d["cut_word"][1] + lead + .01]; end = W[-1][2] + .03
    m = np.abs(x).max(1); n = int(.01 * SR); e = np.array([np.sqrt((m[k:k + n] ** 2).mean()) for k in range(0, len(m) - n, n)]); q = e < max(np.percentile(e, 95) * .035, 1e-3)      # quiet 10 ms pieces
    V = []      # "percent—your" counts as two words: split where the voice is quietest
    for w, a, b in W:
        u, _, v = w.partition("—")
        if u and v: lo, hi = int((a + .3 * (b - a)) / .01), int((a + .85 * (b - a)) / .01); c = np.convolve(e, np.ones(5) / 5, "same")[lo:hi]; c = (lo + int(np.argmin(c))) * .01; V += [[u + "—", a, c - .02], [v, c + .02, b]]
        else: V.append([w, a, b])
    W = V
    if d.get("cut_word"):      # the cut lies in the quietest place after the last word
        a = int(W[-1][2] / .01); k = a + int(np.argmin(e[a - 2:a + 8])) - 2; end = k * .01 + .01; W[-1][2] = end
    cuts = []; k = 0
    while k < len(q):
        if q[k]:
            z = k
            while z < len(q) and q[z]: z += 1
            a, b = k * .01, z * .01
            if a > W[0][1] + .05 and b < end - .03:
                near = [w for w in W if w[1] < (a + b) / 2]; keep = STOP if near and near[-1][0][-1] in ".!?" else KEEP
                if b - a > keep + .02: cuts.append((a + keep * .5, b - keep * .5))
            k = z
        else: k += 1
    move = lambda t: t - sum(min(max(t - a, 0), b - a) for a, b in cuts)
    parts = []; p = 0
    for a, b in cuts + [(end + .02, None)]: parts.append(x[int(p * SR):int(a * SR)]); p = b
    f8 = int(.008 * SR); y = parts[0]
    for z in parts[1:]:
        r = np.linspace(0, 1, f8)[:, None]; y = np.concatenate([y[:-f8], y[-f8:] * (1 - r) + z[:f8] * r, z[f8:]])
    nl = move(lead); k = f"{code}{i}"; S.save(f"{OUT}/{k}.wav", y)
    w = [[a, round(move(b) - nl, 3), round(max(move(c), move(b) + .04) - nl, 3)] for a, b, c in W]; J[k] = dict(wav=f"{os.path.basename(D)}/{i}.wav", words=w, lead=round(nl, 3), end=round(move(end), 3)); print(k, f"{end - lead:.2f} -> {move(end) - nl:.2f} s, {len(cuts)} cuts, {len(w) / (move(end) - nl):.2f} w/s")
json.dump(J, open(f"{R}/words_{code}.json", "w"), indent=0)
