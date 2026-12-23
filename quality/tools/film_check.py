"""film_check.py: the full check of a finished film (1080x1920, 24 pictures a second). Builds nothing, changes nothing.
Same checks as originals/second_reviewer_check.py. New: no fixed folders, cache in DIR/keep, --shots must be given, exit code 0 = no problems, 1 = problems, 2 = stopped early.
The speech part needs the Python package whisper: without it use --quick. The caption reader needs Windows (ocr.ps1).
 python film_check.py NEW.mp4 --out DIR [--shots c1:142,c2:218,...] [--overlay overlay.json] [--tracks DIR_WITH_cN/track.json] [--track c1=file ...]
                 [--script EP1.md] [--old OLD.mp4 --oldshots ...] [--voice voices.wav] [--cues cues.json] [--changed c1,c5]
Parts run side by side: picture (4 readers), sound, speech (Whisper base), then captions, faces, comparison. Writes DIR/report.txt, DIR/report.json, DIR/sheet_*.jpg
What it cannot do: hear. Speech is judged by a transcriber, clicks and level by measurement."""
import sys, os, re, json, subprocess, time, argparse, difflib, warnings; warnings.filterwarnings("ignore")
import numpy as np
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); KEEP = os.environ.get("FILM_CHECK_KEEP", ""); W, H, FPS = 1080, 1920, 24
V2 = "c1:142,c2:218,c3a:76,c3b:80,c4a:84,c4b:48,c4c:120,c5:178,c6:252,c7:199,c8:132,c9:120"
Y0, Y1 = 1000, 1700            # rows where captions are looked for
# what the apps draw over a normal (not advertised) video, pixels of 1080x1920: top, bottom, left, right column, and where that column begins. Third-party guides, they differ and change
APPS = dict(Instagram=(210, 310, 0, 84, 1000), TikTok=(108, 320, 60, 120, 900), Shorts=(120, 422, 65, 130, 900))

def run(a): return subprocess.run(a, capture_output=True)
def shots(s, base=0):
    o = []; n = 0
    for q in s.split(","): i, k = q.split(":"); o.append((i, n, int(k))); n += int(k)
    return o
def cap_mask(z):
    """white letters: white with something dark within 14 pixels on both sides. Only rows with white in them are looked at"""
    m = np.zeros(z.shape, bool); w = z >= 215; rows = np.flatnonzero(np.count_nonzero(w, 1) >= 6)
    if not len(rows): return m
    d = z[rows] < 70; c = np.cumsum(np.pad(d, ((0, 0), (15, 14))), 1, dtype=np.int16); i = np.arange(z.shape[1]) + 15
    m[rows] = w[rows] & (c[:, i - 1] > c[:, i - 15]) & (c[:, i + 14] > c[:, i]); return m

# ---------------------------------------------------------------- picture
VF = f"[0:v]split=2[a][b];[a]scale=135:240:flags=area,format=yuv444p,extractplanes=y+u+v[y][u][v];[y][u][v]hstack=3,pad=1080:240[s];[b]extractplanes=y,crop=1080:{Y1 - Y0}:0:{Y0}[c];[c][s]vstack[o]"
def kept(key, fn, *a):
    """result of a part, kept on D by file name, size and time: running the same file again takes seconds"""
    import pickle, hashlib; f = a[0][0] if isinstance(a[0], tuple) else a[0]; q = os.stat(f); p = f"{KEEP}/{key}_{hashlib.sha1(repr((f, q.st_size, q.st_mtime, a, VERSION)).encode()).hexdigest()[:12]}.pkl"; os.makedirs(KEEP, exist_ok=True)
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    r = fn(*a); pickle.dump(r, open(p + ".tmp", "wb")); os.replace(p + ".tmp", p); return r
VERSION = 3
def read_part(job):
    """frames a..b-1: 8x8 block means of Y U V (made by ffmpeg) and the caption mask"""
    f, a, b, reg, caps = job; h = Y1 - Y0 + 240; S = h * W; p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{max(0, a - .5) / FPS:.5f}", "-i", f, "-filter_complex", VF, "-map", "[o]", "-fps_mode", "passthrough", "-frames:v", str(b - a), "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE, bufsize=1 << 22); B, C, masks = [], [], []; last = None
    for k in range(a, b):
        r = p.stdout.read(S)
        if len(r) < S: break
        q = np.frombuffer(r, np.uint8).reshape(h, W); B.append(q[Y1 - Y0:, :405].copy())
        if not caps: continue
        m = cap_mask(q[:Y1 - Y0]); g = next((g for g in reg or [] if g[0] <= k < g[1]), None); g and [m.__setitem__((slice(None, g[2]), slice(None)), False), m.__setitem__((slice(g[3], None), slice(None)), False), m.__setitem__((slice(None), slice(None, g[4])), False), m.__setitem__((slice(None), slice(g[5], None)), False)]; n = int(m.sum()); rows = np.flatnonzero(m.sum(1) >= 6)
        if n > 500 and len(rows):
            cols = np.flatnonzero(m.sum(0) >= 2); C.append((k, n, int(cols[0]), int(rows[0]) + Y0, int(cols[-1]), int(rows[-1]) + Y0)); same = last is not None and (m & last).sum() > .8 * max(n, last.sum())
            if same: masks[-1][1] = k
            else: masks.append([k, k, None, None])
            if not same or k == masks[-1][0] + 4: masks[-1][2] = np.packbits(m); masks[-1][3] = q[max(0, rows[0] - 24):rows[-1] + 24, max(0, cols[0] - 24):cols[-1] + 24].copy()
            last = m
        else: last = None
    p.stdout.close(); p.wait(); B = np.array(B); return B[:, :, :135], B[:, :, 135:270], B[:, :, 270:], np.zeros(len(B)), C, masks

