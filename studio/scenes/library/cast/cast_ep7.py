"""cast_ep7.py - DEVON, new in Episode 7, on top of the Episode 6 cast (C6, C5, C4 unchanged; importing only ADDS things).
  import cast_ep7 as C7
  dev = C7.make("DEVON")          every other name goes to cast_ep6 (C7.make("leo", hat=False))
  C7.face(dev, "stressed", viseme="AH", lid=0, gaze=(0, 0))      = dev.show(...); moods: see MOODS7
Built from Leo's approved figure (cid TEEN): same rig, height, head and hands. Front is -Y. Kit side "R" (+X) is his own LEFT hand / eye."""
import hashlib, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); _E6 = os.path.join(os.path.dirname(os.path.dirname(H)), "E6", "cast")
if "cast_ep6" not in sys.modules:
    for p in (_E6, _E6 + "/kit", _E6 + "/kit/skill/scripts"):
        if p not in sys.path: sys.path.append(p)
import bpy, numpy as np
from mathutils import Vector, Matrix
import cast_ep6 as C6
from cast_ep6 import C4, C5, CK, CF, FB, FS, K, A, FP, BK, loft, pbr, empty, rad
import newhair as NH, rest_hand as RH
FE = C4.FE; TEX = os.path.join(H, "tex"); os.makedirs(TEX, exist_ok=True); U = FB.K
if os.path.abspath(C4.TEX).startswith(os.path.abspath(_E6)): C4.TEX = C5.TEX = TEX      # painted faces go to D:/.../E7, never into Episode 6
VER = hashlib.md5(open(__file__, "rb").read()).hexdigest()[:6]
SKIN, HAIR, ORANGE, GREY, TROUSER, WHITE = "#C98F62", "#4A2C1A", "#EE7017", "#C9CCD1", "#33363D", "#EDEDEB"

# ================================================================ materials
def M_jacket(): return FS.pmat("d7_puffer", ORANGE, .46, .10, ao=("#A8460A", .07), spec=.40)
def M_hood(): return FS.pmat("d7_hoodie", GREY, .80, 0, bump=.10, bscale=16, mottle=.035, spec=.22)
def M_rib(): return FS.pmat("d7_rib", "#BFC2C8", .82, 0, ao=("#8E9299", .03), spec=.2)
def M_trouser(): return FS.pmat("d7_trouser", TROUSER, .66, 0, bump=.10, bscale=3, mottle=.06, spec=.28)
def M_hair(): return FS.pmat("d7_hair", HAIR, .55, .03, ao=("#25140B", .06), spec=.30)

# ================================================================ geometry
def _mesh(name, V, F, mat, parent, fm=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(), [], [tuple(int(i) for i in f) for f in F]); me.update()
    for m in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if fm is not None: me.polygons.foreach_set("material_index", fm)
    o = bpy.data.objects.new(name, me)
    if parent is not None: FB._link(o, parent)
    return o
def _rr(hx, hy, r, s):
    """rounded rectangle by way s (0 = front middle, first towards -x, then back, then +x) -> x, y, normal"""
    a, b, q = hx - r, hy - r, math.pi * r / 2; L = [a, q, 2 * b, q, 2 * a, q, 2 * b, q, a]; T = sum(L); s = np.mod(np.asarray(s, float), T); x = np.zeros_like(s); y = np.zeros_like(s); nx = np.zeros_like(s); ny = np.zeros_like(s); at = 0
    line = lambda p, d, n: (p, d, n); G = [line((0, -hy), (-1, 0), (0, -1)), ((-a, -b), 270, 0), line((-hx, -b), (0, 1), (-1, 0)), ((-a, b), 180, 0), line((-a, hy), (1, 0), (0, 1)), ((a, b), 90, 0), line((hx, b), (0, -1), (1, 0)), ((a, -b), 0, 0), line((a, -hy), (-1, 0), (0, -1))]
    for l, g in zip(L, G):
        m = (s >= at - 1e-9) & (s <= at + l + 1e-9); u = s[m] - at
        if isinstance(g[1], tuple): (px, py), (dx, dy), (ax, ay) = g; x[m], y[m], nx[m], ny[m] = px + dx * u, py + dy * u, ax, ay
        else: (cx, cy), a0, _ = g; w = np.radians(a0 - 90 * u / l); nx[m], ny[m] = np.cos(w), np.sin(w); x[m], y[m] = cx + r * nx[m], cy + r * ny[m]
        at += l
    return x, y, nx, ny, T
def _puff(u): return (1 - np.abs(2 * u - 1) ** 2.6) ** .72
def _pucker(s, k, seed):
    """small gathers of the cloth along a seam: smooth noise of the way round"""
    r = np.random.RandomState(seed); return sum(r.uniform(.5, 1) * np.sin(2 * math.pi * s * r.uniform(.8, 1.2) * f + r.uniform(0, 6.28)) for f in (k, k * 1.7, k * .55)) / 2.2
