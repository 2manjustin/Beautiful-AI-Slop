"""final.py : clip 2 at the approved settings (1080x1920, 48 samples) through the farm (same locks as gpu.sh / still_mac.sh), graded.
  final.py probe PC|Mac "[7,122,160]"   a few frames of the built scene -> work/final_probe_<who>/, graded g_*.png
  final.py match                        compares the probe frames of both computers -> work/match.json
  final.py run PC|Mac|both go           the whole clip -> work/final (raw), final/0001.png.. (graded), c2_final.mp4, checked. Start it again to continue.
"both", and changing the computer half way, is refused unless match.json says OK for this very build. The PC takes 8 frames at a time so that the card is never held long."""
import sys, os, json, time, msvcrt, subprocess, shutil, threading
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); L4 = os.path.normpath(H + "/../../..").replace("\\", "/"); os.environ.pop("GPU_TEST", None); sys.dont_write_bytecode = True; sys.path[:0] = [L4 + "/S5/studio_farm", L4 + "/E2"]; import farm; from grade_a import grade
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
W = H + "/work"; B = json.load(open(W + "/built.json")); STEP = dict(PC=8, Mac=24); mode = sys.argv[1]
def part(who, F, out):
    while shutil.disk_usage("C:/").free < 12 * 2**30: print("waiting: under 12 GB free", flush=True); time.sleep(30)
    L = open(f"{L4}/S5/work/farm_{who}.lock", "w")
    while True:
        try: msvcrt.locking(L.fileno(), msvcrt.LK_NBLCK, 1); break
        except OSError: time.sleep(1)
    try: return farm.run([dict(shot=W, name=B["code"], label=f"c2 {F[0]}-{F[-1]}", out=out, frames=F, res=[1080, 1920], spp=48, camera="moving")], f"{W}/tmp_{who}", 1, (who,))
    finally: L.seek(0); msvcrt.locking(L.fileno(), msvcrt.LK_UNLCK, 1); L.close()
load = lambda p, r=0: np.asarray((lambda i: i.filter(ImageFilter.BoxBlur(r)) if r else i)(Image.open(p).convert("RGB")), np.float32)
def matched(): p = W + "/match.json"; return os.path.exists(p) and (lambda m: m["code"] == B["code"] and m["ok"])(json.load(open(p)))

if mode == "probe":
    who, F = sys.argv[2], eval(sys.argv[3]); out = f"final_probe_{who}"; mark = f"{W}/{out}_code.txt"
    if not os.path.exists(mark) or open(mark).read() != B["code"]: shutil.rmtree(f"{W}/{out}", ignore_errors=True); open(mark, "w").write(B["code"])
    if part(who, F, out): sys.exit("BAD probe " + who)
    [grade(f"{W}/{out}/{f:04d}.png", f"{W}/{out}/g_{f:04d}.png") for f in F]; print("PROBE", who, F)
elif mode == "match":
    fr = sorted({p[:4] for p in os.listdir(W + "/final_probe_PC") if p[0] != "g"} & {p[:4] for p in os.listdir(W + "/final_probe_Mac") if p[0] != "g"}); R = {}; assert fr, "no common frame"; assert all(open(f"{W}/final_probe_{w}_code.txt").read() == B["code"] for w in ("PC", "Mac")), "probes of another build"
    for f in fr:
        a, b = (f"{W}/final_probe_{w}/g_{f}.png" for w in ("PC", "Mac")); d = abs(load(a) - load(b)); s = abs(load(a, 8) - load(b, 8)); R[f] = dict(mean=round(float(d.mean()), 3), p999=round(float(np.percentile(d, 99.9)), 2), shift=round(float(abs((load(a) - load(b)).mean((0, 1))).max()), 3), patch=round(float(s.max()), 2)); print("MATCH", f, R[f])
    ok = all(r["mean"] < 1.0 and r["shift"] < .25 and r["patch"] < 4 for r in R.values()); json.dump(dict(code=B["code"], ok=ok, frames=R), open(W + "/match.json", "w")); print("MATCH", "OK" if ok else "NOT OK", "(limits of 255: mean 1.0, colour shift .25, 17-pixel patch 4)")
elif mode == "run":
    who = sys.argv[2]
    if sys.argv[3:] != ["go"]: sys.exit("the reviewer's verdict first; then: final.py run PC|Mac|both go")
    c = W + "/final_code.txt"; by_p = W + "/final_by.json"; by = json.load(open(by_p)) if os.path.exists(by_p) else {}
    if os.path.exists(c) and open(c).read() != B["code"]: sys.exit("STOP: work/final holds frames of another build")
    if (who == "both" or set(by.values()) - {who}) and not matched(): sys.exit("STOP: PC and Mac are not proven equal for this build (final.py match)")
    open(c, "w").write(B["code"]); N = B["frames"]; have = lambda f: os.path.exists(f"{W}/final/{f:04d}.png"); todo = [f for f in range(1, N + 1) if not have(f)]; lk = threading.Lock(); t = time.time(); print("TO DO", len(todo), "of", N, flush=True)
    def loop(w):
        bad = 0
        while bad < 2:
            with lk: F = todo[:STEP[w]]; del todo[:STEP[w]]
            if not F: return
            left = part(w, F, "final")
            with lk:
                by.update({str(f): w for f in F if have(f)}); json.dump(by, open(by_p, "w")); todo[:0] = [f for f in F if not have(f)]
            bad = bad + 1 if left else 0
        print(w, "stopped after two failures", flush=True)
    T = [threading.Thread(target=loop, args=(w,)) for w in (("PC", "Mac") if who == "both" else (who,))]; [x.start() for x in T]; [x.join() for x in T]; miss = [f for f in range(1, N + 1) if not have(f)]
    if miss: sys.exit(f"NOT FINISHED, {len(miss)} frames missing: start it again")
    o = H + "/final"; os.makedirs(o, exist_ok=True); F = list(range(1, N + 1))
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda f: grade(f"{W}/final/{f:04d}.png", f"{o}/{f:04d}.png"), F))
    v = H + "/c2_final.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", o + "/%04d.png", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", v], check=True)
    st = [(lambda a: (a.shape, float(a.mean()), float(a.std())))(np.asarray(Image.open(f"{o}/{f:04d}.png").convert("L"), np.float32)) for f in F]; m = [s[1] for s in st]; p = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate", "-of", "csv=p=0", v], capture_output=True, text=True).stdout.strip(); e = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-f", "null", "-"], capture_output=True, text=True).stderr.strip()
    sw = [int(f) for f in range(2, N + 1) if by.get(str(f)) != by.get(str(f - 1))]; print("FINAL c2", B["code"], "video", p, "| decode errors:", e or "none", "| black/wrong size:", [f for f, s in zip(F, st) if s[0] != (1920, 1080) or s[1] < 15 or s[2] < 8], "| brightness steps > 2 after frame 20:", [f for f in range(21, N + 1) if abs(m[f - 1] - m[f - 2]) > 2], "| computer changes at", sw, f"| {time.time() - t:.0f}s", flush=True)
