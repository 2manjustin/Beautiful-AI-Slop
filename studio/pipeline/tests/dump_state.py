"""dump_state.py CODE EP OUT [mix] [frame PICTURE]: run by the comparison tests, once with the original code and once with the ported code, each in its own process.
CODE = folder with build_audio.py. Voices missing in the cache get invented tones and word times, the same for both. Writes everything that decides timing and looks."""
import json, os, sys
sys.dont_write_bytecode = True
CODE, EP, OUT = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [CODE, CODE + "/lib"]
import manifest as M, sound_kit as K, numpy as np


def tones(path, text, seed):
    T = M.tokens(text); word, gap, lead = .27, .06, .08; y = np.zeros(K._n(lead + len(T) * (word + gap) + .1)); W = []
    for i, w in enumerate(T): a = lead + i * (word + gap); f = 170 + 35 * ((i + seed) % 4); t = K._t(word); K.put(y, K.fades(sum(np.sin(K.TAU * f * h * t) / h for h in range(1, 7)), .01, .02), a, .2); W.append([w.strip(".,?!—…"), round(a, 3), round(a + word, 3)])
    os.makedirs(os.path.dirname(path), exist_ok=True); K.save(path, K.st(y)); M.dump(path[:-4] + ".json", dict(lead=W[0][1], end=W[-1][2], words=W))


E = M.Episode(EP); sys.argv = sys.argv[:1] + sys.argv[4:]
for n, i in enumerate(E.missing): tones(E.lines[i]["wav"], E.lines[i]["text"], n)
E = M.Episode(EP); assert not E.missing, E.missing
import build_audio as B, render_episode as R, subprocess


class Fake:      # stands in for Whisper: even word times, so only our own correction of the edges is compared
    returncode = 0; stderr = ""
    def __init__(s, words): s.stdout = json.dumps(dict(times=[[.1 + .3 * i, .1 + .3 * i + .26] for i in range(len(words))], heard="fake"))
real = subprocess.run
def run(cmd, *a, **k):
    c = [str(x) for x in cmd]; return Fake(json.load(open(c[-1], encoding="utf-8"))["words"]) if any("words.py" in x for x in c) else real(cmd, *a, **k)
B.subprocess.run = run
measured = {l["id"]: B.words_of(l["wav"], l["text"], l.get("say")) for l in E.d["vo_lines"]}
subprocess.run = real
out = dict(frames=E.frames, length=E.length, shots=[(c["id"], c["first"], c["start"], c["length"]) for c in E.shots], keys=[l["key"] for l in E.d["vo_lines"]], lines=[(l["id"], l["start"], l["end"], l["words"]) for l in E.d["vo_lines"]], captions=E.captions(),
           hud=E.hud(), graphics=[{k: v for k, v in g.items() if k != "file"} for g in E.graphics()], sfx=[E.t(s["at"]) for s in E.d["sfx"]], music=[(E.t(s["from"]), E.t(s["until"])) for s in E.d["music"]], measured=measured)
if "mix" in sys.argv: import hashlib; O = B.mix(E); out["audio"] = {n: hashlib.sha1(K.load(f"{O}/{n}.wav").tobytes()).hexdigest() for n in ("mix", "voices", "music_sfx")}; r = M.J(O + "/report.json"); out["report"] = {k: r[k] for k in ("lufs", "true_peak", "samples", "clicks", "mute_windows")}
def pixels(src, t):
    """one picture with captions and panels: the original writes a file, the new code hands over raw colours"""
    try: raw = R.frame((src, t, E.captions(), E.hud()))
    except ValueError: from PIL import Image; R.frame((src, OUT + ".png", t, E.captions(), E.hud())); raw = Image.open(OUT + ".png").tobytes()
    return raw
if "frame" in sys.argv:
    import hashlib; from PIL import Image; src = sys.argv[sys.argv.index("frame") + 1]; out["pixels"] = []
    for t in sorted({round(q["t0"] + .1, 2) for q in E.captions() + E.hud()})[:6]: out["pixels"].append(hashlib.sha1(pixels(src, t)).hexdigest())
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
