"""python ep3.py SHOT[,SHOT] : Episode 3 staging in the real room -> work/t_<SHOT>.blend (figures and kits are S5's newest, room and helpers E2's; nothing there is changed)"""
import sys, os, math, random, json
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); L4 = "C:/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4"; S5, E2 = L4 + "/S5", L4 + "/E2"; sys.path[:0] = [S5, S5 + "/skill/scripts"]
import bpy, studio_build as SB
KT = SB.kits(); import figure_e as FE, brick_engine as E, figure_sculpt as FS, room as R, props_a as PA, props_kit as K, act_kit as A, set_kit as SK, move_kit as M, cam_kit as CK
sys.path.append(E2); import kit_env; [sys.path.remove(p) for p in list(sys.path) if os.path.abspath(p).replace("\\", "/").startswith(E2)]; sys.path.append(E2)
import props_ep2 as K2, acts_ep2 as A2, ep2, room2 as R2
sys.path.insert(0, H); K.OUT = H + "/tex"; import props_ep3 as K3
from mathutils import Vector, Matrix, Quaternion
import numpy as np
V = lambda *a: Vector(a); rad = math.radians; nolegs, dim = ep2.nolegs, ep2.dim; CF = sys.modules["cast_faces"]; W_, H_ = 1080, 1920
P1 = dict(tag="blank", title="YALE_ESSAY_FINAL_V7"); P1b = dict(tag="two", title="YALE_ESSAY_FINAL_V7", text="Since birth.", zoom=1.25)
WONTON = "I am a Crab Rangoon. Fill me with cream cheese and dreams. Dip me in the duck sauce of higher education. Please."
P8 = dict(tag="wonton", title="YALE_ESSAY_FINAL_V7", head="MY TRUTH AS A FRIED WONTON", text=WONTON, zoom=1.0)
FULL = dict(tag="full", title="YALE_ESSAY_FINAL_V7", head="MY TRUTH AS A FRIED WONTON", text=WONTON)

# huge, shiny, unblinking dot eyes (clip 3): the figure's own black ovals, larger, with big highlights
_eyes = CF._eyesM
def _eyesH(q, F, M_, lid, gaze):
    if M_.get("eye") == "shutbig":      # clip 1b: two clear, thick closed-eye arcs
        for s in (-1, 1): x, y = s * F["ex"] * 1.04, F["ey"] - 1.5; q.stroke([(x + 7.4 * i / 8, y - 4.6 * (1 - (i / 8) ** 2)) for i in range(-8, 9)], 2.3, CF.BK)
        return
    if M_.get("eye") == "red":      # geeked: glossy red dot eyes under heavy lids, dark pupil, big highlight
        e, ey, rx, ry = F["ex"], F["ey"], F["rx"] * 1.62, F["ry"] * 1.34 * (1 - lid); W = (255, 252, 246, 255); lw = M_.get("lidr", .12)
        for s in (-1, 1):
            x, y = s * e * 1.06 + gaze[0], ey + gaze[1]; q.ell(x, y, rx + 1.0, ry + 1.0, (58, 8, 8, 255)); q.ell(x, y, rx, ry, (196, 30, 24, 255)); q.ell(x, y - ry * .5, rx * .66, ry * .30, (236, 84, 62, 255)); q.ell(x, y, rx * .46, ry * .44, CF.BK); q.ell(x + rx * .34, y + ry * .42, rx * .30, ry * .24, W); q.ell(x - rx * .36, y - ry * .34, rx * .15, ry * .12, W)
        return
    if M_.get("eye") == "terror":      # hook: white saucer eyes, tiny pupils
        e, ey, rx, ry = F["ex"], F["ey"], F["rx"] * 1.95, F["ry"] * 1.50 * (1 - lid); W = (255, 252, 246, 255)
        for s in (-1, 1): x = s * e * 1.12; q.ell(x, ey, rx + 1.2, ry + 1.2, CF.BK); q.ell(x, ey, rx, ry, W); q.ell(x + gaze[0], ey + gaze[1], F["rx"] * .50, F["ry"] * .34, CF.BK)
        return
    if M_.get("eye") != "huge": return _eyes(q, F, M_, lid, gaze)
    e, ey, rx, ry = F["ex"], F["ey"], F["rx"] * 1.62, F["ry"] * 1.42 * (1 - lid); W = (255, 252, 246, 255)
    for s in (-1, 1):
        x, y = s * e * 1.06 + gaze[0], ey + gaze[1]; q.ell(x, y, rx, ry, CF.BK); q.ell(x, y - ry * .55, rx * .62, ry * .26, (120, 44, 22, 255)); q.ell(x + rx * .34, y + ry * .42, rx * .34, ry * .27, W); q.ell(x - rx * .36, y - ry * .30, rx * .17, ry * .13, W)
