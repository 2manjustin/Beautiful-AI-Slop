"""shoot.py - renders built beauty scenes on the render farm (same worker, settings and locks as the finals) and grades them.
  python shoot.py still "1_base:110 1_richer:110" [Mac|PC|both]         1080x1920, 48 samples -> build/X/final_still/ and stills/X_FRAME.png
  python shoot.py move  "1_base:60-107 1_richer:60-107" [Mac|PC|both]   432x768, 24 samples, every frame -> build/X/move/ and move/X.mp4
  python shoot.py full  "4_look:60-71" PC                              1080x1920, 48 samples, every frame -> build/X/full_g/ and move/X_full.mp4
Seconds per frame (the renderer's own, setup apart) go to speed.json."""
import sys, os, json, time, msvcrt, subprocess
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); S5 = "C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/S5"; mode, what = sys.argv[1:3]; who = sys.argv[3] if len(sys.argv) > 3 else "Mac"; use = ("PC", "Mac") if who == "both" else (who,)
if not os.path.exists(H + "/../E2_v2/finals/EP1_RENDERED"): sys.exit("STOP: Episode 1 still owns the card")
if mode == "move": os.environ["GPU_TEST"] = "1"
sys.dont_write_bytecode = True; sys.path[:0] = [H, S5 + "/studio_farm"]; import farm, post, re
SP = {}; old = farm.cmd
def cmd(c, t=None):
    r = old(c, t)
    for l in r[1]:
        m = re.search(r"FARM ([0-9a-f]{10}) done (\d+) frames, ([\d.]+)s", l)
        if m: SP[m[1]] = ("PC" if c[0] == farm.CF["python"] else "Mac", int(m[2]), float(m[3]))
    return r
farm.cmd = cmd; J = []
for q in what.split():
    n, f = q.split(":"); a = f.split("-"); F = list(range(int(a[0]), int(a[1]) + 1)) if len(a) > 1 else [int(x) for x in f.split(",")]; B = json.load(open(f"{H}/build/{n}/built.json")); J.append(dict(shot=f"{H}/build/{n}", name=B["code"], label=n, out="final_still" if mode == "still" else "final_12" if mode == "full" else "move", frames=F, res=[1080, 1920] if mode != "move" else [432, 768], spp=48 if mode != "move" else 24, camera="moving"))
L = []
for w in [w for w in use if w == "Mac"]:      # the PC is guarded by gpu.lock alone; on the Mac the job file is shared
    l = open(f"{S5}/work/farm_{w}.lock", "w"); L.append(l)
    while True:
        try: msvcrt.locking(l.fileno(), msvcrt.LK_NBLCK, 1); break
        except OSError: time.sleep(2)
import shutil; [shutil.rmtree(j["shot"] + "/" + j["out"], ignore_errors=True) for j in J]      # always a fresh picture
bad = farm.run(J, f"{H}/tmp_{mode}", 1, use); [(l.seek(0), msvcrt.locking(l.fileno(), msvcrt.LK_UNLCK, 1), l.close()) for l in L]; os.makedirs(H + "/stills", exist_ok=True); os.makedirs(H + "/move", exist_ok=True); v = json.load(open(H + "/speed.json")) if os.path.exists(H + "/speed.json") else []
for j in J:
    if j in bad: print("BAD", j["label"]); continue
    n = j["label"]; lv = json.load(open(j["shot"] + "/built.json"))["level"]; v.append(dict(mode=mode, what=n, frames=len(j["frames"]), speed=SP.get(j["name"])))
    for f in j["frames"]:
        o = f"{H}/stills/{n}_{f:04d}.png" if mode == "still" else f"{j["shot"]}/{mode}_g/{f:04d}.png"; os.makedirs(os.path.dirname(o), exist_ok=True); post.grade(f"{j['shot']}/{j['out']}/{f:04d}.png", o, lv, f)
    if mode != "still": subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-start_number", str(j["frames"][0]), "-i", f"{j["shot"]}/{mode}_g/%04d.png", "-threads", "3", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", f"{H}/move/{n}_{mode}.mp4"], check=True)
    print("DONE", n, SP.get(j["name"]), flush=True)
json.dump(v, open(H + "/speed.json", "w"), indent=1)
