"""clip_f1.py - the tea-pour shot F1 in motion (5 s, 120 frames, 24 fps), built from shots.F1 + the current figure files.
  python clip_f1.py OUT.blend                               build + bake everything (CPU). Writes OUT.blend and OUT_seq/<character>/face_0001.png ..
  python clip_f1.py render IN.blend DIR W SPP [f0 f1 step]  preview frames (GPU: run it through gpu.sh); finished frames are skipped
  python clip_f1.py grade DIR OUTDIR                        same finishing as the stills"""
import os, sys, math, time, glob
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "skill", "scripts")); sys.path.insert(0, H)
FPS, N, SRC_T0 = 24, 120, 196.3; VID = os.path.abspath(os.path.join(H, "..", "..", "..", "ref2", "sample.mp4")); rad = math.radians


def stage(size=(1920, 1080)):
    """empty scene with the look of the stills"""
    import bpy, shots as S, move_kit as M
    cam, tgt = S.E.reset_scene(size, engine="CYCLES", samples=12); S.FS.reset(); sc = bpy.context.scene; cy = sc.cycles; sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = 0; M.begin()
    cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transparent_max_bounces = 6; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05; cy.denoiser = "OPENIMAGEDENOISE"; cy.sample_clamp_indirect = 4; return cam, tgt


def finish(out, n):
    import bpy, move_kit as M
    out = os.path.abspath(out); os.makedirs(os.path.dirname(out), exist_ok=True); sc = bpy.context.scene; cam = sc.camera; print("faces", M.bake(n, FPS, os.path.splitext(out)[0] + "_seq")); assert not cam.animation_data and not cam.data.animation_data, "camera must be locked"
    sc.frame_start, sc.frame_end = 1, n; sc.render.fps = FPS; sc.render.use_persistent_data = True; sc.render.use_motion_blur = False


def build(out):
    import bpy, shots as S, move_kit as M, teafx as X
    t0 = time.time(); cam, tgt = stage(); cast = {}; mk = S.FE.Figure
    class Fig(mk):
        def __init__(s, *a, **k): super().__init__(*a, **k); cast[s.name] = s
    S.FE.Figure = Fig; C = S.F1(cam, tgt); S.FE.Figure = mk; bpy.context.view_layer.update(); g, l = cast["GRANDPA"], cast["TEEN"]; pot, cup, tea = (bpy.data.objects[k] for k in ("pot", "cup", "tea")); f = lambda k: (k - 1) / FPS
    # Grandpa listens, blinks into a smile, lifts his hand towards the pennant and talks
    M.idle(g, 1., blinks=False); M.blink(g, f(30), f(82)); M.expr(g, "smile"); M.expr(g, "grin", f(54), .2); M.look(g, (45, -3)); M.look(g, (47, -2), f(24), .8); M.look(g, (37, -7), f(51), .6); M.look(g, (43, -4), f(74), .65); M.look(g, (36, -7), f(87), .5); M.look(g, (41, -5), f(111), .7)
    M.talk(g, VID, 2.15, text="Yale, eh? Class of seventy-eight.", offset=SRC_T0 + 2.15, dur=2.75, pause=(.36, .95)); M.gesture(g, "raise", f(52), 99., dur=.58); M.move(g, "twist", f(50), 3., .6); M.move(g, "lean", f(50), -1.2, .6); M.move(g, "browup", f(54), 1.2, .3)
    # Leo pours with both hands on the pot, watches the cup, glances at Grandpa when he speaks
    M.idle(l, .7, blinks=False); M.blink(l, f(12), f(66)); M.expr(l, "smirk"); M.look(l, (-33, 3)); M.look(l, (-39, 1), f(64), .5); M.look(l, (-34, 2.5), f(100), .8); M.grip_both(l, pot); M.sway(pot)
    finish(out, N); tips = X.spout_track(pot, "pot_sp", N); bpy.data.objects.remove(tea, do_unlink=True); ct = bpy.data.objects.get("cup_t"); q = cup.location; top = (M.wm(ct) @ ct.data.vertices[0].co).z
    ct.name = "tea_top"; X.stream("tea", tips, (q.x - .02, q.y, top - .04), 1, FPS); X.steam("steam_cup", (q.x + .02, q.y + .10, top + .01), 1, N, FPS, rotz=math.degrees(C.yaw)); assert M.save(out) == 0; M.check(N, FPS); print("BUILT %.0f s" % (time.time() - t0), flush=True)


def render(blend, out, w, spp, f0=1, f1=N, step=1):
    import bpy; t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend)); sc = bpy.context.scene; os.makedirs(out, exist_ok=True); pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, round(w * sc.render.resolution_y / sc.render.resolution_x), 100; sc.cycles.samples = spp; sc.cycles.denoising_use_gpu = True; t1 = time.time(); n = 0
    for fr in range(f0, f1 + 1, step):
        p = os.path.abspath(os.path.join(out, f"{fr:04d}.png"))
        if os.path.exists(p): continue
        sc.frame_set(fr); sc.render.filepath = p + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.png", p); n += 1
    print("RENDERED %d frames, load %.1f s, %.2f s/frame" % (n, t1 - t0, (time.time() - t1) / max(1, n)), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "render": render(sys.argv[2], sys.argv[3], *[int(v) for v in sys.argv[4:9]])
    elif sys.argv[1] == "grade":
        from grade_a import grade
        os.makedirs(sys.argv[3], exist_ok=True); [grade(p, os.path.join(sys.argv[3], os.path.basename(p)), lift=.030) for p in sorted(glob.glob(os.path.join(sys.argv[2], "[0-9]*.png"))) if ".tmp" not in p]
    else: build(sys.argv[1])
