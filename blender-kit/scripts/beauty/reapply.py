"""reapply.py SRC OUT : puts the look on a shot that already passed in motion, without animating it again.
SRC = folder of a built shot (built.json, pack/) made with the look "approved"; OUT = new folder with the same files, a new code and look "beauty". Through cpu.sh. SRC is only read."""
import sys, os, json, time, shutil, hashlib
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, H); import bpy, beauty
a, o = (os.path.abspath(p).replace("\\", "/") for p in sys.argv[1:3]); b = json.load(open(a + "/built.json")); assert b.get("look", "approved") == "approved", "has a look already"; assert not os.path.exists(o), "OUT exists"
w = os.path.basename(a); c = b["code"]; shutil.copytree(a, o, ignore=shutil.ignore_patterns("pack", "built.json", "*.blend")); os.makedirs(o + "/pack")
if os.path.isdir(f"{a}/pack/{c}_seq"): shutil.copytree(f"{a}/pack/{c}_seq", f"{o}/pack/{c}_seq")
bpy.ops.wm.open_mainfile(filepath=f"{a}/pack/{c}.blend"); bpy.context.preferences.filepaths.save_version = 0; assert bpy.context.scene.frame_end == b["frames"]
beauty.finish(bpy.context.scene, w); n = hashlib.md5(f"{w}{time.time()}".encode()).hexdigest()[:10]; bpy.ops.wm.save_as_mainfile(filepath=f"{o}/pack/{n}.blend", relative_remap=False); b.update(code=n, look="beauty", from_code=c); json.dump(b, open(o + "/built.json", "w")); print("REAPPLIED", w, c, "->", n, b["frames"], "frames", flush=True)
