"""build_audio.py EP            the whole sound is mixed (missing voices stop it; with --make-voices they are made first) -> build/EP/audio/{mix,voices,music_sfx}.wav + timing.json
   build_audio.py EP --lines    only shows every line: cached or missing, length, start
   build_audio.py EP --reroll LINE [n]   n new takes (default 4) of ONE line -> build/EP/takes/LINE_t*.wav; listen, then:
   build_audio.py EP --use LINE FILE     this take becomes the line (cached; everything else stays)
   build_audio.py --sfx-bank    writes every sound once, at one loudness -> assets/sfx/*.wav
Each line is its own file, named by character + spoken text + settings + take: only a changed line is made again. Voices: our approved ones, local and free (Qwen3-TTS), natural speed.
Five layers: room tone without a gap, contact sounds, voices, driving music, master at -14 LUFS. Numbers in lib/rules.py.
Music is at exactly zero in the first 2 s, from 0.2 s before the last twist to the end, and in every music_mute_windows entry."""
import os, sys, subprocess, time
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/lib")
import manifest as M, rules as R
from manifest import ROOT, J, dump, sha
VS = "D:/AI slop for claude/VoiceStudio"; BASH = "C:/Program Files/Git/bin/bash.exe"; WORDS_PY = "C:/Users/justi/AppData/Local/Programs/Python/Python313/python.exe"