CF._eyesM = _eyesH
CF.MOODS["amazed"] = dict(base="flat", eye="huge", browup=3.2, mouth="flat"); CF.MOODS["amazed_down"] = dict(base="flat", eye="huge", gaze=(0, -5.2), browup=3.2, mouth="flat"); CF.MOODS["geeked"] = dict(base="flat", eye="red", browup=3.0, mouth="flat"); CF.MOODS["terror"] = dict(base="worried", eye="terror", browup=1.2, mouth=(1.0, -.25, -1.0), sweat=1); CF.MOODS["terror_down"] = dict(base="worried", eye="terror", gaze=(0, -7.5), browup=.6, mouth=(1.0, -.25, -1.0), sweat=1); CF.MOODS["terror2"] = dict(base="worried", eye="terror", browup=3.0, mouth=(1.25, -.35, -1.0), sweat=1); CF.MOODS["geeked_shut"] = dict(base="flat", eye="shutbig", browup=2.0, mouth="flat"); CF.MOODS["amazed_o"] = dict(base="shock", eye="huge", browup=3.2, mouth=(.45, -.4, 0))


CF.MOODS["suspicious"] = dict(base="angry", eye="cut", lid=.34, browup=1.4, mouth="flat"); CF.MOODS["epiphany"] = dict(base="angry", eye="huge", browup=-.6, mouth=(.62, .10, .10)); CF.MOODS["smug"] = dict(base="smirk", eye="cut", lid=.42, browup=1.2, mouth="bigsmile"); CF.MOODS["out_cold"] = dict(base="sad", eye="shutbig", lid=.5, browup=-.6, mouth="droop"); CF.MOODS["godmode"] = dict(base="flat", eye="shine", browup=-2.6, mouth="beam"); CF.MOODS["smug_red"] = dict(base="smirk", eye="red", lidr=.30, browup=1.2, mouth="bigsmile"); CF.MOODS["epiphany_red"] = dict(base="angry", eye="red", browup=-.6, mouth=(.62, .10, .10)); CF.MOODS["godmode_red"] = dict(base="flat", eye="red", browup=-2.6, mouth="beam"); CF.MOODS["cough"] = dict(base="worried", eye="cut", lid=.66, browup=-1.4, mouth="wavy")
for _m, _d in CF.MOODS.items():      # my acting faces can be moved into as well (same rule as studio_build.join_faces)
    if _m not in M.EX: _b = _d["base"] if _d["base"] in M.EX else "flat"; M.EX[_m] = (0., *M.EX[_b][1:5], 0., M.EX[_b][6]) if not isinstance(_d["mouth"], tuple) else (*M.EX[_b][:5], 0., M.EX[_b][6])
    M.BROW.setdefault(_m, _m)
def express(f, name, lid=0., gaze=(0, 0), mo=None):
    """acting face for a still, painted by the same painter the motion uses"""
    im = CF.FP.paint(f.cid, name, lid, gaze, mo, 0., ((name, 1.),)); p = f"{H}/tex/" + f"face_{f.cid}_{name}_{lid}_{gaze[0]}_{gaze[1]}_{mo}.png".replace(" ", ""); im.save(p); src = next(v for k, v in f.faces.items() if k[0] != "shown")[0]; o = src.copy(); o.data = src.data.copy(); o.name = f"{f.name}_shown"; E._link(o, src.parent); o.matrix_parent_inverse = src.matrix_parent_inverse; m = src.data.materials[0].copy(); o.data.materials.clear(); o.data.materials.append(m)
    for nd in m.node_tree.nodes:
        if nd.type == "TEX_IMAGE": nd.image = bpy.data.images.load(p, check_existing=False)
    for q in f.faces.pop(("shown", False), []): bpy.data.objects.remove(q)
    f.faces[("shown", False)] = [o]; f.show_face("shown"); M.FP._B.clear(); return o


