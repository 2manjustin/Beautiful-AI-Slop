"""test.py CLIP [frames] : small moving test on the Mac (S5's farm, tests first) -> work/<clip>.mp4 (24 fps, every frame) and sheet work/<clip>.jpg"""
import sys, os, json, time, msvcrt, subprocess, shutil
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); S5 = H + "/../../S5"; os.environ["GPU_TEST"] = "1"; sys.path[:0] = [S5 + "/studio_farm"]; sys.dont_write_bytecode = True; import farm
from PIL import Image, ImageDraw
c = sys.argv[1]; d = f"{H}/work/{c}"; B = json.load(open(d + "/built.json")); F = eval(sys.argv[2]) if len(sys.argv) > 2 else list(range(1, B["frames"] + 1)); out = "motion" if len(sys.argv) < 3 else "look"; shutil.rmtree(f"{d}/{out}", ignore_errors=True)
L = open(f"{S5}/work/farm_Mac.lock", "w")
while True:
    try: msvcrt.locking(L.fileno(), msvcrt.LK_NBLCK, 1); break
    except OSError: time.sleep(2)
bad = farm.run([dict(shot=d, name=B["code"], label=c, out=out, frames=F, res=[432, 768], spp=12, camera=B["camera"])], d + "/tmp", 1, ("Mac",))
if bad: print("BAD", bad); sys.exit(1)
if out == "motion": subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{d}/motion/%04d.png", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", f"{H}/work/{c}.mp4"], check=True)
G = F if out == "look" else F[::max(1, len(F) // 24)][:24]; w = 256; h = 455; n = 8; S = Image.new("RGB", (w * n, h * ((len(G) + n - 1) // n)))
for i, f in enumerate(G): im = Image.open(f"{d}/{out}/{f:04d}.png").convert("RGB").resize((w, h)); ImageDraw.Draw(im).text((4, 3), str(f), fill="white"); S.paste(im, (w * (i % n), h * (i // n)))
S.save(f"{H}/work/{c}.jpg", quality=90); print("TEST", c, len(F))
