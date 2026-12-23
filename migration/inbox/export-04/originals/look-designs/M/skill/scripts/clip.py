"""clip.py - the F1 motion test.   python clip.py prep  OUT.blend [N]            (CPU: build + bake everything, no GPU lock needed)
                                python clip.py render IN.blend DIR W SPP [f0 f1 step] (GPU: skips finished frames, stops itself after BRICK_SLICE s)
                                python clip.py finish DIR OUTDIR                  (CPU: grade)"""
import math, os, sys, time, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
rad = math.radians; FPS = 24; N = 120; SRC_T0 = 196.3
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); VID = os.path.abspath(os.path.join(ROOT, "..", "..", "..", "ref2", "sample.mp4"))
def glue(o, p):      # express a world-space hand pose in the space of a held prop
    from mathutils import Vector; import actor as A
    M = A.wm(o); R3 = M.to_3x3().normalized().inverted(); q = dict(p); q["wrist"] = M.inverted() @ Vector(p["wrist"]); q["fwd"] = R3 @ Vector(p["fwd"]); q["up"] = R3 @ Vector(p["up"]); q["on"] = o; return q
def prep(blend, n):
    os.environ.setdefault("BRICK_VIEW", "Khronos PBR Neutral")
    import bpy, brick_engine as E, room as R, figure_b as F, props_b as P, lookdev as L, actor as A, fx as X, lipsync as LS
    from mathutils import Vector
    cam, _ = E.reset_scene((960, 540), FPS, "CYCLES", 24); sc = bpy.context.scene; c = sc.cycles; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 4
    S = R.build_room(E); L.camera(cam, (0, -8.0, 3.72), 530, focus=7.0, fstop=.42); T = R.TABLE; S["table"].location = (.75, -2.85, 0); next(q for q in S["table"].children if "_top" in q.name).data.materials[0] = R.tabletop("wood"); L.lan(S, 0, 0, 0, .15); f = lambda k: (k - 1) / FPS
    # ---- cast
    g = F.Figure("GRANDPA"); L.body(g, -1.60, -.15, 1.60, 38, 0); l = F.Figure("TEEN"); L.body(l, 2.17, -.45, 2.02, -26, 0, legs=0)
    pot = P.teapot("pot", handle=False); pot.scale = (.80,) * 3; sp = bpy.data.objects["pot_spout"]     # shorter spout: tip ends right of the cup, as in the original
    for v in sp.data.vertices: v.co.x = -.5 + (v.co.x + .5) * .74 if v.co.x < -.5 else v.co.x
    tipo = bpy.data.objects[pot["tip"]]; tipo.location.x = -.5 + (tipo.location.x + .5) * .74 - .015; P0 = Vector((1.19, -1.95, 3.71)); pot.location = P0; pot.rotation_euler = (0, rad(-25), 0)
    P.cup("cup", None, (.42, -1.95, T), s=.97)
    # ---- Grandpa: listens, blinks into a smile, lifts his hand to the pennant and talks
    a = A.Actor(g, 3); a.T["yaw"] = A.Track(27.); a.T["pitch"] = A.Track(-1.)
    a.key("yaw", f(24), 30, .7).key("yaw", f(52), 21, .42).key("pitch", f(52), -5, .40).key("yaw", f(74), 27, .55).key("pitch", f(76), -2, .5).key("yaw", f(88), 20, .40).key("pitch", f(89), -5, .35).key("yaw", f(112), 25, .6).key("pitch", f(112), -2.5, .5).key("roll", f(54), 2.5, .5).key("roll", f(92), -1.5, .6)
    a.key("twist", f(51), 3.0, .5).key("lean", f(51), -1.2, .5).key("browup", f(54), 1.6, .25).key("browup", f(76), .4, .4).key("browup", f(90), 1.8, .25).key("browup", f(112), .8, .4)
    a.hand("L", 0, dict(kind="mitt", wrist=(-1.80, -1.54, T + .07), fwd=(.93, -.20, -.02)))
    rest = dict(kind="mitt", wrist=(-.42, -.32, T + .14), fwd=(.95, -.22, -.02)); up1 = dict(kind="open", wrist=(.06, -.04, 3.34), fwd=(.62, -.06, .78), up=(-.78, .04, .62), follow=.2, loose=1.)
    a.hand("R", 0, rest); a.hand("R", f(52), up1, .48)
    for k, dz, dx, d in ((75, -.05, .01, .45), (89, .05, .03, .30), (97, -.02, .0, .30), (103, .035, .025, .28), (111, -.03, -.01, .5)): a.hand("R", f(k), {**up1, "wrist": (.06 + dx, -.04, 3.34 + dz)}, d, "smooth")
    a.expr[0] = (-1e9, "smile"); a.key("browup", 0, .8, .01).blink(f(30)); a.face(f(56), "grin")
    x = LS.load(VID, SRC_T0 + 2.15, 2.75); vis, seg = LS.visemes(x, "Yale, eh? Class of seventy-eight.", FPS, 2.15, n, pause=(.34, .90)); a.speak(vis)
    # ---- Leo: pours, watches the cup, blinks, glances up at Grandpa when he speaks
    b = A.Actor(l, 8, life=.8); b.T["yaw"] = A.Track(-32.); b.T["pitch"] = A.Track(7.); b.expr[0] = (-1e9, "smirk"); b.blink(f(66)).key("yaw", f(65), -38, .38).key("pitch", f(65), 3.5, .38).key("roll", f(66), -2, .5).key("browup", f(66), 1.2, .3).key("yaw", f(100), -34, .7).key("pitch", f(100), 5.5, .7)
    b.hand("L", 0, glue(pot, dict(kind="mitt", wrist=(1.06, -1.02, 3.36), fwd=(.62, 0, .75), up=(-.75, 0, .6)))); b.hand("R", 0, glue(pot, dict(kind="mitt", wrist=(2.19, -1.22, 3.62), fwd=(-.97, 0, .16), up=(.2, 0, 1))))
    # ---- bake: pot first (hands follow it), then cast, then fx
    dr = [A.Drift(50 + i) for i in range(3)]; tips = []; ob = b.pose
    def potat(t): pot.location = P0 + Vector((.010 * dr[0].at(t), 0, .014 * dr[1].at(t))); pot.rotation_euler = (0, rad(-25 + .55 * dr[2].at(t)), 0)
    def posed(t, i, fps): potat(t); pot.keyframe_insert("location", frame=1 + i); pot.keyframe_insert("rotation_euler", frame=1 + i); tips.append(A.wm(tipo).translation.copy()); return ob(t, i, fps)
    b.pose = posed; seq = os.path.splitext(os.path.abspath(blend))[0] + "_seq"; print("faces", a.bake(1, n, FPS, seq), b.bake(1, n, FPS, seq), "reach miss %.3f %.3f" % (a.miss, b.miss))
    X.stream("tea", tips, (.44, -1.95, T + .39), 1, FPS); X.steam("cupsteam", (.44, -1.80, T + .42), cam.location, 1, n, FPS); X.camera_drift(cam, 1, n)
    sc.frame_start, sc.frame_end = 1, n; sc.render.use_persistent_data = True; sc.render.use_motion_blur = False; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend), compress=False)
    print("SEG", " ".join("%s@%.1f" % (p.encode("ascii", "replace").decode(), s * FPS + 1) for p, s, _ in seg)); print("tip", tuple(round(v, 2) for v in tips[0]))
