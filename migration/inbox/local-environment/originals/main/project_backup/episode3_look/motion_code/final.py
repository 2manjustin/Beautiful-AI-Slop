"""final.py PC|Mac CLIP[,CLIP] [frames] : approved settings (1080x1920, 48 samples) for whole shots on ONE computer, in parts of 24 frames through the farm (its locks are those of gpu.sh / still_mac.sh), then grade -> ../final_motion/<clip>/0001.png .. and <clip>.mp4, checked.
A clip in JOIN is rendered part by part and numbered through as one shot.  DRY=folder: no rendering, joins the frames of that folder (small tests) into work/<clip>/dry.
With frames: only these, into work/<clip>/final_probe_<PC|Mac> (comparison of the two computers)."""
import sys, os, json, time, msvcrt, subprocess, shutil
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); E3 = os.path.dirname(H); S5 = os.path.dirname(E3) + "/S5"; os.environ.pop("GPU_TEST", None); sys.dont_write_bytecode = True; sys.path[:0] = [S5 + "/studio_farm", os.path.dirname(E3) + "/E2"]; import farm
from grade_a import grade
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
who, clips = sys.argv[1:3]; probe = eval(sys.argv[3]) if len(sys.argv) > 3 else None
def part(c, d, B, F, out):
    L = open(f"{S5}/work/farm_{who}.lock", "w")
    while True:
        try: msvcrt.locking(L.fileno(), msvcrt.LK_NBLCK, 1); break
        except OSError: time.sleep(1)
    try: return farm.run([dict(shot=d, name=B["code"], label=c, out=out, frames=F, res=[1080, 1920], spp=48, camera=B["camera"])], f"{d}/tmp_{who}", 1, (who,))
    finally: L.seek(0); msvcrt.locking(L.fileno(), msvcrt.LK_UNLCK, 1); L.close()
JOIN = {"2_pour_r2": ["2_shelf_r2", "2_pourb_r2"]}; DRY = os.environ.get("DRY")
def shoot(c):
    """renders one built clip completely; -> its folder and build"""
    d = f"{H}/work/{c}"; B = json.load(open(d + "/built.json")); F = probe or list(range(1, B["frames"] + 1)); out = f"final_probe_{who}" if probe else "final"
    if DRY: return d, B
    if not probe and os.path.exists(f"{d}/final_code.txt") and open(f"{d}/final_code.txt").read() != B["code"]: print("STOP: frames of another build in", d + "/final"); sys.exit(1)
    if not probe: open(f"{d}/final_code.txt", "w").write(B["code"])
    for i in range(0, len(F), 24):
        if part(c, d, B, F[i:i + 24], out): print("BAD", c, F[i]); sys.exit(1)
    if probe: [grade(f"{d}/{out}/{f:04d}.png", f"{d}/{out}/g_{f:04d}.png") for f in F]; print("PROBE", c, who, F, flush=True)
    return d, B
for c in clips.split(","):
    t = time.time(); parts = [shoot(p) for p in JOIN.get(c, [c])]
    if probe: continue
    src = [f"{d}/{DRY or 'final'}/{f:04d}.png" for d, B in parts for f in range(1, B["frames"] + 1)]; N = len(src); F = list(range(1, N + 1)); code = "+".join(B["code"] for _, B in parts); c0 = c; c = c.replace("_r2", "").replace("_r3", "").replace("2_pour", "2"); o = f"{H}/work/{c0}/dry" if DRY else f"{E3}/final_motion/{c}"; os.makedirs(o, exist_ok=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda f: grade(src[f - 1], f"{o}/{f:04d}.png"), F))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{o}/%04d.png", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", f"{o}/{c}.mp4"], check=True)
    st = [(f, *(lambda a: (a.shape, float(a.mean()), float(a.std())))(np.asarray(Image.open(f"{o}/{f:04d}.png").convert("L"), np.float32))) for f in F]; m = [x[2] for x in st]; bad = [x[0] for x in st if x[1] != (1920, 1080) or x[2] < 15 or x[3] < 8]; jump = [f + 1 for f in range(1, N) if abs(m[f] - m[f - 1]) > 6]
    p = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate", "-of", "csv=p=0", f"{o}/{c}.mp4"], capture_output=True, text=True); e = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{o}/{c}.mp4", "-f", "null", "-"], capture_output=True, text=True).stderr
    print("FINAL", c, who, "code", code, "frames", N, "video", p.stdout.strip(), "| decode errors:", e.strip() or "none", "| black/wrong size:", bad, "| brightness jumps:", jump, f"| mean {min(m):.0f}-{max(m):.0f} | {time.time() - t:.0f}s", flush=True)