def regions(E, S):
    o = []
    for i, s0, m in S:
        for s in E.get(i, {}).get("subs", []): y = int(s.get("y", .83) * H) - Y0; x = s.get("x", .5) * W; w = s.get("w", .76) * W / 2 + 30; o.append((s0 + int(np.ceil(s["t0"] * FPS - 1e-6)), s0 + min(m, int(np.ceil(s["t1"] * FPS - 1e-6))), max(0, y - 260), min(Y1 - Y0, y + 30), max(0, int(x - w)), min(W, int(x + w))))
    return tuple(o)
def read(f, n, ex, parts=8, caps=True, reg=None):
    c = np.linspace(0, n, parts + 1).astype(int); return [ex.submit(kept, "pic", read_part, (f, int(a), int(b), reg, caps)) for a, b in zip(c, c[1:])]
def join(R):
    if not isinstance(R, list): return R.result()
    R = [r.result() for r in R]; M = []
    for r in R:
        for m in r[5]:
            if M and m[0] == M[-1][1] + 1 and M[-1][2] is not None and m[2] is not None:
                A, B = np.unpackbits(M[-1][2]), np.unpackbits(m[2])
                if (A & B).sum() > .8 * max(A.sum(), B.sum()): M[-1][1] = m[1]; continue
            M.append(list(m))
    return dict(Y=np.concatenate([r[0] for r in R]), U=np.concatenate([r[1] for r in R]), V=np.concatenate([r[2] for r in R]), D=np.concatenate([r[3] for r in R]), C=sum((r[4] for r in R), []), M=M)

