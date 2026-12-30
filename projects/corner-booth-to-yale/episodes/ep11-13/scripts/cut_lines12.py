"""cut_lines12.py : the approved rewrite of Snow Day leaves the biology cards out. Two recorded lines are cut between words; nothing is recorded again."""
import sys, os, json, wave, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/lib"]; import manifest as M, mk_ep12 as K
C = f"{os.path.dirname(H)}/assets/voice_cache/"; Q = lambda i, t, d: dict(id=i, character=i[3:], text=t, delivery=d, voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + i[3:], language="English", speed="natural"))
OLD = {"02_leo": "leo_02_leo_5b3925c3f0e6", "06_leo": "leo_06_leo_0ae16f30b684"}; KEEP = {"02_leo": [(7, 14)], "06_leo": [(0, 6), (12, 18)]}; GAP = .12
for l in K.LINES:
    i = l[0]
    if i not in OLD: continue
    v = json.load(open(f"{C}{OLD[i]}.json")); w = wave.open(f"{C}{OLD[i]}.wav"); sr, ch = w.getframerate(), w.getnchannels(); B = w.getsampwidth(); b_ = np.frombuffer(w.readframes(w.getnframes()), np.uint8).reshape(-1, B); x = (sum(b_[:, q].astype(np.int64) << (8 * (q + 4 - B)) for q in range(B)).astype(np.uint32).view(np.int32) / 65536.).reshape(-1, ch); W = v["words"]; n = int(sr * .005); rms = lambda t: np.sqrt((x[max(0, int(t * sr) - n):int(t * sr) + n] ** 2).mean() + 1)
    def quiet(a, b): return min(np.arange(a, b, .002), key=rms)      # the quietest moment between two words
    Y, words, t = [], [], 0.
    for a, b in KEEP[i]:
        s = 0. if a == 0 else quiet(W[a - 1][2], W[a][1] + .02); e = len(x) / sr if b >= len(W) - 1 else quiet(W[b][2] - .02, W[b + 1][1] + .04)
        if a and not Y: s = max(s, W[a][1] - .10)
        if a and Y: s = max(s, W[a][1] - GAP / 2)
        g = x[int(s * sr):int(e * sr)].copy(); f = int(sr * .008); r = np.linspace(0, 1, f)[:, None]; g[:f] *= r; g[-f:] *= r[::-1]; words += [[q, round(p + t - s, 3), round(o + t - s, 3)] for q, p, o in W[a:b + 1]]; Y.append(g); t += len(g) / sr; print(i, "cut", round(s, 3), round(e, 3), "level at the cuts", round(rms(s)), round(rms(e - .004)))
        if (a, b) != KEEP[i][-1]: Y.append(np.zeros((int(sr * GAP / 2), ch))); t += int(sr * GAP / 2) / sr
    y = np.concatenate(Y); k = M.voice_key(Q(*l)); o = wave.open(f"{C}{k}.wav", "wb"); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr); o.writeframes(y.round().astype(np.int16).tobytes()); o.close(); words = [[q, round(float(p), 3), round(float(o_), 3)] for q, p, o_ in words]; json.dump(dict(v, text=l[1], lead=words[0][1], words=words, end=round(words[-1][2] + (v["end"] - W[-1][2]), 3)), open(f"{C}{k}.json", "w"), ensure_ascii=False); print(k, round(len(y) / sr, 2), words)