def lamp(name, kind, loc, e, col, size=.3, at=None, cone=40):
    l = bpy.data.lights.new(name, kind); l.energy = e; l.color = col; o = bpy.data.objects.new(name, l); o.location = loc
    if kind == "AREA": l.size = size
    else: l.shadow_soft_size = size
    if kind == "SPOT": l.spot_size = rad(cone); l.spot_blend = .25
    if at is not None: o.rotation_euler = (V(*at) - V(*loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o); o.visible_camera = o.visible_glossy = False; return o


def sun(src, at, e=5200, w=2.1, h=2.0, dist=1.9, col=(1, .90, .74), cone=46):
    """morning sun through a lattice window: a spot with window bars in front of it (never in the picture)"""
    o = lamp("sun3", "SPOT", src, e, col, .035, at, cone); g = bpy.data.objects.new("gobo", None); bpy.context.scene.collection.objects.link(g); d = (V(*at) - V(*src)).normalized(); g.location = V(*src) + d * dist; g.rotation_euler = d.to_track_quat("Y", "Z").to_euler(); m = FS.pmat("gobo", "#201008", .8, 0)
    B = [(x, 0, 0, .05, .02, h) for x in (-w / 2, -w / 6, w / 6, w / 2)] + [(0, 0, z, w, .02, .05) for z in (-h / 2, h * .22, h / 2)] + [(sx * (w / 2 + .2), 0, 0, .4, .02, h + .8) for sx in (-1, 1)] + [(0, 0, sz * (h / 2 + .2), w, .02, .4) for sz in (-1, 1)]
    q = K.boxes("gobo_b", B, m, g, 0); q.visible_camera = q.visible_glossy = q.visible_diffuse = False; return o


def thumb(f, s):
    """turns the pointing hand into a finger gun: a thumb that stands straight up"""
    h = f.props["hand" + s]; w = A.M(f).w; A.upd(); R3 = h.matrix_world.to_3x3(); up = max((V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0)), key=lambda v: (R3 @ v).z); c = V(0, -.10 * w, -.30 * w)
    o = PA.tube(f"{f.name}_thumb{s}", [c + up * .25 * w, c + up * .70 * w, c + up * 1.05 * w + V(0, 0, .08 * w)], [.17 * w, .165 * w, .13 * w], f.skin, h, 16, 14); q = K.lathe(f"{f.name}_thumbt{s}", [(0, .10 * w), (.07 * w, .085 * w), (.115 * w, .045 * w), (.13 * w, 0)], f.skin, h, n=20); q.location = c + up * 1.05 * w + V(0, 0, .08 * w); q.rotation_euler = up.to_track_quat("Z", "Y").to_euler(); return o


def no_skin(o):
    """the sun stripes fall on the room and the clothes, never on skin (it would burn out)"""
    c = bpy.data.collections.get("no_sun") or bpy.data.collections.new("no_sun")
    if not c.objects:
        for q in bpy.data.objects:
            if q.type == "MESH" and any(m and ("skin" in m.name.lower() or "face" in m.name.lower()) for m in q.data.materials): c.objects.link(q)
        print("NO SUN ON", len(c.objects), [q.name for q in c.objects][:8]); [setattr(l.light_linking, "link_state", "EXCLUDE") for l in c.collection_objects]
    o.light_linking.receiver_collection = c


DAY = (.80, 1.0, 1.32)
def morning(leo, S):
    """clear white morning sun through a window, on the panelled post and on the table, not on the faces; a cool sky light over the whole room"""
    for i, (src, at, e, cone, w, h) in enumerate((((5.4, -4.6, 6.4), (.75, 3.36, 4.9), 8800, 25, .84, .80), ((3.2, -7.4, 6.4), (.75, -.75, 1.84), 4300, 24, .80, .74))): no_skin(sun(src, at, e, w, h, 2.2, (1, .98, .94), cone))
    lamp("sky", "AREA", (-5.5, -5.5, 6.0), 260, (.62, .82, 1), 4.0, (.3, 3.4, 3.6))


def px(pts):
    """points in the room -> picture pixels (1080 x 1920, y down)"""
    A.upd(); sc = bpy.context.scene; from bpy_extras.object_utils import world_to_camera_view as f; return np.array([(q.x * W_, (1 - q.y) * H_, q.z) for q in (f(sc, sc.camera, V(*p)) for p in pts)])
def pbox(objs):
    A.upd()
    P = px([o.matrix_world @ V(*c) for r_ in objs for o in [r_, *r_.children_recursive] if o.type == "MESH" and not o.hide_render for c in o.bound_box]); return P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()
def at_px(x, y, dist):
    A.upd(); c = bpy.context.scene.camera; F = c.data.view_frame(scene=bpy.context.scene); xs, ys, d = [q.x for q in F], [q.y for q in F], F[0].z; v = V(min(xs) + (max(xs) - min(xs)) * x / W_, max(ys) - (max(ys) - min(ys)) * y / H_, d); return c.matrix_world @ (v / abs(d) * dist)
def no_lan(S, boxes, m=14):
    """lanterns that would hang behind these picture boxes leave the picture (their light stays)"""
    for n, g in S["lanterns"].items():
        b = pbox([g])
        if any(b[0] < q[2] + m and b[2] > q[0] - m and b[1] < q[3] + m and b[3] > q[1] - m for q in boxes): print("LANTERN out", n); [setattr(o, "visible_camera", False) for o in g.children_recursive if o.type != "LIGHT"]


