"""many conversions of the user's lines, offline on the card: time grid shift, steps, source (r clean copy, t clearer treble, o straight from the original m4a), target voice L locked clip / E loud approved Ep 3 take + locked clip -> grid/ ; the tool's own inaudible mark stays"""
import pre, os, time, subprocess as sp; import numpy as np, torch, librosa, soundfile as sf, scipy.signal as ss; torch.set_num_threads(4); from chatterbox.vc import ChatterboxVC; T = time.time(); os.makedirs("grid", exist_ok=True)
v = ChatterboxVC.from_local(os.path.expanduser("~/.cache/brick-sitcom/chatterbox/model"), "cuda"); V = "D:/AI slop for claude/VoiceStudio/voices/leo/voice.wav"; S = "../sound/voices/"
def ref(kind):
    b = librosa.load(V, sr=24000)[0]
    if kind == "L": return b[:240000]
    a = librosa.load(S + "4_leo_t5.wav", sr=24000)[0]; return np.concatenate([a, np.zeros(2400, np.float32), b])[:240000]
RF = {k: v.s3gen.embed_ref(ref(k), 24000, device="cuda") for k in "LE"}
def treb(x): b, a = ss.butter(1, 1500 / 8000, "high"); y = x + 1.2 * ss.lfilter(b, a, x); return (y / np.abs(y).max() * .9).astype(np.float32)
full = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", "../user_mad/<YOUR_RECORDING>.m4a", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); FR = {"1_leo": (1.33, 4.56), "4_leo": (5.19, 13.19), "6_leo": (13.63, 18.96)}
for l in ("1_leo", "4_leo", "6_leo"):
    u = librosa.load(f"../user_mad/{l}_user.wav", sr=16000)[0]; u = u / np.abs(u).max() * .9; a, b = FR[l]; o = librosa.resample(full[int(a * 48000):int(b * 48000)].copy(), orig_sr=48000, target_sr=16000); o = np.pad(o, (0, max(0, len(u) - len(o))))[:len(u)]
    for src, x in (("r", u), ("t", treb(u)), ("o", o)):
        for sh in (0, 1, 2):
            p = 3200 + sh * 213; y = np.concatenate([np.zeros(p, np.float32), x, np.zeros(3200, np.float32)]) + np.random.default_rng(1).normal(0, 1e-4, p + len(x) + 3200).astype(np.float32)
            with torch.inference_mode():
                tok, _ = v.s3gen.tokenizer(torch.from_numpy(y.astype(np.float32))[None].cuda())
                for k in "LE":
                    for st in (10, 30):
                        torch.manual_seed(7 + sh); w, _ = v.s3gen.inference(speech_tokens=tok, ref_dict=RF[k], n_cfm_timesteps=st); w = w.squeeze(0).float().cpu().numpy(); q = int(p * 1.5); w = v.watermarker.apply_watermark(w[q:q + int(len(u) * 1.5)], sample_rate=24000); sf.write(f"grid/{l}_{src}{sh}{k}{st}.wav", w, 24000, subtype="FLOAT")
    print("LINE", l, round(time.time() - T), flush=True)
print("RESULT")
