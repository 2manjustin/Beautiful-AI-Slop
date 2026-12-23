"""numbers of a built mix: check.py STUDIO_ROOT"""
import sys, json; sys.dont_write_bytecode = True; R = sys.argv[1]; sys.path[:0] = [R + "/scripts", R + "/scripts/lib"]; import manifest as M, sound_kit as K, numpy as np; E = M.Episode("ep03"); O = E.build + "/audio/"; v, m, bg = (K.load(O + f) for f in ("voices.wav", "mix.wav", "music_sfx.wav")); r = M.J(O + "report.json")
def lev(x, a, b): q = K.lk(x[max(0, K._n(a)):K._n(b)], .05); return 10 * np.log10(np.mean(10 ** (q[q > q.max() - 12] / 10)))
def pw(x, Q): return 10 * np.log10(np.average([10 ** (lev(x, a, b) / 10) for a, b in Q], weights=[b - a for a, b in Q]))
q = E.lines["5_leo"]["words"]; off = np.median([lev(m, a, b) - lev(v, a, b) for _, a, b in q])
for l in E.d["vo_lines"]:
    S = l.get("scream", []); W = [(p, q, any(a <= i <= b for a, b in S), "bleep" in M.plain(w), w) for i, (w, p, q) in enumerate(l["words"])]; T = [w[:2] for w in W if not w[2]]; C = [w[:2] for w in W if w[2] and not w[3]]; lo = min(((lev(v, *w[:2]) + off - lev(bg, *w[:2])), M.plain(w[4])) for w in W if not w[3])
    print(l["id"], f"{l['start']:.2f}-{l['end']:.2f} talking {pw(m, T):.1f}" + (f" scream {pw(m, C):.1f} = +{pw(m, C) - pw(m, T):.1f} dB" if C else ""), f"| lowest word over background {lo[0]:.1f} ({lo[1]})")
f = {(l["id"], M.plain(w[0])): w for l in E.d["vo_lines"] for w in l["words"]}; print("bleep", [round(x, 2) for x in f["4_leo", "fbleeping"][1:]], "Crab", round(f["6_leo", "crab"][1], 2), "I/literally", round(f["4_leo", "literally"][1], 2), "zero", round(f["4_leo", "zero"][1], 2)); [print("CAP", c["t0"], c["t1"], c["text"].encode("ascii", "ignore").decode(), c["color"]) for c in E.captions() if c["color"] == "#FF4F62"]; print("RESULT", r["lufs"], r["true_peak"], r["clicks"], r["warnings"], r["mute_windows"])
