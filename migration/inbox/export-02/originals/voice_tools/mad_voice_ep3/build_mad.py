"""full Episode 3 mix from the PROPOSAL (mad_mix/ep03_proposed.json), background as approved; studio/ is only read. build_mad.py [UP]
line field "scream": [first word, last word]. The talking of such a line sits at the usual level, the screamed words stay UP dB louder (default: as line 4 has it by itself); no levelling between the two"""
import sys, os, inspect, json; sys.dont_write_bytecode = True; W = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/mad_mix"; sys.path[:0] = ["D:/AI slop for claude/studio/scripts", "D:/AI slop for claude/studio/scripts/lib"]; av, sys.argv = sys.argv, ["build_audio.py", "ep03"]
import build_audio as BA, manifest as M, sound_kit as K, numpy as np; os.makedirs(W + "/cache", exist_ok=True)
s = inspect.getsource(M.Episode).replace('f"{ROOT}/config/{ep}.json"', f'"{W}/ep03_proposed.json"').replace('f"{ROOT}/build/{ep}"', f'"{W}/build"').replace('f"{ROOT}/assets/voice_cache/{l[\'key\']}.wav"', f'next((p for p in (f"{{ROOT}}/assets/voice_cache/{{l[\'key\']}}.wav",) if os.path.exists(p)), f"{W}/cache/{{l[\'key\']}}.wav")')
assert s.count(W) == 3, s.count(W); a = 'red = red or plain(w) == yell'; assert a in s; s = s.replace(a, 'red = (l["scream"][0] <= k <= l["scream"][1]) if l.get("scream") else (red or plain(w) == yell)'); exec(s, M.__dict__); E = M.Episode("ep03")
for i in E.missing: l = E.lines[i]; assert l["wav"].startswith(W); BA.store(l, l["import_from"], l["import_from"])
E = M.Episode("ep03"); assert not E.missing; bw = next(w for w in E.lines["4_leo"]["words"] if "bleep" in M.plain(w[0])); bl = next(s for s in E.d["sfx"] if s["sound"] == "bleep_1khz"); bl["opts"]["length"] = round(bw[2] - bw[1], 3); s5 = E.shot["s5b"]; old_b = dict(s5["beats"]); s5["beats"].update(bleep=round(bw[1] - s5["start"], 3), bleep_end=round(bw[2] - s5["start"], 3)); print("bleep film", round(bw[1], 3), round(bw[2], 3), "s5b beats", old_b, "->", s5["beats"])
d_ = M.J(f"{W}/ep03_proposed.json"); next(s for s in d_["sfx"] if s["sound"] == "bleep_1khz")["opts"]["length"] = bl["opts"]["length"]; next(c for c in d_["shots"] if c["id"] == "s5b")["beats"].update(s5["beats"]); M.dump(f"{W}/ep03_proposed.json", d_); print("Crab film", next((round(w[1], 3) for w in E.lines["6_leo"]["words"] if M.plain(w[0]) == "crab")), "approved 31.39"); old = BA.prep; SC = {l["wav"]: l for l in E.d["vo_lines"] if l.get("scream")}; INFO = {}
def lev(x, a, b): q = K.lk(x[max(0, K._n(a)):K._n(b)], .05); return 10 * np.log10(np.mean(10 ** (q[q > q.max() - 12] / 10)))
def pw(x, Q): return 10 * np.log10(np.average([10 ** (lev(x, a, b) / 10) for a, b in Q], weights=[b - a for a, b in Q]))
def parts(l, t0): r = range(l["scream"][0], l["scream"][1] + 1); w = [(a - t0, b - t0, "bleep" in M.plain(z)) for z, a, b in l["words"]]; return [q[:2] for i, q in enumerate(w) if i not in r], [q[:2] for i, q in enumerate(w) if i in r and not q[2]]
def ld(p): x = K.load(p).mean(1); return np.repeat(x[:, None], 2, 1).copy()
def gap(l): x = ld(l["wav"]); n, c = parts(l, l["t"]); return pw(x, c) - pw(x, n)
UP = float(av[1]) if len(av) > 1 else 0.; print("scream over talking in the takes, dB:", {l["id"]: round(float(gap(l)), 1) for l in SC.values()})
def prep(path, gain=0):
    if path not in SC: return old(path, gain)
    l = SC[path]; x = ld(path); nor, scr = parts(l, l["t"]); n0, s0 = pw(x, nor), pw(x, scr); add = 0. if len(av) < 2 else UP - (s0 - n0); t = np.arange(len(x)) / K.SR; a, b = scr[0][0], scr[-1][1]
    g = -18. - n0 + add * np.clip(np.minimum(t - a + .03, b + .15 - t) / .03, 0, 1); INFO[l["id"]] = dict(by_itself=round(s0 - n0, 1), added=round(add, 1)); return K.limit(K.fades(x * K.db(g + gain)[:, None], .004, .02), -3.5, .05)
BA.prep = prep; R = E.build + "/audio/report.json"; os.path.exists(R) and os.remove(R); BA.mix(E); O = E.build + "/audio/"; v, m, bg = (K.load(O + f) for f in ("voices.wav", "mix.wav", "music_sfx.wav")); r = json.load(open(R, encoding="utf8"))
off = lev(m, *E.lines["2_leo"]["words"][0][1:]) - lev(v, *E.lines["2_leo"]["words"][0][1:])      # voices.wav is before the master gain
for l in E.d["vo_lines"]:
    n, c = parts(l, 0) if l.get("scream") else ([(p, q) for _, p, q in l["words"]], []); vb = [lev(v, p, q) + off - lev(bg, p, q) for z, p, q in l["words"] if "bleep" not in M.plain(z)]
    print(l["id"], f"{l['start']:.2f}-{l['end']:.2f}", INFO.get(l["id"], ""), "| in the mix: talking", round(pw(m, n), 1), "screamed", round(pw(m, c), 1) if c else "-", "| voice over background, lowest word", round(min(vb), 1), flush=True)
M.dump(W + "/captions.json", E.captions()); [print("CAP", c["t0"], c["t1"], c["text"], c["color"]) for c in E.captions()]; print("clicks", r["clicks"], "warnings", r["warnings"]); print("RESULT", r["lufs"], "LUFS, peak", r["true_peak"])
