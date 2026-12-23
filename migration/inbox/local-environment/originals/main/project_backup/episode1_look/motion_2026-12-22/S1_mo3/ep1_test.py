"""ep1_test.py OUT.blend clip1..clip9 (clip4_bag, clip4_glance) : the clips in the restaurant, vertical 9:16, to check the acting (the studio puts the episode together)"""
import sys, os, math
import clip_f1 as K
import bpy
from mathutils import Vector as V, Matrix
import set_kit as SK, props_kit as PK, act_kit as A, move_kit as M, shots as S, ep1_moves as EP
out, nm = sys.argv[1:3]; cam, tgt = K.stage((1080, 1920)); Z = SK.TABLE_Z; r = math.radians; SIZE = dict(GIRL=.86, GRANDPA=.935)


def fig(c, mark, table=None, name=None, turn=0, move=(0, 0)):
    f = S.FE.Figure(name or c, cid=c); f.root.scale = (SIZE.get(c, 1.),) * 3; m = dict(mark); m["rot"] = m["rot"] + turn; m["pos"] = (m["pos"][0] + move[0], m["pos"][1] + move[1], m["pos"][2]); A.place(f, m, table=table)
    if m.get("seated"): f.sit(84, 4, knee=True)
    A.upd(); return f


def head(f): A.upd(); return f.head.matrix_world @ V((0, -f.hd / 2, f.CH + f.hh * .5))


def view(loc, aim, lens, at, stop=.75, key=500, off=3.5, fill=640, world=.36, clear=()):
    """approved light (hero3): key, fill and rim on the head and nothing else strong; soft depth of field"""
    loc, at = V(loc), V(at); cam.location = loc; tgt.location = aim; cam.data.lens = lens; cam.data.shift_y = 0; d = cam.data.dof; d.use_dof = True; d.focus_object = None; d.focus_distance = max(.1, (at - loc).dot((V(aim) - loc).normalized())); d.aperture_fstop = stop
    S.R.light_rig(loc, at + V((0, 0, -.6)), key=key, key_off=off, fill=fill); w = bpy.context.scene.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (.62, .42, .28, 1); w.inputs[1].default_value = world
    for o in bpy.context.scene.objects:
        if o.type != "LIGHT": continue
        o.visible_camera = False
        if o.name.startswith("down"): near = (o.matrix_world.translation.xy - at.xy).length < 4.5; o.data.energy *= .28 if near else .5; o.data.spot_size = r(150); o.data.spot_blend = 1
        elif o.name.startswith(("booth_pool", "sun")): o.data.energy *= .12
    print("hidden for a clear view:", SK.clear_view(R, [loc], [at, *clear]))


def room(mood, focus): return SK.restaurant(mood, focus=focus, layout="booth4", ceil=7.0)
def unlay(): t = R["tables"]["hero"].get("laid"); [setattr(o, "hide_render", True) for o in ([t, *t.children_recursive] if t else [])]
def desk(leo, ink, side, book=True):
    """notebook, pencil, textbook, cup: the table of the approved still"""
    TB = R["tables"]["hero"]; unlay(); nb = PK.get("notebook", ink=ink); nb.scale = (.86,) * 3; pc = PK.get("pen", kind="pencil"); M.study(leo, lambda: A.pose(leo, "write", prop=pc, page=nb, table=TB["obj"], target=None, hunch=10, side=side), [pc]); A.upd(); tb = None
    if book: tb = PK.get("textbook", loc=(1.22, .05, Z + .003), rot=168); tb.scale = (.80,) * 3
    PK.get("cup", loc=(-.98, -.10, Z + .003), s=.8); return nb, tb, pc


