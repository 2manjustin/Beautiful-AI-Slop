"""stage 1b: rapid-fire strained passages (reference only): fast.py STYLE.. ; pauses inside the reference are shortened to .1 s"""
import sys, time, json, torch, numpy as np, soundfile as sf; sys.path.insert(0, "D:/AI slop for claude/VoiceStudio/scripts"); from common import load
H = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream"; T0 = time.time(); B = "Male, 17, American teenager, light tenor, comedic storyteller. Extremely fast rapid-fire speech with no pauses at all. "
ST = {
 "S3": (B + "Losing his mind: the voice climbs within one breath from tight and trembling to a desperate cracking scream.", "Why would anybody send three hundred emails to the wrong teacher at four in the morning?! That just destroyed my whole life!"),
 "S1": (B + "Extremely hyped, out of breath, gasping for air between phrases, almost yelling right into the microphone, urgent, maximum energy.", "Guys, listen, I just ran ten blocks and you will not believe what happened to me today, this is completely insane!"),
 "S2": (B + "Whisper-yelling: screaming in a forced, strained, breathy whisper, panicked, so that nobody in the next room hears it, tense throat, explosive consonants.", "Why would you do that when she is right there in the kitchen?! Do you have any idea how bad this is for me?!"),
}
def tight(w, sr, gap=.10):
    n = int(.01 * sr); e = np.sqrt((w[:len(w) // n * n].reshape(-1, n) ** 2).mean(1)); q = e < .04 * np.percentile(e, 95); o, run = [], 0
    for i, z in enumerate(q):
        run = run + 1 if z else 0
        if run <= int(gap * 100): o.append(w[i * n:(i + 1) * n])
    return np.concatenate(o)
m = load("Qwen3-TTS-12Hz-1.7B-VoiceDesign")
for s in sys.argv[1:]:
    ins, tx = ST[s]; torch.manual_seed(77); ws, sr = m.generate_voice_design(text=[tx] * 5, instruct=[ins] * 5, language=["English"] * 5, max_new_tokens=115); R = json.load(open(H + "/refs/text.json"))
    for k, w in enumerate(ws): n = f"{s}F_{k + 1}"; w = tight(w, sr); sf.write(f"{H}/refs/{n}.wav", w, sr); R[n] = tx; print("REF", n, round(len(w) / sr, 2), "words/s", round(len(tx.split()) / len(w) * sr, 2), round(time.time() - T0), flush=True)
    json.dump(R, open(H + "/refs/text.json", "w"), indent=1)
print("RESULT", round(time.time() - T0), flush=True)
