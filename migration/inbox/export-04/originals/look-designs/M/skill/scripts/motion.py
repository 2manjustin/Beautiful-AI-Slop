"""motion.py OUTDIR : elbow/head sweep for all five figures (480p), then render-only timing of F1-F3 at 1920x1080 / 24 spp."""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, brick_engine as E, room as R, figure_b as F, lookdev as L
rad = math.radians; out = os.path.abspath(sys.argv[1]); os.environ.setdefault("BRICK_VIEW", "Khronos PBR Neutral")
def scene(w, spp):
    cam, _ = E.reset_scene((w, w * 9 // 16), 24, "CYCLES", spp); c = bpy.context.scene.cycles
    c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 4
    return cam, R.build_room(E)
def shot(p):
    bpy.context.view_layer.update(); bpy.context.scene.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
if sys.argv[2] == "sweep":
    for cid in F.SPEC:
        cam, S = scene(480, 12); L.camera(cam, (0, -8.6, 2.9), 540, focus=7.8, fstop=2); S["table"].location = (0, -40, 0)
        o = F.Figure(cid); L.stand(o, 0, -.4, 30, 3.55 - o.head_z); o.show_face("smile")
        for i, (el, sh, hd) in enumerate(((0, 0, 0), (45, 20, 35), (90, 30, 70), (125, 45, -70))):
            for s in "LR": o.arms[s].rotation_euler = (rad(-sh), 0, 0); o.elbows[s].rotation_euler = (rad(-el), 0, 0)
            o.head.rotation_euler = (0, 0, rad(hd)); shot(f"{out}/M_{cid}_{i}.png")
else:
    for sh in ("F1", "F2", "F3"):
        cam, S = scene(1920, 24); L.SHOTS[sh](S, cam); bpy.context.scene.render.use_persistent_data = True
        print("TIMING", sh, "first %.1f s, next %.1f s" % (shot(f"{out}/tt.png"), shot(f"{out}/tt.png")), flush=True)
