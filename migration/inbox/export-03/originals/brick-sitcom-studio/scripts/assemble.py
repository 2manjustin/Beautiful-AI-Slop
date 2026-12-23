"""assemble.py — turn rendered shots + voices into the finished episode MP4.

Usage: python assemble.py EPISODE.json OUTDIR
Reads OUTDIR/timing.json and OUTDIR/shots/sNN/*.png, writes OUTDIR/<id>.mp4 (16:9, 24 fps, AAC).
Everything is generated locally: pentatonic music bed (day) / soft pad (night), SFX, ambience,
ducking under dialogue, ASS overlays (title card, hook captions, subtitles, quest HUD, end card).
"""
import json, math, os, subprocess, sys
import numpy as np
import soundfile as sf

SR = 48000
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def env(n, a=0.005, r=None):
    e = np.ones(n)
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if r:
        nr = min(n, int(r * SR)); e[-nr:] *= np.linspace(1, 0, nr)
    return e


def pluck(f, dur, bright=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum((bright ** k) * np.sin(2 * np.pi * f * (k + 1) * t) / (k + 1) for k in range(5))
    return x * np.exp(-t * 4.5) * env(n, 0.003, 0.03)


def pad(fs, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.2 * t)) for f in fs) / len(fs)
    return x * env(n, 1.2, 1.2)


