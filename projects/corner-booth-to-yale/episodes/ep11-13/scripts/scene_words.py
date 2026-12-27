"""scene_words.py EP : the measured words of every line of an episode -> words11.json beside its scenes, so that the mouths and the camera follow the voices. Times start at the first word."""
import importlib, json, os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", H]; import manifest as M
E = sys.argv[1]; KK = importlib.import_module("mk_" + E); o = {}
for i, t, _ in KK.LINES:
    l = dict(character=i[3:], id=i, text=t, voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + i[3:], language="English", speed="natural")); v = M.J(f"{M.ROOT}/assets/voice_cache/{M.voice_key(l)}.json")
    o[E[2:] + i[:2]] = dict(take=v["source"], words=[[w.strip(".,!?—…'\"“”"), round(a - v["lead"], 3), round(b - v["lead"], 3)] for w, a, b in v["words"]])
json.dump(o, open(f"/tmp/e{E[2:]}/words11.json", "w", encoding="utf8"), ensure_ascii=False, indent=0); print(E, {k: os.path.basename(str(v["take"])) for k, v in o.items()})
