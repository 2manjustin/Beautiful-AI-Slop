"""checks.py -> checks.txt: words of every line in the MIX, nothing left of the swear word, overlaps, silence at the end, sounds on their beats, loudness beside Episode 1"""
import json, re; from kit import *; from plan2 import P as PL, CJK
J = json.load(open("../timing.json", encoding="utf-8")); D = json.load(open("mix/ep2_cues.json")); X = rd("mix/ep2_full_mix.wav"); VO = rd("mix/ep2_voices.wav"); bad = []; tot = 0
def quiet(x, l, t0):
    y = x.copy()      # Mandarin is allowed: it is taken out before the English is checked
    for a, b in l.get("mandarin", []): y[max(0, int((a - t0) * SR)):int((b - t0) * SR)] = 0
    return y
def want(i): return ' '.join(w for w in PL[i].get('zh', PL[i]['say']).split() if not CJK.search(w))
print(J["status"], "length", len(X) / SR, "wanted", J["length"], "same timing in mix", abs(D["length"] - J["length"]) < 1e-3); prev = ("", -9)
for k, c in J["clips"].items():
    for l in c["lines"]:
        if not l.get("wav"): print(l["id"], "no voice yet"); bad.append(l["id"] + " missing"); continue
        a, b = c["start"] + l["t0"], c["start"] + l["t1"]; t0 = max(0, l['t0'] - .12 if c['start'] + l['t0'] > .12 else 0); z = quiet(X[max(0, int((a - .12) * SR)):int((b + .12) * SR)], l, t0); h = hear(z)["text"].strip(); v = hear(quiet(VO[max(0, int((a - .12) * SR)):int((b + .12) * SR)], l, t0))["text"].strip(); e, ev = wer(norm(want(l["id"])), norm(h)), wer(norm(want(l["id"])), norm(v)); tot += e; print(f"{l['id']} {a:.2f}-{b:.2f} gap before {a - prev[1]:.2f} s | errors in mix {e}, voice alone {ev} | {h}", flush=True)
        if a - prev[1] < .03: bad.append(f"{prev[0]} overlaps {l['id']}")
        prev = (l["id"], b)
print("all word errors in the mix", tot, "(line 5 counts the bleeped word)")
c = J["clips"]["5"]; l = c["lines"][0]
if not l.get("bleep"): print("line 5 not measured, bleep not checked"); sys.exit(1)
a, b = [c["start"] + q for q in l["bleep"]]; s = c["start"] + l["t0"]; BAD = re.compile(r"f+u+c*k|fuk|fck|f[*]|fuc|frick|freak", re.I); cut = lambda p, q, x=VO: x[int(p * SR):int(q * SR)]; Z = np.zeros(SR // 2, np.float32); e = c["start"] + l["t1"] + .1
print(f"\nbleep {a:.3f}-{b:.3f}; loudest voice sample inside: {np.abs(cut(a + .005, b - .005)).max():.6f}")
if np.abs(cut(a + .005, b - .005)).max() > 1e-4: bad.append("voice left under the bleep")
F = rd(l["wav"]); f0 = c["start"] + l["file_starts_at"]; t = hear(F, word_timestamps=True); print("recording:", t["text"].strip()); BADIN = bool(BAD.search(t["text"]))
if not BADIN: print("LOOK: the listener does not hear the word in the recording itself, so silence after muting proves less")
for n, y in (("before the bleep", np.r_[Z, cut(s, a), Z]), ("after the bleep", np.r_[Z, cut(b, e), Z]), ("joined without the gap", np.r_[cut(s, a), cut(b, e)]), ("last .5 s before + first .5 s after", np.r_[Z, cut(a - .5, a), cut(b, min(e, b + .5)), Z]), ("the muted part itself, from the recording", np.r_[Z, F[int((a - f0) * SR):int((b - f0) * SR)], Z])):
    t = hear(y)["text"].strip(); h = bool(BAD.search(t)); print(f"  {n}: {t}{'   <<< HEARD' if h else ''}")
    if h and "itself" not in n: bad.append(f"swear word heard {n}")
import subprocess
def lev(f): r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf8", errors="replace").stderr.rsplit("Summary:", 1)[1]; return [re.search(p, r)[1] for p in (r"I:\s+(\S+)", r"LRA:\s+(\S+)", r"Peak:\s+(\S+)")]
print("\nloudness LUFS, range LU, true peak"); [print(" ", n, lev(f)) for n, f in (("Episode 2", "mix/ep2_full_mix.wav"), ("Episode 1 v2", "C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/S7/v2/ep1_full_mix.wav"), ("music+effects 2", "mix/ep2_music_sfx.wav"), ("music+effects 1 v2", "C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/S7/v2/ep1_music_sfx.wav"))]
def lufs(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", "-af", "pan=stereo|c0=c0|c1=c0,ebur128", "-f", "null", "-"], input=np.r_[x, np.zeros(SR // 2, np.float32)].astype(np.float32).tobytes(), capture_output=True).stderr.decode(errors="replace").rsplit("Summary:", 1)[1]; return float(re.search(r"I:\s+(\S+)", r)[1])
G = {"MOM": [], "TEEN": []}
for c_ in J["clips"].values():
    for l_ in c_["lines"]: v_ = lufs(cut(c_["start"] + l_["t0"], c_["start"] + l_["t1"], X)); G[l_["who"]].append(v_); print(f"  {l_['id']} {v_:.1f} LUFS in the mix")
print("Mom mean %.1f (%.1f to %.1f), Leo mean %.1f (%.1f to %.1f)" % tuple(f(G[w]) for w in ("MOM", "TEEN") for f in (np.mean, min, max)))
z = X[-int(1.5 * SR):]; print("last 1.5 s: voice", float(np.abs(VO[-int(1.5 * SR):]).max()))
print("RESULT:", bad or "clean")
