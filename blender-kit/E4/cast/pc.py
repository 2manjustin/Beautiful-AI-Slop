import bpy, sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/kit"]; from grade_a import grade
n, spp = sys.argv[1], int(sys.argv[2]); bpy.ops.wm.open_mainfile(filepath=f"{H}/blend/{n}.blend"); s = bpy.context.scene; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; s.cycles.denoising_use_gpu = True; s.cycles.samples = spp; s.render.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 100; s.render.filepath = f"{H}/out/r_{n}.png"; s.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); grade(f"{H}/out/r_{n}.png", f"{H}/out/{n}.png"); print("DONE", n)
