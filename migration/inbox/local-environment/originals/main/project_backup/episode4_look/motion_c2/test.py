"""test.py [frames] : low-res test through the farm (Mac; WHO=PC for the card) -> work/motion|look, graded, mp4, sheet"""
import sys, os, json, time, msvcrt, subprocess, shutil
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); L4 = os.path.normpath(H + "/../../..").replace("\\", "/"); os.environ["GPU_TEST"] = "1"; sys.dont_write_bytecode = True; sys.path[:0] = [L4 + "/S5/studio_farm", L4 + "/E2"]; import farm; from grade_a import grade
from PIL import Image, ImageDraw
who = os.environ.get("WHO", "Mac"); B = json.load(open(H + "/work/built.json")); full = len(sys.argv) < 2; F = list(range(1, B["frames"] + 1)) if full else eval(sys.argv[1]); d = H + "/work"; out = "motion" if full else "look"; shutil.rmtree(f"{d}/{out}", ignore_errors=True); L = open(f"{L4}/S5/work/farm_{who}.lock", "w")
while True:
    try: msvcrt.locking(L.fileno(), msvcrt.LK_NBLCK, 1); break
    except OSError: time.sleep(2)
t = time.time(); bad = farm.run([dict(shot=d, name=B["code"], label="c2", out=out, frames=F, res=[int(v) for v in os.environ.get("RES", "432,768").split(",")], spp=int(os.environ.get("SPP", 12)), camera="moving")], d + "/tmp", 1, (who,))
if bad: print("BAD", bad); sys.exit(1)
g = f"{d}/{out}_g"; shutil.rmtree(g, ignore_errors=True); os.makedirs(g); [grade(f"{d}/{out}/{f:04d}.png", f"{g}/{f:04d}.png") for f in F]
if full: subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", g + "/%04d.png", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", H + "/c2_test.mp4"], check=True)
if not full and len(F) > 30:      # a chosen stretch: small film (half speed as well) and every 3rd frame
    q = f"{d}/look_n"; shutil.rmtree(q, ignore_errors=True); os.makedirs(q); [shutil.copy(f"{g}/{f:04d}.png", f"{q}/{i + 1:04d}.png") for i, f in enumerate(F)]; subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", q + "/%04d.png", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", H + "/c2_part.mp4"], check=True)
G = (F[::3] if len(F) > 30 else F) if not full else [1, 3, 5, 7, 9, 11, 13, 16, *range(20, 169, 6)][:32]; n = min(8, len(G)); w = 240 if len(G) > 8 else 320; h = w * 16 // 9; S = Image.new("RGB", (w * n, h * ((len(G) + n - 1) // n)))
for i, f in enumerate(G): im = Image.open(f"{g}/{f:04d}.png").convert("RGB").resize((w, h)); ImageDraw.Draw(im).text((4, 3), str(f), fill="white"); S.paste(im, (w * (i % n), h * (i // n)))
S.save(H + ("/c2_sheet.jpg" if full else "/work/look.jpg"), quality=90); print("TEST", len(F), round(time.time() - t))
