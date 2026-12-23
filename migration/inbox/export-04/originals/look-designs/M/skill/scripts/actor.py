"""actor.py - turns a posed figure into a performance.  Works on any Figure with the rig interface (root, torso, head, arms, elbows,
props[handL/R], hands, L1, L2, faces, head), so designs can be swapped.  No depsgraph calls: every frame is solved in closed form.
  a = Actor(fig, seed); a.base(...); a.key("yaw", t, deg, dur, ease); a.hand("R", t, pose, dur); a.blink(t); a.speak(visemes); a.bake(f0, f1, fps, seqdir)
Hand pose = dict(kind, wrist, fwd, up, follow, on=<object the pose is glued to, e.g. the teapot>, hang=<rest beside the body>)"""
import math, os, random, shutil
import bpy
from mathutils import Matrix, Vector, Quaternion, Euler
import handmorph as HM, texb as TB
rad = math.radians
def smooth(u): u = max(0., min(1., u)); return u * u * u * (u * (6 * u - 15) + 10)
def settle(u):       # fast start, tiny overshoot, soft landing: plastic arm with some weight
    if u <= 0: return 0.
    if u >= 1: return 1.
    return smooth(min(1, u / .62)) + .045 * math.sin(math.pi * max(0, (u - .50) / .50)) ** 2
EASE = {"smooth": smooth, "settle": settle, "linear": lambda u: max(0., min(1., u))}
class Track:
    """value that moves to a new target at time t over dur seconds; retargeting mid-move stays continuous."""
    def __init__(s, v0): s.k = [(-1e9, v0, 1e-6, "smooth")]
    def to(s, t, v, dur=.4, ease="smooth"): s.k.append((t, v, max(1e-6, dur), ease)); s.k.sort(key=lambda q: q[0])
    def at(s, t):
        v = s.k[0][1]
        for t0, x, d, e in s.k[1:]:
            if t < t0: break
            v = v + (x - v) * EASE[e]((t - t0) / d)
        return v
class Drift:         # smooth seeded wander, zero mean, about +-1
    def __init__(s, seed): r = random.Random(seed); s.c = [(r.uniform(.75, 1.25) * f, r.uniform(0, 6.283), a) for f, a in ((.13, .55), (.29, .30), (.47, .15))]
    def at(s, t): return sum(a * math.sin(6.283 * f * t + p) for f, p, a in s.c)
def wm(o):           # world matrix straight from the transforms (parents included), always current
    M = o.matrix_basis
    if o.parent: M = wm(o.parent) @ o.matrix_parent_inverse @ M
    return M
def frame(u, v): u = u.normalized(); v = v - u * v.dot(u); v = v.normalized() if v.length > 1e-5 else u.orthogonal().normalized(); return Matrix((u, v, u.cross(v))).transposed()
def turn(a, b, w):   # shortest-way rotation blend that may overshoot (w > 1)
    d = a.inverted() @ (b if b.dot(a) >= 0 else -b); ax, an = d.to_axis_angle(); return a @ Quaternion(ax, an * w)
def solve(fig, side, p):
    """closed-form version of Figure.place(): (arm quaternion, elbow angle, hand quaternion, miss distance)."""
    W = Vector(p["wrist"]); f = Vector(p["fwd"]).normalized(); up = Vector(p.get("up", (0, 0, 1)))
    if p.get("on"): M = wm(p["on"]); R3 = M.to_3x3().normalized(); W = M @ W; f = R3 @ f; up = R3 @ up
    T_ = wm(fig.torso); inv = T_.inverted(); a = fig.arms[side]; S = T_ @ a.location; L1, L2 = fig.L1, fig.L2; po = (W - f * L2) - S + Vector(p.get("pole", (0, 0, -.9))); T = inv @ W - a.location; po = inv.to_3x3() @ po
    d = max(.25, min(L1 + L2 - .004, T.length)); c = max(-1, min(1, (d * d - L1 * L1 - L2 * L2) / (2 * L1 * L2))); th = math.acos(c); w = Vector((0, -L2 * math.sin(th), -L1 - L2 * math.cos(th)))
    Rm = frame(T, po) @ frame(w, Vector((0, 0, -1)) if th > .01 else Vector((0, 1, 0))).transposed(); fa3 = T_.to_3x3() @ Rm @ Matrix.Rotation(-th, 3, "X"); fa = (fa3 @ Vector((0, 0, -1))).normalized()
    g = f.lerp(fa, p.get("follow", .3)).normalized(); u = (up - g * up.dot(g)).normalized(); Z = -g; Y = -u; X = Y.cross(Z); hq = (fa3.normalized().inverted() @ Matrix((X, Y, Z)).transposed()).to_quaternion()
    wrist = T_ @ (a.location + Rm @ w); return Rm.to_quaternion(), -th, hq, (wrist - W).length
