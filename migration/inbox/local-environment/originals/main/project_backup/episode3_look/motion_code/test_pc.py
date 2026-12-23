"""test_pc.py CLIP [frames] : small test on the PC card (start with GPU_TEST=1 bash ../../gpu.sh) -> work/<clip>/motion + mp4 + sheet; with frames only work/<clip>/look"""
import bpy, sys, os, json, shutil, subprocess, time
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); c = sys.argv[1]; d = f"{H}/work/{c}"; B = json.load(open(d + "/built.json")); F = eval(sys.argv[2]) if len(sys.argv) > 2 else list(range(1, B["frames"] + 1)); out = "motion" if len(sys.argv) < 3 else "look"; shutil.rmtree(f"{d}/{out}", ignore_errors=True); os.makedirs(f"{d}/{out}")
bpy.ops.wm.open_mainfile(filepath=f"{d}/pack/{B['code']}.blend"); sc = bpy.context.scene; cy, r = sc.cycles, sc.render; p = bpy.context.preferences.addons["cycles"].preferences
for k in ("OPTIX", "CUDA"):
    p.compute_device_type = k; p.get_devices()
    if any(x.type == k for x in p.devices): break
for x in p.devices: x.use = x.type == k
cy.device = "GPU"; cy.denoising_use_gpu = True; cy.samples = 12; r.resolution_x, r.resolution_y, r.resolution_percentage = 432, 768, 100; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.use_persistent_data = True; t = time.time()
for f in F: sc.frame_set(f); r.filepath = f"{d}/{out}/{f:04d}.png"; bpy.ops.render.render(write_still=True)
if out == "motion": subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{d}/motion/%04d.png", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", f"{H}/work/{c}.mp4"], check=True)
print("TEST", c, len(F), f"{time.time() - t:.0f}s", flush=True)
