"""Free/offline audio: character voices (espeak-ng placeholder TTS), lip-sync visemes, procedural
SFX/ambience/music, and the scene mix. No paid services, no network.

Lip sync: if the Rhubarb Lip Sync binary is available (env RHUBARB=/path/to/rhubarb, MIT licence),
it is used. Otherwise a built-in aligner maps espeak-ng phonemes onto the voiced segments of the
WAV (energy envelope) and converts them to the same Rhubarb mouth set (A-H, X) the face atlas uses.
"""
import json, math, os, re, shutil, subprocess, wave
import numpy as np

SR = 22050


def voices(root):
    return json.load(open(os.path.join(root, "canon", "voices.json")))


# ---------------------------------------------------------------- TTS
def tts(text, cid, out_wav, root):
    v = voices(root)["characters"][cid]
    cmd = ["espeak-ng", "-v", v["espeak_voice"], "-s", str(v["speed"]), "-p", str(v["pitch"]), "-a", str(v.get("amplitude", 120)), "-w", out_wav, text]
    subprocess.run(cmd, check=True, capture_output=True)
    # light processing so the placeholder voice sits better in the mix: resample, gentle low-pass, normalise
    tmp = out_wav + ".tmp.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out_wav, "-af", f"aresample={SR},lowpass=f=7000,highpass=f=90,loudnorm=I=-18:TP=-2", "-ac", "1", tmp], check=True)
    os.replace(tmp, out_wav)
    return wav_duration(out_wav)


def wav_duration(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()


def read_wav(p):
    with wave.open(p) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        return a, w.getframerate()


def write_wav(p, a, sr=SR):
    a = np.clip(a, -1, 1)
    with wave.open(p, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- lip sync
# espeak-ng ASCII phoneme mnemonics -> Rhubarb mouth shapes
#  A: closed (M B P)  B: slightly open, teeth (most consonants, EE)  C: open (EH, AE)  D: wide open (AA, AH)
#  E: rounded (AO, ER)  F: puckered (UW, OW, W)  G: F/V  H: L  X: rest
VMAP = [("aI", "D"), ("aU", "D"), ("eI", "C"), ("OI", "E"), ("oU", "F"), ("@U", "F"),
        ("tS", "B"), ("dZ", "B"), ("i:", "B"), ("u:", "F"), ("3:", "E"), ("A:", "D"), ("O:", "E"),
        ("a", "D"), ("A", "D"), ("0", "E"), ("V", "C"), ("E", "C"), ("e", "C"), ("I", "B"), ("i", "B"), ("@", "C"),
        ("U", "F"), ("u", "F"), ("o", "E"), ("O", "E"), ("3", "E"),
        ("m", "A"), ("b", "A"), ("p", "A"), ("f", "G"), ("v", "G"), ("l", "H"), ("w", "F"), ("r", "E"),
        ("T", "B"), ("D", "B"), ("s", "B"), ("z", "B"), ("S", "B"), ("Z", "B"), ("t", "B"), ("d", "B"), ("n", "B"),
        ("k", "B"), ("g", "B"), ("N", "B"), ("h", "C"), ("j", "B"), ("y", "B")]


def phonemes(text, cid, root):
    v = voices(root)["characters"][cid]
    out = subprocess.run(["espeak-ng", "-q", "-x", "-v", v["espeak_voice"], text], capture_output=True, text=True).stdout
    words = []
    for w in out.split():
        w = re.sub(r"[',%=_:!]", lambda m: ":" if m.group() == ":" else "", w)
        seq = []; i = 0
        while i < len(w):
            for k, vis in VMAP:
                if w.startswith(k, i): seq.append(vis); i += len(k); break
            else: i += 1
        if seq: words.append(seq)
    return words


def voiced_segments(a, sr, thr_db=-38, min_gap=0.09):
    hop = int(sr * 0.01); n = len(a) // hop
    env = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(n)])
    db = 20 * np.log10(env + 1e-9); on = db > thr_db
    segs = []; s = None
    for i, v in enumerate(on):
        if v and s is None: s = i
        if not v and s is not None:
            segs.append([s, i]); s = None
    if s is not None: segs.append([s, n])
    merged = []
    for sg in segs:
        if merged and (sg[0] - merged[-1][1]) * 0.01 < min_gap: merged[-1][1] = sg[1]
        else: merged.append(sg)
    return [(a_ * 0.01, b_ * 0.01) for a_, b_ in merged if (b_ - a_) * 0.01 > 0.04], env


def visemes(wav, text, cid, root):
    rh = os.environ.get("RHUBARB") or shutil.which("rhubarb")
    if rh:
        r = subprocess.run([rh, "-f", "json", "-r", "phonetic", wav], capture_output=True, text=True)
        if r.returncode == 0:
            cues = json.loads(r.stdout)["mouthCues"]
            return [[c["start"], c["value"]] for c in cues], "rhubarb"
    a, sr = read_wav(wav)
    segs, env = voiced_segments(a, sr)
    words = phonemes(text, cid, root)
    flat = [v for w in words for v in w] or ["C"]
    total = sum(b - a_ for a_, b in segs) or 1.0
    out = []; k = 0
    # distribute phonemes over voiced time proportionally; insert rest shapes in gaps
    per = total / len(flat)
    for (s0, s1) in segs:
        n = max(1, round((s1 - s0) / per)); t = s0
        for j in range(n):
            if k >= len(flat): break
            out.append([round(t, 3), flat[k]]); t += (s1 - s0) / n; k += 1
        out.append([round(s1, 3), "X"])
    # shapes shorter than 2 frames at 24 fps read as flicker: merge
    clean = []
    for t, v in out:
        if clean and t - clean[-1][0] < 0.07 and v != "X": continue
        clean.append([t, v])
    return clean, "builtin-espeak-aligner"


