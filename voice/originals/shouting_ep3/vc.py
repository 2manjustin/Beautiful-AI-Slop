"""vc.py : keeps the performance of the user's own recording (timing, stress, breath) and changes only the voice into Leo's locked one; free local Chatterbox voice conversion, its hidden AI marker stays in"""
import sys, os, torch, soundfile as sf; from chatterbox.vc import ChatterboxVC
H = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream"; m = ChatterboxVC.from_local(os.path.expanduser("~/.cache/brick-sitcom/chatterbox/model"), "cuda" if torch.cuda.is_available() else "cpu"); print("DEV", m.device, flush=True)
TG = {"L": "D:/AI slop for claude/VoiceStudio/voices/leo/voice.wav", "K": H + "/takes/6_leo_S3_F5a50s21.wav"}
for t, v in TG.items():
    m.set_target_voice(v)
    for l in "146":
        for k in range(2): torch.manual_seed(5 + k); w = m.generate(f"{H}/own/u{l}.wav")[0].numpy(); sf.write(f"{H}/takes/{l}_leo_VC_{t}{k + 1}.wav", w, m.sr); print("TAKE", l, t, k + 1, round(len(w) / m.sr, 2), flush=True)
print("RESULT", flush=True)
