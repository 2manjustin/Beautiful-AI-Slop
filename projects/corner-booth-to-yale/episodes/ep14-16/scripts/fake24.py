"""fake24.py MODULE [ID=OLD_CACHE_BASE ..]: placeholder word times (no sound) for a new script, real takes where they exist. Never final: qa_check refuses the source 'placeholder'"""
import sys, os, re, json, shutil, importlib; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", H]; import manifest as M, sound_kit as S, numpy as np
K = importlib.import_module(sys.argv[1]); OLD = dict(a.split("=") for a in sys.argv[2:])
for i, t, _ in K.LINES:
    l = dict(character=i[3:], id=i, text=t, voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + i[3:], language="English", speed="natural")); f = f"{M.ROOT}/assets/voice_cache/{M.voice_key(l)}"
    if i in OLD: o = f"{M.ROOT}/assets/voice_cache/{OLD[i]}"; shutil.copy(o + ".wav", f + ".wav"); d = json.load(open(o + ".json", encoding="utf8")); d["line"] = i; M.dump(f + ".json", d); continue
    if os.path.exists(f + ".json") and json.load(open(f + ".json", encoding="utf8"))["source"] != "placeholder": continue
    a = .1; W = []
    for w in M.tokens(t): d = max(.13, len(w.strip(".,!?…")) * .047 + .06); W.append([w, round(a, 3), round(a + d, 3)]); a += d + .015 + (.17 if w[-1] in ".!?:" else 0)
    e = W[-1][2]; n = int((e + .2) * S.SR); S.save(f + ".wav", 1e-4 * np.random.default_rng(1).standard_normal((n, 2))); M.dump(f + ".json", dict(line=i, text=t, lead=.1, end=e, words=W, heard="", source="placeholder"))
J = {}
for i, t, _ in K.LINES:
    l = dict(character=i[3:], id=i, text=t, voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + i[3:], language="English", speed="natural")); d = json.load(open(f"{M.ROOT}/assets/voice_cache/{M.voice_key(l)}.json", encoding="utf8")); J[sys.argv[1][-2:] + i[:2]] = dict(words=[[w.strip(".,!?…"), round(a - d["lead"], 3), round(b - d["lead"], 3)] for w, a, b in d["words"]])
n = sys.argv[1][-2:]; json.dump(J, open(f"/tmp/e{n}/words{n}.json", "w", encoding="utf8"))
