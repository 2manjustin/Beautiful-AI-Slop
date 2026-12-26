"""cast_ep6.py - the figures of Episode 6 "Silent Night, Violent Wok", on top of the Episode 5 cast (cast_ep5 = C5, unchanged; cast_ep4 = C5.C4). Importing only ADDS things.
  import cast_ep6 as C6
  leo, mom, gp, mei = (C6.make(n) for n in ("leo", "mom", "grandpa", "mei"))      with Santa hats / antlers on (hat=False: without)
  C6.hat_swing(f, side, fore)      ball and tail of the hat, -1 .. 1 each (0 = hangs still); hat_key(f, frame) keys it;  C6.antlers_wag(f, deg)
  C6.flour(leo, .6)                flour patches + grease spots, 0 = clean .. 1 = covered; flour_key(leo, frame)
  C6.face(f, "broken" | ..., viseme=, gaze=, lid=)      names of the script -> moods, see FACES;  f.show(mood) works as before
Front is -Y at rot 0. Kit side "R" (+X) is the figure's own LEFT hand."""
import hashlib, math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
import bpy, numpy as np
from mathutils import Vector, Matrix, geometry
from PIL import Image
if "cast_ep5" not in sys.modules and H not in sys.path: sys.path.append(H)
import cast_ep5 as C5
from cast_ep5 import C4, CK, CF, FB, FS, K, A, FP, BK, loft, pbr, empty, rad
VER = hashlib.md5(open(__file__, "rb").read()).hexdigest()[:6]
RED, FUR, HORN = "#A81C1E", "#EFEAE0", "#7B4A2A"

# hat of each person in the space of the hair (hp): middle of the fur band, tilt (x = back lower when positive, y = to one side), where the tail falls (x, y), size of the band
HATS = {"TEEN": dict(at=(.05, .00, 1.16), tilt=(3, 12, 0), fall=(1, -.10), tail=1.0),
        "MOM": dict(at=(0, .02, 1.07), tilt=(-7, -2, 0), fall=(-1, .10), tail=.92),
        "GRANDPA": dict(at=(0, .03, 1.10), tilt=(-7, 3, 0), fall=(1, .15), tail=.95)}


# ================================================================ geometry helpers
def _sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def _grid(name, P, mat, parent, closed_u=False, caps=True):
    """P[j][i] = points: rings i (closed) along j -> mesh"""
    P = np.asarray(P, float); m, n = P.shape[:2]; V = P.reshape(-1, 3).tolist(); F = [(j * n + i, j * n + (i + 1) % n, ((j + 1) % m) * n + (i + 1) % n, ((j + 1) % m) * n + i) for j in range(m if closed_u else m - 1) for i in range(n)]
    if caps and not closed_u: F += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); return FS._finish(name, me, mat, parent)
def _recalc(o):
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def _lumps(Q, step, seed):
    """0..1 height of rounded moulded tufts over the surface points Q"""
    r = np.random.RandomState(seed); S = Q[r.permutation(len(Q))]; C = []
    for p in S:
        if not C or np.min(np.linalg.norm(np.array(C) - p, axis=1)) > step: C.append(p)
    C = np.array(C); d = np.full(len(Q), 9.)
    for c in C: d = np.minimum(d, np.linalg.norm(Q - c, axis=1))
    return np.sqrt(np.clip(1 - (d / (step * .92)) ** 2, 0, 1))
