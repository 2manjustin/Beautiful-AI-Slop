"""c2.py : Episode 4 clip 2 in motion (168 frames) -> work/pack/<code>.blend, work/built.json. Staging = ep4.py (own copy) v2; real motion blur in the render."""
import sys, os, math, json, time, hashlib, shutil, random
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, H); L4 = os.path.normpath(H + "/../../..").replace("\\", "/")
import ep4 as EP; from ep4 import *; import bpy, numpy as np
from mathutils import Quaternion, Euler
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")      # kit_env brings its own H
FPS, N = 24, 168; D = N / FPS; T_ = lambda f: (f - 1) / FPS; sm = lambda x: (lambda u: u * u * (3 - 2 * u))(max(0., min(1., x)))
def curves_of(o):
    a = o.animation_data.action
    try: return list(a.fcurves)
    except AttributeError: return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
def flat(o, kind="LINEAR"): [setattr(k, "interpolation", "CONSTANT" if "hide" in c.data_path else kind) for c in curves_of(o) for k in c.keyframe_points]
def key(o, p, f, v=None, **k): (setattr(o, p, v) if v is not None else None); o.keyframe_insert(p, frame=f, **k)
SEEN = []; MIX = float(os.environ.get("MIX", .5))      # head: share of the one-side-per-frame beat, the rest is smear (.7 = sharper)
LAND = .46                                                        # whip-pan comes to rest
loud = lambda t: .55 + .45 * sm((t - .3) / 5.6)                    # the scream grows
BURST = [.50]; 
while BURST[-1] < D: BURST.append(BURST[-1] + .50 - .16 * sm((BURST[-1] - .5) / 5.5))      # one ring pair each, closer and closer together
SWIPE = [1.00 + .92 * i for i in range(7)]                         # both thumbs, same frame
pulse = lambda t, w=.16: max([0.] + [math.exp(-(t - b) / w) * sm((t - b) / .05) for b in BURST if t > b])

def parent(S, n, mark, dz):      # places_ep4.phone_parent with a free phone height
    tb = S["tables"]["e2"]["obj"]; f = C4.make(n); A.place(f, mark, table=tb); p = C4.feed_phone(n); far, near = ("R", "L") if n == "dad4" else ("L", "R"); A.pose(f, "arms_on_table", table=tb, hands=near, reach=-.4, wide=.30 if n == "mum4" else 1.30); A._hold(f, p, far, "chest", face="in", tilt=18, table=tb, dz=dz); A.look_at(f, p, .8, body_=0); f.show("scroll"); return dict(f=f, phone=p, name=n, far=far, near=near)

def thumb(g):
    """a thumb on the far side of the phone: rooted in the holding hand, its tip lies on the screen; from the camera one sees it beside the phone's edge"""
    f, p = g["f"], g["phone"]; A.upd(); I = p.matrix_world.inverted(); h = np.array([I @ Vector(q) for q in A.hand_pts(f, g["far"])]); hx = h[:, 0].mean(); s = 1 if hx > 0 else -1; m = next(o for o in ms([f.props["hand" + g["far"]]])).data.materials[0]
    top = h[:, 2].max(); r = .082; e = PL.empty(f"{g['name']}_thumb", (s * (.25 + r + .006), -.035 - r - .012, top - .05), p); o = FS.block(f"{g['name']}_thumbm", (2 * r, 2 * r * .92, .30), (0, 0, .10), m, e, r * .86); g["thumb"], g["ts"] = e, s; print("THUMB", g["name"], "side", s, "hand x", round(h[:, 0].min(), 2), round(h[:, 0].max(), 2), "y", round(h[:, 1].min(), 2), round(h[:, 1].max(), 2), "top", round(top, 2)); return e
def thumb_deg(t):      # up along the screen: quick flick; then slowly back down
    a = 0.
    for s in SWIPE: a = max(a, sm((t - s) / .14) * (1 - sm((t - s - .24) / .42)))
    return a

