"""Episode 3 locked as v4 (user: good enough): one fixed gain per screamed line, exactly the one of ep3_full_mad_v4 -> studio/config/ep03.json from the backup"""
import sys, os; sys.dont_write_bytecode = True; S = "D:/AI slop for claude/studio"; W = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/mad_mix"; sys.path.insert(0, S + "/scripts/lib"); import manifest as M, sound_kit as K, numpy as np
f = S + "/scripts/build_audio.py"; s = open(f, encoding="utf-8", newline="").read(); a = '    if l and l.get("scream"):      # the scream'; n = "\r\n" if "\r\n" in s else "\n"
if "file_gain" not in s: assert s.count(a) == 1; s = s.replace(a, '    if l and "file_gain" in l: return K.limit(K.fades(x * K.db(l["file_gain"] + gain), .004, .02), -3.5, .05)      # a locked take: one fixed gain in dB' + n + a).replace('l.get("gain", 0), l.get("echo"), *(', 'l.get("gain", 0), l.get("echo"), *([l["file_gain"]] if "file_gain" in l else []), *('); open(f, "w", encoding="utf-8", newline="").write(s)
def lev(x, a, b): q = K.lk(x[max(0, K._n(a)):K._n(b)], .05); return 10 * np.log10(np.mean(10 ** (q[q > q.max() - 12] / 10)))
def pw(x, Q): return 10 * np.log10(np.average([10 ** (lev(x, a, b) / 10) for a, b in Q], weights=[b - a for a, b in Q]))
d = M.J(W + "/backup_studio_1223/ep03.json"); v = M.J(W + "/v4/ep03_proposed.json"); T = {l["id"]: l for l in M.J(W + "/v4/timing_v4.json")["lines"]}; L = {l["id"]: l for l in v["vo_lines"]}
for l in d["vo_lines"]:
    i = l["id"]; l["at"] = L[i]["at"]
    if i in ("1_leo", "4_leo", "6_leo"):
        p = f"{W}/v4/{i}_v4.wav"; q = L[i]; r = q["scream"]; x = K.load(p).mean(1); x = np.repeat(x[:, None], 2, 1).copy(); lead = M.J([g for g in __import__("glob").glob(f"{W}/cache/leo_{i}_*.json") if "s1/" in M.J(g)["source"]][0]); w = lead["words"]; g = -18. - pw(x, [z[1:] for k, z in enumerate(w) if not r[0] <= k <= r[1]])
        l.update(text=q["text"], scream=[r], file_gain=round(float(g), 3), import_from=p, take=os.path.basename(p) + "_" + M.sha(open(p, "rb").read().hex())[:8]); i == "1_leo" and l.pop("say", None); print(i, l["at"], r, l["file_gain"])
b = next(s for s in d["sfx"] if s["sound"] == "bleep_1khz"); vb = next(s for s in v["sfx"] if s["sound"] == "bleep_1khz"); b["at"], b["opts"]["length"] = vb["at"], vb["opts"]["length"]; print("bleep", vb); M.dump(S + "/config/ep03.json", d); print("RESULT")