def _local(o, hp): return np.array(hp.matrix_world.inverted() @ o.matrix_world)
def _outline(P2, n=96, blur=3.0):
    """rounded convex outline round 2D points -> radius for n directions"""
    P2 = P2[:: max(1, len(P2) // 4000)]; h = [P2[i] for i in geometry.convex_hull_2d([Vector(p) for p in P2.tolist()])]; T = np.arange(n) * 2 * math.pi / n; R = np.full(n, 9.)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(h, h[1:] + h[:1])) < 0: h = h[::-1]
    for a, b in zip(h, h[1:] + h[:1]):
        e = b - a; nn = np.array([e[1], -e[0]])
        if np.hypot(*nn) < 1e-9: continue
        nn = nn / np.hypot(*nn); c = float(nn @ a); dn = nn[0] * np.cos(T) + nn[1] * np.sin(T); R = np.where(dn > 1e-6, np.minimum(R, c / np.maximum(dn, 1e-6)), R)
    k = np.exp(-.5 * (np.arange(-9, 10) / blur) ** 2); k /= k.sum(); return sum(w * np.roll(R, i - 9) for i, w in enumerate(k))


def fur(): return FS.pmat("c6_fur", FUR, .80, 0, bump=.08, bscale=14, spec=.25, ao=("#B9AFA0", .05))
def felt(): return FS.pmat("c6_hat", RED, .50, .10, bump=.05, bscale=5, spec=.42, mottle=.04)


# ================================================================ Santa hat
def santa(f, **k):
    """chunky toy Santa hat, fitted to this figure's own hair: the band is wrapped round the hair, the hair above it is pressed inside, so none comes through"""
    S = dict(HATS.get(f.cid, HATS["MOM"]), **k); n = f.name; hp = f.hp; A.upd(); g = empty(f"{n}_santa", S["at"], hp); g.rotation_euler = [rad(v) for v in S["tilt"]]; A.upd(); f.hat = g; T = np.array(hp.matrix_world.inverted() @ g.matrix_world); I = np.linalg.inv(T)
    hair = [o for o in hp.children_recursive if o.type == "MESH" and "hair" in o.name.lower() and "santa" not in o.name]; loc = {o: _local(o, hp) for o in hair}
    def get(o): q = np.empty(3 * len(o.data.vertices), np.float32); o.data.vertices.foreach_get("co", q); M = I @ loc[o]; return q.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    P = np.concatenate([get(o) for o in hair if "bun" not in o.name]); N = 96; th = np.arange(N) * 2 * math.pi / N; R = _outline(P[np.abs(P[:, 2]) < .13][:, :2], N)
    # the hair above the band goes inside the hat
    for o in hair:
        q = get(o); r = np.hypot(q[:, 0], q[:, 1]); a = np.arctan2(q[:, 1], q[:, 0]) % (2 * math.pi); lim = np.interp(a, np.append(th, 2 * math.pi), np.append(R, R[0])) * .90; w = _sm((q[:, 2] + .06) / .08); s = np.minimum(1, lim / np.maximum(r, 1e-6)); s = 1 + (s - 1) * w; q[:, :2] *= s[:, None]; q[:, 2] = np.where(q[:, 2] > .12, .12 + .10 * np.tanh((q[:, 2] - .12) / .3), q[:, 2])
        if o.data.users > 1: o.data = o.data.copy()
        M = np.linalg.inv(I @ loc[o]); q = q @ M[:3, :3].T + M[:3, 3]; o.data.vertices.foreach_set("co", q.astype(np.float32).ravel()); o.data.update()
    # red body: a dome over the hair and a tail that folds over and hangs outside the band, melted into one piece
    d = Vector((*S["fall"], 0)).normalized(); d = np.array(d); z_ = np.array((0, 0, 1.)); u_ = np.cross(z_, d); tl = S["tail"]; rm = float(R.mean()); rd = float(np.interp(math.atan2(d[1], d[0]) % (2 * math.pi), np.append(th, 2 * math.pi), np.append(R, R[0]))); xe = rd + .33
    def smooth(X, n):      # smooth curve through the points
        X = np.array(X, float); out = []
        for v in np.linspace(0, len(X) - 1, n):
            i = min(int(v), len(X) - 2); w = v - i; p0, p1, p2, p3 = X[max(0, i - 1)], X[i], X[i + 1], X[min(len(X) - 1, i + 2)]; out.append(.5 * (2 * p1 + (p2 - p0) * w + (2 * p0 - 5 * p1 + 4 * p2 - p3) * w * w + (3 * p1 - p0 - 3 * p2 + p3) * w ** 3))
        return np.array(out)
    dome = smooth([(-.05, 1.0, 0), (.10, .99, 0), (.22, .94, .01), (.34, .84, .03), (.45, .71, .06), (.55, .54, .10), (.62, .34, .13), (.655, .08, .15)], 50); cs, sn = np.cos(th)[:, None], np.sin(th)[:, None]; x_, y_ = np.array((1., 0, 0)), np.array((0, 1., 0))
    D1 = [z_ * z + d * sh + (cs * x_ + sn * y_) * (((R * (1 - _sm(z / .5)) + rm * _sm(z / .5)) * k)[:, None]) for z, k, sh in dome]
    NT = 90; cr = smooth([(.10, .30, .34), (.13, .48, .36), (.24, .64, .325), (.44, .735, .275), (xe * .66, .685, .235), (xe * .85, .50, .20), (xe * .96, .27, .165), (xe, .06 + .08 * (1 - tl), .135)], NT); t = np.linspace(0, 7, NT); C = cr[:, :1] * d + cr[:, 1:2] * z_; tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; D2 = []
    for j in range(NT):
        e = np.cross(u_, tg[j]); q = cr[j, 2] * np.ones(N)
        for s0, dp in ((3.1, .07), (4.0, .09), (4.9, .07)): q = q * (1 - dp * math.exp(-((t[j] - s0) / .16) ** 2) * (.6 - .4 * np.cos(th)))      # soft moulded folds at the bend
        D2.append(C[j] + q[:, None] * (cs * e + sn * u_))
    import bmesh; bm = bmesh.new()
    for k, G_ in enumerate((D1, D2)): o = _recalc(_grid(f"{n}_santa_s{k}", G_, felt(), g)); bm.from_mesh(o.data); bpy.data.objects.remove(o, do_unlink=True)
    src = bpy.data.meshes.new(f"{n}_santa_src"); bm.to_mesh(src); bm.free(); me = FS._fuse(f"{n}_santa_cone", src, .017, 12); me.materials.append(felt()); o = bpy.data.objects.new(f"{n}_santa_cone", me); C4.E._link(o, g); [setattr(p, "use_smooth", True) for p in me.polygons]
    # swing: two shape keys, 1 = 30 degrees
    V = np.array([v.co[:] for v in me.vertices]); near = np.concatenate([np.argmin(np.linalg.norm(q[:, None] - C[None], axis=2), axis=1) for q in np.array_split(V, max(1, len(V) // 4000))]); w = (_sm((t[near] - 3.2) / 3.4) * _sm((1.32 - np.linalg.norm(V - C[near], axis=1) / cr[near, 2]) / .16))[:, None]; pv = C[int(np.argmin(np.abs(t - 3.6)))]; end = C[-1]; o.shape_key_add(name="Basis", from_mix=False); g["end"] = end.tolist()
    for nm, ax in (("side", d), ("fore", u_)):
        s = o.shape_key_add(name=nm, from_mix=False); s.slider_min, s.slider_max = -1.5, 1.5; Q = V + np.cross(ax, V - pv) * .52 * w; s.data.foreach_set("co", Q.astype(np.float32).ravel()); s.value = 0; g["d_" + nm] = (np.cross(ax, end - pv) * .52).tolist()
    # fur band
    m = 44; ring = []
    A_ = np.arange(m) * 2 * math.pi / m; big = 288; Tb = np.arange(big) * 2 * math.pi / big; Rb = np.interp(Tb, np.append(th, 2 * math.pi), np.append(R, R[0])); sg = lambda v, p: np.sign(v) * np.abs(v) ** p; off, zz = .100 * sg(np.cos(A_), .8), .125 * sg(np.sin(A_), .8)
    nr = np.stack([np.cos(Tb), np.sin(Tb)], 1); B = np.zeros((big, m, 3)); B[..., 0:2] = nr[:, None] * (Rb[:, None] + .030 + off[None])[..., None]; B[..., 2] = zz; Nn = np.zeros_like(B); Nn[..., 0:2] = nr[:, None] * np.cos(A_)[None, :, None]; Nn[..., 2] = np.sin(A_); B = B + Nn * (_lumps(B.reshape(-1, 3), .098, 3).reshape(big, m)[..., None] * .052 - .018); _recalc(_grid(f"{n}_santa_band", B, fur(), g, True))
    # ball
    b = empty(f"{n}_santa_ballg", end, g); r = .175; a, c = np.meshgrid(np.linspace(.04, math.pi - .04, 46), np.arange(80) * 2 * math.pi / 80, indexing="ij"); Q = np.stack([np.sin(a) * np.cos(c), np.sin(a) * np.sin(c), np.cos(a)], -1); Q = Q * (r - .018 + .052 * _lumps(Q.reshape(-1, 3) * r, .098, 5).reshape(a.shape))[..., None]; Q[..., 2] -= .06; _recalc(_grid(f"{n}_santa_ball", Q, fur(), b)); f.hat_ball = b; f.hat_cone = o; f.hat_R = R; A.upd(); return g


def hat_swing(f, side=0., fore=0.):
    """tail and ball of the hat: side = across the way it falls, fore = outwards / inwards (+ = towards the head). -1 .. 1 = 30 degrees each"""
    if getattr(f, "hat_cone", None) is None: return
    kb = f.hat_cone.data.shape_keys.key_blocks; kb["side"].value, kb["fore"].value = side, fore; g = f.hat; f.hat_ball.location = Vector(g["end"]) + Vector(g["d_side"]) * side + Vector(g["d_fore"]) * fore
def hat_key(f, frame):
    [f.hat_cone.data.shape_keys.key_blocks[k].keyframe_insert("value", frame=frame) for k in ("side", "fore")]; f.hat_ball.keyframe_insert("location", frame=frame)
def hat_check(f):
    """hair or head outside the red shell above the band (0 = none), widest slit between band and hair just below it"""
    A.upd(); I = np.array(f.hat.matrix_world.inverted()); S = A.Solid([f.hat_cone]); out = {}; up = Vector((.013, .017, 1)).normalized()
    for o in [o for o in f.hp.children_recursive + list(f.head.children) if o.type == "MESH" and ("hair" in o.name.lower() or "_headm" in o.name) and "santa" not in o.name]:
        W = A._co(o)[0]; q = W @ I[:3, :3].T + I[:3, 3]; W = W[q[:, 2] > .115]; W = W[:: max(1, len(W) // 1500)]; bad = 0.
        for p in W.tolist():
            hits, c = 0, Vector(p)      # inside = odd number of walls above the point
            while hits < 20:
                l = S.t.ray_cast(c, up)[0]
                if l is None: break
                hits += 1; c = l + up * 1e-4
            if hits % 2 == 0: bad = max(bad, S.t.find_nearest(p)[3])
        out[o.name] = round(bad, 3)
    return out


# ================================================================ Mei's antlers
def antlers(f, y=-.27, col=RED):
    """headband over the hair (in front of the pigtails) with two chunky moulded antlers"""
    n = f.name; hp = f.hp; A.upd(); g = empty(f"{n}_antlers", (0, y, 0), hp); P = []
    for o in hp.children_recursive:
        if o.type == "MESH" and o.name.lower().endswith("_hair"): M = _local(o, hp); q = np.array([v.co[:] for v in o.data.vertices]) @ M[:3, :3].T + M[:3, 3]; P.append(q)
    P = np.concatenate(P); P = P[np.abs(P[:, 1] - y) < .075]; zc = .55; R = _outline(np.stack([P[:, 0], P[:, 2] - zc], 1), 96, 2.); th = np.arange(96) * 2 * math.pi / 96; rr = lambda a: np.interp(a % (2 * math.pi), np.append(th, 2 * math.pi), np.append(R, R[0])); T = np.linspace(rad(-2), rad(182), 90); m = 24; S = np.arange(m) * 2 * math.pi / m; sg = lambda v, p: np.sign(v) * np.abs(v) ** p; rings = []
    for j, a in enumerate(T):
        k = 1 - .75 * max(0, 1 - min(j, 89 - j) / 3) ** 2; c = rr(a) + .012; e = np.array((math.cos(a), 0, math.sin(a))); rings.append(np.array((0, 0, zc)) + e * (c + .036 * k * sg(np.cos(S), .6))[:, None] + np.array((0, 1., 0)) * (.066 * k * sg(np.sin(S), .6))[:, None])
    _recalc(_grid(f"{n}_antler_band", rings, pbr("c6_hband", col, .42, .25), g)); H_ = FS.pmat("c6_horn", HORN, .46, .10, bump=.05, bscale=8, spec=.4, mottle=.05, ao=("#4A2A16", .05)); f.antler = {}
    for s, q in (("L", -1), ("R", 1)):
        a = rad(90 - 33 * q); r = float(rr(a)); e = empty(f"{n}_antlerg{s}", (r * math.cos(a), 0, zc + r * math.sin(a) + .02), g); e.rotation_euler = (rad(-6), 0, 0); balls = [(0, 0, 0, .115, .098, .06)]
        for pts, r0, r1 in (([(0, 0, -.02), (.09, 0, .20), (.24, 0, .40), (.30, 0, .62), (.26, 0, .84)], .078, .056), ([(.13, 0, .27), (.01, -.02, .42), (-.03, -.02, .54)], .062, .052), ([(.27, 0, .48), (.42, 0, .56), (.50, 0, .70)], .060, .050)):
            X = np.array(pts); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
            for v in np.linspace(0, 1, int(L[-1] / .022)):
                p = [np.interp(v * L[-1], L, X[:, i]) for i in range(3)]; w = r0 + (r1 - r0) * v; balls.append((q * p[0], p[1], p[2], w, w * .92, w))
        FS.blob(f"{n}_antler{s}", balls, H_, e, voxel=.017, smooth=10); f.antler[s] = e
    A.upd(); return g
def antlers_wag(f, deg=0., side=0.):
    """whole antlers: deg = forward (+) / back, side = both to one side (toy springs while she runs)"""
    for s in "LR": f.antler[s].rotation_euler = (rad(-6 - deg), rad(side), 0)


# ================================================================ flour and grease
# spots: (middle, radius) in the rest shape of each part; hp space for head parts. k = how early the spot comes
def _spots(f):
    D_, th, hw, hh, hd, L1, L2 = f.S["Dt"] / 2, f.th, f.hw / 2, f.hh, f.hd / 2, f.L1, f.L2
    return dict(torso=[((-.42, -D_, th * .74), .30, 1.), ((.50, -D_, th * .30), .34, .95), ((-.30, -D_, th * .22), .22, .5), ((.36, -D_, th * .80), .20, .45), ((0, D_, th * .6), .40, .5)],
                arm=[((0, -.40, -L1 * .55), .26, .8), ((.30, -.1, -L1 * 1.1), .30, .6), ((0, -.40, -L1 - L2 * .55), .30, 1.), ((-.30, .1, -L1 - L2 * .6), .30, .8)],
                head=[((hw * .66, -hd, hh * .33), .165, 1.), ((-hw * .80, -hd, hh * .22), .13, .7)], hair=[((-.30, -.66, .98), .24, 1.), ((.45, -.55, .90), .20, .7), ((.62, .1, .85), .26, .8), ((-.62, .2, .70), .24, .6)],
                hand=[((0, 0, -.45), .55, 1.)], leg=[((.0, -.40, -.35), .26, .7), ((.1, -.40, -.95), .20, .45)])
GREASE = dict(torso=[((.20, -1, .52), .085), ((-.52, -1, .42), .065), ((.56, -1, .60), .05), ((-.12, -1, .12), .055)], arm=[((.05, -.40, -.95), .07), ((-.12, -.40, -.35), .05)], hand=[], head=[], hair=[], leg=[((-.05, -.40, -.60), .07)])


def _mix_mat(m0, kind, spots, grease, rest, key):
    """copy of a material with a flour layer (powdery, matt, broken edge) and dark greasy drops; both follow the node value "flour" """
    m = m0.copy(); m.name = f"c6_{key}"; nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(x for x in N if x.type == "BSDF_PRINCIPLED"); V = N.new("ShaderNodeValue"); V.name = V.label = "flour"; V.outputs[0].default_value = 0
    def math_(op, a, b_=None, c=None, clamp=False):
        x = N.new("ShaderNodeMath"); x.operation = op; x.use_clamp = clamp
        for i, v in enumerate((a, b_, c)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: L.new(v, x.inputs[i])
        return x.outputs[0]
    if rest: at = N.new("ShaderNodeAttribute"); at.attribute_name = "rest_position"; pos = at.outputs["Vector"]
    else: pos = N.new("ShaderNodeTexCoord").outputs["Object"]
    def noise(sc, det=4., rough=.6): x = N.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = sc; x.inputs["Detail"].default_value = det; x.inputs["Roughness"].default_value = rough; L.new(pos, x.inputs["Vector"]); return x.outputs[0]
    def dist(p): x = N.new("ShaderNodeVectorMath"); x.operation = "DISTANCE"; L.new(pos, x.inputs[0]); x.inputs[1].default_value = p; return x.outputs["Value"]
    big, fine = noise(5.5), noise(24., 3.); f = V.outputs[0]; tot = None
    for p, r, k in spots:      # patch grows with the strength, its edge is broken up by noise
        q = math_("SUBTRACT", math_("MULTIPLY", math_("SUBTRACT", math_("MULTIPLY", f, 1.35), (1 - k) * .75), 1.0), math_("DIVIDE", dist(p), r)); q = math_("ADD", q, math_("MULTIPLY", math_("SUBTRACT", big, .5), 1.7)); tot = q if tot is None else math_("MAXIMUM", tot, q)
    tot = math_("ADD", tot, math_("MULTIPLY", math_("SUBTRACT", fine, .5), .55)); on = math_("MULTIPLY", f, 8., clamp=True); fl = math_("MULTIPLY", math_("MULTIPLY", math_("MULTIPLY_ADD", tot, 1.7, .10, True), .86), on)
    def lay(sock, fac, val):
        old = b.inputs[sock]; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA" if sock == "Base Color" else "FLOAT"; i, j, o = (6, 7, 2) if sock == "Base Color" else (2, 3, 0); L.new(fac, mx.inputs[0])
        if old.is_linked: L.new(old.links[0].from_socket, mx.inputs[i])
        else: mx.inputs[i].default_value = old.default_value
        mx.inputs[j].default_value = val; L.new(mx.outputs[o], old)
    if grease:
        gt = None
        for p, r in grease: q = math_("SUBTRACT", 1.0, math_("DIVIDE", dist(p), r)); q = math_("ADD", q, math_("MULTIPLY", math_("SUBTRACT", big, .5), .8)); gt = q if gt is None else math_("MAXIMUM", gt, q)
        gr = math_("MULTIPLY", math_("MULTIPLY", math_("MULTIPLY", gt, 5., clamp=True), .62), math_("MULTIPLY", f, 2., clamp=True)); lay("Base Color", gr, (.030, .018, .008, 1)); lay("Roughness", gr, .12)
    lay("Base Color", fl, (.86, .80, .70, 1)); lay("Roughness", fl, .95); lay("Coat Weight", fl, 0.); return m


def flour(f, v=.6):
    """0 = clean, .3 dusted (cheek, sleeves, hands), .6 kitchen battle, 1 = covered. First call builds the layers; later calls only set the value"""
    if not hasattr(f, "_flour"):
        f._flour = []; S = _spots(f); hands = {o for s in "LR" for o in f.hands[s].values()}; made = {}
        for o in [o for o in f.root.children_recursive if o.type == "MESH" and "santa" not in o.name and "antler" not in o.name and "_f_" not in o.name and "shown" not in o.name and "shoe" not in o.name and "_neck" not in o.name]:
            nm = o.name.lower(); kind = "hand" if o in hands else "hair" if "hair" in nm else "head" if "_headm" in nm else "torso" if "_torso_m" in nm else "arm" if "_armm" in nm or "_sleeve" in nm else "leg" if "_legm" in nm or "_kleg" in nm else None
            if kind is None: continue
            sp, gr = S[kind], [((p[0], -f.S["Dt"] / 2 if p[1] == -1 else p[1], p[2] * f.th if kind == "torso" else p[2]), r) for p, r in GREASE[kind]]; mir = kind in ("arm", "hand", "leg") and "L" in o.name.split("_", 1)[-1][-1:]; sp = [((-p[0], p[1], p[2]), r, k) for p, r, k in sp] if mir else sp; gr = [((-p[0] * .5, p[1], p[2] * .8), r) for p, r in gr] if mir else gr
            if kind == "arm": o.add_rest_position_attribute = True
            if o.data.users > 1: o.data = o.data.copy()
            for i, m0 in enumerate(o.data.materials):
                key = f"{f.name}_{kind}{'L' if mir else ''}_{m0.name}"
                if key not in made: made[key] = _mix_mat(m0, kind, sp, gr, kind == "arm", key); f._flour.append(made[key])
                o.data.materials[i] = made[key]
                if kind == "hand": f.skin = made[key]      # hands that are made later get it too
    for m in f._flour: m.node_tree.nodes["flour"].outputs[0].default_value = v
    f._flour_v = v; return f
def flour_key(f, frame): [m.node_tree.nodes["flour"].outputs[0].keyframe_insert("default_value", frame=frame) for m in f._flour]


# ================================================================ people
def make(id, name=None, hat=True, **k):
    f = C5.make(id, name, **k)
    if hat and f.cid in HATS: santa(f)
    elif hat and f.cid == "GIRL": antlers(f)
    A.upd(); return f


# ================================================================ faces: script word -> mood
NEW = dict(locked_in=dict(base="angry", eye="cut", lid=.46, browup=-2.6, mouth="clench"), dead=dict(base="flat", eye="cut", lid=.74, gaze=(0, 0), browup=-3.2, mouth=(0, 0, 0), bags=1), weak_smile=dict(base="sad", eye="cut", lid=.46, gaze=(0, -1.0), browup=-1.0, mouth=(0, 0, .85), bags=1), crack=dict(base="worried", eye="wide", browup=.6, mouth=(1., .2, -2.), sweat=1))
for k, v in NEW.items(): C4.MOODS[k] = v; CF.MOODS.setdefault(k, v)
C4.LEO.update({k: (k, 0) for k in NEW}); _fam5 = C4.family_paint
def family_paint(cid, ex, lid=0., gaze=(0, 0), mo=None, browup=0., old=None):
    """crack = scream with a breaking voice: mouth wide open, corners hanging; with a mouth shape it talks with hanging corners"""
    if ex in ("furious", "for_yale") and mo is not None and mo[0] > .04: mo = (mo[0], max(-.45, min(mo[1], -.05)), -2.6)      # angry talk with hanging corners
    if cid == "TEEN" and ex in ("crack", "frantic", "exhausted", "weak_smile", "giving_up"): browup -= 2.4      # raised inner brows stay below the fringe that the hat leaves free
    if ex != "crack": return _fam5(cid, ex, lid, gaze, mo, browup, old)
    if mo is not None: return _fam5(cid, ex, lid, gaze, (max(.045, mo[0]), max(-.45, min(mo[1], -.05)), -2.8), browup, old)
    keep = FP.mouth; FP.mouth = lambda *a, **k: None
    try: im = _fam5(cid, ex, lid, gaze, (0, 0, 0), browup, old)
    finally: FP.mouth = keep
    y = CF.TB.FACE[cid]["my"] - 1; a = 15.; q = CF.Pen0(); T = [-1 + i / 20 for i in range(41)]; top = [(a * .92 * t, y + 9.5 - 15.5 * abs(t) ** 2.3) for t in T]; bot = [(a * t, y - 9.0 + 1.6 * (1 - t * t) + (1.6 if abs(t) > .97 else 0)) for t in T]; q.poly(top + bot[::-1], (92, 24, 26, 255)); q.poly([(px * .80, py) for px, py in bot] + [(a * .74 * t, y - 5.6 + 3.6 * (1 - t * t)) for t in T[::-1]], (214, 92, 88, 255)); q.poly([p for p in top if p[1] > y + 3.6] + [(a * .60, y + 3.4), (-a * .60, y + 3.4)], (252, 249, 242, 255)); q.stroke(top + bot[::-1] + top[:2], 2.3, BK, .1)
    return Image.alpha_composite(im.convert("RGBA"), q.im.convert("RGBA").resize(im.size))
C4.family_paint = family_paint; C4.VER = VER; hook = C4.hook; hook()      # call C6.hook() again if move_kit is imported later
FACES = {"TEEN": dict(clean="deadpan", broken="dead", manic="locked_in", scream="crack", weak_smile="weak_smile", frantic="frantic"), "MOM": dict(order="furious", yell="for_yale", cheerful="satisfied"), "GRANDPA": dict(sip="sipping_closed", serene="serene", blank="deadpan"), "GIRL": dict(hurried="frantic")}
def face(f, what="clean", **k): m = FACES.get(f.cid, {}).get(what, what); return f.show(m, **k)


# ================================================================ POSES of Episode 6 (table: NOTES.md)
# Every pose is a function of t (0..1 where it moves), call it per frame, then A.key(f, frame, props). Hands are solved once in the world (cached on the figure) and blended, so they stay planted while the body moves.
# All return measured numbers, 0 = clean: body / table / prop = depth of hand + forearm inside, cuff = skin outside the cuff, hands = hand in hand, miss = wrist does not reach.
import rest_hand as RH
V = lambda *a: Vector(a); sm = lambda x: float(_sm(x)); seg = lambda t, a, b: sm((t - a) / (b - a)); mix = lambda a, b, u: a + (b - a) * u
CUFFS = {"TEEN": (.340, .410, .07, -.70), "GRANDPA": (.352, .392, .07, -.712, -.668, .325), "GIRL": (.192, .197, .05, -.46)}      # opening in the elbow's space; Mom has bare arms
OUTS = {"TEEN": .07, "GRANDPA": .07, "GIRL": .045, "MOM": 0.}
_LP = {}
def cuff(f, s):
    """how far skin comes out through the side of the cuff (0 = whole). Measured on the hand's surface above the lower edge of the cuff"""
    if f.cid not in CUFFS: return 0.
    hx, hy, r, z0 = CUFFS[f.cid][:4]; o = A.hand_obj(f, s); k = o.data.name
    if k not in _LP: w = np.array([v.co[:] for v in o.data.vertices]); e = np.array([x.vertices[:] for x in o.data.edges]); w = np.vstack([w[e[:, 0]] + (w[e[:, 1]] - w[e[:, 0]]) * u for u in np.linspace(0, 1, 6)]); _LP[k] = w
    m = np.array(f.elbows[s].matrix_world.inverted() @ o.matrix_world); p = _LP[k] @ m[:3, :3].T + m[:3, 3]; p = p[p[:, 2] > z0]
    if not len(p): return 0.
    hw_ = np.tile([hx - r, hy - r], (len(p), 1))
    if len(CUFFS[f.cid]) > 4: up, x2 = CUFFS[f.cid][4:]; hw_[p[:, 2] > up] -= hx - x2      # Grandpa: narrower sleeve above the thin white cuff
    d = np.abs(p[:, :2]) - hw_; return max(0., float((np.hypot(np.maximum(d[:, 0], 0), np.maximum(d[:, 1], 0)) + np.minimum(d.max(1), 0) - r).max()))
def _ready(f, up=False):
    """hands a little out of the cuffs; up = sleeves for lifted arms"""
    if up: C4.lifted_shoulders(f)
    for s in "LR": f.props["hand" + s].location.z = -f.L2 - OUTS.get(f.cid, 0)
    A.upd()
def _reach(f, s, W_, pole):
    """f.reach that knows about the hand being pushed out of the cuff"""
    d = -f.props["hand" + s].location.z - f.L2; f.L2 += d
    try: return f.reach(s, W_, pole)
    finally: f.L2 -= d
def _rt(f): return f.root.matrix_world.to_3x3().normalized()
def _w(f, x, y, z): return f.root.matrix_world @ V(x, y, z)      # point in the space of the figure's feet (front = -y)
def _own(f): return A.Solid([m for m in A.meshes(f) if any(k in m.name for k in ("_torso_m", "_headm", "_legm", "_kleg", "_pelvis", "santa", "_hair", "_flap", "_khem"))])
def _bend(f, lean=0, yaw=0, roll=0, hx=0, hy=0, hz=0): f.torso.rotation_euler = (rad(lean), rad(roll), rad(yaw)); f.head.rotation_euler = (rad(hx), rad(hy), rad(hz)); A.upd()
def _low(f, s): return float(min(A.hand_pts(f, s)[:, 2].min(), A.fore_pts(f, s, .5)[:, 2].min()))


def _solve(f, s, wrist, fwd, back, kind="cup", solids=(), low=None, slack=(0, .35, .7), prefer=(.35, .25, -1), own=None, step=24):
    """one hand in the world: wrist, direction of the fingers, back of the hand. Tries the elbow all round and lets the hand give way towards the forearm (slack) until cuff, body and things are free. low = nothing below this height -> key"""
    if kind == "point": A.point_hand(f, s)
    if kind in ("palm", "stop"): C5.palm_hand(f, s, kind)
    f.set_hand(s, kind); own = own or _own(f); S_ = [x for x in solids if x is not None]; wrist, fwd, back = Vector(wrist), Vector(fwd).normalized(), Vector(back); pr = (f.torso.matrix_world.to_3x3() @ V(prefer[0] * A.sx(s), *prefer[1:])).normalized(); best = None; h = f.props["hand" + s]
    for sl in slack:
        if best and best[0] < .30: break
        for g in range(0, 360, step):
            W_ = wrist.copy(); u = (W_ - f.arms[s].matrix_world.translation).normalized(); e1 = u.cross(V(0, 0, 1)); e1 = e1.normalized() if e1.length > .05 else V(1, 0, 0); pole = e1 * math.cos(rad(g)) + u.cross(e1) * math.sin(rad(g))
            for k in range(2 if low is not None else 1):
                err = _reach(f, s, W_, pole); fa = (h.matrix_world.translation - f.elbows[s].matrix_world.translation).normalized(); f.orient_hand(s, fwd.slerp(fa, sl) if sl else fwd, back)
                if low is not None: W_.z += max(0, low + .004 - _low(f, s)) if k == 0 else 0
            P = np.concatenate([A.hand_pts(f, s), A.fore_pts(f, s)]); b = math.degrees(fa.angle(-h.matrix_world.to_3x3().col[2])); dp = own.depth(P)[0]; ds = max([x.depth(P)[0] for x in S_] or [0]); cu = cuff(f, s); lw = max(0, low - _low(f, s)) if low is not None else 0
            c = 12 * err + 25 * max(0, cu - .004) + 8 * max(0, dp - .008) + 8 * max(0, ds - .008) + 8 * lw + .5 * sl + .012 * max(0, b - 30) + .22 * (1 - pole.dot(pr))
            if best is None or c < best[0]: best = (c, RH.sample(A, f, s), dict(err=err, cuff=cu, body=dp, solid=ds, bend=b, slack=sl))
    q = dict(best[1], info=best[2]); _lay(f, s, q); return q
def _lay(f, s, a, trim=False):
    """key -> arm. trim = the hand gives way towards the forearm just as far as needed to keep the cuff whole (free hands; not for hands that hold something)"""
    f.set_hand(s, a["k"]); _reach(f, s, a["W"], f.torso.matrix_world.to_3x3() @ a["p"]); h = f.props["hand" + s]; h.rotation_euler = (h.parent.matrix_world.to_3x3().normalized().inverted() @ a["Q"].to_matrix()).to_euler("XYZ", h.rotation_euler); A.upd()
    if trim and f.cid in CUFFS and cuff(f, s) > .006:
        q0 = h.rotation_euler.to_quaternion(); q1 = (q0 @ V(0, 0, 1)).rotation_difference(V(0, 0, 1)) @ q0; tw = 2 * math.atan2(q1.z, q1.w); q1 = Matrix.Rotation(round(tw / (math.pi / 2)) * math.pi / 2, 3, "Z").to_quaternion(); lo, hi = 0., 1.      # straight and square in the cuff
       
        for _ in range(7): c = (lo + hi) / 2; h.rotation_euler = q0.slerp(q1, c).to_euler("XYZ", h.rotation_euler); A.upd(); lo, hi = (lo, c) if cuff(f, s) < .006 else (c, hi)
        h.rotation_euler = q0.slerp(q1, hi).to_euler("XYZ", h.rotation_euler); A.upd()
def _mv(a, d): return dict(a, W=a["W"] + Vector(d))
def _rotk(a, axis, deg): return dict(a, Q=(Matrix.Rotation(rad(deg), 3, Vector(axis)) @ a["Q"].to_matrix()).to_quaternion())
def _mx(a, b, u): return dict(W=a["W"].lerp(b["W"], u), Q=a["Q"].slerp(b["Q"], u), p=a["p"].lerp(b["p"], u).normalized(), k=(a if u < .5 else b)["k"])
def _tr(ks, t):
    if t <= ks[0][0]: return ks[0][1]
    for (a, p), (b, q) in zip(ks, ks[1:]):
        if t <= b: return _mx(p, q, seg(t, a, b))
    return ks[-1][1]
def _mem(f, key, make):
    """solve once; again when the figure stands somewhere else"""
    d = f.__dict__.setdefault("_k6", {}); k = (key, tuple(round(v, 3) for r in f.root.matrix_world for v in r))
    if k not in d: d[k] = make()
    return d[k]
def _lp(f, a):      # key world -> torso space (hands that go with the body)
    I = f.torso.matrix_world.inverted(); return dict(a, W=I @ a["W"], Q=I.to_3x3().normalized().to_quaternion() @ a["Q"])
def _pw(f, a): M_ = f.torso.matrix_world; return dict(a, W=M_ @ a["W"], Q=M_.to_3x3().normalized().to_quaternion() @ a["Q"])
def _hang(f, s, out=.10): A.hang(f, A.M(f), s, out)
def measure(f, table=None, props=(), hands="RL", tol=.01):
    """depths of hands + forearms, 0 = clean (below tol; own body below .03, sleeve against jacket, as in Episode 5)"""
    A.upd(); own = _own(f); r = {}; T = table if table is None or isinstance(table, (int, float)) else A.Solid(A.meshes(table)); Q = [(p.name if hasattr(p, "name") else str(i), A.Solid(A.meshes(p))) for i, p in enumerate(props)]
    for s in hands:
        P = np.concatenate([A.hand_pts(f, s), A.fore_pts(f, s)]); r["body" + s] = own.depth(P)[0]; r["cuff" + s] = cuff(f, s)
        if T is not None: r["table" + s] = max(0, T - _low(f, s)) if isinstance(T, (int, float)) else T.depth(P)[0]
        for n, q in Q: r[f"{n}{s}"] = q.depth(P)[0]
    if len(hands) > 1: r["hands"] = A.Solid([A.arm_mesh(f, "L"), A.hand_obj(f, "L")]).depth(np.concatenate([A.hand_pts(f, "R"), A.fore_pts(f, "R")]))[0]
    return {k: (0 if v < (.03 if k[:4] == "body" else .017 if k[:4] == "cuff" and f.cid == "GRANDPA" else tol) else round(float(v), 3)) for k, v in r.items()}
def _place(o, M_): o.parent = None; o.matrix_parent_inverse = Matrix(); sc = o.scale.copy(); l, q, _ = M_.decompose(); o.location = l; o.rotation_mode = "XYZ"; o.rotation_euler = q.to_euler("XYZ", o.rotation_euler); o.scale = sc; A.upd()
def _nos(M_): return Matrix.LocRotScale(M_.translation, M_.to_3x3().normalized().to_quaternion(), None)
def _hm(a): return Matrix.Translation(a["W"]) @ a["Q"].to_matrix().to_4x4()
def _hk(M_, a): return dict(a, W=M_.translation.copy(), Q=M_.to_3x3().normalized().to_quaternion())
def _inner(f, s, x, sgn):      # smallest distance of the hand from the plane through x (world) along the figure's own right-left axis
    ax = np.array(_rt(f) @ V(1, 0, 0)); return float((((A.hand_pts(f, s) - np.array(x)) @ ax) * sgn).min())


# ---------------------------------------------------------------- Leo at the prep line
def _claw(f, s, at, dx, z, fwd, gap=None, solids=(), low=2.16, kind="cup"):
    """C hand coming down on the point `at`; dx = how far its tip is to the side, z = height of the tip above the table, gap = distance the hand keeps from the middle plane"""
    q = A.sx(s); R_ = _rt(f); w = A.M(f).w; fw = (R_ @ V(q * fwd[0], fwd[1], fwd[2])).normalized(); bk = R_ @ V(-q * -fwd[2], 0, abs(fwd[0])); tip = Vector(at) + R_ @ V(q * dx, 0, 0); tip.z = low + z; a = _solve(f, s, tip - fw * 1.02 * w, fw, bk, kind, solids, low, prefer=(.8, .3, -.4))
    if gap is not None: g = _inner(f, s, at, q); a = _mv(a, R_ @ V(q * (gap - g), 0, 0)); _lay(f, s, a)
    return a
FOLD = ((0, "open"), (.22, "corners"), (.42, "pinch"), (.58, "pinch"), (.70, "press"), (1., "open"))
def fold(f, t, at=None, z=2.16, lean=9, solids=()):
    """both hands fold one rangoon at the world point `at` (default: in front of him). One cycle t 0..1: hands open beside the flat wrapper, corners up, pinched together .42-.58, pressed, open. Show the wrapper below t .42, the finished rangoon above. Stand so that `at` is less than .4 beside his middle"""
    _ready(f); at = Vector(at) if at is not None else _w(f, 0, -1.22, z); A.zero(f)
    def make():
        l = _rt(f).inverted() @ (at - f.root.location); yaw = max(-28, min(28, math.degrees(math.atan2(l.x, -l.y)) * .6)); _bend(f, lean, yaw); K_ = {"yaw": yaw}
        for n, dx, h, fw, gap in (("open", .42, .05, (-.62, -.42, -.62), .30), ("corners", .26, .16, (-.66, -.36, -.62), .19), ("pinch", .12, .06, (-.64, -.30, -.70), .11), ("press", .14, .03, (-.66, -.30, -.66), .13)):
            for s in "RL": K_[n + s] = _claw(f, s, at, dx, h, fw, gap, solids, z)
        return K_
    k = _mem(f, ("fold", tuple(at), z, lean), make); t = t % 1. if t != 1 else 1.; b = math.sin(2 * math.pi * t); _bend(f, lean + 1.6 * seg(t, .2, .42) * (1 - seg(t, .7, 1)), k["yaw"], .8 * b, 15, 0, -k["yaw"] * .3 + 1.5 * b)
    for s in "RL": _lay(f, s, _tr([(a, k[n + s]) for a, n in FOLD], t), True)
    return measure(f, z)


def typing_hand(f, s, lap, z=2.16):
    """resting key of one hand over the keys of its own half of the laptop"""
    q = A.sx(s); P = [g.matrix_world.translation for g in A.grips(lap) if g.get("use") == "type"]; I = _rt(f).inverted(); c = max(P, key=lambda v: (I @ v).x * q) if P else A.aim_point(lap); w = A.M(f).w; R_ = _rt(f); fw = R_ @ V(-q * .10, -1, -.10); sol = A.Solid(A.meshes(lap)); a = _solve(f, s, V(c.x, c.y, z + .42) - fw * .62 * w, fw, V(0, 0, 1), "slab", (), z + .02, prefer=(.8, .3, -.2))
    lo, hi = -.45, .3      # sinks until it touches the keys
    for _ in range(10):
        c_ = (lo + hi) / 2; _lay(f, s, _mv(a, (0, 0, c_))); lo, hi = (lo, c_) if sol.depth(np.concatenate([A.hand_pts(f, s), A.fore_pts(f, s)]))[0] < .004 and _low(f, s) > z else (c_, hi)
    return _mv(a, (0, 0, hi))
def dual(f, t, lap, at=None, toss=None, z=2.16, taps=5, lean=9, type_side="R"):
    """dual wield: his LEFT hand (kit R) types on `lap`, the right one folds rangoons alone. t 0..1 = one rangoon: claw open over the wrapper, pinch .25-.40, carried to `toss` .62, back. taps = key strokes in that time (whole number loops)"""
    _ready(f); A.zero(f); o = A.other(type_side); q = A.sx(o); at = Vector(at) if at is not None else _w(f, q * .95, -1.12, z); toss = Vector(toss) if toss is not None else at + _rt(f) @ V(q * .55, -.05, 0)
    def make():
        _bend(f, lean, 0); y = typing_hand(f, type_side, lap, z); g = lambda p, h, fw: _claw(f, o, p, 0, h, fw, None, (), z); return dict(type=y, open=g(at, .22, (-.18, -.42, -.86)), pinch=g(at, .06, (-.12, -.36, -.92)), up=g(at.lerp(toss, .5), .46, (-.05, -.45, -.86)), drop=g(toss, .20, (.05, -.45, -.86)))
    k = _mem(f, ("dual", lap.name, tuple(at), tuple(toss), z, taps), make); t = t % 1. if t != 1 else 1.; b = math.sin(2 * math.pi * t); _bend(f, lean + .8 * b, 0, 1.2 * b, 13, 0, 5 * b); p = t * taps % 1.; hop = math.sin(math.pi * p); i = int(t * taps) % 3; R_ = _rt(f); x = [mix((-.10, .08, 0)[i], (.08, 0, -.10)[i], sm(p))][0]
    _lay(f, type_side, _rotk(_mv(k["type"], R_ @ V(x, 0, .085 * hop)), R_ @ V(1, 0, 0), -7 * hop)); _lay(f, o, _tr([(0, k["open"]), (.25, k["pinch"]), (.40, k["pinch"]), (.52, k["up"]), (.64, k["drop"]), (.72, k["drop"]), (.84, k["up"]), (1, k["open"])], t), True); return measure(f, z, [lap])


def cramped(f, t=1., sec=0., shake=1., z=2.16):
    """holds up both hands, fingers stuck in a C (the C is open to the camera). t 0 = low in front of him .. 1 = up at chin height, sec = seconds: tremble"""
    _ready(f, True); A.zero(f); _bend(f, 2, 0, 0, 8); m = A.M(f); R_ = f.torso.matrix_world.to_3x3()
    def make():
        K_ = {}
        for s in "RL":
            q = A.sx(s); K_["lo" + s] = _solve(f, s, A.W(f, (m.px * .80, -(m.fr + .56 * m.L), m.sz * .66), s), R_ @ V(q * -.10, -.75, .45), R_ @ V(q, 0, 0), "cup", (), z); K_["up" + s] = _solve(f, s, A.W(f, (m.px * .96, -(m.fr + .50 * m.L), m.sz * .86), s), R_ @ V(q * .04, -.30, 1), R_ @ V(q, 0, 0), "cup", (), z)
        return K_
    k = _mem(f, ("cramped", z), make); u = sm(t); n = lambda a, b: shake * u * (math.sin(sec * a) + .6 * math.sin(sec * b + 1)) * .6; _bend(f, 2 - 2 * u, 0, .5 * n(11, 17), 8 + 3 * u, 0, 2 * math.sin(sec * 1.7) * u)
    for s in "RL":
        a = _tr([(0, k["lo" + s]), (1, k["up" + s])], t); a = _mv(a, (.010 * n(37, 53 + 5 * A.sx(s)), 0, .012 * n(43, 31))); _lay(f, s, _rotk(a, R_ @ V(0, 1, 0), 2.6 * n(41 + 3 * A.sx(s), 29)), True)
    return measure(f, z)


def buried(f, sec=0., arm_out=0., side="L", solids=()):
    """seated in the boxes up to the chest: arms down at his sides under the heap; arm_out 0..1 = one C hand works its way up beside the head (the boxes there have to go first: they are in its way). Seat him first (A.place(f, S["marks"]["win_leo"]))"""
    _ready(f, True); A.zero(f); m = A.M(f); _bend(f, -2, 0, 0, 3)
    def make():
        for s in "RL": _hang(f, s, .02)
        K_ = {s: RH.sample(A, f, s) for s in "RL"}; q = A.sx(side); K_["out"] = _solve(f, side, A.W(f, (m.px + .20 * m.L, -.12 * m.L, m.sz + .52 * m.L), side), V(0, 0, 1) + _rt(f) @ V(q * .12, 0, 0), _rt(f) @ V(q, 0, 0), "cup", solids, prefer=(1, 0, -.3)); K_["mid"] = _solve(f, side, A.W(f, (m.px + .42 * m.L, -.30 * m.L, m.sz - .10 * m.L), side), V(0, 0, 1) + _rt(f) @ V(q * .3, 0, 0), _rt(f) @ V(q, 0, 0), "cup", (), prefer=(.6, 0, -1)); return K_
    k = _mem(f, ("buried", side), make); b = math.sin(sec * 2.1); _bend(f, -2 + .8 * b, 0, 0, 3 + b, 5, 1.5 * math.sin(sec * 1.3))
    for s in "RL": _lay(f, s, k[s] if s != side or arm_out <= 0 else _tr([(0, k[s]), (.5, k["mid"]), (1, k["out"])], arm_out), True)
    return measure(f)


def scream_up(f, t=1., sec=0., table=None):
    """screams back with both arms thrown up, palms to the front (04 c3b). t 0 = hands low in front .. 1 = up; body leans back. sec = seconds: arms shake with the scream"""
    _ready(f, True); A.zero(f); _bend(f, -5, 0, 0, 0); m = A.M(f); R_ = f.torso.matrix_world.to_3x3()
    def make():
        K_ = {}
        for s, up in (("R", .30), ("L", .40)):
            q = A.sx(s); K_["lo" + s] = _solve(f, s, A.W(f, (m.px * .80, -(m.fr + .56 * m.L), m.sz * .66), s), R_ @ V(q * -.10, -.75, .45), R_ @ V(q, 0, 0), "mitt", (), table); K_["up" + s] = _solve(f, s, A.W(f, (m.px + .40 * m.L, -(m.fr + .20 * m.L), m.sz + up * m.L), s), R_ @ V(q * .30, -.10, 1), R_ @ V(0, 1, .1), "mitt", (), None, prefer=(.8, .2, -1))
        return K_
    k = _mem(f, ("scream", table), make); u = sm(t); an = math.sin(math.pi * min(1, t / .3)) * (t < .3); n = math.sin(sec * 47) * .6 + math.sin(sec * 31); _bend(f, mix(7, -5, u) + 4 * an, 0, .4 * n * u, mix(8, -6, u) + 4 * an, 0, .8 * n * u)
    for s in "RL": _lay(f, s, _mv(_tr([(0, k["lo" + s]), (1, k["up" + s])], t), (0, 0, .012 * n * u * A.sx(s) - .06 * an)), True)
    return measure(f, table)


# ---------------------------------------------------------------- Mom
def slam(f, tray, t, at, z=2.16, lift=.85, table=None):
    """slams the wrapper tray (P6.wrapper_tray) on the table: t 0 = carried in front of her, .40 = lifted high, .62 = IMPACT, then the tray stays and the hands hold on. at = world (x, y) where it lies at the end; stand about 1.35 behind that point"""
    A.zero(f); _bend(f, 15); yaw = C5.yaw(f); at = V(at[0], at[1], z + .003); w = A.M(f).w; END = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")
    def make():
        _place(tray, END); sol = A.Solid([o for o in A.meshes(tray) if "_h" not in o.name[-3:]]); K_ = {}; R_ = _rt(f)
        for s in "RL":
            q = A.sx(s); g = max(A.grips(tray), key=lambda g: (_rt(f).inverted() @ (g.matrix_world.translation - f.root.location)).x * q).matrix_world.translation; L_ = []
            for ph in (35, 48, 60, 72):
                fw = R_ @ V(-q * math.sin(rad(ph)), 0, -math.cos(rad(ph))); a = _solve(f, s, g - fw * .56 * w, fw, R_ @ V(q * math.cos(rad(ph)), 0, -math.sin(rad(ph))) * -1, "cup", [sol], z, slack=(0,), prefer=(1, .4, .1)); i = a["info"]; L_.append((12 * i["err"] + 8 * i["solid"] + 8 * i["body"] + .010 * max(0, i["bend"] - 30), ph, a))
            K_[s] = min(L_, key=lambda x: x[0])[2]; K_["r" + s] = END.inverted() @ _hm(K_[s])
        return K_
    k = _mem(f, ("slam", tray.name, tuple(at)), make); R_ = _rt(f); up = 1.05 * lift * seg(t, 0, .36) * (1 - max(0, min(1, (t - .44) / .18)) ** 2) + .42 * (1 - seg(t, .0, .3)); hit = math.exp(-(t - .62) / .07) * math.cos((t - .62) * 45) if t >= .62 else 0; back = .32 * (1 - seg(t, .44, .60)); M_ = Matrix.Translation(R_ @ V(0, back, max(0, up) if t < .62 else 0)) @ END @ Matrix.Rotation(rad(5 * seg(t, .1, .4) * (1 - seg(t, .46, .60))), 4, "X"); _place(tray, M_); _bend(f, 3 + 12 * seg(t, .42, .62) - 5 * seg(t, .1, .4) * (1 - seg(t, .42, .6)) + 2.5 * hit, 0, 0, 4 * seg(t, .4, .6) + 4 * hit)
    for s in "RL": _lay(f, s, _hk(M_ @ k["r" + s], k[s]))
    miss = max((f.props["hand" + s].matrix_world.translation - (M_ @ k["r" + s]).translation).length for s in "RL"); return dict(measure(f, z, [tray]), miss=0 if miss < .015 else round(miss, 3))


def bark(f, target, t=1., side="R", sec=0., over=None):
    """barks orders beside somebody's shoulder: the OUTER arm shoots past him, finger at the world point `target` (turned away from it only as far as `over`, the figure in front, needs to stay free). t 0 = finger drawn back .. 1 = arm out (stab: go 0 - 1 - .4 - 1), the other fist sits on the hip. Her face stays free over his shoulder; stand her 1.9-2.1 to the side of him and 1.0 behind"""
    _ready(f, True); A.zero(f); g = A.sx(side); u = sm(t); target = Vector(target); _bend(f, 10, 0, 0, 0); m = A.M(f); o = A.other(side); T_ = f.torso.matrix_world.to_3x3()
    def make():
        S_ = [A.Solid(A.meshes(over))] if over is not None else []; sh = f.arms[side].matrix_world.translation; d0 = (target - sh).normalized(); f0 = V(*(_rt(f) @ V(0, -1, 0))); best = None
        for k in (1, .8, .6, .4, .2, 0, -.15):
            d = f0.lerp(d0, k); d.z = min(d0.z, -.10); d.normalize(); a = _solve(f, side, sh + d * .955 * m.L, d, V(0, 0, 1), "point", S_, None, slack=(0,), prefer=(.7, .1, -.8), step=30); i = a["info"]; c_ = 10 * max(0, i["solid"] - .01) + 8 * i["body"] + .6 * (1 - k)
            if best is None or c_ < best[0]: best = (c_, a, d)
        a, d = best[1:]; b = _solve(f, side, sh + (d + V(0, 0, .28)).normalized() * .76 * m.L + _rt(f) @ V(.18 * g, 0, .05), (d + V(0, 0, .35)).normalized(), V(0, 0, 1), "point", S_, None, prefer=(.8, .3, -.6), step=30); return a, b
    a, b = _mem(f, ("bark", side, tuple(target)), make); _bend(f, 5 + 5 * u, 3 * g * u, 0, 0); _lay(f, side, _mx(b, a, u)); A.arm(f, o, (m.half + .30 * m.w, -.42 * m.fr, .20 * m.th), (-.35, -.75, -.45), (.75, -.2, .5), (1, .45, -.1), "mitt"); f.head.rotation_euler = (0, 0, 0); A.look_at(f, target, .7, body_=0, down=14); r = measure(f)
    if over is not None: S_ = A.Solid(A.meshes(over)); d = max(S_.depth(np.concatenate([A.hand_pts(f, s), A.fore_pts(f, s, 0)]))[0] for s in "RL"); r["other"] = 0 if d < .01 else round(d, 3)
    return r


def turn_sign(f, S, t, side="R", sign_at=None, push=.20):
    """turns the window sign over (S = P6.window(), sign_at = P6.sign_at): the C hand grips the lower edge, swings it away from her and up (t 0 .. push; that is the way sign_at turns), lets go with a shove and comes down; the sign swings over by itself and settles at t 1. Stand her at win_mom, she steps closer by herself (feet do not move during t)"""
    G = S.get("sign", S); T = G["turn"]; A.zero(f); _bend(f, 2, 0, 0, -8); m = A.M(f); w = m.w; R_ = _rt(f); g = A.sx(side); h2 = .88 + .03
    fol = push * .82; brd = [o for o in T.children_recursive if o.type == "MESH" and ("_board" in o.name or "_rim" in o.name)]
    gn, gz = A.grasp_hand(f, side, .125 / m.k)
    def key_at(tt):      # hand in line with the board, its edge deep in the C
        sign_at(S, tt); A.upd(); M3 = T.matrix_world.to_3x3().normalized(); fw = M3 @ V(0, 0, 1); e = T.matrix_world @ V(0, 0, -h2 + .10); x = f.arms[side].matrix_world.translation.x + g * .05; return V(x, e.y, e.z) - fw * gz * w, fw, M3 @ V(0, 1, 0)
    def make():
        if not getattr(f, "_signstep", False):      # so near that the arm reaches the edge
            _bend(f, 4, 0, 0, -8); wr = key_at(0)[0]; d = wr - f.arms[side].matrix_world.translation; r = .985 * m.L; want = math.sqrt(max(.02, r * r - d.z ** 2 - d.x ** 2)); mv = R_ @ V(0, -1, 0); f.root.location += mv * max(0, d.dot(mv) - want); f._signstep = True; A.upd()
        _bend(f, 4, 0, 0, -8); K_ = []
        for u in (0, .2, .35, .5, .62, .74, .87, 1):
            wr, fw, n = key_at(u * fol); K_.append((u * fol, _solve(f, side, wr, fw, n, gn, (), None, slack=(0,), prefer=(.8, .3, -1))))
        off = _mv(K_[-1][1], K_[-1][1]["Q"].to_matrix() @ V(0, 0, .42)); end = _solve(f, side, A.W(f, (m.px + .10, -(m.fr + .50 * m.L), m.sz + .05 * m.L), side), R_ @ V(0, -.45, .9), R_ @ V(g, 0, 0), gn, (), None, prefer=(.6, .3, -1)); return K_ + [(fol + .10, off), (.72, end)]
    if not getattr(f, "_signstep", False): make()
    K_ = _mem(f, ("sign", side, push), make); _bend(f, 4 - 12 * seg(t, fol, fol + .12) + 8 * seg(t, .74, 1), 0, 0, -12 - 3 * seg(t, .1, .5) + 8 * seg(t, .74, 1)); sign_at(S, t); A.upd(); _hang(f, A.other(side)); i = 0
    for i in range(len(K_) - 1):
        if t <= K_[i + 1][0]: break
    a, b = K_[i], K_[i + 1]; _lay(f, side, _mx(a[1], b[1], max(0, min(1, (t - a[0]) / (b[0] - a[0]))))); r = measure(f); s_ = A.Solid(brd); d = s_.depth(np.concatenate([A.hand_pts(f, side), A.fore_pts(f, side)]))[0]; hd = s_.depth(C5.pts(f.head, 3000))[0]; return dict(r, sign=0 if d < .01 else round(d, 3), head_sign=0 if hd < .01 else round(hd, 3), gap=round(s_.gap(A.hand_pts(f, side)), 3))


# ---------------------------------------------------------------- Mei runs
def _legbox(f):
    if not hasattr(f, "_lb"):
        f.use_knees(True)
        for s in "LR": f.legs[s].rotation_euler = (0, 0, 0); f.knees[s].rotation_euler = (0, 0, 0)
        A.upd(); I = np.array(f.legs["R"].matrix_world.inverted()); P = np.array(C4.shoe_pts(f, "R")) @ I[:3, :3].T + I[:3, 3]; H_ = -P[:, 2].min(); so = P[P[:, 2] < -H_ + .02]; f._lb = (float(H_), float(-so[:, 1].max()), float(-so[:, 1].min()))      # height, heel, toe (forward = +)
    return f._lb
def _roll(f, a):
    """planted straight leg at angle a (+ = in front): how far the hip is ahead of the sole's middle and how high. The shoe rolls over its heel, then over its toe: no sliding"""
    H_, he, to = _legbox(f); a = rad(a); u = he if a > 0 else to; return u - (u * math.cos(a) + H_ * math.sin(a)), -(u * math.sin(a) - H_ * math.cos(a))
def run_length(f, A_=27, air=.38): return 2 * ((_roll(f, -A_)[0] - _roll(f, A_)[0]) + air)      # way of one full cycle (two steps)
def run(f, way, start, rot, menus=None, A_=27, air=.38, hop=.11, side="L"):
    """Mei sprints: way = distance run from `start` (world x, y) in the direction rot (0 = -Y, 90 = +X). Give way = speed * seconds (about 5-7 units a second); the legs follow from the way, so the planted foot never slides. menus = prop held up in the C hand `side` (kit L = her side towards a camera at -Y when she runs to +X), front outwards; the other arm pumps -> overlaps + slide data"""
    _ready(f); f.use_knees(True); f.root.rotation_euler = (0, 0, rad(rot)); H_, he, to = _legbox(f); st = _roll(f, -A_)[0] - _roll(f, A_)[0]; half = st + air; n = math.floor(way / half); v = way - n * half; lead = "R" if n % 2 == 0 else "L"; back = A.other(lead); fw = V(math.sin(rad(rot)), -math.cos(rad(rot)), 0); hipz = -.12 + f.hips_z
    if v < st:      # one foot carries: find the angle of the leg for this way
        lo, hi = -A_, A_; goal = _roll(f, A_)[0] + v
        for _ in range(24): c = (lo + hi) / 2; lo, hi = (c, hi) if _roll(f, c)[0] > goal else (lo, c)
        a = (lo + hi) / 2; z = _roll(f, a)[1]; ang = {lead: a}; kn = {lead: 0}; u = (v + air) / (st + 2 * air)
    else: u0 = (v - st) / air; z = _roll(f, A_)[1] + hop * 4 * u0 * (1 - u0); ang, kn = {}, {}; u = None
    def swing(p):      # free leg, p 0..1 from toe-off to contact
        e = sm(p); return mix(-A_, A_, e) + 16 * math.sin(math.pi * p) * (p > .0) - 9 * math.sin(math.pi * min(1, p * 2)) * (p < .5), 44 * math.sin(math.pi * min(1, p * 1.08)) ** 1.2 if p < .926 else 0
    if u is not None: ang[back], kn[back] = swing(u)
    else: p = (v - st) / (st + 2 * air); ang[lead], kn[lead] = swing(p); ang[back], kn[back] = swing((v + air) / (st + 2 * air))
    p = Vector((*start[:2], 0)) + fw * way; f.root.location = (p.x, p.y, z - hipz); ph = math.pi * (n + v / half)      # ph: one step = pi
    for s in "LR": f.legs[s].location.z = -.12; f.legs[s].rotation_euler = (rad(-ang[s]), 0, 0); f.knees[s].rotation_euler = (rad(kn[s]), 0, 0)
    A.upd()
    for s in "LR":      # free foot: the short leg slides up into the shorts just as far as it needs to clear the floor
        if s != lead or v >= st: f.legs[s].location.z += max(0, .035 - float(np.array(C4.shoe_pts(f, s))[:, 2].min())); f._lift = f.legs[s].location.z + .12
    A.upd()
    c = math.cos(ph) ; _bend(f, 10, 7 * c, 2 * c, -7 + 2 * math.cos(2 * ph), 0, -6 * c); m = A.M(f); T_ = f.torso.matrix_world.to_3x3(); o = A.other(side) if menus is not None else None
    if menus is not None:
        def make():
            q = A.sx(side); b = None
            for x, y, h, tl in [(x, y, h, tl) for tl in (.2, .5, .8) for x, y, h in ((.20, .10, .95), (.30, .02, .90), (.28, .20, 1.05), (.34, .16, .85))]:
                a = _solve(f, side, A.W(f, (m.px + x, -(m.fr + y * m.L), m.sz * h), side), T_ @ V(0, -tl, 1), T_ @ V(q, 0, 0), "cup", (), None, slack=(0,), prefer=(.5, .3, -1), step=36); i = a["info"]; c_ = 12 * i["err"] + 25 * i["cuff"] + 9 * i["body"] + .01 * max(0, i["bend"] - 30) + .3 * tl; b = (c_, a, tl) if b is None or c_ < b[0] else b
            a = b[1]; fw = -(a["Q"].to_matrix().col[2]); c = a["W"] + fw * .66 * m.w; M_ = Matrix.Translation(c - fw * .05) @ (f.torso.matrix_world.to_3x3().normalized() @ Matrix.Rotation(math.atan(b[2]), 3, "X") @ Matrix.Rotation(rad(90 * q), 3, "Z")).to_4x4(); return f.torso.matrix_world.inverted() @ M_, _lp(f, a)
        d_ = f.__dict__.setdefault("_k6", {}); ky = ("run", menus.name, side)
        if ky not in d_: d_[ky] = make()
        L_, a = d_[ky]; _place(menus, f.torso.matrix_world @ L_); _lay(f, side, _pw(f, a))
    for s in ("RL" if menus is None else o):      # the pumping arm goes against its own leg
        g = -c * A.sx(s); e = rad(66 + 10 * g); sw_ = rad(-44 * g + 4); f.set_hand(s, "mitt"); f.arms[s].rotation_euler = (sw_ * 1.0, rad(-23 * A.sx(s)), 0); f.elbows[s].rotation_euler = (-e, 0, 0); f.props["hand" + s].rotation_euler = (0, 0, 0)
    A.upd(); low = {s: round(float(np.array(C4.shoe_pts(f, s))[:, 2].min()), 3) for s in "LR"}
    if hasattr(f, "antler"): antlers_wag(f, 5 * math.cos(2 * ph + .8), 2.5 * c)
    return dict(measure(f, None, [menus] if menus is not None else []), under_floor=round(max(0, -min(low.values())) if min(low.values()) < -.005 else 0, 3), leg_up=round(f._lift, 3), planted=lead if v < st else None, soles=low)


# ---------------------------------------------------------------- Grandpa
def sip(f, cup, t, side="R", tip=30):
    """stands with tea: t 0 = cup level in front of the chest .. 1 = at the lips, tipped. The cup stays on the hand (same grip all the way); other arm hangs. Cup = K.get("cup", s=.8). Hold t = 1 for the slurp and add 1-2 degrees of head by hand"""
    _ready(f, True); A.zero(f); m = A.M(f); R_ = _rt(f)
    def make():
        A.let_go(f, cup) if cup.parent else None; yaw = C5.yaw(f); k_ = cup.scale.x; w = m.w; gn, gz = A.grasp_hand(f, side, .293 * k_ / m.k); q = A.sx(side); own = _own(f); B_ = None
        def cup_at(p, tilt, pitch): return Matrix.Translation(p) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(rad(tilt), 4, "X")
        _bend(f, 0, 0, 0, -7); H3 = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(rad(-tip), 3, "X"); _place(cup, cup_at(V(0, 0, 0), -tip, 0)); lip = A.mouth(f); rim = H3 @ V(0, .30 * k_, .53 * k_); p = lip + R_ @ V(0, -.035, 0) - rim; face_ = A.Solid(A.meshes(f.head))
        for _ in range(12):      # rim to the lips, nothing in moustache or chin
            _place(cup, cup_at(p, -tip, 0)); d = face_.depth(C5.pts(cup))[0]
            if d < .008: break
            p = p + R_ @ V(0, -max(.01, d * 1.05), 0)
        LO = [cup_at(A.W(f, (m.px * x, -(m.fr + y * m.L), m.sz * z), side), 0, 0) for x, y, z in ((.55, .55, .55), (.75, .50, .48), (.40, .60, .62), (.95, .55, .50), (.85, .70, .66), (.60, .72, .70))]
        def hand_for(M_, psi, flip, cz): X = M_.to_3x3().normalized().col[2] * flip; fw = M_.to_3x3().normalized() @ V(-q * math.sin(rad(psi)), math.cos(rad(psi)), 0); c = M_ @ V(0, 0, cz); return c - fw * gz * w, fw, X
        for psi, cz, away in [(a_, b_, c_) for c_ in (0, .08, .16, .24) for b_ in (.25, .15) for a_ in range(0, 121, 20)]:
            fl = 1; HI = cup_at(p + R_ @ V(0, -away, 0), -tip, 0)
            W_, fw, X = hand_for(HI, psi, fl, cz); _bend(f, 0, 0, 0, -7); bk = X.cross(fw) * -1; a = _solve(f, side, W_, fw, bk, gn, (), None, slack=(0,), prefer=(.8, .1, -1), own=own, step=30); i = a["info"]; c1 = .9 * away + 12 * i["err"] + (25 * i["cuff"] + 9 * max(0, i["body"] - .015)) + .010 * max(0, i["bend"] - 25)
            if B_ and c1 > B_[0]: continue
            rel = _hm(a).inverted() @ HI; _bend(f, 0, 0, 0, 2)
            for M_ in LO:
                H_ = M_ @ rel.inverted(); R3 = H_.to_3x3().normalized(); b = _solve(f, side, H_.translation, -R3.col[2], -R3.col[1], gn, (), None, slack=(0,), prefer=(.6, .2, -1), step=40); i = b["info"]; c2 = 12 * i["err"] + (25 * i["cuff"] + 9 * max(0, i["body"] - .015)) + .010 * max(0, i["bend"] - 25)
                if B_ is None or c1 + c2 < B_[0]: B_ = (c1 + c2, a, b, rel, (psi, cz, away))
        return dict(hi=B_[1], lo=B_[2], rel=B_[3], psi=B_[4])
    k = _mem(f, ("sip", cup.name, side, tip), make); u = sm(t); _bend(f, 0, 0, 0, mix(2, -7, u)); _hang(f, A.other(side)); a = _mx(k["lo"], k["hi"], u); a["W"] = a["W"] + _rt(f) @ V(0, -.16 * math.sin(math.pi * u), 0); _lay(f, side, a); _place(cup, _nos(f.props["hand" + side].matrix_world) @ k["rel"]); r = measure(f, None, [cup]); d = A.Solid([o for o in A.meshes(f.head)]).depth(C5.pts(cup))[0]; r["cup_face"] = 0 if d < .012 else round(d, 3); return r


def lower_stack(f, boxes, t, at, z, gap_t=.62):
    """drops the tall stack of take-out boxes on the table and lets go: boxes = list from the bottom up (P6.takeout), at = world (x, y) of the stack, z = table top. t 0 = held up in front of him .. gap_t = the stack lands (thud) .. 1 = hands open and away. Stand about 1.3 behind `at` -> overlaps, "miss" """
    _ready(f); A.zero(f); _bend(f, 5); R_ = _rt(f); yaw = C5.yaw(f); h = .80 * boxes[0].scale.x; at = V(at[0], at[1], z + .003)
    def put(M_): [_place(b, M_ @ Matrix.Translation(V(0, 0, i * h)) @ Matrix.Rotation(rad((3, -4, 5, -2, 4)[i % 5]), 4, "Z")) for i, b in enumerate(boxes)]
    END = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")
    def make():
        put(END); sol = A.Solid([o for b in boxes for o in A.meshes(b) if "wire" not in o.name]); K_ = {}; w = A.M(f).w
        for s in "RL":
            q = A.sx(s); lo, hi = 0., .9; fw = R_ @ V(-q * .06, -1, -.12); base = END.translation - fw * .62 * w + V(0, 0, h * .52); a = _solve(f, s, base + R_ @ V(q * .75, 0, 0), fw, R_ @ V(q, 0, 0), "slab", (), z, slack=(0, .3), prefer=(1, .4, -.3))
            lo, hi = -.6, .3
            for _ in range(11):
                c = (lo + hi) / 2; _lay(f, s, _mv(a, R_ @ V(q * c, 0, 0))); lo, hi = (c, hi) if sol.depth(A.hand_pts(f, s))[0] > .003 else (lo, c)
            b = _mv(a, R_ @ V(q * hi, 0, 0)); Rb = b["Q"].to_matrix(); K_[s] = b = _solve(f, s, b["W"], -Rb.col[2], -Rb.col[1], "slab", [sol], z, slack=(0, .2), prefer=(1, .4, -.3), step=15); K_["o" + s] = _solve(f, s, b["W"] + R_ @ V(q * .52, .02, .28), fw, R_ @ V(q * .8, 0, .6), "slab", (), z, prefer=(1, .4, -.3), step=20)
        return K_
    k = _mem(f, ("stack", boxes[0].name, tuple(at), len(boxes)), make); u = min(1, t / gap_t); up = .55 * (1 - u ** 2.2); hit = math.exp(-(t - gap_t) / .06) if t > gap_t else 0; _bend(f, 1 + 4 * u - 3 * seg(t, gap_t + .1, 1), 0, 0, 1 + 3 * u - 2 * seg(t, gap_t + .1, 1), 0, 0); d = R_ @ V(0, .10 * (1 - u), up); put(Matrix.Translation(d) @ END); op = seg(t, gap_t + .08, 1)
    for s in "RL": _lay(f, s, _mx(_mv(k[s], d), k["o" + s], op), True)
    sol = [A.Solid([o for b in boxes for o in A.meshes(b) if "wire" not in o.name])]; r = measure(f, z); r["box"] = max(sol[0].depth(np.concatenate([A.hand_pts(f, s), A.fore_pts(f, s)]))[0] for s in "RL"); r["box_body"] = max(_own(f).depth(C5.pts(b, 800))[0] for b in boxes); miss = max((f.props["hand" + s].matrix_world.translation - _mx(_mv(k[s], d), k["o" + s], op)["W"]).length for s in "RL"); r["miss"] = miss; return {a: (0 if v < .012 else round(float(v), 3)) for a, v in r.items()}


# ---------------------------------------------------------------- Leo in the booth
def collapse(f, t, table, look=0., lean=24):
    """drops into the booth: seat him first (A.place(f, mark, table=T)). t 0 = sits upright, arms falling .. .7 = chest hits the table edge, both forearms flat .. 1 = settled, head hangs. look 0..1 lifts the head again (weak smile at the screen, dead stare to the camera)"""
    _ready(f); A.zero(f); z = A.table_z(table); m = A.M(f); R_ = _rt(f)
    def make():
        K_ = {}; R_ = _rt(f); _bend(f, lean); own = _own(f)
        for s in "RL":
            q = A.sx(s); L_ = []
            for x, y in ((.80, .78), (.95, .78), (1.08, .70), (.95, .90), (.75, .92)):
                for tr_ in (.45, .15): fw = R_ @ V(-q * tr_, -1, 0); w0 = A.W(f, (m.px * x, 0, 0), s); w0 = V(w0.x, w0.y, z + .45) + R_ @ V(0, -1, 0) * (.10 + y * m.L); a = _solve(f, s, w0, fw, V(0, 0, 1), "slab", (), z, slack=(0, .3), prefer=(1, .3, .2), own=own, step=36); g_ = _low(f, s) - z - .004; a = _mv(a, (0, 0, -max(0, g_))); _lay(f, s, a); i = a["info"]; L_.append((12 * i["err"] + 8 * (cuff(f, s) + i["body"]) + 3 * max(0, z - _low(f, s)) + .01 * max(0, i["bend"] - 25) + 1.5 * max(0, float(A.hand_pts(f, s)[:, 2].min()) - z - .02), len(L_), a))
            K_["d" + s] = min(L_)[2]
        _bend(f, 0)
        for s in "RL": K_["u" + s] = _solve(f, s, A.W(f, (m.px + .10, -(m.fr + .45 * m.L), 0), s) * 1 + V(0, 0, max(0, z + .75 - A.W(f, (0, 0, 0), s).z)), R_ @ V(0, -1, .1), V(0, 0, 1), "slab", (), z, prefer=(1, .2, -.2))
        return K_
    k = _mem(f, ("collapse", z, lean), make); u = min(1, t / .7) ** 2; b = math.exp(-(t - .7) / .08) * math.cos((t - .7) * 30) if t > .7 else 0; hd_ = seg(t, .55, .95); _bend(f, lean * u + 2 * b - 5 * look, 0, 3 * u, mix(mix(-4, 20, hd_), -13, sm(look)) + 3 * b, mix(8 * hd_, 5, look), 6 * hd_ * (1 - look))
    for s in "RL": e = min(1, max(0, (t - (.0 if s == "R" else .06)) / .64)) ** 2; _lay(f, s, _mv(_mx(k["u" + s], k["d" + s], e), R_ @ V(0, -.18 * math.sin(math.pi * e), .16 * math.sin(math.pi * e) + .03 * max(0, b))), True)
    return measure(f, z)
