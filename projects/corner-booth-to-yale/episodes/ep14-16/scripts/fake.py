"""placeholder word times (no sound) until the real voices are there"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", H]; import manifest as M, sound_kit as S, numpy as np, re
import importlib; K = importlib.import_module("mk_" + (sys.argv[1:] or ["ep11"])[0])
for i, t, _ in K.LINES:
    ws = [w for w in re.split(r"[\s—]+", t) if w]; r = 3.3; a = .1; W = []
    for w in ws: d = max(.12, len(w) * .045 + .05); W.append([w, round(a, 3), round(a + d, 3)]); a += d + .015 + (.18 if w[-1] in ".!?" else 0)
    l = dict(character=i[3:], id=i, text=t, voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + i[3:], language="English", speed="natural")); f = f"{M.ROOT}/assets/voice_cache/{M.voice_key(l)}"; e = W[-1][2]
    S.save(f + ".wav", np.zeros((int((e + .2) * S.SR), 2)) + 1e-4 * np.random.default_rng(1).standard_normal((int((e + .2) * S.SR), 2))); M.dump(f + ".json", dict(line=i, text=t, lead=.1, end=e, words=W, heard="", source="placeholder"))
