"""Speed + quality test. Same work on every computer; results go to results_<computer>/"""
import bpy, os, sys, time, platform
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
import layers as L, portable
bpy.ops.wm.open_mainfile(filepath=os.path.join(H, "tea_test.blend")); sc = bpy.context.scene; c = sc.cycles; r = sc.render
if portable.missing(): sys.exit("KIT Error: missing pictures " + str(portable.missing()))
mac = platform.system() == "Darwin"; kind = "METAL" if mac else "OPTIX"
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = kind; pr.get_devices(); gpu = []
for d in pr.devices:
    d.use = d.type == kind
    if d.use: gpu.append(d.name)
if not gpu: sys.exit("KIT no graphics card found")
c.device = "GPU"; c.denoising_use_gpu = True; r.use_persistent_data = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100; c.use_animated_seed = True
out = os.path.join(H, "results_mac" if mac else "results_pc"); os.makedirs(out, exist_ok=True); log = [f"Blender {bpy.app.version_string} on {platform.system()} {platform.machine()}, {gpu}"]; print("KIT", log[0], flush=True)
sp = L.auto_split(sc, range(50, 62, 3))
def job(mode, spp, thr, frames):
    c.samples = spp; c.adaptive_threshold = thr; L.set_mode(sc, sp, mode); T = []
    for f in frames:
        sc.frame_set(f); t = time.time(); L.rend(sc, os.path.join(out, f"{mode}{spp}_{f:03d}.exr")); T.append(time.time() - t)
    log.append(f"{mode} {spp} samples: first {T[0]:.2f} s, then {np.mean(T[1:]) if len(T) > 1 else T[0]:.2f} s per frame"); print("KIT", log[-1], flush=True)
job("plate", 160, .01, [56]); job("layer", 16, .04, range(50, 60)); job("full", 24, .03, [50, 58])
open(os.path.join(out, "timing.txt"), "w").write("\n".join(log) + "\n"); print("KIT finished ->", out, flush=True)
