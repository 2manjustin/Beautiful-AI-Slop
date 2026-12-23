"""own.py TAG SEED "LINE=mix,mix,..;.." : Leo's lines acted like the user's own recording of the same line. a = share of the recording's voice print (0 = pure Leo)"""
import sys, time, json, os, torch, copy, soundfile as sf; sys.path.insert(0, "D:/AI slop for claude/VoiceStudio/scripts"); from common import load, ROOT
H = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream"; T0 = time.time(); tag, seed, spec = sys.argv[1:4]
SPOKE = {"1": "GETTING GEEKED to write my YALE ESSAY just RUINED my ENTIRE LIFE!", "4": "TWELVE MINUTES! SIX HUNDRED FIFTY WORDS! ZERO BACKSPACE! PURE FUCKING SHAKESPEARE! I LITERALLY told NEW HAVEN to BUILD MY STATUE!", "6": "WHY are there THREE PARAGRAPHS claiming I'm a CRAB RANGOON DEEP-FRIED at 375 DEGREES?!"}
OUT = dict(SPOKE)
import numpy as _n; OUT["1"] = "GETTING GEEKED to write my YALE ESSAY just RUINED my ENTIRE LIFE!"
m = load("Qwen3-TTS-12Hz-1.7B-Base"); V = ROOT + "/voices/leo"; T = json.load(open(V + "/voice.json", encoding="utf8"))["text"]; leo = m.create_voice_clone_prompt(ref_audio=V + "/voice.wav", ref_text=T, x_vector_only_mode=False)[0]; C = {l: m.create_voice_clone_prompt(ref_audio=dict(zip("146", ["D:/AI slop for claude/render_work/swarm/look4/E3_v3/mad_vc/" + x for x in ("cbg/1_leo_user_s2.wav", "grid/4_leo_o0E30.wav", "grid/6_leo_t1L30.wav")]))[l], ref_text=SPOKE[l], x_vector_only_mode=False)[0] for l in "146"}; jf = f"{H}/takes/OWN.json"
for g in spec.split(";"):
    l, g = g.split("="); A = g.split(","); J = []
    for a in A:
        p = copy.copy(C[l]); a_ = float(a.strip("B")); p.ref_spk_embedding = (1 - a_) * leo.ref_spk_embedding + a_ * C[l].ref_spk_embedding
        if a[-1] == "B": p.ref_code = torch.cat([leo.ref_code, p.ref_code], 0); p.ref_text = T + " " + SPOKE[l]
        J.append(p)
    torch.manual_seed(int(seed)); ws, sr = m.generate_voice_clone(text=[OUT[l]] * len(J), language=["English"] * len(J), voice_clone_prompt=J, max_new_tokens=115, temperature=float(os.environ.get("TEMP_", .9))); R = json.load(open(jf)) if os.path.exists(jf) else {}
    for k, (a, w) in enumerate(zip(A, ws)): f = f"{l}_leo_OWN_{tag}{k + 1}s{seed}"; sf.write(f"{H}/takes/{f}.wav", w, sr); R[f] = dict(sec=round(len(w) / sr, 2), a=a, text=OUT[l]); print("TAKE", f, R[f]["sec"], "a", a, round(time.time() - T0), flush=True)
    json.dump(R, open(jf, "w"), indent=1)
print("RESULT", round(time.time() - T0), flush=True)