# ---------------------------------------------------------------- procedural SFX / ambience / music (license-free: generated here)
def room_tone(dur, level=0.012, seed=1):
    rng = np.random.default_rng(seed); n = int(dur * SR)
    w = rng.standard_normal(n).astype(np.float32)
    b = np.cumsum(w); b -= np.convolve(b, np.ones(2000) / 2000, mode="same")   # brown-ish rumble
    b /= (np.abs(b).max() + 1e-9)
    murmur = np.convolve(w, np.ones(40) / 40, mode="same"); murmur /= (np.abs(murmur).max() + 1e-9)
    mod = 0.6 + 0.4 * np.sin(np.linspace(0, dur * 0.7, n))
    return (b * 0.6 + murmur * 0.4 * mod) * level


def whoosh(dur=0.35, level=0.25, seed=2):
    rng = np.random.default_rng(seed); n = int(dur * SR); w = rng.standard_normal(n).astype(np.float32)
    env = np.sin(np.linspace(0, math.pi, n)) ** 2
    out = np.zeros(n, np.float32); y = 0.0
    cut = np.linspace(0.02, 0.35, n)   # rising one-pole low-pass = sweep
    for i in range(n): y += cut[i] * (w[i] - y); out[i] = y
    return out / (np.abs(out).max() + 1e-9) * env * level


def keys(dur=0.06, level=0.05, seed=3):
    rng = np.random.default_rng(seed); n = int(dur * SR)
    c = rng.standard_normal(n).astype(np.float32) * np.exp(-np.linspace(0, 40, n)); return c * level


def music_bed(dur, mood="warm", level=0.06, bpm=72):
    """Simple soft pad + plucked pentatonic motif (procedurally generated, owned outright)."""
    t = np.arange(int(dur * SR)) / SR
    roots = {"warm": [220.0, 246.94, 196.0, 220.0], "triumph": [261.63, 329.63, 392.0, 349.23], "night": [174.61, 164.81, 146.83, 164.81]}[mood]
    bar = 60 / bpm * 4; out = np.zeros_like(t)
    for i, f in enumerate(roots * int(dur / bar / len(roots) + 1)):
        s = int(i * bar * SR); e = min(len(t), int((i + 1) * bar * SR) + int(0.5 * SR))
        if s >= len(t): break
        tt = t[s:e] - t[s]; env = np.minimum(1, tt / 0.8) * np.exp(-tt / (bar * 1.2))
        for h, g in ((1, 1), (1.5, 0.35), (2, 0.25)): out[s:e] += env * g * np.sin(2 * math.pi * f * h * tt)
    pent = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2]
    for k in range(int(dur / (60 / bpm))):
        if k % 2: continue
        f = roots[0] * 2 * pent[(k * 3) % len(pent)]; s = int(k * 60 / bpm * SR); e = min(len(t), s + int(0.9 * SR))
        if s >= len(t): break
        tt = t[s:e] - t[s]; out[s:e] += 0.3 * np.exp(-tt * 5) * np.sin(2 * math.pi * f * tt)
    fade = np.minimum(1, np.minimum(t / 1.0, (dur - t) / 1.5)); return out / (np.abs(out).max() + 1e-9) * level * np.clip(fade, 0, 1)


SFX = {"whoosh": whoosh, "keys": keys}


def mix(scene, outdir, root, line_wavs):
    dur = scene["duration_s"]; n = int(dur * SR); bus = np.zeros(n, np.float32)
    aud = scene.get("audio", {})
    def place(sig, t, gain=1.0):
        s = int(t * SR); e = min(n, s + len(sig))
        if s < n: bus[s:e] += sig[:e - s] * gain
    if aud.get("ambience", "room_tone"): place(room_tone(dur, level=aud.get("ambience_level", 0.012)), 0)
    if aud.get("music"): place(music_bed(dur, aud["music"].get("mood", "warm"), aud["music"].get("level", 0.06)), aud["music"].get("t", 0))
    for fx in aud.get("sfx", []):
        if fx["id"] in SFX: place(SFX[fx["id"]](), fx["t"], fx.get("gain", 1.0))
        elif os.path.exists(os.path.join(root, fx["id"])): a, sr = read_wav(os.path.join(root, fx["id"])); place(a, fx["t"], fx.get("gain", 1.0))
    for t0, wav in line_wavs:
        a, sr = read_wav(wav); place(a, t0, 0.9)
    peak = np.abs(bus).max()
    if peak > 0.95: bus *= 0.95 / peak
    p = os.path.join(outdir, "mix.wav"); write_wav(p, bus); return p
