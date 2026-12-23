"""still.py spp WxH view[,view] : work/t_<view>.blend -> work/r_, g_ (through ../../gpu.sh, GPU only)"""
import bpy, sys, os, time
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "E2")); from grade_a import grade
p = bpy.context.preferences.addons["cycles"].preferences
for n in sys.argv[3].split(","):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(H, "work", f"t_{n}.blend")); sc = bpy.context.scene; r = sc.render; p.compute_device_type = "OPTIX"; p.get_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"; sc.cycles.denoising_use_gpu = True; sc.cycles.samples = int(sys.argv[1]); r.resolution_x, r.resolution_y = map(int, sys.argv[2].split("x")); r.resolution_percentage = 100; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.filepath = os.path.join(H, "work", f"r_{n}.png"); t = time.time(); bpy.ops.render.render(write_still=True); grade(r.filepath, os.path.join(H, "work", f"g_{n}.png")); print(f"STILL {n} {time.time() - t:.1f}s", flush=True)
