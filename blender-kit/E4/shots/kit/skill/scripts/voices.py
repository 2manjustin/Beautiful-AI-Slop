"""voices.py — synthesize every dialogue line with Kokoro (local, offline) and write OUTDIR/timing.json.

Usage: python voices.py EPISODE.json OUTDIR [--models DIR]
Each shot's duration becomes max(shot.dur, end of its last line + 0.45 s).
A line may set "at" (seconds from shot start) or "gap" (seconds after the previous line, default 0.2).
Voices come from cast.py (Kokoro voice id, speed, sox pitch shift in cents, optional robot filter).
"""
import json, os, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import CAST

FPS = int(os.environ.get("BRICK_FPS", "24"))


def models_dir(argv):
    if "--models" in argv:
        return argv[argv.index("--models") + 1]
    return os.environ.get("BRICK_MODELS", os.path.expanduser("~/.cache/brick-sitcom/models"))


def dur_of(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(out.strip())


def main():
    ep_path, out = sys.argv[1], sys.argv[2]
    ep = json.load(open(ep_path, encoding="utf-8"))
    md = models_dir(sys.argv)
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(md, "kokoro-v1.0.onnx"), os.path.join(md, "voices-v1.0.bin"))
    vdir = os.path.join(out, "voice"); os.makedirs(vdir, exist_ok=True)
    timing = {"fps": FPS, "shots": []}
    for si, sh in enumerate(ep["shots"], 1):
        t = 0.0
        lines = []
        for li, ln in enumerate(sh.get("lines", []), 1):
            v = CAST[ln["who"]]["voice"]
            raw = os.path.join(vdir, f"s{si:02d}_l{li}_raw.wav")
            fin = os.path.join(vdir, f"s{si:02d}_l{li}.wav")
            samples, sr = k.create(ln["text"], voice=v["kokoro"], speed=v.get("speed", 1.0) * ln.get("speed", 1.0), lang="en-us")
            sf.write(raw, samples, sr)
            if shutil.which("sox"):
                fx = ["sox", raw, "-r", "48000", fin]
                if v.get("cents"):
                    fx += ["pitch", str(v["cents"])]
                if v.get("robot"):
                    fx += ["flanger", "0", "2", "0", "71", "0.5", "sine", "25", "lin", "overdrive", "4", "highpass", "300"]
                fx += ["highpass", "90", "reverb", "12", "50", "40", "norm", "-3"]
            else:  # ffmpeg-only fallback (e.g. Windows without sox): same pitch, robot colour, light room
                af = []
                if v.get("cents"):
                    r = 2 ** (float(v["cents"]) / 1200)
                    af += [f"asetrate={sr}*{r:.6f}", f"aresample={sr}", f"atempo={1 / r:.6f}"]
                if v.get("robot"):
                    af += ["flanger=delay=0:depth=2:regen=0:width=71:speed=0.5", "asoftclip=type=tanh:param=1.6", "highpass=f=300"]
                af += ["highpass=f=90", "aecho=0.8:0.6:28|53:0.18|0.10", "loudnorm=I=-16:TP=-3", "aresample=48000"]
                fx = ["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", ",".join(af), "-ac", "1", fin]
            subprocess.run(fx, check=True, stderr=subprocess.DEVNULL)
            d = dur_of(fin)
            if "at" in ln:
                start = float(ln["at"])
            else:
                start = (t + ln.get("gap", 0.2)) if lines else ln.get("gap", 0.3)
            lines.append({"who": ln["who"], "text": ln["text"], "start": round(start, 3), "end": round(start + d - 0.15, 3),
                          "wav": fin, "expr": ln.get("expr"), "after": ln.get("after")})
            t = start + d
        dur = max(float(sh.get("dur", 2.5)), t + 0.45)
        dur = round(round(dur * FPS) / FPS, 4)
        timing["shots"].append({"dur": dur, "lines": lines})
    total = sum(s["dur"] for s in timing["shots"])
    timing["total"] = round(total, 3)
    json.dump(timing, open(os.path.join(out, "timing.json"), "w"), indent=1)
    print(f"timing.json written: {len(timing['shots'])} shots, {total:.1f}s")


if __name__ == "__main__":
    main()