n = dict(clip1=132, clip2=180, clip3=156, clip3_mom=156, clip4_bag=66, clip4_glance=66, clip5=168, clip6=192, clip7=180, clip8=132, clip9=108)[nm]
if nm in ("clip1", "clip2", "clip7", "clip9"):
    R = room("evening" if nm in ("clip1", "clip2") else "closed", "booth4_leo"); mk = R["marks"]; TB = R["tables"]["hero"]; leo = fig("TEEN", mk["booth4_leo"], TB["obj"], turn=12 if nm == "clip9" else -16, move=(-.12 if nm == "clip9" else .12, -.10)); h = head(leo)
    ink0 = dict(clip1=.34, clip2=.20, clip7=.93, clip9=1.)[nm]; side = "L" if nm == "clip7" else "R"; nb, tb, pc = desk(leo, ink0, side); A.upd()
    if nm == "clip2": q = V(PK.props_desk.ink_pos(nb, .2) if hasattr(PK, "props_desk") else EP.K.ink_pos(nb, .2)); view((h.x - 3.3, h.y - .5, 5.0), (q.x - .25, q.y + .25, q.z + .55), 42, q, 1.2)
    elif nm == "clip9": view((2.5, -7.6, 4.0), (.55, 2.2, 3.55), 46, h, world=.30, clear=[(1.18, 4.0, 3.2)])
    else: view((-.95, -7.7, 4.05), (.36, 2.2, 3.62), 46, h, world=.36 if nm == "clip1" else .30)
    if nm == "clip1": s = EP.clip1(leo, pc, nb, tb, TB["obj"])
    elif nm == "clip2": s = EP.clip2(leo, pc, nb, TB["obj"], v=(.20, .42))
    elif nm == "clip7": s = EP.clip7(leo, pc, nb, TB["obj"], V(R["pennant"].location) + V((2.4, -.6, -.1)))
    else:
        sp = V(R["spots"]["sign"]); g = PK.get("note"); g.location = sp + V((0, -.045, -.43)); g.rotation_euler.y = r(-2.5); PX = M.study(leo, lambda: A.pose(leo, "write", prop=pc, page=nb, keep=True, table=TB["obj"], target=EP.K.ink_pos(nb, .45), hunch=8), [pc]); s = EP.clip9(leo); M.move(leo, "lean", -9, 8, .1); M.pose_to(leo, PX, -1); M.take(leo, pc, -1, PX)
elif nm.startswith("clip3"):
    import cast_kit as CK; R = room("rush", "door_line_1" if nm == "clip3" else "counter_staff"); mk = R["marks"]; d = V(mk["door_in"]["pos"]); p = V(mk["counter_staff"]["pos"]); leo = V((*mk["booth4_leo"]["pos"][:2], 3.3)); mom = fig("MOM", mk["counter_staff"]); C, line = [], []
    c0, at = V((-4.0, 1.6, 4.0)), V((-6.4, -9.3, 2.85)); fw = V((at.x - c0.x, at.y - c0.y, 0)).normalized(); rt = V((fw.y, -fw.x, 0))      # end places = the approved customer picture
    for i, (k, u, v, turn) in enumerate(((3, -.70, -1.1, 14), (5, .80, -1.2, -12), (4, -2.30, .05, 20), (1, 1.80, 0., -20), (2, -.42, 2.9, 4))):
        q = V(mk["door_line_1"]["pos"]) + V((.1, -.8, 0)) + rt * u + fw * v; f = CK.make(f"customer{k}"); f.name = f"CUST{k}"; A.place(f, dict(pos=(d.x + (.25, -.2, .1, -.1, 0)[i], d.y - .2 - 1.05 * i, 0), rot=180)); C.append(f); line.append(dict(pos=(q.x, q.y, 0), rot=180 - math.degrees(math.atan2(-fw.x, -fw.y)) + turn))
    print("door", d, "line", [tuple(round(x, 1) for x in q["pos"]) + (round(q["rot"]),) for q in line])
    if nm == "clip3_mom": view((p.x + 7.0, p.y - 3.4, 3.7), (p.x + .3, p.y + .1, 3.1), 46, p + V((0, 0, 3.4)), clear=[(p.x + .3, p.y, 5.)])
    else: view(c0, at, 38, V(line[0]["pos"]) + V((0, 0, 3.)), 1.1, key=370, fill=560)
    ph = R.get("phone") or {}; s = EP.clip3(mom, leo, C, line, R["doors"]["street"], ph.get("obj"), ph.get("handset"))
