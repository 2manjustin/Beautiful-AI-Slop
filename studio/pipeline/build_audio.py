"""EP = series/episode, for example my-series/ep05
   build_audio.py EP            the whole sound is mixed (missing voices stop it; with --make-voices they are made first) -> build/SERIES/EP/audio/{mix,voices,music_sfx}.wav + timing.json
   build_audio.py EP --lines    only shows every line: cached, TAKE (finished file found, taken in by the next build) or MISSING; length, start
   build_audio.py EP --reroll LINE [n]   n new takes (default 4) of ONE line -> build/SERIES/EP/takes/LINE_t*.wav; listen, then:
   build_audio.py EP --use LINE FILE     this take becomes the line (cached; everything else stays)
   build_audio.py --sfx-bank    writes every sound once, at one loudness -> build/sfx/*.wav
Each line is its own file, named by character + spoken text + settings + take: only a changed line is made again. Voices: the approved ones of the series, local and free, natural speed.
A take with a NAME.json beside NAME.wav that holds "words": [[word, from, to], ...] brings its own word times; otherwise Whisper measures them.
Music is at exactly zero in every music_mute_windows entry, whatever the music cues say."""
import os, sys, subprocess, time
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/lib")
import machine, manifest as M
from manifest import ROOT, J, dump, sha
machine.activate()

