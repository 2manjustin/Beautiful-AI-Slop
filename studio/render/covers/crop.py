"""crop.py name blend x0 y0 w  -> thumbs/<name>.png, 1080x1920, that part of the shot rendered at full detail (scene files are only read)"""
import bpy, sys, os
sys.path.insert(0, "C:/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/E2")
from grade_a import grade
O = os.path.dirname(os.path.abspath(__file__))
for job in sys.argv[1:]:
    n, b, x, y, w, sh = (job + ",0").split(",")[:6]; x, y, w = float(x), float(y), float(w)
    bpy.ops.wm.open_mainfile(filepath=b); sc = bpy.context.scene; sc.camera.data.shift_y += float(sh); [setattr(o, "hide_render", True) for o in bpy.data.objects if (n == "ep3" and o.name.startswith("pennant")) or (n == "ep4" and o.name == "wave2_1")]; c, r = sc.cycles, sc.render; p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"; p.get_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    c.device = "GPU"; c.denoising_use_gpu = True; c.samples = 64
    r.resolution_x, r.resolution_y, r.resolution_percentage = round(1080 / w), round(1920 / w), 100
    r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x, x + w, 1 - y - w, 1 - y
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.filepath = f"{O}/raw_{n}.png"; bpy.ops.render.render(write_still=True); grade(r.filepath, f"{O}/{n}.png", vig=.1); print("DONE", n, sc.frame_current, flush=True)
