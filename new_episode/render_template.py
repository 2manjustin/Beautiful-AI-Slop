"""render_template.py LOOK_FOLDER [--final FINALS_FOLDER] [--frames 1,20,40] [--cpu] [--go]   renders one shot on THIS computer and grades it.
Without --go nothing is rendered: it opens the shot, checks it and says what it would do.
    preview : 432x768, 12 samples  -> LOOK_FOLDER/motion/0001.png ...
    --final : 1080x1920, 48 samples -> FINALS_FOLDER/final_raw/0001.png (as rendered) and FINALS_FOLDER/graded/0001.png (finished), then check.json
Frames that are already there are kept, so a stopped run goes on. For several computers at once use blender-kit/scripts/render_farm3 instead."""
import json, os, sys, time
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); KIT = os.environ.get("BRICK_KIT", os.path.dirname(HERE) + "/blender-kit").replace("\\", "/")
def whole(p, size):
    """a complete picture of the right size that is not empty"""
    from PIL import Image, ImageStat
    try: im = Image.open(p); im.load(); s = ImageStat.Stat(im.convert("L")); return im.size == size and s.mean[0] >= 15 and s.stddev[0] >= 8
    except Exception: return False
if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k: a[a.index(k) + 1] if k in a else None
    if not a or a[0].startswith("--"): sys.exit(__doc__)
    d = os.path.abspath(a[0]).replace("\\", "/"); B = json.load(open(d + "/built.json")); N = B["frames"]; fin = opt("--final"); size, spp = ((1080, 1920), 48) if fin else ((432, 768), 12)
    fin = fin and os.path.abspath(fin).replace("\\", "/"); raw, out = (fin + "/final_raw", fin + "/graded") if fin else (d + "/raw", d + "/motion"); F = [int(x) for x in opt("--frames").split(",")] if opt("--frames") else list(range(1, N + 1))
    if not all(1 <= f <= N for f in F): sys.exit(f"STOP: this shot has frames 1 to {N}")
    code = (fin or d) + ("/raw_code.json" if fin else "/motion_code.json")
    if os.path.exists(code) and json.load(open(code)) != B["code"]: sys.exit(f"STOP: {fin or d} holds pictures of another build. Move them away first")
    sys.path.insert(0, KIT + "/scripts/beauty"); import bpy, post
    bpy.ops.wm.open_mainfile(filepath=f"{d}/pack/{B['code']}.blend"); sc = bpy.context.scene; r, c = sc.render, sc.cycles; v = sc.view_settings
    lost = [i.name for i in bpy.data.images if i.source in ("FILE", "SEQUENCE") and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
    if lost: sys.exit(f"STOP: missing pictures {lost}")
    if (v.view_transform, v.exposure, v.gamma) != ("Khronos PBR Neutral", 0, 1): sys.exit("STOP: the colour settings are not the approved ones")
    c.samples = spp; c.adaptive_threshold = .03; c.use_animated_seed = True; r.resolution_x, r.resolution_y, r.resolution_percentage = *size, 100; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.use_persistent_data = True
    todo = [f for f in F if not whole(f"{out}/{f:04d}.png", size)]; print(f"{B['code']}: {len(todo)} of {len(F)} frames open, {size[0]}x{size[1]}, {spp} samples -> {out}")
    if "--go" not in a: sys.exit("Nothing rendered. Add --go to start.")
    if "--cpu" in a: c.device = "CPU"; c.denoising_use_gpu = False; r.threads_mode = "FIXED"; r.threads = 3
    else:
        kind = "METAL" if sys.platform == "darwin" else "OPTIX"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = kind; p.get_devices()
        for x in p.devices: x.use = x.type == kind
        if not any(x.use for x in p.devices): sys.exit("STOP: no graphics card found (or use --cpu, very slow)")
        c.device = "GPU"; c.denoising_use_gpu = True
    [os.makedirs(x, exist_ok=True) for x in (raw, out)]; json.dump(B["code"], open(code, "w")); t0 = time.time()
    for f in todo:
        q, g = f"{raw}/{f:04d}.png", f"{out}/{f:04d}.png"
        if not whole(q, size): sc.frame_set(f); r.filepath = q; bpy.ops.render.render(write_still=True)
        post.grade(q, g + ".part.png", "look"); os.replace(g + ".part.png", g); print("frame", f, f"{time.time() - t0:.0f} s", flush=True)
    bad = [f for f in range(1, N + 1) if not whole(f"{out}/{f:04d}.png", size)]
    if fin: json.dump(dict(ok=not bad, code=B["code"], frames=N, missing_or_empty=bad), open(fin + "/check.json", "w"), indent=1)
    print("OK, all frames there" if not bad else f"open or empty: {bad}")
