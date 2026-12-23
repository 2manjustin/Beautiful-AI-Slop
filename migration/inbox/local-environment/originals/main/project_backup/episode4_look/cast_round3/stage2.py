"""stage2.py VIEW : our people in the real restaurant (room and places are only read) -> blend/r_VIEW.blend. Builds with the light of the shot, for skin and form"""
import sys, os
sys.dont_write_bytecode = True; H0 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H0, H0 + "/kit", H0 + "/kit/skill/scripts", os.path.normpath(H0 + "/../places")]
from kit_env import *; import numpy as np, props_kit as K, act_kit as A, set_kit as SK; H = H0; K.OUT = H + "/tex"
import places_ep4 as PL; PL.TX = H + "/tex"; import cast_ep4 as C4
V = lambda *a: Vector(a); w = sys.argv[1]; cam, tgt = start((1080, 1920)); sc = bpy.context.scene; fo = bpy.data.objects.new("focus", None); sc.collection.objects.link(fo)
def shoot(c, at, lens, focus, fst=1.4): cam.location = c; tgt.location = at; cam.data.lens = lens; cam.data.shift_y = 0; fo.location = focus; d = cam.data.dof; d.use_dof = True; d.focus_object = fo; d.aperture_fstop = fst
def fam(cid): f = FE.Figure(cid, cid=cid); return f
def hd(f): A.upd(); return f.head.matrix_world @ V(0, -f.hd / 2, f.CH + f.hh * .5)
def leg0(f): [setattr(o, "visible_camera", False) for q in f.legs.values() for o in [q, *q.children_recursive]]
PL.night_windows(); S = SK.restaurant(mood="evening", focus=(10.5, .8) if w in ("clip2", "scoopr", "scoopa", "scoopz", "holdr") else "booth4_leo"); MK, TB = S["marks"], S["tables"]; T = TB["hero"]["obj"]; heads = {}; keep = ()
if w == "clip2":
    B = PL.booth_two(S); T2 = TB["e2"]["obj"]
    for n, k in (("mum4", "parent_a"), ("dad4", "parent_b")): heads[n] = hd(PL.phone_parent(S, C4, A, n, B["marks"][k])["f"])
    m = B["marks"]["highchair"]; ch = C4.highchair(m["pos"], m["rot"]); b = C4.baby(); C4.sit_baby(b, ch); C4.scream(b); heads["baby"] = hd(b); c = B["cam"]; rg = "booth_two"; shoot(V(*c["eye"]), V(*c["at"]), c["lens"], heads["baby"])
elif w in ("scoopr", "scoopa", "scoopz", "holdr"):
    B = PL.booth_two(S); m = B["marks"]["highchair"]; ch = C4.highchair(m["pos"], m["rot"]); b = C4.baby(); f = fam("TEEN"); C4.show(f, "serene")
    if w[:5] == "scoop": print("hold", C4.scoop(f, b, ch, dict(scoopr=1., scoopa=0., scoopz=2.)[w])); c = (V(4.0, -7.0, 3.9), V(8.0, .7, 2.85), 36)
    else: A.place(f, dict(pos=(4.6, -.6), rot=-90)); print("hold", C4.hold_out(f, b)); c = (V(3.6, -9.4, 4.0), V(3.6, -.6, 3.0), 36)
    heads["leo"], heads["baby"] = hd(f), hd(b); rg = "booth_four"; shoot(*c, heads["leo"], 2)
elif w == "angry":
    f0 = fam("TEEN"); A.place(f0, dict(MK["booth4_leo"], rot=-8), table=T); A.pose(f0, "arms_on_table", table=T); C4.show(f0, "stare"if 0 else "flat"); leg0(f0)
    L = [("angry1", -2.45, -1.15, 70, "shouting"), ("angry2", 2.75, -.75, -60, "shouting"), ("angry3", 3.0, 1.0, -78, "angry")]
    for n, x, y, r, e in L: f = C4.make(n); A.place(f, dict(pos=(x, y), rot=r)); [A.hang(f, A.M(f), s) for s in "RL"]; f.show(e); A.look_at(f, hd(f0), body_=0); heads[n] = hd(f)
    heads["leo"] = hd(f0); rg = "booth_four"; shoot(V(.1, -11.6, 4.5), V(.3, 1.2, 3.2), 34, heads["leo"], 5)
