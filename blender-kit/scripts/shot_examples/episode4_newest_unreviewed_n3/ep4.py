"""ep4.py VIEW[,VIEW] : stills of Episode 4 -> work/VIEW.blend, work/skin_VIEW.json. Cast and places are read live from ../cast and ../places; the kit is a private copy (kit/)"""
import sys, os, json
sys.dont_write_bytecode = True; HS = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); E4_ = "C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/E4"; SH = E4_ + "/shots"; sys.path[:0] = [SH + "/kit", SH + "/kit/skill/scripts", E4_ + "/cast", E4_ + "/places"]
from kit_env import *; import numpy as np, props_kit as K, act_kit as A, set_kit as SK
from mathutils import Matrix; from mathutils.bvhtree import BVHTree
K.OUT = HS + "/tex"; import places_ep4 as PL; PL.TX = HS + "/tex"; import cast_ep4 as C4; C4.TEX = HS + "/tex"
V = lambda *a: Vector(a); W_, H_ = 1080, 1920; X = {}
def shoot(c, at, lens, focus, fst=1.4):
    cam, tgt, fo = X["cam"], X["tgt"], X["fo"]; cam.location = c; tgt.location = at; cam.data.lens = lens; cam.data.shift_y = 0; fo.location = focus; d = cam.data.dof; d.use_dof = True; d.focus_object = fo; d.aperture_fstop = fst
