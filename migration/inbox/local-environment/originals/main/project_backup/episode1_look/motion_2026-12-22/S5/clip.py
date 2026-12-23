"""One clip of Episode 1, step by step.
  python clip.py build c5            scene through cpu.sh -> work/<code>; work/ix_<clip>.txt knows the newest code of every clip
  python clip.py look c5 1,30,85     small check pictures on the Mac -> work/c5_look.jpg
  python clip.py motion c5           small moving test on the Mac, every 2nd frame, with the voice -> work/c5_motion.mp4
  python clip.py final c5 [pc|mac]   all frames with the approved settings (1080x1920, 48 samples), in parts, can be continued -> work/<code>/final"""
import sys, os, json, hashlib, subprocess, time
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); os.chdir(H); sys.path[:0] = [H, H + "/studio_farm"]
newest = lambda c: open(f"work/ix_{c}.txt").read().strip()
def build(c):
    P = json.load(open("stories/booth_four_studio/plan.json", encoding="utf-8")); s = next(q for q in P["shots"] if q["id"] == c); code = hashlib.md5(f"{c}{time.time()}".encode()).hexdigest()[:10]; d = f"work/{code}"; os.makedirs(d); json.dump({**s, "kit": "clip"}, open(d + "/shot.json", "w"))
    r = subprocess.run(["C:/Program Files/Git/bin/bash.exe", "../cpu.sh", sys.executable, "-X", "utf8", "studio_build.py", "shot", d + "/shot.json", d], capture_output=True, text=True, errors="replace"); t = r.stdout + r.stderr; open(d + "/build.log", "w", encoding="utf-8").write(t)
    ok = os.path.exists(d + "/built.json"); print(c, code, "BUILT" if ok else "FAILED"); [print("  ", l[:230]) for l in t.splitlines() if any(k in l for k in ("STUDIO", "SOUNDS", "RIDE", "jolt", "slip"))]
    if not ok: print("\n".join(t.splitlines()[-8:])[:1500]); sys.exit(1)
    open(f"work/ix_{c}.txt", "w").write(code)
def run(c, out, res, spp, frames, use, part):
    import farm, msvcrt; L = open(f"work/farm_{use[0]}.lock", "w")      # farm.py keeps one job list on the Mac: one run at a time
    while True:
        try: msvcrt.locking(L.fileno(), msvcrt.LK_NBLCK, 1); break
        except OSError: time.sleep(2)
    code = newest(c); d = f"{H}/work/{code}"
    for i in range(0, len(frames), part):
        J = [dict(shot=d, name=code, label=c, out=out, frames=frames[i:i + part], res=res, spp=spp, camera=json.load(open(d + "/built.json"))["camera"])]
        if farm.run(J, f"{H}/work/tmp_{code}_{out}", 1, use): print("NOT FINISHED", c, i); sys.exit(1)
    return d
if __name__ == "__main__":
    m, c = sys.argv[1:3]
    if m == "motion" or (m == "look" and "big" not in sys.argv): os.environ["GPU_TEST"] = "1"      # only small tests go first in the card's queue
    if m == "build": build(c)
    if m == "look":
        from PIL import Image, ImageDraw
        F = [int(x) for x in sys.argv[3].split(",")]; d = run(c, "big" if "big" in sys.argv else "look", [324, 576] if "big" not in sys.argv else [720, 1280], 12 if "big" not in sys.argv else 32, F, ("PC",) if "pc" in sys.argv else ("Mac",), 99); I = [Image.open(f"{d}/{chr(98)+chr(105)+chr(103) if chr(98)+chr(105)+chr(103) in sys.argv else chr(108)+chr(111)*2+chr(107)}/{f:04d}.png").convert("RGB") for f in F]; I = [q.resize((324, 576)) if "big" not in sys.argv else q for q in I]; k_ = I[0].width + 4; S = Image.new("RGB", (k_ * len(I), I[0].height + 16)); g = ImageDraw.Draw(S)
        for i, im in enumerate(I): S.paste(im, (i * k_, 16)); g.text((i * k_ + 4, 2), f"{c} {F[i]}  {(F[i] - 1) / 24:.2f}s", fill="white")
        S.save(f"work/{c}_look.jpg", quality=90); print("LOOK", c)
    if m in ("motion", "final"): N = json.load(open(f"work/{newest(c)}/built.json"))["frames"]
    if m == "motion":
        F = list(range(1, N + 1, 2)); d = run(c, "motion", [324, 576], 10, F, ("PC",) if "pc" in sys.argv else ("Mac",), 999); T = json.load(open("stories/booth_four_studio/plan.json", encoding="utf-8")); t = dict(map(tuple, next(iter(T["videos"].values()))["order"]))[c]; open(d + "/motion.txt", "w").write("".join(f"file '{d}/motion/{f:04d}.png'\nduration {1 / 12:.6f}\n" for f in F))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "/motion.txt", "-ss", f"{t:.4f}", "-i", "../S7/ep1_full_mix.wav", "-map", "0:v", "-map", "1:a", "-r", "24", "-t", f"{N / 24:.3f}", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", f"work/{c}_motion.mp4"], check=True); print("MOTION", c)
    if m == "final": d = run(c, "final", [1080, 1920], 48, list(range(1, N + 1)), ("PC",) if sys.argv[3:] == ["pc"] else ("Mac",), 24); print("FINAL DONE", c, d)
