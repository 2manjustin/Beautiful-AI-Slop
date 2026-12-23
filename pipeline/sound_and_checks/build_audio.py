"""build_audio.py : makes the whole sound of an episode. EP is a number, for example 5.

build_audio.py EP                    mixes the sound -> audio/mix.wav, voices.wav, music_sfx.wav, timing.json, report.json
build_audio.py EP --lines            shows every spoken line: there or missing, start, end
build_audio.py EP --use LINE FILE    this recording becomes the voice of the line (its word times are measured on the processor)
build_audio.py EP --make-voices      makes missing voices first (graphics card, needs VoiceStudio)
build_audio.py EP --reroll LINE [n]  n new takes of one line (default 4) -> takes/. Listen, then choose one with --use
build_audio.py --sfx-bank            writes every effect once -> assets/sfx, to listen to

Music is exactly silent in every music_mute_windows entry, whatever the music cues say."""
import importlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

import common
from common import HERE, LIB, Stop, paths
from episode import Episode, spoken, tokens
import numpy as np

BEFORE = {"哎呀": "Aiya"}      # Mandarin spoken before a word: gets its own sound in the timing, never a caption


# ------------------------------------------------------------------ voices
def word_times(wav, text, say=None):
    """Whisper on the processor is held to the words of the script, then the edges are moved to the real pauses.
    -> [[word, from, to]], first sound, last sound, what the listener heard when it did not know the script"""
    K = common.sound_kit()
    x, shown = K.load(str(wav)).mean(1), tokens(text)
    said = tokens(say or text)
    said = said if len(said) == len(shown) else shown
    job, own, stops = [], [], set()
    for w in said:
        first = re.findall(r"[^\x00-\x7f\u2014\u2026\u2019]+", w)
        job += [next((v for k, v in BEFORE.items() if k in q), "Aiya") for q in first]
        own.append(len(job))
        job.append(re.sub(r"[^\x00-\x7f]", " ", w.replace("\u2019", "'")).strip())
        if w[-1] in ".?!,\u2014\u2026":
            stops.add(len(job) - 1)
        stops |= set(range(own[-1] - len(first), own[-1]))
    r = _listen(wav, job)
    t = [list(q) for q in r["times"]]
    loud = np.flatnonzero(np.abs(x) > .02 * np.abs(x).max())
    begin, finish = loud[0] / K.SR, loud[-1] / K.SR
    h = K._n(.01)
    e = np.sqrt(np.mean(x[:len(x) // h * h].reshape(-1, h) ** 2, 1))
    pauses = _pauses(e < .035 * np.percentile(e, 95))
    for i in range(len(t) - 1):
        b, stop = t[i][1], i in stops
        near = [g for g in pauses if g[0] < b + (.45 if stop else .06) and g[1] > b - (.2 if stop else .06)
                and g[0] > t[i][0] + .04 and g[1] < t[i + 1][1] + (.45 if stop else 0)]
        if near:
            g = max(near, key=lambda g: g[1] - g[0])
            t[i][1], t[i + 1][0] = g
            t[i + 1][1] = max(t[i + 1][1], g[1] + .05)
        elif stop:      # no real pause: the quietest moment just after the measured edge
            u, v = max(0, round((b - .05) * 100)), min(len(e), round((b + .3) * 100))
            c = np.convolve(e, np.ones(3) / 3, "same")[u:v]
            if len(c):
                q = (u + int(c.argmin())) * .01
                t[i][1] = t[i + 1][0] = q
                t[i + 1][1] = max(t[i + 1][1], q + .05)
    t[0][0], t[-1][1] = begin, finish
    words = [[c.strip(".,?!\u2014\u2026"), round(float(t[o][0]), 3), round(float(t[o][1]), 3)] for c, o in zip(shown, own)]
    return words, begin, finish, r["heard"]


def _pauses(low):
    """pauses of .06 s and more, in seconds"""
    out, k = [], 0
    while k < len(low):
        n = k
        while n < len(low) and low[n]:
            n += 1
        if n - k >= 6 and k and n < len(low):
            out.append((k * .01, n * .01))
        k = max(n, k + 1)
    return out


def _listen(wav, words):
    python = paths.settings().get("words_python") or sys.executable
    job = paths.temp("sound") / f"words_{os.getpid()}.json"
    common.save(job, dict(words=words))
    p = subprocess.run([python, "-X", "utf8", str(LIB / "words.py"), str(wav), str(job)], capture_output=True, text=True, encoding="utf-8")
    job.unlink()
    if p.returncode:
        if "No module named" in p.stderr:
            raise Stop("the free listener Whisper is not in this Python. Write the Python that has it into pipeline/paths.local.json as "
                       "\"words_python\"")
        raise Stop("word times failed: " + p.stderr[-600:])
    return json.loads(p.stdout.strip().splitlines()[-1])


def store(line, wav):
    """a recording becomes the voice of this line"""
    if not Path(wav).is_file():
        raise Stop(f"the recording {wav} does not exist")
    K, goal = common.sound_kit(), Path(line["wav"])
    part = goal.with_name(goal.stem + ".part.wav")
    K.save(str(part), K.load(str(wav)))
    words, a, b, heard = word_times(part, line["text"], line.get("say"))
    os.replace(part, goal)
    common.save(goal.with_suffix(".json"), dict(line=line["id"], text=line["text"], lead=round(a, 4), end=round(b, 4), words=words,
                                                heard=heard, sound=common.file_sha(goal), source=Path(wav).name))
    import check
    status, info = check.heard_line(line, dict(heard=heard))
    print(f"  {line['id']}: {b - a:.2f} s, spoken words against the script: {status}. {info}")


def studio():
    where = paths.settings().get("voice_studio")
    if not where or not Path(where).is_dir():
        raise Stop("new voices need VoiceStudio. Write its folder into pipeline/paths.local.json as \"voice_studio\"")
    return Path(where)


def takes(E, line, n):
    folder = E.folder / "takes"
    folder.mkdir(parents=True, exist_ok=True)
    home = studio()
    if not (home / "voices" / line["character"] / "voice.wav").exists():
        raise Stop(f"there is no approved voice for '{line['character']}' in {home / 'voices'}")
    job, out = folder / f"{line['id']}.job.json", (folder / f"{line['id']}_t").as_posix()
    language = line.get("voice_settings", {}).get("language", "English" if line["character"] == "leo" else "Chinese")
    common.save(job, dict(home=home.as_posix(), who=line["character"], text=spoken(line.get("say", line["text"])), language=language,
                          seed=int(time.time()) % 100000, n=n, out=out))
    python = home / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    turn = [sys.executable, "-X", "utf8", str(HERE.parent / "render" / "card.py"), "--test", "--minutes", "15", "--"]      # waits for the card
    if subprocess.run([*turn, str(python), "-X", "utf8", str(HERE / "tts_local.py"), str(job)]).returncode:
        raise Stop("the voices were not made")
    return [f"{out}{k + 1}.wav" for k in range(n)]


def ensure(E, make):
    """every line has its voice, or a clear stop"""
    for name in E.missing:
        line = E.lines[name]
        if line.get("import_from") and Path(line["import_from"]).exists():
            store(line, line["import_from"])
        elif not Path(line["wav"]).exists():
            if not make:
                raise Stop(f"these lines have no voice yet: {' '.join(E.missing)}. Use --use LINE FILE for a recording, or --make-voices")
            made = takes(E, line, 4)
            store(line, made[0])
            print(f"  take 1 is in. Listen to all four in {E.folder / 'takes'} and choose with --use {name} FILE")
    return Episode(E.name, E.path) if E.missing else E


# ------------------------------------------------------------------ effects
def own_sounds():
    return {p.stem: p for p in common.assets("sfx_own").glob("*.wav")}


def known_sounds():
    return set(own_sounds()) | set(common.template("sfx.json")) - {"_"}


def effect(name, opts):
    """own file first, then made by the kit; the loudest .1 s is always at -18, so a gain means the same for every sound"""
    K, own = common.sound_kit(), own_sounds().get(name)
    if own:
        return K.level(K.load(str(own)), -18, .1)
    if name not in known_sounds():
        raise Stop(f"there is no sound '{name}'. Put {name}.wav into {common.assets('sfx_own')}, or use a name from templates/sfx.json")
    kind, f = common.template("sfx.json")[name].split(".")
    return K.effect(f, **opts) if kind == "kit" else importlib.import_module(kind).fx(f, **opts)


# ------------------------------------------------------------------ how a voice is prepared
def spans(line, talk=False):
    """a line with "scream": [[first word, last word], ..]: seconds of the screamed stretches, or of the talking between them"""
    W = [(p - line["t"], q - line["t"]) for _, p, q in line["words"]]
    S = [(W[a][0], W[b][1]) for a, b in line["scream"]]
    if not talk:
        return S
    ends, starts = [W[0][0]] + [b for _, b in S], [a for a, _ in S] + [W[-1][1]]
    return [(a, b) for a, b in zip(ends, starts) if b - a > .1]


def level_voice(path, gain=0, line=None):
    K = common.sound_kit()
    x = K.load(str(path)).mean(1)
    x = np.repeat(x[:, None], 2, 1).copy()
    loud_part = lambda z: 10 * np.log10(np.mean(10 ** (z[z > z.max() - 12] / 10)))
    if line and "file_gain" in line:      # a locked take: one fixed gain in dB
        return K.limit(K.fades(x * K.db(line["file_gain"] + gain), .004, .02), -3.5, .05)
    if line and line.get("scream"):       # the scream keeps its distance to the talking: one gain each, no levelling
        level = lambda Q: loud_part(np.concatenate([K.lk(x[max(0, K._n(a)):K._n(b)], .05) for a, b in Q]))
        t, scream = np.arange(len(x)) / K.SR, spans(line)
        g1 = -18. + line.get("loud", 6.5) - level(scream)
        g0 = -18. + line.get("talk", 0) - level(spans(line, True)) if spans(line, True) else g1
        m = np.max([np.clip(np.minimum(t - a + .03, b + .1 - t) / .03, 0, 1) for a, b in scream], 0)
        return K.limit(K.fades(x * K.db(gain + g0 + (g1 - g0) * m)[:, None], .004, .02), -3.5, .05)
    x = x * K.db(-18. - loud_part(K.lk(x, .4)))
    return K.limit(K.fades(x, .004, .02) * K.db(gain), -6.2, .05)


def treat(x, line):
    """silence under a bleep, and the echo"""
    K = common.sound_kit()
    f = K._n(.004)
    for a, b in line.get("bleep_t", []):
        i, j = max(0, K._n(a - line["t"])), min(len(x), K._n(b - line["t"]))
        if j > i + 2 * f:
            x[i:j] *= np.concatenate([np.linspace(1, 0, f), np.zeros(j - i - 2 * f), np.linspace(0, 1, f)])[:, None]
    if line.get("echo"):
        d = K._n(.21)
        y = np.zeros((len(x) + 5 * d, 2))
        for k in range(5):
            y[k * d:k * d + len(x)] += x * .5 ** k
        x = K.limit(y, -6.2, .05)
    return x


# ------------------------------------------------------------------ the mix
def mix_key(E):
    """fingerprint of everything that decides the sound. The check uses it to find an old mix"""
    D = E.d
    code = [common.file_sha(p) for p in (Path(__file__), LIB / "sound_kit.py", *sorted(LIB.glob("fx*.py")), common.TEMPLATES / "sfx.json")]
    lines = [{k: l.get(k) for k in ("key", "at", "gain", "echo", "file_gain", "scream", "talk", "loud", "duck")} for l in E.lines.values()]
    voices = [common.file_sha(l["wav"]) if Path(l["wav"]).exists() else None for l in E.lines.values()]
    shots = [(c["id"], c["frames"], c.get("beats")) for c in E.shots]
    return common.sha(code, {k: common.file_sha(p) for k, p in own_sounds().items()}, E.fps, shots, lines, voices, D.get("sfx"),
                      D.get("music"), D.get("music_mute_windows"), D.get("loudness"))


def mix(E):
    K, D = common.sound_kit(), E.d
    n_ = K._n
    out = E.folder / "audio"
    out.mkdir(parents=True, exist_ok=True)
    key, report = mix_key(E), out / "report.json"
    if report.exists() and common.load(report)["key"] == key and (out / "mix.wav").exists():
        print("sound: nothing changed, kept")
        return
    began, lines = time.time(), list(E.lines.values())
    for l in lines:
        l["bleep_t"] = [(E.t(q["at"]), E.t(q["at"]) + q.get("opts", {}).get("length", .45)) for q in D.get("sfx", [])
                        if q["sound"] == "bleep_1khz" and l["start"] - .05 <= E.t(q["at"]) <= l["end"]]
    K.prep_voice = lambda v, ref=-18., trim=True: treat(level_voice(v["src"], v.get("gain", 0), E.lines[v["id"]]), E.lines[v["id"]])
    voices = [dict(id=l["id"], t=round(l["t"], 4), src=l["wav"], gain=l.get("gain", 0)) for l in lines]
    ready = {}

    def under(t0, n, below):
        """ceiling below each spoken word, free between the words"""
        c, t = np.zeros(n), t0 + np.arange(n) / K.SR
        for l in lines:
            if l["end"] < t0 or l["t"] > t0 + n / K.SR:
                continue
            if l["id"] not in ready:
                ready[l["id"]] = level_voice(l["wav"], 0, l)
            for _, a, b in l["words"]:
                y = ready[l["id"]][max(0, n_(a - l["t"])):n_(b - l["t"])]
                if len(y) > 480:
                    m = (t >= a - .01) & (t < b + .005)
                    c[m] = np.minimum(c[m], 10 * np.log10(np.mean(y ** 2) + 1e-9) - below)
        return c

    def smooth(g, win):
        h = np.hanning(n_(win))
        return np.convolve(np.pad(g, len(h) // 2, mode="edge"), h / h.sum(), "same")[len(h) // 2:len(h) // 2 + len(g)]

    cues = []
    for s in D.get("sfx", []):
        a, o = E.t(s["at"]), dict(s.get("opts", {}))
        q = dict(t=round(a, 4), name=s["sound"], gain=s.get("gain", 0), bus=s.get("bus", "sfx"))
        if "until" in s:
            q["cut"] = E.t(s["until"])
        if s.get("fill"):
            o["length"] = round(q["cut"] - a + .05, 3)
        if "gap_after" in s:      # quiet under the words, full in the gap after this word (the tea slurp)
            e = E.t(s["gap_after"] + ".end")
            o["length"] = round(max(.6, e - a + .10), 3)
            x = effect(s["sound"], o)
            h, t = n_(.06), a + np.arange(len(x)) / K.SR
            r = 10 * np.log10(np.convolve(np.mean(x ** 2, 1), np.ones(h) / h, "same") + 1e-9)
            g = smooth(np.where(t < e, np.minimum(0, under(a, len(x), 14.) - r), np.clip(-13. - r, -20, 10)), .02)
            q.update(sound=K.fades(x * K.db(g)[:, None], .003, .01), cut=max(q.get("cut", 0), e + .06), gain=0)
        else:
            q["sound"] = effect(s["sound"], o)
        cues.append(q)
    windows = D.get("music_mute_windows", [])
    mute = [(E.t(w["before"]) - w.get("seconds", .2), E.t(w["before"])) for w in windows]
    N = n_(E.length)
    direct = np.zeros((N, 2))      # music that does not go through the music bus, only for the silence test
    for s in D.get("music", []):
        a, b = E.t(s["from"]), E.t(s["until"])
        if s.get("climb_under_voice"):      # grows under a line without ever covering a word (the violin)
            x = K.music(s["style"], round(b - a, 3), loud=-18.)[:n_(b - a)]
            e, u, n = K.lk(x, .5), np.arange(len(x)) / len(x), len(x)
            level = np.interp(np.arange(n), np.arange(len(e)) * 480, np.maximum(e, -40.))
            want = np.minimum(-37 + 11 * u ** 1.2, smooth(under(a, n, 12.), .12))
            x, bus = x * K.db(np.clip(want - level, -40, 14))[:, None], "free"
        else:
            x, bus = K.music(s["style"], round(b - a + .1, 4), **s.get("opts", {})), "music"
        x, f = x.copy(), n_(.004)
        for m0, m1 in mute:      # exact silence
            i, j = max(0, n_(m0 - a)), n_(m1 - a)
            if j > 0 and i < len(x):
                x[i:j] = 0
                if i >= f:
                    x[i - f:i] *= np.linspace(1, 0, f)[:, None]
        if bus == "free":
            i = n_(a)
            part = x[:max(0, N - i)]
            direct[i:i + len(part)] += part
        cues.append(dict(t=round(a, 4), sound=x, name=s["style"], gain=s.get("gain", 0), bus=bus, cut=b, fade_in=s.get("fade_in", 0)))
    more = [(l["t"] + a, l["t"] + b, l["duck"]) for l in lines if l.get("scream") and l.get("duck") for a, b in spans(l, True)]
    loud = D.get("loudness", {})
    r = K.mix(cues, voices, E.length, str(out / "mix.part.wav"), lufs=loud.get("lufs", -14.), peak=loud.get("true_peak", -1.), stems=True, more=more)
    S = r["stems"]
    K.save(str(out / "voices.wav"), S["voice"])
    K.save(str(out / "music_sfx.wav"), K.limit((sum(S.values()) - S["voice"]) * K.db(r["gain"]), -1.3))
    music = S["music"] + direct
    silent = [dict(before=w["before"], why=w.get("why", ""), t=round(b, 3), music_peak=float(np.abs(music[n_(a):n_(b) - 1]).max(initial=0)))
              for w, (a, b) in zip(windows, mute)]
    os.replace(out / "mix.part.wav", out / "mix.wav")
    common.save(out / "timing.json", dict(fps=E.fps, frames=E.frames,
                shots=[{k: c[k] for k in ("id", "first", "frames", "start", "beats") if k in c} for c in E.shots],
                lines=[{k: l[k] for k in ("id", "character", "text", "start", "end", "words")} for l in lines]))
    common.save(report, dict(key=key, lufs=r["lufs"], true_peak=r["peak"], missing=r["missing"], warnings=r["warnings"], samples=len(r["audio"]),
                             length=E.length, mute_windows=silent, clicks=int(np.size(K.clicks(S["voice"])))))
    print(f"sound: {E.length:.2f} s, {r['lufs']:.1f} LUFS, true peak {r['peak']:.1f} dB, made in {time.time() - began:.0f} s -> {out / 'mix.wav'}")


def use(E, name, file):
    """the recording is copied to assets/takes_used, so the episode does not depend on a folder elsewhere"""
    if name not in E.lines:
        raise Stop(f"there is no line '{name}'")
    if not Path(file).is_file():
        raise Stop(f"the recording {file} does not exist")
    d, code = common.load(E.path), common.file_sha(file)[:8]
    copy = common.assets("takes_used") / f"{E.name}_{name}_{code}{Path(file).suffix}"
    if not copy.exists():
        shutil.copy2(file, copy)
    line = next(l for l in d["vo_lines"] if l["id"] == name)
    before = common.load(E.path)
    line.update(take=f"{Path(file).name}_{code}", import_from=copy.as_posix())
    common.save(E.path, d)
    try:
        new = Episode(E.name, E.path)
        if name in new.missing:
            store(new.lines[name], copy)
    except BaseException:
        common.save(E.path, before)      # the old voice stays when the new one cannot be used
        raise


def run(a):
    if a[:1] == ["--sfx-bank"]:
        K = common.sound_kit()
        for name in sorted(known_sounds()):
            x = effect(name, {})
            K.save(str(common.assets("sfx") / f"{name}.wav"), x)
            print(f"  {name:18} {len(x) / K.SR:.2f} s")
        return 0
    if not a or a[0].startswith("-"):
        raise Stop("write for example: build_audio.py 5")
    E = Episode(a[0])
    if "--lines" in a:
        for l in E.lines.values():
            print(f"{l['id']:10} {l['character']:9} " + (f"{l['start']:6.2f}-{l['end']:6.2f} s  " if l["words"] else "NO VOICE         ") + l["text"])
        return 0
    if "--reroll" in a:
        k = a.index("--reroll")
        if a[k + 1] not in E.lines:
            raise Stop(f"there is no line '{a[k + 1]}'")
        print(*takes(E, E.lines[a[k + 1]], int(a[k + 2]) if len(a) > k + 2 else 4), sep="\n")
        return 0
    if "--use" in a:
        k = a.index("--use")
        use(E, a[k + 1], a[k + 2])
        E = Episode(a[0])
        if E.missing:
            print("voice stored. Still without a voice: " + " ".join(E.missing))
            return 0
    mix(ensure(E, "--make-voices" in a))
    return 0


if __name__ == "__main__":
    common.main(run)