def fam(cid): return FE.Figure(cid, cid=cid)
def hd(f): A.upd(); return f.head.matrix_world @ V(0, -f.hd / 2, f.CH + f.hh * .5)
def leg0(f): [setattr(o, "visible_camera", False) for q in f.legs.values() for o in [q, *q.children_recursive]]
def pick(*n): return [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o.name.startswith(n)]
def ms(roots): return [o for r in roots for o in [r, *r.children_recursive] if o.type in ("MESH",) and not o.hide_render]
def tree(objs):
    V_, F_ = [], []; dg = bpy.context.evaluated_depsgraph_get()
    for o in objs: e = o.evaluated_get(dg); me = e.to_mesh(); n = len(V_); V_ += [o.matrix_world @ v.co for v in me.vertices]; F_ += [tuple(i + n for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(V_, F_) if F_ else None
def cuts(name, a, b):
    """do two groups of meshes cut into each other? prints the parts"""
    A.upd(); Tb = [(o, tree([o])) for o in b]; out = []
    for o in a:
        t = tree([o])
        for p, u in Tb:
            if t and u: n = len(t.overlap(u)); n and out.append((o.name, p.name, n))
    print("CUT", name, "none" if not out else out[:12]); return out
def px(P):
    from bpy_extras.object_utils import world_to_camera_view as w; sc = bpy.context.scene; Q = [w(sc, X["cam"], Vector(p)) for p in P]; return [(q.x * W_, (1 - q.y) * H_, q.z) for q in Q]
def box(objs): A.upd(); P = px([o.matrix_world @ Vector(c) for o in objs if not o.hide_render for c in o.bound_box]); return [int(min(p[0] for p in P)), int(min(p[1] for p in P)), int(max(p[0] for p in P)), int(max(p[1] for p in P))]
def hands(f): return {s: [o for o in ms([f.props["hand" + s]])] for s in "RL"}
def body(f): return [o for o in ms([f.root]) if not any(o in h for h in hands(f).values())]
def arms_(f): return [o for s in "RL" for o in ms([f.arms[s]])]
def report(P, props=(), table=None):
    """P = dict name -> figure"""
    for n, f in P.items():
        print("HEAD", n, box(ms([f.head])), "HANDS", {s: box(h) for s, h in hands(f).items() if h}, "check", A.check(f, list(props), table))
    k = list(P)
    for i, a in enumerate(k):
        for b in k[i + 1:]: cuts(f"{a}-{b}", ms([P[a].root]), ms([P[b].root]))
def room(foc="booth4_leo"): PL.night_windows(); S = X["S"] = SK.restaurant(mood="evening", focus=foc); return S, S["marks"], S["tables"], S["tables"]["hero"]["obj"]
def booth4(rot=-4, dx=0): S, MK, TB, T = room(); f = fam("TEEN"); m = MK["booth4_leo"]; A.place(f, dict(m, pos=(m["pos"][0] + dx, *m["pos"][1:]), rot=rot), table=T); return S, MK, TB, T, f
def cup4(n, x, y, T, s=.8): c = K.get("cup", id=n, s=s); c.location = (x, y, A.table_z(T) + .002); return c

def over_edge(f, bk):      # the palms lap over the front edges of the book instead of ending beside it
    B_ = A.Solid(A.meshes(bk))
    for s, q in (("R", 1), ("L", -1)):
        h = f.props["hand" + s]; M0 = h.matrix_world.copy(); X3 = f.torso.matrix_world.to_3x3()
        for i in range(26):
            f.reach(s, M0.translation + X3 @ V(-q * .20, -.03 * i, 0), X3 @ V(q * .7, .2, -.8)); A.upd(); Mw = M0.copy(); Mw.translation = h.matrix_world.translation; h.matrix_world = Mw; A.upd(); d = B_.depth(A.hand_pts(f, s))[0]
            if d < .003: break
        print("hold over edge", s, i, round(d, 4), "gap", round(B_.gap(A.hand_pts(f, s)), 3))
def v1():
    S, MK, TB, T, f = booth4(-4); bk = C4.physics_book("PHYS", s=.8); print("hold", C4.read_up(f, bk, T)); over_edge(f, bk); F1 = C4.CF.TB.FACE["TEEN"]; F1["ey"] -= float(os.environ.get("ED", 5)); fo = [d for d in vars(C4.CF).values() if isinstance(d, dict) and isinstance(d.get("focused"), dict)][0]["focused"]; old = dict(fo); fo.update(eye=None, lid=0, browup=-.6, mouth="flat"); sharp(f, "focused", 2); fo.update(old); F1["ey"] += float(os.environ.get("ED", 5)); f.head.rotation_euler.x += rad(3); A.upd(); leg0(f)
    c = cup4("CUP1", 1.50, -.30, T); c.location.z += .10; c.rotation_euler = (rad(4), rad(-10), 0)
    pn = K.get("pen", id="PEN1", kind="pencil", col="#D9A02C"); K.lay(pn, V(-.75, -.72, A.table_z(T) + .06), 64)
    W = PL.waves((6.9, 2.80, 3.7), (-6, 2.80, 3.7), n=4, every=.105, spread=36, thick=.10); PL.waves_at(W, .545); X["W"] = W
    shoot(V(.10, -7.6, 4.45), V(.76, 1.4, 2.92), 40, hd(f), 4); 
    def chk():
        cuts("cup-table", ms([c]), ms([T])); cuts("cup-leo", ms([c]), ms([f.root])); cuts("pencil-table/book", ms([pn]), ms([T]) + ms([bk])); cuts("rings-column/pennant/leo/lanterns", pick("wave"), pick("column", "pennant", "hero_back", "lantern", "div") + ms([f.root])); cuts("book-table", ms([bk]), ms([T])); print("RINGS", [(o.name, box([o])) for o in pick("wave") if 0], "pennant", box(pick("pennant")), "cup", box(ms([c])), "book", box(ms([bk])))
    return dict(leo=f), "booth_four", .90, [c, bk], T, chk

def v2():
    S, MK, TB, T = room((10.5, .8)); B = PL.booth_two(S); T2 = TB["e2"]["obj"]; P = {}; ph = []
    for n, k in (("mum4", "parent_a"), ("dad4", "parent_b")): g = PL.phone_parent(S, C4, A, n, B["marks"][k]); P[n] = g["f"]; ph.append(g["phone"])
    m = B["marks"]["highchair"]; ch = C4.highchair(m["pos"], m["rot"]); b = C4.baby(); C4.sit_baby(b, ch); C4.scream(b); C4.buzz(b, .25, .0); P["baby"] = b; c = B["cam"]
    eye, at = V(3.3, .62, 4.8), V(11.0, .80, 3.02); shoot(eye, at, 39, hd(b), 1.6); [setattr(o, "hide_render", True) for o in pick("chair_4e")]
    A.upd(); F_ = [hdp for f in P.values() for hdp in px([f.head.matrix_world @ V(x * f.hw / 2, -f.hd / 2, f.CH + f.hh * z) for x in (-.9, -.5, 0, .5, .9) for z in (.12, .4, .7)])]; W = PL.waves(hd(b) + V(-.35, 0, -.1), eye + V(0, .1, -.45), "rings", n=3, every=.2, r0=.60, grow=.20, thick=.035); best = (0, 0, 0)
    for ev in [.08 + .02 * i for i in range(24)]:      # the moment at which no ring lies over anybody's face, one ring still close around the baby
        W["every"] = ev
        for i in range(8, 60):
            t = i / 72; PL.waves_at(W, t); A.upd(); d = 9e9; rr = []
            for q, _ in W["rings"]:
                for j, o in enumerate(q):
                    if not o.hide_render: Q = px([o.matrix_world @ Vector((k * math.cos(a_ / 12), 0, k * math.sin(a_ / 12))) for a_ in range(76) for k in ((1, .86)[j],)]); d = min(d, min(math.hypot(p[0] - u[0], p[1] - u[1]) for p in Q for u in F_)); rr.append(max(p[0] for p in Q) - min(p[0] for p in Q))
            rr.sort()
            if len(rr) >= 4 and 330 < rr[0] and rr[1] < 560 and rr[3] < 1950 and d > best[0]: best = (d, t, ev, [int(v) for v in rr])
    W["every"] = best[2]
    print("RINGS", best); PL.waves_at(W, best[1])
    def chk():
        for q in ph: cuts(f"phone {q.name}", ms([q]), [o for n in ("mum4", "dad4") for o in body(P[n])] + ms([T2])); print("PHONE", box(ms([q])))
        cuts("rings", pick("wave"), [o for f in P.values() for o in ms([f.root])] + ms([ch])); cuts("baby-chair", ms([b.root]), [o for o in ms([ch]) if not o.name.startswith("BABY")]); cuts("parents-table", ms([P["mum4"].root]) + ms([P["dad4"].root]), ms([T2])); cuts("parents-chair", ms([P["mum4"].root]) + ms([P["dad4"].root]), ms([ch]))
    return P, "booth_two", 1., ph, None, chk

def stand(n, x, y, r, e): f = C4.make(n); A.place(f, dict(pos=(x, y), rot=r)); [A.hang(f, A.M(f), s) for s in "RL"]; f.show(e); return f

def v3():
    S, MK, TB, T, f0 = booth4(-2, .18); C4.hands_up(f0, T); m = A.M(f0); A.arm(f0, "L", (m.px + .30 * m.L, -(m.fr + .22 * m.L), m.sz + .52 * m.L), (.25, -.10, 1), (0, 1, .1), (.9, .2, -.8), "mitt"); C4.show(f0, "snap"); leg0(f0); P = dict(leo=f0)
    a1 = P["c1"] = stand("angry1", float(os.environ.get("C1X", -.95)), float(os.environ.get("C1Y", -2.75)), 27, "shouting"); a2 = P["c2"] = stand("angry2", 3.18, .05, -28, "shouting"); a3 = P["c3"] = stand("angry3", float(os.environ.get("C3X", -2.10)), float(os.environ.get("C3Y", -.30)), float(os.environ.get("C3R", 48)), "angry"); a3.root.location.z = 1.345; A.upd()
    m = A.M(a1); print("point1", A.arm(a1, "L", (.02 * m.L, -(m.fr + .52 * m.L), m.sz - .20 * m.L), (-1, -.05, .12), (0, -.2, 1), (.8, .2, -1), "point")); a1.head.rotation_euler = (rad(-6), 0, rad(26)); a1.show("shouting", gaze=(.9, .3))
    m = A.M(a2); A.hang(a2, m, "R"); [setattr(o, "hide_render", True) for o in pick("chair_4s")]; print("point2", A.arm(a2, "L", (.02 * m.L, -(m.fr + .52 * m.L), m.sz - .20 * m.L), (-1, -.05, .12), (0, -.2, 1), (.8, .2, -1), "point")); a2.head.rotation_euler = (rad(2), 0, rad(-20)); a2.show("shouting", gaze=(-.8, 0))
    a3.head.rotation_euler = (rad(9), 0, rad(-42)); a3.show("angry", gaze=(.7, -.5))
    C4.hands_out(a1); C4.hands_out(a2)
    shoot(V(1.35, -11.0, 4.15), V(.42, .3, 3.0), 30, hd(f0), 6)
    def chk():
        fur = pick("hero_", "table_hero", "chair", "bench", "div", "column"); [cuts(n + "-furniture", ms([f.root]), fur) for n, f in P.items() if n != "leo"]; print("pennant", box(pick("pennant")))
    return P, "booth_four", .90, [], None, chk

def v4a():      # Customer 2
    S, MK, TB, T = room(); a = stand("angry2", 2.75, -1.9, -14, "shouting"); ph = K.get("phone", id="PHC2", case="#E9E2D2", s=1.15); A.pose(a, "phone_call", prop=ph, side="L"); A.upd(); h_ = a.props["handL"]; Mw = h_.matrix_world.copy(); o_ = a.torso.matrix_world.to_3x3() @ V(-1, -.25, 1.1) * float(os.environ.get("PO", .16)); a.reach("L", Mw.translation + o_, a.torso.matrix_world.to_3x3() @ V(-.6, .1, -1)); A.upd(); Mw.translation = h_.matrix_world.translation; h_.matrix_world = Mw; A.upd()
    m = A.M(a); q = a.root.matrix_world.to_3x3(); print("point", A.arm(a, "R", (m.px - .36 * m.L, -(m.fr + .38 * m.L), m.sz - .21 * m.L), (-.85, -.5, .12), (0, -.2, 1), (.8, .2, -1), "point"))
    a.show("shouting"); A.look_at(a, (.9, -8.6, 4.2), .9, body_=0); C4.hands_out(a); b = stand("angry1", .55, .95, 28, "angry") if 0 else None
    [setattr(o, "hide_render", True) for o in pick("pennant")]; P = dict(c2=a); h = hd(a); shoot(V(1.75, -8.0, 4.05), h + V(.02, 0, -.62), 43, h, 2.4)
    return P, "booth_four", .71, [ph], None, lambda: cuts("phone", ms([ph]), body(a))

def v4b():      # Customer 3 yells the review
    S, MK, TB, T = room(); a = stand("angry3", 2.75, -1.9, -8, "shouting"); p = C4.review_phone(); print(A.pose(a, "show", prop=p, side="R", to=(1.6, -9, 3.6))); a.show("shouting"); A.look_at(a, (1.4, -9, 4.6), .9, body_=0); h = hd(a); [setattr(o, "hide_render", True) for o in pick("pennant")]; C4.hands_out(a); shoot(V(2.05, -7.9, 4.0), h + V(.34, 0, -.72), 42, h, 3.2)
    return dict(c3=a), "booth_four", 1., [p], None, lambda: (cuts("phone", ms([p]), body(a)), print("PHONE", box(ms([p]))))

def v4c():
    S, MK, TB, T = room(); z = A.table_z(T); C = PL.crack_cup(loc=(.1, -.35, z + .002), s=1.0, face=-90 + 12); PL.crack_at(C, 1, 0); bk = C4.physics_book("PHYS", loc=(-.80, 1.0, z + .002), rot=168, shut=1.0, s=.8)
    W = PL.waves((3.3, 1.7, 2.45), (-6, 1.7, 2.45), n=4, every=.105, spread=42, thick=.06); PL.waves_at(W, .50)
    shoot(V(-.45, -4.3, 3.30), V(.10, -.3, 2.22), 62, V(.1, -.62, 2.2), 2.0); X["head"] = [V(.1, -.3, 2.6)]
    return {}, dict(key=430, fill=520), 1., [], None, lambda: (cuts("cup-book", ms([C["obj"]]) if "obj" in C else pick("ccup"), ms([bk])), cuts("rings-bench", pick("wave"), pick("hero_back", "column", "table_hero")), print("CUP", box(pick("ccup")), "BOOK", box(ms([bk]))))

def back_kitchen():
    """what one sees through the kitchen door: tiled wall, steel shelf with steamers, bowls and a pot on a steel bench, warm light"""
    g = PL.empty("bk"); PA_ = PL.PA; st = PL.pmat("steel", "#9A9B9C", .3, .1, metallic=.8); ti = PL.R.grid_mat("bk_tile", "#D9CDB4", "#CBBEA3", (.62, .31), .016, "#A59A84", "brick", .4, .15, (1, 2)); wd = PL.pmat("bk_bamboo", "#C99A5B", .6, .05); ch = PA_.china(); wl = PL.pmat("bk_side", "#B8754A", .8, 0)
    B = lambda n, s_, c, m, r=.01: PL.block(n, s_, c, m, g, r); B("bk_wall", (.1, 9, 7), (-18.6, 9.2, 3.5), ti, 0); B("bk_l", (4.6, .1, 7), (-16.35, 6.1, 3.5), wl, 0); B("bk_r", (4.6, .1, 7), (-16.35, 13.6, 3.5), wl, 0); B("bk_ceil", (4.7, 8.4, .1), (-16.4, 9.8, 6.9), wl, 0)
    B("bk_bench", (1.3, 6.2, .14), (-17.85, 9.3, 1.95), st); B("bk_front", (1.2, 6.2, 1.75), (-17.88, 9.3, .95), st); B("bk_shelf", (.8, 5.0, .09), (-18.1, 9.4, 3.75), st)
    for i, y in enumerate((7.9, 8.9, 11.0)):
        for j in range(3 if i != 1 else 2): PA_.lathe(f"bk_st{i}{j}", [(0, 0), (.42, 0), (.44, .03), (.44, .27), (.42, .30), (0, .30)], wd, g, (-18.05, y, 3.80 + .31 * j))
    for i, y in enumerate((9.9, 10.25)):
        for j in range(3): PA_.lathe(f"bk_b{i}{j}", [(0, .02), (.12, 0), (.16, .03), (.28, .16), (.29, .17), (.27, .17), (.14, .05), (0, .04)], ch, g, (-18.05, y + .2 * i, 3.80 + .07 * j))
    PA_.lathe("bk_pot", [(0, 0), (.55, 0), (.58, .05), (.58, .85), (.60, .88), (.54, .88), (.54, .10), (0, .08)], st, g, (-17.8, 10.6, 2.03)); PA_.lathe("bk_pot2", [(0, 0), (.42, 0), (.45, .05), (.45, .5), (.47, .53), (.41, .53), (.41, .1), (0, .08)], PL.pmat("bk_red", "#A8302A", .4, .2), g, (-17.8, 9.2, 2.03))
    PL.lamp("bk_lamp", "AREA", (-16.2, 9.4, 6.6), float(os.environ.get("BK", 150)), (1, .80, .58), 2.2, (-17.6, 9.4, 1.5)); return g

def v4d():      # Mom out of the kitchen door
    S, MK, TB, T = room((-9.5, 8.6)); back_kitchen(); S["doors"]["kitchen"].rotation_euler.z = rad(98); en = lambda k, d: float(os.environ.get(k, d)); f = fam("MOM"); A.place(f, dict(pos=(-13.2, 9.3), rot=en("MR", 72))); print("lean", C4.lean_out(f, V(en("EX", -14.06), en("EY", 9.90), 0), side="L", target=V(-4, 1.5, 3.0), tilt=30, stretch=en("ST", .80))); C4.show(f, "snap"); h = hd(f); print("HD", h)
    e = V(-6.2, 8.1, 4.05); f.head.rotation_euler = (0, f.head.rotation_euler.y, rad(en("HY", -14))); A.upd(); C4.show(f, "snap", gaze=(-.9, 0)); shoot(e, h + V(0, en("AY", -.45), -.62), en("LN", 47), h, 3.0)
    return dict(mom=f), "booth_four", .86, [], None, lambda: cuts("mom-wall", ms([f.root]), pick("wall_w", "door_kitchen", "kitchen", "counter", "bk"))

def sharp(f, e, k=3): T_ = C4.CF.TB; s0 = T_.S; T_.S = s0 * k; C4.show(f, e); T_.S = s0; print("AT face picture", [n.image.size[:] for o in f.faces[("shown", False)] for n in o.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE"])
def sharpl(f, e, lid, k=3): T_ = C4.CF.TB; s0 = T_.S; T_.S = s0 * k; C4.show(f, e, lid=lid); T_.S = s0
def straight(f, bk, s="L"):      # the closing hand in line with its forearm, just touching the cover
    B_ = A.Solid(A.meshes(bk)); q = 1 if s == "R" else -1; p = f.torso.matrix_world.inverted() @ f.props["hand" + s].matrix_world.translation
    for i in range(30):
        A.arm(f, s, (p.x * q, p.y - .01 * i, p.z + .025 * i), None, (.5, -.3, .8), (.8, .1, -.1), "flat", free=False); d = B_.depth(A.hand_pts(f, s))[0]
        if d < .005: break
    print("hold straight", s, i, round(d, 4), "gap", round(B_.gap(A.hand_pts(f, s)), 3))
def v5a(calm=False):
    S, MK, TB, T, f = booth4(-4); C4.show(f, "serene" if calm else "twitch"); bk = C4.physics_book("PHYS", s=.8)
    if calm: q_ = C4.close_book(f, bk, T, float(os.environ.get("CB", .80))); print("hold", q_); straight(f, bk, q_["side"]); C4.hands_out(f); C4.show(f, "serene"); A.look_at(f, V(-.4, -6, 4.4), .8, body_=0)
    else: print("hold", C4.study(f, bk, T)); sharp(f, "twitch"); f.head.rotation_euler = (rad(1), rad(-3), rad(-2)); A.upd()
    leg0(f); h = hd(f)
    if calm: c = cup4("CUP1", 1.42, -.45, T); shoot(V(-.20, -6.6, 4.5), V(.80, 1.4, 3.02), 40, h, 4)
    else: shoot(h + V(-.075, -2.62, .17), h + V(-.005, 0, .10), 86, h + V(0, -.02, 0), 5)
    return dict(leo=f), "booth_four", .92 if not calm else .88, [bk], T, lambda: (cuts("book-table", ms([bk]), ms([T])), calm and cuts("cup-leo", ms([c]), ms([f.root]) + ms([bk])), print("pennant", box(pick("pennant"))))
def v5b(): return v5a(True)

def v9():
    S, MK, TB, T, f = booth4(4, -.35); bk = C4.physics_book("PHYS", s=.8); g = fam("GRANDPA"); print("hold study", C4.study(f, bk, T)); C4.show(f, "flat", gaze=(.8, 0)); leg0(f)
    A.place(g, dict(pos=(3.22, .12), rot=-64), table=T); z = A.table_z(T); cup = K.get("cup", id="CUP9", s=.8); p = g.root.matrix_world @ V(0, -2.08, 0); cup.location = (p.x, p.y, z + .002); print("hold slide", C4.tea_slide(g, cup, T, tuple(cup.location), 1., None, lean=8, rest=False)); C4.nod(g, .35); C4.show(g, "proud"); A.look_at(g, hd(f) + V(.35, -2.3, -.75), body_=0); C4.show(g, "proud"); A.look_at(f, V(.75, -8.9, 4.7), .85, body_=0)
    Q = PL.police(S, car=False, e=.72); Q["L"] = [(k, o, e * (.33 if k == "blue" else 1)) for k, o, e in Q["L"]]; B2 = os.environ.get("PT")
    if B2:      # full blue on Leo, table and pennant, a third of it on Grandpa
        Gc = bpy.data.collections.new("gp_only"); Nc = bpy.data.collections.new("not_gp"); A.upd(); mine = set(ms([g.root])); [(Gc if o in mine else Nc).objects.link(o) for o in bpy.data.objects if o.type == "MESH"]; Q["e"] = 1.0; new = []
        for k, o, e in Q["L"]: q = o.copy(); q.data = o.data.copy(); E._link(q, o.parent); q.light_linking.receiver_collection = Gc; o.light_linking.receiver_collection = Nc; new += [(k, o, e * (3 * float(os.environ.get("BL", .62)) if k == "blue" else .8)), (k, q, e * (.72 * float(os.environ.get("BG", .5)) if k == "blue" else .72))]
        Q["L"] = new
    PL.police_at(Q, float(B2 or .14 / .9))
    st = K.get("steam", id="ST9", w=.5, h=.75, a=.12); st.location = (p.x, p.y, z + .56)
    shoot(V(.85, -8.9, 4.65), V(1.20, 1.4, 3.02), 35.5, hd(f), 5)
    def chk():
        cuts("cup", ms([cup]), ms([f.root]) + ms([g.root]) + ms([bk])); cuts("steam", ms([st]), ms([cup]) + ms([f.root]) + ms([g.root])); cuts("grandpa-table", ms([g.root]), ms([T])); cuts("grandpa-furniture", ms([g.root]), pick("hero_", "bench", "chair", "div")); print("STEAM z", [round(min((o.matrix_world @ Vector(c)).z for c in o.bound_box) - z, 3) for o in ms([st])][:3], "cup top", round(max((o.matrix_world @ Vector(c)).z for o in ms([cup]) for c in o.bound_box) - z, 3), "pennant", box(pick("pennant")), "cup", box(ms([cup])))
    return dict(leo=f, grandpa=g), "booth_four", .80 if not B2 else .66, [cup, bk], T, chk

def v9b(): os.environ["PT"] = str(.72 / .9); r = v9(); del os.environ["PT"]; return r

# ---------------------------------------------------------------- clips 6, 7, 8
en = lambda k, d: float(os.environ.get(k, d))
def furn(*skip): return [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o.visible_shadow and o.name.startswith(("chair", "table_", "hero_", "bench", "div", "column", "doormat", "wall_s", "door")) and not o.name.startswith(skip or ("~",))]
def b2room(foc): S, MK, TB, T = room(foc); B = PL.booth_two(S); G = [PL.phone_parent(S, C4, A, n, B["marks"][k]) for n, k in (("mum4", "parent_a"), ("dad4", "parent_b"))]; m = B["marks"]["highchair"]; return S, MK, TB, T, B, G, C4.highchair(m["pos"], m["rot"])
def cam7(c): return [en(k, v) for k, v in zip(("EX", "EY", "EZ", "AX", "AY", "AZ", "LN"), c)]
def aim(e, focus, fst): shoot(V(*e[:3]), V(*e[3:6]), e[6], focus, fst)
def stunned(L, look):
    o = {}
    for n, x, y in L: f = C4.make(n); A.place(f, dict(pos=(x, y), rot=0)); [A.hang(f, A.M(f), s) for s in "RL"]; C4.show(f, "stunned"); A.look_at(f, look); o[n] = f
    return o

_oc, _scr = C4.open_chair, C4.scream
def open_chair(ch, on=True):      # the unhooked tray leans flat against the two front legs instead of hanging in the air
    _oc(ch, on); t = C4.tray_of(ch)
    if on: t.location = (0, en("TY", -.505), ch["seat"] - .56); t.rotation_euler.x = rad(90 + en("TT", 6.4)); A.upd()
C4.open_chair = open_chair
def scoop2(f, b, ch, t):      # like the hold of the walk: baby's arms up and out, palms at its hips
    k0 = C4.GRAB, C4.GOUT, C4.scream; C4.GRAB, C4.GOUT = en("GR", -.35), en("GO", .90); C4.scream = lambda q, up=138, legs=None: (_scr(q, en("UP", 125), legs), [setattr(q.arms[k].rotation_euler, "x", rad(-en("FW", -28))) for k in "RL"], A.upd())
    try: return C4.scoop(f, b, ch, t)
    finally: C4.GRAB, C4.GOUT, C4.scream = k0
def v6a(t=None):      # the scoop. a: he stands there, the baby screams at him, tray down; b: both hands on it; c: lifted
    S, MK, TB, T, B, G, ch = b2room((8.6, .8)); b = C4.baby(); f = fam("TEEN"); C4.open_chair(ch); [setattr(o, "hide_render", True) for o in pick("chair_4e")]
    if t is None: C4.sit_baby(b, ch); C4.scream(b); A.place(f, dict(pos=(en("FX", 7.35), en("FY", 2.55)), rot=en("FR", 42))); [A.hang(f, A.M(f), s) for s in "RL"]; A.look_at(f, b, .8, body_=0, down=16); C4.show(f, "serene")
    else: print("hold scoop", scoop2(f, b, ch, t)); f.head.rotation_euler = (rad(en("HX", 6)), 0, rad(en("HZ", -48))); b.head.rotation_euler = (rad(-6), 0, rad(en("BZ", 34))); A.upd(); C4.show(f, "serene")
    aim(cam7({None: (5.0, -7.0, 4.2, 8.0, 1.2, 2.85, 37), 1.35: (7.3, -7.6, 4.2, 8.15, .7, 2.9, 38), 2.: (7.3, -7.6, 4.2, 8.15, .7, 3.05, 38)}[t]), hd(b), 2.2); P = dict(leo=f, baby=b)
    def chk(): cuts("chair-leo", ms([f.root]), [o for o in ms([ch]) if not o.name.startswith("BABY")]); cuts("leo-furniture", ms([f.root]), furn()); [cuts(f"leo-{g['name']}", ms([f.root]), ms([g["f"].root])) for g in G]
    return P, "booth_two", 1.25, [], None, chk
def v6b(): return v6a(1.35)
def v6c(): return v6a(2.)

def v6d():      # the walk past the stunned customers and YALE, camera ahead of him
    S, MK, TB, T, B, G, ch = b2room((-2, -3)); C4.open_chair(ch); W = PL.walk_path(S); m = W["at"](en("U", .74)); f = fam("TEEN"); b = C4.baby(); A.place(f, m); print("hold", C4.hold_out(f, b)); C4.show(f, "serene"); C4.leg(f, "R", en("LG", 20)); C4.leg(f, "L", -en("LG", 20)); PL.walk_clear(S); p = V(*m["pos"])
    Q = stunned([("angry2", en("C2X", .95), en("C2Y", -2.9)), ("angry3", en("C3X", 4.3), en("C3Y", -2.6))], f)
    e = V(p.x + en("EX", -.7), p.y + en("EY", -10.4), en("EZ", 3.9)); shoot(e, V(p.x + en("AX", .5), p.y + en("AY", 0), en("AZ", 3.05)), en("LN", 34), hd(f), 2.4); print("MARK", m)
    A.look_at(f, e, en("LK", .35), body_=0); P = dict(leo=f, baby=b, **Q)
    def chk(): [cuts(n + "-furniture", ms([g.root]), furn()) for n, g in P.items()]; print("pennant", box(pick("pennant")))
    return P, "walk", .95, [], None, chk

def v6e(open_=False):      # foot on the closed door / the door swings open
    S, MK, TB, T = room((-6.7, -9.5)); D = PL.front_door(S); PL.outside(S); PL.walk_clear(S); f = fam("TEEN"); b = C4.baby(); leaf = ms([S["doors"]["street"]]); PL.door_open(S, 0); A.upd(); yi = max((o.matrix_world @ Vector(c)).y for o in leaf for c in o.bound_box if "sign" not in o.name); print("LEAF", yi, [(o.name, [round(v, 2) for v in o.matrix_world.translation]) for o in leaf])
    sd = os.environ.get("SD", "R"); A.place(f, dict(pos=(en("FX", -7.0), -10.6), rot=en("FR", 24))); q = C4.door_kick(f, b, 1., side=sd); tw = Matrix.Rotation(rad(en("TW", 58)), 4, "Z"); A.upd(); M0 = f.torso.matrix_world.copy(); f.torso.rotation_euler = (tw @ f.torso.rotation_euler.to_matrix().to_4x4()).to_euler(); A.upd(); b.root.matrix_world = f.torso.matrix_world @ M0.inverted() @ b.root.matrix_world; A.upd(); f.head.rotation_euler = (rad(4), 0, rad(en("HZ", 6))); A.upd(); dy = yi + .012 - min(p[1] for p in C4.shoe_pts(f, sd)); f.root.location.y += dy; b.root.location.y += dy; A.upd(); print("hold", q, "moved", dy, "baby y", min(p[1] for p in C4.every_pts(b)) - yi)
    if open_: PL.door_open(S, en("DG", 26)); PL.bell_ring(D, 24)
    C4.show(f, "serene"); b.show("baby_scream"); aim(cam7((-1.0, -7.4, 4.0, -7.0, -11.7, 2.95, 31)), hd(f), 2.6); P = dict(leo=f, baby=b)
    def chk(): cuts("leo-door", ms([f.root]), leaf); cuts("baby-door", ms([b.root]), leaf + pick("wall_s", "front_")); cuts("leo-furniture", ms([f.root]), furn()); print("DOOR", box(leaf), "BELL", box(ms([D["bell"]])))
    return P, "door", 1.35, [], None, chk
def v6f(): return v6e(True)

def street(): S, MK, TB, T = room(); PL.front_door(S); X_ = PL.outside(S); PL.door_open(S, 62); [setattr(q, "visible_camera", False) for q in S["walls"]["s"].g.children if q.name.startswith("wall_s_paint")]; return S, MK, X_
def nl(eye, mid, lf): PL.night_light(X["S"], eye, mid, key=400 * lf, fill=250 * lf, rim=420 * lf)
def v7a(ph="ready", low=True, arc=False):
    S, MK, X_ = street(); f = fam("TEEN"); b = C4.baby(); m = dict(MK["ep4_punt" if low else "ep4_punt_side"]); m["rot"] = en("FR", 90 if not low else en("FA", 40) if ph == "ready" else 48); A.place(f, m); print("hold", C4.punt(f, b, ph) if ph != "ready" else C4.hold_out(f, b, "out", height=en("HO", .52))); C4.show(f, "for_yale"); P = dict(leo=f, baby=b)
    if arc: A.upd(); Q = C4.every_pts(b); c = sum((Vector(p) for p in Q), V(0, 0, 0)) / len(Q); print("BABYMID", c); PL.arc_marks(c, m["rot"])
    c = X_["cams"]["hero_arc" if low else "arc_side"]; e = cam7((-2.35, -31.8, 1.9, -2.35, -17.5, 5.7, 35.2) if not low else (1.2, -18.4, 1.3, -6.0, -18.3, 3.7, 29) if ph == "ready" else (1.4, -17.6, .7, -6.0, -18.45, 3.55, 30)); aim(e, hd(f), 4)
    if arc or ph == "contact":      # the screaming face turns towards the camera; the foot stays on its padded seat
        m_ = A.M(f); A.arm(f, "L", *(((m_.px + en("AX7", .74) * m_.L, -(m_.fr + en("AY7", .05) * m_.L), m_.sz + en("AZ7", -.52) * m_.L), (1, -.15, en("AD7", -.7))) if "OLD7" not in os.environ else ((m_.px + .60 * m_.L, -(m_.fr + .30 * m_.L), m_.sz + .34 * m_.L), (.75, -.45, .45))), (0, .1, 1), (.5, .2, -1), "flat")      # balancing arm up and out, clear of the baby's face
        b.root.rotation_euler.z = rad(en("BR", 32 if arc else m["rot"] - 6)); A.upd()
    if arc: f.head.rotation_euler = (rad(4), 0, rad(en("HZ", -38))); A.upd()
    if low: A.look_at(f, V(*e[:3]) + V(0, 0, 2.5), en("LK", .45), body_=0)
    def chk(): cuts("leo-street", ms([f.root]) + ms([b.root]), pick("front_", "plant", "post")); arc and cuts("arc-people", pick("arc"), ms([f.root]) + ms([b.root])); print("ARC", box(pick("arc")) if arc else "")
    return P, nl, .86 if arc else 1., [], None, chk
def v7b(): return v7a("contact", False, True)
def v7c(): return v7a("contact")

def bare(): [bpy.data.objects.remove(o) for o in [o for o in bpy.data.objects if o.type == "LIGHT"]]; X["cam"].data.clip_end = 2000; X["S"] = None
def flyer(T, h, spin, s, off=(0, 0, 0)): p = T["path"][int(h * (len(T["path"]) - 1))]; b = C4.baby(); b.root.scale = (s,) * 3; C4.fly(b, tuple(Vector(p) + V(*off)), spin); return b
def soften(b, k):
    """the place's own lamps shine on the toy with factor k only (Cycles light linking); clouds, earth and sun stay as they are"""
    A.upd(); mine = ms([b.root]); C_ = bpy.data.collections.new("toy_only"); [C_.objects.link(o) for o in mine]; D_ = bpy.data.collections.new("not_toy"); [D_.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and o not in mine]
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and not o.name.startswith("fly_")]: q = o.copy(); q.data = o.data.copy(); q.data.energy *= k; E._link(q, o.parent); q.matrix_parent_inverse = o.matrix_parent_inverse; q.name = "toy_" + o.name; q.light_linking.receiver_collection = C_; o.light_linking.receiver_collection = D_
def v7d():      # past the clouds, screaming
    bare(); K_ = PL.sky(); PL.sky_light(); T = PL.trail(K_["path"], .13); h = en("HU", .33); PL.trail_at(T, h, .33); b = flyer(T, h, (en("SX", -20), en("SY", 14), en("SZ", 18)), en("SC", 1.5), (0, -.6, .3)); p = T["head"].location.copy(); X["head"] = [p]; print("AT", p); soften(b, en("SK", .44))
    aim(cam7((300, -15, p.z - 3, 300.6, 6, p.z + 1, 34)), p, 9)
    def lt(eye, mid, lf): PL.lamp("fly_key", "AREA", tuple(p + V(-4, -8, 4)), 400 * lf, (.95, .95, 1.0), 4, tuple(p)); PL.lamp("fly_rim", "AREA", tuple(p + V(4, 5, 3)), 500 * lf, (1, .62, .35), 3, tuple(p))
    return dict(baby=b), lt, 1., [], None, lambda: (print("TRAIL", px([p])), cuts("baby-cloud", ms([b.root]), pick("cloud")))
def v7e(end=False):      # space: the last glimpse of the baby / TING
    bare(); G = PL.space(); PL.space_light(); T = PL.trail(G["path"], .13); h = 1. if end else en("HU", .62); PL.trail_at(T, h, .8 if end else .62); P = {}; p = T["head"].location.copy(); X["head"] = [p]
    if end: PL.ting(V(*G["hit"]) + V(0, -1.2, 0), en("TG", 4.2))
    else: P["baby"] = flyer(T, h, (en("SX", -25), en("SY", -24), en("SZ", 14)), en("SC", 2.0), (0, -.9, .3)); soften(P["baby"], en("SK", .28))
    aim(cam7((600, -14, 0, 600, 30, 6.2, 40)), p, 20)
    def lt(eye, mid, lf): PL.lamp("fly_key", "AREA", tuple(p + V(-3, -9, 2)), 300 * lf, (1, .92, .85), 4, tuple(p))
    return P, lt, 1., [], None, lambda: print("TRAIL", px([p]), "SUN", box(pick("sun_b")), "EARTH", box(pick("earth_b")))
def v7f(): return v7e(True)

WHO = (("clapper", (3.3, -2.3, -104), None, 0.0), ("customer2", "e1_a_out", "e1", 1.8), ("angry2", (2.95, .95, -50), None, 1.2), ("angry3", (4.9, 3.2, 0), None, 1.3), ("professor", "e3_a_out", "e3", 1.6), ("riya", "e3_b_in", "e3", 1.9), ("banker", "n3_a_out", "n3", 2.0), ("zara", "n3_b_in", "n3", 2.1), ("mechanic", "n1_a_out", "n1", 2.2), ("gardener", "n1_b_in", "n1", 2.3))
def v8a(t=-1, ex="serene"):
    S, MK, TB, T = room(); f = fam("TEEN"); A.place(f, dict(MK["booth4_leo"], rot=en("FR", -8)), table=T); A.pose(f, "arms_on_table", table=T, wide=.55); C4.show(f, ex); w = [list(q) for q in WHO]; w[0][1] = (en("KX", 2.98), en("KY", .42), en("KR", -40)); w[2][1] = (en("C2X", 6.15), en("C2Y", -.95), en("C2R", -78)); w[3][1] = (en("C3X", 5.2), en("C3Y", 5.3), 0)
    G = PL.full_room(S, C4, A, look=tuple(hd(f)), who=w); C4.open_chair(G["chair"]); PL.guests_at(G, t); g0 = G["guests"][0]["f"]; print("AT clapper head", [round(math.degrees(v), 1) for v in g0.head.rotation_euler]); g0.head.rotation_euler.z *= en("KH", .45); PL.lamp("clap_key", "SPOT", (.6, -5.6, 6.0), en("KE", 420), (1, .88, .74), .8, (en("KX", 2.9), en("KY", .55), 3.2), 26); PL.room_clear(S); [setattr(o, "hide_render", True) for o in pick("chair_4s")]; e = cam7((-3.3, -6.4, 4.6, 1.32, 0, 3.05, 21)); aim(e, hd(f), 5); A.look_at(f, V(*e[:3]), .7, body_=0); A.upd(); pb = box(pick("pennant"))
    for g_ in S["lanterns"].values():      # a lantern that hangs in front of the pennant is left out of the picture
        q = [o for o in SK._tree(g_) if o.type == "MESH"]; u = box(q) if q else [9e9] * 4
        if u[0] < pb[2] and u[2] > pb[0] and u[1] < pb[3] and u[3] > pb[1] and (g_.location.xy - V(*e[:2])).length < 9: [setattr(o, "visible_camera", False) for o in q]; print("AT lantern hidden", g_.name)
    P = dict(leo=f, **{g["name"]: g["f"] for g in G["guests"][:4]})
    def chk():
        print("pennant", box(pick("pennant")), "CHAIR", box(ms([G["chair"]])), "T4", [[round(v, 2) for v in (o.matrix_world @ Vector(c))] for o in pick("table_table4_top") for c in (o.bound_box[0], o.bound_box[6])])
        if os.environ.get("BODY"): B_, n = PL.bodies(G, [("LEO", f), ("highchair", G["chair"])]); print("CUT bodies pairs", n, B_)
    return P, "room", 1., [], None, chk
def v8b(): return v8a(.21, "satisfied")
def v8c(): return v8a(3.05, "satisfied")
def v8d():      # the empty high chair: the parents have not noticed
    S, MK, TB, T, B, G, ch = b2room((10.5, .8)); C4.open_chair(ch); [setattr(o, "hide_render", True) for o in pick("chair_4e")]; aim(cam7((3.3, .2, 4.6, 11, .8, 2.65, 34)), V(9.35, .8, 2.6), 2.2)
    return {g["name"]: g["f"] for g in G}, "booth_two", 1., [g["phone"] for g in G], None, lambda: print("CHAIR", box(ms([ch])))

def run(w):
    X.clear(); X["cam"], X["tgt"] = start((W_, H_)); X["fo"] = bpy.data.objects.new("focus", None); sc = bpy.context.scene; sc.collection.objects.link(X["fo"]); P, rg, lf, props, table, chk = globals()["v" + w.split("_")[0]](); S = X["S"]; A.upd(); eye = X["cam"].location.copy(); H = [hd(f) for f in P.values()] or X["head"]
    lf *= float(os.environ.get("LF", 1)); mid = sum(H, V(0, 0, 0)) / len(H)
    if callable(rg): rg(eye, mid, lf)
    else:
        if rg == "door":
            L_ = PL.door_light(S, eye, mid)
            for o in L_: o.data.energy *= lf
        else: SK.light(S, eye, mid, **{k: v * lf for k, v in (PL.rig(S, rg) if isinstance(rg, str) else rg).items()})
        print("HIDDEN", SK.clear_view(S, [eye], H, near=1.4))
    A.upd(); report(P, props, table); chk()
    dg = bpy.context.evaluated_depsgraph_get(); cam = X["cam"]; tr, br, bl, tl = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]; o0 = cam.matrix_world.translation.copy(); J = {}
    for y in range(4, H_, 8):
        for x in range(4, W_, 8):
            d = (tl + (tr - tl) * (x / W_) + (bl - tl) * (y / H_) - o0).normalized(); s0 = o0
            for _ in range(12):
                ok, loc, nn, ix, ob, mw = sc.ray_cast(dg, s0, d)
                if not ok or not (ob.hide_render or not ob.visible_camera): break
                s0 = loc + d * .002
            if ok:
                k = "face" if any(v in ob.name for v in ("_headm", "_shown", "_face", "_fc")) else "hand" if any(v in ob.name for v in ("_mitt", "_slab", "_flat", "_arch", "_cup", "_point")) and ob.parent and "_hand" in ob.parent.name else None
                if k: J.setdefault(ob.name.split("_")[0] + " " + k, []).append((x, y))
    json.dump(J, open(f"{HS}/work/skin_{w}.json", "w")); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{HS}/work/{w}.blend", compress=True); print("BUILT", w, flush=True)
if __name__ == "__main__":
    for w in sys.argv[1].split(","): run(w)
