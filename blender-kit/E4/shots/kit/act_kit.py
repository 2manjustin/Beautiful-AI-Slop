"""act_kit.py - named poses for ANY figure of figure_e (adult, child, old, custom) at ANY place, and hands that really meet what they hold.
  place(f, mark)                      mark = dict(pos, rot, seated[, seat, table])    look_at(f, target)     expr(f, "smile", talk)
  pose(f, name, **options)            poses() lists the names; options: table=, target=, side="R", prop=, other=, look=
  hold(f, prop, hand="R"|"L"|"both"|"auto", at="chest"|"low"|"up"|"mouth"|"side"|None|(x,y,z) world)   None = the hand goes to the prop where it stands
  wear(f, backpack)   let_go(f, prop)   check(f, props, solids) -> measured gaps / overlaps   key(f, frame, props) -> plain keyframes   snap(f) / load(f, state)
All positions inside poses are body coordinates of the torso empty (x outward, -y forward, z up from the hips) built from the figure's own
measurements, then pushed out of torso, head, legs, table and prop by measuring the real meshes. No handlers or drivers are added."""
import inspect, math, random
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import brick_engine as E, figure_e as FE
rad = math.radians
HOLE = getattr(FE, "HOLE", {}).get("cup", (.175, .16, 41, 0, -.67, .49, -1.185))
OPEN = rad(HOLE[2])            # direction of the gap in the C-hand, from the finger line towards the palm
POSES = {}


def pose_(fn): POSES[fn.__name__.strip("_")] = fn; return fn
def poses(): return sorted(POSES)
def upd(): bpy.context.view_layer.update()


class M:
    """measurements of a figure in torso units"""
    def __init__(s, f):
        s.k = f.root.scale.x; a = f.arms["R"]; s.px = abs(a.location.x); s.sz = a.location.z; s.th = f.th; s.L1, s.L2 = f.L1, f.L2; s.L = f.L1 + f.L2; s.fr = f.S["Dt"] / 2; s.aw = f.aw; s.half = s.px - f.aw / 2
        o = arm_mesh(f, "R"); ys = [v.co.y for v in o.data.vertices]; s.ad = max(ys) - min(ys); c = f.hands["R"].get("cup") or f.hands["R"]["mitt"]; s.w = -min(v[2] for v in c.bound_box) / (-HOLE[6] if "cup" in f.hands["R"] else 1.03); s.hole = -HOLE[4] if "cup" in f.hands["R"] else .58
        h = f.head; s.chin = h.location.z + f.CH * h.scale.z; s.hh = f.hh * h.scale.z; s.face = f.hd / 2 * h.scale.y; s.hw = f.hw / 2 * h.scale.x


def arm_mesh(f, side): return next(o for o in f.arms[side].children if o.type == "MESH" and "_armm" in o.name)
def sx(side): return 1 if side == "R" else -1
def other(side): return "L" if side == "R" else "R"


