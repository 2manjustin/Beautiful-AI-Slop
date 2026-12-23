import json, re
p = "ep3_motion.py"; s = open(p, encoding="utf-8").read(); i = s.index("def clip9r("); j = s.index("\nACT = {", i); b = s[i:j]
for a, n in (("every = range(1, N + 1);", "every = range(1, N + 1, 6);"), ("ev = range(1, N + 1);", "ev = range(1, N + 1, 6);")): assert b.count(a) == 1, a; b = b.replace(a, n)
open(p, "w", encoding="utf-8").write(s[:i] + b + s[j:])
d = json.load(open("cues3.json", encoding="utf-8")); T = "You told Yale you're a fried wonton? And why does my kitchen smell like skunk? Dishes. Now."; t = .15; W = []
for w in T.split(): n = .10 + .035 * len(w.strip("?.,")); W.append([w, round(t, 2), round(t + n, 2)]); t += n + (.30 if w[-1] in "?." else .02)
k = 4.75 / (t - .15); W = [[w, round(.15 + (a - .15) * k, 2), round(.15 + (e - .15) * k, 2)] for w, a, e in W]
d["clips"]["mom"]["lines"] = [dict(who="MOM", vo=False, text=T, at=.1, t0=W[0][1], t1=W[-1][2], words=W, _="ESTIMATED words, for stills only")]; json.dump(d, open("cues3.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); print(W)
