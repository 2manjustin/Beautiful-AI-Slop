"""s5.py TAG SEED "LINE=ref:a,..;LINE=.." [text variant] : second generation. The passage is one of OUR takes that is already strained and still Leo, so its sound is Leo's too; voice print = (1-a) Leo + a that take."""
import sys, time, json, os, torch, copy, soundfile as sf, torch.nn.functional as F; sys.path.insert(0, "D:/AI slop for claude/VoiceStudio/scripts"); from common import load, ROOT
H = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream"; T0 = time.time(); tag, seed, spec = sys.argv[1:4]; one = "Getting geeked to write my Yale essay just ruined my entire future"
LN = {"1": one + "!!", "q": one + "?!", "c": "Getting geeked to write my Yale essay just ruined my ENTIRE FUTURE!", "4": "Twelve minutes! Six hundred fifty words! Zero backspace! Pure fucking Shakespeare! I literally told New Haven to build my statue!", "d": "Twelve minutes! Six hundred fifty words! Zero backspace! Pure fucking SHAKESPEARE!! I literally told New Haven to build my statue!", "6": "Why are there three paragraphs claiming I'm a Crab Rangoon deep-fried at 375 degrees?!"}
SAID = {"1": one + "!", "4": LN["4"], "6": LN["6"]}; m = load("Qwen3-TTS-12Hz-1.7B-Base"); V = ROOT + "/voices/leo"; leo = m.create_voice_clone_prompt(ref_audio=V + "/voice.wav", x_vector_only_mode=True)[0].ref_spk_embedding; C = {}
def cl(n):
    if n not in C: C[n] = m.create_voice_clone_prompt(ref_audio=f"{H}/takes/{n}.wav", ref_text=SAID[n[0]], x_vector_only_mode=False)[0]
    return C[n]
jf = f"{H}/takes/S5.json"
for g in spec.split(";"):
    l, g = g.split("="); J = []
    for q in g.split(","): n, a = q.split(":"); p = copy.copy(cl(n)); p.ref_spk_embedding = (1 - float(a)) * leo + float(a) * p.ref_spk_embedding; J.append((n, a, p))
    torch.manual_seed(int(seed)); ws, sr = m.generate_voice_clone(text=[LN[l]] * len(J), language=["English"] * len(J), voice_clone_prompt=[p for *_, p in J], max_new_tokens=105); R = json.load(open(jf)) if os.path.exists(jf) else {}
    for k, ((n, a, _), w) in enumerate(zip(J, ws)): f = f"{dict(q='1', c='1', d='4').get(l, l)}_leo_S5_{tag}{l}{k + 1}s{seed}"; sf.write(f"{H}/takes/{f}.wav", w, sr); R[f] = dict(sec=round(len(w) / sr, 2), ref=n, a=a, text=LN[l]); print("TAKE", f, R[f]["sec"], n, a, round(time.time() - T0), flush=True)
    json.dump(R, open(jf, "w"), indent=1)
print("RESULT", round(time.time() - T0), flush=True)
