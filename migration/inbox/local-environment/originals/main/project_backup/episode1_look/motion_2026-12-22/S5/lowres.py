"""lowres.py SHOTDIR FRAMES(1,20,..) OUT.jpg : small check pictures of a built clip, side by side (processor only, run it through cpu.sh)"""
import bpy, sys, os, glob
d, fr, out = sys.argv[1:4]; b = [p for p in glob.glob(f"{d}/pack/*.blend")][0]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(b)); sc = bpy.context.scene; sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = 3
sc.render.resolution_percentage = 20; sc.cycles.samples = 8; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.image_settings.file_format = "PNG"; P = []
for f in map(int, fr.split(",")): sc.frame_set(f); p = os.path.abspath(f"{d}/low_{f:03d}.png"); sc.render.filepath = p; bpy.ops.render.render(write_still=True); P.append((f, p))
from PIL import Image, ImageDraw
I = [Image.open(p).convert("RGB") for _, p in P]; w, h = I[0].size; S = Image.new("RGB", ((w + 4) * len(I), h + 16)); g = ImageDraw.Draw(S)
for i, (im, (f, _)) in enumerate(zip(I, P)): S.paste(im, (i * (w + 4), 16)); g.text((i * (w + 4) + 4, 2), f"{f}  {(f - 1) / 24:.2f}s", fill="white")
S.save(out, quality=90); print("LOW", out)
