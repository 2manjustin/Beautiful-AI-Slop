"""measuring tools of Episode 1 (cb_full/pick.py, functions only) + what Episode 2 needs"""
import re, subprocess, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, torch, whisper; from whisper.timing import find_alignment
torch.set_num_threads(3); SR = 48000; m = whisper.load_model("base", device="cpu"); tk = whisper.tokenizer.get_tokenizer(True, language="en", task="transcribe"); V = P = LIPS = OLD_AT = None
_s = open("pick_functions.txt", encoding="utf8").read(); exec(_s[_s.index("def ff("):_s.index("def judge(")], globals()); _n1 = norm
def norm(s):
    s = s.lower().replace("’", "'").replace("–", "-").replace("—", " "); s = re.sub(r"\bspeed[- ]run\b", "speedrun", s); s = re.sub(r"\bdish[- ]washing\b", "dishwashing", s); s = re.sub(r"\bout[- ]*argue\b", "outargue", s); s = re.sub(r"\b45\b|\bforty[- ]five\b", "fortyfive", s); s = re.sub(r"\bforty\b", "40", s); s = re.sub(r"\b12\b", "twelve", s); s = re.sub(r"\bmock\b(?= (5|five))", "mach", s); s = re.sub(r"\bgoing to\b", "gonna", s); s = re.sub(r"\bok\b", "okay", s); s = re.sub(r"\bmum\b", "mom", s); return _n1(s)
_n2 = norm
def norm(s): return " ".join(_n2(re.sub(r"\b55\b|\bfifty[- ]five\b", "fiftyfive", s.lower()))).split()
def hear(x, sr=SR, model=None, **k):
    y = rs(x, 16000) if sr == SR else x; y = np.pad(y / max(1e-9, np.abs(y).max()) * .7, (4000, 6400)).astype(np.float32); return (model or m).transcribe(y, language="en", fp16=False, temperature=0, condition_on_previous_text=False, **k)
def clarity(x, text):
    """mean log probability of the script's words given the sound"""
    y = rs(x, 16000); y = np.pad(y / np.abs(y).max() * .7, (4000, 6400)); w = tk.encode(" " + text); s0 = list(tk.sot_sequence_including_notimestamps)
    with torch.no_grad(): L = torch.log_softmax(m.logits(torch.tensor([s0 + w]), m.embed_audio(whisper.log_mel_spectrogram(whisper.pad_or_trim(y.astype(np.float32))).unsqueeze(0)))[0], -1)
    return float(np.mean([L[len(s0) - 1 + q, z] for q, z in enumerate(w)]))
def track(x):
    """pitch every 20 ms: (seconds, Hz or 0) of the parts with sound"""
    y = rs(x, 16000); o = []; lim = .15 * y.std()
    for t in range(0, len(y) - 800, 320):
        a = y[t:t + 800] - y[t:t + 800].mean()
        if a.std() < lim: continue
        r = np.fft.irfft(np.abs(np.fft.rfft(a * np.hanning(800), 1600)) ** 2)[:800]; k = 36 + int(r[36:230].argmax()); o.append((t / 16000 + .025, 16000 / k if r[k] > .45 * r[0] else 0.))
    return o
def feats(x, n):
    o = track(x); R = runs(x); v = np.array([(t, f) for t, f in o if f]); st = lambda f: 12 * np.log2(f); d = dict(rate=n / sum(b - a for a, b in R), voiced=len(v) / max(1, len(o)))
    if len(v) < 6: return dict(d, pitch=0., move=0., slope=0., fall=0.)
    p = st(np.clip(v[:, 1], np.median(v[:, 1]) / 1.9, np.median(v[:, 1]) * 1.9)); k = len(p) // 3; q = max(3, len(p) // 5); return dict(d, pitch=float(np.median(v[:, 1])), move=float(np.percentile(p, 90) - np.percentile(p, 10)), slope=float(np.median(p[-k:]) - np.median(p[:k])), fall=float(np.median(p[-q:]) - np.median(p)))