def walk(ch):
    """the chair shuffles: every step it tips on to ONE front foot, which does not move, and turns a little about it. -> list of (time, matrix) function"""
    M0 = ch.matrix_world.copy(); foot = {s: Vector((s * .80, -.56, 0)) for s in (-1, 1)}; r = .105; st = []; t = .62; M = M0.copy(); i = 0; p0 = M0.translation.copy(); fwd = (M0.to_3x3() @ Vector((0, -1, 0))); y0 = M0.to_euler().z
    while t < D + .3:
        a = loud(t); d = .25 - .085 * sm((t - .6) / 5.); s = 1 if i % 2 else -1; P = M @ foot[s]; goal = p0 + fwd * (.34 * sm((t + d - .6) / 6.6)); best = None
        for q in (-1, 1):
            Y = Matrix.Translation(P) @ Matrix.Rotation(rad(q * 2.6 * a), 4, "Z") @ Matrix.Translation(-P) @ M; yaw = math.degrees(Y.to_euler().z - y0); c = (Y.translation - goal).length * 40 + .35 * yaw * yaw
            if best is None or c < best[0]: best = (c, q, Y)
        st.append((t, d, s, P, M.copy(), rad(best[1] * 2.6 * a), rad(1.33 * a))); M = best[2]; t += d; i += 1
    def at(t):
        for t0, d, s, P, M_, ya, ti in st[::-1]:
            if t >= t0:
                u = min(1, (t - t0) / d); k = math.sin(math.pi * u); R = M_.to_3x3(); dr = (R @ (foot[s])).normalized(); ax = Vector((0, 0, 1)).cross(dr); an = ti * k
                return Matrix.Translation((0, 0, r * math.sin(an))) @ Matrix.Translation(P) @ Matrix.Rotation(ya * sm(u), 4, "Z") @ Matrix.Rotation(an, 4, ax) @ Matrix.Translation(-P) @ M_
        return M0
    return at, [(a, b, tuple(c)) for a, b, _, c, *_ in st]

def hops(t0, H_, g, t1):
    """toy bounces one after the other: [(start, length, height)]"""
    o = []; t = t0; i = 0
    while t < t1: h = H_(t, i); L = 2 * math.sqrt(2 * h / g); o.append((t, L, h, i)); t += L + .02; i += 1
    return o
def hop_at(HP, t):
    for a, L, h, i in HP:
        if a <= t < a + L: u = (t - a) / L; return 4 * h * u * (1 - u), u, i
    return 0., 0., 0

def faces(f, name, state, painter):
    """picture sequence for the shown face; state(t) = hashable"""
    d = f"{H}/faces/{name}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); C = {}
    for i in range(1, N + 1):
        k = state(T_(i))
        if k not in C: C[k] = painter(*k)
        C[k].save(f"{d}/face_{i:04d}.png", compress_level=3)
    o = f.faces[("shown", False)][0]; im = bpy.data.images.load(f"{d}/face_0001.png", check_existing=False); im.name = f"faceseq_{name}"; im.source = "SEQUENCE"
    for nd in o.data.materials[0].node_tree.nodes:
        if nd.type == "TEX_IMAGE": nd.image = im; u = nd.image_user; u.frame_duration = N; u.frame_start = 1; u.frame_offset = 0; u.use_auto_refresh = True; u.use_cyclic = False
    print("FACES", name, len(C))
BCID = "BABY"
def wail(k, up):
    s0 = C4._shape
    def big(q, y, a, t, b, w, teeth, narrow=0., p=.72): m = (t + b) / 2; return s0(q, y, a * (1 + (k - 1) * .45), m + (t - m) * (1 + (k - 1) * .5), m + (b - m) * k, w, teeth, narrow, p)
    C4._shape = big
    try: return C4.paint(BCID, "baby_scream", 0., (0, 0), None, up)
    finally: C4._shape = s0

