"""checks3.py -> words of every line in the mix and alone, gaps, length, loudness, the hard points. Nobody listens here."""
import json, subprocess; from kit import *; from plan3 import P
J = json.load(open("../timing.json", encoding="utf-8")); X, VO = rd("mix/ep2_v3_mix.wav"), rd("mix/ep2_v3_voices.wav"); print(J["status"], "| samples", len(X), "wanted", J["frames"] * 2000); prev = 0.; tot = 0
for v in J["voices"]:
    a, b = v["start"], v["end"]; a_ = v["english_from"]; c = lambda x: hear(x[max(0, int((a_ - .08) * SR)):int((b + .12) * SR)])["text"].strip(); h, g = c(X), c(VO); w = norm(P[v["id"]]["say"]); e = wer(w, norm(h)); tot += e; print(f"{v['id']} {a:.2f}-{b:.2f}, silence before {a - prev:.2f} s, word errors in the mix {e}, alone {wer(w, norm(g))} | {h}", flush=True); prev = b
print("word errors in the mix:", tot)
v = next(v for v in J["voices"] if v["id"] == "4_mom"); [print("Mandarin opening,", n, ":", m.transcribe(np.pad(rs(x[int((v["start"] - .1) * SR):int((v["english_from"] - .05) * SR)], 16000), (4000, 6400)).astype(np.float32), language="zh", fp16=False, temperature=0)["text"]) for n, x in (("mix", X), ("alone", VO))]
for n, f in (("mix", "mix/ep2_v3_mix.wav"), ("voices", "mix/ep2_v3_voices.wav"), ("music and effects", "mix/ep2_v3_music_sfx.wav")):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf8", errors="replace").stderr.rsplit("Summary:", 1)[1]; print(n, [re.search(p, r)[1] for p in (r"I:\s+(\S+)", r"LRA:\s+(\S+)", r"Peak:\s+(\S+)")], "LUFS, range, true peak")
J_GAIN = json.load(open("mix/ep2_cues.json"))["gain"]; c = J["clips"]["s5b"]; o = c["start"]; FX_ = rd("mix/ep2_v3_music_sfx.wav"); lv = lambda x, a, b: 10 * np.log10(np.mean(x[int((o + a) * SR):int((o + b) * SR)] ** 2) + 1e-9); mixv = lambda a, b: 10 * np.log10(max(1e-9, np.mean(X[int((o + a) * SR):int((o + b) * SR)] ** 2)))
print("s5b, word: voice level minus slurp and violin", [(w[0], round(lv(VO, w[1], w[2]) + J_GAIN - lv(FX_, w[1], w[2]), 1)) for w in c["lines"][0]["words"]])
e = next(w[2] for w in c["lines"][0]["words"] if w[0] == "thing"); print("slurp in the gap after thing: %.1f dB, under tiny %.1f, under thing %.1f (effects track)" % (lv(FX_, e, e + .08), lv(FX_, .8, e - .51), lv(FX_, e - .5, e - .02)))
