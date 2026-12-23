"""mad.py SEED : angry passages (reference only), chest voice, normal pitch -> refs/M<seed><a|b|c><k>.wav, pauses inside shortened to .15 s"""
import sys, time, json, torch, numpy as np, soundfile as sf; sys.path.insert(0, "D:/AI slop for claude/VoiceStudio/scripts"); from common import load
H = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream"; T0 = time.time(); sd = int(sys.argv[1])
D = {"a": ("Male, 17, American. Genuinely furious, yelling at someone in a real argument. Loud chest voice, low to middle pitch, rough, tense, clipped. Natural, not acted, no comedy, no high pitch.", "NO! You had ONE job and you blew it! I told you THREE times! Don't touch my stuff! Now everything is GONE, and it's YOUR fault!"),
     "b": ("Male, young adult, American, deep chest voice. He has completely lost his temper and is shouting angrily at his brother in the next room. Aggressive, loud, hoarse, hard attack on every word, fast. Low pitch.", "ARE YOU KIDDING ME?! I worked on that ALL NIGHT! You deleted the WHOLE thing! Get out of my room! I am SO done with this!"),
     "c": ("Angry teenage boy, baritone, raging at his computer. Real anger, gravelly shouting from the chest, words spat out one after another, breathing hard. Not high, not whiny, not theatrical.", "WHAT is WRONG with this thing?! I saved it! I SAVED it! Four hours of work, GONE! This stupid piece of garbage! COME ON!")}
def tight(w, sr, gap=.15):
    n = int(.01 * sr); e = np.sqrt((w[:len(w) // n * n].reshape(-1, n) ** 2).mean(1)); q = e < .04 * np.percentile(e, 95); o, run = [], 0
    for i, z in enumerate(q):
        run = run + 1 if z else 0
        if run <= int(gap * 100): o.append(w[i * n:(i + 1) * n])
    return np.concatenate(o)
m = load("Qwen3-TTS-12Hz-1.7B-VoiceDesign")
for v, (ins, tx) in D.items():
    torch.manual_seed(sd); ws, sr = m.generate_voice_design(text=[tx] * 4, instruct=[ins] * 4, language=["English"] * 4, max_new_tokens=110); R = json.load(open(H + "/refs/text.json"))
    for k, w in enumerate(ws): n = f"M{sd}{v}{k + 1}"; w = tight(w, sr); sf.write(f"{H}/refs/{n}.wav", w, sr); R[n] = tx; print("REF", n, round(len(w) / sr, 2), "words/s", round(len(tx.split()) / len(w) * sr, 2), round(time.time() - T0), flush=True)
    json.dump(R, open(H + "/refs/text.json", "w"), indent=1)
print("RESULT", round(time.time() - T0), flush=True)