def build():
    X.clear(); X["cam"], X["tgt"] = start((W_, H_)); X["fo"] = bpy.data.objects.new("focus", None); sc = bpy.context.scene; sc.collection.objects.link(X["fo"]); sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
    S, MK, TB, T = room((10.5, .8)); B = PL.booth_two(S); T2 = TB["e2"]["obj"]; G = {n: parent(S, n, B["marks"][k], float(os.environ.get("DZ_" + n, z))) for n, k, z in (("mum4", "parent_a", .20), ("dad4", "parent_b", .42))}
    m = B["marks"]["highchair"]; ch = C4.highchair(m["pos"], m["rot"]); b = C4.baby(); C4.sit_baby(b, ch); C4.scream(b); A.upd(); X["S"] = S; [setattr(o, "hide_render", True) for o in pick("chair_4e")]
    eye1, at1 = V(3.3, .62, 4.8), V(11.0, .80, 3.02); shoot(eye1, at1, 39, hd(b), 1.6); hb = hd(b); W = PL.waves(hb + V(-.35, 0, -.1), eye1 + V(0, .1, -.45), "rings", n=len(BURST), every=.3, r0=.4, grow=.2, thick=.035); W["speed"] = 5.; W["len"] = 4.5
    [setattr(o, "hide_render", True) for o in pick("b2_pl", "b2_bao")]
    [thumb(g) for g in G.values()]; A.upd()
    for c in ("cup0", "cup1"):      # a little lighter against the night window
        for o in ms([B["props"][c]]):
            for sl in o.material_slots:
                m = sl.material.copy(); sl.material = m; nd = next((q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"), None)
                if nd: bc, em = nd.inputs["Base Color"], nd.inputs["Emission Color"]; em.default_value = bc.default_value; bc.is_linked and m.node_tree.links.new(bc.links[0].from_socket, em); nd.inputs["Emission Strength"].default_value = .14; m.cycles.emission_sampling = "NONE"
    MW = W["obj"].matrix_world.copy(); hp = EP.box([o for o in ms([b.head]) if "_headm" in o.name] or ms([b.head])); c0 = EP.px([MW @ V(0, .3, 0)])[0]; clear = 1.06 * math.hypot((hp[2] - hp[0]) / 2 * .93, (c0[1] - hp[1]) * .93); print("RING clear of the head from px radius", round(clear), "head", hp, "centre", [round(v) for v in c0[:2]])
    gy = [i * .1 for i in range(60)]; gv = [(lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1]))(*EP.px([MW @ V(0, y, 0), MW @ V(1, y, 0)])) for y in gy]; rpx = lambda y, k: k * float(np.interp(y, gy, gv))      # measured now, at the landed camera
    print("RING px radius at x 1,2,3,4,4.5:", [round(rpx(x + .2, .30 + .04 * min(x, 1.1) + .30 * max(0, x - 1.1))) for x in (1, 2, 3, 4, 4.5)])
    fbox = [EP.box([o for o in ms([g["f"].head]) if "_headm" in o.name]) for g in G.values()]; print("RING faces to spare", fbox)
    for i, (q, bs) in enumerate(W["rings"]):      # alpha = value x (0 on the parents' faces, soft edge), in picture coordinates
        nt = bs.id_data; N_ = nt.nodes; Lk = nt.links.new; tc = N_.new("ShaderNodeTexCoord"); sx = N_.new("ShaderNodeSeparateXYZ"); Lk(tc.outputs["Window"], sx.inputs[0]); va = N_.new("ShaderNodeValue"); va.name = "ringval"; last = va.outputs[0]
        def mt(op, a, b_=None, cl=False):
            n = N_.new("ShaderNodeMath"); n.operation = op; n.use_clamp = cl
            for j, v in enumerate((a, b_)):
                if v is None: continue
                if hasattr(v, "node"): Lk(v, n.inputs[j])
                else: n.inputs[j].default_value = v
            return n.outputs[0]
        for x0, y0, x1, y1 in fbox:
            cx, cy, rx, ry = (x0 + x1) / 2 / W_, 1 - (y0 + y1) / 2 / H_, (x1 - x0) * .50 / W_, (y1 - y0) * .52 / H_
            e = mt("POWER", mt("ADD", mt("POWER", mt("ABSOLUTE", mt("DIVIDE", mt("SUBTRACT", sx.outputs[0], cx), rx)), 3.), mt("POWER", mt("ABSOLUTE", mt("DIVIDE", mt("SUBTRACT", sx.outputs[1], cy), ry)), 3.)), 1 / 3)
            last = mt("MULTIPLY", last, mt("DIVIDE", mt("SUBTRACT", e, .97), .28, True))
        Lk(last, bs.inputs["Alpha"])
    # ---- camera
    d1 = at1 - eye1; yaw1 = math.atan2(d1.y, d1.x); dist = d1.length; dirn = d1.normalized()
    def cam(t):
        x = t / LAND; o = rad(74) * (1 - x) ** 2.4 if x < 1 else 0.; o -= rad(1.7) * math.sin(math.pi * min(1, max(0, (t - .30) / .50))) ** 2; e = eye1 - dirn * .20 * (1 - sm(t / D)) - V(.35, .25, 0) * (1 - sm(t / .5)); j = pulse(t, .10) * loud(t) * .009
        jj = V(0, math.sin(61 * t) * .6, math.sin(83 * t)) * j; dz = d1.z - .20 * (1 - min(1, x)) ** 2; return e + jj, e + jj * .3 + V(math.cos(yaw1 + o) * math.hypot(d1.x, d1.y), math.sin(yaw1 + o) * math.hypot(d1.x, d1.y), dz)
    for k in range(-1, N * 2 + 4):
        f = 1 + k / 2; e, a = cam(max(0, T_(f)) if f >= 1 else T_(f)); key(X["cam"], "location", f, e); key(X["tgt"], "location", f, a)
    flat(X["cam"]); flat(X["tgt"])
    # ---- light and view, for the frame it lands on
    H0 = [hd(f) for f in (G["mum4"]["f"], G["dad4"]["f"], b)]; mid = sum(H0, V(0, 0, 0)) / 3; SK.light(S, eye1, mid, **PL.rig(S, "booth_two")); print("HIDDEN", SK.clear_view(S, [cam(t)[0] for t in (0, .2, .5, 3, D)], H0, near=1.4))
    # ---- chair, baby, bowl
    ch.rotation_mode = "XYZ"; wk, ST = walk(ch); prev = ch.rotation_euler.copy()
    for k in range(0, N * 2 + 2):
        f = 1 + k / 2; M = wk(T_(f)); ch.location = M.translation; prev = M.to_euler("XYZ", prev); ch.rotation_euler = prev; ch.keyframe_insert("location", frame=f); ch.keyframe_insert("rotation_euler", frame=f)
    flat(ch); C4.scream(b); HZ = float(os.environ.get('HZ', 36)); hr = random.Random(5); hx = b.head_x if hasattr(b, "head_x") else b.head.location.x; wob = [hr.uniform(-1, 1) for _ in range(N + 3)]
    amp = lambda t: float(os.environ.get("AMP", 1.3)) * loud(min(t, 6.2)) * (.72 + .28 * pulse(t, .25)) * (.35 + .65 * sm(t / .5))
    for i in range(1, N + 1):
        for k in range(-8, 8):
            f = i + k / 16; t = T_(f); a = amp(max(0, t)); s = MIX * math.cos(2 * math.pi * HZ / 3 * t) + (1 - MIX) * math.cos(2 * math.pi * HZ * t); w = 0; b.head.rotation_euler = (rad(-9 + 1.3 * a * math.sin(2 * math.pi * HZ * t + math.pi) + 1.5 * math.sin(5.1 * t)), rad(2.6 * a * (s + w)), rad(4.6 * a * (s + w))); b.head.location.x = hx + .018 * a * (s + w); b.head.keyframe_insert("rotation_euler", frame=f); b.head.keyframe_insert("location", index=0, frame=f)
        t = T_(i)
        for s_, q in (("R", 1), ("L", -1)): b.arms[s_].rotation_euler = Euler((rad(-12 - 9 * loud(t) * math.sin(6.283 * 2.1 * t + (q > 0) * 1.9)), rad(-q * (138 + 9 * loud(t) * math.sin(6.283 * 2.6 * t + (q > 0) * 2.4))), 0), "XYZ"); b.arms[s_].keyframe_insert("rotation_euler", frame=i)
    flat(b.head); [flat(b.arms[s_]) for s_ in "RL"]
    for o in ms([b.head]): o.cycles.use_motion_blur = True; o.cycles.motion_steps = 4
    bowl = next(o for o in ch.children_recursive if o.name.endswith("_bowl")); b0 = bowl.location.copy(); rl = random.Random(3); BH = []
    for (t0, d, p), (t1, *_) in zip(ST, ST[1:]): h = min(.13 * loud(t0), 16 * (d * .9) ** 2 / 8); BH.append((t1 - .001, 2 * math.sqrt(2 * h / 16), h, len(BH)))
    dz_ = [rl.uniform(-.03, .03) for _ in range(len(BH) + 2)]; ang = [rl.uniform(-.25, .25) for _ in range(len(BH) + 2)]
    for k in range(0, N * 2 + 2):
        f = 1 + k / 2; z, u, i = hop_at(BH, T_(f)); j = i if u else max([q[3] + 1 for q in BH if q[0] <= T_(f)] or [0]); lp = lambda L_: (L_[i] + (L_[i + 1] - L_[i]) * u if u else L_[min(j, len(L_) - 1)]); r_ = rad(9) * math.sin(math.pi * u) * (-1) ** i * loud(T_(f)); bowl.location = b0 + V(lp(dz_), lp(dz_[::-1]) * .3, z + .19 * abs(math.sin(r_)) * (1 if u else 0)); bowl.rotation_euler = (0, r_, lp(ang)); bowl.keyframe_insert("location", frame=f); bowl.keyframe_insert("rotation_euler", frame=f)
    flat(bowl)
    # ---- the parents' cups, ever higher, one up while the other is down
    top = float(os.environ.get("HOP", 2.0)); CH = {}
    for c, y_ in (("cup0", 1.14), ("cup1", .46)): B["props"][c].location.x, B["props"][c].location.y = 13.2, y_      # the strip of table where the whole way up is free of arms (work/lane.py)
    A.upd()
    for c, t0, sg in (("cup0", .80, 1), ("cup1", 1.12, -1)):
        o = B["props"][c]; l0 = o.location.copy(); HP = CH[c] = hops(t0, lambda t, i: .10 + (top - .10) * sm((t - .9) / 2.2) * (.90 + .10 * (i % 2)), 19., D)
        for k in range(0, N * 2 + 2): f = 1 + k / 2; z, u, i = hop_at(HP, T_(f)); r_ = rad(13) * math.sin(math.pi * u) * (-1) ** i; o.location = l0 + V(0, 0, z + .16 * abs(math.sin(r_))); o.rotation_euler = (r_, r_ * .5 * sg, 0); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        flat(o)
    # ---- parents: calm breath, thumbs, eyes; the scream only rattles their heads a little
    for n, g in G.items():
        f, e, s = g["f"], g["thumb"], g["ts"]; h0 = f.head.rotation_euler.copy(); ph = .4 if n == "mum4" else 1.7
        for i in range(1, N + 1):
            t = T_(i); q = pulse(t, .13) * loud(t); f.head.rotation_euler = (h0.x + rad(.7 * math.sin(6.283 * t / 3.4 + ph) + .8 * thumb_deg(t)), h0.y + rad(.9 * q * math.sin(58 * t + ph)), h0.z + rad(.5 * math.sin(6.283 * t / 4.6 + ph))); f.head.keyframe_insert("rotation_euler", frame=i)
        for k in range(0, N * 2 + 2): F = 1 + k / 2; u = thumb_deg(T_(F)); e.rotation_euler = (0, rad(-s * (58 - 46 * u)), 0); e.keyframe_insert("rotation_euler", frame=F)
        flat(f.head); flat(e)
        bl = dict(mum4=(2.35, 5.0), dad4=(3.55, 6.05))[n]; gz = f._gaze if hasattr(f, "_gaze") else (0, 0)
        def state(t, bl=bl): u = thumb_deg(t); bk = max(math.sin(math.pi * min(1, max(0, (t - x) / .17))) for x in bl); return (round(bk * 5) / 5, round(1.4 * u * 5) / 5)
        faces(f, n, state, lambda bk, gy, n=f.cid: C4.paint(n, "scroll", bk if bk > .46 else 0., (0, gy)))
    globals().__setitem__("BCID", b.cid); faces(b, "BABY", lambda t: (round((.92 + .10 * loud(t) + .13 * pulse(t, .20) + .16 * sm((t - 6.15) / .4)) * 40) / 40, round(1.5 * pulse(t, .2) * 4) / 4), wail)
    # ---- rings
    va_ = lambda bs: bs.id_data.nodes['ringval'].outputs[0]
    dr_ = lambda t: .08 + .36 * sm((t - .6) / 6.6); fly = lambda u: .30 + .04 * min(u, 1.1) + .30 * max(0, u - 1.1)
    for i, (q, bs) in enumerate(W["rings"]):
        t0 = BURST[i]; cl_ = clear * (1 + .07 * sm(t0 / D)); xv = next(z / 50 for z in range(1, 400) if rpx(z / 50 + dr_(t0), fly(z / 50)) > cl_); t0 -= xv / W["speed"]; SEEN.append((round(BURST[i], 2), round(xv, 2)))      # launched unseen, so that it shows at the burst
        for fr in range(1, N + 2):
            x = (T_(fr) - t0) * W["speed"]; end = W["len"]; on = xv < x < end; a = sm((x - xv) / .55) * min(1, max(0, end - x) / 2.0); off = dr_(BURST[i]); k_ = fly(max(0, x))
            if x < -.8 or x > end + .8: 
                if fr not in (1,): continue
            for j, o in enumerate(q):
                o.location = (0, x + off, 0); o.scale = (k_,) * 3; o.hide_render = o.hide_viewport = not on; o.data.bevel_depth = W["thick"] * (1, .42)[j] / k_ * .55 * (1 - .10 * max(0, x)); [o.keyframe_insert(p, frame=fr) for p in ("location", "scale", "hide_render", "hide_viewport")]; o.data.keyframe_insert("bevel_depth", frame=fr)
            for sk, v in ((va_(bs), .86 * a), (bs.inputs["Emission Strength"], .35 + .35 * a)): sk.default_value = v; sk.keyframe_insert("default_value", frame=fr)
        for o in q: flat(o); flat(o.data)
        flat(next(m for m in bpy.data.materials if m.node_tree and bs.id_data == m.node_tree).node_tree)
    print("BAKE", FE.bake([b, G["mum4"]["f"], G["dad4"]["f"]], 1, N)); r = sc.render; r.use_motion_blur = True; r.motion_blur_shutter = .5; r.motion_blur_position = "CENTER"
    return S, B, G, ch, b, W, T2, ST, CH, bowl, wk

