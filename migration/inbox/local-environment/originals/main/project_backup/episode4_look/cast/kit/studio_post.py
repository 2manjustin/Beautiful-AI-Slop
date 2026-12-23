"""studio_post.py - finishing (grade), quality gate, voices, sound mix, subtitles and the mp4."""
import hashlib, importlib.util, json, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
NAVY = (13, 24, 48); CREAM = (244, 232, 208)


MOOD = {"rush": "bright", "closed": "night"}      # moods finish_kit does not name itself


def _basic_grade(a):
    from grade_a import grade
    grade(*a)


def finish(src, dst, s, look, subs, fps):
    """rendered frames of one shot -> dst/<same frame numbers>.png with grade, subtitles and HUD. Every frame is treated the same"""
    os.makedirs(dst, exist_ok=True)
    if importlib.util.find_spec("finish_kit"):
        import finish_kit as K; look = look if isinstance(look, dict) or look in K.LOOKS else MOOD.get(look, "evening"); t = dst + "_tmp"; tr = os.path.join(os.path.dirname(dst), "track.json"); r = K.finish(src, t, look=look, fps=fps, start=1, subs=subs, panels=s, track=tr if os.path.exists(tr) else None, formats=("full",))["full"]
        for f in os.listdir(r): os.replace(os.path.join(r, f), os.path.join(dst, f"{int(re.sub('[^0-9]', '', f)):05d}.png"))
        os.rmdir(r); os.rmdir(t); return
    J = [(os.path.join(src, f), os.path.join(dst, f"{int(f[:-4]):05d}.png")) for f in sorted(os.listdir(src)) if f.endswith(".png")]
    with ProcessPoolExecutor(6) as ex: list(ex.map(_basic_grade, J))


# ---- quality gate: every finished shot passes this before it may enter a video
def basic(p):
    """plain faults that are wrong in any picture of this show"""
    import numpy as np; from PIL import Image
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32); L = a @ np.array([.3, .59, .11], np.float32); bad = []; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if ((r > 200) & (b > 200) & (g < 60)).mean() > .001: bad.append("a picture is missing (magenta areas)")
    if L.mean() < 14: bad.append("almost black")
    if L.std() < 9: bad.append("empty, nothing to see")
    return bad, a.shape[:2]