# ------------------------------------------------------------------ measuring
def _co(o, dg=None):
    dg = dg or bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(n, 3); mw = np.array(o.matrix_world); a = a @ mw[:3, :3].T + mw[:3, 3]; P = [tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear(); return a, P


def meshes(x):
    """every visible, solid mesh under an object / list / figure"""
    if x is None or isinstance(x, (int, float)): return []
    if isinstance(x, (list, tuple, set)): return [m for q in x for m in meshes(q)]
    if hasattr(x, "root"): x = x.root
    return [o for o in [x, *x.children_recursive] if o.type == "MESH" and not o.hide_render and "steam" not in o.name]


class Solid:
    def __init__(s, objs):
        V, F, b = [], [], 0; dg = bpy.context.evaluated_depsgraph_get(); s.names = []
        for o in objs:
            a, P = _co(o, dg); a0 = a; a = a - a.mean(0); vol = sum(float(np.dot(a[p[0]], np.cross(a[p[i]], a[p[i + 1]]))) for p in P for i in range(1, len(p) - 1)) if len(P) < 6000 and "_torso" not in o.name else 1
            if vol < 0: P = [p[::-1] for p in P]      # some tubes are wound inside out
            a = a0; V.append(a); F += [tuple(i + b for i in p) for p in P]; b += len(a)
        s.ok = b > 0
        if s.ok: A = np.concatenate(V); s.lo, s.hi = A.min(0), A.max(0); s.t = BVHTree.FromPolygons(A.tolist(), F)
    def depth(s, P):
        """deepest point of P inside -> (depth, push-out vector)"""
        best, push = 0.0, Vector()
        if not s.ok or not len(P): return best, push
        Q = P[((P > s.lo) & (P < s.hi)).all(1)]
        for p in Q[:: max(1, len(Q) // 500)]:
            l, n, i, d = s.t.find_nearest(p.tolist())
            if l is not None and d > best and (Vector(p.tolist()) - l).dot(n) < 0 and (Vector(p.tolist()) - l).dot(n) < -.35 * d: best, push = d, l - Vector(p.tolist())
        return best, push
    def gap(s, P):
        """smallest distance from P to the surface (0 when touching or inside)"""
        if not s.ok or not len(P): return 9.0
        return min(0 if (Vector(p) - q[0]).dot(q[1]) < 0 else q[3] for p in P[:: max(1, len(P) // 1500)].tolist() for q in [s.t.find_nearest(p)])


def hand_obj(f, side): return next(o for o in f.hands[side].values() if not o.hide_render)
_HP = {}
def hand_pts(f, side):
    """points spread evenly over the hand's surface (its flat faces have hardly any vertices), world space"""
    o = hand_obj(f, side); key = (o.data.name, len(o.data.vertices))
    if key not in _HP:
        me = o.data; me.calc_loop_triangles(); V = np.array([v.co[:] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles]); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; A = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; r = np.random.RandomState(1); n = 1400; k = r.choice(len(T), n, p=A / A.sum()); u, v = r.rand(n), r.rand(n); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; P = a[k] + (b[k] - a[k]) * u[:, None] + (c[k] - a[k]) * v[:, None]; _HP[key] = np.concatenate([P, V[:: max(1, len(V) // 500)]])
    m = np.array(o.matrix_world); return _HP[key] @ m[:3, :3].T + m[:3, 3]
def fore_pts(f, side, t0=.30):
    a = _co(arm_mesh(f, side))[0]; e = np.array(f.elbows[side].matrix_world.translation); w = np.array(f.props["hand" + side].matrix_world.translation); d = w - e; t = (a - e) @ d / (d @ d); a = a[t > t0]
    if not len(a): return a
    c = a.mean(0); return np.concatenate([a, a * .5 + c * .5, (a + e + (w - e) * .5) / 2])


def body(f, side=None):
    """solids an arm must stay out of: torso, head, hair, legs (and the other forearm)"""
    n = f.name; o = [m for m in meshes(f) if any(k in m.name for k in ("_torso_m", "_headm", "_legm", "_kleg", "_khem", "_ktail", "_flap", "_hemrib", "_pelvis"))]
    return Solid(o)


# ------------------------------------------------------------------ arms
def W(f, p, side="R"): return f.torso.matrix_world @ Vector((p[0] * sx(side), p[1], p[2]))
def D(f, v, side="R"): return (f.torso.matrix_world.to_3x3() @ Vector((v[0] * sx(side), v[1], v[2]))).normalized()


def _limit(fa, d, deg):
    """turn d towards the forearm direction fa until the wrist bends no more than `deg`"""
    a = math.degrees(fa.angle(d)); return d if a <= deg else Vector(fa).slerp(d, deg / a) if a < 179 else fa


def arm(f, side, p, fwd=None, back=None, pole=(.25, .1, -1), kind="mitt", solids=(), free=True, tries=9, tol=.012, bend=52):
    """wrist to body point p; the hand points along fwd (None = along the forearm), back of the hand towards `back`. free = push out of the body"""
    if kind == "point": point_hand(f, side)
    f.set_hand(side, kind); q = W(f, p, side); S = [body(f)] + list(solids) if free else list(solids)
    for i in range(tries):
        err = f.reach(side, q, D(f, pole, side)); fa = (f.props["hand" + side].matrix_world.translation - f.elbows[side].matrix_world.translation).normalized(); f.orient_hand(side, fa if fwd is None else _limit(fa, D(f, fwd, side), bend), D(f, back or (0, -1, .2), side))
        P = np.concatenate([hand_pts(f, side), fore_pts(f, side)]); d, v = max((s.depth(P) for s in S), key=lambda x: x[0], default=(0, Vector()))
        if d < tol: break
        q = Vector(f.props["hand" + side].matrix_world.translation) + v * 1.08
    return err


def rest_on(f, side, p, z, fwd=(-.25, -1, 0), pole=(.5, .3, -.6), kind="slab", solids=()):
    """hand lies flat on a level surface at world height z: starts above, sinks until the mesh touches. The elbow is lifted when the cuff would keep the hand in the air"""
    k = f.root.scale.x; m = M(f); B = body(f); f.set_hand(side, kind); best = None
    def go(pole):
        q = W(f, p, side); q.z = z + max(m.ad / 2, .5 * m.w) * k + .10
        for i in range(8):
            f.reach(side, q, D(f, pole, side)); u = f.torso.matrix_world.to_3x3() @ Vector((fwd[0] * sx(side), fwd[1], 0)); u.z = 0; f.orient_hand(side, u, (0, 0, 1)); H, A = hand_pts(f, side), fore_pts(f, side, .55); low = min(H[:, 2].min(), A[:, 2].min()); d, v = B.depth(np.concatenate([H, A]))
            for s in solids:
                d2, v2 = s.depth(np.concatenate([H, A]))
                if d2 > d: d, v = d2, v2
            a = Vector(f.props["hand" + side].matrix_world.translation); q = a.copy(); q.z += z + .004 - low
            if d > .012: v.z = max(0, v.z) * .2; q += v * 1.1
            elif abs(low - z - .004) < .006: break
        return abs(float(H[:, 2].min()) - z) + max(0, d - .012) * 2
    for pl in (pole, (.9, .2, .05), (1, .1, .6), (.6, .5, 1)):
        g = go(pl)
        if best is None or g < best[0] - .004: best = (g, pl)
        if best[0] < .015: break
    return go(best[1])


def point_hand(f, side):
    """adds a pointing hand (fist + one finger) in the style of the figure's own hands"""
    if "point" in f.hands[side]: return
    m = M(f); w = m.w; h = f.props["hand" + side]; o = FE.mitt(f"{f.name}_point{side}", w, w * .92, f.skin, h, "slab"); me = o.data.copy(); o.data = me
    for v in me.vertices: v.co.z *= .80 if v.co.z < 0 else 1      # a shorter fist lets the finger stand out
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); r = .165 * w; n = 16; prev = None; L = [(-.50, 1.04), (-1.15, 1), (-1.52, .93), (-1.62, .80), (-1.68, .52), (-1.70, .16)]
    for z, q in L:
        ring = [bm.verts.new((r * q * 1.12 * math.cos(6.2832 * i / n), -.12 * w + r * q * math.sin(6.2832 * i / n), z * w)) for i in range(n)]
        if prev: [bm.faces.new((prev[i], ring[i], ring[(i + 1) % n], prev[(i + 1) % n])) for i in range(n)]
        prev = ring
    bm.faces.new(prev); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); [setattr(p, "use_smooth", True) for p in me.polygons]; f.hands[side]["point"] = o


def grasp_hand(f, side, r):
    """adds a C-hand opened to radius r (torso units), for cups, cans and other round bodies too thick for the normal hole: one finger in front, one behind"""
    m = M(f); w = m.w; q = min(.40, r / w); n = f"grasp{q:.3f}"; cz = -(.44 + q)
    if n not in f.hands[side]:
        old = FE.HOLE["arch"]; FE.HOLE["arch"] = (q, q * .97, 0, 0, cz, min(.60, q + .20), cz - q * .62)
        o = FE.mitt(f"{f.name}_{n}{side}", w, w * .54, f.skin, f.props["hand" + side], "arch", wrist=round(q * 1e-3, 6)); FE.HOLE["arch"] = old; f.hands[side][n] = o
    return n, -cz


def zero(f):
    f.torso.rotation_euler = (0, 0, 0); f.head.rotation_euler = (0, 0, 0)
    for s in "LR": f.arms[s].rotation_euler = (0, 0, 0); f.elbows[s].rotation_euler = (0, 0, 0); f.props["hand" + s].rotation_euler = (0, 0, 0)
    upd()


# ------------------------------------------------------------------ place, look, face
def legs(f, seated, deg=62):
    if hasattr(f, "use_knees"): f.sit(deg if seated else 0, 4 if seated else 0, True if seated else None)
    elif hasattr(f, "sit"): f.sit(deg if seated else 0)
    else: [setattr(f.legs[s], "rotation_euler", (rad(-62 if seated else 0), 0, 0)) for s in "LR"]


def settle(f, seat, floor=0.0):
    """hips on a surface at world height seat, knees bent, soles on the floor when the legs are long enough"""
    if hasattr(f, "sit_on"): f.sit_on(seat, floor)
    else: legs(f, True); f.root.location.z = seat + (.36 - f.hips_z) * f.root.scale.x
    upd(); return f.root.location.z


def table_z(t): return None if t is None else float(t) if isinstance(t, (int, float)) else float(max(_co(o)[0][:, 2].max() for o in meshes(t)))


def place(f, mark, seated=None, table=None, boost=True):
    """stand or seat a figure on a mark: dict(pos=(x, y[, z]), rot, seated, seat=height of the cushion). A small person at a table is raised until
    the shoulders clear the table top (cushion or booster, hidden by the table). rot: 0 faces -Y"""
    p = mark["pos"]; st = mark.get("seated", False) if seated is None else seated; k = f.root.scale.x; legs(f, st); z = p[2] if len(p) > 2 else 0; table = table if table is not None else mark.get("table"); f._table = table
    if st:
        seat = mark.get("seat", z or 1.32); z = settle(f, seat); t = table_z(table); m = M(f); need = 0 if t is None or not boost else t + .62 * k - (z + (f.hips_z + m.sz) * k)
        if need > 0: z = settle(f, seat + need)
    if st and t is not None:      # thighs stay below the table top (about .13 thick) instead of coming up through it
        K_ = [float(_co(o)[0][:, 2].max()) for o in meshes(f) if "_kleg" in o.name or "_legm" in o.name]
        if K_: z -= min(.24, max(0, max(K_) - (t - .15)))
    f.root.location = (p[0], p[1], z); f.root.rotation_euler = (0, 0, rad(mark.get("rot", 0))); f._seated = st; upd(); return f


def aim_point(t):
    if hasattr(t, "root"): return t.head.matrix_world @ Vector((0, -t.hd / 2, t.CH + t.hh * .55))
    if hasattr(t, "matrix_world"): B = [o.matrix_world @ Vector(c) for o in meshes(t) or [] for c in o.bound_box]; return sum(B, Vector()) / len(B) if B else t.matrix_world.translation.copy()
    return Vector(t)


def look_at(f, target, amount=1.0, body_=.25, max_yaw=62, down=20, up=22):
    """turn the head to a figure, object or point; the body takes over `body_` of the turn when it is large. Returns what is left over (degrees)"""
    upd(); eye = f.head.matrix_world @ Vector((0, 0, f.CH + f.hh * .5)); d = f.torso.matrix_world.to_3x3().inverted() @ (aim_point(target) - eye); y = math.degrees(math.atan2(d.x, -d.y)); q = math.degrees(math.atan2(-d.z, math.hypot(d.x, d.y))); t = 0
    if abs(y) > 35 and body_: t = y * body_; f.torso.rotation_euler.z += rad(t * amount); y -= t
    c = max(-max_yaw, min(max_yaw, y)); f.head.rotation_euler = (rad(max(-up, min(down, q)) * amount), f.head.rotation_euler.y, rad(c * amount)); upd(); return abs(y - c)


FACE = {"happy": "smile", "laugh": "grin", "calm": "smile", "surprised": "shock", "scared": "worried", "tired": "half", "asleep": "blink", "sly": "smirk", "mad": "angry", "cry": "sad", "wow": "open", "neutral": "flat", "content": "squint"}
def expr(f, name, talk=False): f.show_face(FACE.get(name, name), talk)


# ------------------------------------------------------------------ holding
def grips(o): return [c for c in o.children_recursive if "grip" in c]
def size(o):
    P = np.concatenate([_co(m)[0] for m in meshes(o)]); return P.min(0), P.max(0)


def _hand_frames(g, m):
    """candidate world rotations of the hand for a grip"""
    G = g.matrix_world.to_3x3().normalized(); X, O = G.col[0].copy(), G.col[1].copy(); out = []
    for s in (1, -1):
        x = X * s; n = x.cross(O)
        if g["grip"] == "grasp": out.append(Matrix((x, (-O).cross(x), -O)).transposed())
        elif g["grip"] == "palm": out += [Matrix((x, O, x.cross(O))).transposed(), Matrix((n, O, n.cross(O))).transposed()]
        else: y = O * math.sin(OPEN) + n * math.cos(OPEN); out.append(Matrix((x, y, x.cross(y))).transposed())
    return out


def _seat(f, side, g, Rm, m, pole, S, prop_solid):
    """bring the hand onto the grip: exact for thin edges, sliding in until the meshes touch for round and flat things -> reach error"""
    kind = g["grip"]; f.set_hand(side, gh[0] if (gh := grasp_hand(f, side, float(g["r"]) * g.matrix_world.to_scale().x / m.k) if kind == "grasp" else None) else "flat" if kind == "palm" and "flat" in f.hands[side] else "cup" if "cup" in f.hands[side] else "mitt"); O = g.matrix_world.to_3x3().col[1].normalized(); c = g.matrix_world.translation; k = m.k; w = m.w * k; Y, Z = Rm.col[1], Rm.col[2]
    base = c - Rm @ Vector((0, 0, -m.hole * w)) if kind != "palm" else c - Rm @ Vector((0, .30 * w, -.60 * w))
    shift = Vector()
    def go(off):
        e = f.reach(side, base + shift - O * off, pole); f.orient_hand(side, -Z, -Y); return e
    if kind == "grasp": base = c + Rm @ Vector((0, 0, gh[1] * w)); return go(0)
    if kind == "rod":      # a thin thing lies against the walls of the hand's hole: slide the hand until it touches sideways, then lengthwise
        e = go(0); H = hand_pts(f, side); near = H[((H > prop_solid.lo - .35 * w) & (H < prop_solid.hi + .35 * w)).all(1)]
        if e > .02 or not len(near): return e
        for ax, top in ((Vector(Rm.col[0]).cross(O).normalized(), .20 * w), (O, .16 * w)):
            a, b = 0.0, top; u = np.array(ax)
            if prop_solid.depth(near + np.array(shift))[0] > .006: break
            for _ in range(6): c_ = (a + b) / 2; a, b = (a, c_) if prop_solid.depth(near + np.array(shift) + u * c_)[0] > .004 else (c_, b)
            shift = shift + ax * a
        return go(0)
    hi = float(g.get("r", 0)) * (1 if kind == "wrap" else 0) + w * .8; lo = -.05 if kind == "wrap" else -.75 * w; go(hi); H = hand_pts(f, side) + np.array(base - O * hi - f.props["hand" + side].matrix_world.translation); O_ = np.array(O)      # (the arm may be too short for the far start)
    for _ in range(9):      # the hand mesh only translates, so bisect on moved points and pose the arm once
        mid = (lo + hi) / 2; d = prop_solid.depth(H + O_ * ((hi0 if _ else hi) - mid))[0] if _ else prop_solid.depth(H + O_ * (hi - mid))[0]
        if not _: hi0 = hi
        lo, hi = (mid, hi) if d > .010 else (lo, mid)
    return go(hi)


def _solve(f, side, prop, S, avoid=None, only=None, quick=False):
    """best grip for this hand: reach, straight wrist, clear of body and table -> (score, err, info)"""
    upd(); m = M(f); only = only if any(g.get("use") == only for g in grips(prop)) else None; Sh = f.arms[side].matrix_world.translation.copy(); ps = Solid(meshes(prop)); C = []; L = m.L * m.k
    for g in grips(prop):
        if (only and g.get("use") != only) or (not only and g.get("use")): continue
        if avoid is not None and (g.matrix_world.translation - avoid).length < .55 * m.w * m.k: continue
        for Rm in _hand_frames(g, m):
            fw = -Rm.col[2]; wr = g.matrix_world.translation - Rm @ Vector((0, 0, -m.hole * m.w * m.k)) - (g.matrix_world.to_3x3().col[1].normalized() * float(g["r"]) if g["grip"] == "wrap" else Vector()); v = wr - Sh; el = Sh + Vector((0, 0, -m.L1 * m.k * .75)) + v * .25; side_ok = (D(f, (1, 0, 0), side)).dot(wr - f.torso.matrix_world.translation)
            C.append((max(0, v.length - L) * 8 + (1 - fw.dot((wr - el).normalized())) * 1.0 + max(0, -side_ok) * 1.2 + max(0, Rm.col[1].z) * .5, len(C), g, Rm))
    C.sort(key=lambda c: c[:2]); best = None
    for i, (_, _, g, Rm) in enumerate(C[: 9 if quick else 18]):
        if i >= (4 if quick else 7) and best[2] < .025 and best[1] < .03: break      # look further only while the hand is in the body or out of reach
        for pole in (D(f, (.15, .1, -1), side), D(f, (1, .1, -.5), side), Rm.col[2] + D(f, (.1, 0, -.4), side)):
            e = _seat(f, side, g, Rm, m, pole, S, ps); fa = (f.props["hand" + side].matrix_world.translation - f.elbows[side].matrix_world.translation).normalized(); bend = math.degrees(math.acos(max(-1, min(1, fa.dot(-Rm.col[2])))))
            A = fore_pts(f, side); H = hand_pts(f, side); dep = max([s.depth(np.concatenate([H, A]))[0] for s in S] + [ps.depth(A)[0], 0]); sc = e * 12 + max(0, bend - 25) / 60 + max(0, bend - 62) / 18 + dep * 9
            if getattr(f, "_eyes", None): sc += 2.2 * max(0, float(np.percentile(H[:, 2], 90)) - f._eyes)      # drinking: keep the hand below the eyes
            if best is None or sc < best[0]: best = (sc, e, dep, bend, g, Rm, pole)
            if sc < .12: break
        if best[0] < .12: break
    sc, e, dep, bend, g, Rm, pole = best; e = _seat(f, side, g, Rm, m, pole, S, ps); return dict(score=sc, err=e, dep=dep, bend=bend, grip=g, pos=g.matrix_world.translation.copy())


def _attach(o, par):
    upd(); mw = o.matrix_world.copy(); o.parent = par; o.matrix_parent_inverse = Matrix(); o.matrix_basis = par.matrix_world.inverted() @ mw; upd()


def let_go(f, prop): upd(); mw = prop.matrix_world.copy(); prop.parent = None; prop.matrix_parent_inverse = Matrix(); prop.matrix_basis = mw; upd()


def _solids(f, table=None, others=()):
    S = [body(f)]; t = table if table is not None else getattr(f, "_table", None)
    if t is not None and not isinstance(t, (int, float)): S.append(Solid(meshes(t)))
    S += [Solid(meshes(o)) for o in others]; return [s for s in S if s.ok]


AT = {   # spot of the prop's centre in body coordinates; {} filled from the measurements
    "chest": lambda m, d, h, one: ((m.px * .62 if one else 0), -(m.fr + .52 * m.L + d * .3), m.sz * .62),
    "low": lambda m, d, h, one: ((m.px * .8 if one else 0), -(m.fr + .10 + d / 2 + .06), m.sz * .30),
    "up": lambda m, d, h, one: ((m.px + .15 if one else 0), -(m.fr + .30), m.sz + m.L * .62 + .2 * h),
    "mouth": lambda m, d, h, one: (0, -(m.face + d / 2 + .02), m.chin + m.hh * .22),
    "side": lambda m, d, h, one: (m.px + .12, -.10, m.sz - m.L * .93 - h * .5)}


def hold(f, prop, hand="auto", at="chest", **k):
    """see _hold; when the wrists end up twisted at the usual height, the same prop is tried a little lower and higher and the best one is kept"""
    bad = lambda r: max(q["score"] for q in r.values()); r = _hold(f, prop, hand, at, **k)
    if at not in ("chest", "low") or bad(r) < .55: return r
    T = [(bad(r), 0)]
    for dz in (-.22, .22, .42): T.append((bad(_hold(f, prop, hand, at, dz=dz, **k)), dz))
    return _hold(f, prop, hand, at, dz=min(T)[1], **k)


def _hold(f, prop, hand="auto", at="chest", face="out", tilt=0, turn=0, table=None, others=(), only=None, attach=True, verbose=False, dz=0):
    """hands on a prop. face = "out" (front away from the holder) | "in" (reading). tilt = top leans away from the holder, degrees.
    The prop is moved only as far as needed so that the arms reach it and it stays out of the body; then it is parented to the hand (or the torso for two hands)"""
    upd(); let_go(f, prop) if prop.parent and attach else None; m = M(f); k = m.k; zyaw = f.torso.matrix_world.to_euler().z; S = _solids(f, table, others); pz = {o.name for o in meshes(prop)}
    if at is not None:
        prop.rotation_euler = (0, 0, 0); upd(); lo, hi = size(prop); w, d, h = [float(v) for v in hi - lo]
        if hand == "auto": hand = "R" if w < .75 * k or prop.get("hang") or all(g["grip"] == "wrap" for g in grips(prop)) and w < .8 else "both"
        prop.rotation_euler = (Matrix.Rotation(zyaw + rad(turn), 3, "Z") @ Matrix.Rotation(rad(-tilt), 3, "X") @ Matrix.Rotation(rad(180 if face == "in" else 0), 3, "Z")).to_euler(); upd(); lo, hi = size(prop); ctr = Vector(((lo + hi) / 2).tolist()); one = hand != "both"; q = AT[at](m, d / k, h / k, one) if isinstance(at, str) else None; goal = W(f, (q[0], q[1], q[2] + dz * m.sz), hand if one else "R") if q else Vector(at); prop.location += goal - ctr; upd()
    elif hand == "auto": hand = "R" if (f.torso.matrix_world.inverted() @ aim_point(prop)).x >= 0 else "L"
    sides = ["R", "L"] if hand == "both" else [hand]; fr = D(f, (0, -1, 0)); B = body(f); res = {}
    for it in range(7 if at is not None else 1):
        if at is not None:
            for _ in range(5):      # keep the prop itself out of chest and head
                P = np.concatenate([_co(o)[0] for o in meshes(prop)]); dep, v = B.depth(P)
                if dep < .008: break
                prop.location += fr * dep * 1.1 if v.dot(fr) >= -.2 * dep else v * 1.05; upd()
        res = {}; av = None
        for s in sides: res[s] = _solve(f, s, prop, S, av, only, quick=it > 0); av = res[s]["pos"]
        e = max(r["err"] for r in res.values())
        if e < .012 or at is None: break
        q = sum((f.arms[s].matrix_world.translation for s in sides), Vector()) / len(sides); prop.location += (q - prop.matrix_world.translation).normalized() * e * 1.15; upd()
    if attach and at is not None: _attach(prop, f.props["hand" + sides[0]] if len(sides) == 1 else f.torso)
    f._held = getattr(f, "_held", {}); f._held.update({s: prop for s in sides})
    if verbose: print(f"  {f.name} holds {prop.name}: " + "  ".join(f"{s} err {r['err']:.3f} bend {r['bend']:.0f} dep {r['dep']:.3f}" for s, r in res.items()))
    return res


def wear(f, bag):
    """backpack on the back, with shoulder straps fitted to this body"""
    import figure_sculpt as FS, props_a as PA; m = M(f); let_go(f, bag) if bag.parent else None; upd(); bag.parent = f.torso; s = min(1.0, m.half * 2 / 1.25); bag.scale = (s,) * 3; bag.rotation_euler = (0, 0, math.pi); bag.location = (0, m.fr + .27 * s, m.th - 1.24 * s); mt = FS.pmat("kit_strap", "#1D3E50", .65, .05)
    for q in (-1, 1): x = q * m.half * .62; PA.tube(f"{bag.name}_strap{q}", [(x, m.fr + .10, m.th - .06), (x, m.fr * .4, m.th + .035), (x, -m.fr * .6, m.th + .03), (x, -m.fr - .035, m.th - .16), (x, -m.fr - .045, m.th * .55), (x * 1.12, -m.fr - .02, m.th * .28), (q * m.half * 1.01, -m.fr * .4, m.th * .2), (q * m.half * 1.0, m.fr + .06, m.th * .2)], [.055, .055], mt, f.torso, 12, 40, 1.0)
    upd(); return bag


# ------------------------------------------------------------------ poses
def pose(f, name, **k):
    """named pose; keeps place and seat. look = target for the head afterwards"""
    zero(f); lk = k.pop("look", None)
    if hasattr(f, "use_knees") and not getattr(f, "knees", None) and math.degrees(f.legs["R"].rotation_euler.x) < -30: f.sit(-math.degrees(f.legs["R"].rotation_euler.x), 4, True)
    k.setdefault("table", getattr(f, "_table", None)); k.setdefault("side", "R"); r = POSES[name](f, M(f), **k)
    if lk is not None: look_at(f, lk, body_=0)
    upd(); return r


def hang(f, m, s, out=.10, bend=.06): return arm(f, s, (m.px + out, -bend * 2 - .02, m.sz - m.L * (1 - bend * .4)), None, (1, 0, 0), (.2, 1, 0))


@pose_
def stand(f, m, side="R", **k): [hang(f, m, s) for s in "RL"]


@pose_
def sit(f, m, table=None, **k):
    if not getattr(f, "_seated", False): legs(f, True); f._seated = True; upd()
    if table is not None: return arms_on_table(f, m, table=table)
    [arm(f, s, (m.half * .62, -(m.fr + .62 * m.L2), .16 * m.th), (-.35, -1, -.15), (0, -.1, 1), (.8, .3, -.4), "slab") for s in "RL"]


@pose_
def arms_on_table(f, m, table=None, reach=0.0, hands="RL", wide=.80, angle=-.45, kind="slab", **k):
    """hands resting on the table. hands = "R", "L" or "RL" (the other one hangs), wide = distance from the middle (1 = shoulder), angle = how far the fingers turn inwards, kind = slab (closed) | flat (open)"""
    z = table_z(table)
    if z is None: return sit(f, m)
    S = _solids(f)[1:] if not isinstance(table, (int, float)) else []; kind = kind if isinstance(kind, dict) else dict(R=kind, L=kind); [hang(f, m, s) for s in "RL" if s not in hands]; return [rest_on(f, s, (m.half * wide, -(m.fr + .62 * m.L + reach), 0), z, (angle, -1, 0), kind=kind[s]) for s in "RL" if s in hands]


@pose_
def lean(f, m, table=None, side="R", **k):
    """on a table or counter: forward on both forearms. Without one: back against a wall, arms crossed"""
    if table is not None: f.torso.rotation_euler = (rad(13), 0, 0); f.head.rotation_euler = (rad(-9), 0, 0); upd(); return arms_on_table(f, M(f), table=table, reach=.06)
    f.torso.rotation_euler = (rad(-7), 0, 0); f.head.rotation_euler = (rad(5), 0, rad(8 * sx(side))); upd(); arms_crossed(f, m)


@pose_
def point(f, m, side="R", target=None, stretch=.965, cross=False, **k):
    """index finger at a target (object or world point); stretch = how straight the arm is (.7 = bent, stays inside a close shot), cross = may point across the body with the arm you chose"""
    if target is not None:
        v = f.torso.matrix_world.inverted() @ aim_point(target)
        if not cross and v.x * sx(side) < -.35 * m.px: side = other(side)      # use the hand on the target's side
        d = v - Vector((m.px * sx(side), 0, m.sz)); d.x *= sx(side); d.normalize()
        if d.y > -.15: d.y = -.15
    else: d = Vector((.30, -1, .16)).normalized()
    hang(f, m, other(side)); arm(f, side, tuple(Vector((m.px, 0, m.sz)) + d * m.L * stretch), tuple(d), (0, .15, 1), (.5, 0, -1), "point"); return side


@pose_
def wave(f, m, side="R", up=0.0, **k): hang(f, m, other(side)); f.head.rotation_euler = (0, rad(4 * sx(side)), 0); upd(); arm(f, side, (m.px + .30 * m.L, -.30, m.sz + .58 * m.L + up), (.22 + up, -.05, 1), (0, 1, .1), (1, -.2, -1), "flat")


@pose_
def cheer(f, m, **k): f.head.rotation_euler = (rad(-8), 0, 0); upd(); [arm(f, s, (m.px + .28 * m.L, -.14, m.sz + .92 * m.L), (.25, 0, 1), (0, 1, 0), (1, 0, .2)) for s in "RL"]


@pose_
def think(f, m, side="R", **k):
    o = other(side); f.head.rotation_euler = (rad(5), rad(5 * sx(side)), rad(-10 * sx(side))); upd(); S = []
    arm(f, o, (m.px * .10, -(m.fr + m.ad * .55), m.sz * .36), (-1, -.05, .05), (0, -1, .1), (.8, -.6, -.6), "mitt")
    arm(f, side, (m.half * .42, -(m.face + .40 * m.w), m.chin - .58 * m.w), (-.22, .10, 1), (0, -1, -.1), (.7, -.2, -1), "mitt", [Solid([arm_mesh(f, o), hand_obj(f, o)])])


@pose_
def shrug(f, m, **k): f.head.rotation_euler = (rad(4), rad(9), 0); upd(); [arm(f, s, (m.px + .40 * m.L, -(m.fr + .18 * m.L), m.sz - .16 * m.L), (.75, -.55, .30), (0, .1, -1), (.1, .7, -1), "flat") for s in "RL"]


@pose_
def arms_crossed(f, m, **k):
    y = -(m.fr + m.ad * .52); g = m.ad * .47; z = m.sz * .64
    arm(f, "L", (m.half * .50, y, z - g), (-1, 0, .10), (0, -1, 0), (.9, -.5, -.5), "mitt"); arm(f, "R", (m.half * .10, y, z + g), (-1, 0, -.10), (0, -1, 0), (.9, -.5, -.3), "mitt", [Solid([arm_mesh(f, "L"), hand_obj(f, "L")])])


@pose_
def hands_on_hips(f, m, **k): [arm(f, s, (m.half + .30 * m.w, -.42 * m.fr, .20 * m.th), (-.35, -.75, -.45), (.75, -.2, .5), (1, .45, -.1), "mitt") for s in "RL"]


@pose_
def facepalm(f, m, side="R", **k):
    hang(f, m, other(side)); f.head.rotation_euler = (rad(13), 0, rad(-6 * sx(side))); upd(); H = f.head.matrix_world; c = f.torso.matrix_world.inverted() @ (H @ Vector((0, -f.hd / 2, f.CH + f.hh * .62)))
    arm(f, side, (.46 * m.w, c.y - .44 * m.w, c.z - .92 * m.w), (-.40, .16, 1), (0, -1, .15), (1, -.35, -.7), "flat")


@pose_
def clap(f, m, **k): [arm(f, s, (.49 * m.w, -(m.fr + .56 * m.L), m.sz * .80), (0, -.75, .66), (1, 0, 0), (.9, .3, -.7), "flat") for s in "RL"]


@pose_
def offer(f, m, side="R", target=None, **k): hang(f, m, other(side)); arm(f, side, (m.px * .75, -(m.fr + .60 * m.L), m.sz * .62), (-.12, -1, .12), (0, .1, -1), (.4, .5, -1), "flat")


@pose_
def slump(f, m, table=None, **k):
    """worn out: head down over folded arms on the table (or hanging head without one)"""
    if table is None: f.torso.rotation_euler = (rad(12), 0, 0); f.head.rotation_euler = (rad(18), 0, 0); upd(); return [hang(f, m, s, .02, .02) for s in "RL"]
    f.torso.rotation_euler = (rad(26), 0, 0); f.head.rotation_euler = (rad(17), 0, rad(14)); upd(); arms_on_table(f, M(f), table=table, reach=-.05)


@pose_
def holds(f, m, prop=None, hand="auto", at="chest", side="R", table=None, **k):
    hang(f, m, "L"); hang(f, m, "R"); return hold(f, prop, hand, at, table=table, **k)


def _turn_to(f, to):
    if to is None: return 0
    v = (f.torso.matrix_world.inverted() @ aim_point(to)); return max(-75, min(75, math.degrees(math.atan2(v.x, -v.y))))


@pose_
def show(f, m, prop=None, side="R", table=None, high=False, to=None, **k):
    """hold it up for others to see; to = object or world point (the camera) the front turns to, up to 75 degrees"""
    hang(f, m, other(side)); return hold(f, prop, k.pop("hand", side), "up" if high else "chest", face="out", tilt=-4, turn=_turn_to(f, to), table=table)


@pose_
def read(f, m, prop=None, table=None, side="R", **k):
    w = float((size(prop)[1] - size(prop)[0])[0]); hang(f, m, other(side)); r = hold(f, prop, "both" if w > 1.15 * m.w * m.k + .2 else side, "chest", face="in", tilt=24, table=table); look_at(f, prop, body_=0); return r


@pose_
def type(f, m, prop=None, table=None, **k):
    """laptop: put in front of the figure on the table (keep=True leaves it where it is), both hands over the keys"""
    z = table_z(table); lz = z if z is not None else W(f, (0, 0, .12)).z
    if not k.get("keep"):
        prop.rotation_euler = (0, 0, f.torso.matrix_world.to_euler().z + math.pi); q = W(f, (0, -(m.fr + .60 * m.L + .30), 0)); prop.location = (q.x, q.y, lz + .003); upd()
    S = _solids(f, table) + [Solid(meshes(prop))]; res = {}
    G = [g for g in grips(prop) if g.get("use") == "type"]; P = [f.torso.matrix_world.inverted() @ g.matrix_world.translation for g in G]
    for s in "RL": p = max(P, key=lambda v: v.x * sx(s)); res[s] = rest_on(f, s, (abs(p.x) + .06, p.y + .60 * m.w, 0), lz + .085, (-.14, -1, 0), (.6, .3, -.5), "slab")
    look_at(f, prop, body_=0); return res


def _on_table(o, table, edge=.05):
    """slide a flat thing until it lies completely on the table top"""
    if table is None or isinstance(table, (int, float)): return
    P = np.concatenate([_co(m)[0] for m in meshes(table)]); P = P[P[:, 2] > P[:, 2].max() - .06]; lo, hi = size(o)
    for i in (0, 1):
        a, b = P[:, i].min() + edge, P[:, i].max() - edge
        if hi[i] - lo[i] < b - a: o.location[i] += float(max(0, a - lo[i]) - max(0, hi[i] - b))
    upd()


@pose_
def write(f, m, prop=None, table=None, side="R", page=None, target=None, hunch=9, keep=False, **k):
    """pencil on paper. page = sheet or notebook that is laid in front of the writer (keep=True: it stays where it is). target = world point of the tip,
    e.g. K.ink_pos(notebook, v); call the pose again for other points to get the writing motion. hunch = how far the body bends over it, degrees"""
    import props_kit as K; z = table_z(table); z = z if z is not None else W(f, (0, 0, .2)).z; f.torso.rotation_euler = (rad(hunch), 0, 0); upd(); m = M(f); let_go(f, prop) if prop.parent else None; yaw = f.root.matrix_world.to_euler().z
    if page and not keep: flat = "track" in page or page.get("prop") in ("textbook", "notebook"); p = W(f, (0, -(m.fr + .66 * m.L), 0)); page.rotation_euler = (0 if flat else rad(-90), 0, yaw + math.pi); page.location = (p.x, p.y, z + .003); upd(); _on_table(page, table)
    if target is None: target = K.ink_pos(page, .55) if page and "track" in page else Vector((*W(f, (m.px * .35, -(m.fr + .74 * m.L), 0), side).xy, z + .02))
    R0 = Matrix.Rotation(yaw, 3, "Z"); d = R0 @ Vector((.40 * sx(side), .42, .78)).normalized(); prop.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); prop.location = Vector(target) + Vector((0, 0, .004)); upd()
    if table is not None: rest_on(f, other(side), (m.half * 1.12, -(m.fr + .56 * m.L), 0), z, (-.12, -1, 0), solids=_solids(f)[1:2] if not isinstance(table, (int, float)) else ())
    else: hang(f, m, other(side))
    r = _hold(f, prop, side, None, table=table); _attach(prop, f.props["hand" + side]); f.head.rotation_euler = (0, 0, 0); look_at(f, Vector(target), body_=0, down=24); f.head.rotation_euler.z *= .5; upd(); return r


@pose_
def slide(f, m, prop=None, side="R", table=None, both=False, lean_=8, **k):
    """pushes a plate, cup or paper across a table: hand(s) on the near rim of the thing where it stands. Move the prop and call it again (or key both) for the motion"""
    f.torso.rotation_euler = (rad(lean_), 0, 0); upd()
    if not both: hang(f, M(f), other(side))
    r = _hold(f, prop, "both" if both else side, None, table=table); f.head.rotation_euler = (0, 0, 0); look_at(f, prop, body_=0); return r


@pose_
def pin_up(f, m, prop=None, side="R", at=None, step=True, normal=None, **k):
    """presses a note or picture flat on a wall. at = world point of the paper's middle, normal = direction the paper faces (default: against the way the figure looks, snapped to 90 degrees).
    The palm lies on the edge of the paper nearest to the figure, on its near edge, so most of the text shows even while it is pressed on"""
    v = f.root.location - Vector(at); a = math.atan2(v.x, -v.y) if normal is None else math.atan2(normal[0], -normal[1]); a = round((f.torso.matrix_world.to_euler().z + math.pi) / (math.pi / 2)) * math.pi / 2 if normal is None else a; let_go(f, prop) if prop.parent else None; prop.rotation_euler = (0, 0, a); prop.location = (0, 0, 0); upd(); lo, hi = size(prop); c = Vector(((lo + hi) / 2).tolist()); prop.location = Vector(at) - Vector((0, 0, c.z)); n = Vector((math.sin(a), -math.cos(a), 0)); upd()
    w = float(max(hi[0] - lo[0], hi[1] - lo[1])); lat = v - n * v.dot(n); lat.z = 0; lat.normalize(); q = Vector(at) + lat * (w * .5 + .16) + n * .012 - Vector((0, 0, c.z * .30)); fg = -lat + Vector((0, 0, .35))
    if step: hang(f, m, side); wd = m.w * m.k; sh = q + lat * (.52 * wd + .62 * m.L * m.k) + n * (.26 * wd + .46 * m.L * m.k); mv = sh - f.arms[side].matrix_world.translation; f.root.location += Vector((mv.x, mv.y, 0)); upd()
    return POSES["reach_for"](f, m, target=q, side=side, step=False, press=True, normal=n, fingers=fg)


def mouth(f): upd(); y, z = getattr(f, "SIP", {}).get(f.cid, (0, .25)); return f.head.matrix_world @ Vector((0, -f.hd / 2 - y, f.CH + f.hh * z))


@pose_
def drink(f, m, prop=None, side="R", table=None, tip=34, **k):
    """mug, cup, glass or bowl at the lips. A teacup rests on the open hand, so face and cup stay visible"""
    hang(f, m, other(side)); f.head.rotation_euler = (rad(-7), 0, 0); upd(); let_go(f, prop) if prop.parent else None; prop.rotation_euler = (0, 0, 0); prop.location = (0, 0, 0); upd(); body_ = max(meshes(prop), key=lambda o: len(o.data.vertices)); lo, hi = size(prop); lo2 = [min(v[i] for v in (o.matrix_world @ Vector(c) for o in meshes(prop) if o.name.endswith("_b") or o.name.endswith("_c_b") for c in o.bound_box)) for i in range(3)]; r = -lo2[1]; h = float(hi[2]) if not prop.name.startswith("glass") else .755 * prop.scale.x
    y = f.torso.matrix_world.to_euler().z; flip = math.pi if side == "L" else 0; Rm = Matrix.Rotation(y, 3, "Z") @ Matrix.Rotation(rad(-tip), 3, "X") @ Matrix.Rotation(flip, 3, "Z"); prop.rotation_euler = Rm.to_euler(); rim = Rm @ Matrix.Rotation(flip, 3, "Z") @ Vector((0, r * .9, h)); prop.location = mouth(f) + D(f, (0, -1, 0)) * .035 - rim; upd()
    B = body(f); f._eyes = mouth(f).z + .10 * m.k
    for _ in range(6):
        d, v = B.depth(np.concatenate([_co(o)[0] for o in meshes(prop)]))
        if d < .008: break
        prop.location += D(f, (0, -1, 0)) * d * 1.1; upd()
    res = hold(f, prop, side, None, table=table, only="sip"); e = res[side]["err"]
    for _ in range(4):
        if e < .015: break
        prop.location += (f.arms[side].matrix_world.translation - prop.location).normalized() * e * 1.1; upd(); res = hold(f, prop, side, None, table=table, only="sip"); e = res[side]["err"]
    f._eyes = None; _attach(prop, f.props["hand" + side]); return res


@pose_
def eat(f, m, prop=None, side="R", table=None, bowl=None, **k):
    """chopsticks (tips at the lips) or any bite-sized food; bowl = held in the other hand"""
    hang(f, m, other(side)); f.head.rotation_euler = (rad(4), 0, 0); upd(); let_go(f, prop) if prop.parent else None; q = mouth(f)
    if prop["prop"] in ("chopsticks", "pen"): d = D(f, (.70, -.62, -.36), side); prop.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); prop.location = q + D(f, (0, -1, 0)) * .06 + d * .02
    else: prop.rotation_euler = (rad(20), 0, f.torso.matrix_world.to_euler().z); upd(); lo, hi = size(prop); prop.location += q + D(f, (0, -1, -.2)) * (float(hi[0] - lo[0]) / 2 + .03) - Vector(((lo + hi) / 2).tolist())
    upd(); res = hold(f, prop, side, None, table=table)
    for _ in range(4):
        e = res[side]["err"]
        if e < .015: break
        prop.location += (f.arms[side].matrix_world.translation - prop.location).normalized() * e * 1.1; upd(); res = hold(f, prop, side, None, table=table)
    _attach(prop, f.props["hand" + side])
    if bowl: res.update(hold(f, bowl, other(side), "chest", table=table))
    return res


@pose_
def pour(f, m, prop=None, side="R", cup=None, table=None, tip=30, tea="#7A3514", **k):
    """teapot in one hand, spout over `cup` (or in front of the body), with the falling stream"""
    import props_a as PA; hang(f, m, other(side)); let_go(f, prop) if prop.parent else None; y = f.torso.matrix_world.to_euler().z + (math.pi if side == "L" else 0); Rm = Matrix.Rotation(y, 3, "Z") @ Matrix.Rotation(rad(-tip), 3, "Y"); sp = Vector(prop["spout"]) * prop.scale.x; res = None
    goal = (cup.matrix_world @ Vector((0, 0, .62)) if cup else W(f, (.0, -(m.fr + .62 * m.L), m.sz * .35))) + Vector((0, 0, .26)); prop.rotation_euler = Rm.to_euler(); prop.location = goal + Rm @ Vector((.05, 0, 0)) - Rm @ sp; upd()
    for _ in range(5):
        res = hold(f, prop, side, None, table=table); e = res[side]["err"]
        if e < .015: break
        v = (f.arms[side].matrix_world.translation - prop.location).normalized() * e * 1.1; prop.location += v
        if cup: cup.location += Vector((v.x, v.y, 0))      # keep the cup under the spout
        upd()
    top = prop.matrix_world @ Vector(prop["spout"]); bot = cup.matrix_world @ Vector((0, 0, .46)) if cup else Vector((top.x, top.y, top.z - .5)); st = PA.stream(f"{prop.name}_stream", top, (bot.x, bot.y, bot.z), None, .045); _attach(prop, f.props["hand" + side]); res["stream"] = st; look_at(f, cup or prop, body_=0); return res


@pose_
def carry(f, m, prop=None, side="R", table=None, **k):
    """tray, box, plate, pot: both hands in front, level; bags hang from one hand"""
    if prop.get("hang"): hang(f, m, other(side)); return hold(f, prop, side, "side", table=table, turn=90)
    hang(f, m, "L"); hang(f, m, "R"); return hold(f, prop, k.get("hand", "both"), "low", table=table)


@pose_
def phone_call(f, m, prop=None, side="R", **k):
    """phone or receiver at the ear, lower end at the mouth; lean = lower end forward along the cheek, degrees; only="wrap" = hand closed round the handle; the palm lies on its back, fingers up. front = how far the phone sits in front of the ear (0..1, seen better from the front), out = its lower end swings away from the cheek, degrees"""
    front, out = k.get("front", 0), k.get("out", 0); hang(f, m, other(side)); let_go(f, prop) if prop.parent else None; H = f.head.matrix_world; prop.rotation_euler = (0, 0, 0); prop.location = (0, 0, 0); upd(); lo, hi = size(prop); h = float(hi[2]) / m.k; x = f.hw / 2 + .02 - float(lo[1]) / m.k; y = f.torso.matrix_world.to_euler().z
    prop.rotation_euler = (Matrix.Rotation(y, 3, "Z") @ Matrix.Rotation(rad(-90 * sx(side)), 3, "Z") @ Matrix.Rotation(rad((-9 + out) * sx(side)), 3, "Y") @ Matrix.Rotation(rad(-k.get("lean", 0) * sx(side)), 3, "X")).to_euler() if not k.get("lean") else (Matrix.Rotation(y, 3, "Z") @ Matrix.Rotation(rad(k["lean"]), 3, "X") @ Matrix.Rotation(rad(-90 * sx(side)), 3, "Z") @ Matrix.Rotation(rad((-9 + out) * sx(side)), 3, "X")).to_euler(); prop.location = H @ Vector((sx(side) * x, -f.hd * (.20 + .30 * front), f.CH + max(-.02, f.hh * .56 - h * .84))); upd(); B = body(f); u = D(f, (1, -.15, .1), side)
    for _ in range(6):
        d = B.depth(np.concatenate([_co(o)[0] for o in meshes(prop)]))[0]
        if d < .012: break
        prop.location += u * d * 1.1; upd()
    r = _hold(f, prop, side, None, only=k.get("only", "call")); _attach(prop, f.props["hand" + side]); return r


@pose_
def hug(f, m, other=None, side="R", **k):
    """`f` steps up to `other` (a figure) and both wrap their arms round each other; each goes over with the right arm and under with the left"""
    g = other; n = M(g); d = f.root.location - g.root.location; d.z = 0; d = d.normalized() if d.length > .01 else D(g, (0, -1, 0)); dist = max(m.fr * m.k + n.fr * n.k + .05, m.face * m.k + n.face * n.k + .03 if abs(f.head.matrix_world.translation.z - g.head.matrix_world.translation.z) < .9 else 0); lat = Vector((-d.y, d.x, 0)) * .0
    g.root.rotation_euler.z = math.atan2(d.x, -d.y); f.root.location = Vector((*(g.root.location + d * dist).xy, f.root.location.z)) + lat; f.root.rotation_euler.z = math.atan2(-d.x, d.y); zero(g); zero(f)
    for a, b, p, q in ((f, g, m, n), (g, f, n, m)):
        B = [body(b)]; top = b.torso.matrix_world @ Vector((0, 0, q.sz)); z = (a.torso.matrix_world.inverted() @ top).z; y = -(dist / p.k + q.fr * q.k / p.k); lo = max(.15 * p.th, min(p.sz + .45 * p.L, z - .30 * q.th * q.k / p.k)); hi = min(p.sz + .55 * p.L, z + .42)
        for s, zz in (("R", hi if abs(z - p.sz) < .8 else lo), ("L", lo)): arm(a, s, (max(p.half * .7, q.half * q.k / p.k + .30 * p.w) if zz == lo else p.px * .8, max(y - .12, -.93 * p.L), zz), (-.75, -.65, -.25 if zz != lo else .05), (.6, -.6, .2), (1, -.1, -.3 if zz == lo else .8), "mitt", B)
        a.head.rotation_euler = (0, 0, rad(16)); expr(a, "squint")
    upd()


# ------------------------------------------------------------------ loads, doors, hand-overs, soft seats
@pose_
def carry_load(f, m, prop=None, table=None, lean_=7, peek=True, **k):
    """an overfull basket or armful, hugged from below; the body leans back and the head looks past the heap"""
    f.torso.rotation_euler = (rad(-lean_), 0, 0); upd(); hang(f, m, "L"); hang(f, m, "R"); r = hold(f, prop, "both", "low", table=table)
    if peek: top = f.torso.matrix_world.inverted() @ Vector((0, 0, float(size(prop)[1][2]))); f.head.rotation_euler = (rad(lean_ - 4), rad(7 if top.z > m.chin else 0), rad(-16 if top.z > m.chin else 0)); upd()
    return r


@pose_
def reach_for(f, m, target=None, side="R", step=True, kind="flat", press=False, pull=.93, normal=None, fingers=(0, 0, 1), **k):
    """hand to a point, handle or object (a door, a shelf). step = the figure (which should face it) moves until the target is ahead of the shoulder at a comfortable arm's length. press = palm flat against it,
    normal = the way the surface faces; otherwise the open hand stops just before it. Returns (what is still missing, distance hand to target)"""
    p = aim_point(target); Sd = f.torso.matrix_world.inverted() @ p
    if Sd.x * sx(side) < -.5 * m.px: side = other(side)
    if step:
        r = m.L * m.k * pull + (.12 if press else 1.0) * m.w * m.k; v = p - f.arms[side].matrix_world.translation; want = math.sqrt(max(.04, r * r - min(r * .95, abs(v.z)) ** 2)); T = f.torso.matrix_world.to_3x3(); d = T.inverted() @ v; mv = T @ Vector((d.x + .22 * m.px * sx(side), d.y + want / m.k, 0)); mv.z = 0; f.root.location += mv; upd()      # target ahead of the shoulder, slightly inwards
    hang(f, m, other(side)); u = D(f, (0, 0, 1)); d = (p - f.arms[side].matrix_world.translation).normalized(); b = f.torso.matrix_world.to_3x3().inverted(); w = m.w * m.k; lo = lambda v: (v.x * sx(side), v.y, v.z)
    if press: fw = Vector(fingers).normalized(); q = Vector(normal) if normal is not None else -d; wr = p - fw * .55 * w + q * .26 * w; bk = q
    else: fw = d; wr = p - d * (1.03 * w); bk = Vector((0, 0, 1))
    e = arm(f, side, lo(f.torso.matrix_world.inverted() @ wr), lo(b @ fw), lo(b @ bk), (.7, .1, -1), kind, bend=78 if press else 52); f.head.rotation_euler = (0, 0, 0); look_at(f, p, body_=0); H = hand_pts(f, side); return dict(side=side, err=e, dist=float(np.linalg.norm(H - np.array(p), axis=1).min()))


@pose_
def block(f, m, side="R", low=0.0, **k):
    """bars the way: feet planted, both arms wide, palms to the front"""
    for s in "RL": arm(f, s, (m.px + .80 * m.L, -(.10 + .22 * m.L), m.sz - (.10 + low) * m.L), (.55, -.10, .85), (0, 1, .1), (.2, .6, -1), "flat")


@pose_
def hold_up(f, m, prop=None, side="R", **k): r = show(f, m, prop, side, high=True, to=k.get("to")); f.head.rotation_euler = (rad(-5), 0, 0); upd(); return r


@pose_
def tap(f, m, prop=None, side=None, table=None, **k):
    """hand on the top of a thing that is standing there (timer button, bell); uses the grip marked use="tap" """
    p = f.torso.matrix_world.inverted() @ prop.matrix_world.translation; side = side if k.get("force") else "R" if p.x >= 0 else "L"; hang(f, m, other(side)); t = next((g for g in grips(prop) if g.get("use") == "tap"), None); q = t.matrix_world.translation if t else Vector((*((size(prop)[0] + size(prop)[1]) / 2)[:2], size(prop)[1][2])); w = m.w; b = f.torso.matrix_world.inverted() @ q
    e = arm(f, side, (b.x * sx(side) + .06, b.y + .62 * w, b.z + .52 * w), (-.10, -1, -.18), (0, -.15, 1), (.6, .3, -.5), "flat", _solids(f, table)[1:] + [Solid(meshes(prop))]); look_at(f, prop, body_=0); H = hand_pts(f, side); return {side: dict(err=e, gap=Solid(meshes(prop)).gap(H))}


@pose_
def catch(f, m, prop=None, **k):
    """leans in and catches something soft with both hands in front of the chest"""
    f.torso.rotation_euler = (rad(9), 0, 0); upd(); hang(f, m, "L"); hang(f, m, "R"); r = hold(f, prop, "both", "chest"); f.head.rotation_euler = (0, 0, 0); look_at(f, prop, body_=0); return r


@pose_
def hand_over(f, m, prop=None, other=None, side="R", gap=None, move=True, at=None, **k):
    """`f` gives `prop` to `other`: both turn to each other at the right distance and each has one hand on it. let_go(f, prop) + hold(other, prop, at=None) finishes it.
    move=False keeps the giver on the mark (across a counter); the taker only stands back when a wide thing needs the room. at = height of the prop's lower edge, or a world point for it. Wide things (bags, boxes) are held at opposite ends"""
    g = other; n = M(g); d = f.root.location - g.root.location; d.z = 0; d = d.normalized(); dist = (f.root.location - g.root.location).xy.length if not move else gap or (m.fr + m.L * .78) * m.k + (n.fr + n.L * .78) * n.k; f.root.location = Vector((*(g.root.location + d * dist).xy, f.root.location.z)); f.root.rotation_euler.z = math.atan2(-d.x, d.y); g.root.rotation_euler.z = math.atan2(d.x, -d.y); zero(g); upd()
    hang(f, m, _o(side)); hang(g, n, side); a = f.arms[side].matrix_world.translation; b = g.arms[_o(side)].matrix_world.translation; c = f.root.location * .5 + g.root.location * .5; c.z = min(a.z, b.z) - .35 * min(m.L * m.k, n.L * n.k); lat = Vector((-d.y, d.x, 0)); c += lat * lat.dot(a - c) * .55
    prop.rotation_euler = (0, 0, 0); prop.location = (0, 0, 0); upd(); wide = float((size(prop)[1] - size(prop)[0])[0]) > .75 * m.k      # a bag or box: the giver has both hands on its sides, the taker's open hands come in underneath
    prop.rotation_euler = (0, 0, math.atan2(d.y, d.x) + (math.pi / 2 if wide else 0)); upd(); G = grips(prop); top = max(q.matrix_world.translation.z for q in G); prop.location = c - Vector((0, 0, top)); lo, hi = size(prop)
    if at is not None: prop.location = Vector(at) if not isinstance(at, (int, float)) else Vector((c.x, c.y, at))
    upd(); 
    if wide:
        dp = float((size(prop)[1] - size(prop)[0]) @ np.abs(np.array(d))); need = (m.fr + .92 * m.L) * m.k + dp / 2 + (n.fr + .30 * n.L) * n.k; g.root.location -= d * max(0, need - (f.root.location - g.root.location).xy.length); upd()      # the taker stands back until the thing fits between them
        c = f.root.location - d * (m.fr + .92 * m.L) * m.k; prop.location = (c.x, c.y, prop.location.z) if at is None or isinstance(at, (int, float)) else prop.location; upd(); r = _hold(f, prop, "both", None); P = Solid(meshes(prop)); z = (g.torso.matrix_world.inverted() @ prop.matrix_world.translation).z
        for s in "RL": arm(g, s, (n.half * .62, -(n.fr + .50 * n.L), z - .20), (-.10, -1, .12), (0, .1, -1), (.5, .4, -1), "flat", [P])
        _attach(prop, f.torso); look_at(f, g, body_=0); look_at(g, prop, body_=0); return r
    r = {"give": _hold(f, prop, side, None)[side]}; r["take"] = _hold(g, prop, _o(side), None)[_o(side)]; _attach(prop, f.props["hand" + side]); look_at(f, g, body_=0); look_at(g, prop, body_=0); return r


def _o(side): return "L" if side == "R" else "R"


def sit_on(f, prop, rot=0, squash=0.0, sink=.04):
    """seat a figure on any prop with a "seat" height (a stack of baskets, a box). squash = 0..1 presses a basket stack flat; hips and legs follow, feet stay
    on the floor. Call it per key frame, then key(f, frame) and K.squash_key(prop, frame)"""
    import props_kit as K; upd(); z0 = prop.matrix_world.translation.z; h = K.squash(prop, squash) if squash or "basket" in prop.name else prop.get("seat", None)
    if h is None: h = float(size(prop)[1][2]) - z0
    p = prop.matrix_world.translation; f.root.location = (p.x, p.y, 0); f.root.rotation_euler = (0, 0, rad(rot)); upd(); f.root.location += D(f, (0, -1, 0)) * .10; f._seated = True; f._table = None; settle(f, z0 + h * prop.scale.x - sink, z0)
    return h


# ------------------------------------------------------------------ measuring the result, keys
def check(f, props=(), table=None, others=()):
    """real distances, in world units: gap hand-to-prop (0 = touching), hand in prop, hand + forearm in body / table / others, wrist angle"""
    upd(); out = {}; B = body(f); t = table if table is not None else getattr(f, "_table", None); T = Solid(meshes(t)) if t is not None and not isinstance(t, (int, float)) else None; H_ = getattr(f, "_held", {})
    for s in "RL":
        H, A = hand_pts(f, s), fore_pts(f, s); P = np.concatenate([H, A]); fa = (f.props["hand" + s].matrix_world.translation - f.elbows[s].matrix_world.translation).normalized(); r = dict(body=B.depth(P)[0], bend=math.degrees(fa.angle(-f.props["hand" + s].matrix_world.to_3x3().col[2])))
        if T: r["table"] = T.depth(P)[0]
        elif isinstance(t, (int, float)): r["table"] = max(0, float(t - P[:, 2].min()))
        p = H_.get(s)
        if p is not None and (not props or p in props): q = Solid(meshes(p)); r.update(gap=q.gap(H), in_prop=q.depth(H)[0], arm_in_prop=q.depth(A)[0])
        if others: r["others"] = max(Solid(meshes(o)).depth(P)[0] for o in others)
        out[s] = {a: round(float(b), 3) for a, b in r.items()}
    O, L_ = Solid([arm_mesh(f, "L"), hand_obj(f, "L")]), np.concatenate([hand_pts(f, "R"), fore_pts(f, "R")]); out["hands_cross"] = round(float(O.depth(L_)[0]), 3); return out


def handles(f): return [f.root, f.hips, f.torso, f.head] + [d[s] for d in (f.legs, f.arms, f.elbows) for s in "LR"] + [f.props["hand" + s] for s in "LR"] + [k for k in (getattr(f, "knees", None) or {}).values()]


def snap(f):
    """state of the rig as plain data; load() puts it back, blend(a, b, t) mixes two of them for motion"""
    return dict(T=[(tuple(o.location), tuple(o.rotation_euler.to_quaternion())) for o in handles(f)], hand={s: next(k for k, o in f.hands[s].items() if not o.hide_render) for s in "LR"})
def load(f, st):
    for o, (l, q) in zip(handles(f), st["T"]):
        from mathutils import Quaternion; o.location = l; o.rotation_euler = Quaternion(q).to_euler("XYZ", o.rotation_euler)
    [f.set_hand(s, h) for s, h in st["hand"].items()]; upd()
def blend(a, b, t):
    from mathutils import Quaternion; u = t * t * (3 - 2 * t); return dict(T=[(tuple(Vector(p).lerp(Vector(r), u)), tuple(Quaternion(q).slerp(Quaternion(w), u))) for (p, q), (r, w) in zip(a["T"], b["T"])], hand=(a if t < .5 else b)["hand"])
def key(f, frame, props=()):
    for o in handles(f) + list(props): o.keyframe_insert("location", frame=frame); o.keyframe_insert("rotation_euler", frame=frame)
    for s in "LR":
        for o in f.hands[s].values(): o.keyframe_insert("hide_render", frame=frame); o.keyframe_insert("hide_viewport", frame=frame)
