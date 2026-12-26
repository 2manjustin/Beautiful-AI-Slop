"""picked takes and their measured words -> voice cache: voices.py ep11 words11.json DIR_WITH_WAVS. Also writes the mouth words for the scenes (words11.json)."""
import sys, os, json, importlib; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", H]; import manifest as M, sound_kit as S
E = sys.argv[1]; KK = importlib.import_module("mk_" + E); D = json.load(open(sys.argv[2], encoding="utf8"))
for i, t, _ in KK.LINES:
    l = dict(character=i[3:], id=i, text=t, voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + i[3:], language="English", speed="natural")); f = f"{M.ROOT}/assets/voice_cache/{M.voice_key(l)}"; T = M.tokens(t); k = next(k for k in D if k.startswith(E[2:] + i)); v = D[k]; W = v["words"]; lead = v["lead"]
    if len(W) != len(T):      # Four-Twelve is one word on the page and two in the voice
        o = []; j = 0
        for a in T:
            n = len(a.strip(".,!?—").replace("—", "-").split("-")); q = W[j:j + n]; j += n; o.append([a, q[0][1], q[-1][2]])
        assert j == len(W), (i, T, W); W = o
    x = S.load(f"{sys.argv[3]}/{k}.wav"); S.save(f + ".wav", x); M.dump(f + ".json", dict(line=i, text=t, lead=lead, end=v["end"], words=[[a, round(b + lead, 3), round(c + lead, 3)] for a, (_, b, c) in zip(T, W)], heard="", source=v["wav"])); print(i, k, round(v["end"] - lead, 2))