def gate(done, size, mood="evening", subs=(), panels=(), fps=24, step=1):
    """-> (reasons to refuse the shot, remarks). finish_kit's checker (S3) compares with the user's floor pictures; its hard faults and anything below the floor refuse the shot"""
    fr = sorted(f for f in os.listdir(done) if re.fullmatch(r"\d{5}\.png", f)); pick = sorted({*fr[::max(1, len(fr) // 12)], fr[-1]}); no, say = [], []
    for f in pick:
        b, wh = basic(os.path.join(done, f)); no += [f"frame {int(f[:5])}: {x}" for x in b]
        if wh != (size[1], size[0]): no.append(f"wrong size {wh[1]}x{wh[0]}"); break
    if importlib.util.find_spec("finish_kit"):
        import finish_kit as K; tr = os.path.join(os.path.dirname(done), "track.json"); m = mood if mood in K.MOODF else MOOD.get(mood, "any"); m = m if m in K.MOODF else "any"
        r = K.check(done, track=tr if os.path.exists(tr) else None, mood=m, sheet=os.path.join(done, "check.jpg"), fps=fps / step, subs=subs, panels=panels) if len(fr) > 1 else K.check([os.path.join(done, fr[0])], track=still_track(tr, int(fr[0][:5])), mood=m, workers=1)
        for w, v in r["summary"].items():
            if w == "missing frame" and step > 1: continue
            hard = any(q["hard"] for q in r["problems"] if q["what"] == w); (no if hard else say).append(f"{w}" + (f" ({v['count']} frames)" if v["count"] > 1 else ""))
        if r["floor"] == "below": no.append("below the user's quality floor: " + ", ".join(w for w in r["summary"] if w in FLOORW))
    return list(dict.fromkeys(no)), say
FLOORW = ("too dark", "too bright", "not warm enough", "too warm", "colours too weak", "colours too strong", "soft picture", "grain or render noise", "no real highlights")


def still_track(p, f):
    if not os.path.exists(p): return None
    T = json.load(open(p)); T.pop("swing", None); T["faces"] = {n: {"0": d.get(str(f)) or next(iter(d.values()))} for n, d in T["faces"].items() if d}
    for q in (T.get("texts") or {}).values(): q["boxes"] = {"0": q["boxes"].get(str(f)) or next(iter(q["boxes"].values()))} if q["boxes"] else {}
    return T


def checker_name():
    return "finish_kit.check (user's floor pictures) + basic faults" if importlib.util.find_spec("finish_kit") else "basic faults only (finish_kit's checker is not installed)"


def fingerprint(*x):
    p = os.path.join(H, "finish_kit.py"); return hashlib.sha1((json.dumps(x, sort_keys=True) + (open(p, encoding="utf-8").read() if os.path.exists(p) else "")).encode()).hexdigest()[:12]


# ---- pictures with text
def font(size, *names):
    from PIL import ImageFont
    for f in names or ("georgiab.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default()


def card(text, size, path):
    from PIL import Image, ImageDraw
    w, h = size; im = Image.new("RGB", tuple(size), NAVY); d = ImageDraw.Draw(im); L = str(text).split("\n"); y = h / 2 - (len(L) - 1) * h * .06
    for i, l in enumerate(L):
        s = int(h * (.10 if i == 0 else .05))
        while font(s).getlength(l) > w * .86 and s > 12: s -= 2
        d.text((w / 2, y), l, font=font(s), fill=CREAM, anchor="mm"); y += h * .12
    im.save(path)


def sheet(items, out, title, size=(1920, 1080)):
    """approval sheet: one picture per shot with its number, length and words"""
    from PIL import Image, ImageDraw
    tall = size[1] > size[0]; cols, cw, ch = (6, 330, 580) if tall else (3, 640, 360); f = lambda s, b=0: font(s, "segoeuib.ttf" if b else "segoeui.ttf", "arial.ttf"); cols = min(cols, len(items)); rows = -(-len(items) // cols); bar = 112 if tall else 88; top = 40; im = Image.new("RGB", (cols * cw, top + rows * (ch + bar)), (24, 24, 26)); d = ImageDraw.Draw(im); d.text((10, 7), title, font=f(19, 1), fill=(235, 235, 235))
    for i, (p, a, b, bad) in enumerate(items):
        x, y = i % cols * cw, top + i // cols * (ch + bar); q = Image.open(p).convert("RGB"); q.thumbnail((cw - 6, ch), Image.LANCZOS); im.paste(q, (x + (cw - q.width) // 2, y)); d.text((x + 10, y + ch + 5), a, font=f(17, 1), fill=(255, 214, 120)); F = f(15); ln = [""]; y += ch + 28
        if bad: d.text((x + 10, y), next(t for t in ("CHECK: " + bad[:k] for k in range(len(bad), 0, -1)) if f(13, 1).getlength(t) < cw - 20), font=f(13, 1), fill=(255, 110, 90)); y += 20
        for w in b.split():
            if F.getlength(ln[-1] + " " + w) > cw - 22: ln.append("")
            ln[-1] = (ln[-1] + " " + w).strip()
        [d.text((x + 10, y + 19 * k), l, font=F, fill=(235, 235, 235)) for k, l in enumerate(ln[:3])]
    im.save(out, quality=92)


# ---- subtitles
def spoken(l):
    """when each word of a caption is said: words heard in the recording (words.py writes <recording>.words.json beside it) matched to the words of the script, also where the
    listener misheard one. -> [(word, second in the line)] or None"""
    import difflib, re; w = (l.get("wav") or "").replace("_bleep.wav", ".wav"); j = w[:-4] + ".words.json"
    if not w or not os.path.exists(j): return None
    H = json.load(open(j)); T = l["text"].split(); n = lambda x: re.sub(r"[^a-z0-9]", "", x.lower()); NUM = dict(ten="10", fifteen="15", ninety="90", four="4", three="3", five="5", thirteen="13"); S = lambda a, b: 1. if n(NUM.get(n(a), a)) == n(b) else difflib.SequenceMatcher(None, n(a), n(b)).ratio()
    a, b = len(T), len(H); D = [[0.] * (b + 1) for _ in range(a + 1)]
    for i in range(a - 1, -1, -1):
        for k in range(b - 1, -1, -1): q = S(T[i], H[k][0]); D[i][k] = max(D[i + 1][k], D[i][k + 1], q + D[i + 1][k + 1] if q >= .5 else 0)
    i = k = 0; A = {}
    while i < a and k < b:
        q = S(T[i], H[k][0])
        if q >= .5 and D[i][k] == q + D[i + 1][k + 1]: A[i] = H[k][1]; i += 1; k += 1
        elif D[i][k] == D[i + 1][k]: i += 1
        else: k += 1
    A.setdefault(0, H[0][1]); A[a] = H[-1][2]; K = sorted(A); L = [len(x) + 1 for x in T]; out = []
    for p, q in zip(K, K[1:]):      # misheard words lie between the heard ones, by their length
        W = sum(L[p:q]) or 1
        for m in range(p, q): out.append((T[m], A[p] + (A[q] - A[p]) * sum(L[p:m]) / W))
    return out


def subtitle_parts(V, tall=True):
    """every line of one video in film seconds, long lines in parts that end where the sentence pauses -> [(t0, t1, words, who)]"""
    import finish_kit as K; out = []; R = V["lines"]
    for i, l in enumerate(R):
        a, b = l["t0"], l["t1"] + .12; b = min(b, R[i + 1]["t0"]) if i + 1 < len(R) else b
        P = [dict(q, text=q["text"].replace('."', ".'")) for q in K.captions(l["text"].replace(".'", '."'), a, b, chars=27 if tall else 62)]; W = spoken(l)
        if W and sum(len(q["text"].split()) for q in P) == len(W):      # every part appears when its first word is said and stays until the next one, at most .5 s after its last word
            k = 0; X = []
            for q in P: X.append(a + max(0, W[k][1] - .04)); k += len(q["text"].split())
            for i_, q in enumerate(P): q["t0"] = X[i_]; q["t1"] = X[i_ + 1] if i_ + 1 < len(P) else b
            i_ = 0
            while i_ < len(P):      # a caption that would flash by (under .8 s) is joined with its shorter neighbour
                if P[i_]["t1"] - P[i_]["t0"] < .8 and len(P) > 1:
                    j_ = min([k_ for k_ in (i_ - 1, i_ + 1) if 0 <= k_ < len(P)], key=lambda k_: len(P[k_]["text"])); u, w_ = sorted((i_, j_))
                    if len(P[u]["text"] + P[w_]["text"]) < 40: P[u] = dict(P[u], t1=P[w_]["t1"], text=P[u]["text"] + " " + P[w_]["text"]); del P[w_]; i_ = 0; continue
                i_ += 1
        out += [(q["t0"], q["t1"], q["text"], None) for q in P]
    return out


def shot_subs(parts, t, dur, y=None): return [dict(**(y if isinstance(y, dict) else {"y": y} if y else {}), t0=round(max(0, a - t), 3), t1=round(min(dur, b - t), 3), text=x, who=w) for a, b, x, w in parts if b > t + .02 and a < t + dur - .02]


def srt(parts, path):
    ms = lambda t: (lambda n: f"{n // 3600000:02d}:{n // 60000 % 60:02d}:{n // 1000 % 60:02d},{n % 1000:03d}")(round(t * 1000)); open(path, "w", encoding="utf-8").write("".join(f"{i}\n{ms(a)} --> {ms(b)}\n{t}\n\n" for i, (a, b, t, _) in enumerate(parts, 1)))


# ---- sound
def cues(S, P, V, base):
    """everything that is heard, in film seconds. This is what sound_kit.mix() gets"""
    by = {s["id"]: s for s in P["shots"]}; O = [(by[i], t) for i, t in V["order"]]; m = S.get("music"); m = [] if not m else m if isinstance(m, list) else [m]
    return dict(title=S.get("title"), fps=P["fps"], length=V["length"], base=base, music=[dict(q, t0=q.get("t0", 0), t1=q.get("t1", V["length"])) for q in m], sfx=[dict(name=x["sfx"], t=round(t + x["t"], 3), gain=x.get("gain", 1), opts=x.get("opts"), shot=s["id"], **({"file": x["file"]} if x.get("file") else {})) for s, t in O for x in s["sfx"]],
                quiet=[[round(t + a, 3), round(t + b, 3)] for s, t in O for a, b in s["quiet"]], cuts=[t for _, t in O[1:]]), [dict(wav=l["wav"], t0=l["t0"], t1=l["t1"], who=l.get("who"), vo=bool(l.get("offscreen")), text=l["text"], no=l.get("no"), mute=l.get("mute")) for l in V["lines"] if l.get("wav")]


def effect_name(n, have):
    """"pencil scratching" -> the effect called pencil"""
    w = [q for q in re.split(r"[^a-z0-9]+", n.lower()) if q]; j = "_".join(w); return j if j in have else next((h for h in have if h.replace("_", "") == "".join(w)), None) or next((h for q in w for h in have if q == h or len(q) > 4 and (q.startswith(h) or h.startswith(q))), None)


def sound(S, P, V, base, out):
    """-> (wav, what was used). sound_kit makes music and effects; without it only the voices and sound files of the story are heard"""
    C, W = cues(S, P, V, base); json.dump(dict(C, voices=W), open(out[:-4] + ".cues.json", "w"), indent=1)
    if importlib.util.find_spec("sound_kit"):
        import math, sound_kit as K
        dB = lambda g: 20 * math.log10(max(.001, g)); Q, miss = [], []; mute = [[v["t0"] + a, v["t0"] + b] for v in W for a, b in v.get("mute") or []]
        for m in C["music"]:
            L = m["t1"] - m["t0"]; o = dict(m.get("opts") or {}); m.get("peak") is not None and o.setdefault("peak", m["peak"] - m["t0"])
            tail = {"cut": m["t1"]} if m.get("end") == "cut" else {"end": m["t1"], "fade_out": o.pop("fade_out", 1.0)}
            if m.get("file"): import numpy as np; x = K.load(m["file"]); n = int(L * K.SR); Q.append(dict(t=m["t0"], sound=np.tile(x, (n // len(x) + 1, 1))[:n] if x.ndim == 2 else np.tile(x, n // len(x) + 1)[:n], bus="music", gain=dB(m.get("volume", 1)), **tail)); continue      # a file of the user's own takes the place of the made music
            Q.append(dict(t=m["t0"], sound="music:" + m["name"], opts=dict(o, length=L), gain=dB(m.get("volume", 1)), **tail))
        for x in C["sfx"]:
            o = dict(x.get("opts") or {}); own = {k: o.pop(k) for k in ("fade_in", "fade_out", "pan", "cut", "end", "bus") if k in o}; n = effect_name(x["name"], K.EFFECTS); t = x["t"]; ble = "bleep" in x["name"].lower()
            if ble and mute: a, b = min(mute, key=lambda q: abs(q[0] - t)); own["censor"] = True; o["length"] = round(b - a, 3); t = a      # the bleep goes to where the word really is
            if x.get("file"): Q.append(dict(t=t, sound=K.load(x["file"]), gain=dB(x["gain"]), **own)); continue
            if n is None: miss.append(f"no sound called \"{x['name']}\""); continue
            Q.append(dict(t=t, sound=n, opts=o, gain=dB(x["gain"]), **{**({"censor": True} if ble else {}), **own}))
        try: r = K.mix(Q, [dict(t=v["t0"], src=v["wav"], id=v["no"]) for v in W], V["length"], out); [print("  sound:", w) for w in [*miss, *r["warnings"]]]; return out, f"sound_kit, {len(Q)} cues, {len(W)} voices"
        except Exception as e: print(f"note: sound_kit failed ({type(e).__name__}: {e}), only voices are heard")
    T = V["length"]; inp, fl, a = [], [f"anullsrc=r=48000:cl=stereo,atrim=0:{T}[s0]"], "[s0]"; k = 0
    for w, t, g in [(v["wav"], v["t0"], 1) for v in W] + [(x["file"], x["t"], x["gain"]) for x in C["sfx"] if x.get("file")]: inp += ["-i", w]; fl.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g},adelay={round(t * 1000)}:all=1[a{k}]"); a += f"[a{k}]"; k += 1
    for m in C["music"]:
        if m.get("file"): q = "".join(f",volume=0:enable='between(t,{x - m['t0']:.3f},{y - m['t0']:.3f})'" for x, y in C["quiet"] if y > m["t0"]); L = m["t1"] - m["t0"]; inp += ["-stream_loop", "-1", "-i", m["file"]]; fl.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{L},volume={m.get('volume', .2)}{q},afade=t=out:st={max(0, L - .8)}:d=.8,adelay={round(m['t0'] * 1000)}:all=1[a{k}]"); a += f"[a{k}]"; k += 1
    fl.append(f"{a}amix=inputs={k + 1}:normalize=0:duration=first,alimiter=limit=.89:level=0[o]"); r = subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fl), "-map", "[o]", "-t", str(T), out], capture_output=True, text=True, errors="replace")
    if r.returncode: raise RuntimeError("the sound could not be mixed:\n" + r.stderr[-900:])
    return out, "voices and sound files only (sound_kit is not installed, music and effects are missing)"


# ---- video
def video(clips, wav, out, size, fps, length, draft=False):
    """clips = [(numbered pictures 'x/%04d.png' or one picture, frames, picture rate)] in order"""
    folder = os.path.dirname(out); name = os.path.splitext(os.path.basename(out))[0]; w, h = size; inp, fl = [], []
    for i, (pat, n, f) in enumerate(clips):
        inp += ["-framerate", f"{f:g}", "-start_number", "1", "-i", pat] if "%" in pat else ["-loop", "1", "-framerate", str(fps), "-t", f"{n / fps + .1:.4f}", "-i", pat]
        fl.append(f"[{i}:v]scale={w}:{h}:flags=lanczos,fps={fps},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n},setpts=PTS-STARTPTS,setsar=1,format=gbrp[v{i}]")
    stamp = "drawtext=text='DRAFT - not final quality':font='Segoe UI':fontsize=h*.017:fontcolor=0xFFC850:borderw=1:x=w*.03:y=h*.012," if draft else ""; fl.append("".join(f"[v{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=0,{stamp}scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[vo]"); g = f"{folder}/{name}.filter.txt"; open(g, "w", encoding="utf-8").write(";\n".join(fl)); t = f"{folder}/{name}.part.mp4"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-i", wav, "-/filter_complex", f"{name}.filter.txt", "-map", "[vo]", "-map", f"{len(clips)}:a", "-c:v", "libx264", "-preset", "fast" if draft else "slow", "-crf", "22" if draft else "15", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-t", f"{length}", "-movflags", "+faststart", t], cwd=folder, capture_output=True, text=True, errors="replace")
    if r.returncode: raise RuntimeError("ffmpeg could not make the video:\n" + r.stderr[-1500:])
    os.replace(t, out); os.remove(g)
