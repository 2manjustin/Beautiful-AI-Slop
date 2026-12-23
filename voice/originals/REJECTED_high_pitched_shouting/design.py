"""stage 1: strained speaking passages (reference only) in a Leo-like voice, made by the free VoiceDesign model"""
import sys, time, json, torch, soundfile as sf; sys.path.insert(0, "D:/AI slop for claude/VoiceStudio/scripts"); from common import load
H = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream"; T0 = time.time()
B = "Male, 17, American teenager, light tenor, bright and youthful comedic storyteller. "
ST = {
 "S3": (B + "Losing his mind: starts tight and trembling, then his voice climbs in pitch and loudness to a desperate full shout, cracking on the most important words, very intense, then he drops back down, defeated.", "I had one job. One single job! And I sent it to THE WRONG PERSON! Why would I DO that?! Oh my God. I'm done."),
 "S1": (B + "Extremely hyped and completely out of breath, as if he just sprinted up the stairs, almost yelling, very fast and urgent right into the microphone, audible gasps between the phrases, strained raised voice, maximum energy.", "Okay, okay, listen! I just ran all the way here, and you are not going to believe this! There is no time! Everything is happening right now!"),
 "S2": (B + "Whisper-yelling: screaming in a forced, strained, breathy whisper, panicked and furious at low volume so that nobody in the next room hears it, very tense throat, sharp explosive consonants, fast, extreme intensity.", "No, no, no, no! What did you do?! She is right there in the kitchen! Do you have any idea how bad this is?!"),
}
m = load("Qwen3-TTS-12Hz-1.7B-VoiceDesign"); import os; R = json.load(open(H + "/refs/text.json")) if os.path.exists(H + "/refs/text.json") else {}; ONLY = sys.argv[1:]
for b in range(2):
    for s, (ins, tx) in ST.items():
        if (ONLY and s not in ONLY) or b or f"{s}_1" in R: continue
        torch.manual_seed(40 + b); ws, sr = m.generate_voice_design(text=[tx] * 4, instruct=[ins] * 4, language=["English"] * 4, max_new_tokens=200)
        for k, w in enumerate(ws): n = f"{s}_{b * 4 + k + 1}"; sf.write(f"{H}/refs/{n}.wav", w, sr); R[n] = tx; print("REF", n, round(len(w) / sr, 2), round(time.time() - T0), flush=True)
        json.dump(R, open(H + "/refs/text.json", "w"), indent=1)
print("RESULT design done", round(time.time() - T0), flush=True)
