"""stage 2: clone.py STYLE : Leo's lines 1, 4, 6; identity = his locked clip, acting = the strained passages. 8 takes a line: 4 'swap' (strained passage + Leo's voice print), 4 'both' (Leo's clip and the passage one after the other)"""
import sys, time, json, torch, copy, soundfile as sf, torch.nn.functional as F; sys.path.insert(0, "D:/AI slop for claude/VoiceStudio/scripts"); from common import load, ROOT
H = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream"; T0 = time.time(); s = sys.argv[1]; RT = json.load(open(H + "/refs/text.json"))
LN = {
 "S1": {"1": "Getting GEEKED to write my YALE essay just ruined my ENTIRE FUTURE!", "4": "Twelve minutes! Six hundred fifty words! Zero backspace! Pure fucking SHAKESPEARE! I literally told New Haven to build my STATUE!", "6": "Why are there THREE paragraphs claiming I'm a CRAB RANGOON deep-fried at 375 degrees?!"},
 "S2": {"1": "Getting geeked to write my Yale essay just ruined my entire future!", "4": "Twelve minutes! Six hundred fifty words! Zero backspace! Pure fucking Shakespeare! I literally told New Haven to build my statue!", "6": "Why are there three paragraphs claiming I'm a Crab Rangoon deep-fried at 375 degrees?!"},
 "S3": {"1": "Getting geeked to write my Yale essay just ruined my ENTIRE FUTURE!", "4": "Twelve minutes. Six hundred fifty words. Zero backspace! Pure fucking SHAKESPEARE! I literally told New Haven to build my statue.", "6": "Why are there three paragraphs claiming I'm a CRAB RANGOON?! Deep-fried at 375 degrees?!"}}[s]
if s == "S3": LN["6"] = "Why are there three paragraphs claiming I'm a CRAB RANGOON deep-fried at 375 degrees?!"
m = load("Qwen3-TTS-12Hz-1.7B-Base"); V = ROOT + "/voices/leo"; T = json.load(open(V + "/voice.json", encoding="utf8"))["text"]
leo = m.create_voice_clone_prompt(ref_audio=V + "/voice.wav", ref_text=T, x_vector_only_mode=False)[0]; home = leo.ref_spk_embedding.float()
emb = lambda f: m.create_voice_clone_prompt(ref_audio=f, x_vector_only_mode=True)[0].ref_spk_embedding.float(); lk = lambda e: round(F.cosine_similarity(home, e, dim=0).item(), 3)
RL = {}
for n in RT:
    if n.startswith(s): RL[n] = lk(emb(f"{H}/refs/{n}.wav")); print("REFLIKE", n, RL[n], flush=True)
use = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] != '-' else sorted(RL, key=lambda n: -RL[n])[:4]; print("USE", use, flush=True); P = []
for n in use:
    q = m.create_voice_clone_prompt(ref_audio=f"{H}/refs/{n}.wav", ref_text=RT[n], x_vector_only_mode=False)[0]; q.ref_spk_embedding = leo.ref_spk_embedding; b = copy.copy(leo); b.ref_code = torch.cat([leo.ref_code, q.ref_code], 0); b.ref_text = T + " " + RT[n]; P.append((n, "swap", q)); P.append((n, "both", b))
import os; R = json.load(open(f'{H}/takes/{s}.json')) if os.path.exists(f'{H}/takes/{s}.json') else {}
import time as _t
for l, tx in LN.items():
    if len(sys.argv) > 3 and l not in sys.argv[3]: continue
    for kind in ("swap", "both"):
        if any(q.startswith(f'{l}_leo_{s}_{kind}') for q in R): continue
        J = [p for p in P if p[1] == kind]; torch.manual_seed(300); ws, sr = m.generate_voice_clone(text=[tx] * len(J), language=["English"] * len(J), voice_clone_prompt=[p[2] for p in J], max_new_tokens=130)
        for (n, k, _), w in zip(J, ws):
            f = f"{l}_leo_{s}_{k}_{n.split('_')[1]}"; sf.write(f"{H}/takes/{f}.wav", w, sr); R[f] = dict(like=lk(emb((w, sr))), sec=round(len(w) / sr, 2), ref=n, kind=k, text=tx); print("TAKE", f, R[f]["sec"], "like", R[f]["like"], round(time.time() - T0), flush=True)
        json.dump(R, open(f"{H}/takes/{s}.json", "w"), indent=1)
for x in ("1_leo_t2", "4_leo_t5", "6_leo_t6"): print("LOCKED", x, lk(emb(f"D:/AI slop for claude/render_work/swarm/look4/E3_v3/sound/voices/{x}.wav")))
print("RESULT", s, round(time.time() - T0), "peak GB", round(torch.cuda.max_memory_allocated() / 1e9, 1), flush=True)