def run(w, save=True):
    cam, tgt = kit_env.start((W_, H_)); sc = bpy.context.scene; mood = {"2": "closed", "3": "night", "4": "night", "7": "day", "8": "day", "9": "day", "9_r2": "day", "hook": "day"}.get(w, "evening")
    S = SK.restaurant(mood=mood, focus="booth4_leo"); MK, SP, TB = S["marks"], S["spots"], S["tables"]; z = TB["hero"]["z"]; HT = TB["hero"]["obj"]; ED = 2.79; R2.clock(S); R2.clock_set(S, *{"3": (11, 58, 20), "4": (11, 58, 40), "5": (12, 6, 10), "6": (12, 18, 0), "7": (8, 0, 0), "8": (8, 1, 0), "hook": (8, 1, 10), "9": (8, 1, 30), "9_r2": (8, 1, 30)}.get(w, (11, 44, 12))); dim(HT, .86); X = {}
    def fig(cid, mark, turn=0, d=(0, 0), **k):
        f = FE.Figure(cid, cid=cid); m = dict(MK[mark]); m["rot"] += turn; m["pos"] = (m["pos"][0] + d[0], m["pos"][1] + d[1], m["pos"][2]); A.place(f, m, table=HT if m["seated"] else None, **k); return f
    def hd(f): A.upd(); return f.head.matrix_world @ V(0, -f.hd / 2, f.CH + f.hh * .5)
    def nolaid(n):
        o = TB[n].get("laid")
        if o: [setattr(q, "hide_render", True) for q in [o, *o.children_recursive]]
    def shot(c, at, lens, subj, focus=None, fst=.75, near=1.6, keep=(), off=(), face=None, **k):
        for q in off: g = S["signs"]["name"]["obj"].parent if q == "name" else S["lanterns"][q]; [setattr(o, "visible_camera", False) for o in [g, *g.children_recursive] if o.type != "LIGHT"]
        c, at = V(*c), V(*at); cam.location = c; tgt.location = at; cam.data.lens = lens; cam.data.shift_y = 0; h = [hd(f) for f in subj] or [V(*face)]; fo = bpy.data.objects.new("focus", None); fo.location = focus or h[0]; sc.collection.objects.link(fo); X.update(cam=cam, tgt=tgt, focus=fo)
        d = cam.data.dof; d.use_dof = True; d.focus_object = fo; d.aperture_fstop = fst; X["lights"] = SK.light(S, c, sum(h, V(0, 0, 0)) / len(h), **k); print(w, "hidden", SK.clear_view(S, [c], h, near=near, keep=keep), "heads", [tuple(round(q, 1) for q in p) for p in h], flush=True)
    def lap(pages=(FULL,), **k): return K.get("doc_laptop", s=.88, pages=pages, **k)
    def seat(turn=0, d=(0, 0), expr="flat", pose="typing", lift=(0, 0), lap_=0, pages=(FULL,), **pk):
        leo = fig("TEEN", "booth4_leo", turn, d); lp = lap(pages); A.pose(leo, "typing", prop=lp, table=HT, keep=False, lift=lift, lap=lap_)
        if pose != "typing": A.pose(leo, pose, table=HT, **pk)
        nolegs(leo); express(leo, expr); return leo, lp
    def behind(x, rise, look, expr="flat", **k): mom = fig("MOM", "booth4_side"); A.place(mom, dict(pos=(x, 4.2, 0), rot=0, seated=False)); A.pose(mom, "over_edge", edge=(x, 3.34, ED), normal=(0, -1, 0), rise=rise, look=look, **k); A.expr(mom, expr); return mom
    def screen(lp): A.upd(); s = next(o for o in lp.children_recursive if o.get("page") == 0 and "screen" in o.name); return s.matrix_world @ V(0, 0, .115 + .455), (s.matrix_world.to_3x3() @ V(0, -1, 0)).normalized(), (s.matrix_world.to_3x3() @ V(0, 0, 1)).normalized()
    def packet(leo, x=.52, zf=.20, turn=-24): p = K.get("soy_packet", s=1.0); p.parent = leo.head; p.location = (x * leo.hw / 2, -leo.hd / 2 - .002, leo.CH + leo.hh * zf); p.rotation_euler = (0, rad(turn), 0); X["packet"] = p; return p
    if w in ("1a", "8"):
        lp = lap((P1, P1b) if w == "1a" else (P8,)); lp.location = (.15, .15, z + .003); lp.rotation_euler = (0, 0, rad(180)); c, n, u = screen(lp); X["lap"] = lp
        if w == "1a": shot(c + V(0, 4.15, .55), c + V(0, 0, .34), 50, [], focus=c, fst=1.1, face=c + V(0, .9, .3), key=90, fill=220)
        else: shot(c + V(0, 3.75, .60), c + V(0, 0, -.04), 50, [], focus=c, fst=1.2, face=c + V(0, .9, .3), key=110, fill=260)
    if w == "1b":
        O_ = json.loads(os.environ.get("B1", "{}")); G_ = lambda k, d: O_.get(k, d); leo = fig("TEEN", "booth4_leo", 0, G_("d", (-.62, -.05))); lp = lap((P1, P1b)); lp.location = (*G_("lp", (1.85, .08)), z + .003); lp.rotation_euler = (0, 0, rad(G_("lr", -42))); leo.torso.rotation_euler = (rad(G_("lean", 50)), 0, rad(G_("tw", 0))); A.upd(); f_ = V(*G_("f", (-.58, -.76, -.22))).normalized(); u_ = V(*G_("u", (.72, -.60, .15))); u_ = (u_ - f_ * u_.dot(f_)).normalized(); W3 = Matrix((u_.cross(f_) * -1, -f_, u_)).transposed(); W3 = W3 if W3.determinant() > 0 else Matrix((u_.cross(f_), -f_, u_)).transposed(); leo.head.rotation_mode = "XYZ"; leo.head.rotation_euler = (leo.torso.matrix_world.to_3x3().normalized().inverted() @ W3).to_euler("XYZ"); A.upd()      # head turned to the camera, corner of the forehead on the table
        lo = np.concatenate([A._co(o)[0] for o in A.meshes(leo.head)])[:, 2].min() - z; leo.root.location.z -= lo - .004; X["drop"] = lo - .004; A.upd(); print("FOREHEAD gap before", lo, "TABLE", [[round(f(v[i] for v in [HT.matrix_world @ V(*c) for c in HT.bound_box]), 2) for f in (min, max)] for i in (0, 1)]); iv = leo.torso.matrix_world.inverted(); I3 = iv.to_3x3(); lo_ = lambda v, s: (v.x * A.sx(s), v.y, v.z)
        A.hang(leo, A.M(leo), "R")      # the far arm just hangs down behind the table
        for s, hx, hy in G_("h", (("L", .95, .50),)):
            sh = leo.arms[s].matrix_world.translation; q = V(leo.root.location.x + A.sx(s) * hx, sh.y - hy, z + .326); e = A.arm(leo, s, lo_(iv @ q, s), lo_(I3 @ V(.10 * A.sx(s), -1, -.05), s), lo_(I3 @ V(0, 0, 1), s), lo_(I3 @ V(1.0 * A.sx(s), .35, .35), s), "slab", free=False, bend=75); P_ = A.hand_pts(leo, s); print("HAND", s, "miss", round(e, 3), "above table", round(float(P_[:, 2].min()) - z, 3), "at", [round(c, 2) for c in q], "shoulder", [round(c, 2) for c in sh])
        print("HEAD IN LAPTOP", A.Solid(A.meshes(lp)).depth(np.concatenate([A._co(o)[0] for o in A.meshes(leo.head)]))[0], "px laptop", [int(v) for v in pbox([lp])] if sc.camera else "")
        nolegs(leo); [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith("TEEN_kleg")]; express(leo, "out_cold"); K3.page_set(lp, 1); next(o for o in lp.children_recursive if "cursor1" in o.name).hide_render = False; X["leo"] = leo; X["lap"] = lp
        shot(G_("c", (-4.1, -6.4, 3.05)), G_("a", (.43, 1.0, 3.05)), G_("lens", 34), [leo], key=430, fst=1.1, off=("lan0",))
    if w == "2":
        k_ = R2.sink(S); X0 = R2.KX; [setattr(o.data, "energy", 60) for o in bpy.data.objects if o.name == "k2_light"]; x = X0 + 2.35; leo = fig("TEEN", "sink", 0, (2.35, .18)); pot = K.get("old_teapot", s=.84); A.pose(leo, "stand"); m = A.M(leo); cu = K.get("cup", s=1.0); cu.location = leo.torso.matrix_world @ V(-.62, -(m.fr + .58 * m.L), m.sz * .70); A.upd(); print("CUP", A.hold(leo, cu, "L", None)); A._attach(cu, leo.props["handL"]); pot.location = (x + .68, -.46, 2.165); A.upd(); A.rest_on(leo, "R", (m.px * .95, -(m.fr + .62 * m.L), 0), 2.165, fwd=(-.05, -1, 0))
        express(leo, "cough"); ct = cu.matrix_world.translation; hc = hd(leo); print("CUP AT", ct, "FACE", hc); pf = K.get("steam_trail", path=((0, 0, .46), (-.10, -.02, .72), (.02, -.06, 1.02), (hc.x - .36 - ct.x, hc.y - .34 - ct.y, hc.z - .02 - ct.z), (hc.x - .62 - ct.x, hc.y - .30 - ct.y, hc.z + .62 - ct.z)), size=(.13, .20, .30, .46, .86), loc=tuple(ct)); X.update(leo=leo, pot=pot, puff=pf, cup=cu)
        A.look_at(leo, (x - .2, -6, 4.0), body_=0); lamp("moon", "AREA", (x - 3.4, -3.0, 6.0), 150, (.50, .66, 1), 2.0, (x, 1, 3.6)); lamp("pend", "SPOT", (x + .6, 1.4, 6.8), 420, (1, .72, .42), .4, (x + .3, 1.6, 2), 95); shot((x - .15, -6.9, 4.5), (x + .03, .7, 3.75), 36, [leo], fst=1.2, key=300, fill=330)
    if w == "3": leo = fig("TEEN", "booth4_leo", 0, (.0, -.05)); nolegs(leo); rg = V(.15, -.35, z + .06); X.update(leo=leo)      # open loop: no plate, no rangoon
    if w == "4":
        leo = fig("TEEN", "booth4_leo", 0, (.0, -.05)); nolegs(leo); py = -.28 if w == "4" else -.35; pl = K.get("small_plate", s=.92, loc=(.15, py, z + .003)); rg = K.get("rangoon", s=1.0); rg.location = (.15, py, z + .06); rg.rotation_euler = (0, 0, rad(20)); X.update(leo=leo, plate=pl, rangoon=rg)
    if w == "3":
        A.pose(leo, "arms_on_table", table=HT, wide=1.25, angle=-.5); leo.torso.rotation_euler.x = rad(13); A.pose(leo, "arms_on_table", table=HT, wide=1.25); A.look_at(leo, "camera", body_=0) if False else None; express(leo, "geeked"); P = []
        for i, (x, y, zz, r, tl) in enumerate(((-1.66, 1.5, 5.45, .74, 18), (1.80, 1.2, 5.78, .52, -14), (-2.9, .4, 3.75, .42, 0), (1.75, -.9, 6.55, .40, 0))):
            q = R.lantern(f"planet{i}", (x, y, zz), r, glow=1.15, detail=True, light=26); q.rotation_euler = (rad(tl * .4), rad(tl), i); P.append(q)
            for o in q.children_recursive:
                if o.name.endswith("_wire"): o.hide_render = True
                o.visible_shadow = False
            if i < 2: g = K.get("ring", r=r * 1.12, loc=(x, y, zz), col=("#FF7A3C", "#FF5C8A")[i]); g.rotation_euler = (rad(-16 + 6 * i), rad(tl + 6), 0); P.append(g)
        X["planets"] = P; hc = hd(leo); shot((.10, -7.9, 4.55), (.06, 1.6, 4.84), 53, [leo], off=("lan0", "lan1"), fst=1.1, key=330, fill=330, tint=(1.05, .92, .86)); rs = random.Random(8); dust = K3.soft_glow("k3_star", "#FFC46A", 2.6)
        fb = pbox([leo.head]); keep_ = [(fb[0] - 40, fb[1] - 60, fb[2] + 40, fb[3] + 30)] + [pbox([o]) for o in bpy.data.objects if o.type == "MESH" and o.name.lower().startswith(("pennant", "wall_clock", "clock"))]; print("KEEP", [tuple(int(v) for v in q) for q in keep_]); X["stars"] = []
        while len(X["stars"]) < 60:
            p = (rs.uniform(-3.2, 3.4), rs.uniform(-1.6, 2.4), rs.uniform(3.2, 7.4)); q = px([p])[0]; rr = rs.uniform(.008, .017)
            if not (0 < q[0] < W_ and 0 < q[1] < 1240) or any(k[0] - 16 < q[0] < k[2] + 16 and k[1] - 16 < q[1] < k[3] + 16 for k in keep_): continue
            o = K.lathe(f"star{len(X['stars'])}", [(0, -1), (.38, -.92), (.71, -.71), (.92, -.38), (1, 0), (.92, .38), (.71, .71), (.38, .92), (0, 1)], dust, None, n=20); o.scale = (rr * 1.6,) * 3; o.location = p; o.visible_shadow = False; X["stars"].append(o)
    if w == "4":
        A.pose(leo, "stand"); leo.torso.rotation_euler.x = rad(24); A.upd(); m = A.M(leo); iv = leo.torso.matrix_world.inverted(); I3 = iv.to_3x3(); T = V(.15, py, z + .42)
        for s in "RL":      # one finger from each side, straight at the rangoon
            sx_ = A.sx(s); q = T + V(sx_ * 1.52, .28, .46); d = (T - q).normalized(); a_, b_, c_ = iv @ q, I3 @ d, I3 @ V(sx_ * .25, -.2, 1); print("POINT", s, round(A.arm(leo, s, (a_.x * sx_, a_.y, a_.z), (b_.x * sx_, b_.y, b_.z), (c_.x * sx_, c_.y, c_.z), (1, .25, -.25), "point", bend=80), 3), "above table", round(float(A.hand_pts(leo, s)[:, 2].min()) - z, 2))
        A.look_at(leo, rg, body_=0, down=17); express(leo, "epiphany_red"); lm = K3.glow("k3_bolt", "#FFEFA8", 3.2)
        X["bolts"] = [K3.bolt("bolt0", (-2.1, -.9, 6.9), (-1.75, 3.0, 3.4), lm, w=.085, seed=3, jag=.07, branches=1), K3.bolt("bolt1", (2.0, -.9, 6.9), (2.35, 3.0, 5.0), lm, w=.085, seed=5, jag=.07, branches=1)]; [lamp(f"flash{i}", "POINT", (x, 2.2, 5.2), 200, (.80, .86, 1), .5) for i, x in enumerate((-1.9, 2.3))]
        shot((.30, -4.25, 4.05), (.10, 1.2, 4.10), 26, [leo], focus=(.15, -.3, 2.6), fst=3.2, off=("lan0",), key=330, fill=430); lamp("rgk", "AREA", (-1.2, -2.6, 4.2), 36, (1, .86, .66), .7, (.15, py, 2.2)); hf = hd(leo); lamp("face4", "SPOT", (.15, -3.2, 3.0), 260, (1, .88, .74), .35, tuple(hf + V(0, 0, -.1)), 22); print("RANGOON px", pbox([rg]))
    if w == "5":
        gp = fig("GRANDPA", "booth4_leo"); A.place(gp, dict(pos=(4.40, 2.45, SK.SEAT), rot=-26, seated=True, seat=SK.SEAT), table=TB["table4"]["obj"]); nolaid("table4"); [setattr(q, "hide_render", True) for q in [S["chairs"]["4s"], *S["chairs"]["4s"].children_recursive]]; nolegs(gp)
        A.pose(gp, "sit"); A.pose(gp, "arms_on_table", table=TB["table4"]["obj"], wide=.9); express(gp, "worried")
        leo, lp = seat(-12, (-.15, -.1), "godmode_red", lift=(.10, 0), lap_=-10, pages=(FULL,)); A.upd(); fl = K.get("flames", w=1.72, d=1.20, size=(.75, 1.35), count=20, front=.36, light=40); fl.location = lp.location; fl.rotation_euler = (0, 0, lp.rotation_euler.z + math.pi); X.update(leo=leo, gp=gp, lap=lp, fire=fl); A.look_at(gp, hd(leo), amount=.8, body_=0); h = hd(leo) + V(0, .55, 0); ca = V(-3.3, -7.2, 4.6); Q = []
        gold_, cy = K3.glow("k3_w1", "#FFD98C", 1.7), K3.glow("k3_w2", "#8FE0FF", 1.6)
        shot(ca, (1.52, 2.1, 4.42), 30.5, [leo, gp], focus=hd(leo), fst=1.4, key=330, fill=420, off=("lan0",)); TX = dict((t[0][:4], t) for t in K3.TEXTS); B = []
        for i, (k_, x_, y_, tl) in enumerate((("E = ", 112, 612, 14), ("a² +", 290, 505, 8), ("“To ", 636, 432, 0), ("π ≈ ", 934, 505, -8), ("F = ", 978, 612, -14))):      # an arc over his head on the empty ceiling
            t, f_, s_ = TX[k_]; dz = (at_px(x_, y_, 1.) - cam.matrix_world.translation).z; ds = min(8.6, (6.05 - cam.matrix_world.translation.z) / max(dz, .01)); p = at_px(x_, y_, ds); o = K3.words3d(f"word{i}", t, f_, s_ * 1.2 * ds / 8.6, gold_ if "“" in t else cy, None); o.location = p; o.rotation_euler = (cam.matrix_world.to_quaternion() @ Quaternion((0, 0, 1), rad(tl))).to_euler(); o.scale.z = .25; Q.append(o); B.append(pbox([o])); print("WORD", t, [int(v) for v in B[-1]])
        X["words"] = Q; X["mats"] = (gold_, cy); X["cam_q"] = cam.matrix_world.to_quaternion(); hb = pbox([gp.head]); no_lan(S, B + [(hb[0], hb[1] - 30, hb[2], hb[3])])
    if w == "5" and os.environ.get("GPCAM"):
        G = dict(c=(-2.6, -3.0, 3.75), a=(4.05, 2.72, 3.58), lens=43); G.update(json.loads(os.environ["GPCAM"])); [setattr(o, "hide_render", True) for o in X["words"]]
        shot(G["c"], G["a"], G["lens"], [gp], focus=hd(gp), fst=1.6, key=330, fill=420, off=("lan0",)); lamp("fireface", "SPOT", (1.6, .1, 3.3), 260, (.35, .60, 1), .5, tuple(hd(gp)), 34); print("GRANDPA px", [int(v) for v in pbox([gp.head])], "leo", [int(v) for v in pbox([leo.head])], "fire", [int(v) for v in pbox([fl])])
    if w == "6":
        leo = fig("TEEN", "booth4_left", -25, (.05, .75)); lp = lap(); lp.location = (.05, .05, z + .003); lp.rotation_euler = (0, 0, rad(-80)); K3.shut(lp); T = V(.35, 3.39, 4.7); leo.torso.rotation_euler = (rad(-20), 0, 0); A.upd(); m = A.M(leo); iv = leo.torso.matrix_world.inverted()
        for s, st, dz in (("R", .80, .02), ("L", .74, -1.30)):
            sh = V(m.px * A.sx(s), 0, m.sz); d = (iv @ T) - sh; d.normalize(); d.y = min(d.y, -.35 if s == "R" else -.80); d.normalize(); e = (d.x * A.sx(s), d.y, d.z); p = V(m.px, 0, m.sz + dz) + V(*e) * m.L * st; print("GUN", s, A.arm(leo, s, tuple(p), e, (1, 0, .05), (.8, .35, -.8), "point")); thumb(leo, s)
        A.look_at(leo, T, body_=0, amount=.62); leo.head.rotation_euler.x += rad(-4); express(leo, "smug_red"); X.update(leo=leo, lap=lp); shot((4.7, -6.3, 4.35), (-.74, 1.9, 3.95), 30.5, [leo], key=460, fst=1.3, off=("lan0",))
    if w == "hook":      # clip 8 framed tight on him: the same morning, laptop from behind, nothing readable
        G = json.loads(os.environ.get("HK", "{}")); leo, lp = seat(0, (.25, -.1)); packet(leo, -.50, .17, 22); c = G.get("c", (.02, -5.6, 4.62)); A.look_at(leo, c, body_=0, down=4); express(leo, "terror"); X.update(leo=leo, lap=lp); morning(leo, S); shot(c, G.get("a", (.26, 1.6, 3.96)), G.get("lens", 55), [leo], fst=1.3, key=300, fill=560, tint=DAY, off=("lan0",))
    if w == "hook" and os.environ.get("DEAD"):
        express(leo, "deadpan"); mx = float(os.environ["DEAD"])
        if mx: mom = behind(mx, 1.28, lp.matrix_world.translation + V(0, 0, .6), "flat", lean_=24, forearms=True, gap=.52); express(mom, "deadpan"); X["mom"] = mom; print("MOM px", [int(v) for v in pbox([mom.head])])
    if w == "7":
        leo, lp = seat(-14, (-.05, -.1), "exhausted", lap_=-24); A.pose(leo, "polite", side="R", table=HT); m = A.M(leo); packet(leo, -.50, .17, 22); A.upd(); K3.shut(lp, .42)
        A.arm(leo, "R", (m.px * .50, -(m.face + .42 * m.L), m.chin + m.hh * .52), (-.55, .10, .85), (.2, -1, .1), (.9, -.1, -.7), "mitt"); A.look_at(leo, (-1.6, -6, 3.3), body_=0); express(leo, "exhausted"); X.update(leo=leo, lap=lp); morning(leo, S); shot((-1.5, -6.9, 4.45), (.10, 2.3, 3.85), 40, [leo], key=305, fill=640, tint=DAY)
    if w == "9":
        leo, lp = seat(0, (.25, -.1)); packet(leo, -.50, .17, 22); c = (-.30, -6.6, 4.95); A.look_at(leo, c, body_=0); express(leo, "deadpan"); mom = behind(-1.72, 1.02, lp.matrix_world.translation + V(0, 0, .6), "flat", lean_=24, forearms=True, gap=.52, **({"out": O9.get("out", .40)} if w == "9_r2" else {})); express(mom, "deadpan"); X.update(leo=leo, lap=lp, mom=mom)
        morning(leo, S); shot(c, (-.42, 2.4, 3.90), 38, [leo, mom], fst=1.3, key=280, fill=560, tint=DAY, off=("lan0",))
    if w == "9_r2":      # Mom stands left of the wall column, Leo and the camera follow a little
        O9 = json.loads(os.environ.get("P9", "{}"))
        leo, lp = seat(0, (O9.get("leo", -.55), -.1)); packet(leo, -.50, .17, 22); D9 = O9.get("cam", -.95); c = (-.30 + D9, -6.6, 4.95); A.look_at(leo, c, body_=0); express(leo, "deadpan"); mom = behind(O9.get("mom", -2.95), O9.get("rise", 1.28), lp.matrix_world.translation + V(0, 0, .6), "flat", lean_=24, forearms=True, gap=.52, **({"out": O9.get("out", .40)} if w == "9_r2" else {})); express(mom, "deadpan"); X.update(leo=leo, lap=lp, mom=mom)
        for q in "LR":      # both hands beside each other on the rail, fingers over its front edge
            A.upd(); wx = mom.props["hand" + q].matrix_world.translation.copy(); wx.x += A.sx(q) * O9.get("hx", .30); wx.y = O9.get("hy", 3.42); f3 = V(-A.sx(q) * O9.get("hin", .45), -1, 0).normalized()
            for _ in range(4): mom.reach(q, wx, (mom.elbows[q].matrix_world.translation - mom.arms[q].matrix_world.translation).normalized()); mom.orient_hand(q, f3, (0, 0, 1)); A.upd(); wx.z += ED + .004 - A.hand_pts(mom, q)[:, 2].min()
        rg = K.get("rangoon", s=O9.get("rs", .62)); rg.location = (*O9.get("rg", (-1.75, -.62)), z + .004); rg.rotation_euler = (0, 0, rad(-25)); A.upd(); rg.location.z += z + .003 - min((o.matrix_world @ V(*q)).z for o in [rg, *rg.children_recursive] if o.type == "MESH" for q in o.bound_box); X["rangoon"] = rg
        morning(leo, S); shot(c, (-.42 + D9, 2.4, 3.90), O9.get("lens", 35.5), [leo, mom], fst=1.3, key=280, fill=560, tint=DAY, off=("lan0",)); print("RANGOON px", [int(v) for v in pbox([rg])], "laptop", [int(v) for v in pbox([lp])])
    A.upd()
    if save: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{H}/work/t_{w}.blend", compress=True); print("SAVED", w, flush=True)
    return X, S


if __name__ == "__main__":
    for w in sys.argv[1].split(","): run(w)
