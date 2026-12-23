"""alt.py TAG SEED "KEY=n,..;.." : KEY 1w 3w 6w = whole line in one go, reference = line 4 with the switch normal/scream/normal; 1t 3t 6t = only the screamed end, reference = the screamed line 4. Voice print 100 % Leo."""
import sys, time, json, torch, soundfile as sf, copy; sys.path.insert(0, "D:/AI slop for claude/VoiceStudio/scripts"); from common import load, ROOT
H = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream"; T0 = time.time(); tag, seed, spec = sys.argv[1:4]
RT = {"w": "Twelve minutes. Six hundred fifty words. Zero backspace. PURE FUCKING SHAKESPEARE! I literally told New Haven to build my statue.", "t": "TWELVE MINUTES! SIX HUNDRED FIFTY WORDS! ZERO BACKSPACE! PURE FUCKING SHAKESPEARE! I LITERALLY told NEW HAVEN to BUILD MY STATUE!"}
TX = {"1w": "Getting geeked to write my Yale essay just RUINED MY ENTIRE LIFE!", "3w": "I walked back into Booth Four... started hearing colors... and unlocked the GREATEST ESSAY IDEA IN HUMAN HISTORY!", "6w": "Why are there three paragraphs claiming I'm a CRAB RANGOON DEEP-FRIED AT 375 DEGREES?!", "1t": "RUINED MY ENTIRE LIFE!", "3t": "GREATEST ESSAY IDEA IN HUMAN HISTORY!", "6t": "CRAB RANGOON DEEP-FRIED AT 375 DEGREES?!"}
m = load("Qwen3-TTS-12Hz-1.7B-Base"); leo = m.create_voice_clone_prompt(ref_audio=ROOT + "/voices/leo/voice.wav", x_vector_only_mode=True)[0].ref_spk_embedding; C = {}
for k, f in (("w", "H4"), ("t", "S4")): C[k] = m.create_voice_clone_prompt(ref_audio=f"{H}/hyb/{f}.wav", ref_text=RT[k], x_vector_only_mode=False)[0]; C[k].ref_spk_embedding = leo
for g in spec.split(";"):
    k, n = g.split("="); n = int(n); torch.manual_seed(int(seed)); ws, sr = m.generate_voice_clone(text=[TX[k]] * n, language=["English"] * n, voice_clone_prompt=[C[k[1]]] * n, max_new_tokens=110)
    for i, w in enumerate(ws): f = f"{k[0]}_leo_ALT_{k[1]}{tag}{i + 1}"; sf.write(f"{H}/takes/{f}.wav", w, sr); print("TAKE", f, round(len(w) / sr, 2), round(time.time() - T0), flush=True)
print("RESULT", round(time.time() - T0), flush=True)