def bvh(objs):
    from mathutils.bvhtree import BVHTree; return EP.tree(objs)
def measure(S, B, G, ch, b, W, T2, ST, CH, bowl, wk):
    sc = bpy.context.scene; R = {k: [] for k in ("foot_z", "slide", "ring_cut", "cup_cut", "thumb", "table", "par_table_px", "bowl", "tray_baby", "chair_other", "handslide")}; caps = [o for o in ms([ch]) if "_cap" in o.name]; last = None; lh = None; scr = {}; cups = [B["props"][c] for c in ("cup0", "cup1")]; body_ = {n: ms([g["f"].root]) for n, g in G.items()}; low = lambda o: min((o.matrix_world @ v.co).z for v in o.data.vertices)
    cup_px = []; P0 = {}; cen = lambda o: o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)
    track = {"mum head": [G["mum4"]["f"].head], "dad head": [G["dad4"]["f"].head], "baby head": [b.head], "tray": [C4.tray_of(ch)]}; J = {k: [] for k in track}; near = []
    for f in range(1, N + 1):
        sc.frame_set(f); t = T_(f); z = [low(o) for o in caps]; R["foot_z"].append(min(z)); pt = [o.matrix_world @ Vector((0, 0, 0)) for o in caps]
        if last: R["slide"].append((max([(p - q).to_2d().length for p, q, a_, c_ in zip(pt, last[0], z, last[1]) if a_ < .002 and c_ < .002] or [0]), f))
        last = (pt, z); rings = [o for q, _ in W["rings"] for o in q if not o.hide_render]
        if rings:
            tr = bvh(rings); hit = [o.name for o in ms([ch, b.root]) + body_["mum4"] + body_["dad4"] + [q for g in G.values() for q in ms([g["phone"]])] if tr.overlap(bvh([o]))]
            if hit: R["ring_cut"].append((f, hit[:4]))
        if f % 2:
            oth = [o for n in body_ for o in body_[n]] + [q for g in G.values() for q in ms([g["phone"]])] + ms([ch]) + pick("lantern", "b2_plate", "b2_pl", "b2_bao"); ot = bvh(oth); c_ = bvh(ms(cups))
            if c_.overlap(ot): R["cup_cut"].append((f, [o.name for o in oth if c_.overlap(bvh([o]))][:4]))
            if bvh(ms([cups[0]])).overlap(bvh(ms([cups[1]]))): R["cup_cut"].append((f, "each other"))
            for n, g in G.items():
                if bvh(ms([g["thumb"]])).overlap(bvh([o for o in ms([g["phone"]]) if "thumb" not in o.name])): R["thumb"].append((f, n))
                if bvh(ms([g["thumb"]])).overlap(bvh([o for o in body_[n] if not any(q in o.name for q in ("_cf", "_cup", "_armm", "thumb")) and o not in ms([g["phone"]])])): R["thumb"].append((f, n, [o.name for o in body_[n] if "thumb" not in o.name and o not in ms([g["phone"]]) and bvh(ms([g["thumb"]])).overlap(bvh([o]))] if f < 3 else ""))
            x = bvh(ms([ch])).overlap(bvh([o for n in body_ for o in body_[n]] + ms([T2]) + pick("booth_e2")))
            if x: R["chair_other"].append(f)
            if bvh([bowl]).overlap(bvh([o for o in ms([b.root])])): R["bowl"].append((f, "baby"))
        cup_px.append([[int(v) for v in EP.px([cen(ms([c])[0])])[0][:2]] for c in cups])
        for k, r_ in track.items(): J[k].append(EP.px([r_[0].matrix_world @ Vector((0, 0, .3))])[0][:2])
        cw = min((low(o) for c in cups for o in ms([c])), default=0); R["table"].append(cw)
    print("M foot lowest", round(min(R["foot_z"]), 4), "worst slide of a foot on the floor", max(R["slide"])); print("M ring cuts", R["ring_cut"][:12], len(R["ring_cut"])); print("M cup cuts", R["cup_cut"][:10], len(R["cup_cut"])); print("M thumb", R["thumb"][:6], len(R["thumb"])); print("M chair touches others", R["chair_other"][:8]); print("M bowl", R["bowl"][:6]); print("M cup lowest", round(min(R["table"]), 4), "table", round(A.table_z(T2), 4)); print("M cups px every 6th", cup_px[12::6])
    for k, q in J.items(): d = [math.dist(a, c) for a, c in zip(q[14:], q[15:])]; print("M px/frame after landing", k, "max", round(max(d), 1), "at f", d.index(max(d)) + 16, "mean", round(sum(d) / len(d), 1))
    print("M chair end", [round(v, 3) for v in ch.matrix_world.translation], "baby head box f20", (sc.frame_set(20), EP.box(ms([b.head])))[1], "f168", (sc.frame_set(168), EP.box(ms([b.head])))[1]); dg = bpy.context.evaluated_depsgraph_get()
    for f in (12, 20, 60, 110, 168):      # which part of the table and of the parents' overlap with it can be seen
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); c = X["cam"]; tr, br, bl, tl = [c.matrix_world @ v for v in c.data.view_frame(scene=sc)]; o0 = c.matrix_world.translation.copy(); n = {}
        for y in range(600, 1700, 8):
            for x in range(4, W_, 8):
                d = (tl + (tr - tl) * (x / W_) + (bl - tl) * (y / H_) - o0).normalized(); s0 = o0
                for _ in range(14):
                    ok, loc, nn, ix, ob, mw = sc.ray_cast(dg, s0, d)
                    if not ok or not (ob.hide_render or not ob.visible_camera or ob.name.startswith("wave")): break
                    s0 = loc + d * .002
                if ok and ob.name.startswith("table_e2"): n.setdefault("table", []).append((x, y))
        print("M visible table f", f, len(n.get("table", [])), n.get("table", [])[:6])

def main():
    t0 = time.time(); R = build(); sc = bpy.context.scene; A.upd()
    if not os.environ.get("NOM"): measure(*R)
    sc.frame_set(1); d = H + "/work"; code = hashlib.md5(f"c2{time.time()}".encode()).hexdigest()[:10]; shutil.rmtree(d + "/pack", ignore_errors=True); bpy.context.preferences.filepaths.save_version = 0; raw = d + "/build.blend"; bpy.ops.wm.save_as_mainfile(filepath=raw); sys.path.insert(0, L4 + "/S5/studio_farm"); import portable; portable.make_portable(raw, d + "/pack", code); os.remove(raw)
    json.dump(dict(code=code, frames=N, camera="moving", bursts=BURST, rings_seen=SEEN, swipes=SWIPE, steps=[s[0] for s in R[7]], cups={k: [[a, a + L] for a, L, *_ in v] for k, v in R[8].items()}), open(d + "/built.json", "w")); print("BUILT", code, round(time.time() - t0))
main()
