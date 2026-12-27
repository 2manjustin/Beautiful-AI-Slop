"""rekey.py MODULE: the same takes under the names that the new pronunciation list gives them"""
import sys, os, glob, json, shutil, importlib; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", H]; import manifest as M
D = [(p, json.load(open(p, encoding="utf8"))) for p in sorted(glob.glob(M.ROOT + "/assets/voice_cache/*.json"), key=os.path.getmtime)]
for i, t, _ in importlib.import_module(sys.argv[1]).LINES:
    l = dict(character=i[3:], id=i, text=t, voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + i[3:], language="English", speed="natural")); f = f"{M.ROOT}/assets/voice_cache/{M.voice_key(l)}"
    if not os.path.exists(f + ".json"): o = [p for p, d in D if d.get("line") == i and d.get("text") == t][-1]; shutil.copy(o, f + ".json"); shutil.copy(o[:-5] + ".wav", f + ".wav"); print(i)
