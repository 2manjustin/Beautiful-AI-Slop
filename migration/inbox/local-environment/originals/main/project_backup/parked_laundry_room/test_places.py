"""python test_places.py names|all [WxH] : test cameras -> work/p_<name>.blend (packed)"""
import sys, os, time, math
import places_kit as PK
import bpy
from mathutils import Vector
from places_kit import E, FS, R, K
import figure_e as FE
rad = math.radians; FIG = {}
def put(id_, mark, S, ex="smile", turn=0, arms=((4, 14), (4, 14))):
    q = S["marks"][mark]; f = FE.Figure(id_, cid=id_); x, y, z = q["pos"]; f.root.rotation_euler = (0, 0, rad(q["rot"] + turn)); f.root.location = (x, y, z + .28 - f.hips_z if q["seated"] else 0); f.expr(ex)
    for s, a in zip("LR", arms):
        if q["seated"]: f.legs[s].rotation_euler = (rad(-88), 0, 0); a = (28, 62)
        f.arms[s].rotation_euler = (rad(-a[0]), 0, 0); f.elbows[s].rotation_euler = (rad(-a[1]), 0, 0)
    FIG[id_] = f; return f
A, B = "MOM", "TEEN"
def bask(S, n=(1, 2, 3)):
    for i in n: x, y, z = S["spots"][f"basket_{i}"]; PK.basket(f"bk{i}", ("#4F8A86", "#C9573A", "#D79A32")[i - 1], None, (x + .1, y - .05, z), (4, -7, 10)[i - 1], .9, seed=i)
def opened(*n): return lambda S: [PK.open_door(S, f"dryer_{i}", 108) for i in n]
def both(*f): return lambda S: [g(S) for g in f]
V, H = "540x960", "960x540"
# mood, size, camera, target, lens, focus (None = first face, or point), cast, options, extra
T = {
 "v1_open": ("evening", V, (-.55, -10.6, 4.3), (-.55, 3, 2.75), 33, None, [(A, "open_left", "worried", 10, ((40, 40), (6, 16))), (B, "open_right", "smirk", 0)], {}, both(bask, opened(2))),
 "v2_oblique": ("evening", V, (-4.6, -8.6, 4.4), (1.0, 2.2, 2.7), 33, None, [(A, "dryer_1", "smile", -150), (B, "wait_right", "flat", -10)], {}, both(bask, opened(2))),
 "v3_sign": ("evening", V, (-.6, .0, 3.7), (5.4, .1, 3.55), 36, (5.3, .1, 4.2), [], {"queue": ("NIA", "CAL", None, None)}, None),
 "v4_table": ("evening", V, (-1.6, -4.4, 4.0), (4.2, .8, 3.3), 38, None, [(A, "table", "flat", -60)], {}, None),
 "v5_washers": ("evening", V, (2.6, -3.6, 4.1), (-4.0, -1.0, 3.1), 34, None, [(B, "washer_1", "open", 100)], {}, None),
 "v6_drum": ("evening", V, (1.0, -3.2, 2.7), (1.75, 2.0, 1.75), 42, (1.7, 1.9, 1.7), [], {}, None),
 "v7_bench": ("evening", V, (.6, 3.0, 4.0), (1.6, -5.6, 2.9), 36, None, [(A, "bench_1", "smile", 0), (B, "bench_2", "sad", 0)], {}, None),
 "v8_night": ("night", V, (-3.6, -7.6, 4.0), (1.6, 2.2, 2.9), 36, None, [(A, "dryer_3_left", "sad", 150)], {}, None),
 "v9_day": ("day", V, (3.2, -9.2, 4.4), (-1.2, 2.5, 2.9), 34, None, [(A, "dryer_2", "smile", -160), (B, "wait_left", "grin", 0)], {}, opened(1)),
 "h1_wide": ("evening", H, (-3.9, -7.6, 4.2), (1.4, 1.6, 2.9), 27, None, [(A, "table_front", "smile", 0), (B, "dryer_1_right", "flat", 170)], {}, both(bask, opened(2))),
 "h2_two": ("evening", H, (.4, -6.6, 3.9), (.6, 3, 3.5), 40, None, [(A, "wait_left", "smile", 20), (B, "wait_right", "worried", -10)], {}, None),
 "h3_door": ("evening", H, (3.0, 2.0, 4.2), (-3.6, -6.0, 3.1), 30, None, [(B, "door_hall", "shock", 30)], {}, lambda S: PK.open_door(S, "hall", 70)),
}
def look(cam, tgt, loc, at, lens, foc, f=1.0):
    cam.location = loc; tgt.location = at; cam.data.lens = lens; o = bpy.data.objects.new("focus", None); o.location = foc; bpy.context.scene.collection.objects.link(o); d = cam.data.dof; d.use_dof = True; d.focus_object = o; d.aperture_fstop = f
def scene(nm, save=True):
    t0 = time.time(); mood, res, c, a, lens, foc, cast, opt, extra = T[nm]; w, h = map(int, res.split("x")); cam, tgt = E.reset_scene((w, h), engine="CYCLES", samples=32); FS.reset(); FIG.clear(); sc = bpy.context.scene; sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = 0; cy = sc.cycles
    cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transparent_max_bounces = 6; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.denoiser = "OPENIMAGEDENOISE"; cy.sample_clamp_indirect = 4
    S = PK.laundry_room(mood, **opt); t1 = time.time()
    for q in cast: put(q[0], q[1], S, *q[2:])
    if extra: extra(S)
    bpy.context.view_layer.update(); heads = [f.face.matrix_world.translation.copy() for f in FIG.values()] or [Vector(foc)]; look(cam, tgt, c, a, lens, foc or heads[0]); m = sum(heads, Vector()) / len(heads); k = {"evening": 1.0, "day": 1.1, "night": .42}[mood]
    R.light_rig(c, m, key=560 * k, fill=600 * k, rim=250 * k); print(nm, "hidden", PK.clear_view(S, [c], heads))
    if save: fn = os.path.join(PK.H, "work", f"p_{nm}.blend"); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=fn, compress=False); print(nm, f"set {t1 - t0:.0f}s total {time.time() - t0:.0f}s lights", sum(o.type == "LIGHT" and not o.hide_render for o in sc.objects), "objs", len(sc.objects), "MB", os.path.getsize(fn) >> 20, flush=True)
    return S, cam, tgt
if __name__ == "__main__":
    for n in (T if sys.argv[1] == "all" else sys.argv[1].split(",")): scene(n)