PRE = {"哎呀": "Aiya"}      # Mandarin spoken before a word: gets its own sound in the timing, never a caption
def words_of(wav, text, say=None):
    """word times of a new take: Whisper on the processor, forced onto the script's words, then the edges moved to the real pauses. T = shown, W = spoken"""
    import re, json, numpy as np, sound_kit as K; x = K.load(wav).mean(1); T = M.tokens(text); W = M.tokens(say or text); W = W if len(W) == len(T) else T; job_words, own, stops = [], [], set()
    for w in W:
        z = re.findall(r"[^\x00-\x7f—…’]+", w); w = re.sub(r"[^\x00-\x7f]", " ", w.replace("’", "'")).strip()
        for q in z: job_words.append(next((v for k, v in PRE.items() if k in q), "Aiya"))
        own.append(len(job_words)); job_words.append(w); stops |= {len(job_words) - 1} if W[len(own) - 1][-1] in ".?!,—…" else set(); stops |= set(range(own[-1] - len(z), own[-1]))
    job = f"{ROOT}/build/words_{os.getpid()}.json"; dump(job, dict(words=job_words)); p = subprocess.run([WORDS_PY, "-X", "utf8", H + "/lib/words.py", wav, job], capture_output=True, text=True, encoding="utf-8"); os.remove(job)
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
def trim(x):
    """silence at both ends of a take: at most .02 s before and .05 s after the voice stays"""
    import sound_kit as K, numpy as np; h = K._n(.005); m = np.abs(x).max(1) if x.ndim == 2 else np.abs(x); e = np.sqrt(np.mean(m[:len(m) // h * h].reshape(-1, h) ** 2, 1)); k = np.flatnonzero(e > .02 * e.max()); a, b = max(0, k[0] * h - K._n(.02)), min(len(x), (k[-1] + 1) * h + K._n(.05)); return K.fades(x[a:b], .003, .01)
def store(l, wav, src):
    import sound_kit as K; x = K.load(wav); tmp = l["wav"] + ".part.wav"; K.save(tmp, trim(x)); os.replace(tmp, l["wav"]); w, a, b, heard = words_of(l["wav"], l["text"], l.get("say")); dump(l["wav"][:-4] + ".json", dict(line=l["id"], text=l["text"], lead=round(a, 4), end=round(b, 4), words=w, heard=heard, source=src)); print(f"  {l['id']}: {b - a:.2f} s, heard: {heard}")
def takes(E, l, n):
    o = f"{E.build}/takes"; os.makedirs(o, exist_ok=True); job = f"{o}/{l['id']}.job.json"; dump(job, dict(who=l["character"], text=M.spoken(l.get("say", l["text"])), language=l.get("voice_settings", {}).get("language", "English" if l["character"] == "leo" else "Chinese"), seed=int(time.time()) % 100000, n=n, out=f"{o}/{l['id']}_t"))
    gpu = "C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/gpu.sh"      # waits its turn, so it never disturbs a render
    if subprocess.run([BASH, "-c", f"source '{VS}/scripts/env.sh'; GPU_TEST=1 bash '{gpu}' '{VS}/venv/Scripts/python.exe' -X utf8 '{H}/lib/tts_local.py' '{job}'"]).returncode: sys.exit("STOP: the voices were not made")
    return [f"{o}/{l['id']}_t{k + 1}.wav" for k in range(n)]
def sound(name, opts):
    """one effect: banned cartoon sounds are replaced, own file first, then made by the kit; loudest .1 s always at -18, so a gain means the same for every sound"""
    import sound_kit as K, foley
    if name in R.BANNED: print(f"  NOTE: cartoon sound {name} -> {R.BANNED[name]}"); name = R.BANNED[name]
    own = f"{ROOT}/assets/sfx_own/{name}.wav"
    if os.path.exists(own): return K.level(K.load(own), -18, .1)
    if name in foley.FX: return foley.fx(name, **opts)
    g = J(ROOT + "/templates/sfx.json").get(name) or sys.exit(f"STOP: no sound '{name}' in templates/sfx.json, assets/sfx_own or lib/foley.py"); kind, f = g.split("."); return K.effect(f, **opts) if kind == "kit" else __import__(kind).fx(f, **opts)      # fx3, fx4 ... = modules in lib/
def duck(E, n, low=None):
    """music under speech: -10 dB, down in .08 s before the word, back in .25 s; pauses shorter than .4 s stay down, so nothing pumps"""
    import sound_kit as K, numpy as np; t = np.arange(0, n, 480) / K.SR; g = np.zeros(len(t)); W = sorted((a, b) for l in E.d["vo_lines"] for _, a, b in l["words"]); S = []
    for a, b in W:
        if S and a - S[-1][1] < .4: S[-1][1] = max(b, S[-1][1])
        else: S.append([a, b])
    for a, b in S: g = np.maximum(g, np.clip(np.minimum((t - a + .08) / .08, (b + .25 - t) / .25), 0, 1))
    return K.db((R.DUCK_DB if low is None else low) * np.interp(np.arange(n), np.arange(len(t)) * 480, g))[:, None]
def music_layer(E, own):
    """the series' music from 2.0 s to the last twist without a break: lofi, as in the first episodes, or BED = dict(style="boss" | "piano" | "violin" | "drive"); own = [(sound, from, to, gain)] of this episode take its place while they play. Zero in every window"""
    import sound_kit as K, foley, numpy as np; n = K._n(E.length); f = K._n(.004); y = np.zeros((n, 2)); m = E.d.get("bed", {})
    if m is not False:
        k = m.get("style", "lofi"); x = foley.drive(E.length, m.get("bpm", 128), m.get("key", 33)) if k == "drive" else K.music(k, E.length, bpm=m.get("bpm", 90 if k == "lofi" else None), key=m.get("key", 0), **m.get("opts", {})); y = K.level(x, R.MUSIC_DB + m.get("gain", 0), .4); g = np.ones(n)
        for _, a, b, _ in own: i, j = K._n(a), min(n, K._n(b)); g[i:j] = 0
        w = np.hanning(K._n(.06)); y *= np.convolve(np.pad(g, len(w) // 2, mode="edge"), w / w.sum(), "same")[len(w) // 2:len(w) // 2 + n, None]
    for x, a, b, g in own: i = K._n(a); k = min(len(x), n - i, K._n(b) - i); k > 0 and y[i:i + k].__iadd__(K.fades(K.level(x, R.MUSIC_DB, .4)[:k] * K.db(g), .02, .03))
    y = y * duck(E, n)
    for a, b, _ in E.windows():
        i, j = max(0, K._n(a)), min(n, K._n(b)); y[i:j] = 0
        if i > f: y[i - f:i] *= np.linspace(1, 0, f)[:, None]
        if n - j > f: y[j:j + f] *= np.linspace(0, 1, f)[:, None]
    return y
def room_layer(E):
    """layer 1: one uninterrupted bed per place, .15 s crossfade where the place changes; silent only in shots marked intentional_silence"""
    import sound_kit as K, foley, numpy as np; n = K._n(E.length); y = np.zeros((n, 2)); runs = []; h = .075
    if not E.d.get("room_sound"): return y      # user, 2026-12-27: no customers chatting, music as in the past videos instead
    for c in E.shots:
        k = "none" if c.get("intentional_silence") else c.get("room", "booth4")
        if runs and runs[-1][0] == k: runs[-1][2] = c["start"] + c["length"]
        else: runs.append([k, c["start"], c["start"] + c["length"]])
    beds = {k: foley.room(k, E.length) for k in {r[0] for r in runs}}; t = np.arange(n) / K.SR
    for k, x in beds.items(): r = np.sqrt((x ** 2).mean()); beds[k] = x * (K.db(R.ROOM_DB) / r if r > 0 else 0)
    for q, (k, a, b) in enumerate(runs): up = np.clip((t - a + h) / (2 * h), 0, 1) if q else 1.; dn = np.clip((b + h - t) / (2 * h), 0, 1) if q < len(runs) - 1 else 1.; y += beds[k][:n] * np.broadcast_to(np.sin(np.pi / 2 * np.minimum(up, dn)), t.shape)[:, None]
    lift = np.zeros(n)      # where the music is off, the place itself comes up, so that a voice never stands in an empty room
    for a, z, _ in E.windows(): lift = np.maximum(lift, np.clip(np.minimum((t - a + .25) / .25, (z + .25 - t) / .25), 0, 1))
    return y * K.db(R.ROOM_LIFT * lift)[:, None] * duck(E, n, R.ROOM_DUCK)
def master(x, out):
    """layer 5: ffmpeg loudnorm, measured first, then applied: -14 LUFS, true peak -1.5, range 7. Same number of samples"""
    import json, re, subprocess, sound_kit as K, numpy as np; t = out + ".pre.wav"; K.save(t, x); base = f"loudnorm=I={R.LUFS}:TP={R.PEAK}:LRA={R.LRA}"; run = lambda f, *o: subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-y", "-i", t, "-af", f, *o], capture_output=True, text=True).stderr
    m = json.loads(re.search(r"\{[^{}]*\}", run(base + ":print_format=json", "-f", "null", "-"))[0]); p = out + ".part.wav"
    e = run(base + f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true:print_format=summary", "-ar", "48000", "-c:a", "pcm_s24le", p); kind = re.search(r"Normalization Type:\s+(\w+)", e)
    y = K.load(p); y = y[:len(x)] if len(y) >= len(x) else np.pad(y, ((0, len(x) - len(y)), (0, 0))); y = K.fades(y, .002, .004); K.save(out, y); [os.remove(q) for q in (t, p)]; I, P = K.measure(out); return y, I, P, kind[1] if kind else "?"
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
    code = [sha(open(p, encoding="utf-8").read()) for p in (__file__, H + "/lib/sound_kit.py", H + "/lib/fx3.py", H + "/lib/foley.py", H + "/lib/rules.py", *__import__("glob").glob(H + "/lib/fx4.py"), ROOT + "/templates/sfx.json")]; own = {f: os.path.getmtime(f"{ROOT}/assets/sfx_own/{f}") for f in os.listdir(ROOT + "/assets/sfx_own")}; own.update({p: os.path.getsize(p) for p in __import__("glob").glob(ROOT + "/assets/rooms/*.ogg")})
    key = sha(code, own, D["fps"], [(c["id"], c["frames"], c.get("beats"), c.get("room"), c.get("intentional_silence")) for c in E.shots], D.get("bed"), D.get("twist"), [(l["key"], l["at"], l.get("gain", 0), l.get("echo"), *([l["file_gain"]] if "file_gain" in l else []), *([l["scream"], l.get("talk"), l.get("loud"), l.get("duck")] if l.get("scream") else [])) for l in D["vo_lines"]], D["sfx"], D["music"], D.get("music_mute_windows"))
    if os.path.exists(O + "/report.json") and J(O + "/report.json")["key"] == key and os.path.exists(O + "/mix.wav"): print("sound: nothing changed, kept"); return O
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
    own = []; starts = {round(c["start"], 3) for c in E.shots[1:]}; led = []
    for s in D["sfx"]:
        if s["sound"] in R.TALKERS: continue
        a = E.t(s["at"]);
        if s.get("bus") == "music": b = E.t(s["until"]) if "until" in s else a + len(sound(s["sound"], {})) / K.SR; own.append((sound(s["sound"], s.get("opts", {})), a, b, s.get("gain", -8) + 8)); continue
        if s["sound"] in R.LEADS and round(a, 3) in starts and not s.get("sync"): a -= R.JCUT; led.append(s["sound"])      # J-cut: heard .22 s before its picture
        o = dict(s.get("opts", {})); q = dict(t=round(a, 4), name=s["sound"], gain=s.get("gain", 0), bus=s.get("bus", "sfx"))
        if "until" in s: q["cut"] = E.t(s["until"])
        if s.get("fill"): o["length"] = round(q["cut"] - a + .05, 3)
        if "gap_after" in s:      # quiet under the words, full in the gap after this word (the tea slurp)
            e = E.t(s["gap_after"] + ".end"); z = q["cut"]; o["length"] = round(max(.6, e - a + .10), 3); x = sound(s["sound"], o); n = len(x); h = n_(.06); r = 10 * np.log10(np.convolve(np.mean(x ** 2, 1), np.ones(h) / h, "same") + 1e-9); t = a + np.arange(n) / K.SR
            g = smooth(np.where(t < e, np.minimum(0, under(a, n, 14.) - r), np.clip(-13. - r, -20, 10)), .02); q.update(sound=K.fades(x * K.db(g)[:, None], .003, .01), cut=max(z, e + .06), gain=0)
        else: q["sound"] = sound(s["sound"], o)
        Q.append(q)
    for s in D.get("music", []): a, b = E.t(s["from"]), E.t(s["until"]); own.append((K.music(s["style"], round(b - a + .1, 4), **s.get("opts", {})), a, b, s.get("gain", 0) + 4))
    n = n_(E.length); mu = music_layer(E, own); rm = room_layer(E)
    r = K.mix(Q, V, E.length, O + "/mix.wav", lufs=-16., peak=-3., stems=True, more=[(l["t"] + a, l["t"] + b, l["duck"]) for l in D["vo_lines"] if l.get("scream") and l.get("duck") for a, b in spans(l, True)]); S = r["stems"]; g = K.db(r["gain"])
    z = (sum(S.values()) + mu) * g + rm; t = O + "/level.wav"      # already at the target before loudnorm, so that loudnorm only trims and never pumps
    for _ in range(2): K.save(t, z); z = K.limit(z * K.db(R.LUFS - K.measure(t)[0]), R.PEAK - .3)
    os.remove(t); y, I, P, kind = master(z, O + "/mix.wav")
    K.save(O + "/voices.wav", S["voice"]); K.save(O + "/music.wav", mu); K.save(O + "/room.wav", rm); K.save(O + "/music_sfx.wav", K.limit((sum(S.values()) - S["voice"] + mu) * g, -1.5))
    W = [dict(why=w, t=round(a, 3), to=round(b, 3), music_peak=float(np.abs(mu[max(0, n_(a)):n_(b)]).max(initial=0))) for a, b, w in E.windows()]
    dump(O + "/timing.json", dict(fps=E.fps, frames=E.frames, shots=[{k: c[k] for k in ("id", "first", "frames", "start", "beats") if k in c} for c in E.shots], lines=[{k: l[k] for k in ("id", "character", "text", "start", "end", "words")} for l in D["vo_lines"]]))
    dump(O + "/report.json", dict(key=key, lift=r["gain"], lufs=I, true_peak=P, loudnorm=kind, led=led, missing=r["missing"], warnings=r["warnings"], samples=len(y), length=E.length, mute_windows=W, clicks=int(np.size(K.clicks(S["voice"]))), seconds=round(time.time() - t0, 1))); print(f"sound: {E.length:.2f} s, {I:.1f} LUFS, true peak {P:.1f} dBTP, loudnorm {kind}, {len(led)} sounds lead their picture, made in {time.time() - t0:.0f} s -> {O}/mix.wav"); return O
def ensure(E):
    for i in E.missing:
        l = E.lines[i]
        if l.get("import_from") and os.path.exists(l["import_from"]): store(l, l["import_from"], l["import_from"]); continue
        if "--make-voices" not in sys.argv: sys.exit(f"STOP: these lines have no voice yet: {' '.join(E.missing)}. Make them with: build_audio.py {E.name} --make-voices")
        if not os.path.exists(f"{VS}/voices/{l['character']}/voice.wav"): sys.exit(f"STOP: no approved voice for '{l['character']}' ({VS}/voices)")
        print(f"line {i}: no voice yet, making 4 takes"); T = takes(E, l, 4); store(l, T[0], T[0]); print(f"  take 1 is in; hear the others in {E.build}/takes and choose with --use {i} FILE")
    return M.Episode(E.name) if E.missing else E

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--sfx-bank"]:
        import sound_kit as K
        for n in J(ROOT + "/templates/sfx.json"):
            if n != "_": x = sound(n, {}); K.save(f"{ROOT}/assets/sfx/{n}.wav", x); print(f"  {n:18} {len(x) / K.SR:.2f} s, loudest .1 s {K.lk(x, .1).max():.1f} LUFS")
        sys.exit()
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    E = M.Episode(a[0])
    if "--lines" in a: [print(f"{l['id']:8} {l['character']:8} {'cached ' if l['words'] else 'MISSING'} " + (f"{l['start']:6.2f}-{l['end']:.2f} s  " if l["words"] else "") + l["text"]) for l in E.d["vo_lines"]]
    elif "--reroll" in a: k = a.index("--reroll"); l = E.lines[a[k + 1]]; print("\n".join(takes(E, l, int(a[k + 2]) if len(a) > k + 2 else 4)))
    elif "--use" in a:
        k = a.index("--use"); d = J(E.path); l = next(x for x in d["vo_lines"] if x["id"] == a[k + 1]); l["take"] = os.path.basename(a[k + 2]) + "_" + sha(open(a[k + 2], "rb").read().hex())[:8]; l["import_from"] = a[k + 2].replace("\\", "/"); dump(E.path, d); mix(ensure(M.Episode(a[0])))
    else: mix(ensure(E))