REST = {"smile": (0., .75, 1.), "grin": (.34, .90, 1.), "open": (.72, .40, 1.), "flat": (0., .1, 0.), "frown": (0., .2, -.9), "worried": (0., .1, -.8), "sad": (0., .1, -1.), "angry": (.04, .3, -.9), "shock": (.6, -.9, 0.), "blink": (0., .75, 1.), "half": (0., .5, .6)}
class _V(tuple):
    def __sub__(s, o): return _V(a - b for a, b in zip(s, o))
    def __add__(s, o): return _V(a + b for a, b in zip(s, o))
    def __mul__(s, k): return _V(a * k for a in s)
def _tl(R, t): R.k = [(a, _V(b), c, d) for a, b, c, d in R.k]; return R.at(t)
class Actor:
    LID = (.55, 1., 1., 1., .30)                 # blink over 5 frames at 24 fps, measured on the originals
    def __init__(s, fig, seed=0, life=1.0):
        s.f = fig; s.life = life; s.T = {k: Track(0.) for k in ("yaw", "pitch", "roll", "lean", "twist", "tilt", "bob", "browup", "gx", "gy", "x", "y", "z", "rot")}; s.hands = {"L": [], "R": []}; s.blinks = []; s.expr = [(-1e9, "smile")]; s.vis = None; s.D = {k: Drift(seed * 31 + i) for i, k in enumerate(("yaw", "pitch", "roll", "lean", "twist", "tilt", "hl", "hr"))}; s.ph = random.Random(seed).uniform(0, 6.28); s.miss = 0.; s.tash = None
        n = fig.name; s.tash = bpy.data.objects.get("GP_tash") if n == "GRANDPA" else None; s.br = [bpy.data.objects.get(f"GP_brow{i}") for i in (-1, 1)] if n == "GRANDPA" else []; s.rest = {o.name: (o.location.copy(), o.scale.copy()) for o in [s.tash, *s.br] if o}; s.root0 = fig.root.location.copy(); s.rot0 = fig.root.rotation_euler.z
    def key(s, ch, t, v, dur=.45, ease="smooth"): s.T[ch].to(t, v, dur, ease); return s
    def hand(s, side, t, pose, dur=.45, ease="settle"):
        h = s.hands[side]
        if pose["kind"] not in s.f.hands[side]: HM.ensure(s.f, side, pose["kind"], "mitt")
        if h and h[-1][1]["kind"] != pose["kind"]: HM.ensure(s.f, side, h[-1][1]["kind"], pose["kind"])
        h.append((t, pose, max(1e-6, dur), ease)); return s
    def face(s, t, expr): s.expr.append((t, expr)); return s
    def blink(s, *ts): s.blinks += ts; return s
    def auto_blink(s, dur, seed, fps=24, clear=()):
        """natural blinks every 2.2-4.8 s, never on top of a hand-placed one."""
        r = random.Random(seed); t = r.uniform(.6, 2.6)
        while t < dur - .2: s.blinks += [t] if all(abs(t - b) > 1. for b in list(s.blinks) + list(clear)) else []; t += r.uniform(2.2, 4.8)
        return s
    def speak(s, vis): s.vis = vis if s.vis is None else [a if a[2] > b[2] else b for a, b in zip(s.vis, vis)]; return s
    def pose(s, t, fi, fps):
        f = s.f; T = {k: v.at(t) for k, v in s.T.items()}; D = {k: d.at(t) for k, d in s.D.items()}; L = s.life; br = math.sin(6.283 * t / 3.4 + s.ph); v = s.vis[fi] if s.vis else (0, 0, 0, 0); sp, lo = v[2], v[3]
        f.root.location = s.root0 + Vector((T["x"], T["y"], T["z"] + T["bob"])); f.root.rotation_euler = (0, 0, s.rot0 + rad(T["rot"]))
        f.torso.location.z = .007 * br * L; f.torso.rotation_euler = (rad(T["lean"] + (.35 * br + .45 * D["lean"]) * L), rad(T["tilt"] + .55 * D["tilt"] * L), rad(T["twist"] + .8 * D["twist"] * L))
        nod = -2.6 * lo * sp      # the head lifts a little on every loud syllable
        f.head.rotation_euler = (rad(T["pitch"] + nod + (.6 * D["pitch"] - .3 * br) * L), rad(T["roll"] - .4 * D["tilt"] * L + .7 * D["roll"] * L), rad(T["yaw"] + 1.1 * D["yaw"] * L + .8 * sp * math.sin(5.1 * t + s.ph)))
        for side in "LR":
            K = s.hands[side]
            if not K: continue
            q = solve(f, side, K[0][1]); shape = K[0][1]["kind"]; miss = q[3]
            for i, (t0, p, d, e) in enumerate(K[1:]):
                if t < t0: break
                u = (t - t0) / d; w = EASE[e](u); b = solve(f, side, p); prev = K[i][1]["kind"]; q = (turn(q[0], b[0], w), q[1] + (b[1] - q[1]) * w, turn(q[2], b[2], w)); miss = b[3] if u >= 1 else 0
                if prev != p["kind"]: m = round(smooth(u * 1.15) * HM.N); shape = p["kind"] if m >= HM.N else f"{prev}>{p['kind']}:{m}"
                else: shape = p["kind"]
            s.miss = max(s.miss, miss); a, el, h = f.arms[side], f.elbows[side], f.props["hand" + side]; sw = D["hl" if side == "L" else "hr"] * L
            lastp = [p for t0, p, d, e in K if t >= t0][-1] if t >= K[0][0] else K[0][1]; loose = lastp.get("loose", 0.)      # only free hands wander; planted ones stay put
            a.rotation_euler = q[0].to_euler("XYZ", a.rotation_euler); a.rotation_euler.x += rad(1.6 * sw * loose - 2.6 * lo * sp * loose); el.rotation_euler = (q[1] + rad(-2.2 * lo * sp * loose), 0, 0); h.rotation_euler = q[2].to_euler("XYZ", h.rotation_euler)
            f.set_hand(side, shape if shape in f.hands[side] else shape + ">mitt:0")
        ex = [e for t0, e in s.expr if t >= t0][-1]; lid = 0.; mo = None
        if s.vis and all(e in REST for _, e in s.expr):       # a speaker's resting mouth is drawn by the same painter, so nothing pops
            R = Track(REST[s.expr[0][1]]); [R.to(t0, REST[e], .16) for t0, e in s.expr[1:]]; ro = _tl(R, t); mo = tuple(a_ * sp + b_ * (1 - sp) for a_, b_ in zip((v[0], v[1], ro[2]), ro))
        elif sp > .04: mo = (v[0], v[1], 1.)
        for b in s.blinks:
            k = (t - b) * 24
            if -.01 <= k < 4.98: lid = max(lid, s.LID[int(k + .01)])
        up = T["browup"] + 2.4 * lo * sp - 1.2 * lid
        if s.tash:       # moustache rides on the lip: spreads with a grin, narrows and drops on "oo"
            P, S = s.rest[s.tash.name]; wd = v[1] * sp; s.tash.location = P + Vector((0, 0, .012 * max(0, wd) * sp + .010 * v[0] * sp)); s.tash.scale = (S.x * (1 + .07 * max(0, wd) - .10 * max(0, -wd)), S.y, S.z * (1 - .06 * wd))
        for o in s.br:
            if o: o.location = s.rest[o.name][0] + Vector((0, 0, up * .0092))
        return ex, lid, (T["gx"], T["gy"]), mo, up
    def facekey(s, st):
        ex, lid, g, mo, up = st; r = lambda x, n: round(x * n) / n; return (ex, r(lid, 20), (r(g[0], 4), r(g[1], 4)), (r(mo[0], 24), r(mo[1], 10), r(mo[2], 4)) if mo else None, r(up, 2) if TB.FACE[s.f.name]["brow"] else 0)
    def bake(s, f0, n, fps, seq):
        """key every frame (f0..f0+n-1) and write this actor's face image sequence into seq/.  Face textures are cached by content."""
        f = s.f; d = os.path.join(seq, f.name); os.makedirs(d, exist_ok=True); cache = {}; ht = {}
        for i in range(n):
            st = s.pose(i / fps, i, fps); fr = f0 + i; k = s.facekey(st)
            if k not in cache: p = os.path.join(d, f"u{len(cache):04d}.png"); TB.face(f.name, k[0], False, lid=k[1], gaze=k[2], mo=k[3], browup=k[4]).save(p, compress_level=1); cache[k] = p
            shutil.copyfile(cache[k], os.path.join(d, f"face_{i + 1:04d}.png"))
            for o in (f.root, f.torso): o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_euler", frame=fr)
            for o in [f.head] + [x[q] for x in (f.arms, f.elbows) for q in "LR"] + [f.props["handL"], f.props["handR"]]: o.keyframe_insert("rotation_euler", frame=fr)
            for o in [s.tash, *s.br]:
                if o: o.keyframe_insert("location", frame=fr); o.keyframe_insert("scale", frame=fr)
            for q in "LR":
                for kd, o in f.hands[q].items():
                    if ht.get(o.name) != o.hide_render: ht[o.name] = o.hide_render; o.keyframe_insert("hide_render", frame=fr)
        s._facemat(os.path.join(d, "face_0001.png"), f0, n); return len(cache)
    def _facemat(s, first, f0, n):
        """one decal that plays the face sequence; the fixed stickers are hidden."""
        f = s.f; src = next(iter(f.faces.values()))[0]; name = f"{f.name}_faceseq"; o = bpy.data.objects.get(name)
        if not o:
            o = src.copy(); o.data = src.data.copy(); o.name = name; bpy.context.scene.collection.objects.link(o); m = src.data.materials[0].copy(); m.name = "b_faceseq_" + f.name; o.data.materials.clear(); o.data.materials.append(m); o.hide_render = o.hide_viewport = False
        for v in f.faces.values():
            for x in v: x.hide_render = x.hide_viewport = True
        nd = next(q for q in o.data.materials[0].node_tree.nodes if q.type == "TEX_IMAGE"); im = bpy.data.images.load(first, check_existing=False); im.source = "SEQUENCE"; nd.image = im; u = nd.image_user; u.frame_duration = n; u.frame_start = f0; u.frame_offset = 0; u.use_auto_refresh = True; u.use_cyclic = False
