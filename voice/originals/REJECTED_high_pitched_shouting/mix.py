"""mix.py STYLE LINES 'ref:a,ref:a..' SEED [new texts json] : like clone.py, but the voice print is a mixture (1-a) Leo + a strained passage; a=0 pure Leo, a=1 pure passage. ref 'xB' = Leo's clip in front of the passage too"""
import sys, time, json, os, torch, copy, soundfile as sf, torch.nn.functional as F; sys.path.insert(0, "D:/AI slop for claude/VoiceStudio/scripts"); from common import load, ROOT
H = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream"; T0 = time.time(); s, lines, spec, seed = sys.argv[1:5]; RT = json.load(open(H + "/refs/text.json")); LN = json.load(open(H + "/lines.json"))[s]
m = load("Qwen3-TTS-12Hz-1.7B-Base"); V = ROOT + "/voices/leo"; T = json.load(open(V + "/voice.json", encoding="utf8"))["text"]
leo = m.create_voice_clone_prompt(ref_audio=V + "/voice.wav", ref_text=T, x_vector_only_mode=False)[0]; home = leo.ref_spk_embedding.float(); C = {}; J = []
GR = [g.split('=') for g in spec.split(';')] if lines == '-' else [(lines, spec)]; ALL = {q for _, g in GR for q in g.split(',')}; JJ = {}
for q in sorted(ALL):
    n, a = q.split(":"); B = n.endswith("B"); n = n.rstrip("B"); a = float(a)
    if n not in C: C[n] = m.create_voice_clone_prompt(ref_audio=f"{H}/refs/{n}.wav", ref_text=RT[n], x_vector_only_mode=False)[0]
    p = copy.copy(C[n]); p.ref_spk_embedding = ((1 - a) * leo.ref_spk_embedding + a * C[n].ref_spk_embedding)
    if B: p.ref_code = torch.cat([leo.ref_code, p.ref_code], 0); p.ref_text = T + " " + RT[n]
    JJ[q] = ((f"{n[2:].replace('_', '')}{'B' if B else ''}a{int(a * 100):02d}", p))
print("LOADED", round(time.time() - T0), {n: (round(c.ref_spk_embedding.float().norm().item(), 1), round(home.norm().item(), 1)) for n, c in C.items()}, flush=True); jf = f"{H}/takes/{s}.json"
for l, g in [(l, g) for ls, g in GR for l in ls]:
    J = [JJ[q] for q in g.split(',')]
    for i in range(0, len(J), 4):
        G = J[i:i + 4]; torch.manual_seed(int(seed)); ws, sr = m.generate_voice_clone(text=[LN[l]] * len(G), language=["English"] * len(G), voice_clone_prompt=[p for _, p in G], max_new_tokens=115); R = json.load(open(jf)) if os.path.exists(jf) else {}
        for (n, _), w in zip(G, ws):
            f = f"{dict(q=1).get(l, l)}_leo_{s}_{n}s{seed}{dict(q=chr(113)).get(l, str())}"; sf.write(f"{H}/takes/{f}.wav", w, sr); e = m.create_voice_clone_prompt(ref_audio=(w, sr), x_vector_only_mode=True)[0].ref_spk_embedding.float(); R[f] = dict(like=round(F.cosine_similarity(home, e, dim=0).item(), 3), sec=round(len(w) / sr, 2), text=LN[l]); print("TAKE", f, R[f]["sec"], "like", R[f]["like"], round(time.time() - T0), flush=True)
        json.dump(R, open(jf, "w"), indent=1)
print("RESULT", s, lines, round(time.time() - T0), "peak GB", round(torch.cuda.max_memory_allocated() / 1e9, 1), flush=True)
