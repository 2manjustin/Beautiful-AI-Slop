"""small sound helpers (from the Episode 3 measuring kit): reading, writing, stretches of talking, time of every word"""
import os, re, subprocess, wave, numpy as np
SR = 48000; _m = None
def rd(f, sr=SR):
    if not os.path.exists(f): raise SystemExit("not found: " + f)
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", f, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def rs(x, to): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ar", str(to), "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).copy()
def wr(f, x):
    """24 bit mono; never overwrites"""
    if os.path.exists(f): raise SystemExit("already exists, choose another name: " + f)
    os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True); b = (np.clip(x, -1, 1) * 8388607).astype("<i4").view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(f, "wb") as w: w.setparams((1, 3, SR, 0, "NONE", "")); w.writeframes(b)
def level(x):
    """loudness of the talking (pauses left out) in dB"""
    e = (x[:len(x) // 960 * 960].reshape(-1, 960) ** 2).mean(1); return float(10 * np.log10(e[e > .01 * e.max()].mean() + 1e-12))
def soft(x, a=.6, b=.92):
    """soft limiter: only touches samples above a"""
    g = np.abs(x); return np.where(g > a, np.sign(x) * (a + (b - a) * np.tanh((g - a) / (b - a))), x).astype(np.float32)
def model():
    global _m
    if _m is None:
        import torch, whisper; torch.set_num_threads(3); _m = whisper.load_model("base", device="cpu", download_root=os.environ.get("WHISPER_DIR"))
    return _m
def words(x, text):
    """[(word, from, to)] in seconds: the KNOWN text is laid on the sound"""
    import whisper; from whisper.timing import find_alignment
    m = model(); tk = whisper.tokenizer.get_tokenizer(True, language="en", task="transcribe"); y = np.pad(rs(x, 16000), (3200, 4800)); y = y / np.abs(y).max() * .7
    mel = whisper.log_mel_spectrogram(whisper.pad_or_trim(y)); L = text.split(); o, k, buf = [], 0, ""
    for w in find_alignment(m, tk, tk.encode(" " + text), mel, min(3000, len(y) // 160)):
        if not w.word.strip(): continue
        if not buf: s = w.start
        buf += w.word.strip()
        if k < len(L) and len(buf) >= len(L[k]): o.append((L[k], max(0., float(s) - .2), float(w.end) - .2)); k += 1; buf = ""
    if len(o) != len(L): raise SystemExit(f"could not place the words: {len(o)} of {len(L)}")
    return o
