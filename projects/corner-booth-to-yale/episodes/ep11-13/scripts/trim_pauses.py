"""trim_pauses.py IN_DIR OUT_DIR GAP LINE.. : shortens silences inside a recording to GAP seconds (.22 = a quick talker), words stay untouched and at their natural speed.
Only real silence between two words is cut (quieter than -45 dB for longer than GAP); breaths and gasps stay. w_LINE.json moves along. LINE@4 = leave the pause after word 4 as it is (counted from 0)."""
import json, os, sys, wave; import numpy as np
A, B, G = sys.argv[1], sys.argv[2], float(sys.argv[3]); os.makedirs(B, exist_ok=True)
for a in sys.argv[4:]:
    l, _, keep = a.partition("@"); keep = {int(k) for k in keep.split(",")} if keep else set(); w = wave.open(f"{A}/{l}.wav"); sr, c = w.getframerate(), w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, c).astype(float); j = json.load(open(f"{A}/w_{l}.json", encoding="utf8")); L = j["lead"]; W = j["words"]
    n = int(sr * .01); E = np.array([20 * np.log10(np.sqrt((x[i:i + n] ** 2).mean()) / 32768 + 1e-6) for i in range(0, len(x) - n, n)]); cuts = []
    for k, (p, q) in enumerate(zip(W, W[1:])):
        if k in keep: continue
        i0, i1 = int((p[1] + L + .04) * 100), int((q[2] + L - .04) * 100); best = (0, 0); s = None      # the longest quiet stretch from inside one word to inside the next, so that slightly wrong word times do no harm
        for i in range(i0, min(i1, len(E)) + 1):
            if i < min(i1, len(E)) and E[i] < -45: s = i if s is None else s
            elif s is not None: best = max(best, (i - s, s)); s = None
        d, s = best
        if d / 100 > G + .03 and abs((s + d / 2) / 100 - L - (p[2] + q[1]) / 2) < .4: cuts.append((s / 100 + G / 2, (s + d) / 100 - G / 2))
    y = []; t = 0; f = int(sr * .004); r = np.linspace(0, 1, f)[:, None]
    for u, v in cuts + [(len(x) / sr, None)]:
        seg = x[int(t * sr):int(u * sr)].copy()
        if y: seg[:f] *= r
        if v is not None: seg[-f:] *= r[::-1]
        y.append(seg); t = v
    m = lambda t: t - sum(min(v, max(u, t)) - u for u, v in cuts); y = np.concatenate(y); o = wave.open(f"{B}/{l}.wav", "wb"); o.setnchannels(c); o.setsampwidth(2); o.setframerate(sr); o.writeframes(y.round().astype(np.int16).tobytes()); o.close()
    j["words"] = [[a_, round(m(b + L) - L, 3), round(m(e + L) - L, 3)] for a_, b, e in W]; old = j["end"]; j["end"] = round(m(old), 3); json.dump(j, open(f"{B}/w_{l}.json", "w", encoding="utf8"), ensure_ascii=False); print(l, f"{old - L:.2f} -> {j['end'] - L:.2f} s, {len(cuts)} pauses")
