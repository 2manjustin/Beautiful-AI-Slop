"""cpupic.py OUT DIR:f,f ... : small stills on the processor (405x720, 10 samples), for framing and acting only"""
import bpy, sys, os, json
R = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/"; out = R + sys.argv[1]; os.makedirs(out, exist_ok=True)
for a in sys.argv[2:]:
    d, F = a.split(":"); bpy.ops.wm.open_mainfile(filepath=f"{R}{d}/pack/{json.load(open(R + d + '/built.json'))['code']}.blend"); sc = bpy.context.scene; r = sc.render; sc.cycles.device = "CPU"; sc.cycles.samples = 10; sc.cycles.denoising_use_gpu = False; r.threads_mode = "FIXED"; r.threads = 3; r.resolution_x, r.resolution_y, r.resolution_percentage = 405, 720, 100; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.use_persistent_data = True
    for f in map(int, F.split(",")): sc.frame_set(f); r.filepath = f"{out}/{d.replace('/', '')}_{f:04d}.png"; bpy.ops.render.render(write_still=True)
