"""bundle.py LIST : one card slot for several shots. LIST lines: "DIR all" (432x768, 12 samples -> DIR/motion) or "DIR 1,20" (540x960, 24 -> DIR/look). Skips pictures that exist, stops after about 170 s; the next call goes on."""
import bpy, sys, os, json, time
t0 = time.time(); R = "D:/AI slop for claude/render_work/swarm/look4/E3_v3"; n = 0
for l in open(sys.argv[1]).read().split("\n"):
    if not l.strip(): continue
    d, w = l.split(); d = f"{R}/{d}"
    if not os.path.exists(d + "/built.json"): continue
    B = json.load(open(d + "/built.json")); al = w == "all"; F = range(1, B["frames"] + 1) if al else [int(x) for x in w.split(",")]; o = d + ("/motion" if al else "/look"); os.makedirs(o, exist_ok=True); F = [f for f in F if not os.path.exists(f"{o}/{f:04d}.png")]
    if not F: continue
    bpy.ops.wm.open_mainfile(filepath=f"{d}/pack/{B['code']}.blend"); sc = bpy.context.scene; cy, r = sc.cycles, sc.render; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
    for x in p.devices: x.use = x.type == "OPTIX"
    cy.device = "GPU"; cy.denoising_use_gpu = True; cy.samples = 12 if al else 24; r.resolution_x, r.resolution_y, r.resolution_percentage = (432, 768, 100) if al else (540, 960, 100); r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.use_persistent_data = True
    for f in F:
        if time.time() - t0 > 300: print("BUNDLE stops, made", n); sys.exit()
        sc.frame_set(f); r.filepath = f"{o}/tmp.png"; bpy.ops.render.render(write_still=True); os.replace(f"{o}/tmp.png", f"{o}/{f:04d}.png"); n += 1
print("BUNDLE all done, made", n)