def band(name, z0, z1, hx, hy, r, mat, parent, ribs=.052, amp=.0065, bul=.012, cx=(0, 0)):
    """knitted rib band: closed ring block with upright ribs"""
    T = _rr(hx, hy, r, [0.])[4]; n = max(8, round(T / ribs)); N = n * 8; s = np.arange(N) * T / N; x, y, nx, ny, _ = _rr(hx, hy, r, s); w = amp * np.cos(2 * math.pi * s / T * n); R = []
    for z, q, k in ((z0 + .012, -.09, 0), (z0, -.035, 0), (z0 + .002, -.014, .5), (z0 + .012, -.002, 1), (z0 + .3 * (z1 - z0), bul * .8, 1), ((z0 + z1) / 2, bul, 1), (z0 + .7 * (z1 - z0), bul * .8, 1), (z1 - .012, -.002, 1), (z1 - .002, -.014, .5), (z1, -.035, 0), (z1 - .012, -.09, 0)): R.append(np.stack([x + nx * (q + w * k) + cx[0], y + ny * (q + w * k) + cx[1], np.full(N, z)], 1))
    V = np.concatenate(R); m = len(R); F = [(j * N + (i + 1) % N, j * N + i, (j + 1) * N + i, (j + 1) * N + (i + 1) % N) for j in range(m - 1) for i in range(N)]
    return _mesh(name, V, F, mat, parent)

# ---------------------------------------------------------------- sleeves: Leo's 12-corner arm block drives a dense quilted skin (geometry nodes), so mitre, shoulder hold and lifted_shoulders work as on Leo
def _template(H_=.060):
    """dense sleeve in the coordinates of the block: ring (0 upper, 1 lower), bilinear place a b in the section, t along, disp outwards"""
    hx, hy, r = .325, .395, .105; T = _rr(hx, hy, r, [0.])[4]; N = 84; s = np.arange(N) * T / N; x, y, nx, ny, _ = _rr(hx, hy, r, s); a, b = x / hx, y / hy; rows = []      # (ring, t, scale, disp)
    [rows.append((0, 0., k, 0 * s)) for k in (.02, .30, .55, .68)]; tr = .10
    for q in range(0, 7): w = q / 6 * math.pi / 2; rows.append((0, tr * (1 - math.cos(w)), .70 + .30 * math.sin(w), 0 * s + H_ * .75 * math.sin(w) ** 2 * _puff(np.array(min(.5, .10 + tr * 2))) * (q / 6)))
    top = H_ * .75 * float(_puff(np.array(.5)))
    for k in range(4):
        for u in np.linspace(0, 1, 15)[(0 if k else 1):-1]:
            t = (k + u) / 4
            if t <= tr + .004: continue
            p = float(_puff(np.array(u))) if k or u > .45 else 1.; rows.append((0, t, 1., H_ * p + .0075 * _pucker(s / T, 7, 10 + k + (u > .5)) * (1 - .75 * p)))
    for k in range(2):
        for u in np.linspace(0, 1, 15)[:-1]: p = float(_puff(np.array(u))); rows.append((1, .775 * (k + u) / 2, 1., H_ * p + .0075 * _pucker(s / T, 7, 20 + k + (u > .5)) * (1 - .75 * p)))
    rows += [(1, .775, 1., 0 * s), (1, .80, .955, 0 * s), (1, 1., .94, 0 * s), (1, 1., .02, 0 * s)]
    m = len(rows); AA = np.concatenate([a * q[2] for q in rows]); BB = np.concatenate([b * q[2] for q in rows]); TT = np.repeat([q[1] for q in rows], N); RR = np.repeat([q[0] for q in rows], N); DD = np.concatenate([q[3] for q in rows]); V = np.stack([AA * hx, BB * hy, .33 - TT - RR], 1)
    F = [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(m - 1) for i in range(N)]; F.append(tuple(range(N))[::-1]); F.append(tuple((m - 1) * N + i for i in range(N)))
    o = _mesh("d7_sleeve_template", V, F, M_jacket(), None); me = o.data
    for n, v in (("qa", AA), ("qb", BB), ("qt", TT), ("qd", DD)): me.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", v.astype(np.float32))
    me.attributes.new("qr", "INT", "POINT").data.foreach_set("value", RR.astype(np.int32)); return o
