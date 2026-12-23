"""selftest.py WORK_FOLDER : proves that the checks can fail. Makes small test pictures, sounds and grade forms, good and deliberately bad, runs the checks on them and compares the answer with what it must be.
Compiles every program in tools and originals first. No Blender scene is needed: the elbow and cuff checks are tested on real scenes, see README. Exit code 0 = everything answered as it should."""
import sys, os, json, shutil, subprocess, glob
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); n = [0, 0]
def expect(name, ok): n[not ok] += 1; print(("right " if ok else "WRONG ") + name)
def run(tool, *a): r = subprocess.run([sys.executable, "-X", "utf8", f"{H}/{tool}.py", *map(str, a)], capture_output=True, text=True, encoding="utf-8"); return r.returncode, r.stdout + r.stderr
def shot(d, change=lambda f, x: x, k=24, skip=()):
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d); y, x = np.mgrid[0:480, 0:270]
    for f in range(1, k + 1):
        if f in skip: continue
        p = np.stack([110 + 60 * np.sin((x + f * 2) / 30), 100 + 50 * np.cos((y + f) / 40), 90 + 30 * np.sin((x + y + f) / 50)], -1); Image.fromarray(np.clip(change(f, p), 0, 255).astype(np.uint8)).save(f"{d}/{f:04d}.png")
    return d
def main(w):
    os.makedirs(w, exist_ok=True)
    for p in sorted(glob.glob(H + "/*.py") + glob.glob(H + "/../originals/*.py")):
        try: compile(open(p, encoding="utf-8").read(), p, "exec"); ok = True
        except SyntaxError as e: ok = False; print("  ", e)
        expect("compiles: " + os.path.basename(p), ok)
    box = lambda x, c: (x.__setitem__((slice(0, 80), slice(0, 80)), c), x)[1]
    good = shot(w + "/good"); c, t = run("frames_check", good); expect("frames: good shot passes", c == 0)
    last = {}
    def twice(f, x): last[f] = x; return last[11] if f == 12 else x
    for name, word, ch, skip in (("black frame", "frame 9: black", lambda f, x: x * 0 if f == 9 else x, ()), ("flat grey frame", "empty", lambda f, x: x * 0 + 128 if f == 9 else x, ()), ("magenta patch", "magenta", lambda f, x: box(x, (255, 0, 255)) if f == 9 else x, ()), ("one frame from elsewhere", "unlike both neighbours [9]", lambda f, x: x[::-1, ::-1] * .6 if f == 9 else x, ()), ("frame shown twice", "shown twice [12]", twice, ()), ("missing frame", "missing frames [9]", lambda f, x: x, (9,)), ("hidden cut", "cut or hard jump at frames [13]", lambda f, x: 255 - x if f > 12 else x, ())):
        c, t = run("frames_check", shot(w + "/bad", ch, skip=skip)); expect(f"frames: {name} is caught", c == 1 and word in t)
    shot(w + "/bad"); b = open(w + "/bad/0009.png", "rb").read(); open(w + "/bad/0009.png", "wb").write(b[:len(b) // 2]); c, t = run("frames_check", w + "/bad"); expect("frames: half-written picture is caught", c == 1 and "cannot be read" in t)
    open(w + "/half.mp4", "wb").write(b"\0" * 5000); c, t = run("frames_check", w + "/half.mp4"); expect("frames: film that cannot be opened is caught", c == 1 and "cannot be opened" in t)
    c, t = run("frames_check", good, "--shots", "20"); expect("frames: wrong number of frames is caught", c == 1)
    c, t = run("flash_check", shot(w + "/slow", lambda f, x: x * (1 if f % 12 < 6 else .4), 48)); expect("flashes: 2 a second passes", c == 0)
    c, t = run("flash_check", shot(w + "/fast", lambda f, x: x * (1 if f % 4 < 2 else .3), 48)); expect("flashes: 6 a second is caught", c == 1)
    f = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True); tone = "sine=f=440:d=4:r=48000"
    f("-f", "lavfi", "-i", tone, "-af", "loudnorm=I=-14:TP=-2", "-ar", "48000", w + "/ok.wav"); f("-f", "lavfi", "-i", tone, "-af", "volume=40dB", w + "/loud.wav"); f("-f", "lavfi", "-i", tone, "-af", "volume=-25dB", w + "/quiet.wav")
    c, t = run("sound_check", w + "/ok.wav", "--frames", 96); expect("sound: right level passes", c == 0)
    for k in ("loud", "quiet"): c, t = run("sound_check", f"{w}/{k}.wav"); expect(f"sound: too {k} is caught", c == 1)
    c, t = run("sound_check", w + "/ok.wav", "--frames", 120); expect("sound: shorter than the picture is caught", c == 1)
    g = dict(kind="still", what="test", builder="A", reviewer="B", compared_with="floor_F1.png", off_model=False, scores={k: 8 for k in ("likeness", "light_set", "pose", "camera", "story", "clean")})
    for name, ch, want in (("all 8 passes", {}, 0), ("one 7 is no pass", dict(scores={**g["scores"], "pose": 7}), 1), ("empty score is no pass", dict(scores={}), 1), ("own work is no pass", dict(reviewer="a"), 1), ("off-model figure with 8 is no pass", dict(off_model=True), 1), ("no comparison picture is no pass", dict(compared_with=""), 1)):
        json.dump({**g, **ch}, open(w + "/g.json", "w")); c, t = run("grade", "check", w + "/g.json"); expect("grade: " + name, c == want)
    c, t = run("side_by_side", "pair", w + "/pair.jpg", good + "/0001.png", w + "/fast/0003.png", "0,0,.5,.5"); expect("side by side: pair made", c == 0 and os.path.exists(w + "/pair.jpg"))
    c, t = run("side_by_side", "sheet", w + "/sheet.jpg", good, "12"); expect("side by side: sheet made", c == 0 and os.path.exists(w + "/sheet.jpg"))
    print(f"SELFTEST {'FAIL' if n[1] else 'OK'}: {n[0]} right, {n[1]} wrong"); return 1 if n[1] else 0
if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
