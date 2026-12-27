"""put_voices.py EP PICKS.json : chosen recordings -> voice cache, also parts of one recording for two lines or a line that is cut off mid-sentence.
PICKS.json: {"08_leo": {"wav": "/path/x.wav", "words": "/path/w_x.json", "first": 0, "last": 3}}   first/last = words of the recording that belong to this line (leave out = all)
The words file has "lead" (second at which the voice starts), "end" and "words" [[word, start, end]] counted from lead."""
import importlib, json, os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", H]; import manifest as M, sound_kit as S
def main(ep, picks):
    K = importlib.import_module("mk_" + ep); P = json.load(open(picks, encoding="utf8"))
    for i, t, _ in K.LINES:
        if i not in P: print("no recording:", i); continue
        p = P[i]; v = json.load(open(p["words"], encoding="utf8")); T = M.tokens(t); A = [[w, a + v["lead"], b + v["lead"]] for w, a, b in v["words"]]
        W = A[p.get("first", 0):(p["last"] + 1 if "last" in p else None)]; o = []; j = 0
        for a in T:      # Four-Twelve may be one word on the page and two in the voice
            n = 1 if len(W) == len(T) else len(a.strip(".,!?—").replace("—", "-").split("-")); q = W[j:j + n]; j += n; o.append([a, q[0][1], q[-1][2]])
        if j != len(W): sys.exit(f"STOP {i}: {len(T)} words on the page, {len(W)} in the recording: {[w[0] for w in W]}")
        x = S.load(p["wav"]); k0, k1 = p.get("first", 0), p.get("last", len(A) - 1); end = min(v["end"], len(x) / S.SR) if k1 == len(A) - 1 else A[k1][2]
        z = min(len(x) / S.SR, end + .05) if k1 == len(A) - 1 else min(end + .03, A[k1 + 1][1]); s0 = max(0., o[0][1] - .02) if k0 == 0 else max(A[k0 - 1][2], o[0][1] - .03)
        x = S.fades(x[S._n(s0):S._n(z)], .003, .01 if k1 == len(A) - 1 else .02); l = dict(character=i[3:], id=i, text=t, voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + i[3:], language="English", speed="natural")); f = f"{M.ROOT}/assets/voice_cache/{M.voice_key(l)}"
        o = [[a, round(b - s0, 3), round(c - s0, 3)] for a, b, c in o]; S.save(f + ".wav", x); M.dump(f + ".json", dict(line=i, text=t, lead=o[0][1], end=round(end - s0, 3), words=o, heard="", source=p["wav"])); print(i, round(end - s0 - o[0][1], 2), os.path.basename(p["wav"]))
if __name__ == "__main__": main(*sys.argv[1:3])