def _nodes(tpl):
    g = bpy.data.node_groups.new("d7_quilt", "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); N, L = g.nodes, g.links; I, O = N.new("NodeGroupInput"), N.new("NodeGroupOutput"); ob = N.new("GeometryNodeObjectInfo"); ob.inputs["Object"].default_value = tpl; ob.transform_space = "ORIGINAL"
    def at(n, t="FLOAT"): q = N.new("GeometryNodeInputNamedAttribute"); q.data_type = t; q.inputs["Name"].default_value = n; return q.outputs["Attribute"]
    def ma(op, a, b): q = N.new("ShaderNodeMath"); q.operation = op; [L.new(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v) for i, v in enumerate((a, b))]; return q.outputs[0]
    def mixv(f, a, b): q = N.new("ShaderNodeMix"); q.data_type = "VECTOR"; q.clamp_factor = False; L.new(f, q.inputs[0]); L.new(a, q.inputs[4]); L.new(b, q.inputs[5]); return q.outputs[1]
    r4 = ma("MULTIPLY", at("qr", "INT"), 4.); u, v, t = ma("MULTIPLY_ADD", at("qa"), .5), ma("MULTIPLY_ADD", at("qb"), .5), at("qt")
    for q in (u, v): q.node.inputs[2].default_value = .5
    P = N.new("GeometryNodeInputPosition").outputs[0]
    def corner(k): s = N.new("GeometryNodeSampleIndex"); s.data_type = "FLOAT_VECTOR"; s.domain = "POINT"; L.new(I.outputs[0], s.inputs["Geometry"]); L.new(P, s.inputs["Value"]); L.new(ma("ADD", r4, float(k)), s.inputs["Index"]); return s.outputs[0]
    sec = lambda k: mixv(v, mixv(u, corner(k), corner(k + 1)), mixv(u, corner(k + 3), corner(k + 2)))
    sp = N.new("GeometryNodeSetPosition"); L.new(ob.outputs["Geometry"], sp.inputs["Geometry"]); L.new(mixv(t, sec(0), sec(4)), sp.inputs["Position"])
    s2 = N.new("GeometryNodeSetPosition"); L.new(sp.outputs[0], s2.inputs["Geometry"]); sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(N.new("GeometryNodeInputNormal").outputs[0], sc.inputs[0]); L.new(at("qd"), sc.inputs["Scale"]); L.new(sc.outputs[0], s2.inputs["Offset"]); L.new(s2.outputs[0], O.inputs[0]); return g
def _sleeves(f, out=.07):
    g = _nodes(_template())
    for s, sx in (("L", -1), ("R", 1)):
        f.arms[s].location.x += sx * out; A.upd(); o = A.arm_mesh(f, s); h = o.modifiers["cap"]; h.matrix_inverse = f.torso.matrix_world.inverted() @ o.matrix_world
        for n in ("bev", "wn"): o.modifiers.remove(o.modifiers[n])
        o.data.materials[0] = M_jacket(); m = o.modifiers.new("quilt", "NODES"); m.node_group = g
        band(f"{f.name}_cf{s}", -f.L2 + .002, -f.L2 + .168, .340, .410, .095, M_rib(), f.elbows[s])

# ---------------------------------------------------------------- jacket body: open C round the hoodie
ZR = [.085, .205] + [.205 + (1.625 - .205) * i / 5 for i in range(1, 6)]
def gap(z): return .235 + .045 * z / 1.6      # half the width of the open front
def _jacket(f, hx=.752, hy=.430, H_=.062):
    n = f.name; r = .13; T = _rr(hx, hy, r, [0.])[4]; Mc = 170; e = np.concatenate([[0], np.linspace(0, 1, Mc) ** 1.0, [1]]); rows = []
    for k, (a, b) in enumerate(zip(ZR, ZR[1:])):
        for u in np.linspace(0, 1, 17)[:-1 if k < len(ZR) - 2 else None]: rows.append((a + (b - a) * u, float(_puff(np.array(u))) * (H_ if k else .030), k, u))
    V = []; edge = lambda d, w: np.sqrt(np.clip(1 - (1 - np.clip(d / w, 0, 1)) ** 2, 0, 1))
    def row(z, bul, k, u, inn=None):
        g = gap(z); s = g + e * (T - 2 * g); x, y, nx, ny, _ = _rr(hx, hy, r, s); d = np.minimum(s - g, T - g - s); E = edge(d, .075); zz = min(z - ZR[0], ZR[-1] - z); Z = float(edge(np.array(zz), .06)); p = bul / H_; off = -.030 + E * Z * .030 + E * bul + .008 * _pucker(s / T, 13, 40 + k + (u > .5)) * (1 - .75 * p) * E
        off[[0, -1]] = -.09
        if inn is not None: off = np.full_like(off, inn)
        return np.stack([x + nx * off, y + ny * off, np.full_like(x, z)], 1)
    V.append(row(ZR[0] + .01, 0, 0, 0, -.10)); V += [row(*q) for q in rows]; V.append(row(ZR[-1] - .01, 0, 5, 1, -.12)); N = len(e); m = len(V); F = [(j * N + i + 1, j * N + i, (j + 1) * N + i, (j + 1) * N + i + 1) for j in range(m - 1) for i in range(N - 1)]
    _mesh(f"{n}_torso_mj", np.concatenate(V), F, M_jacket(), f.torso); zp = pbr("d7_zip", "#4B4E55", .38, .1, metal=.45)
    for sx in (-1, 1):      # zip along both edges, with a puller at the bottom of his left one
        P = [(sx * (gap(z) - .012), -hy + .012, z) for z in np.linspace(.10, 1.40, 12)]; FB.tube(f"{n}_zip{sx}", P, .017, zp, f.torso, 60, 8)
def _hoodie(f):
    n = f.name; o = next(q for q in f.torso.children if q.name.endswith("_torso_m")); o.data = o.data.copy(); q = np.empty(3 * len(o.data.vertices), np.float32); o.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); q[:, 0] *= .915; q[:, 1] *= .925; q[:, 2] -= .030 * np.clip((q[:, 2] - 1.2) / .2, 0, 1); o.data.vertices.foreach_set("co", q.ravel()); o.data.materials.clear(); o.data.materials.append(M_hood()); o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons)); o.data.update()
    band(f"{n}_hem", -.045, .112, .772, .456, .10, M_rib(), f.torso); y = -.86 * .925 / 2
    FS.block(f"{n}_pouch", (.465, .05, .40), (0, y - .006, .36), M_hood(), f.torso, .022, 4); FS.block(f"{n}_pouchl", (.425, .012, .012), (0, y - .034, .525), M_rib(), f.torso, .004, 2)
    _hood(f); cord = pbr("d7_cord", "#F1F1EE", .7, 0); tip = pbr("d7_tip", ORANGE, .4, .2)
    for sx, lo in ((-1, .80), (1, .88)): P = [(sx * .085, -.585, 1.33), (sx * .105, -.595, 1.25), (sx * .112, -.50, 1.14), (sx * .108, y - .022, 1.02), (sx * .100, y - .020, lo)]; FB.tube(f"{n}_cord{sx}", P, .0175, cord, f.torso, 40, 10); FB.tube(f"{n}_tip{sx}", [(sx * .100, y - .021, lo + .02), (sx * .099, y - .021, lo - .055)], .0225, tip, f.torso, 6, 12)
