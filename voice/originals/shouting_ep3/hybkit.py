import numpy as np, subprocess as sp; SR = 48000; S = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/"
def rd(f): return np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-nostdin", "-i", f, "-ac", "1", "-ar", str(SR), "-af", "highpass=f=70:poles=1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def wr(f, x): sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", f], input=x.astype(np.float32).tobytes(), check=True)
def rms(x): e = np.sqrt((x[:len(x) // 960 * 960].reshape(-1, 960) ** 2).mean(1)); return float(np.sqrt((e[e > .1 * e.max()] ** 2).mean()))
def join(parts, fade=.012):
    """parts already cut inside silence; equal-power fades, overlapped"""
    k = int(fade * SR); o = parts[0].copy(); c = np.sin(np.linspace(0, np.pi / 2, k))
    for p in parts[1:]: o[-k:] = o[-k:] * c[::-1] + p[:k] * c; o = np.concatenate([o, p[k:]])
    return o
def cut(x, a, b=None): return x[int(a * SR):int(b * SR) if b else None].copy()
A4 = S + "sound/voices/4_leo_t5.wav"; S4 = S + "user_mad/candidates/4_own_v3s5_loud.wav"
