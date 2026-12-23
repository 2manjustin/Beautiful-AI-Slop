"""Isolate the narrator voice from the reference clip -> voice_prompt.wav (24 kHz) + ref_vocals.wav."""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
import torchaudio

PROJ = Path(sys.argv[1])
WORK = Path(sys.argv[2])
sys.path.insert(0, str(PROJ / "scripts"))
from gpu_lock import gpu_lock  # noqa: E402

T0, T1 = 0.50, 6.98          # speech 0.62-6.84 s + margins (refined below with energy)

wav, sr = sf.read(WORK / "ref_full.wav", dtype="float32", always_2d=True)   # (n, 2) 44.1k
from demucs.pretrained import get_model
from demucs.apply import apply_model

with gpu_lock("voice"):
    model = get_model("htdemucs").cuda().eval()
    x = torch.from_numpy(wav.T.copy())[None].cuda()
    ref = x.mean(1).mean(); std = x.mean(1).std()
    with torch.no_grad():
        out = apply_model(model, (x - ref) / std, shifts=4, split=True, overlap=0.5)[0] * std + ref
    voc = out[model.sources.index("vocals")].mean(0).cpu().numpy()
    del model, x, out
    torch.cuda.empty_cache()

sf.write(WORK / "vocals_full_44k.wav", voc, sr)

# light stationary denoise using the vocal stem's non-speech regions as noise profile
import noisereduce as nr
noise = np.concatenate([voc[: int(0.55 * sr)], voc[int(6.95 * sr):]])
den = nr.reduce_noise(y=voc, sr=sr, y_noise=noise, stationary=True, prop_decrease=0.6, n_fft=2048)
# 70 Hz high-pass
den_t = torchaudio.functional.highpass_biquad(torch.from_numpy(den)[None], sr, 70.0)[0].numpy()

def cut(sig, a, b, fade=0.02):
    s = sig[int(a * sr): int(b * sr)].copy()
    f = int(fade * sr)
    r = np.linspace(0, 1, f, dtype=np.float32)
    s[:f] *= r; s[-f:] *= r[::-1]
    return s

prompt = cut(den_t, T0, T1)
raw_voc = cut(voc, T0, T1)
for name, sig in [("voice_prompt_24k.wav", prompt), ("ref_vocals_24k.wav", raw_voc)]:
    y = torchaudio.functional.resample(torch.from_numpy(sig)[None], sr, 24000)[0].numpy()
    y = y / (np.abs(y).max() + 1e-9) * 0.89
    sf.write(WORK / name, y, 24000, subtype="PCM_16")
sf.write(WORK / "ref_vocals_44k.wav", raw_voc, sr)
for name, sig in [("orig", wav.mean(1)), ("vocals", voc), ("denoised", den_t)]:
    seg = sig[int(T0 * sr): int(T1 * sr)]
    noi = np.concatenate([sig[: int(0.5 * sr)], sig[int(7.0 * sr):]])
    print(f"{name:9s} speech rms {20*np.log10(np.sqrt((seg**2).mean())+1e-9):6.1f} dB  non-speech rms {20*np.log10(np.sqrt((noi**2).mean())+1e-9):6.1f} dB")