elif w in ("cust1", "cust2", "cust3", "clap"):
    n, e = dict(cust1=("angry1", "shouting"), cust2=("angry2", "shouting"), cust3=("angry3", "angry"), clap=("clapper", "proud"))[w]; f = C4.make(n); A.place(f, dict(pos=(3.2, -2.2), rot=-22)); f.show(e)
    if w == "clap": C4.slow_clap(f, .5)
    elif w == "cust3": p = C4.review_phone(); A.pose(f, "show", prop=p, to=(1.5, -30, 3))
    else: A.pose(f, "point", side="L" if w == "cust1" else "R", target=(-1.6, 1.8, 3.2) if w == "cust1" else (6.0, 1., 2.6))
    heads[n] = hd(f); rg = "booth_four"; shoot(V(1.9, -9.4, 4.1), V(3.15, -2.2, 3.35), 46, heads[n], 2)
elif w in ("clip3", "clip8"):
    f0 = fam("TEEN"); A.place(f0, dict(MK["booth4_leo"], rot=-2), table=T); A.pose(f0, "arms_on_table", table=T) if w == "clip8" else C4.hands_up(f0, T); C4.show(f0, "snap" if w == "clip3" else "satisfied"); leg0(f0); heads["leo"] = hd(f0); print("check leo", A.check(f0, [], T))
    fur = {k: A.Solid([o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o.name.startswith(k)]) for k in ("hero_", "table_hero", "chair_4", "table_table4")}; al = lambda g: np.concatenate([A._co(o)[0] for o in A.meshes(g)]); P_ = {}
    for n, x, y, r, e in (("angry1", -1.75, -3.7, 14, "shouting"), ("angry2", 3.55, -2.4, -28, "shouting"), ("angry3", -2.8, -2.45, 24, "angry")):
        f = C4.make(n); A.place(f, dict(pos=(x, y), rot=r)); [A.hang(f, A.M(f), s) for s in "RL"]; f.show(e if w == "clip3" else "stunned")
        if w == "clip3" and n == "angry1": print("point", A.pose(f, "point", side="R", target=V(9.3, -2.6, 2.6), stretch=.86))
        heads[n] = hd(f); q = al(f); print("hold", n, A.check(f), "furniture", {k: round(v.depth(q)[0], 3) for k, v in fur.items()}, "others", {k: round(A.Solid(A.meshes(g)).depth(q)[0], 3) for k, g in P_.items()}); P_[n] = f
    for o in bpy.data.objects:      # tables between the camera and the group: their cups and napkins would hang in the air once the table top is hidden
        if o.type == "MESH" and o.name.startswith(("laid_", "table_", "chair_")) and -13.9 < (o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)).y < -5: o.hide_render = True
    rg = "booth_four"; shoot(V(.3, -13.9, 5.6), V(.3, .0, 2.9), 28, heads["leo"], 8)
elif w == "clip1c":
    f = fam("TEEN"); A.place(f, dict(MK["booth4_leo"], rot=-4), table=T); bk = C4.physics_book("PHYS", s=.8); print("hold read", C4.read_up(f, bk, T)); C4.show(f, "focused", gaze=(0, -1)); leg0(f); heads["leo"] = hd(f); cup = K.get("cup", id="CUP1", s=.8); cup.location = (1.62, -.10, A.table_z(T) + .002); print("check", A.check(f, [], T)); rg = "booth_four"; shoot(V(-.35, -6.6, 4.5), V(.42, 1.4, 3.35), 40, heads["leo"], 4)
elif w == "yale":
    f = fam("TEEN"); A.place(f, dict(pos=(3.2, -2.2), rot=-12)); C4.show(f, "for_yale"); heads["leo"] = h = hd(f); rg = "booth_four"; shoot(h + V(-.8, -6, .1), h + V(0, 0, -.2), 50, h, 4)
elif w.startswith("sk_"):      # everybody at the same spot in the same light, for skin levels
    n = w[3:]; f = fam("TEEN") if n == "leo" else C4.baby() if n == "baby" else C4.make(n); A.place(f, dict(pos=(3.2, -2.2), rot=-12)); f.root.location.z = 2.3 if n == "baby" else 0; C4.show(f, "flat") if n == "leo" else None if n == "baby" else (f.show("angry"), [A.hang(f, A.M(f), s) for s in "RL"])
    A.upd(); heads[n] = hd(f); rg = "booth_four"; h = heads[n]; shoot(V(1.9, -9.4, h.z + .2), h + V(0, 0, -.5), 62, h, 2.8)