def _field(lo, hi, res): ax = [np.arange(a, b, res) for a, b in zip(lo, hi)]; return ax, np.stack(np.meshgrid(*ax, indexing="ij"), -1)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def _capsule(Q, P, R):
    d = np.full(Q.shape[:-1], 9.)
    for (a, ra), (b, rb) in zip(zip(P, R), list(zip(P, R))[1:]): a, b = np.array(a, float), np.array(b, float); t = np.clip(((Q - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = np.minimum(d, np.linalg.norm(Q - a - t[..., None] * (b - a), axis=-1) - (ra + (rb - ra) * t))
    return d
def _smooth_path(P, n=6): return [tuple(FB._cr([Vector(p) for p in P], i / (n * (len(P) - 1)))) for i in range(n * (len(P) - 1) + 1)] if False else P
def _hood(f):
    ax, Q = _field((-.86, -.74, .92), (.86, .86, 1.74), .0165); X, Y, Z = Q[..., 0], Q[..., 1], Q[..., 2]; d = np.full(X.shape, 9.)
    ell = lambda c, r: (np.linalg.norm((Q - np.array(c)) / np.array(r), axis=-1) - 1) * min(r)
    for s in (-1, 1): d = smin(d, _capsule(Q, [(s * .58, .32, 1.56), (s * .60, .08, 1.565), (s * .595, -.20, 1.567), (s * .555, -.415, 1.548), (s * .36, -.515, 1.455), (s * .18, -.535, 1.375), (s * .02, -.535, 1.325)], [.085, .088, .090, .092, .092, .088, .080]), .03)      # the hood's edge lies over the jacket collar and closes in front
    bag = ell((0, .50, 1.33), (.53, .235, .31)); rim = _capsule(Q, [(-.55, .42, 1.53), (-.34, .60, 1.51), (0, .67, 1.485), (.34, .60, 1.51), (.55, .42, 1.53)], [.08, .085, .09, .085, .08]); cut = np.abs(np.linalg.norm((Q - np.array((0, .50, 1.52))) / np.array((.50, .235, .17)), axis=-1) - 1)
    d = smin(d, smin(bag, rim, .035), .04); G = NH.GREY; V, F = G.decimate(*G.nets(d, [a[0] for a in ax], .0165), .35); return _mesh(f"{f.name}_hood", V, F, M_hood(), f.torso)

# ---------------------------------------------------------------- hair: one fused cloud of big snail curls
def _curls():
    """centres and radii in the space of the hair (head box half .566 x .543, top 1.086, front -y)"""
    r = np.random.RandomState(11); C = []
    def add(x, y, z, q, j=.02): c = np.array((x, y, z)) + r.uniform(-j, j, 3); O = np.array((0, .0, 1.0)); v = c - O; C.append((c + v / np.linalg.norm(v) * (.035 + .055 * (z > 1.4)) * (abs(y + .5) > .06), q * r.uniform(.98, 1.14)))
    for x, z, q in ((-.54, 1.07, .175), (-.28, 1.145, .195), (.0, 1.085, .180), (.26, 1.150, .200), (.53, 1.065, .175)): add(x, -.50 - .035 * (abs(x) < .4), z, q, .012)      # front row over the forehead
    for s in (-1, 1):
        for y, z, q in ((-.25, 1.10, .185), (.04, 1.08, .195), (.32, 1.09, .190)): add(s * .59, y, z, q)
    for x, q in ((-.50, .18), (-.25, .195), (.02, .19), (.28, .195), (.50, .18)): add(x, .54, 1.07, q)
    for x, y, z, q in ((-.38, -.36, 1.31, .19), (-.11, -.42, 1.34, .195), (.17, -.41, 1.33, .19), (.42, -.33, 1.30, .185), (-.52, -.08, 1.30, .185), (.54, -.04, 1.31, .19), (-.50, .22, 1.30, .19), (.50, .25, 1.29, .185), (-.27, .42, 1.30, .195), (.02, .45, 1.32, .19), (.28, .43, 1.29, .19)): add(x, y, z, q)
    for x, y, z, q in ((-.23, -.17, 1.47, .195), (.07, -.21, 1.50, .20), (.32, -.11, 1.45, .185), (-.29, .12, 1.46, .19), (.0, .08, 1.53, .20), (.28, .16, 1.45, .19), (-.04, .30, 1.44, .185)): add(x, y, z, q)
    return C
def _hair(f, res=.0145):
    ax, Q = _field((-.94, -.86, .18), (.94, .90, 1.92), res); X, Y, Z = Q[..., 0], Q[..., 1], Q[..., 2]; d = np.full(X.shape, 9.); O = np.array((0, .03, 1.00))
    box = lambda c, h, r: (lambda q: np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r)(np.abs(Q - np.array(c)) - (np.array(h) - r))
    core = box((0, .02, 1.15), (.52, .50, .22), .16); r = np.random.RandomState(5)
    # short sides and back: a thin close cap with small flat waves, lower at the back, sideburn in front of the ear line
    low = np.where(Y > .10, .40 + .0 * Y, .40 + .32 * np.clip((.10 - Y) / .42, 0, 1)); side = box((0, .055, .80), (.600, .535, .42), .20); side = np.maximum(side, low - Z); side = np.maximum(side, -(Y + .375) + .0 * X); S_ = np.where(Y > .47, X, Y); g_ = .150; r2 = np.random.RandomState(3); J = r2.uniform(-.034, .034, (40, 40, 2)); iu, iv = np.floor(S_ / g_).astype(int), np.floor(Z / g_).astype(int); dm = np.full(S_.shape, 9.)
    for du in (-1, 0, 1):
        for dv in (-1, 0, 1): a_, b_ = iu + du, iv + dv; j_ = J[a_ % 40, (b_ + 7 * (Y > .47)) % 40]; dm = np.minimum(dm, np.hypot(S_ - (a_ + .5 + .5 * (b_ % 2)) * g_ - j_[..., 0], Z - (b_ + .5) * g_ - j_[..., 1]))
    side = side - .030 * np.sqrt(np.clip(1 - (dm / .108) ** 2, 0, 1)) + .010      # tight short curls
    d = smin(core, side, .03)
    for i, (c, q) in enumerate(_curls()):
        P = Q - c; L = np.linalg.norm(P, axis=-1); m = L < q + .16
        if not m.any(): continue
        p, l = P[m], L[m]; n = c - O; n = n / np.linalg.norm(n); n = n + r.normal(0, .30 if i % 3 else .75, 3); n /= np.linalg.norm(n); pt = r.uniform(.105, .145); am = r.uniform(.65, 1.); f0, wb = r.uniform(0, 6.28), r.uniform(.5, 1.1);      # some curls look to the side; every one winds differently
        e1 = np.cross(n, (0, 0, 1.)); e1 = e1 / max(1e-6, np.linalg.norm(e1)) if np.linalg.norm(e1) > .05 else np.array((1., 0, 0)); e2 = np.cross(n, e1)
        th = np.arccos(np.clip(p @ n / np.maximum(l, 1e-6), -1, 1)); ph = np.arctan2(p @ e2, p @ e1); sg = 1 if i % 2 else -1; tw = np.cos(2 * math.pi * th * q / pt - sg * ph + f0 + wb * np.sin(ph + 2.1 * th + f0)); gr = .0125 * am * np.clip(.35 - tw, 0, 1.35) ** 1.5 * np.clip(th / .30, 0, 1) * np.clip((2.0 - th) / .5, 0, 1)
        d[m] = smin(d[m], l - q + gr, .018)
    G = NH.GREY; V, F = G.nets(d, [a[0] for a in ax], res); V, F = G.decimate(V, F, .30); o = _mesh(f"{f.name}_hair", V, F, M_hair(), f.hp); return o

# ---------------------------------------------------------------- high-tops
def _shoes(f):
    n = f.name; ll = f.hips_z - .12; w0 = f.S["torso"][0][1] * U; W_, O_, G_ = pbr("d7_shoe", WHITE, .42, .12), pbr("d7_sole", ORANGE, .5, .08), pbr("d7_lace", "#D9DBDF", .7, 0); T_ = pbr("d7_shoein", "#E4E5E8", .7, 0)
    for s in "LR":
        pv = f.legs[s]; old = next(o for o in pv.children if "_shoe" + s in o.name); bpy.data.objects.remove(old); P = []
        P.append(loft("t", [(-ll, .762, 1.03), (-ll + .115, .772, 1.04)], O_, None, .14, .03, .02, loc=(0, -.08, 0)))
        P.append(loft("t", [(-ll + .10, .752, 1.0), (-ll + .30, .715, .93)], W_, None, .15, .13, .01, loc=(0, -.08, 0)))
        P.append(loft("t", [(-ll + .16, .744, .86), (-ll + .47, .744, .84)], W_, None, .09, .035, .02, loc=(0, .010, 0)))      # ankle
        P.append(loft("t", [(-ll + .435, .752, .862), (-ll + .490, .752, .862)], O_, None, .095, .024, .022, loc=(0, .010, 0)))      # padded collar
        P.append(loft("t", [(-ll + .115, .60, .12), (-ll + .215, .54, .10)], T_, None, .05, .05, .01, loc=(0, -.545, 0)))      # toe cap
        for i in range(4): t = i / 3; z, y = ((-ll + .268, -.500), (-ll + .312, -.440), (-ll + .362, -.412), (-ll + .410, -.410))[i]; P.append(loft("t", [(z - .015, .38, .06), (z + .015, .38, .06)], G_, None, .028, .014, .014, loc=(0, y - .004, 0)))
        P.append(loft("t", [(-ll + .20, .16, .05), (-ll + .40, .16, .05)], O_, None, .02, .02, .02, loc=(0, .43, 0)))      # heel tab
        V, F, fm, mats, b = [], [], [], [O_, W_, T_, G_], 0
        for o in P:
            V += [tuple(v.co + o.location) for v in o.data.vertices]; F += [tuple(i + b for i in p.vertices) for p in o.data.polygons]; fm += [mats.index(o.data.materials[0])] * len(o.data.polygons); b = len(V); bpy.data.objects.remove(o)
        _mesh(f"{n}_shoe{s}", V, F, mats, pv, fm)

# ================================================================ the figure
def _devon(name="DEVON"):
    f = FE.Figure(name, cid="TEEN"); f.S = dict(f.S); n = name; skin0 = f.skin; f.skin = FS.pmat("e_skin_DEVON", SKIN, .54, 0, bump=.035, bscale=9, sss=.20, spec=.32, mottle=.035)
    for o in [o for o in f.root.children_recursive if o.type == "MESH" and ("_bd" in o.name or "_hair" in o.name)]: bpy.data.objects.remove(o, do_unlink=True)
    for os_ in f.faces.values(): [bpy.data.objects.remove(o, do_unlink=True) for o in os_]
    f.faces = {}; dup = {}
    for o in f.root.children_recursive:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] == skin0:
            k = o.data.name
            if k not in dup: dup[k] = o.data.copy(); dup[k].name = k.replace("e_skin_TEEN", "e_skin_DEVON"); dup[k].materials[0] = f.skin
            o.data = dup[k]
    for o in f.root.children_recursive:
        if o.type == "MESH" and ("_legm" in o.name or "_pelvis" in o.name): o.data.materials[0] = M_trouser()
        if o.type == "MESH" and "_pelvis" in o.name: o.data.transform(Matrix.Diagonal((.975, .95, 1, 1)))
        if o.type == "MESH" and "_legm" in o.name:
            q = np.empty(3 * len(o.data.vertices), np.float32); o.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); t = np.clip(-q[:, 2] / 1.3, 0, 1); q[:, 0] *= 1 - .065 * t; q[:, 1] *= 1 - .09 * t; o.data.vertices.foreach_set("co", q.ravel()); o.data.update()
    _hoodie(f); _jacket(f); _sleeves(f); _shoes(f); _hair(f); f.cid = "DEVON"; f.S["Dt"] = .96
    keep = FB.TX, FB.EXPRS, f.name; FB.TX, FB.EXPRS = TEX, ["smile", "blink"]
    try:
        for e in FB.EXPRS:
            for t in (False, True): paint("DEVON", "grin", 1. if e == "blink" else 0., (0, 0), (.5, .35, 0) if t else None).save(f"{TEX}/face_DEVON_{e}{'_talk' if t else ''}.png")
        f.name = "DEVON"; f._decals()
    finally: FB.TX, FB.EXPRS, f.name = keep
    C4.MINE.add("DEVON"); f.show = lambda ex="grin", *a, **k: C4.show(f, ex, *a, **k); A.upd(); f.show("grin"); A.upd(); return f
def make(id, name=None, **k):
    if str(id).upper() == "DEVON": return _devon(name or "DEVON")
    return C6.make(id, name, **k)

# ================================================================ arm poses with whole cuffs (all return C6.measure: 0 = clean)
def point_at(f, target, side="L", lean=4, face_to=.7):
    """arm stretched, finger at the world point; the other arm hangs"""
    C6._ready(f, True); A.zero(f); g = A.sx(side); C6._bend(f, lean, 5 * g, 0); m = A.M(f); T = Vector(target); sh = f.arms[side].matrix_world.translation.copy(); d = (T - sh).normalized(); a = C6._solve(f, side, sh + d * .955 * m.L * m.k, d, (0, 0, 1), "point", slack=(0, .3), prefer=(.7, .1, -.8), step=30); C6._lay(f, side, a, trim=True); o = A.other(side); A.hang(f, m, o); C6._lay(f, o, RH.sample(A, f, o), trim=True); A.look_at(f, T, face_to, body_=0, down=14); return C6.measure(f)
def wheel(f, z=2.55, dist=1.50, half=.50, turn=0., lean=3, roll=0.):
    """both C hands on a steering wheel: middle at world height z, dist in front of the figure's root, half = radius to the grip, turn = degrees of the wheel (keep it within 40)"""
    C6._ready(f); A.zero(f); C6._bend(f, lean, 0, roll); R_ = C6._rt(f); c = f.root.matrix_world.translation + R_ @ Vector((0, -dist * f.root.scale.x, 0)); c.z = z; w = A.M(f).w * f.root.scale.x
    for s in "LR": q = A.sx(s); an = rad(turn) * q; at = c + R_ @ Vector((q * half * math.cos(an), 0, half * math.sin(an))); fw = R_ @ Vector((-.10 * q, -1, .12)); bk = R_ @ Vector((q, -.05, .25)); a = C6._solve(f, s, at - fw.normalized() * .62 * w, fw, bk, "cup", slack=(0, .2, .4), prefer=(.55, .25, -.8)); C6._lay(f, s, a, trim=True)
    return C6.measure(f)
def sill(f, z=2.35, dist=1.14, side="R", lean=7):
    """leaning on a sill or a car window: one forearm lies across at world height z, the other arm hangs"""
    C6._ready(f); A.zero(f); q = A.sx(side); C6._bend(f, lean, 0, 3 * q, -4, -4 * q, 0); R_ = C6._rt(f); k = f.root.scale.x; at = f.root.matrix_world.translation + R_ @ Vector((q * .34, -dist, 0)) * k; at.z = z + .40; a = C6._solve(f, side, at, R_ @ Vector((-q, -.35, 0)), (0, 0, 1), "slab", low=z, slack=(0, .2, .4), prefer=(1, -.1, .1)); C6._lay(f, side, a); o = A.other(side); A.hang(f, A.M(f), o); C6._lay(f, o, RH.sample(A, f, o), trim=True); return C6.measure(f, z)

# ================================================================ faces
_L = CF.TB.FACE["TEEN"]; CF.register("DEVON", dict(ex=_L["ex"], ey=_L["ey"], rx=_L["rx"], ry=_L["ry"], by=84.5, my=41, mw=14, brow="thick", brow_col="#2B170C", brow_w=1.0, skin=SKIN))
C6.CUFFS["DEVON"] = C6.CUFFS["TEEN"]; C6.OUTS["DEVON"] = C6.OUTS["TEEN"]; C6.HATS["DEVON"] = dict(C6.HATS["TEEN"], at=(.05, 0, 1.42))
# brows = ((inner end, outer end, lift) picture left = his right, the same picture right = his left); talk = (smile, skew) of the speaking mouth
G_BROW = ((-.5, 0, 4.2), (-1.5, .5, -.8))
MOODS7 = {
    "grin": dict(brows=G_BROW, mouth="grin", talk=(1.2, .9), base="smile"),
    "big_grin": dict(brows=((0, 0, 4.6), (-1, .5, .5)), mouth="teeth", talk=(1.5, 1.), base="grin"),
    "stressed": dict(brows=((4.5, -4, 2.2), (3.5, -4, .4)), eye="big", gaze=(1.4, .3), mouth="clench", sweat=3, talk=(-.9, .35), base="worried"),
    "twitch": dict(brows=((3.5, -3, 2.6), (-1.5, 1., -2.0)), eye="big", pinch=.50, mouth="clench", sweat=2, talk=(-.4, .5), base="worried"),
    "twitch_hard": dict(brows=((4., -3, 3.4), (-3.4, 0, -4.4)), eye="big", pinch=.88, mouth="clench2", sweat=2, talk=(-.4, .5), base="worried"),
    "defensive": dict(brows=((-4.5, 1.5, -1.2), (-1.5, 2.0, 2.6)), lid=.16, gaze=(-2.6, 0), mouth="pout", talk=(-1.5, .25), base="angry"),
    "mocking": dict(brows=((0, .5, 5.0), (-2.5, .5, -3.4)), eye="cut", lid=.40, gaze=(0, 0), mouth="smirk", talk=(1.5, 1.25), base="smirk"),
    "whine": dict(brows=((6., -6, 1.2), (6., -6, .2)), eye="wet", mouth="wail", talk=(-2.6, .2), base="sad")}
for k, v in MOODS7.items(): C4.MOODS.setdefault(k, dict(base=v["base"], mouth=(0, 0, 0)))
_paint6 = C4.paint; W_ = (252, 249, 242, 255); DARK, TONGUE = (74, 24, 22, 255), (206, 88, 80, 255)
def _mouth7(q, F, k):
    y, T = F["my"], [-1 + i / 20 for i in range(41)]; sk = lambda u: 3.1 * (u + .45 * u * u)      # his left corner (picture right) is higher
    dim = lambda x, yy, s=1: CF.Pen0.stroke(q, [(x + .1 * s, yy + 2.9), (x + 1.7 * s, yy + .3), (x + 1.3 * s, yy - 2.5)], 1.8, BK, .4)      # cheek tick
    if k == "grin": P = [(21.5 * u + .8, y - 4.2 + 6.4 * u * u + 1.15 * sk(u)) for u in T]; q.stroke(P, 3.2, BK, .12); dim(P[-1][0] + .9, P[-1][1])
    elif k in ("teeth", "smirk"):
        a, h, x0 = (20.5, 13.5, .5) if k == "teeth" else (15.5, 8.2, 3.0); s_ = 1 if k == "teeth" else 1.5; top = [(a * u + x0, y + 1.0 + 3.4 * u * u + sk(u) * s_) for u in T]; w = lambda u: max(0, 1 - u * u) ** .55 * (1 if k == "teeth" else .30 + .35 * (u + 1)); bot = [(p[0], p[1] - h * w(u)) for p, u in zip(top, T)]
        q.poly(top + bot[::-1], DARK); k == "teeth" and q.poly([(p[0], min(t[1], p[1] + 3.6 * w(u))) for p, t, u in zip(bot, top, T)][3:-3] + bot[3:-3][::-1], TONGUE); q.poly(top[1:-1] + [(b[0], max(b[1], t[1] - (5.6 if k == "teeth" else 5.0))) for t, b in zip(top[1:-1], bot[1:-1])][::-1], W_); q.stroke(top[::2], 2.3, BK); q.stroke(bot[::2], 2.0, BK); dim(top[-1][0] + .9, top[-1][1] + .3)
    elif k in ("clench", "clench2"):
        a = 17.5; wv = .8 if k == "clench" else 1.3; h = 9.4; top = [(a * u, y + 3.8 + wv * math.sin(u * 9.5) + .8 * u) for u in T]; e = lambda u: (1 - abs(u) ** 7); bot = [(p[0], p[1] - h * e(u) + (wv * .5) * math.sin(u * 9.5 + 1.2) * e(u)) for p, u in zip(top, T)]; q.poly(top + bot[::-1], W_)
        for i in range(6, 40, 7): q.stroke([top[i], bot[i]], .9, (150, 134, 124, 255))
        q.stroke([(p[0] * .97, (p[1] + b[1]) / 2) for p, b in zip(top, bot)], 1.0, (120, 104, 96, 255)); q.stroke(top + bot[::-1] + top[:2], 2.3, BK)
    elif k == "pout": q.stroke([(-10.5, y - 3.4), (-5, y - .2), (1, y + 1.2), (6.5, y + .6), (10.5, y - 1.6)], 3.0, BK, .12); CF.Pen0.stroke(q, [(-4, y - 6.6), (0.5, y - 5.8), (5, y - 6.6)], 1.3, F["line"] + (200,), .5)
    elif k == "wail":
        a = 14.5; top = [(a * .86 * u, y + 8.5 - 9.5 * abs(u) ** 2.4) for u in T]; bot = [(a * u, y - 9.5 + 2.2 * (1 - u * u) + 1.0 * math.sin(u * 8)) for u in T]; q.poly(top + bot[::-1], DARK); q.poly([(px * .78, py + .4) for px, py in bot] + [(a * .70 * u, y - 4.6 + 3.2 * (1 - u * u)) for u in T[::-1]], TONGUE); q.poly([p for p in top if p[1] > y + 3.2] + [(a * .60, y + 3.0), (-a * .60, y + 3.0)], W_); q.stroke(top + bot[::-1] + top[:2], 2.5, BK, .1)
def _drop(q, x, y, r):
    D = [(x + r * math.sin(t) * (math.sin(t / 2) ** 1.2), y + r * 1.75 * math.cos(t)) for t in [2 * math.pi * i / 36 for i in range(36)]]; q.poly(D, (168, 218, 242, 245)); q.stroke(D + D[:2], .9, (84, 140, 176, 255)); q.ell(x - r * .28, y - r * .75, r * .24, r * .42, (255, 255, 255, 245))
def paint(cid, ex="smile", lid=0., gaze=(0, 0), mo=None, browup=0.):
    """Devon's printed face; everybody else is painted as before. mo = (open, wide, smile) while talking"""
    if cid != "DEVON": return _paint6(cid, ex, lid, gaze, mo, browup)
    ex = {"smile": "grin", "blink": "grin", "huge_grin": "big_grin", "smirk": "mocking", "worried": "stressed", "sad": "whine", "angry": "defensive"}.get(ex, ex); M = MOODS7.get(ex)
    if M is None: return _paint6(cid, ex, lid, gaze, mo, browup)
    F = CF.REG[cid]; q = CF.Pen0(); e, ey, rx, ry = F["ex"], F["ey"], F["rx"], F["ry"]; g0 = M.get("gaze", (0, 0)); gx, gy = g0[0] + gaze[0], g0[1] + gaze[1]; c = CF.hx(F["brow_col"]) + (255,)
    for s, (i, o, up) in zip((-1, 1), M["brows"]): y = min(F["by"] + up + browup, 90.5); q.stroke([(s * (e - 10), y + i - 1), (s * (e - 1), y + (i + o) / 2 + 1.7), (s * (e + 10.5), y + o)], 6.4, c, .32)
    for s in (-1, 1):
        l = max(lid, M.get("lid", 0) if M.get("eye") != "cut" else 0, M.get("pinch", 0) if s > 0 else 0); x, y = s * e + gx, ey + gy; k = M.get("eye")
        if l > .84:
            if M.get("pinch") and s > 0 and lid < .84: q.stroke([(x - 7.6, ey + 2.8), (x - 1, ey - .6), (x + 7.8, ey + 1.6)], 3.2, BK, .15); q.stroke([(x - 5.8, ey - 4.2), (x, ey - 5.4), (x + 6, ey - 3.6)], 1.3, F["line"] + (230,), .4)      # squeezed: lid line and a fold of skin
            else: q.stroke([(s * e - 6.6, ey - 2.4), (s * e, ey - 1.4), (s * e + 6.6, ey - 2.4)], 2.6, BK, .2)
            continue
        G = 1.12 if k in ("big", "wet") else 1.; r = ry * G * (1 - l)
        if k == "cut" or (M.get("pinch") and s > 0):      # heavy lid: the eye below a straight line, a skin fold over it
            h = max(M.get("lid", 0) if k == "cut" else M["pinch"], lid); cy = y + ry * G * (1 - 2 * h); P = [(x + rx * G * 1.05 * math.cos(t), min(cy, y + ry * G * math.sin(t))) for t in [2 * math.pi * i / 48 for i in range(48)]]; q.poly(P, BK); hw = rx * 1.05 * max(0, 1 - ((cy - y) / ry) ** 2) ** .5; q.stroke([(x - hw - 2.2, cy - .3), (x, cy + .7), (x + hw + 2.2, cy - .3)], 2.4, BK, .2); q.stroke([(x - hw - .5, cy + 3.6), (x, cy + 4.7), (x + hw + .5, cy + 3.6)], 1.2, F["line"] + (220,), .4); h < .45 and q.ell(x + 1.7, cy - 3.8, 1.6, 2.0, W_)
        else:
            q.ell(x, y - 2.2 * l, rx * G * (1 + .1 * l), r, BK); l < .5 and q.ell(x + 1.5, y - 2.2 * l + r * .46, 1.75 * G, 2.4 * G * (1 - l), (250, 244, 236, 250), .16)
            if k == "wet": q.ell(x - 2.0, y - r * .40, 1.5, 1.8, (235, 244, 250, 255)); _drop(q, s * (e + 5.5), ey - ry - 3.2, 2.7)
    if mo is None: _mouth7(q, F, M["mouth"])
    elif len(mo) > 2:
        sm, sk = M["talk"]; keep = F["mw"]; F["mw"] = 17.
        try: FP.mouth(q, cid, mo[0], mo[1], sm + mo[2], sk * (1 - .75 * max(0., -mo[1]))) if mo[0] > .04 else q.stroke([(12.5 * u, F["my"] + sm * 2.0 * u * u + 2.0 * sk * u) for u in (-1, -.6, -.2, .2, .6, 1)], 3.0, BK, .15)
        finally: F["mw"] = keep
    n = M.get("sweat", 0)
    for x, y, r in ((e + 19.5, ey + 12, 3.5), (-e - 20.5, ey + 3, 2.9), (e + 23, ey - 7, 2.3))[:n]: _drop(q, x, y, r)
    return q.im
C4.paint = paint; C4.VER = C4.VER + VER; C4.hook()      # base6 wraps C4.paint afterwards, so its own mouth shapes work for Devon too
def hook(): C4.hook()      # again if move_kit is imported later
FACES = {"DEVON": dict(twitch_a="twitch", twitch_b="twitch_hard", left_eye="twitch_hard", sweat="stressed", mock="mocking", cry="whine", default="grin")}
def face(f, mood="grin", **k): return f.show(FACES["DEVON"].get(mood, mood), **k) if f.cid == "DEVON" else C6.face(f, mood, **k)
