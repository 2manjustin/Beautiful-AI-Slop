"""motion4.py SHOT [a b] [WxH spp] : graded low-res film of a pack -> SHOT/motion/NNNN.png, SHOT/SHOT_test.mp4, SHOT/sheet.jpg. Frames already there are kept, so a stopped run goes on. GPU_TEST=1 bash gpu.sh"""
import bpy, sys, os, json, time, subprocess
R = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.dont_write_bytecode = True; sys.path.append(os.path.dirname(R) + "/BEAUTY"); import post
from PIL import Image, ImageDraw
w = sys.argv[1]; wh, spp = (sys.argv[2], int(sys.argv[3])) if len(sys.argv) > 3 else ("432x768", 12); d = f"{R}/{w}"; B = json.load(open(d + "/built.json")); m = d + "/motion"; os.makedirs(m, exist_ok=True); tag = m + "/" + B["code"] + ".code"
if not os.path.exists(tag): [os.remove(f"{m}/{n}") for n in os.listdir(m)]; open(tag, "w").close()
bpy.ops.wm.open_mainfile(filepath=f"{d}/pack/{B['code']}.blend"); sc = bpy.context.scene; cy, r = sc.cycles, sc.render; CPU = bool(os.environ.get("CPU"))      # CPU=1 : on the processor (3 threads), when the card is busy with finals; through cpu.sh
if CPU: cy.device = "CPU"; r.threads_mode = "FIXED"; r.threads = 3; cy.denoising_use_gpu = False
else:
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); assert any(x.type == "OPTIX" for x in p.devices), "no card"
    for x in p.devices: x.use = x.type == "OPTIX"
    cy.device = "GPU"; cy.denoising_use_gpu = True
cy.samples = spp; r.resolution_x, r.resolution_y = map(int, wh.split("x")); r.resolution_percentage = 100; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.use_persistent_data = True; t = time.time(); N = B["frames"]; n = 0; KEY = [int(v) for v in os.environ["KEY"].split(",") if int(v) <= N] if os.environ.get("KEY") else []      # KEY=1,7,13 : only these frames -> keys.jpg
for f in KEY or range(1, N + 1):
    q = f"{m}/{f:04d}.png"
    if os.path.exists(q): continue
    if time.time() > float(os.environ.get('UNTIL', t + 330)): print("MOTION not finished, run again", w, f, flush=True); sys.exit(3)
    raw = f"{d}/raw_{f:04d}.png"; sc.frame_set(f); r.filepath = raw; bpy.ops.render.render(write_still=True); post.grade(raw, q, "look"); os.remove(raw); n += 1; CPU and print("f", f, round(time.time() - t), flush=True)
if KEY:
    I = Image.new("RGB", (432 * len(KEY), 768))
    for i, f in enumerate(KEY): a = Image.open(f"{m}/{f:04d}.png").resize((432, 768)); ImageDraw.Draw(a).text((6, 4), str(f), fill="yellow"); I.paste(a, (432 * i, 0))
    I.save(d + "/keys.jpg", quality=88); print("KEYS", w, flush=True); sys.exit(0)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", m + "/%04d.png", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", f"{d}/{w}_test.mp4"], check=True)
G = list(range(1, N + 1, max(1, -(-N // 24)))); I = Image.new("RGB", (240 * 8, 427 * -(-len(G) // 8)))
for i, f in enumerate(G): a = Image.open(f"{m}/{f:04d}.png").resize((240, 427), 3); ImageDraw.Draw(a).text((4, 3), str(f), fill="yellow"); I.paste(a, (240 * (i % 8), 427 * (i // 8)))
I.save(d + "/sheet.jpg", quality=90); print("MOTION", w, B["code"], n, "new frames", f"{time.time() - t:.0f}s", flush=True)
