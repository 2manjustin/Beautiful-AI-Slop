"""still3.py DIR frames : small processor stills -> DIR/still/ (raw), through cpu.sh"""
import bpy, sys, json, os, time
d = os.path.abspath(sys.argv[1]).replace("\\", "/"); B = json.load(open(d + "/built.json")); bpy.ops.wm.open_mainfile(filepath=f"{d}/pack/{B['code']}.blend"); sc = bpy.context.scene; r = sc.render; sc.cycles.device = "CPU"; sc.cycles.samples = 16; r.threads_mode = "FIXED"; r.threads = 3; r.resolution_x, r.resolution_y, r.resolution_percentage = 432, 768, 100; r.image_settings.file_format = "PNG"; o = sys.argv[3] if len(sys.argv) > 3 else d + "/still"; os.makedirs(o, exist_ok=True); t = time.time()
for f in eval(sys.argv[2]): sc.frame_set(f); r.filepath = f"{o}/{f:04d}.png"; bpy.ops.render.render(write_still=True); print("STILL", f, round(time.time() - t), flush=True)
