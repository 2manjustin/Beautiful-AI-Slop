"""ep4leo.py TAG SEED "JOB=n,.." : Leo's lines of Episode 4. JOB = line + reference: s = approved Episode 3 line 4 (talk, scream, talk), d = lines 1 and 4, y = the scream alone, c = his locked calm clip. Voice print always 100 % Leo."""
import sys, time, json, torch, soundfile as sf; sys.path.insert(0, "D:/AI slop for claude/VoiceStudio/scripts"); from common import load, ROOT
H = "D:/AI slop for claude/render_work/swarm/look4/E4_v3/leo_voice"; T0 = time.time(); tag, seed, spec = sys.argv[1:4]; V = ROOT + "/voices/leo"
P = "PURE FUCKING SHAKESPEARE!"; L4 = f"Twelve minutes. Six hundred fifty words. Zero backspace. {P} I literally told New Haven to build my statue."
REF = {"s": ("sw4", L4), "d": ("sw41", "Getting geeked to write my Yale essay just RUINED MY ENTIRE LIFE! " + L4), "y": ("yell", f"{P} {P}")}
TX = {"1": "This screaming baby is the reason I just CAUGHT A FELONY! while studying for Yale.", "2": "And the parents? Just scrolling TikTok like nothing's happening.", "4": "How the fuck is that MY FUCKING PROBLEM?! I didn't birth it!", "4b": "HOW THE FUCK IS THAT MY FUCKING PROBLEM?! I didn't birth it.", "7": "You know what? Fine. Let's test projectile motion.", "8": "FOR YALE!", "9": "Peace. Quiet. Five-star Yelp review secured.", "10": "Also, I might've just ruined my Yale background check."}
m = load("Qwen3-TTS-12Hz-1.7B-Base"); C = {"c": m.create_voice_clone_prompt(ref_audio=V + "/voice.wav", ref_text=json.load(open(V + "/voice.json", encoding="utf8"))["text"], x_vector_only_mode=False)[0]}
for k, (f, t) in REF.items(): C[k] = m.create_voice_clone_prompt(ref_audio=f"{H}/{f}.wav", ref_text=t, x_vector_only_mode=False)[0]; C[k].ref_spk_embedding = C["c"].ref_spk_embedding
for g in spec.split(","):
    j, n = g.split("="); n = int(n); l, k = j[:-1], j[-1]; torch.manual_seed(int(seed)); ws, sr = m.generate_voice_clone(text=[TX[l]] * n, language=["English"] * n, voice_clone_prompt=[C[k]] * n, max_new_tokens=30 if l == "8" else 85)
    for i, w in enumerate(ws): f = f"{l[0] if l == chr(52) + chr(98) else l}_leo_{l[1:] if l[0] == chr(52) else str()}{k}{tag}{i + 1}"; sf.write(f"{H}/takes/{f}.wav", w, sr); print("TAKE", f, round(len(w) / sr, 2), round(time.time() - T0), flush=True)
print("RESULT", round(time.time() - T0), flush=True)
