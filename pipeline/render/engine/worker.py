"""worker.py jobs.json : renders jobs one after another on this computer (PC or Mac).
job = {shot: folder with pack/<name>.blend, name, out, frames: [..], res: [w, h], spp, camera: still|moving}. still = background once at 160 samples + live layer.
Frames that already exist are skipped, so a stopped job continues where it was."""
import bpy, json, os, sys, time, zlib, struct, platform
from concurrent.futures import ThreadPoolExecutor
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
import layers as L, portable
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
JOBS = json.load(open(a[0]))

def read_exr(p):
    """uncompressed half-float EXR -> HxWx4 (R, G, B, A); plain file reading, so safe in a thread"""
    b = open(p, "rb").read(); i = 8; hd = {}
    while b[i]:
        j = b.index(0, i); k = b.index(0, j + 1); n = struct.unpack_from("<i", b, k + 1)[0]; hd[b[i:j].decode()] = b[k + 5:k + 5 + n]; i = k + 5 + n
    x0, y0, x1, y1 = struct.unpack("<4i", hd["dataWindow"]); w, h = x1 - x0 + 1, y1 - y0 + 1; assert hd["compression"][0] == 0, "EXR must be uncompressed"
    ch, q, c = [], hd["channels"], 0
    while q[c]: e = q.index(0, c); ch.append(q[c:e].decode().split(".")[-1]); assert struct.unpack_from("<i", q, e + 1)[0] == 1, "half floats expected"; c = e + 17
    i += 1 + 8 * h; r = np.frombuffer(b, np.uint8, h * (8 + w * 2 * len(ch)), i).reshape(h, -1)[:, 8:].copy().view(np.float16).reshape(h, len(ch), w)
    return np.stack([r[:, ch.index(k)] for k in "RGBA"], -1).astype(np.float32)

def write_png(p, x):
    h, w, _ = x.shape; raw = np.zeros((h, 1 + w * 3), np.uint8); f = x.reshape(h, w * 3).astype(np.int16); raw[:, 0] = 1; raw[:, 1:4] = f[:, :3]; raw[:, 4:] = (f[:, 3:] - f[:, :-3]) & 255
    ck = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d)); t = p + ".part"
    open(t, "wb").write(b"\x89PNG\r\n\x1a\n" + ck(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ck(b"IDAT", zlib.compress(raw.tobytes(), 2)) + ck(b"IEND", b"")); os.replace(t, p)

kind = "METAL" if platform.system() == "Darwin" else "OPTIX"; FLOOR = dict(short=1080, still=32, moving=48)      # approved settings: a final render never goes below them
def do(j):
    D, name, spp, fr = os.path.abspath(j["shot"]), j["name"], j["spp"], j["frames"]; still = j["camera"] == "still" and len(fr) > 8; out, tmp = f"{D}/{j['out']}", f"{D}/tmp_{j['out']}"; os.makedirs(out, exist_ok=True); os.makedirs(tmp, exist_ok=True)
    if j["out"].startswith("final") and (min(j["res"]) < FLOOR["short"] or spp < FLOOR["still" if j["camera"] == "still" else "moving"]): sys.exit("FARM Error: final render asked below the approved quality")
    todo = [f for f in fr if not os.path.exists(f"{out}/{f:04d}.png")]
    if not todo: return print(f"FARM {name} done 0 frames, all there", flush=True)
    bpy.ops.wm.open_mainfile(filepath=f"{D}/pack/{name}.blend"); sc = bpy.context.scene; c = sc.cycles; r = sc.render
    if portable.missing(): sys.exit(f"FARM Error: missing pictures {portable.missing()}")
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = kind; pr.get_devices(); gpu = 0
    for d in pr.devices: d.use = d.type == kind; gpu += d.use
    if not gpu: sys.exit("FARM Error: no graphics card")
    assert sc.view_settings.view_transform == "Khronos PBR Neutral" and sc.view_settings.exposure == 0 and sc.view_settings.gamma == 1, "colour settings differ from the approved look"
    c.device = "GPU"; c.denoising_use_gpu = True; r.use_persistent_data = len(todo) > 1; r.resolution_x, r.resolution_y = j["res"]; r.resolution_percentage = 100; c.use_animated_seed = True; t0 = time.time(); bg = None
    if still:
        f0, f1 = fr[0], fr[-1]; sp = L.auto_split(sc, sorted({f0, (f0 + f1) // 2, f1, *range(f0, f1, 12)})); pl = f"{tmp}/plate.exr"
        L.set_mode(sc, sp, "plate"); c.samples = 160 if spp >= 16 else 48; c.adaptive_threshold = .01; sc.frame_set((f0 + f1) // 2); L.rend(sc, pl); bg = read_exr(pl); L.set_mode(sc, sp, "layer")
    c.samples = spp; c.adaptive_threshold = {12: .05, 16: .04}.get(spp, .03); print(f"FARM {name} setup {time.time() - t0:.1f}s", flush=True); t1 = time.time()
    def finish(f, p):
        x = read_exr(p); x = L.view(L.over(x, bg) if still else x[..., :3]); write_png(f"{out}/{f:04d}.png", np.clip(x + .5, 0, 255).astype(np.uint8)); os.remove(p)
    with ThreadPoolExecutor(2) as ex:
        J = []
        for f in todo:
            p = f"{tmp}/f{f:04d}.exr"; sc.frame_set(f); L.rend(sc, p); J.append(ex.submit(finish, f, p))
            while sum(not q.done() for q in J) > 4: time.sleep(.02)
        [q.result() for q in J]
    print(f"FARM {name} done {len(todo)} frames, {(time.time() - t1) / len(todo):.2f}s per frame", flush=True)
for j in JOBS: do(j)
