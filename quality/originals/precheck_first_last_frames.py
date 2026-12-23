"""precheck.py SHOT FOLDER [PC|Mac] : before a release: frames 1, 2, 3 and the last one in final quality (as a low-res test in the queue) -> _try/SHOT/pre_CODE.jpg, frame 1 and last in full size, pre_CODE_1.png.. ; look for things poking through each other"""
import sys, os, json, subprocess, shutil
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); c, d = sys.argv[1:3]; w = sys.argv[3] if len(sys.argv) > 3 else "PC"; b = json.load(open(d + "/built.json")); N, k = b["frames"], b["code"]; t = f"{H}/_try/{c}"
if subprocess.run([sys.executable, "-X", "utf8", H + "/cmp_timing.py", c, d]).returncode: print("ATTENTION: timing or build time, see above")
shutil.rmtree(t, ignore_errors=True); E = dict(os.environ, TRY="1"); P = lambda *a: subprocess.run([sys.executable, "-X", "utf8", H + "/final.py", *a], env=E, check=True)
P("release", c, d, "precheck only"); P("probe", c, w, f"1,2,3,{N}")
from PIL import Image
g = [Image.open(f"{t}/final_probe_{w}/g_{f:04d}.png").convert("RGB") for f in (1, 2, 3, N)]
a = Image.new("RGB", (2160, 1920)); a.paste(g[0], (0, 0)); a.paste(g[3], (1080, 0)); a.save(f"{t}/pre_{k}.jpg", quality=93)
a = Image.new("RGB", (2160, 1920)); a.paste(g[1], (0, 0)); a.paste(g[2], (1080, 0)); a.save(f"{t}/pre_{k}_23.jpg", quality=93); print("PRECHECK", c, k, f"{t}/pre_{k}.jpg")