elif nm.startswith("clip4"):
    R = room("rush", "counter_staff"); mk = R["marks"]; a, b = V(mk["counter_staff"]["pos"]), V(mk["counter_customer"]["pos"]); leo = fig("TEEN", mk["counter_staff"], turn=-14)
    if nm == "clip4_bag": import cast_kit as CK; cu = CK.make("customer1"); cu.name = "CUST1"; A.place(cu, dict(mk["counter_customer"], rot=mk["counter_customer"]["rot"] + 12)); bag = PK.get("takeout_bag"); view((b.x - 1.6, b.y - 6.4, 4.2), ((a.x + b.x) / 2 - .1, a.y, 2.95), 42, head(leo), 1.1, clear=[head(cu), (a.x + .6, a.y, 5.0), (b.x, b.y, 5.0)]); s = EP.clip4_bag(leo, cu, bag)
    else: bag = PK.get("takeout_bag"); view((a.x + 6.6, a.y - 3.2, 3.8), (a.x + .1, a.y + .32, 3.05), 47, head(leo), clear=[(a.x + .3, a.y + .1, 4.9)]); PX = M.study(leo, lambda: A.hold(leo, bag, "R", "chest"), [bag]); s = EP.clip4_glance(leo, V((*mk["booth4_leo"]["pos"][:2], 2.))); M.pose_to(leo, PX, -1); M.take(leo, bag, -1, PX)
elif nm == "clip5":
    R = room("rush", "counter_phone"); mk = R["marks"]; a = V(mk["counter_phone"]["pos"]); leo = fig("TEEN", mk["counter_phone"], turn=-12); sp = V(R["spots"]["printer"]); pr = PK.get("receipt_printer", loc=sp, rot=90, length=3., drop=sp.z, edge=.50); hs = PK.get("handset"); view((a.x + 7.0, a.y + .5, 3.9), (a.x + .4, a.y + .35, 3.0), 46, head(leo), 1.1, clear=[(a.x + .5, a.y + .3, 4.7), (a.x + .5, a.y + .9, 5.2)]); s = EP.clip5(leo, hs, pr, sp + V((.6, 0, .2)))
elif nm == "clip6":
    R = room("closed", "booth4_leo"); mk = R["marks"]; TB = R["tables"]["hero"]; leo = fig("TEEN", mk["booth4_leo"], TB["obj"], turn=-10); nb, tb, pc = desk(leo, .8, "R", False); g = fig("GRANDMA", mk["booth4_side"], turn=38, move=(-.50, .85)); y = fig("GIRL", mk["booth4_left"], TB["obj"], turn=-48, move=(.42, .30)); pl = PK.get("plate", food="bao", loc=(1.38, .22, Z + .003)); pl.scale = (.8,) * 3; pc.location = (-.35, -.95, Z + .05); pc.rotation_euler = (r(90), 0, r(60)); t = PK.get("spelling_test"); view((-.15, -8.9, 4.3), (.10, 1.8, 3.25), 42, head(leo), 1.1, clear=[head(g), head(y)], world=.30); s = EP.clip6(leo, g, y, pl, t, (-.42, -.32, 0), Z)
else:
    R = room("closed", "booth4_wall"); mk = R["marks"]; m = mk["booth4_wall"]; q = V(m["pos"]); w = V(R["spots"]["sign"]); st = (q.x + 1.05, q.y - .55); gp = fig("GRANDPA", dict(pos=(*st, 0), rot=-110, seated=False)); sign = PK.get("note"); cup = PK.get("cup"); wall = Matrix.LocRotScale(w + V((0, -.045, -.43)), Matrix.Rotation(r(-2.5), 3, "Y").to_quaternion(), V((1, 1, 1)))
    view((q.x - 1.5, q.y - 9.0, 4.6), (q.x - .95, q.y, 3.5), 46, (q.x, q.y - .5, 3.4), 1., world=.30, clear=[w]); s = EP.clip8(gp, sign, cup, wall, st, (q.x, q.y), m["rot"], -14, "R")
print("SOUNDS", s); K.finish(out, n); assert M.save(out) == 0; M.check(n, 24, res=(1080, 1920))