elif w == "clip1":
    f = fam("TEEN"); A.place(f, dict(MK["booth4_leo"], rot=-4), table=T); bk = C4.physics_book("PHYS", s=.8); print("hold study", C4.study(f, bk, T)); C4.show(f, "focused", gaze=(0, -1)); leg0(f); cup = K.get("cup", id="CUP1", s=.8); cup.location = (1.30, -.62, A.table_z(T) + .002); heads["leo"] = hd(f); rg = "booth_four"; shoot(V(-.55, -5.6, 5.0), V(.42, 1.6, 3.15), 40, heads["leo"], 2.8)
elif w in ("eye", "calm"):
    f = fam("TEEN"); A.place(f, dict(MK["booth4_leo"], rot=-4), table=T); C4.show(f, "twitch" if w == "eye" else "serene"); A.pose(f, "arms_on_table", table=T); leg0(f); heads["leo"] = h = hd(f); rg = "booth_four"; shoot(h + V(-.25, -4.4, .15), h + V(0, 0, -.12), 48, h, 4)
elif w == "clip9":
    f = fam("TEEN"); A.place(f, dict(MK["booth4_leo"], pos=(MK["booth4_leo"]["pos"][0] - .35, *MK["booth4_leo"]["pos"][1:]), rot=4), table=T); bk = C4.physics_book("PHYS", s=.8); g = fam("GRANDPA"); m = dict(MK["booth4_side"]); g.root.rotation_euler = (0, 0, 0); print("mark", m); print("hold study", C4.study(f, bk, T)); C4.show(f, "flat"); leg0(f)
    A.place(g, dict(pos=(3.22, .12), rot=-64), table=T); z = A.table_z(T); q = g.root.matrix_world; cup = K.get("cup", id="CUP9", s=.8); p = q @ V(.0, -2.08, 0); cup.location = (p.x, p.y, z + .002); print("hold slide", tuple(cup.location), C4.tea_slide(g, cup, T, tuple(cup.location), 1., None, lean=8, rest=False)); C4.nod(g, .4); C4.show(g, "proud"); print("check", A.check(g, [cup], T)); L_ = A.meshes(f); print("check gap Leo-Grandpa", round(A.Solid(L_).gap(np.concatenate([A._co(o)[0] for o in A.meshes(g)] + [A.hand_pts(g, s) for s in "RL"] + [A.fore_pts(g, s, 0) for s in "RL"])), 3)); print("check Grandpa in Leo", round(max(A.Solid(A.meshes(f)).depth(np.concatenate([A.hand_pts(g, s), A.fore_pts(g, s)]))[0] for s in "RL"), 3), "in the book", round(max(A.Solid(A.meshes(bk)).depth(A._co(o)[0])[0] for o in A.meshes(cup)), 3)); heads["leo"], heads["grandpa"] = hd(f), hd(g); rg = "booth_four"; shoot(V(.75, -8.9, 4.7), V(1.15, 1.4, 3.2), 37, heads["grandpa"], 5)
eye = cam.location.copy(); mid = sum(heads.values(), V(0, 0, 0)) / len(heads); SK.light(S, eye, mid, **{k: v * float(os.environ.get('LF', 1)) for k, v in PL.rig(S, rg).items()}); print("hidden", SK.clear_view(S, [eye], list(heads.values()), near=1.4, keep=keep))
# exact skin pixels: a ray through every 8th pixel of a 1080 x 1920 picture, kept where it lands on a head or hand
A.upd(); import json; dg = bpy.context.evaluated_depsgraph_get(); fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]; o0 = cam.matrix_world.translation; J = {}; tr, br, bl, tl = fr
for yy in range(4, 1920, 8):
    for xx in range(4, 1080, 8):
        p = tl + (tr - tl) * (xx / 1080) + (bl - tl) * (yy / 1920); d = (p - o0).normalized(); s0 = o0
        for _ in range(12):
            ok, loc, nn, ix, ob, mw = sc.ray_cast(dg, s0, d)
            if not ok or not (ob.hide_render or not ob.visible_camera): break
            s0 = loc + d * .002
        if ok:
            q = ob.name.split("_"); k = "face" if any(v in ob.name for v in ("_headm", "_shown", "_face", "_fc")) else "hand" if any(v in ob.name for v in ("_mitt", "_slab", "_flat", "_arch", "_cup", "_point")) and ob.parent and "_hand" in ob.parent.name else None
            if k: J.setdefault(q[0] + " " + k, []).append((xx, yy))
json.dump(J, open(f"{H}/out/skin_{w}.json", "w")); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{H}/blend/{w}.blend", compress=True); print("saved", w, {k: len(v) for k, v in J.items()})