PRE = {"哎呀": "Aiya"}      # Mandarin spoken before a word: gets its own sound in the timing, never a caption
def words_of(wav, text, say=None, sounds=None):
    """word times of a new take: Whisper on the processor, forced onto the script's words, then the edges moved to the real pauses. T = shown, W = spoken"""
    import re, json, numpy as np, sound_kit as K; x = K.load(wav).mean(1); T = M.tokens(text); W = M.tokens(say or text); W = W if len(W) == len(T) else T; job_words, own, stops = [], [], set()
    for w in W:
        z = re.findall(r"[^\x00-\x7f—…’]+", w); w = re.sub(r"[^\x00-\x7f]", " ", w.replace("’", "'")).strip()
        for q in z: job_words.append(next((v for k, v in {**PRE, **(sounds or {})}.items() if k in q), "Aiya"))
        own.append(len(job_words)); job_words.append(w); stops |= {len(job_words) - 1} if W[len(own) - 1][-1] in ".?!,—…" else set(); stops |= set(range(own[-1] - len(z), own[-1]))
    job = f"{machine.get('build_root')}/words_{os.getpid()}.json"; dump(job, dict(words=job_words)); p = subprocess.run([machine.get("whisper_python", "measure the word times of a new take (a Python with openai-whisper), unless the take has a .json with \"words\" beside it, see HANDOFF.md"), "-X", "utf8", H + "/lib/words.py", wav, job], capture_output=True, text=True, encoding="utf-8"); os.remove(job)
    if p.returncode: sys.exit("STOP: word timing failed: " + p.stderr[-600:])
    r = json.loads(p.stdout.strip().splitlines()[-1]); t = [list(q) for q in r["times"]]; on = np.flatnonzero(np.abs(x) > .02 * np.abs(x).max()); a0, z0 = on[0] / K.SR, on[-1] / K.SR
    h = K._n(.01); e = np.sqrt(np.mean(x[:len(x) // h * h].reshape(-1, h) ** 2, 1)); low = e < .035 * np.percentile(e, 95); G = []; k = 0      # pauses of .06 s and more
    while k < len(low):
        n = k
        while n < len(low) and low[n]: n += 1
        if n - k >= 6 and k and n < len(low): G.append((k * .01, n * .01))
        k = max(n, k + 1)
    for i in range(len(t) - 1):
        b = t[i][1]; stop = i in stops; near = [g for g in G if g[0] < b + (.45 if stop else .06) and g[1] > b - (.2 if stop else .06) and g[0] > t[i][0] + .04 and g[1] < t[i + 1][1] + (.45 if stop else 0)]
        if stop and not near:      # no real pause: the quietest moment just after the measured edge
            u, v = max(0, round((b - .05) * 100)), min(len(e), round((b + .3) * 100)); c = np.convolve(e, np.ones(3) / 3, "same")[u:v]
            if len(c): q = (u + int(c.argmin())) * .01; t[i][1] = t[i + 1][0] = q; t[i + 1][1] = max(t[i + 1][1], q + .05)
        if near: g = max(near, key=lambda g: g[1] - g[0]); t[i][1], t[i + 1][0] = g; t[i + 1][1] = max(t[i + 1][1], g[1] + .05)
    t[0][0] = a0; t[-1][1] = z0; return [[c.strip(".,?!—…"), round(float(t[o][0]), 3), round(float(t[o][1]), 3)] for c, o in zip(T, own)], a0, z0, r["heard"]
def given(wav, l):
    """hand-checked word times beside a take: NAME.json with "words" [[word, from, to], ...] in seconds of the file; lead / end are optional"""
    p = os.path.splitext(wav)[0] + ".json"; d = J(p) if os.path.exists(p) else {}
    if not d.get("words"): return None
    if [M.plain(w[0]) for w in d["words"]] != [M.plain(x) for x in M.tokens(l["text"])]: sys.exit(f"STOP: the words in {p} are not the words of line {l['id']} in the settings file")
    return d["words"], d.get("lead", d["words"][0][1]), d.get("end", d["words"][-1][2]), d.get("heard", "word times given with the take")
def store(l, wav, src, E):
    import sound_kit as K; os.makedirs(os.path.dirname(l["wav"]), exist_ok=True); x = K.load(wav); tmp = l["wav"] + ".part.wav"; K.save(tmp, x); os.replace(tmp, l["wav"]); w, a, b, heard = given(wav, l) or words_of(l["wav"], l["text"], l.get("say"), E.pron.get("_sounds")); dump(l["wav"][:-4] + ".json", dict(line=l["id"], text=l["text"], lead=round(a, 4), end=round(b, 4), words=w, heard=heard, source=src)); print(f"  {l['id']}: {b - a:.2f} s, heard: {heard}")
def voice_of(E, who):
    """the locked voice of a character: the series folder first, then VoiceStudio. voice.wav + voice.json with "text" """
    B = [f"{E.project}/voices/{who}"] + ([f"{machine.get('voice_studio')}/voices/{who}"] if machine.get("voice_studio") else []); return next((b for b in B if os.path.exists(b + "/voice.wav") and os.path.exists(b + "/voice.json")), None) or sys.exit(f"STOP: no approved voice for '{who}'. Looked for voice.wav and voice.json in: {', '.join(B)}")
def takes(E, l, n):
    vd = voice_of(E, l["character"]); lang = l.get("voice_settings", {}).get("language") or sys.exit(f"STOP: line {l['id']} needs voice_settings.language (English, Chinese ...) before its voice can be made"); VS = machine.get("voice_studio", "make voice lines (the folder that holds models/)")
    o = f"{E.build}/takes"; os.makedirs(o, exist_ok=True); job = f"{o}/{l['id']}.job.json"; dump(job, dict(who=l["character"], text=M.spoken(l.get("say", l["text"]), E.pron), language=lang, voice_dir=vd, models=VS + "/models", seed=int(time.time()) % 100000, n=n, out=f"{o}/{l['id']}_t"))
    cmd = machine.get("voice_command")
    if cmd: fill = dict(voice_studio=VS, voice_python=machine.get("voice_python") or "", gpu_lock=machine.get("gpu_lock") or "", script=H.replace("\\", "/") + "/lib/tts_local.py", job=job); cmd = [q.format(**fill) for q in cmd]; [machine.get(k, "run voice_command") for k in ("voice_python", "gpu_lock") if any("{" + k + "}" in q for q in machine.get("voice_command"))]      # gpu_lock waits its turn, so it never disturbs a render
    else: cmd = [machine.get("voice_python", "make voice lines (a Python with qwen_tts)"), "-X", "utf8", H + "/lib/tts_local.py", job]
    try: bad = subprocess.run(cmd).returncode
    except OSError as e: sys.exit(f"STOP: the voice program did not start: {e}")
    if bad: sys.exit("STOP: the voices were not made")
    return [f"{o}/{l['id']}_t{k + 1}.wav" for k in range(n)]
def sound(name, opts, project=None):
    """one effect: the series' own file first (projects/SERIES/sounds/NAME.wav), then made by the kit; loudest .1 s always at -18, so a gain means the same for every sound"""
    import sound_kit as K, fx3; own = f"{project}/sounds/{name}.wav"
    if project and os.path.exists(own): return K.level(K.load(own), -18, .1)
    R = J(ROOT + "/templates/sfx.json"); g = R.get(name) or sys.exit(f"STOP: no sound '{name}' in studio/pipeline/templates/sfx.json and no {own}"); kind, f = g.split("."); return K.effect(f, **opts) if kind == "kit" else __import__(kind).fx(f, **opts)      # fx3, fx4 ... = modules in lib/
def spans(l, talk=False):
    """a line with "scream": [[first word, last word], ...]: (from, to) in seconds of its file, of the screamed stretches or of the talking between them"""
    W = [(p - l["t"], q - l["t"]) for _, p, q in l["words"]]; S = [(W[a][0], W[b][1]) for a, b in l["scream"]]
    if not talk: return S
    e = [W[0][0]] + [b for _, b in S]; s = [a for a, _ in S] + [W[-1][1]]; return [(a, b) for a, b in zip(e, s) if b - a > .1]
def prep(path, gain=0, l=None):
    import sound_kit as K, numpy as np; x = K.load(path).mean(1); x = np.repeat(x[:, None], 2, 1).copy()
    if l and "file_gain" in l: return K.limit(K.fades(x * K.db(l["file_gain"] + gain), .004, .02), -3.5, .05)      # a locked take: one fixed gain in dB
    if l and l.get("scream"):      # the scream keeps its distance to the talking: talking at "talk" dB, scream at "loud" dB against a normal line; one gain each, no levelling
        def lev(Q): z = np.concatenate([K.lk(x[max(0, K._n(a)):K._n(b)], .05) for a, b in Q]); return 10 * np.log10(np.mean(10 ** (z[z > z.max() - 12] / 10)))
        t = np.arange(len(x)) / K.SR; g0 = -18. + l.get("talk", 0) - lev(spans(l, True)); g1 = -18. + l.get("loud", 6.5) - lev(spans(l)); m = np.max([np.clip(np.minimum(t - a + .03, b + .1 - t) / .03, 0, 1) for a, b in spans(l)], 0)
        return K.limit(K.fades(x * K.db(gain + g0 + (g1 - g0) * m)[:, None], .004, .02), -3.5, .05)
    q = K.lk(x, .4); x = x * K.db(-18. - 10 * np.log10(np.mean(10 ** (q[q > q.max() - 12] / 10)))); return K.limit(K.fades(x, .004, .02) * K.db(gain), -6.2, .05)

def treat(x, l, E):
    """per line: silence under a bleep tone ("bleep": [[from, to], ...] or the times of sfx "bleep_1khz"), echo ("echo": true)"""
    import sound_kit as K, numpy as np; n = K._n; f = n(.004)
    for a, b in l.get("bleep_t", []):
        i, j = max(0, n(a - l["t"])), min(len(x), n(b - l["t"]))
        if j > i + 2 * f: x[i:j] *= np.concatenate([np.linspace(1, 0, f), np.zeros(j - i - 2 * f), np.linspace(0, 1, f)])[:, None]
    if l.get("echo"):
        d = n(.21); y = np.zeros((len(x) + 5 * d, 2)); [y.__setitem__(slice(k * d, k * d + len(x)), y[k * d:k * d + len(x)] + x * .5 ** k) for k in range(5)]; x = K.limit(y, -6.2, .05)
    return x
def mix(E):
    import sound_kit as K, numpy as np; O = E.build + "/audio"; os.makedirs(O, exist_ok=True); D = E.d; n_ = K._n
    for l in D["vo_lines"]: l["bleep_t"] = [(E.t(q["at"]), E.t(q["at"]) + q.get("opts", {}).get("length", .45)) for q in D["sfx"] if q["sound"] == "bleep_1khz" and l["start"] - .05 <= E.t(q["at"]) <= l["end"]]
    code = [sha(open(p, encoding="utf-8").read()) for p in (__file__, H + "/lib/sound_kit.py", H + "/lib/fx3.py", *__import__("glob").glob(H + "/lib/fx4.py"), ROOT + "/templates/sfx.json")]; own = {f: os.path.getmtime(f"{E.project}/sounds/{f}") for f in M.own_sounds(E.project)}
    key = sha(code, own, D["fps"], [(c["id"], c["frames"], c.get("beats")) for c in E.shots], [(l["key"], l["at"], l["words"], l.get("gain", 0), l.get("echo"), *([l["file_gain"]] if "file_gain" in l else []), *([l["scream"], l.get("talk"), l.get("loud"), l.get("duck")] if l.get("scream") else [])) for l in D["vo_lines"]], D["sfx"], D["music"], D["music_mute_windows"])
    if os.path.exists(O + "/report.json") and J(O + "/report.json")["key"] == key and os.path.exists(O + "/mix.wav"): print("sound: nothing changed, kept"); return O
    os.path.exists(O + "/report.json") and os.remove(O + "/report.json")      # an interrupted mix must never look finished
    t0 = time.time(); Q = []; K.prep_voice = lambda v, ref=-18., trim=True: treat(prep(v["src"], v.get("gain", 0), E.lines[v["id"]]), E.lines[v["id"]], E); V = [dict(id=l["id"], t=round(l["t"], 4), src=l["wav"], gain=l.get("gain", 0)) for l in D["vo_lines"]]; X = {}
    def under(t0, n, below):      # ceiling below each spoken word, free between the words
        c = np.zeros(n); t = t0 + np.arange(n) / K.SR
        for l in D["vo_lines"]:
            if l["end"] < t0 or l["t"] > t0 + n / K.SR: continue
            x = X.setdefault(l["id"], prep(l["wav"], 0, l))
            for w, a, b in l["words"]:
                y = x[max(0, n_(a - l["t"])):n_(b - l["t"])]
                if len(y) > 480: m = (t >= a - .01) & (t < b + .005); c[m] = np.minimum(c[m], 10 * np.log10(np.mean(y ** 2) + 1e-9) - below)
        return c
    def smooth(g, win): h = np.hanning(n_(win)); return np.convolve(np.pad(g, len(h) // 2, mode="edge"), h / h.sum(), "same")[len(h) // 2:len(h) // 2 + len(g)]
    for s in D["sfx"]:
        a = E.t(s["at"]); o = dict(s.get("opts", {})); q = dict(t=round(a, 4), name=s["sound"], gain=s.get("gain", 0), bus=s.get("bus", "sfx"))
        if "until" in s: q["cut"] = E.t(s["until"])
        if s.get("fill"): o["length"] = round(q["cut"] - a + .05, 3)
        if "gap_after" in s:      # quiet under the words, full in the gap after this word (the tea slurp)
            e = E.t(s["gap_after"] + ".end"); z = q["cut"]; o["length"] = round(max(.6, e - a + .10), 3); x = sound(s["sound"], o, E.project); n = len(x); h = n_(.06); r = 10 * np.log10(np.convolve(np.mean(x ** 2, 1), np.ones(h) / h, "same") + 1e-9); t = a + np.arange(n) / K.SR
            g = smooth(np.where(t < e, np.minimum(0, under(a, n, 14.) - r), np.clip(-13. - r, -20, 10)), .02); q.update(sound=K.fades(x * K.db(g)[:, None], .003, .01), cut=max(z, e + .06), gain=0)
        else: q["sound"] = sound(s["sound"], o, E.project)
        Q.append(q)
    mute = [(E.t(w["before"]) - w.get("seconds", .2), E.t(w["before"])) for w in D["music_mute_windows"]]
    for s in D["music"]:
        a, b = E.t(s["from"]), E.t(s["until"]); o = dict(s.get("opts", {}))
        if s.get("climb_under_voice"):      # grows under a line without ever covering a word (the violin)
            x = K.music(s["style"], round(b - a, 3), loud=-18.)[:n_(b - a)]; e = K.lk(x, .5); u = np.arange(len(x)) / len(x); lev = np.interp(np.arange(len(x)), np.arange(len(e)) * 480, np.maximum(e, -40.)); want = np.minimum(-37 + 11 * u ** 1.2, smooth(under(a, len(x), 12.), .12)); x = x * K.db(np.clip(want - lev, -40, 14))[:, None]; bus = "free"
        else: x = K.music(s["style"], round(b - a + .1, 4), **o); bus = "music"
        x = x.copy(); f = n_(.004)
        for m0, m1 in mute:      # hard silence
            i, j = max(0, n_(m0 - a)), n_(m1 - a)
            if j <= 0 or i >= len(x): continue
            x[i:j] = 0; i >= f and x[i - f:i].__imul__(np.linspace(1, 0, f)[:, None])
        Q.append(dict(t=round(a, 4), sound=x, name=s["style"], gain=s.get("gain", 0), bus=bus, cut=b, fade_in=s.get("fade_in", 0)))
    r = K.mix(Q, V, E.length, O + "/mix.wav", lufs=D.get("loudness", {}).get("lufs", -14.), peak=D.get("loudness", {}).get("true_peak", -1.), stems=True, more=[(l["t"] + a, l["t"] + b, l["duck"]) for l in D["vo_lines"] if l.get("scream") and l.get("duck") for a, b in spans(l, True)]); S = r["stems"]; K.save(O + "/voices.wav", S["voice"]); K.save(O + "/music_sfx.wav", K.limit((sum(S.values()) - S["voice"]) * K.db(r["gain"]), -1.3)); mu = S["music"] + sum((np.pad(q["sound"][:max(0, n_(E.length) - n_(q["t"]))], ((n_(q["t"]), 0), (0, 0)))[:n_(E.length)] if len(q["sound"]) + n_(q["t"]) >= n_(E.length) else np.pad(q["sound"], ((n_(q["t"]), n_(E.length) - n_(q["t"]) - len(q["sound"])), (0, 0))) for q in Q if q["name"] == "violin"), np.zeros((n_(E.length), 2)))
    W = [dict(before=w["before"], why=w.get("why", ""), t=round(b, 3), music_peak=float(np.abs(mu[n_(a):n_(b) - 1]).max())) for w, (a, b) in zip(D["music_mute_windows"], mute)]
    dump(O + "/timing.json", dict(fps=E.fps, frames=E.frames, shots=[{k: c[k] for k in ("id", "first", "frames", "start", "beats", "speaker", "expressions", "camera", "props") if k in c} for c in E.shots], lines=[{k: l[k] for k in ("id", "character", "text", "start", "end", "words", "on_camera") if k in l} for l in D["vo_lines"]]))
    dump(O + "/report.json", dict(key=key, lufs=r["lufs"], true_peak=r["peak"], missing=r["missing"], warnings=r["warnings"], samples=len(r["audio"]), length=E.length, mute_windows=W, clicks=int(np.size(K.clicks(S["voice"]))), seconds=round(time.time() - t0, 1))); print(f"sound: {E.length:.2f} s, {r['lufs']:.1f} LUFS, true peak {r['peak']:.1f} dBTP, made in {time.time() - t0:.0f} s -> {O}/mix.wav"); return O
def ensure(E):
    for i in E.missing:
        l = E.lines[i]
        src = E.source(l)
        if src: store(l, src, l.get("import_from") or os.path.relpath(src, E.project).replace("\\", "/"), E); continue
        if "--make-voices" not in sys.argv:
            rest = [k for k in E.missing if not E.source(E.lines[k])]; f = l.get("import_from"); p = E.find(f); why = ""
            if f: why = f" The file of line {i}, {f}, was not found" + (" (a path of another computer: set path_map in machine.local.json)." if machine.foreign(p) else f" (looked for {p})." if machine.FULL.match(machine.mapped(f)) else f" (looked in {E.folder}, {E.project}, {E.media}).")
            sys.exit(f"STOP: these lines have no voice yet: {' '.join(rest)}.{why} Make voices with studio/voice (skill voice-lines) or with: build_audio.py {E.ref} --make-voices   or give a finished file: build_audio.py {E.ref} --use {i} FILE.wav")
        print(f"line {i}: no voice yet, making 4 takes"); T = takes(E, l, 4); store(l, T[0], T[0], E); print(f"  take 1 is in; hear the others in {E.build}/takes and choose with --use {i} FILE")
    return M.Episode(E.ref) if E.missing else E

def known(E, a, k, n):
    if len(a) <= k + n or a[k + 1] not in E.lines: sys.exit(f"STOP: {a[k]} needs a line id{' and a file' if n > 1 else ''}. Lines: {' '.join(E.lines)}")
    if n > 1 and not os.path.exists(a[k + 2]): sys.exit(f"STOP: there is no file {a[k + 2]}")
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--sfx-bank"]:
        import sound_kit as K; B = machine.get("build_root") + "/sfx"; os.makedirs(B, exist_ok=True)
        for n in J(ROOT + "/templates/sfx.json"):
            if n != "_": x = sound(n, {}); K.save(f"{B}/{n}.wav", x); print(f"  {n:18} {len(x) / K.SR:.2f} s, loudest .1 s {K.lk(x, .1).max():.1f} LUFS")
        sys.exit()
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    E = M.Episode(a[0])
    if "--lines" in a: [print(f"{l['id']:8} {l['character']:8} {'cached ' if l['words'] else 'TAKE   ' if E.source(l) else 'MISSING'} " + (f"{l['start']:6.2f}-{l['end']:.2f} s  " if l["words"] else "") + l["text"]) for l in E.d["vo_lines"]]
    elif "--reroll" in a: k = a.index("--reroll"); known(E, a, k, 1); l = E.lines[a[k + 1]]; print("\n".join(takes(E, l, int(a[k + 2]) if len(a) > k + 2 else 4)))
    elif "--use" in a:
        k = a.index("--use"); known(E, a, k, 2); d = J(E.path); l = next(x for x in d["vo_lines"] if x["id"] == a[k + 1]); l["take"] = os.path.basename(a[k + 2]) + "_" + sha(open(a[k + 2], "rb").read().hex())[:8]; f = os.path.abspath(a[k + 2]).replace("\\", "/"); l["import_from"] = f[len(E.project) + 1:] if f.startswith(E.project + "/") else f; old = open(E.path, encoding="utf-8", newline="").read(); dump(E.path, d)
        try: mix(ensure(M.Episode(a[0])))
        except SystemExit:
            if l["id"] in M.Episode(a[0]).missing: open(E.path, "w", encoding="utf-8", newline="").write(old); print(f"line {l['id']} was not taken over, the settings file is as before")
            raise
    else: mix(ensure(E))