# ---------------------------------------------------------------- sound
def pcm(f, sr=48000, ch=1): return np.frombuffer(run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"]).stdout, np.float32).reshape(-1, ch)
def loud(f, a=None, d=None):
    t = run(["ffmpeg", "-hide_banner", "-nostats", *(["-ss", str(a), "-t", str(d)] if d else []), "-i", f, "-vn", "-af", "ebur128=peak=true" if d is None else "ebur128", "-f", "null", "-"]).stderr.decode("utf8", "ignore"); t = t[t.rfind("Summary:"):]
    g = lambda k: (re.findall(k + r":\s*(-?[\d.]+|-inf)", t) or ["nan"])[0]
    return dict(I=float(g("I")), LRA=float(g("LRA")), peak=float(g("Peak")) if d is None else None)
def bleep(x, sr=48000):
    n = 1024; h = 256; F = np.lib.stride_tricks.sliding_window_view(x, n)[::h] * np.hanning(n); S = np.abs(np.fft.rfft(F)) ** 2; f = np.fft.rfftfreq(n, 1 / sr)
    r = S[:, (f > 930) & (f < 1070)].sum(1) / (S[:, (f > 150) & (f < 8000)].sum(1) + 1e-9); on = (r > .75) & (S.sum(1) > S.sum(1).max() * 1e-3); o = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j + 1 < len(on) and on[j + 1:j + 4].any(): j += 1
            if (j - i) * h / sr > .12: o.append((i * h / sr + n / sr / 2 - .008, j * h / sr + n / sr / 2 + .008))
            i = j
        i += 1
    return o
def clicks(X, sr=48000):
    out = []
    for c in range(X.shape[1]):
        x = X[:, c].astype(np.float64); d = np.abs(np.diff(x, 3)); n = len(d) // 48 * 48; m = d[:n].reshape(-1, 48).max(1); pad = np.pad(m, 20, mode="edge"); w = np.lib.stride_tricks.sliding_window_view(pad, 41); med = np.median(w, 1)      # 1 ms steps against 40 ms around
        for i in np.flatnonzero((m > 12 * med + .004)): out.append((i / 1000, float(m[i] / (med[i] + 1e-6)), float(m[i])))
    out.sort(); K = []
    for t, r, a in out:
        if K and t - K[-1][0] < .06: K[-1] = max(K[-1], (t, r, a), key=lambda q: q[2])
        else: K.append((t, r, a))
    return K
def sound(f, S):
    ex = ThreadPoolExecutor(4); X = pcm(f, 48000, 2); jobs = {i: ex.submit(loud, f, a / FPS, n / FPS) for i, a, n in S}; whole = ex.submit(loud, f); x = X.mean(1); r = dict(length=len(X) / 48000, bleeps=bleep(x), clicks=clicks(X), clip=int((np.abs(X) > .999).sum()), dc=float(X.mean()), balance=float(20 * np.log10((np.sqrt((X[:, 0] ** 2).mean()) + 1e-9) / (np.sqrt((X[:, 1] ** 2).mean()) + 1e-9))))
    e = np.sqrt(np.maximum(1e-12, (x[:len(x) // 480 * 480].reshape(-1, 480) ** 2).mean(1))); q = 20 * np.log10(e); lo = q < -60; run_ = []; i = 0
    while i < len(lo):
        if lo[i]:
            j = i
            while j < len(lo) and lo[j]: j += 1
            if j - i > 30: run_.append((i / 100, j / 100))
            i = j
        i += 1
    r["silences"] = run_; r["first_sound"] = float(np.argmax(q > -45) / 100); r["whole"] = whole.result(); r["shots"] = {i: j.result() for i, j in jobs.items()}; return r
def speech(job):
    """whole mix, word times; then the pieces round the bleep"""
    f, voice, part, th = job; import whisper, torch; torch.set_num_threads(th); m = whisper.load_model("base", device="cpu"); BAD = re.compile(r"f+u+c*k|fuk|fck|f\*|fuc|fook|\bfu\b|fudg|freak|frick", re.I)
    x = pcm(f, 16000)[:, 0].copy(); tr = lambda y: m.transcribe(y, language="en", word_timestamps=True, fp16=False, temperature=0, condition_on_previous_text=False)
    r = tr(x) if part == 0 else dict(text='', segments=[]); w = [(q["word"].strip(), float(q["start"]), float(q["end"]), round(float(q["probability"]), 2)) for s in r["segments"] for q in s["words"]]; res = dict(text=r["text"].strip(), words=w, bleep=[])
    x48 = pcm(f, 48000)[:, 0]; Z = np.zeros(8000, np.float32); c = lambda t: max(0, int(t * 16000))
    srcs = [("mix", x)] + ([("voice stem", pcm(voice, 16000)[:, 0].copy())] if voice else [])
    for a, b in (bleep(x48) if part else []):
        y = x[c(a - 2.5):c(b + 2)].copy(); F = np.fft.rfft(y); fr = np.fft.rfftfreq(len(y), 1 / 16000)      # tone and its overtones filtered out: what is left under it?
        for h in range(1, 8): F[np.abs(fr - 1000 * h) < 45] = 0
        nt = np.fft.irfft(F, len(y)).astype(np.float32); g = dict(at=(round(a, 3), round(b, 3)), tests=[], under=None)
        T = [("mix with the tone filtered out", nt)]
        for n, s in srcs: T += [(n + " before", np.concatenate([Z, s[c(a - 2):c(a)], Z])), (n + " after", np.concatenate([Z, s[c(b):c(b + 1.5)], Z])), (n + " joined", np.concatenate([s[c(a - 2):c(a)], s[c(b):c(b + 1.5)]]))]
        for n, s in T: t = m.transcribe(s, language='en', fp16=False, temperature=0, condition_on_previous_text=False)["text"].strip(); g["tests"].append((n, t, bool(BAD.search(t))))
        inside = nt[c(2.5 + .03):c(2.5 + b - a - .03)]; mus = x[c(a - 2.5):c(b + 2)]; rms = lambda v: 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9); g["under"] = (round(float(rms(inside)), 1), round(float(rms(nt[c(1.9):c(2.45)])), 1))
        if voice: s = srcs[1][1][c(a + .02):c(b - .02)]; g["stem_peak_inside"] = float(np.abs(s).max()) if len(s) else None
        res["bleep"].append(g)
    return res

# ---------------------------------------------------------------- words
NUM = {"3:30": "three thirty", "330": "three thirty", "4:05": "four oh five", "405": "four oh five", "pm": "pm", "p": "p", "5": "five", "15": "fifteen", "13": "thirteen", "10": "ten", "8": "eight", "3": "three", "2": "two", "4": "four", "6": "six", "90": "ninety", "1": "one", "30": "thirty", "40": "forty", "45": "forty five", "0": "o", "10:00": "ten oclock", "5:00": "five", "3.30": "three thirty", "4.05": "four oh five"}
def norm(t):
    t = t.lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("p.m.", "pm").replace("a.p.", "ap").replace("g.p.a.", "gpa"); o = []
    for w in re.sub(r"[—–\-…]", " ", t).split():
        w = w.strip(".,!?;\"'()[]"); w = NUM.get(w, w); o += re.sub(r"[^a-z0-9 ]", "", w).split()
    return o
def script(md):
    """clip number -> spoken lines in order. A line looks like: 00:16.8 Mom (sharp): "words" """
    o = {}; k = None
    for l in open(md, encoding="utf-8").read().splitlines():
        m = re.match(r"## Clip (\d+)", l)
        if m: k = int(m[1]); o[k] = []; continue
        m = re.match(r"\d\d:[\d.]+ (?!SFX|Music)([A-Z]\w+)[^:\"]*?(?:\([^)]*\))?:\s*\"(.*)\"\s*$", l)
        if m and k: o[k].append((m[1], m[2]))
    return o
def ocr(files, out):
    if not files: return {}
    if os.name != "nt": print("  NOT CHECKED  captions cannot be read here: ocr.ps1 needs Windows. Ignore caption problems below and read them yourself.", flush=True); return {}
    ap = lambda p: os.path.abspath(p).replace("/", "\\"); open(out + "/ocr.txt", "w", encoding="utf-8").write("\n".join(ap(p) for p in files)); run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", HERE + "/ocr.ps1", out + "/ocr.txt", out + "/ocr_out.txt"]); r = {}
    if os.path.exists(out + "/ocr_out.txt"):
        for l in open(out + "/ocr_out.txt", encoding="utf-8-sig"): a, _, b = l.rstrip("\n").partition("\t"); r[os.path.basename(a)] = b
    return r

CODE = 2
def main():
    global CODE
    P = argparse.ArgumentParser(); P.add_argument("new"); P.add_argument("--out", required=True); P.add_argument("--shots", required=True); P.add_argument("--overlay"); P.add_argument("--tracks"); P.add_argument("--track", action="append", default=[]); P.add_argument("--script"); P.add_argument("--old"); P.add_argument("--oldshots", default=V2); P.add_argument("--oldoverlay"); P.add_argument("--sfx"); P.add_argument("--quick", action="store_true", help="leave the speech part out"); P.add_argument("--caption", action="append", default=[], help="a wanted difference from the script: \"3|Leo! Front counter, now!|Leo! Hurry up! Front counter, now!\""); P.add_argument("--voice"); P.add_argument("--cues"); P.add_argument("--changed", default=""); P.add_argument("--procs", type=int, default=4); A = P.parse_args(); T0 = time.time(); O = A.out; os.makedirs(O, exist_ok=True); global KEEP; KEEP = os.environ["FILM_CHECK_KEEP"] = os.path.abspath(O) + "/keep"; S = shots(A.shots); total = S[-1][1] + S[-1][2]; log = []; bad = []
    def say(s=""): log.append(s); print(s, flush=True)
    def fail(s): global CODE; CODE = 1; bad.append(s); say("  PROBLEM  " + s)
    def note(s): say("  look     " + s)
    j = json.loads(run(["ffprobe", "-v", "error", "-count_packets", "-show_streams", "-show_format", "-of", "json", A.new]).stdout); v = next(s for s in j["streams"] if s["codec_type"] == "video"); a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None); n = int(v["nb_read_packets"])
    say(f"FILE {A.new}"); say(f"  {v['codec_name']} {v['width']}x{v['height']} {v['pix_fmt']} {v['r_frame_rate']} fps, {n} frames, {float(j['format']['duration']):.2f} s, {int(j['format']['size']) / 1e6:.1f} MB, {int(v.get('bit_rate', 0)) / 1e6:.1f} Mb/s | colours {v.get('color_space')}/{v.get('color_primaries')}/{v.get('color_transfer')} {v.get('color_range')} | sound {a and (a['codec_name'], a['sample_rate'], a['channels'], round(float(a['duration']), 3))}")
    if (v["width"], v["height"]) != (W, H): fail(f"size {v['width']}x{v['height']}"); return
    if v["r_frame_rate"] != "24/1" or v["avg_frame_rate"] not in ("24/1",) and abs(eval(v["avg_frame_rate"]) - 24) > .01: fail(f"frame rate {v['r_frame_rate']} average {v['avg_frame_rate']}")
    if v["pix_fmt"] != "yuv420p": fail("pixel format " + v["pix_fmt"])
    if not a: fail("no sound track")
    elif abs(float(a["duration"]) - n / FPS) > .06: fail(f"sound {float(a['duration']):.3f} s, picture {n / FPS:.3f} s")
    if n != total: fail(f"{n} frames, the shot list says {total}: --shots does not fit this file"); return
    old_n = 0
    with ProcessPoolExecutor(A.procs + 2) as ex:
        sp = [ex.submit(dict, text="", words=[], bleep=[]) if A.quick else ex.submit(kept, "speech", speech, (A.new, A.voice, k, 3)) for k in (0, 1)]; E = json.load(open(A.overlay, encoding="utf-8")) if A.overlay else {}; R = read(A.new, n, ex, 8, reg=regions(E, S)); SO = ex.submit(kept, "sound", sound, A.new, S)
        if A.old: OS = shots(A.oldshots); old_n = OS[-1][1] + OS[-1][2]; RO = read(A.old, old_n, ex, 8, reg=regions(json.load(open(A.oldoverlay, encoding="utf-8")) if A.oldoverlay else {}, OS))
        R = join(R); t_pic = time.time() - T0; old = join(RO) if A.old else None; SO = SO.result(); t_so = time.time() - T0; sp = [q.result() for q in sp]; sp[0]['bleep'] = sp[1]['bleep']; sp = sp[0]; t_sp = time.time() - T0
    Y = R["Y"].astype(np.float32); D = R["D"]
    if len(Y) != n: fail(f"only {len(Y)} of {n} frames could be read"); n = len(Y)
    E = json.load(open(A.overlay, encoding="utf-8")) if A.overlay else {}
    # ---- which blocks carry captions or panels (left out of the picture tests)
    box = {c[0]: c[2:] for c in R["C"]}; mask = np.zeros((n, 240, 135), bool)
    pan = {}
    if E:
        sys.path.insert(0, HERE + "/../../blender-kit/scripts/studio/scripts/lib"); import finish_kit as K; g = Image.new("RGB", (W, H))
        for i, s0, m in S:
            for f in range(m):
                used = []
                for p in E.get(i, {}).get("panels", []):
                    b = K.draw_panel(g, p, f / FPS, used)
                    if b: used.append(b); pan.setdefault(s0 + f, []).append(b)
                for b in used: mask[s0 + f, max(0, int(b[1] - 40) // 8):int(b[3] + 48) // 8, max(0, int(b[0] - 40) // 8):int(b[2] + 48) // 8] = True
    for f, b in box.items(): mask[f, max(0, (b[1] - 24) // 8):(b[3] + 32) // 8, max(0, (b[0] - 24) // 8):(b[2] + 32) // 8] = True
    flash = {i for i, q in E.items() if any(p.get("flash") for p in q.get("panels", []))}
    say(); say("PICTURE")
    dark = [f for f in range(n) if Y[f].mean() < 24]; flat = [f for f in range(n) if Y[f].std() < 4]
    if dark or flat: fail(f"black or empty frames: {sorted(set(dark + flat))[:20]}")
    else: say(f"  no black or empty frame (darkest frame, mean brightness {Y.reshape(n, -1).mean(1).min():.0f} of 235)")
    starts = {s0: i for i, s0, _ in S}; cut_found = []
    for f in range(1, n):
        d = np.abs(Y[f] - Y[f - 1])[~(mask[f] | mask[f - 1])].mean(); D[f] = d
    D[0] = 0
    for i, s0, m in S:
        d = D[s0 + 1:s0 + m]
        for k in range(m - 1):
            f = s0 + 1 + k; w = np.r_[d[max(0, k - 4):k], d[k + 1:k + 5]]; md = float(np.median(w))
            if d[k] < .02 and md > .1 or d[k] < .25 * md and md > .1 and min(w) > .5 * md: fail(f"{i} frame {k + 2} (episode frame {f + 1}, {f / FPS:.2f} s) repeats the frame before: change {d[k]:.3f}, neighbours {md:.3f}")
            elif d[k] < .02 and md < .02 and not k % 12: note(f"{i} about frame {k + 2}: picture stands completely still")
            elif d[k] > 2.3 * max(w) and d[k] > .8: (fail if i not in flash else note)(f"{i} frame {k + 2} (episode {f + 1}, {f / FPS:.2f} s): jump, change {d[k]:.2f}, neighbours at most {max(w):.2f}: missing frame, cut or pop")
    for f in range(1, n):
        if D[f] > 14 and D[f] > 3 * np.median(D[max(0, f - 5):f + 6]): cut_found.append(f)
    miss = [f"{i}@{s0}" for i, s0, _ in S if s0 and s0 not in cut_found]; extra = [f for f in cut_found if f not in starts]
    say(f"  hard cuts found {len(cut_found)}, expected {len(S) - 1}" + (f" | cuts not confirmed by picture (whip-pans blur them): {miss}" if miss else "")); extra and fail(f"cut inside a shot at episode frames {[f + 1 for f in extra]}")
    worst = []
    for i, s0, m in S:             # brightness: whole picture and 6x6 regions, against the course of the shot
        Z = np.where(mask[s0:s0 + m].any(0), np.nan, Y[s0:s0 + m]); q = np.nanmean(Z.reshape(m, -1), 1); j2 = np.abs(np.diff(q, 2)); worst.append((i, round(float(j2.max()), 2), int(j2.argmax()) + 2)); lim = .7 if i not in flash else 6
        for k in np.flatnonzero(j2 > lim):
            if j2[k] > 4 * np.median(j2[max(0, k - 6):k + 7]): (note if i in ("c3a", "c3b") else fail)(f"{i} frame {k + 2}: brightness jump {j2[k]:.2f} levels")
        G = np.nanmean(Z.reshape(m, 6, 40, 9, 15), (2, 4)); u = np.abs(G[1:-1] - (G[2:] + G[:-2]) / 2)      # one frame that differs from both neighbours = flicker
        if i not in flash:
            fk = np.argwhere(u > 2.5)
            if len(fk): note(f"{i}: single-frame flicker in {len(fk)} region(s), first frame {fk[0][0] + 2}, row {fk[0][1]}, column {fk[0][2]}, {u.max():.1f} levels")
    say("  strongest brightness step per shot (levels, frame): " + ", ".join(f"{i} {x} f{f}" for i, x, f in worst))
    if any(re.search(r'[\u2e80-\u9fff]', s['text']) for q in E.values() for s in q.get('subs', [])): fail('Chinese characters in a caption')
    # ---- captions
    say(); say("CAPTIONS"); seg = []; files = []
    for a0, b0, m, crop in R["M"]:
        if b0 - a0 < 2 or m is None: continue
        z = np.unpackbits(m)[:(Y1 - Y0) * W].reshape(Y1 - Y0, W).astype(bool); r_ = np.flatnonzero(z.sum(1) >= 3); c_ = np.flatnonzero(z.sum(0) >= 1)
        im = np.pad(255 - np.clip((crop.astype(np.float32) - 120) * 2.2, 0, 255).astype(np.uint8), 40, constant_values=255); p = f"{O}/cap_{a0:04d}.png"; Image.fromarray(im).save(p); p2 = p[:-4] + "b.png"; I_ = Image.fromarray(im); I_.resize((int(I_.width * .6), int(I_.height * .6)), Image.LANCZOS).save(p2); files += [p, p2]; seg.append([a0, b0, os.path.basename(p), (c_[0], r_[0] + Y0, c_[-1], r_[-1] + Y0)])
    for i, s0, m in S:
        for k, p in enumerate(E.get(i, {}).get("panels", [])):
            t = min(E[i]["t"], (m - 3) / FPS); f = s0 + int(t * FPS)
            if f in pan: b = pan[f][min(k, len(pan[f]) - 1)]; q = f"{O}/pan_{i}_{k}.png"; run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(f - .5) / FPS:.4f}", "-i", A.new, "-frames:v", "1", "-vf", f"crop={int(b[2] - b[0])}:{int(b[3] - b[1])}:{max(0, int(b[0]))}:{max(0, int(b[1]))},scale=iw*2:-1,format=gray,negate", q]); files.append(q)
    T = ocr(files, O); [os.remove(p) for p in files if "cap_" in p]; T.update({k: max(t, T.get(k[:-4] + "b.png", ""), key=len) for k, t in T.items() if k.startswith("cap_") and not k.endswith("b.png")})
    where = lambda f: next(((i, f - s0) for i, s0, m in S if s0 <= f < s0 + m), ("?", 0)); num = lambda i: int(re.sub(r"\D", "", i)); spoken = {}; J = script(A.script) if A.script else {}; J0 = {k: list(q) for k, q in J.items()}
    for q in A.caption: k, a_, b_ = q.split("|"); assert any(t == a_ for _, t in J[int(k)]), q; J[int(k)] = [(w, b_ if t == a_ else t) for w, t in J[int(k)]]; say(f"  wanted difference, clip {k}: '{a_}' is captioned '{b_}'")
    for a0, b0, p, bx in seg: spoken.setdefault(num(where(a0)[0]), []).append((a0, b0, T.get(p, ""), bx))
    prev = None
    for k, lines in J.items():
        want = norm(" ".join(t for _, t in lines).replace("f-[BLEEP]-ing", "f BLEEP ing")); L = spoken.get(k, []); got = []; pr = None
        for q in L:
            w = norm(q[2])
            if w == pr: continue       # the same caption goes on over a cut
            got += w; pr = w
        sm = difflib.SequenceMatcher(None, want, got, autojunk=False); df = [(" ".join(want[a:b]), " ".join(got[c:d])) for o, a, b, c, d in sm.get_opcodes() if o != "equal"]; df = [d for d in df if d[0].replace(" ", "") != d[1].replace(" ", "")]
        big = [d for d in df if difflib.SequenceMatcher(None, d[0].replace(" ", ""), d[1].replace(" ", "")).ratio() < .75]
        say(f"  clip {k}: {len(L)} captions, read back {len(want) - sum(len(d[0].split()) for d in df)}/{len(want)} words" + (f" | read differently (script -> picture): {df}" if df else "")); big and note(f"clip {k}: check by eye {big}")
    if E:
        Q = []
        for i, _, _ in S:
            for s in E.get(i, {}).get("subs", []): Q.append([i, s["text"], s["t1"] - s["t0"]]) if not Q or Q[-1][1] != s["text"] else Q[-1].__setitem__(2, Q[-1][2] + s["t1"] - s["t0"])      # one caption running over a cut counts once
        w0 = " ".join(t for _, t, _ in Q); w1 = " ".join(t for q in J.values() for _, t in q); x, y = norm(w1), norm(w0)
        (say if x == y else fail)("  caption list against the script: " + ("every word equal" if x == y else str([(" ".join(x[a:b]), " ".join(y[c:d])) for o, a, b, c, d in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if o != "equal"])))
        q = [(i, t, round(d, 2)) for i, t, d in Q]; fast = [(i, t, d, round(len(t) / d)) for i, t, d in q if len(t) / d > 21 or d < .6]; fast and note(f"short or fast captions (shot, text, seconds, letters per second): {fast}")
        for i, s0, m in S:
            for k, p in enumerate(E.get(i, {}).get("panels", [])):
                t = T.get(f"pan_{i}_{k}.png", ""); want = " ".join([p["title"].lstrip("⚠ ")] + list(p.get("lines", []))); r = difflib.SequenceMatcher(None, "".join(norm(want)), "".join(norm(t))).ratio(); say(f"  panel {i}: '{want}' read back '{t}'") if r > .7 else note(f"panel {i}: '{want}' read back as '{t}'")
    # ---- timing against the spoken words
    say(); say("CAPTION TIMES AGAINST THE SPOKEN WORDS (Whisper on the full mix, its own error is about 0.1-0.2 s)"); wv = [(x, s, e) for w, s, e, _ in sp["words"] for x in norm(w)]
    cw = []; pr = None
    for a0, b0, p, bx in seg:
        t = norm(T.get(p, ""))
        if t == pr and cw: cw[-1][3] = b0; continue
        pr = t; cw.append([len(cw), t, a0, b0])
    flat_ = [(x, k) for k, t, *_ in cw for x in t]; sm = difflib.SequenceMatcher(None, [x for x, _ in flat_], [x for x, *_ in wv], autojunk=False); at = {}
    for A_ in sm.get_matching_blocks():
        for q in range(A_.size): at[A_.a + q] = wv[A_.b + q][1:]
    pos = 0; off = []
    for k, t, a0, b0 in cw:
        first = at.get(pos); last = at.get(pos + len(t) - 1); s = a0 / FPS; e = (b0 + 1) / FPS
        if first: off.append(s - first[0]); abs(s - first[0]) > .35 and note(f"'{' '.join(t)}' appears at {s:.2f} s, its first word at {first[0]:.2f} s ({s - first[0]:+.2f})")
        if last and e < last[1] - .3: note(f"'{' '.join(t)}' goes away at {e:.2f} s, its last word ends {last[1]:.2f} s")
        pos += len(t)
    if A.quick: wv = []
    if off: say(f"  {len(off)} of {len(cw)} captions could be timed: middle offset {np.median(off):+.2f} s, range {min(off):+.2f} to {max(off):+.2f}")
    x, y = norm(" ".join(t for q in J0.values() for _, t in q).replace("f-[BLEEP]-ing ", "")), [w for w, *_ in wv]; sm = difflib.SequenceMatcher(None, x, y, autojunk=False); ok = sum(b.size for b in sm.get_matching_blocks()); say(f"  words of the script heard by the transcriber: {ok}/{len(x)} = {100 * ok / max(1, len(x)):.0f} %"); A.quick or [say(f"     script '{' '.join(x[a:b])}' heard '{' '.join(y[c:d])}'") for o, a, b, c, d in sm.get_opcodes() if o != "equal"]
    # ---- faces and safe areas
    say(); say("FACES AND SAFE AREAS"); tr = dict(q.split("=", 1) for q in A.track); hit = {}; out_ = {}
    for i, s0, m in S:
        p = tr.get(i) or (f"{A.tracks}/{i}/track.json" if A.tracks else ""); F = json.load(open(p))["faces"] if p and os.path.exists(p) else {}
        if not F: say(f"  {i}: no face list for this shot, look at the sheet")
        for f in range(m):
            B = [("caption", box[s0 + f])] if s0 + f in box else []; B += [("panel", b) for b in pan.get(s0 + f, [])]
            for k, b in B:
                b = [b[0] / W, b[1] / H, b[2] / W, b[3] / H]
                for who, q in F.items():
                    q = q.get(str(f + 1))
                    if not q or q[2] - q[0] > 1.2: continue
                    ix = min(b[2], q[2]) - max(b[0], q[0]); iy = min(b[3], q[3]) - max(b[1], q[1])
                    if ix > .004 and iy > .004: h = hit.setdefault((i, k, who), [f + 1, f + 1, 0]); h[1] = f + 1; h[2] = max(h[2], iy / (q[3] - q[1]))
                for app, (tp, bt, le, ri, col) in APPS.items():
                    for w, x in (("top", tp / H - b[1]), ("bottom", b[3] - 1 + bt / H), ("left", le / W - b[0]), ("button column", b[2] - 1 + ri / W if b[3] > col / H else 0)):
                        if x * (H if w in ("top", "bottom") else W) >= 1: h = out_.setdefault((i, k, app + " " + w), [f + 1, f + 1, 0]); h[1] = f + 1; h[2] = max(h[2], x * (H if w in ("top", "bottom") else W))
    for (i, k, who), (a0, b0, x) in hit.items(): (fail if x > .08 else note)(f"{i}: {k} over the head box of {who}, frames {a0}-{b0}, {100 * x:.0f} % of its height")
    if not hit: say("  no caption or panel touches a head box")
    for (i, k, w), (a0, b0, x) in out_.items(): note(f"{i}: {k} {x:.0f} px inside {w}, frames {a0}-{b0}")
    # ---- sound
    say(); say("SOUND (measured, nobody listened)"); q = SO["whole"]; say(f"  {q['I']:.1f} LUFS, range {q['LRA']:.1f}, true peak {q['peak']:.1f} dBFS, left/right {SO['balance']:+.1f} dB, first sound {SO['first_sound']:.2f} s, silences over .3 s: {[(round(a, 2), round(b, 2)) for a, b in SO['silences']]}"); say("  loudness per shot: " + ", ".join(f"{i} {x['I']:.1f}" for i, x in SO["shots"].items()))
    if not -15.5 < q["I"] < -12.5: fail(f"loudness {q['I']} LUFS (aim -14)")
    if q["peak"] > -.9: fail(f"true peak {q['peak']} dBFS (limit -1)")
    if SO["clip"]: fail(f"{SO['clip']} clipped samples")
    stem = {k: clicks(pcm(p, 48000, 2)) for k, p in (("voice", A.voice), ("effects/music", A.sfx)) if p}; cue = [(c["t"], c["sound"]) for c in json.load(open(A.cues))["cues"]] if A.cues else []; un = []
    for t, r, x in SO["clicks"]:
        c = [s for a, s in cue if -.04 < t - a < .35 and "music" not in s]; i, f = where(int(t * FPS)); c or un.append((round(float(t), 2), i, round(x, 3), *[k for k, q in stem.items() if any(abs(t - u[0]) < .03 for u in q)]))
    say(f"  sharp ticks: {len(SO['clicks'])}, of these without a sound effect starting there: {len(un)} {un[:14]}")
    if len(sp["bleep"]) != 1: note(f"{len(sp['bleep'])} bleeps found, script has 1: {[b['at'] for b in sp['bleep']]}")
    for b in sp["bleep"]:
        say(f"  bleep {b['at'][0]}-{b['at'][1]} s; left under it with the tone removed {b['under'][0]} dB, just before it {b['under'][1]} dB" + (f"; voice stem inside: peak {b['stem_peak_inside']:.5f}" if "stem_peak_inside" in b else ""))
        if b.get("stem_peak_inside", 0) and b["stem_peak_inside"] > 1e-3: fail("the voice is not silent under the bleep")
        for k, t, h in b["tests"]: say(f"     {k}: {t}"); h and fail(f"swear word recognised in '{k}': {t}") if not k.startswith("mix with") else h and note("the transcriber guesses the word when the gap stays in; it does the same with silence, compare the other lines")
    # ---- against the old version
    if old:
        say(); say(f"AGAINST {os.path.basename(A.old)} (8x8 pixel blocks, captions and panels left out)"); os_ = {i: (s0, m) for i, s0, m in OS}; ch = set(A.changed.split(",")); mo = {}
        for c in old["C"]: mo[int(c[0])] = c[2:]
        for i, s0, m in S:
            if i not in os_: say(f"  {i}: not in the old version"); continue
            o0, k = os_[i]; l = min(m, k); mx, wh = [], []; area = np.zeros((240, 135), bool)
            for f in range(l):
                e = np.maximum(np.abs(Y[s0 + f] - old["Y"][o0 + f].astype(np.float32)), np.maximum(np.abs(R["U"][s0 + f].astype(np.float32) - old["U"][o0 + f]), np.abs(R["V"][s0 + f].astype(np.float32) - old["V"][o0 + f]))); z = mask[s0 + f].copy(); b = mo.get(o0 + f)
                if b is not None: z[max(0, (b[1] - 24) // 8):(b[3] + 32) // 8, max(0, (b[0] - 24) // 8):(b[2] + 32) // 8] = True
                e[z] = 0; mx.append(float(e.max())); wh.append(int((e > 2.5).sum())); area |= e > 4
            d = [f + 1 for f in range(l) if mx[f] > 4 or wh[f] > 12]; t = f"  {i}: {m} frames (old {k}), {l - len(d)} of {l} equal, largest block difference {max(mx):.1f}"
            yy, xx = np.nonzero(area); wh_ = f", inside x {xx.min() * 8}-{xx.max() * 8 + 8}, y {yy.min() * 8}-{yy.max() * 8 + 8}" if len(yy) else ""
            if i in ch: say(t + (f", {len(d)} different from {d[0]} to {d[-1]}{wh_}" if d else "") + "  [was meant to change]")
            elif d or m != k: fail(t.strip() + (f", different frames {d[:8]}{'...' if len(d) > 8 else ''}, up to {max(wh)} blocks{wh_}" if d else ", another length"))
            else: say(t)
    if A.quick: say("  --quick: the speech part was left out, so the lines about heard words and the bleep above mean nothing")
    say(); say(f"RESULT: {len(bad)} problem(s)"); [say(f"  {k + 1}. {b}") for k, b in enumerate(bad)]; say(f"time: picture {t_pic:.0f} s, sound {t_so:.0f} s, speech {t_sp:.0f} s, all {time.time() - T0:.0f} s")
    open(O + "/report.txt", "w", encoding="utf-8").write("\n".join(log)); json.dump(dict(problems=bad, sound=SO, speech=sp, captions=[(a, b, T.get(p, ""), [int(x) for x in bx]) for a, b, p, bx in seg]), open(O + "/report.json", "w"), indent=1, default=float)
    CODE = 1 if bad else 0
    fr = [s0 + int(m * x) for _, s0, m in S for x in (0, .12, .35, .6, .85, .999)]; e = "+".join(f"eq(n\\,{f})" for f in fr); run(["ffmpeg", "-v", "error", "-y", "-i", A.new, "-vf", f"select='{e}',scale=360:640,tile=6x3", "-fps_mode", "passthrough", "-q:v", "3", O + "/sheet_%d.jpg"])
if __name__ == "__main__": main(); sys.exit(CODE)
