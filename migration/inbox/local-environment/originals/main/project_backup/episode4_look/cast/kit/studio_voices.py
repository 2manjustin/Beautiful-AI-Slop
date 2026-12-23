"""studio_voices.py - picks up the voices the user recorded, cleans a COPY, and says how each one fits. Never makes a voice, never touches the original.
Folder: voices/<script name>/<line id or number>_<character>.<wav|mp3|m4a|...>   e.g.  voices/Booth Four/3b_mom.m4a"""
import hashlib, json, os, re, subprocess
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); EXT = (".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".wma", ".aif", ".aiff", ".mp4", ".mov", ".webm", ".3gp", ".caf"); SR = 48000; VERSION = 3
plain = lambda s: re.sub(r"[^a-z0-9]+", "", str(s).lower())


def folder(S, base, name):
    v = S.get("voices"); C = json.load(open(f"{H}/studio_farm/config.json")).get("voices_root"); T = [S.get("title") or name, name]
    if isinstance(v, str) and v not in ("none", "auto"): return v if os.path.isabs(v) else os.path.join(base, v)
    for r in (os.path.join(base, "voices"), C):
        if r and os.path.isdir(r):
            for d in sorted(os.listdir(r)):
                if os.path.isdir(os.path.join(r, d)) and plain(d) in map(plain, T): return os.path.join(r, d)
    return os.path.join(C or os.path.join(base, "voices"), T[0])


def clean(src, out):
    """-> (wav path, info). Mono 48 kHz, silence at both ends cut, same loudness for every line, noise reduction only for noisy recordings. Speed and pitch stay as recorded"""
    key = hashlib.sha1(open(src, "rb").read() + bytes([VERSION])).hexdigest()[:12]; w = f"{out}/{key}.wav"; j = f"{out}/{key}.json"; os.makedirs(out, exist_ok=True)
    if os.path.exists(w) and os.path.exists(j): return w, json.load(open(j))
    def pcm(af, a=None):
        r = subprocess.run(["ffmpeg", "-v", "error", *(["-i", src] if a is None else ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-"]), "-vn", "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], input=None if a is None else a.astype(np.float32).tobytes(), capture_output=True)
        if r.returncode or not r.stdout: raise ValueError((r.stderr.decode(errors="replace").strip().splitlines() or ["no sound in it"])[-1])
        return np.frombuffer(r.stdout, np.float32).copy()
    x = pcm("highpass=f=70"); n = SR // 100; L = lambda x: 20 * np.log10(np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-7); d = L(x)
    if len(d) < 10 or d.max() < -60: raise ValueError("the recording is empty")
    loud = np.percentile(d, 95); floor = np.percentile(d, 8); gap = loud - floor; noisy = gap < 38 and floor > -62
    if noisy: x = pcm(f"afftdn=nr={min(12, max(4, 40 - gap)):.0f}:nf={max(-75, min(-25, floor)):.0f}", x); d = L(x); floor = np.percentile(d, 8)
    on = np.convolve(d > max(floor + 9, loud - 34), np.ones(3), "same") >= 2; i = np.flatnonzero(on); a, b = max(0, i[0] - 5), min(len(d), i[-1] + 10); y = x[a * n:b * n]
    f0, f1 = SR // 200, SR // 40; y[:f0] *= np.linspace(0, 1, f0); y[-f1:] *= np.linspace(1, 0, f1) ** 2; e = L(y); sp = e > e.max() - 25; rms = 10 * np.log10((10 ** (e[sp] / 10)).mean()); y = pcm("alimiter=limit=.84:level=0:attack=2:release=40", y * 10 ** (np.clip(-19 - rms, -20, 30) / 20))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", w + ".part.wav"], input=y.tobytes(), check=True); os.replace(w + ".part.wav", w)
    I = dict(source=os.path.basename(src), length=round(len(y) / SR, 3), cut=round((len(x) - len(y)) / SR, 2), noise_reduced=bool(noisy), gain_db=round(float(-19 - rms), 1)); json.dump(I, open(j, "w")); return w, I


def bleep_word(wav, text, out, at=None):
    """a line with a bleeped word, written like  f-[BLEEP]-ing : finds the word in the recording and silences it there completely. at = [from, to] in seconds of the cleaned
    recording, when the user heard that the place is wrong. -> (silenced copy, [from, to])"""
    import sys, wave; sys.path[:0] = [p for p in (f"{H}/skill/scripts",) if p not in sys.path]; import lipsync as LS
    m = re.search(r"(\w*)\W*\[\s*bleep\s*\]\W*(\w*)", text, re.I); raw = wave.open(wav); sr = raw.getframerate(); x = np.frombuffer(raw.readframes(raw.getnframes()), np.int16).copy(); T = len(x) / sr
    if at: a, b = at
    else:
        cut = lambda t: [q for q in LS.phonemes(t) if q[0] != "_" or True] if t.strip() else []; first = lambda w: [(c, LS.V[c][1], LS.V[c]) for c in w if c in LS.V]; pre = cut(text[:m.start()]); w = first(m[1].lower()) + first("ʌk") + (first("ɪŋ") if m[2].lower() == "ing" else first(m[2].lower())); post = cut(text[m.end():]); loud, hf = LS.features(LS.load(wav)); seg = LS.align(loud, hf, pre + w + post); q = seg[len(pre):len(pre) + len(w)]
        a, b = (q[len(first(m[1].lower()))][1] - .05, q[-1][1] + .02); mid = (a + b) / 2; half = max(.21, (b - a) / 2); a, b = mid - half, mid + half
    a, b = max(0, a), min(T, b); i, j = int(a * sr), int(b * sr); f = sr // 200; x = x.astype(np.float32); x[max(0, i - f):i] *= np.linspace(1, 0, i - max(0, i - f)); x[i:j] = 0; x[j:j + f] *= np.linspace(0, 1, len(x[j:j + f])); w2 = wav[:-4] + "_bleep.wav"
    with wave.open(w2, "wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(x.astype(np.int16).tobytes())
    return w2, [round(a, 3), round(b, 3)]


GUIDE = re.compile(r"guide|^tone|all_lines|original", re.I)      # tone_guide.m4a shows how the lines must sound; it is never part of a video


def pitch(wav, k):
    """a copy with pitch and formants moved together by k (1.10 = higher, .80 = lower). Length, pauses and energy stay as recorded"""
    out = f"{wav[:-4]}_p{round(k * 100)}.wav"
    if os.path.exists(out): return out
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af", f"asetrate={SR * k:.0f},aresample={SR},rubberband=tempo={1 / k:.6f}", "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", out + ".part.wav"], check=True); os.replace(out + ".part.wav", out); return out


def attach(S, base, name, out, plan_len):
    """finds a recording for every spoken line. -> notes. Sets l["wav"], l["voice_len"], l["no"]"""
    d = folder(S, base, name); F = {}; notes = []; rows = []; n = 0; seen = {}
    if S.get("voices") == "none": return [], []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.lower().endswith(EXT) and not GUIDE.search(f): F.setdefault(plain(os.path.splitext(f)[0]), os.path.join(d, f))
    used = set(); AL = dict(LEO="TEEN", NAINAI="GRANDMA", MEI="GIRL"); PV = S.get("voice_pitch") or {}; PK = {AL.get(k.upper(), k.upper()): v for k, v in PV.items() if k != "approved"}; PON = PV.get("approved") is True or os.environ.get("STUDIO_TRY_PITCH")
    def do(l, no):
        l["no"] = no; w = l.get("who") or "VO"; nm = {w, *(k for k in ("LEO",) if w == "TEEN"), *(k for k, v in dict(NAINAI="GRANDMA", MEI="GIRL").items() if v == w)}; cand = [no, *(f"{no}{x}" for x in nm)]; f = l.get("audio") or next((F[plain(c)] for c in cand if plain(c) in F), None); est = l.get("dur") or plan_len(l["text"])
        if not f: rows.append((no, w, est, None, l["text"])); return
        used.add(f)
        if GUIDE.search(os.path.basename(f)): notes.append(f"{no}: {os.path.basename(f)} is a guide for the delivery and is never mixed into a video"); rows.append((no, w, est, None, l["text"])); return
        try:
            l["wav"], I = clean(f, out); l["wav"] = os.path.abspath(l["wav"]).replace("\\", "/"); l["voice_len"] = I["length"]; rows.append((no, w, est, I, l["text"]))
            if re.search(r"\[\s*bleep\s*\]", l["text"], re.I): l["wav"], q = bleep_word(l["wav"], l["text"], out, l.get("bleep_at")); l["wav"] = l["wav"].replace("\\", "/"); l["mute"] = [q]; notes.append(f"{no}: the bleeped word was found at {q[0]:.2f}-{q[1]:.2f} s of the recording and is silent there. LISTEN to it; if a bit of the word is left, write \"bleep_at\": [from, to] in that line")
            k = PK.get(w, 1)
            if k != 1 and PON: l["wav"] = pitch(l["wav"], k).replace("\\", "/")
            elif k != 1: notes.append(f"{no}: the pitch change x{k} for {w} is not approved yet, the voice is used as recorded")
        except ValueError as e: notes.append(f"the recording {os.path.basename(f)} can't be used: {e}. The line keeps its estimated timing"); rows.append((no, w, est, None, l["text"]))
    for sc in S["scenes"]:
        for l in sc["lines"]:
            if l.get("text"): n += 1; do(l, str(l.get("id") or n)); seen[(l.get("who"), l["text"])] = l["no"]
    for o in S.get("openings", []):
        k = 0
        for l in o["scene"]["lines"]:
            if l.get("text"): k += 1; do(l, str(l.get("id") or seen.get((l.get("who"), l["text"])) or f"{o['id']}{k}"))
    extra = [os.path.basename(f) for f in F.values() if f not in used]
    if extra: notes.append(f"recordings that match no line: {', '.join(extra)}. Name them <line number>_<character>, as in the list above")
    return notes, rows


def report(rows, slots):
    """prints: line, recording, length, room in its beat, difference"""
    have = sum(r[3] is not None for r in rows)
    if not rows: return
    print(f"\nvoices: {have} of {len(rows)} lines are recorded" + ("" if have == len(rows) else "; the others are silent with estimated timing"))
    for no, w, est, I, t in rows:
        s = slots.get(no); L = I["length"] if I else est; df = "" if s is None else f"room {s:4.1f}s  " + (f"{L - s:+.1f}s TOO LONG" if L > s + .02 else f"{s - L:.1f}s spare")
        print(f"  {no if '_' in no else no + '_' + w.lower():<14}{'recorded ' if I else 'estimated'} {L:4.1f}s  {df:<24}" + (" noise reduced" if I and I["noise_reduced"] else "") + f"  {t[:60]}")
