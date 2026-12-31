"""Run inside Blender: blender -b --factory-startup -P render_all.py -- OUTDIR [SHOT[:first-last[:step]] ..] : the scenes of SP-04 as 1080x1920 pictures on the graphics card. Finished pictures are skipped, so it can be started again."""
import sys, os, time, json, traceback
H = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(a[0]); os.chdir(H); sys.path.insert(0, H)
[sys.path.append(p) for p in os.environ.get("EXTRA_SITE", "").split(";") if p]      # where Pillow lies
import shots, bpy
from shots import *
J = json.load(open(H + "/plan.json")); want = a[1:] or list(J)
def gpu():
    try: p = bpy.context.preferences.addons["cycles"].preferences
    except Exception: return None
    for k in ("OPTIX", "CUDA"):
        try: p.compute_device_type = k; p.get_devices(); D = [d for d in p.devices if d.type == k]
        except Exception: continue
        if D: [setattr(d, "use", d.type == k) for d in p.devices]; print("GPU", k, D[0].name, flush=True); return k
    return None
for w in want:
    n, r, st = (w.split(":") + ["", ""])[:3]; t0 = time.time(); done = 0
    try:
        s = shots.build(n); G = gpu(); N = J[n][0]; f, l = (int(q) for q in r.split("-")) if r else (1, N); os.makedirs(f"{OUT}/{n}", exist_ok=True); F = [i for i in range(f, l + 1, int(st or 1)) if not os.path.exists(f"{OUT}/{n}/{i:04d}.jpg")]
        R = s.sc.render; c = s.sc.cycles; c.device = "GPU" if G else "CPU"; R.use_persistent_data = True; c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transmission_bounces = 1; c.adaptive_threshold = .05; c.samples = 24; c.use_denoising = True
        try: c.denoiser = "OPENIMAGEDENOISE"; c.denoising_use_gpu = bool(G)
        except Exception: pass
        R.use_motion_blur = False; R.resolution_x, R.resolution_y, R.resolution_percentage = 1080, 1920, int(os.environ.get("PCT", 100)); R.image_settings.file_format = "JPEG"; R.image_settings.quality = 94
        KEY = {}      # the graphics card keeps the face pictures of the first picture as long as the scene stays loaded: so it is let go after every picture whose successor has another face
        for i in range(1, N + 1): s.at((i - 1) / 30); KEY[i] = repr([(k, str(v[0]._k)) for k, v in sorted(s.F.items())])
        if os.environ.get("FIX"):      # an older run: only pictures with another face than picture 1 are made again
            F = [i for i in range(f, l + 1) if KEY[i] != KEY[1] or not os.path.exists(f"{OUT}/{n}/{i:04d}.jpg")]; print("FIX", n, len(F), "of", N, flush=True)
            if os.environ["FIX"] == "count": print(sorted({KEY[i] for i in F})and len({KEY[i] for i in F}), "faces"); continue
        F.sort(key=lambda i: (KEY[i], i))      # all pictures with the same face after each other
        for j, i in enumerate(F): R.use_persistent_data = j + 1 < len(F) and KEY[F[j + 1]] == KEY[i]; s.at((i - 1) / 30); q = f"{OUT}/{n}/part_{i:04d}.jpg"; R.filepath = q; bpy.ops.render.render(write_still=True); os.replace(q, f"{OUT}/{n}/{i:04d}.jpg"); done += 1
        print("DONE", n, done, "pictures", round(time.time() - t0), "s", flush=True)
    except Exception: print("FAIL", n, flush=True); traceback.print_exc()