def music(mood, dur, seed):
    rng = np.random.default_rng(seed)
    out = np.zeros(int((dur + 1) * SR))
    if mood == "day":   # bouncy pentatonic pluck + bass, 112 bpm
        beat = 60 / 112; scale = [0, 2, 4, 7, 9]
        root = 62  # D
        t = 0.0; prev = 2; step = 0
        while t < dur:
            if rng.random() < 0.82:
                prev = int(np.clip(prev + rng.choice([-2, -1, 1, 1, 2]), 0, 9))
                deg = scale[prev % 5] + 12 * (prev // 5)
                s = pluck(hz(root + deg), beat * 1.2, 0.55) * 0.22
                i = int(t * SR); out[i:i + len(s)] += s[:len(out) - i]
            if step % 4 == 0:
                bass = [0, 0, -3, -5][(step // 8) % 4]
                s = pluck(hz(root - 24 + bass), beat * 2, 0.3) * 0.3
                i = int(t * SR); out[i:i + len(s)] += s[:len(out) - i]
            if step % 2 == 1:  # soft woodblock tick
                n = int(0.04 * SR); tick = np.sin(2 * np.pi * 1800 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 120) * 0.05
                i = int(t * SR); out[i:i + n] += tick[:len(out) - i]
            t += beat / 2; step += 1
    elif mood in ("night", "doorway"):  # slow pad + sparse high notes
        chords = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]]
        t = 0.0; ci = 0
        while t < dur:
            s = pad([hz(m) for m in chords[ci % 4]], 4.2) * 0.16
            i = int(t * SR); out[i:i + len(s)] += s[:len(out) - i]
            if rng.random() < 0.7:
                s2 = pluck(hz(chords[ci % 4][-1] + 12), 2.5, 0.2) * 0.08
                j = int((t + 1.5) * SR)
                if j < len(out):
                    out[j:j + len(s2)] += s2[:len(out) - j]
            t += 3.6; ci += 1
    elif mood == "triumph":
        beat = 60 / 120
        for k, m in enumerate([62, 66, 69, 74, 69, 74, 78, 81]):
            s = pluck(hz(m), 0.6, 0.6) * 0.25
            i = int(k * beat / 2 * SR); out[i:i + len(s)] += s[:len(out) - i]
        rest = music("day", dur, seed + 1); out[:len(rest)] += rest * 0.9
    return out[:int(dur * SR)]


def sfx(name):
    t = lambda d: np.arange(int(d * SR)) / SR
    if name == "ding":
        x = t(1.2); return (np.sin(2 * np.pi * 1568 * x) + 0.5 * np.sin(2 * np.pi * 3136 * x)) * np.exp(-x * 3) * 0.3
    if name == "chime":
        out = np.zeros(int(1.4 * SR))
        for k, f in enumerate((1046, 1318, 1568, 2093)):
            s = np.sin(2 * np.pi * f * t(1.0)) * np.exp(-t(1.0) * 4) * 0.18; i = int(k * 0.09 * SR); out[i:i + len(s)] += s
        return out
    if name == "whoosh":
        x = t(0.5); n = np.random.default_rng(1).standard_normal(len(x))
        n = np.convolve(n, np.ones(30) / 30, "same"); return n * np.sin(np.pi * x / 0.5) ** 2 * 0.5
    if name == "pop":
        x = t(0.12); return np.sin(2 * np.pi * (600 - 3000 * x) * x) * np.exp(-x * 40) * 0.5
    if name == "beep":
        out = np.zeros(int(0.5 * SR))
        for k, f in enumerate((1200, 1600, 1400)):
            s = np.sin(2 * np.pi * f * t(0.09)) * 0.15; i = int(k * 0.13 * SR); out[i:i + len(s)] += s
        return out
    if name == "thud":
        x = t(0.4); return np.sin(2 * np.pi * (90 - 60 * x) * x) * np.exp(-x * 12) * 0.7
    if name == "sting":  # dramatic low hit
        x = t(2.0); return (np.sin(2 * np.pi * 55 * x) + 0.6 * np.sin(2 * np.pi * 82.4 * x) + 0.4 * np.sin(2 * np.pi * 110 * x)) * np.exp(-x * 1.6) * 0.35
    if name == "sizzle":
        x = t(1.5); n = np.random.default_rng(2).standard_normal(len(x)) * 0.06
        return n * env(len(x), 0.2, 0.5)
    if name == "clink":
        x = t(0.3); return np.sin(2 * np.pi * 2650 * x) * np.exp(-x * 25) * 0.2
    if name == "door":
        x = t(0.8); creak = np.sin(2 * np.pi * (300 + 80 * np.sin(x * 20)) * x) * np.exp(-x * 4) * 0.08
        th = sfx("thud"); out = creak.copy(); k = min(len(th), len(x) - int(SR * 0.45))
        out[int(SR * 0.45):int(SR * 0.45) + k] += th[:k] * 0.6
        return out
    if name == "snore":
        x = t(1.6); n = np.random.default_rng(3).standard_normal(len(x)); n = np.convolve(n, np.ones(80) / 80, "same")
        return n * (np.sin(np.pi * x / 1.6) ** 2) * 0.6
    return np.zeros(10)


def ambience(mood, dur):
    n = int(dur * SR); rng = np.random.default_rng(5)
    w = rng.standard_normal(n)
    if mood == "day":
        b = np.convolve(w, np.ones(60) / 60, "same") * 0.05
        for _ in range(int(dur / 2.5)):  # dish clinks
            i = rng.integers(0, max(1, n - SR)); c = sfx("clink") * rng.uniform(0.2, 0.5); b[i:i + len(c)] += c[:n - i]
        return b
    return np.convolve(w, np.ones(400) / 400, "same") * 0.03 + 0.004 * np.sin(2 * np.pi * 60 * np.arange(n) / SR)


def ass_time(s):
    s = max(0, s); h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"


def esc(t):
    return t.replace("\n", "\\N").replace("{", "(").replace("}", ")")


def build_ass(ep, timing, starts, path):
    W, H = 960, 540
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter,25,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,2.6,1.2,2,40,40,26,1
Style: Hook,Inter,46,&H0030D8FF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,1,0,1,4,2,8,30,30,34,1
Style: Title,Inter,54,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,2,0,1,4,3,5,30,30,30,1
Style: Kicker,Inter,24,&H0030D8FF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,6,0,1,3,1,5,30,30,30,1
Style: Hud,Inter,17,&H00FFFFFF,&H00FFFFFF,&H00FFE14F,&H00000000,-1,0,0,0,100,100,1,0,1,0,0,7,0,0,0,1
Style: Box,Inter,10,&H70402010,&H00FFFFFF,&H00FFE14F,&H00000000,0,0,0,0,100,100,0,0,1,2,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    def add(layer, a, b, style, text):
        ev.append(f"Dialogue: {layer},{ass_time(a)},{ass_time(b)},{style},,0,0,0,,{text}")
    # title card
    if ep.get("title"):
        add(5, 0.0, 2.4, "Kicker", "{\\fad(200,300)\\pos(480,232)}" + esc(ep.get("kicker", f"EPISODE {ep.get('number', '')}")))
        add(5, 0.0, 2.4, "Title", "{\\fad(200,300)\\pos(480,282)\\t(0,2400,\\fscx106\\fscy106)}" + esc(ep["title"].upper()))
    for si, (sh, tsh) in enumerate(zip(ep["shots"], timing["shots"])):
        s0 = starts[si]; s1 = s0 + tsh["dur"]
        if sh.get("caption"):
            place = "\\an7\\pos(34,30)" if sh.get("hud") else ""   # keep clear of the top-right quest HUD
            add(4, s0, min(s1, s0 + sh.get("caption_dur", 2.2)), "Hook", "{\\fad(120,200)" + place + "}" + esc(sh["caption"]))
        for ln in tsh["lines"]:
            if ep.get("subtitles", True):
                add(3, s0 + ln["start"], s0 + ln["end"] + 0.25, "Sub", esc(ln["text"]))
        hud = sh.get("hud")
        if hud:
            a = s0 + hud.get("at", 0.4); b = min(s1, a + hud.get("dur", 3.2))
            x, y, w, h = 590, 26, 340, 108
            fade = "\\fad(250,250)"
            add(6, a, b, "Box", "{" + fade + f"\\pos({x},{y})\\p1}}m 0 0 l {w} 0 l {w} {h} l 0 {h}")
            add(7, a, b, "Box", "{" + fade + f"\\pos({x + 8},{y + 8})\\1a&HFF&\\bord1\\p1}}m 0 0 l {w - 16} 0 l {w - 16} {h - 16} l 0 {h - 16}")
            add(8, a, b, "Hud", "{" + fade + f"\\pos({x + 22},{y + 16})\\c&H4FE1FF&}}" + esc(hud.get("label", "MAIN QUEST:")))
            add(8, a, b, "Hud", "{" + fade + f"\\pos({x + 22},{y + 38})\\fs20}}" + esc(hud["text"]))
            bx, by, bw, bh = x + 22, y + 72, w - 44 - 52, 14
            add(8, a, b, "Box", "{" + fade + f"\\pos({bx},{by})\\1c&H302010&\\1a&H40&\\bord1\\p1}}m 0 0 l {bw} 0 l {bw} {bh} l 0 {bh}")
            p0 = hud.get("from", hud["pct"]) / 100; p1 = hud["pct"] / 100
            cl0 = f"\\clip({bx},{by},{bx + int(bw * p0)},{by + bh})"; cl1 = f"\\clip({bx},{by},{bx + int(bw * p1)},{by + bh})"
            add(9, a, b, "Box", "{" + fade + f"\\pos({bx},{by})\\1c&HFFE14F&\\1a&H00&\\bord0{cl0}\\t(500,1700,{cl1})\\p1}}m 0 0 l {bw} 0 l {bw} {bh} l 0 {bh}")
            add(9, a, b, "Hud", "{" + fade + f"\\pos({bx + bw + 8},{by - 3})\\c&H4FE1FF&}}{hud['pct']}%")
    if ep.get("end_card"):
        end = starts[-1] + timing["shots"][-1]["dur"]
        add(6, end - 2.2, end, "Title", "{\\fad(300,0)\\pos(480,270)\\fs40}" + esc(ep["end_card"]))
    open(path, "w", encoding="utf-8").write(hdr + "\n".join(ev) + "\n")


def main():
    ep_path, out = sys.argv[1], sys.argv[2]
    ep = json.load(open(ep_path, encoding="utf-8")); timing = json.load(open(os.path.join(out, "timing.json")))
    fps = timing["fps"]
    shots = timing["shots"]
    starts = []; t = 0.0
    for s in shots:
        starts.append(t); t += s["dur"]
    total = t
    # ---- video: concat png sequences
    lst = os.path.join(out, "frames.txt")
    with open(lst, "w") as f:
        for si, s in enumerate(shots, 1):
            n = int(round(s["dur"] * fps))
            d = os.path.join(out, "shots", f"s{si:02d}")
            files = sorted(x for x in os.listdir(d) if x.endswith(".png"))[:n]
            if not files:
                raise SystemExit(f"shot {si} has no frames")
            while len(files) < n:
                files.append(files[-1])
            for x in files:
                f.write(f"file '{os.path.join(d, x)}'\nduration {1 / fps:.6f}\n")
        f.write(f"file '{os.path.join(d, files[-1])}'\n")
    # ---- audio
    N = int(total * SR) + SR
    dia = np.zeros(N); mus = np.zeros(N); amb = np.zeros(N); fx = np.zeros(N)
    def place(buf, x, at):
        i = int(at * SR)
        if i >= len(buf): return
        x = x[:len(buf) - i]; buf[i:i + len(x)] += x
    for si, s in enumerate(shots):
        for ln in s["lines"]:
            x, sr = sf.read(ln["wav"])
            if x.ndim > 1: x = x.mean(1)
            if sr != SR:
                x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
            place(dia, x * 0.9, starts[si] + ln["start"])
    # music segments by mood
    moods = [ep["shots"][i].get("music", ep["shots"][i].get("light", "day")) for i in range(len(shots))]
    i = 0
    while i < len(shots):
        j = i
        while j + 1 < len(shots) and moods[j + 1] == moods[i]:
            j += 1
        a = starts[i]; b = starts[j] + shots[j]["dur"]
        m = music(moods[i], b - a, seed=sum(map(ord, ep.get("id", "ep"))) + i) if moods[i] != "none" else np.zeros(int((b - a) * SR))
        fl = min(len(m), int(0.25 * SR)); m[:fl] *= np.linspace(0, 1, fl); m[-fl:] *= np.linspace(1, 0, fl)
        place(mus, m, a)
        am = ambience("day" if moods[i] in ("day", "triumph") else "night", b - a); place(amb, am, a)
        i = j + 1
    for si, sh in enumerate(ep["shots"]):
        for e in sh.get("sfx", []):
            place(fx, sfx(e["s"]) * e.get("gain", 1.0), starts[si] + e.get("at", 0.0))
        if sh.get("hud"):
            place(fx, sfx("whoosh") * 0.5, starts[si] + sh["hud"].get("at", 0.4))
            place(fx, sfx("chime"), starts[si] + sh["hud"].get("at", 0.4) + 0.6)
        if sh.get("fx") == "confetti":
            for k in range(6):
                place(fx, sfx("pop") * 0.5, starts[si] + 0.1 + k * 0.17)
    # ducking
    envd = np.convolve(np.abs(dia), np.ones(4800) / 4800, "same")
    duck = 1.0 - 0.55 * np.clip(envd / 0.02, 0, 1)
    mix = dia + mus * 0.55 * duck + amb * 0.6 + fx
    peak = np.max(np.abs(mix)) or 1
    mix = np.tanh(mix / peak * 1.2) * 0.89
    wav = os.path.join(out, "mix.wav"); sf.write(wav, mix[:int(total * SR)], SR)
    # ---- overlays + encode
    ass = os.path.join(out, "overlay.ass"); build_ass(ep, timing, starts, ass)
    mp4 = os.path.join(out, f"{ep.get('id', 'episode')}.mp4")
    # run from OUT and pass the .ass by bare name: Windows drive letters ("C:") break filter syntax
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.abspath(lst), "-i", os.path.abspath(wav),
           "-vf", f"fps=24,ass={os.path.basename(ass)}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", os.path.abspath(mp4)]
    subprocess.run(cmd, check=True, cwd=out)
    print("WROTE", mp4, f"{total:.1f}s")


if __name__ == "__main__":
    main()
