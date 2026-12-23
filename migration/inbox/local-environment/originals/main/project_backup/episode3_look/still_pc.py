"""still_pc.py spp WxH name[,name] : renders work/t_<name>.blend on the PC card (start through ../gpu.sh) -> work/r_, g_, b_"""
import bpy, sys, time, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [".", "../E2"]
from grade_a import grade
spp, res, names = sys.argv[1:4]
for n in names.split(","):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f"work/t_{n}.blend")); sc = bpy.context.scene; c, r = sc.cycles, sc.render; p = bpy.context.preferences.addons["cycles"].preferences
    for k in ("OPTIX", "CUDA"):
        p.compute_device_type = k; p.get_devices()
        if any(d.type == k for d in p.devices): break
    for d in p.devices: d.use = d.type == k
    c.device = "GPU"; c.denoising_use_gpu = True; c.samples = int(spp); r.resolution_x, r.resolution_y = map(int, res.split("x")); r.resolution_percentage = 100; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.filepath = os.path.abspath(f"work/r_{n}.png")
    t = time.time(); bpy.ops.render.render(write_still=True); grade(f"work/r_{n}.png", f"work/g_{n}.png"); print(f"STILL {n} {time.time() - t:.1f}s", flush=True)