def render(blend, out, w, spp, f0=1, f1=N, step=1):
    import bpy; t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend)); sc = bpy.context.scene; os.makedirs(out, exist_ok=True)
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"
    sc.render.resolution_x, sc.render.resolution_y = w, w * 9 // 16; sc.cycles.samples = spp; sc.render.use_persistent_data = True; lim = float(os.environ.get("BRICK_SLICE", 240)); done = 0; print("load %.1fs" % (time.time() - t0)); t1 = time.time()
    for fr in range(f0, f1 + 1, step):
        p = os.path.abspath(os.path.join(out, f"{fr:04d}.png"))
        if os.path.exists(p): continue
        if time.time() - t0 > lim: print("SLICE END", flush=True); break
        sc.frame_set(fr); sc.render.filepath = p + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.png", p); done += 1
    print("RENDERED %d frames, %.2f s/frame" % (done, (time.time() - t1) / max(1, done)), flush=True)
def finish(src, out):
    import lookdev as L, shutil; os.makedirs(out, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(src, "[0-9]*.png"))):
        if ".tmp" in p: continue
        q = os.path.join(out, os.path.basename(p)); shutil.copyfile(p, q + ".raw.png"); L.finish(q + ".raw.png", q)
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2:]
    if m == "prep": prep(a[0], int(a[1]) if len(a) > 1 else N)
    elif m == "render": render(a[0], a[1], int(a[2]), int(a[3]), *[int(v) for v in a[4:7]])
    else: finish(a[0], a[1])
