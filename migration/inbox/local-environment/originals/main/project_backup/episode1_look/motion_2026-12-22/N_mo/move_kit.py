"""move_kit.py - motion for ANY shot and any figure of the cast.  Times are seconds from the start of the shot, angles are degrees.
A figure keeps the pose it has when a function is first called on it; everything below is added on top and written out by bake().

  begin()                                              forget the previous shot
  idle(f, life=1)          blink(f, *times)            breathing + small drift + natural blinks are automatic; life 0..1.5, 0 = statue
  expr(f, name, t, dur=.3)                             smile grin smirk flat lips open laugh frown worried sad angry shock squint deadpan focus tired proud manic shout hint smirk_down
                                                       (faces from cast_faces are not drawn here: see join_faces in S5/studio_build.py)
  talk(f, wav, t0, text=..) | talk(f, text=.., t0=..) | talk(f, words=[(w, a, b)], t0=..)      returns the end time of the line
  look(f, target, t, dur=.4, amount=.86, head=None, eyes=None)      head = own tilt in degrees (+ down), eyes = (right, up) of the pupils -3..3;  target = figure, object, mark, point, "camera", "front", (yaw, pitch); eyes lead the head, moving targets are followed
  gesture(f, name, t0, t1, side="R", target=None)      raise wave point explain shrug think cheer clap hips heart beat  (see GEST)
  react(f, name, t, amount=1)                          nod shake laugh gasp sigh flinch
  hand(f, side, t, dur, W=, fwd=, up=, kind=)          free world target for one wrist;  relax(f, t) lets the arms hang
  reach(f, prop, t, side="R")  carry(f, t)  put_down(f, prop, t, where)  hand_over(a, b, prop, t)      all return the time they are finished
  grip_both(f, prop)                                   both hands stay exactly where they are now on a prop that moves (key the prop with sway())
  sway(prop, amount)                                   tiny life-like drift for a held prop that leads the hands
  walk(f, to, t0, t1=None, via=[], face=None)          rigid-leg walk: the standing foot never slides;  turn_to(f, rot, t)
  sit(f, t, seat_z=1.3, back=.75)   stand(f, t)
  study(f, fn, props) -> P                             runs any static pose (act_kit.pose, hold ..) and remembers it;  pose_to(f, P, t)  moves there;  take(f, prop, t, P)  grips a prop as in P;  regrip(f, P, cup)  level(P, prop, at)
  write_on(f, pen, path, t0, t1, v0, v1, side)         the tip follows path(v) = world point of the writing at v (props_kit.ink_pos), so letters appear under the pencil.  Returns an ease name:
                                                       animate(ink .., ease=that name) keeps ink and tip together;  on_surface(path, root, gap=.004) keeps the tip on a curved page
  animate(set, key, t, v, dur)                         any other number of the shot (ink, receipt length, a light): set(v) and key(frame) belong to the prop
  scribble(f, t0, t1, side)   tap(f, t, side, n)       writing in lines and tapping with whatever the hand holds
  stick(f, prop, M, t_hit, side)                       wind up and slap a sheet onto a wall exactly at t_hit;   sip(f, t, t_lips, t_down, P, side)   slow drink, lips reached exactly at t_lips
  touch(f, obj, local, normal, t, off, side)           palm on a thing, follows it when it moves;   recoil(f, t, side)   back_to_rest(f, t, side)
  swing(obj, t, deg, dur, axis, ease="slam")  glide(obj, t, by)  squash(obj, t, (x, y, z))  shape(obj, key, t, v)      doors, plates, bags, paper ribbons: any object of the set
  attach(prop, f, t, "body"|"L"|"R")                   rides along from t;   drop(prop, t, to=(x, y), rest=, rest_z=, bounce=, g=)   falls out of any hand, bounces, lies
  slide(f, prop, by, t)   shake(obj, t0, t1)   pop_up(f, t, depth)      push a plate over the table / a ringing phone / appear from behind a counter
  wind_up(f, t)   lunge(f, t)   freeze(f, t0, t1)      small move the other way before a quick one / quick lean in / nearly still, for the laugh
  bake(n, fps, seqdir)                                 keys + shape key values + one PNG sequence per face; removes the figures' drivers;  check(n, fps) measures smoothness

Marks are dicts with pos/rot (set_kit), points are (x, y[, z]).  Grips: a child empty of the prop with "grip" in its name (-Z = fingers, -Y = back of the hand,
the same axes as the figures' hand handles) is used when present, otherwise the grip is worked out from the prop's size."""
import sys, math, os, random, hashlib
import bpy, numpy as np
from mathutils import Matrix, Vector, Quaternion, Euler
from mathutils.bvhtree import BVHTree
import facepaint as FP
from speech import Speech
rad = math.radians
def smooth(u): u = max(0., min(1., u)); return u * u * u * (u * (6 * u - 15) + 10)
def settle(u):       # smooth start, 3 % overshoot, soft landing; first and second derivative are continuous
    u = max(0., min(1., u)); return smooth(min(1., u / .74)) + .03 * math.sin(math.pi * max(0., (u - .40) / .60)) ** 3
def slam(u): u = max(0., min(1., u)); return (u / .62) ** 2.4 if u < .62 else 1 - .05 * math.sin(math.pi * (u - .62) / .38) * (1.62 - u)      # speeds up, hits, small rebound
def fall(u): u = max(0., min(1., u)); return (u / .55) ** 2 if u < .55 else 1 - .09 * math.sin(math.pi * (u - .55) / .45) * (1.55 - u)
EASE = {"slam": slam, "fall": fall, "hit": lambda u: max(0., min(1., u)) ** 2.2, "snap": lambda u: smooth(max(0., min(1., u)) ** .72), "smooth": smooth, "settle": settle, "linear": lambda u: max(0., min(1., u))}
class Track:
    """moves to a new target at time t over dur seconds; overlapping moves add up, so it never jerks."""
    def __init__(s, v0): s.v0 = v0; s.k = []
    def to(s, t, v, dur=.4, ease="smooth"): s.k.append((t, v, max(1e-6, dur), ease)); s.k.sort(key=lambda q: q[0]); return s
    def at(s, t):
        r = p = s.v0
        for t0, x, d, e in s.k: r = r + (x - p) * EASE[e]((t - t0) / d); p = x
        return r
class Drift:         # smooth seeded wander, zero mean, about +-1
    def __init__(s, seed): r = random.Random(seed); s.c = [(r.uniform(.75, 1.25) * f, r.uniform(0, 6.283), a) for f, a in ((.13, .55), (.29, .30), (.47, .15))]
    def at(s, t): return sum(a * math.sin(6.283 * f * t + p) for f, p, a in s.c)
def wm(o):           # world matrix straight from the transforms (parents included), always current
    M = o.matrix_basis
    return wm(o.parent) @ o.matrix_parent_inverse @ M if o.parent else M.copy()
def rot(M): return M.to_3x3().normalized()
def frame(u, v): u = u.normalized(); v = v - u * v.dot(u); v = v.normalized() if v.length > 1e-5 else u.orthogonal().normalized(); return Matrix((u, v, u.cross(v))).transposed()
def turn(a, b, w):   # shortest-way rotation blend that may overshoot (w > 1)
    ax, an = (a.inverted() @ (b if b.dot(a) >= 0 else -b)).to_axis_angle(); return a @ Quaternion(ax, an * w)
def handq(fwd, up): f = Vector(fwd).normalized(); u = Vector(up); u = (u - f * u.dot(f)).normalized(); Z = -f; Y = -u; return Matrix((Y.cross(Z), Y, Z)).transposed().to_quaternion()
FOLD = 118      # an elbow never closes further than this: a tighter bend breaks the square sleeve
def fold_limit(f, deg=FOLD): return math.sqrt(f.L1 ** 2 + f.L2 ** 2 + 2 * f.L1 * f.L2 * math.cos(rad(deg)))
def solve(fig, side, W, pole, lim=None):
    """wrist at world W, elbow towards `pole` (torso space) -> arm rotation, elbow angle, miss distance, elbow point (world)"""
    T_ = wm(fig.torso); a = fig.arms[side]; T = T_.inverted() @ W - a.location; L1, L2 = fig.L1, fig.L2; lim = fold_limit(fig) if lim is None else lim; d = T.length; d = min(L1 + L2 - .002, d if d > lim + .12 else lim + .12 * math.exp((d - lim - .12) / .12)); T = T.normalized(); c = max(-1, min(1, (d * d - L1 * L1 - L2 * L2) / (2 * L1 * L2))); th = math.acos(c); w = Vector((0, -L2 * math.sin(th), -L1 - L2 * math.cos(th)))
    Rm = frame(T, pole) @ frame(w, Vector((0, 0, -1)) if th > .01 else Vector((0, 1, 0))).transposed(); return Rm, -th, (T_ @ (a.location + Rm @ w) - W).length, T_ @ (a.location + Rm @ Vector((0, 0, -L1)))
# ---------------------------------------------------------------- in-between hands (works on any two closed hand meshes)
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mo", "cache"); NM = 8
def _nets(d, org, res):
    ins = d < 0; n = d.shape; c = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; sl = lambda o, A: A[o[0]:n[0] - 1 + o[0], o[1]:n[1] - 1 + o[1], o[2]:n[2] - 1 + o[2]]
    cnt = sum(sl(o, ins).astype(np.int8) for o in c); act = (cnt > 0) & (cnt < 8); A = np.argwhere(act); acc = np.zeros((len(A), 3)); num = np.zeros(len(A))
    for a in c:
        for ax in range(3):
            if a[ax]: continue
            b = list(a); b[ax] = 1; da = d[tuple((A + a).T)]; db = d[tuple((A + b).T)]; m = (da < 0) != (db < 0); p = np.tile(np.array(a, float), (m.sum(), 1)); p[:, ax] = da[m] / (da[m] - db[m]); acc[m] += p; num[m] += 1
    V = A + acc / num[:, None]; idx = np.full(act.shape, -1); idx[tuple(A.T)] = np.arange(len(A)); F = []; I = np.eye(3, dtype=int)
    for ax in range(3):
        hi = tuple(slice(1, None) if k == ax else slice(None) for k in range(3)); lo = tuple(slice(None, -1) if k == ax else slice(None) for k in range(3)); du, dv = I[(ax + 1) % 3], I[(ax + 2) % 3]
        for sg in (1, -1):
            E = np.argwhere(ins[lo] & ~ins[hi] if sg > 0 else ~ins[lo] & ins[hi]); E = E[(E > 0).all(1)]; q = np.stack([idx[tuple((E - o).T)] for o in (du + dv, dv, 0 * du, du)], 1); F.append(q if sg > 0 else q[:, ::-1])
    F = np.concatenate(F); return V * res + np.array(org), F[(F >= 0).all(1)]
def _bake(o):
    dg = bpy.context.evaluated_depsgraph_get(); hv = o.hide_viewport; o.hide_viewport = False; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); B = np.array(o.matrix_basis); V = np.array([v.co[:] for v in me.vertices]) @ B[:3, :3].T + B[:3, 3]; F = [tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear(); o.hide_viewport = hv; return V, F
def morph_hands(fig, side, a, b):
    """adds in-between shapes "a>b:1..NM-1": blended distance fields of the figure's OWN two hands, so any new hand design works."""
    if f"{a}>{b}:1" in fig.hands[side]: return
    (Va, Fa), (Vb, Fb) = _bake(fig.hands[side][a]), _bake(fig.hands[side][b]); os.makedirs(CACHE, exist_ok=True); h = hashlib.md5(np.round(Va, 4).tobytes() + np.round(Vb, 4).tobytes() + b"v2").hexdigest()[:12]; p = os.path.join(CACHE, f"hand_{h}.npz")
    if not os.path.exists(p):
        lo = np.minimum(Va.min(0), Vb.min(0)) - .07; hi = np.maximum(Va.max(0), Vb.max(0)) + .07; r = .019; ax = [np.arange(l, u, r) for l, u in zip(lo, hi)]; G = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3); S = []
        for V, F in ((Va, Fa), (Vb, Fb)):
            t = BVHTree.FromPolygons(V.tolist(), F); d = np.empty(len(G))
            for i, g in enumerate(G.tolist()): c, n, _, q = t.find_nearest(g); d[i] = q if (Vector(g) - c).dot(n) > 0 else -q
            S.append(d.reshape([len(x) for x in ax]))
        out = {}
        for i in range(1, NM): u = i / NM; out[f"V{i}"], out[f"F{i}"] = _nets(S[0] * (1 - u) + S[1] * u, lo, r)
        np.savez_compressed(p, **out)
    z = np.load(p); src = fig.hands[side][b]
    for i in range(1, NM):
        me = bpy.data.meshes.new(f"{fig.name}_{a}2{b}{i}{side}"); me.from_pydata(z[f"V{i}"].tolist(), [], z[f"F{i}"].tolist()); me.update(); me.materials.append(src.material_slots[0].material); me.shade_smooth()
        o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.parent = src.parent; q = o.modifiers.new("s", "SMOOTH"); q.factor = .5; q.iterations = 3; o.hide_render = o.hide_viewport = True; fig.hands[side][f"{a}>{b}:{i}"] = o
# ---------------------------------------------------------------- targets
def is_fig(x): return hasattr(x, "elbows") and hasattr(x, "torso")
def point_of(x, face=None):
    """world point of a target: figure (between the eyes), object, mark, point"""
    if is_fig(x): return wm(x.head) @ Vector((0, 0, x.CH + x.hh * .55))
    if isinstance(x, bpy.types.Object): return wm(x).translation.copy()
    if isinstance(x, dict): x = x["pos"]; return Vector((x[0], x[1], (x[2] if len(x) > 2 else 0) + 2.8))
    if isinstance(x, str) and x == "camera": return bpy.context.scene.camera.matrix_world.translation.copy()
    return Vector(x if len(x) > 2 else (*x, 2.8))
def meshes(o): return ([o] if o.type == "MESH" else []) + [m for c in o.children for m in meshes(c)]
def bounds(p):
    M = wm(p).inverted(); q = [M @ wm(m) @ Vector(c) for m in meshes(p) for c in m.bound_box]; return Vector([min(v[i] for v in q) for i in range(3)]), Vector([max(v[i] for v in q) for i in range(3)])
# ---------------------------------------------------------------- tables
#             open wide smile skew | lid brow-lift happy-eyes
EX = {"smile": (0., .90, 1.25, 0., 0., 0., 0.), "grin": (.36, .95, 1.1, 0., 0., .8, 0.), "smirk": (0., .45, .75, 1., 0., 0., 0.), "flat": (0., .15, 0., 0., 0., 0., 0.), "lips": (0., .15, .3, 0., 0., 0., 0.), "open": (.70, .45, 1., 0., 0., 2., 0.), "laugh": (.80, .75, 1.35, 0., 1., 2.2, 1.),
      "frown": (0., .20, -1., 0., 0., -.5, 0.), "worried": (0., .15, -.9, 0., 0., 1., 0.), "sad": (.0, .15, -1.2, 0., .15, .5, 0.), "angry": (.08, .45, -.9, 0., .10, -1., 0.), "shock": (.62, -.75, 0., 0., 0., 4., 0.), "squint": (0., .9, 1.3, 0., .55, 0., 0.),
      "hint": (0., .32, .45, .55, .34, -.6, 0.), "smirk_down": (0., .45, .75, 1., .34, -.6, 0.), "deadpan": (0., .10, -.12, 0., .48, -.6, 0.), "focus": (0., .22, .10, 0., .12, -1.4, 0.), "tired": (0., .15, -.35, 0., .50, .4, 0.), "proud": (0., .95, 1.35, 0., .10, 1.4, 0.), "manic": (.42, .95, -.35, 0., 0., 4.5, 0.), "shout": (.85, .55, -.35, 0., 0., -.8, 0.)}
BROW = {"laugh": "grin", "hint": "smirk", "smirk_down": "smirk", "lips": "smile", "squint": "smile", "deadpan": "flat", "focus": "flat", "tired": "flat", "proud": "smile", "manic": "shock", "shout": "angry"}        # brows drawn like this expression
OPEN, FLAT = ("cup", "mitt"), ("slab", "flat", "mitt")
#  at = wrist from the shoulder in arm lengths (out, forward, up); up = back of the hand (out, forward, up); pole = where the elbow goes; osc = (out, fwd, up, Hz)
HANG = dict(at=(.05, .06, -.965), up=(1, 0, 0), pole=(.15, -1., 0), kind=OPEN, swing=1.)
LAP = dict(at=(-.05, .62, -.50), up=(0, .1, 1), pole=(.3, -1, -.3), kind=FLAT)
GEST = {"raise": dict(R=dict(at=(.48, .43, .09), up=(-.75, 0, .66), pole=(.35, .1, -1), kind=OPEN)),
        "wave": dict(R=dict(at=(.50, .30, .40), up=(-1, 0, .1), pole=(.8, .1, -.8), kind=OPEN, osc=(.13, 0, 0, 1.9))),
        "point": dict(R=dict(aim=1, up=(0, 0, 1), pole=(.3, 0, -1), kind=FLAT)),
        "explain": dict(R=dict(at=(.16, .66, -.28), up=(1, 0, .15), pole=(.7, 0, -1), kind=OPEN, osc=(.03, 0, .05, 1.1)), L=dict(at=(.16, .66, -.28), up=(1, 0, .15), pole=(.7, 0, -1), kind=OPEN, osc=(.03, 0, .05, 1.1))),
        "shrug": dict(R=dict(at=(.50, .50, -.10), up=(.9, 0, -.5), pole=(.3, .1, -1), kind=OPEN), L=dict(at=(.50, .50, -.10), up=(.9, 0, -.5), pole=(.3, .1, -1), kind=OPEN), body=dict(roll=6, z=.045, browup=2)),
        "think": dict(R=dict(mid=.42, at=(0, .62, .06), up=(.1, 1, 0), pole=(.8, .2, -1), kind=OPEN), body=dict(roll=-4, pitch=-3, browup=1)),
        "cheer": dict(R=dict(at=(.30, .12, .90), up=(-1, 0, 0), pole=(1, .2, 0), kind=OPEN, osc=(0, 0, .05, 2.2)), L=dict(at=(.30, .12, .90), up=(-1, 0, 0), pole=(1, .2, 0), kind=OPEN, osc=(0, 0, .05, 2.2)), body=dict(pitch=-6, browup=2)),
        "clap": dict(R=dict(mid=.52, at=(0, .62, -.26), up=(1, .3, .2), pole=(1, 0, -.8), kind=OPEN, osc=(.10, 0, 0, 2.2)), L=dict(mid=.52, at=(0, .62, -.26), up=(1, .3, .2), pole=(1, 0, -.8), kind=OPEN, osc=(.10, 0, 0, 2.2))),
        "hips": dict(R=dict(at=(.12, .10, -.66), up=(.4, 1, .2), pole=(1, -.3, 0), kind=OPEN), L=dict(at=(.12, .10, -.66), up=(.4, 1, .2), pole=(1, -.3, 0), kind=OPEN)),
        "heart": dict(R=dict(mid=.45, at=(0, .56, -.30), up=(.1, 1, .1), pole=(1, 0, -.7), kind=OPEN), body=dict(pitch=3)),
        "beat": dict(R=dict(at=(.12, .62, -.22), up=(.6, 0, .8), pole=(.5, 0, -1), kind=OPEN, osc=(0, .03, .07, 1.7)))}
SX = {"L": -1, "R": 1}
CHEAT = 60       # film staging: a head never turns further than this from the camera while the eyes go on to the target (None = off)
class Actor:
    LID = (.68, 1., 1., 1., .42)                 # blink over 5 frames at 24 fps, measured on the originals
    CH = ("yaw", "pitch", "roll", "lean", "twist", "tilt", "z", "browup", "legL", "legR", "dx", "dy")
    def __init__(s, f, seed, life=1., base=None):
        bpy.context.view_layer.update(); s.f = f; s.life = life; s.calm = Track(1.); s.cid = getattr(f, "cid", f.name); s.T = {k: Track(0.) for k in s.CH}; s.adds = []; s.blinks = []; s.auto = True; s.talks = []; s.seed = seed; s.D = {k: Drift(seed * 31 + i) for i, k in enumerate(("yaw", "pitch", "roll", "lean", "twist", "tilt", "hx", "hz"))}; s.ph = random.Random(seed).uniform(0, 6.28)
        s.h0 = f.head.rotation_euler.copy(); s.t0 = f.torso.rotation_euler.copy(); s.tl = f.torso.location.copy(); s.r0 = f.root.location.copy(); s.rr = f.root.rotation_euler.copy(); s.leg0 = {q: f.legs[q].rotation_euler.x for q in "LR"}; s.k = f.root.scale.x; s.A = f.L1 + f.L2
        shown = next((e for (e, t), v in f.faces.items() if any(not o.hide_render for o in v)), "smile"); s.base = base or ("smirk" if shown == "smirk" else "smile"); s.ex = [(-1e9, shown if shown in EX else "smile", 1e-6)]; s.looks = []; s.walks = []; s.hold = {}; s.seat = None; s.miss = {"L": 0., "R": 0.}; s.lim = {q: min(fold_limit(f), (wm(f.torso).inverted() @ wm(f.props["hand" + q]).translation - f.arms[q].location).length - .125) for q in "LR"}; s.hands = {}; s.used = {"L": set(), "R": set()}
        for q in "LR":
            H = wm(f.props["hand" + q]); s.hands[q] = [(-1e9, dict(W=H.translation.copy(), Q=rot(H).to_quaternion(), pole=f.arms[q].matrix_basis.to_3x3() @ Vector((0, 0, -1)), kind=next((k for k, o in f.hands[q].items() if not o.hide_render), None)), 1e-6, "smooth")]
        s.tash = bpy.data.objects.get(f"{f.name}_tash")
        if s.tash: s._tashkeys()
    # ---- moustache + brows that are one mesh
    def _tashkeys(s):
        """shape keys on the one-piece moustache + brows mesh: ends curl up in a smile, the whole lip lifts for an open mouth, "oo" narrows it"""
        o = s.tash
        if o.data.users > 1: o.data = o.data.copy()
        n = len(o.data.vertices); q = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); z = np.sort(q[:, 2]); g = np.diff(z); m = (z[1:] > .5) & (z[1:] < .75); cut = float(z[1:][m][g[m].argmax()] - g[m].max() / 2) if m.any() else .6; T = q[:, 2] < cut; hw = np.abs(q[T, 0]).max(); x = q[:, 0] / hw; o.shape_key_add(name="Basis")
        def key(nm, d): k = o.shape_key_add(name=nm); k.slider_min, k.slider_max = -2, 2; k.data.foreach_set("co", (q + d).astype(np.float32).ravel())
        Z = np.zeros(n); t = T.astype(float); key("curl", np.stack([t * x * .012, Z, t * (.090 * np.abs(x) ** 1.8 + .010)], 1)); key("lift", np.stack([Z, Z, t * .030], 1)); key("spread", np.stack([t * x * .030, Z, -t * .004], 1)); key("brow", np.stack([Z, Z, (1 - t) * .0092], 1)); key("tilt", np.stack([Z, Z, (1 - t) * (.045 - .22 * np.abs(q[:, 0]))], 1)); K = o.data.shape_keys.key_blocks["brow"]; K.slider_min, K.slider_max = -10, 10
    # ---- hands
    def pick(s, side, kinds): return kinds if isinstance(kinds, str) else next(k for k in kinds if k in s.f.hands[side])
    def rest(s, side): return LAP if s.seat else s.hands[side][0][1] if abs(s.leg0[side]) > .3 else HANG
    def last(s, side, t): return [k for k in s.hands[side] if k[0] <= t + 1e-6][-1][1]
    def to(s, side, t, pose, dur=.45, ease="settle", arc=None):
        p = dict(pose); p["kind"] = s.pick(side, p.get("kind") or s.last(side, t)["kind"]); p["arc"] = arc; s.hands[side].append((t, p, max(1e-3, dur), ease)); s.hands[side].sort(key=lambda k: k[0]); return t + dur
    def where(s, side, p, t):
        """pose dict -> (wrist, hand rotation, elbow direction in torso space) in the world, for the body as it stands now"""
        f = s.f; sx = SX[side]; T = wm(f.torso); S = f.arms[side].location; m = lambda v: Vector((sx * v[0], -v[1], v[2]))
        if "W" in p:
            if p.get("on"): M = wm(p["on"]); return M @ p["W"], rot(M).to_quaternion() @ p["Q"], p["pole"]
            return p["W"], p["Q"], p["pole"]
        if "fn" in p: return (*p["fn"](t), p["pole"])
        if "TW" in p:      # fixed in the space of the torso (or of the head), with an optional small motion on top
            M = wm(f.head) if p.get("head") else T; q = rot(M).to_quaternion(); o, a = p["off"](t) if p.get("off") else (Vector(), 0.); return M @ p["TW"] + rot(T) @ o * s.k, (q @ Quaternion((1, 0, 0), rad(a)) if a else q) @ p["Q"], p["pole"]
        if p.get("aim"): d = (T.inverted() @ point_of(p["target"]) - S).normalized(); at = S + d * s.A * .95
        else:
            at = Vector(p["at"])
            if "mid" in p: at.x = (p["mid"] - abs(S.x)) / s.A      # sideways place measured from the middle of the body
            if p.get("osc"): o = p["osc"]; e = smooth((t - p["on_t"]) / .4) * smooth((p["off_t"] - t) / .3); at += Vector(o[:3]) * e * math.sin(6.283 * o[3] * (t - p["on_t"]))
            at = m(at) * s.A
            if p.get("swing"): at = Matrix.Rotation(-rad(s.sw[side]) * p["swing"], 3, "X") @ at
            at = S + at
        pole = m(p["pole"]); W = T @ at
        if "q" in p: return W, rot(T).to_quaternion() @ p["q"], pole
        R, el, _, E = solve(f, side, W, pole, s.lim[side]); wr = T @ (S + R @ Vector((0, -f.L2 * math.sin(-el), -f.L1 - f.L2 * math.cos(el)))); return W, handq(wr - E, rot(T) @ m(p["up"])), pole
    def sethand(s, side, t):
        f = s.f; K = s.hands[side]; W, Q, pole = s.where(side, K[0][1], t); shape = k0 = K[0][1]["kind"]; loose = K[0][1].get("loose", 0.); Tr = rot(wm(f.torso))
        for t0, n, d, e in K[1:]:
            if t < t0: break
            u = min(1., (t - t0) / d); w = EASE[e](u); W1, Q1, p1 = s.where(side, n, t); L = (W1 - W).length; a = n["arc"]; a = Tr @ Vector((SX[side] * .03, -.13, .08)) * L if a is None else Vector(a)
            W = W.lerp(W1, w) + (a * math.sin(math.pi * smooth(u)) ** 1.5 if 0 < u < 1 else Vector()); Q = turn(Q, Q1, w); pole = pole.normalized().lerp(p1.normalized(), min(1., w)); loose += (n.get("loose", 0.) - loose) * min(1., w); m = round(smooth(u * 1.1) * NM); k1 = n["kind"]; shape = k1 if k0 == k1 or m >= NM else k0 if m <= 0 else f"{k0}>{k1}:{m}"; k0 = k1
        lo = s.lo * s.sp; W = W + Vector((.012 * s.D["hx"].at(t), 0, .014 * s.D["hz"].at(t) + .030 * lo)) * loose; R, el, miss, _ = solve(f, side, W, pole, s.lim[side]); s.miss[side] = max(s.miss[side], miss); a, eb, h = f.arms[side], f.elbows[side], f.props["hand" + side]
        a.rotation_euler = R.to_euler("XYZ", a.rotation_euler); eb.rotation_euler = (el, 0, 0); h.rotation_euler = (rot(wm(eb)).inverted() @ Q.to_matrix()).to_euler("XYZ", h.rotation_euler); s.used[side].add(shape)
        for k, o in f.hands[side].items(): o.hide_render = o.hide_viewport = k != shape
    # ---- body
    def body(s, t):
        f = s.f; L = s.life * s.calm.at(t); T = {k: v.at(t) for k, v in s.T.items()}; D = {k: d.at(t) for k, d in s.D.items()}; br = math.sin(6.283 * t / 3.4 + s.ph); s.lidadd = s.mouth = 0.
        for ch, a, b, fn in s.adds:
            if a <= t <= b: T[ch] = T.get(ch, 0.) + fn((t - a) / (b - a))
        v = max((x.at(t) for x in s.talks), key=lambda q: q[2], default=(0, 0, 0, 0)); s.v = v; s.sp, s.lo = v[2], v[3]; sp, lo = v[2], v[3]; pos, rz, legs, bob, roll = s.r0, s.rr.z, {"L": 0., "R": 0.}, 0., 0.; s.sw = {"L": 0., "R": 0.}
        for t0, t1, fn in s.walks:
            if t >= t0: pos, rz, legs, bob, roll = fn(min(t, t1))
        s.sw = {"L": 1.15 * legs["R"], "R": 1.15 * legs["L"]}; mv = min(1., (abs(legs["L"]) + abs(legs["R"])) / 20)
        c, q = math.cos(rz), math.sin(rz); f.root.location = Vector(pos) + Vector((c * T["dx"] - q * T["dy"], q * T["dx"] + c * T["dy"], T["z"] + bob)); f.root.rotation_euler = (s.rr.x, s.rr.y + rad(roll), rz)
        for k in "LR": f.legs[k].rotation_euler.x = s.leg0[k] - rad(legs[k] + T["leg" + k])
        f.torso.location = s.tl + Vector((0, 0, .006 * br * L)); yaw, pit, eye = s.h0.z, s.h0.x, [0., 0.]; look = bool(s.looks); f.torso.rotation_euler = (s.t0.x + rad(T["lean"] + (.30 * br + .40 * D["lean"]) * L), s.t0.y + rad(T["tilt"] + .45 * D["tilt"] * L - .5 * roll), s.t0.z + rad(T["twist"] + .7 * D["twist"] * L + .25 * (legs["L"] - legs["R"]) * .5))
        TI = rot(wm(f.torso)).inverted(); H = wm(f.torso) @ (f.head.location + Vector((0, 0, f.CH + f.hh * .55))); ey, ep = math.degrees(yaw), math.degrees(pit); hy, hp = ey, ep
        cam = bpy.context.scene.camera; g = TI @ (cam.matrix_basis.translation - H) if cam else None; cy = math.degrees(math.atan2(g.x, -g.y)) if g else 0.; cw = smooth((135 - abs(cy)) / 60) if CHEAT else 0.; room_ = lambda y: y + (max(cy - (CHEAT or 0), min(cy + (CHEAT or 0), y)) - y) * cw
        eo = np.zeros(2); ew = 0.
        for t0, tg, d, am, hd, es in s.looks:
            if t < t0 - .1: break
            if tg == "front": y, p = 0., 0.
            elif isinstance(tg, tuple) and len(tg) == 2: y, p = tg
            else: g = TI @ (point_of(tg) - H); y = math.degrees(math.atan2(g.x, -g.y)); p = -math.degrees(math.atan2(g.z, math.hypot(g.x, g.y)))
            y = math.copysign(90 * (180 - abs(y)) / 90, y) if abs(y) > 90 else y      # a target behind the back: no flip from one shoulder to the other
            y = max(-88, min(88, y)); p = max(-24, min(28, p)); w = smooth((t - t0) / d); hy += (room_(y * am) - hy) * w; hp += ((p * .8 if hd is None else hd) - hp) * w; w = smooth((t - t0 + .1) / .2); eo += (np.array(es or (0., 0.), float) - eo) * w; ew += ((1. if es else 0.) - ew) * w; ey += (y - ey) * w; ep += (p - ep) * w
        s.gaze = (max(-2.4, min(2.4, .085 * (ey - hy))), max(-2.2, min(2.2, -.085 * (ep - hp)))) if look else (0., 0.); s.gaze = (s.gaze[0] * (1 - ew) + eo[0], s.gaze[1] * (1 - ew) + eo[1])
        f.head.rotation_euler = (rad(hp + T["pitch"] - 1.8 * lo * sp + (.5 * D["pitch"] - .3 * br) * L), s.h0.y + rad(T["roll"] + .6 * D["roll"] * L), rad(hy + T["yaw"] + .9 * D["yaw"] * L + .7 * sp * math.sin(5.1 * t + s.ph))); s.now = T
    def face(s, t):
        """-> everything the face painter needs at this moment (also moves the 3D moustache and brows)"""
        r = list(EX[s.ex[0][1]]); mix = {s.ex[0][1]: 1.}
        for t0, e, d in s.ex[1:]:
            if t < t0: break
            w = smooth((t - t0) / d); r = [a + (b - a) * w for a, b in zip(r, EX[e])]; mix = {k: x * (1 - w) for k, x in mix.items()}; mix[e] = mix.get(e, 0.) + w
        v, sp, lo = s.v, s.sp, s.lo; m = s.now.get("mouth", 0.); mo = (max(0., v[0] * sp + (r[0] + m) * (1 - sp)), v[1] * sp + r[1] * (1 - sp), (max(.2, r[2]) if r[2] > 0 else .4 * r[2]) * sp + r[2] * (1 - sp), r[3] * (1 - .8 * sp)); lid = max(0., min(1., r[4]))
        for b in s.blinks:
            k = (t - b) * 24
            if -.01 <= k < 4.98: lid = max(lid, s.LID[int(k + .01)])
        up = s.now["browup"] + r[5] + 1.8 * lo * sp - 1.0 * lid * (1 - r[6]); dr = lambda e: BROW.get(e, e); q = {}
        for e, w in mix.items():
            if w > .02: q[dr(e)] = q.get(dr(e), 0.) + w
        if s.tash:
            K = s.tash.data.shape_keys.key_blocks; wd = mo[1]; K["curl"].value = max(-.5, min(1.4, mo[2])) * (.35 + .65 * max(0, wd)) * (1 - max(0, -wd)); K["lift"].value = .7 * min(1, mo[0]) + .25; K["spread"].value = .5 * max(0, wd) - 1.2 * max(0, -wd); K["brow"].value = up; K["tilt"].value = sum(w * {"angry": -1., "worried": .8, "sad": 1.}.get(e, 0.) for e, w in q.items())
        return lid, s.gaze, mo, up, tuple(sorted(q.items())), r[6]
# ---------------------------------------------------------------- stage state
CAST, PROPS, SWAY, MOVE, VALS = {}, {}, {}, {}, {}
def begin(): CAST.clear(); PROPS.clear(); SWAY.clear(); MOVE.clear(); VALS.clear()
def _things(t):
    """set objects with their own motion (doors, plates, paper) at time t"""
    for m in MOVE.values():
        o = m["obj"]
        if m["loc"].k: o.location = m["loc"].at(t)
        if m["rot"].k: o.rotation_euler = [rad(v) for v in m["rot"].at(t)]
        if m["shk"]:
            e = o.rotation_euler if m["rot"].k else m["r0"].copy()
            for a, b, d, hz, ax in m["shk"]: e[ax] += rad(d) * math.sin(6.283 * hz * (t - a)) * smooth((t - a) / .08) * smooth((b - t) / .12) * (a < t < b)
            o.rotation_euler = e
        if m["scl"].k: o.scale = m["scl"].at(t)
        for k, tr in m["key"].items(): o.data.shape_keys.key_blocks[k].value = tr.at(t)
def actor(f):
    if id(f) not in CAST: CAST[id(f)] = Actor(f, 1 + int(hashlib.md5(f.name.encode()).hexdigest()[:4], 16) % 997)
    return CAST[id(f)]
def idle(f, life=1., blinks=True, seed=None): a = actor(f); a.life = life; a.auto = blinks; a.seed = seed or a.seed; return a
def blink(f, *t): actor(f).blinks += t
def expr(f, name, t=-1e6, dur=.30): a = actor(f); a.ex.append((t, name, dur)); a.ex.sort(key=lambda e: e[0])
def move(f, ch, t, v, dur=.45, ease="smooth"):
    """raw channel: yaw pitch roll (head) lean twist tilt (torso) z dx dy (whole body) browup legL legR"""
    actor(f).T[ch].to(t, v, dur, ease)
def look(f, target, t=-1e6, dur=.40, amount=.86, head=None, eyes=None):
    """head = own tilt of the head in degrees (+ down): the eyes go to the target while the head stays lower or higher.  eyes = (right, up) of the pupils in the picture, -3..3, when they must read clearly (down at a page)"""
    a = actor(f); a.looks.append((t, target, dur, amount, head, eyes)); a.looks.sort(key=lambda q: q[0])
def talk(f, wav=None, t0=0., text=None, words=None, rate=1., offset=0., dur=None, pause=None):
    p = EX[[e for e in actor(f).ex if e[0] <= t0 + .2][-1][1]]; s = Speech(t0, wav, text, words, rate, pause or (p[0] if p[0] < .5 else .3, p[1]), offset, dur); actor(f).talks.append(s); return s.end
# ---------------------------------------------------------------- hands and props
def hand(f, side, t, dur=.45, W=None, fwd=(0, -1, 0), up=(0, 0, 1), kind=OPEN, pole=None, loose=0., arc=None, ease="settle"):
    a = actor(f); a.to(side, t, dict(W=Vector(W), Q=handq(fwd, up), pole=Vector(pole) if pole else Vector((SX[side] * .3, .2, -1)), kind=kind, loose=loose), dur, ease, arc); return t + dur
def relax(f, t, sides="LR", dur=.5): a = actor(f); [a.to(q, t, HANG, dur, "smooth") for q in sides if not _busy(a, q, t)]; return t + dur
def _busy(a, side, t):
    e = [x for x in a.hold.get(side, []) if x[0] <= t]; return bool(e and e[-1][1])
def gesture(f, name, t0, t1, side="R", target=None, dur=None):
    """moves into the gesture from t0, holds it alive, and is back in the previous pose at t1"""
    a = actor(f); G = GEST[name]; two = "L" in G
    if dur is None:      # bigger moves take longer, so nothing snaps
        a.body(t0); q = "L" if side == "L" and not two else "R"; g = dict(G["R"], on_t=t0, off_t=t1, target=target); dur = max(.38, min(.80, .30 + .24 * (a.where(q, g, t0)[0] - a.where(q, a.last(q, t0), t0)[0]).length / a.k))
    d = min(dur, (t1 - t0) * .45)
    for q in ("LR" if two else side):
        if _busy(a, q, t0): continue
        b = a.last(q, t0); p = dict(G[q] if two else G["R"], loose=1., on_t=t0 + d * .7, off_t=t1 - d); p.get("aim") and p.update(target=target); a.to(q, t0, p, d); a.to(q, t1 - d, b, d, "smooth")
    for ch, v in G.get("body", {}).items(): a.adds.append((ch, t0, t1, lambda u, v=v, e=min(.45, d / (t1 - t0)): v * smooth(u / e) * smooth((1 - u) / e)))
    return t1
def react(f, name, t, amount=1., dur=None):
    a = actor(f); k = amount; bell = lambda u: math.sin(math.pi * smooth(u)) ** 2; hold = lambda u, i=.18, o=.30: smooth(u / i) * smooth((1 - u) / o); add = lambda ch, d, fn: a.adds.append((ch, t, t + d, fn)); cur = [e for e in a.ex if e[0] <= t][-1][1]
    if name == "nod": d = dur or 1.05; add("pitch", d, lambda u: 9 * k * math.sin(6.283 * u) ** 2 * (1 - .35 * u))
    elif name == "shake": d = dur or 1.15; add("yaw", d, lambda u: 12 * k * math.sin(6.283 * 2 * u) * math.sin(math.pi * u) ** 1.5)
    elif name == "laugh": d = dur or 1.6; expr(f, "laugh", t, .22); expr(f, cur, t + d - .3, .35); add("pitch", d, lambda u: -7 * k * hold(u)); add("z", d, lambda u: .022 * k * math.sin(6.283 * 4.2 * d * u) * hold(u)); add("lean", d, lambda u: -2.5 * k * hold(u)); add("mouth", d, lambda u: -.16 * (1 + math.sin(6.283 * 4.2 * d * u)) * hold(u))
    elif name == "gasp": d = dur or 1.2; expr(f, "shock", t, .14); expr(f, cur, t + d - .3, .4); add("lean", d, lambda u: -4 * k * hold(u, .14, .5)); add("pitch", d, lambda u: -5 * k * hold(u, .14, .5)); add("z", d, lambda u: .05 * k * bell(min(1, u * 3)))
    elif name == "sigh": d = dur or 1.6; add("lean", d, lambda u: (-2.5 * bell(min(1, u * 2.2)) + 4 * bell(max(0, u * 1.6 - .6))) * k); add("pitch", d, lambda u: 9 * k * bell(max(0, u * 1.5 - .5))); add("z", d, lambda u: (.02 * bell(min(1, u * 2.2)) - .02 * bell(max(0, u * 1.6 - .6))) * k)
    elif name == "flinch": d = dur or .7; add("z", d, lambda u: .10 * k * bell(min(1, u * 1.8))); add("lean", d, lambda u: -5 * k * hold(u, .2, .6)); a.blinks.append(t + .04)
    else: raise KeyError(name)
    return t + d
def grip_both(f, prop):
    """both hands keep their present pose relative to the prop, whatever the prop does"""
    a = actor(f); M = wm(prop); R = rot(M).to_quaternion()
    for q in "LR": p = a.hands[q][0][1]; p.update(on=prop, W=M.inverted() @ p["W"], Q=R.inverted() @ p["Q"])
def sway(prop, amount=1., seed=50): SWAY[prop.name] = (prop, [Drift(seed + i) for i in range(3)], amount, prop.location.copy(), prop.rotation_euler.copy())
def _plan(prop): return PROPS.setdefault(prop.name, dict(obj=prop, M=wm(prop), own=[(-1e9, None, None)], rel=None, Q=Quaternion()))
def auto_grip(a, side, prop, M):
    """world pose (wrist, rotation) for taking `prop` when it stands at matrix M, coming from the actor's side"""
    f = a.f; g = [c for c in prop.children_recursive if "grip" in c.name.lower()]; S = wm(f.torso) @ f.arms[side].location
    if g: q = [M @ wm(prop).inverted() @ wm(c) for c in g]; m = min(q, key=lambda x: (x.translation - S).length); return m.translation.copy(), rot(m).to_quaternion()
    lo, hi = bounds(prop); c = M @ ((lo + hi) / 2); ax = [M.to_3x3() @ Vector([(hi[i] - lo[i]) / 2 if j == i else 0 for j in range(3)]) for i in range(3)]; d = c - S; deep = math.atan2(-d.z, d.xy.length) > rad(50); d.z = 0; d.normalize(); thin = min(ax, key=lambda v: v.length); hw = getattr(f, "aw", .65) * .93 * a.k
    half = sum(abs(v.dot(d)) for v in ax); side_ = d.cross(Vector((0, 0, 1))) * SX[side]
    if thin.length < .10: up = thin.normalized(); up = -up if up.z < -.3 or (abs(up.z) <= .3 and up.dot(side_) < 0) else up; dep = .62 * hw
    else: up = (side_ + Vector((0, 0, .25))).normalized(); dep = .80 * hw; c.z += min(.10, max(v.z for v in ax) * .3)
    if deep: d3 = (c - S).normalized().lerp(Vector((0, 0, -1)), .25).normalized(); return c - d3 * (.95 * hw), handq(d3, d + Vector((0, 0, .2)) + side_ * .25)
    return c - d * (half + dep - min(.18, half * .5)), handq(d, up)
def _hand_of(a, side):
    """what a held thing hangs on: a hand, or the body"""
    o = a.f.torso if side == "body" else a.f.props["hand" + side]; M = wm(o); return Matrix.LocRotScale(M.translation, rot(M).to_quaternion(), None)
def _at(prop, t):
    """planned world matrix of a prop at time t (plan in the order of the story)"""
    P = _plan(prop); w = [e for e in P["own"] if e[0] <= t + 1e-6][-1]
    if w[1] is None: return P["M"].copy()
    if w[1] == "path": return w[2](t)
    _ready(w[1], t); w[2] == "body" or w[1].sethand(w[2], t); return _hand_of(w[1], w[2]) @ P["rel"]
def _H(W, Q): return Matrix.LocRotScale(W, Q, None)
def _side(a, prop, t):
    for q in "LR":
        e = [x for x in a.hold.get(q, []) if x[0] <= t]
        if e and e[-1][1] == prop.name: return q
    raise ValueError(f"{a.f.name} does not hold {prop.name} at {t:.2f}s")
def _ready(a, t):
    """put the figure where it will be at time t, so that plans made for t fit"""
    _things(t); a.body(t)
def reach(f, prop, t, side="R", dur=.60):
    a = actor(f); P = _plan(prop); _ready(a, t + dur); W, Q = auto_grip(a, side, prop, P["M"]); F = Q @ Vector((0, 0, -1)); pole = Vector((SX[side] * .35, .3, -1)); a.to(side, t, dict(W=W - F * .28 + Vector((0, 0, .06)), Q=Q, pole=pole, kind=OPEN), dur * .72, "smooth"); a.to(side, t + dur * .42, dict(W=W, Q=Q, pole=pole, kind=OPEN), dur * .58, "smooth", (0, 0, 0))
    e = t + dur + .02; P["own"].append((e, a, side)); P["rel"] = _H(W, Q).inverted() @ P["M"]; P["Q"] = Q; a.hold.setdefault(side, []).append((e, prop.name)); return e
def carry(f, t, prop=None, side=None, at=(-.12, .60, -.30), dur=.5):
    """bring the held prop in front of the body and keep it there (upright) while the body moves"""
    a = actor(f); side = side or next(q for q in "LR" if _busy(a, q, t)); P = PROPS[[x for x in a.hold[side] if x[0] <= t][-1][1]]; _ready(a, t); q = rot(wm(f.torso)).to_quaternion().inverted() @ P["Q"]; a.to(side, t, dict(at=at, q=q, up=(0, 0, 1), pole=(.35, -.1, -1), kind=OPEN), dur, "smooth"); return t + dur
def put_down(f, prop, t, where, rotz=None, dur=.6):
    """where = world position of the prop's origin; the hand lets go there and draws back"""
    a = actor(f); P = PROPS[prop.name]; side = _side(a, prop, t); _ready(a, t + dur); w = Vector(where); d = w - wm(f.torso) @ f.arms[side].location; q0 = P["Q"] @ P["rel"].to_quaternion(); z = q0.to_euler().z if rotz is None else rad(rotz); F = P["Q"] @ Vector((0, 0, -1)); da = math.atan2(d.y, d.x) - math.atan2(F.y, F.x) if rotz is None else z - q0.to_euler().z
    q = Quaternion((0, 0, 1), da) @ q0; M = Matrix.LocRotScale(w, q, P["M"].to_scale()); H = M @ P["rel"].inverted(); W, Q = H.translation.copy(), rot(H).to_quaternion(); pole = Vector((SX[side] * .35, .3, -1)); a.to(side, t, dict(W=W, Q=Q, pole=pole, kind=OPEN), dur, "smooth", (0, 0, .12)); e = t + dur + .04
    P["own"].append((e, None, None)); P["M"] = M; a.hold[side].append((e, None)); a.to(side, e, dict(W=W - Q @ Vector((0, 0, -.30)) + Vector((0, 0, .05)), Q=Q, pole=pole, kind=OPEN), .3, "smooth", (0, 0, 0)); a.to(side, e + .18, a.rest(side), .5, "smooth"); return e
def hand_over(fa, fb, prop, t, side=None, dur=.60, meet=None):
    """a holds the prop, b takes it at time ~t + dur; both hands rest on it for a moment"""
    a, b = actor(fa), actor(fb); P = PROPS[prop.name]; sa = _side(a, prop, t); _ready(a, t + dur); _ready(b, t + dur); Sa = wm(fa.torso) @ fa.arms[sa].location
    if side is None: side = min("LR", key=lambda q: ((wm(fb.torso) @ fb.arms[q].location) - Sa).length + (9 if _busy(b, q, t) else 0))
    Sb = wm(fb.torso) @ fb.arms[side].location; m = Vector(meet) if meet else (Sa + Sb) / 2 + Vector((0, 0, -.38)); d = m - Sa; d.z = 0; F = P["Q"] @ Vector((0, 0, -1)); q = Quaternion((0, 0, 1), math.atan2(d.y, d.x) - math.atan2(F.y, F.x)) @ P["Q"]; lo, hi = bounds(prop); cl = (lo + hi) / 2; M = _H(Vector(), q) @ P["rel"]; M.translation += m - M @ cl
    H = M @ P["rel"].inverted(); pole = lambda s: Vector((SX[s] * .35, .3, -1)); a.to(sa, t, dict(W=H.translation.copy(), Q=q, pole=pole(sa), kind=OPEN), dur, "smooth"); W, Q = auto_grip(b, side, prop, M); f_ = Q @ Vector((0, 0, -1)); b.to(side, t + dur * .25, dict(W=W - f_ * .28, Q=Q, pole=pole(side), kind=OPEN), dur * .7, "smooth"); b.to(side, t + dur * .75, dict(W=W, Q=Q, pole=pole(side), kind=OPEN), dur * .45, "smooth", (0, 0, 0))
    e = t + dur * 1.2 + .08; P["own"].append((e, b, side)); P.update(M=M, rel=_H(W, Q).inverted() @ M, Q=Q); a.hold[sa].append((e, None)); b.hold.setdefault(side, []).append((e, prop.name)); fw = q @ Vector((0, 0, -1)); a.to(sa, e + .04, dict(W=H.translation - fw * .30, Q=q, pole=pole(sa), kind=OPEN), .3, "smooth", (0, 0, 0)); a.to(sa, e + .20, a.rest(sa), .55, "smooth"); return e
# ---------------------------------------------------------------- any static pose as a stage of a movement
def study(f, fn, props=(), t=0.):
    """runs fn() (any function that poses the figure at once: act_kit.pose, act_kit.hold, set_hand ..), remembers wrists, hand shapes and how the props sit in the hands,
    and puts everything back.  Returns dict(L=pose, R=pose, rel={prop: (side, matrix)}, head=(yaw, pitch))"""
    a = actor(f); _ready(a, t); O = [f.root, f.hips, f.torso, f.head, *f.arms.values(), *f.elbows.values(), *f.legs.values(), f.props["handL"], f.props["handR"], *props]; keep = [(o, o.matrix_basis.copy(), o.parent, o.matrix_parent_inverse.copy(), o.rotation_mode) for o in O]; vis = [(o, o.hide_render) for q in "LR" for o in f.hands[q].values()]; fc = [(o, o.hide_render) for v in f.faces.values() for o in v]
    bpy.context.view_layer.update(); fn(); bpy.context.view_layer.update(); T = wm(f.torso); out = dict(rel={}, head=(math.degrees(f.head.rotation_euler.z), math.degrees(f.head.rotation_euler.x)))
    for q in "LR": H = _hand_of(a, q); out[q] = dict(TW=T.inverted() @ H.translation, Q=rot(T).to_quaternion().inverted() @ H.to_quaternion(), pole=f.arms[q].matrix_basis.to_3x3() @ Vector((0, 0, -1)), kind=next(k for k, o in f.hands[q].items() if not o.hide_render))
    for p in props: M = wm(p); q = min("LR", key=lambda q: (wm(f.props["hand" + q]).translation - M.translation).length); q = next((s for s in "LR" if p.parent == f.props["hand" + s]), q); out["rel"][p.name] = (q, _hand_of(a, q).inverted() @ M)
    for o, m, pa, pi, rm in keep: o.parent = pa; o.matrix_parent_inverse = pi; o.rotation_mode = rm; o.matrix_basis = m
    for o, h in vis + fc: o.hide_render = o.hide_viewport = h
    bpy.context.view_layer.update(); return out
def pose_to(f, P, t, dur=.5, sides="LR", ease="smooth", arc=None):
    """arms and hands go to a studied pose (t <= 0: the shot starts in it)"""
    a = actor(f)
    for q in sides:
        if t + dur <= 0 or t < 0: a.hands[q][0] = (-1e9, dict(P[q], arc=None), 1e-6, "smooth")
        else: a.to(q, t, P[q], dur, ease, arc)
    return t + dur
def _own(a, prop, t, side, rel):
    p = _plan(prop); p["rel"] = rel; p["own"].append((t, a, side)); a.hold.setdefault(side, []).append((t, prop.name)) if side in "LR" else None
def best_pole(f, side, TW, Q, old=None):
    """elbow direction that keeps the wrist straightest for a hand pose in torso space, with the elbow low"""
    T = wm(f.torso); W = T @ Vector(TW); F = rot(T) @ (Q @ Vector((0, 0, -1))); best = None
    for i in range(24):
        an = 6.283 * i / 24; pole = Vector((SX[side] * math.sin(an), .35, math.cos(an))); _, _, m, E = solve(f, side, W, pole); fa = W - E
        if fa.length < 1e-4: continue
        l = rot(T).inverted() @ E; c = math.degrees(F.angle(fa)) + 60 * max(0., (E - wm(f.arms[side]).translation).z + .25) + (40 if pole.x * SX[side] < -.2 else 0)
        if best is None or c < best[0]: best = (c, pole)
    if old is not None: _, _, m, E = solve(f, side, W, old); return old if math.degrees(F.angle(W - E)) < best[0] + 12 else best[1]
    return best[1]
def _bend(f, side, W, Q, pole): _, _, m, E = solve(f, side, W, pole); fa = W - E; return math.degrees((rot(wm(f.torso)) @ (Q @ Vector((0, 0, -1)))).angle(fa)) + 200 * m if fa.length > 1e-4 else 999.
def regrip(f, P, prop, spread=80):
    """a round prop (cup, glass, bowl) may be held from any side: turns the studied grip round the prop's own axis until the wrist is as straight as possible"""
    side, rel = P["rel"][prop.name]; T = wm(f.torso); H = Matrix.LocRotScale(P[side]["TW"], P[side]["Q"], None); C = H @ rel; best = None; b0 = _bend(f, side, T @ H.translation, H.to_quaternion(), P[side]["pole"])
    for d in range(-spread, spread + 1, 8):
        H1 = C @ Matrix.Rotation(rad(d), 4, "Z") @ C.inverted() @ H; TW, Q = H1.translation, rot(H1).to_quaternion(); pole = best_pole(f, side, TW, Q); F = Q @ Vector((0, 0, -1)); c = _bend(f, side, T @ TW, Q, pole) + .08 * abs(d) + (60 * max(0., F.y + .1))
        if best is None or c < best[0]: best = (c, dict(P[side], TW=TW.copy(), Q=Q, pole=pole), H1.inverted() @ C, d)
    print(f"  {f.name}: {prop.name} held {best[3]} degrees further round, wrist bend {b0:.0f} -> {_bend(f, side, T @ best[1]['TW'], best[1]['Q'], best[1]['pole']):.0f}"); return {**P, side: best[1], "rel": {**P["rel"], prop.name: (side, best[2])}}
def level(P, prop, at, f=None):
    """studied grip P, but with the prop upright at `at` (body space of the torso: x, y, z of the prop's origin) -> pose for pose_to / sip(low=)"""
    side, rel = P["rel"][prop.name]; r = rot(rel).to_quaternion(); z = (P[side]["Q"] @ r).to_euler().z; q = Quaternion((0, 0, 1), z) @ r.inverted(); TW = Vector(at) - q @ rel.translation; return {side: dict(P[side], TW=TW, Q=q, pole=best_pole(f, side, TW, q) if f else P[side]["pole"]), "rel": P["rel"]}
def take(f, prop, t, P=None, dur=.6, lift=.0):
    """grips a prop where it stands, the way the hand holds it in the studied pose P;  t < 0: it is in the hand from the start of the shot (call after pose_to(f, P, -1))"""
    a = actor(f); side, rel = P["rel"][prop.name]; p = _plan(prop)
    if t < 0:
        _ready(a, 0.); a.sethand(side, 0.); M = _hand_of(a, side) @ rel; p["M"] = M; prop.matrix_world = M; p["Q"] = _hand_of(a, side).to_quaternion(); p["rel0"] = rel; _own(a, prop, -1e6, side, rel); return 0.
    M = _at(prop, t + dur); H = M @ rel.inverted(); W, Q = H.translation.copy(), rot(H).to_quaternion(); F = Q @ Vector((0, 0, -1)); pole = P[side]["pole"]; a.to(side, t, dict(W=W - F * .26 + Vector((0, 0, .05)), Q=Q, pole=pole, kind=P[side]["kind"]), dur * .72, "smooth"); a.to(side, t + dur * .42, dict(W=W, Q=Q, pole=pole, kind=P[side]["kind"]), dur * .58, "smooth", (0, 0, 0)); p["Q"] = Q; _own(a, prop, t + dur + .02, side, rel); return t + dur + .02
def scribble(f, t0, t1, side="L", width=.40, line=1.7, lead=.09, size=1., speed=1., lines=4):
    """handwriting with the hand as it is posed at t0: small letter strokes, lifts between words, line after line towards the body.  (Figures face the camera: "L" is the right hand of the person)"""
    a = actor(f); b = a.last(side, t0); assert "TW" in b, "pose the writing hand first (study + pose_to)"; r = random.Random(a.seed); ph = [r.uniform(0, 6.28) for _ in range(4)]
    def off(t):
        x = (t - t0) * speed; e = smooth((t - t0) / .15) * smooth((t1 - t) / .15); n = math.floor(x / line); u = x / line - n; go = min(1., u / .86); back = smooth((u - .86) / .14); X = width * (go * (1 - back)); wd = (go * 4.2) % 1; lift = math.sin(math.pi * max(0., (wd - .80) / .20)) * .045 * (u < .86) + .06 * math.sin(math.pi * back); ink = e * (1 - min(1., lift / .03))
        return Vector((-X - .014 * size * ink * math.sin(6.283 * 3.1 * x + ph[0]), ((n % lines) + back) * lead - (width * 0) + size * ink * (.026 * math.sin(6.283 * 3.7 * x + ph[1]) + .012 * math.sin(6.283 * 2.3 * x + ph[2])), lift + .012 * ink)), size * ink * 2.2 * math.sin(6.283 * 3.7 * x + ph[3])
    p = dict(b, off=lambda t: off(min(max(t, t0), t1))); a.to(side, t0, p, .12, "smooth", (0, 0, 0)); end = off(t1)[0]; T = dict(b, TW=b["TW"] + Vector((end.x, end.y, 0))); a.to(side, t1, T, .15, "smooth", (0, 0, 0)); return t1
def animate(name, set_, key, t, v, dur=.5, ease="linear", start=None):
    """any number that belongs to a prop: animate("ink", lambda v: ink_set(book, v), lambda fr: ink_key(book, fr), t, .5, 2.)"""
    VALS.setdefault(name, (set_, key, Track(0. if start is None else start)))[2].to(t, v, dur, ease); return t + dur
def on_surface(path, root, gap=.004):
    """path(v) laid onto the real top of a page or board (root and everything under it), so a pen tip touches it"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); T = [(BVHTree.FromObject(o, dg), wm(o)) for o in [root, *root.children_recursive] if o.type == "MESH" and not o.hide_render]
    def f(v):
        p = Vector(path(v)); Z = [p.z - .06]
        for b, m in T:
            i = m.inverted(); q = b.ray_cast(i @ Vector((p.x, p.y, p.z + .5)), (i.to_3x3() @ Vector((0, 0, -1))).normalized())
            if q[0] is not None: Z.append((m @ q[0]).z)
        return Vector((p.x, p.y, max(Z) + gap))
    return f
def write_on(f, pen, path, t0, t1, v0, v1, side="L", wiggle=1., back=.50, lift=.09, start=.25):
    """the held pen writes along path(v) -> world point, v from v0 to v1; where the path jumps to the next line it lifts and glides over in `back` seconds.  Pose the hand first (study + pose_to + take).
    -> name of an ease for animate(): with it the ink appears exactly under the tip"""
    a = actor(f); M0 = _at(pen, t0); tip0 = M0.translation.copy(); H = _hand_of(a, side); W0, Q0 = H.translation.copy(), H.to_quaternion(); n = max(8, int((t1 - t0) * 120)); X = np.array([path(v0 + (v1 - v0) * i / n)[:] for i in range(n + 1)]); st = np.linalg.norm(np.diff(X, axis=0), axis=1); jump = st > max(.04, 6 * np.median(st)); nj = int(jump.sum()); back = min(back, .5 * (t1 - t0) / max(1, nj)); dt = np.where(jump, back, (t1 - t0 - nj * back) / max(1, n - nj)); C = np.r_[0, np.cumsum(dt)]
    hz = 240; N = int((t1 - t0) * hz) + 1; I = np.clip(np.searchsorted(C, np.arange(N) / hz, "right") - 1, 0, n - 1); k = np.clip((np.arange(N) / hz - C[I]) / dt[I], 0, 1); J = jump[I]; ke = np.where(J, k ** 3 * (k * (6 * k - 15) + 10), k)[:, None]; Y = X[I] * (1 - ke) + X[I + 1] * ke; up = np.where(J, np.sin(np.pi * k) ** 2, 0.); V_ = (I + np.where(J, (k > .5) * 1., k)) / n
    g = np.exp(-.5 * (np.arange(-24, 25) / 7.) ** 2); g /= g.sum(); sm = lambda y: np.convolve(np.pad(y, 24, "edge"), g, "valid"); Y = np.stack([sm(Y[:, i]) for i in range(3)], 1); up = sm(up); r = random.Random(a.seed); ph = [r.uniform(0, 6.28) for _ in range(3)]; R_ = rot(wm(f.torso))
    def fn(t):
        u = max(0., min(1., (t - t0) / (t1 - t0))) * (N - 1); i = min(N - 2, int(u)); k = u - i; p = Y[i] * (1 - k) + Y[i + 1] * k; j = up[i] * (1 - k) + up[i + 1] * k; e = wiggle * (1 - j) * smooth((t - t0) / .15) * smooth((t1 - t) / .15); x = t - t0
        w = R_ @ Vector((-.012 * math.sin(6.283 * 3.1 * x + ph[0]), .028 * math.sin(6.283 * 3.7 * x + ph[1]) + .012 * math.sin(6.283 * 2.3 * x + ph[2]), 0)) * e; W, Q = W0 + Vector(p) - tip0 + w + Vector((0, 0, lift * j)), Q0 @ Quaternion((1, 0, 0), rad(2.2 * e * math.sin(6.283 * 3.7 * x)))
        return W + Vector((0, 0, ((Q @ Q0.inverted()) @ (W0 - tip0) - (W0 - tip0)).z)), Q      # the small rolling of the hand never lifts the tip
    c = a.last(side, t0); a.to(side, t0 - start, dict(fn=fn, pole=c["pole"], kind=c["kind"]), start, "smooth", (0, 0, .05)); nm = f"write{len(EASE)}"; EASE[nm] = lambda u: float(np.interp(max(0., min(1., u)) * (N - 1), np.arange(N), V_)); return nm
def tap(f, t, side="L", n=3, every=.22, height=.085):
    """pencil (or finger) taps on the spot; returns the moments of contact, for the sound"""
    a = actor(f); b = a.last(side, t + .2); b = dict(b, fn=(lambda g: lambda x: g(x))(b["fn"])) if "fn" in b else b; hits = [t + every * (i + 1) for i in range(n)]; end = hits[-1]
    def off(x): u = (x - t) / every; k = u - math.floor(u); h = (4 * k * (1 - k) if u > 1 else math.sin(math.pi * smooth(k))) if t < x < end else 0.; return Vector((0, 0, height * h)), -8 * h
    if "fn" in b: g = b["fn"]; top = dict(b, fn=lambda x: (g(x)[0] + off(x)[0] * a.k, g(x)[1] @ Quaternion((1, 0, 0), rad(off(x)[1])))); a.to(side, t - .04, top, .08, "smooth", (0, 0, 0)); a.to(side, end + .02, b, .1, "smooth", (0, 0, 0)); return hits
    a.to(side, t - .04, dict(b, off=off), .08, "smooth", (0, 0, 0)); a.to(side, end + .02, b, .1, "smooth", (0, 0, 0)); return hits
def stick(f, prop, M, t_hit, side, wind=.50, press=.30, back=.30):
    """the held sheet is raised to M (its place on the wall, 4x4 world matrix), drawn back a little and slapped on exactly at t_hit; the hand presses, then lets go"""
    a = actor(f); p = _plan(prop); H = M @ p["rel"].inverted(); W, Q = H.translation.copy(), rot(H).to_quaternion(); n = rot(M) @ Vector((0, -1, 0)); _ready(a, t_hit); pole = Vector((SX[side] * .7, .2, -.8)); up = dict(W=W + n * back + Vector((0, 0, .04)), Q=Q, pole=pole, kind=a.last(side, t_hit - wind)["kind"]); a.to(side, t_hit - wind - .35, up, .55, "smooth"); a.to(side, t_hit - .16, dict(up, W=W), .16, "hit", (0, 0, 0))
    e = t_hit + press; p["own"].append((t_hit + .01, "path", lambda t: M)); p["M"] = M.copy(); a.hold[side].append((e, None)); a.to(side, e, dict(up, W=W + n * .22), .28, "smooth", (0, 0, 0)); a.to(side, e + .16, a.rest(side), .7, "smooth"); return e + .3
def sip(f, t, t_lips, t_down, P, side, low=None, tilt=8., dur=.7):
    """raises the held cup so that it is at the lips exactly at t_lips, tips it a little more while drinking, lowers it from t_down on"""
    a = actor(f); b = low or a.last(side, t); T0 = max(t, t_lips - 1.1); c = P[side]; up = dict(c, off=lambda x: (Vector((0, 0, .02 * smooth((x - t_lips) / .5))), -tilt * smooth((x - t_lips) / .6) * smooth((t_down - x) / .4 + 1))); a.to(side, T0, up, t_lips - T0, "smooth", (0, 0, 0)); a.adds.append(("pitch", t_lips - .5, t_down + .5, lambda u, d=t_down - t_lips + 1.: -6 * smooth(u * d / .6) * smooth((1 - u) * d / .6))); a.to(side, t_down, b, dur, "smooth", (0, 0, 0)); return t_down + dur
# ---------------------------------------------------------------- things, quick moves, falls
def _mv(o): return MOVE.setdefault(o.name, dict(obj=o, loc=Track(o.location.copy()), rot=Track(Vector([math.degrees(v) for v in o.rotation_euler])), scl=Track(o.scale.copy()), key={}, shk=[], r0=o.rotation_euler.copy()))
def _last(r): return (r.k[-1][1] if r.k else r.v0).copy()
def swing(obj, t, deg, dur=.32, axis="Z", ease="slam"):
    """turn a hinged thing about its own origin to `deg` (absolute): "slam" bangs shut, "smooth" is a calm push, "settle" swings a little too far"""
    r = _mv(obj)["rot"]; v = _last(r); v["XYZ".index(axis)] = deg; r.to(t, v, dur, ease); return t + dur * (.62 if ease == "slam" else 1)
def glide(obj, t, by, dur=.6, ease="smooth"): r = _mv(obj)["loc"]; r.to(t, _last(r) + Vector(by), dur, ease); return t + dur
def squash(obj, t, to=(1.1, 1.1, .4), dur=.35, ease="fall"): _mv(obj)["scl"].to(t, Vector(to), dur, ease); return t + dur * .55
def shape(obj, key, t, v, dur=.3, ease="smooth"): _mv(obj)["key"].setdefault(key, Track(obj.data.shape_keys.key_blocks[key].value)).to(t, v, dur, ease); return t + dur
def shake(obj, t0, t1, deg=3., hz=14., axis="Y"): _mv(obj)["shk"].append((t0, t1, deg, hz, "XYZ".index(axis)))
def slide(f, prop, by, t, side="R", dur=.7, reach_=.45, ease="smooth"):
    """pushes something over a table: the hand comes to its edge, both glide by `by`, the hand draws back.  Returns the end of the glide"""
    a = actor(f); _ready(a, t); M = wm(prop); W, Q = auto_grip(a, side, prop, M); I = M.inverted(); q = rot(M).to_quaternion().inverted() @ Q; p = dict(on=prop, W=I @ W, Q=q, pole=Vector((SX[side] * .5, .2, -.8)), kind=a.pick(side, OPEN)); start = t
    if t <= 0: a.hands[side][0] = (-1e9, dict(p, arc=None), 1e-6, "smooth")
    else: a.to(side, t - reach_, p, reach_, "smooth")
    glide(prop, start, by, dur, ease); e = max(0., start) + dur + .12; out = I @ (W - Q @ Vector((0, 0, -.30)) + Vector((0, 0, .08))); a.to(side, e, dict(p, W=out), .3, "smooth", (0, 0, 0)); a.to(side, e + .2, a.rest(side), .6, "smooth"); return start + dur
def pop_up(f, t, depth=1.8, dur=.40):
    """rises from behind a counter.  Hands that were resting at a fixed place in the room hang from the body instead"""
    a = actor(f)
    for q in "LR":
        if "W" in a.hands[q][0][1] and not a.hands[q][0][1].get("on"): a.hands[q][0] = (-1e9, dict(HANG, kind=a.pick(q, OPEN), arc=None), 1e-6, "smooth")
    a.T["z"].v0 = -depth; a.T["z"].to(t, 0., dur, "settle"); return t + dur
def wind_up(f, t, amount=1., dur=.30): a = actor(f); b = lambda u: math.sin(math.pi * smooth(u)) ** 2; a.adds += [("lean", t, t + dur, lambda u: -7 * amount * b(u)), ("z", t, t + dur, lambda u: -.05 * amount * b(u))]; return t + dur * .6
def freeze(f, t0, t1, life=.12): a = actor(f); a.calm.to(t0 - .1, life, .2); a.calm.to(t1, 1., .4); return t1
def lunge(f, t, lean=10., dur=.3, back=None): move(f, "lean", t, lean, dur, "snap"); back and move(f, "lean", back, 0., .5); return t + dur
def recoil(f, t, side="R", dur=.26, at=(.02, .46, -.22)): actor(f).to(side, t, dict(at=at, up=(.5, 0, .9), pole=(.5, -.2, -1), kind=OPEN, loose=1.), dur, "snap"); return t + dur
def back_to_rest(f, t, side="R", dur=.6): a = actor(f); a.to(side, t, a.rest(side), dur, "smooth"); return t + dur
def touch(f, obj, local, normal, t, off=None, side="R", dur=.35, fingers=(0, 0, 1), kind=FLAT, ease="snap", pole=None):
    """flat palm on a point of an object (local = point, normal = outside direction, both in the object's own space); the hand rides along until `off`"""
    a = actor(f); hw = getattr(f, "aw", .65) * .93 * a.k; n = Vector(normal).normalized(); F = Vector(fingers); F = (F - n * F.dot(n)).normalized(); W = Vector(local) + n * .22 * hw - F * .75 * hw; a.to(side, t, dict(on=obj, W=W, Q=handq(F, n), pole=Vector(pole or (SX[side] * .6, .1, -.8)), kind=kind), dur, ease); off is not None and back_to_rest(f, off, side); return t + dur
def attach(prop, f, t=0., where="body"):
    """from t on the prop rides on the body (or on hand "L"/"R") exactly as it lies then"""
    a = actor(f); M = _at(prop, t); _ready(a, t); where == "body" or a.sethand(where, t); H = _hand_of(a, where); _plan(prop)["Q"] = H.to_quaternion(); _own(a, prop, t if t > 0 else -1e6, where, H.inverted() @ M); return t
def drop(prop, t, to=None, vel=(0, 0, 0), floor=0., rest=None, rest_z=None, bounce=.28, turns=0., axis=(1, 0, 0), g=30.):
    """from t the prop falls freely (real scale: 1 unit = .32 m).  to = where it lands (x, y), vel = push in units/s, floor = height it lands on, rest = final rotation in degrees,
    rest_z = height of its origin when lying, turns = tumbles on the way.  Returns the landing time"""
    P = _plan(prop); M0 = _at(prop, t); p0 = M0.translation.copy(); q0 = rot(M0).to_quaternion(); q1 = Euler([rad(v) for v in rest]).to_quaternion() if rest is not None else Euler((0, 0, q0.to_euler().z)).to_quaternion(); sc = M0.to_scale(); lo, hi = bounds(prop)
    if rest_z is None: rest_z = floor + .004 - min((q1.to_matrix() @ Vector((x * sc.x, y * sc.y, z * sc.z))).z for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z))
    v = Vector(vel); T = (v.z + math.sqrt(v.z ** 2 + 2 * g * max(.01, p0.z - rest_z))) / g
    if to is not None: v.x, v.y = (to[0] - p0.x) / T, (to[1] - p0.y) / T
    vb = bounce * (g * T - v.z); Tb = 2 * vb / g; end = Vector((p0.x + v.x * T, p0.y + v.y * T, rest_z)); skid = Vector((v.x, v.y, 0)) * .10; A = Vector(axis)
    def path(x):
        d = max(0., x - t); u = min(1., d / T); q = turn(q0, q1, smooth(u)) @ Quaternion(A, 6.283 * turns * smooth(u))
        if d < T: p = Vector((p0.x + v.x * d, p0.y + v.y * d, p0.z + v.z * d - g * d * d / 2))
        else: e = d - T; p = end + skid * (1 - math.exp(-e * 9)); p.z += max(0., vb * e - g * e * e / 2) if e < Tb else 0.
        return Matrix.LocRotScale(p, q, sc)
    P["own"].append((t, "path", path)); P["M"] = path(t + T + 2.)
    for a in CAST.values():
        for h in a.hold.values(): e = [x for x in h if x[0] <= t]; e and e[-1][1] == prop.name and h.append((t, None))
    return t + T
# ---------------------------------------------------------------- walking, turning, sitting
def _state(a, t):
    p, r = a.r0, a.rr.z
    for t0, t1, fn in a.walks:
        if t >= t0: q = fn(min(t, t1)); p, r = q[0], q[1]
    return Vector(p), r
def _norm(x): return (x + math.pi) % (2 * math.pi) - math.pi
def turn_to(f, rot_, t, dur=None):
    """turn on the spot with two small steps; rot_ in degrees (0 = facing -Y) or a target to face"""
    a = actor(f); p, r = _state(a, t); g = None if isinstance(rot_, (int, float)) else point_of(rot_); r1 = rad(rot_) if g is None else math.atan2(g.y - p.y, g.x - p.x) + math.pi / 2; dr = _norm(r1 - r); d = dur or .25 + .35 * abs(dr) / 1.57
    def fn(x): u = (x - t) / d; w = 7 * min(1, abs(dr)) * math.sin(6.283 * u) * math.sin(math.pi * u); return p, r + dr * smooth(u), {"L": w, "R": -w}, 0., .15 * abs(w)
    a.walks.append((t, t + d, fn)); a.walks.sort(key=lambda w: w[0]); return t + d
def walk(f, to, t0, t1=None, via=(), face=None, step=None, swing=True, style="walk"):
    """to/via = marks or points.  Turns towards the path, walks it, turns to `face` (degrees, target, or the mark's rot).  Speed follows from t1 (default: easy pace).
    Free hands hang and swing; a hand that holds a prop keeps carrying it."""
    a = actor(f); xy = lambda m: Vector((m["pos"] if isinstance(m, dict) else m)[:2]); p0, r0 = _state(a, t0); P = [p0.xy] + [xy(m) for m in via] + [xy(to)]; q = []
    for u, v in zip(P, P[1:]): n = max(2, int((v - u).length / .04)); q += [u.lerp(v, i / n) for i in range(n)]
    q = np.array([v[:] for v in q + [P[-1]]]); w = 11 if via else 1
    if w > 1: k = np.pad(q, ((w, w), (0, 0)), "edge"); q0 = q.copy(); q = np.stack([np.convolve(k[:, i], np.hanning(2 * w + 1) / np.hanning(2 * w + 1).sum(), "same")[w:-w] for i in range(2)], 1); q[0], q[-1] = q0[0], q0[-1]
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; D = l[-1]; hd = np.unwrap(np.arctan2(np.gradient(q[:, 1]), np.gradient(q[:, 0])) + math.pi / 2); K = np.hanning(17); K /= K.sum(); hd = np.convolve(np.pad(hd, 8, "edge"), K, "same")[8:-8] if len(hd) > 17 else hd
    dr0 = _norm(hd[0] - r0); hd = hd - hd[0] + r0 + dr0
    if face is None and isinstance(to, dict): face = to.get("rot")
    r1 = hd[-1] if face is None else rad(face) if isinstance(face, (int, float)) else math.atan2(*(point_of(face).xy - P[-1]).yx) + math.pi / 2; dr1 = _norm(r1 - hd[-1]); Lg = (f.hips_z - .12) * a.k; deg, rate, bend = {"walk": (25, 2.1, 0.), "hurry": (30, 3.4, 9.), "stroll": (20, 1.7, 0.)}[style]; st = step or 2 * Lg * math.sin(rad(deg)); n = max(1, round(D / st)); st = D / n; ta, tb = (.14 + .42 * abs(x) / 1.57 for x in (dr0, dr1)); go = (t1 - t0 - .55 * (ta + tb)) if t1 else max(.6, n / rate + .3); t1 = t1 or t0 + go + .55 * (ta + tb); s0 = t0 + .55 * ta; ac = min(.35, go * .35)
    X = np.linspace(0, go, 400); V = np.array([smooth(x / ac) * smooth((go - x) / ac) for x in X]); C = np.r_[0, np.cumsum((V[1:] + V[:-1]) / 2)]; C /= C[-1]; cad = n / max(.1, go - ac); amp = math.asin(min(.8, st / 2 / Lg))
    if cad > rate * 1.35 or cad < rate * .4: print(f"  walk {f.name}: {cad:.1f} steps/s looks {'rushed' if cad > 2 else 'slow'}; {go:.1f} s for {D:.1f} units, easy pace {n / rate + .3:.1f} s")
    if bend: a.adds.append(("lean", t0, t1, lambda u, d=t1 - t0: bend * smooth(u * d / .35) * smooth((1 - u) * d / .30)))
    def fn(t):
        s = float(np.interp(t - s0, X, C)); d = s * D; pos = Vector((float(np.interp(d, l, q[:, 0])), float(np.interp(d, l, q[:, 1])), p0.z)); r = float(np.interp(d, l, hd)) - dr0 * (1 - smooth((t - t0) / max(ta, .01))) + dr1 * smooth((t - (t1 - tb)) / max(tb, .01)); ph = s * n + .5; k = int(ph); u = ph - k
        if s >= 1: k, u = n, .5
        sa = math.degrees(math.asin(max(-.9, min(.9, (.5 - u) * st / Lg)))); m = -2 * math.degrees(amp); A = math.degrees(amp); sw = -A * (2 * u ** 3 - 3 * u * u + 1) + A * (3 * u * u - 2 * u ** 3) + m * (u ** 3 - 2 * u * u + u) + m * (u ** 3 - u * u)
        R = "R" if k % 2 else "L"; O = "L" if R == "R" else "R"; mv = smooth((t - s0) / .3) * smooth((s0 + go - t) / .3); roll = (1 if R == "R" else -1) * 2.6 * math.sin(math.pi * u) ** 2 * mv; bob = -Lg * (1 - math.cos(amp)) * (.5 + .5 * math.cos(6.283 * u)) + .40 * a.k * math.sin(rad(abs(roll)))
        return pos, r, {R: sa, O: sw}, bob, roll
    a.walks.append((t0, t1, fn)); a.walks.sort(key=lambda w: w[0]); swing and relax(f, t0, dur=.45); return t1
def sit(f, t, seat_z=1.3, back=.75, dur=.8, hands=True):
    """hops backwards onto a seat whose top is at seat_z; back = how far behind the standing point the figure ends up"""
    f.use_knees(True) if hasattr(f, "use_knees") else None; a = actor(f); p, r = _state(a, t); z = seat_z + (.49 - f.hips_z) * a.k - p.z; a.seat = (z, back); a.T["z"].to(t + dur * .15, z, dur * .75); a.T["dy"].to(t + dur * .10, back, dur * .85)
    for q in "LR": a.T["leg" + q].to(t + dur * .20, 84, dur * .75)
    a.adds += [("z", t + dur * .1, t + dur, lambda u: .16 * math.sin(math.pi * smooth(u)) ** 2), ("lean", t, t + dur, lambda u: 9 * math.sin(math.pi * smooth(u)) ** 2)]
    if hands: [a.to(q, t + dur * .25, LAP, dur * .8, "smooth") for q in "LR" if not _busy(a, q, t)]
    return t + dur
def stand(f, t, dur=.8, forward=None, rise=None):
    """up from a seat.  For a figure that was posed seated give forward (how far it steps off) and rise (change of its root height; feet on the floor = -root z)"""
    a = actor(f); z0, b0 = a.seat or (0., 0.); p, _ = _state(a, t); a.T["z"].to(t + dur * .10, (0. if a.seat else -p.z) if rise is None else rise, dur * .8); a.T["dy"].to(t + dur * .05, 0. if a.seat else -(forward or .75), dur * .85)
    for q in "LR": a.T["leg" + q].to(t + dur * .05, 0. if a.seat else math.degrees(a.leg0[q]), dur * .75)
    a.adds += [("z", t, t + dur * .9, lambda u: .14 * math.sin(math.pi * smooth(u)) ** 2), ("lean", t, t + dur, lambda u: 10 * math.sin(math.pi * smooth(u)) ** 2)]; a.seat = None; relax(f, t + dur * .2, dur=dur * .8); return t + dur
# ---------------------------------------------------------------- bake
def _drivers(f):
    """all drivers that belong to a figure -> [(owner id, data path, index, code, {var: (object, channel)})]; drivers are removed"""
    out = []
    for o in [x for x in bpy.data.objects if x == f.root or f.root in _up(x)]:
        for idb in (o, getattr(o.data, "shape_keys", None) if o.type == "MESH" else None):
            if not idb or not idb.animation_data: continue
            for d in list(idb.animation_data.drivers):
                v = {x.name: (x.targets[0].id, {"ROT_X": 0, "ROT_Y": 1, "ROT_Z": 2}[x.targets[0].transform_type]) for x in d.driver.variables}; out.append((idb, d.data_path, d.array_index, compile(d.driver.expression, "driver", "eval"), v)); idb.driver_remove(d.data_path, d.array_index) if d.data_path == "rotation_euler" else idb.driver_remove(d.data_path)
    return out
def _knees(f):
    """a bent leg folds at the knee (shin upright once seated), a walking leg stays straight"""
    for q, k in (getattr(f, "knees", None) or {}).items(): d = -math.degrees(f.legs[q].rotation_euler.x); k.rotation_euler = (rad(d * smooth((d - 30) / 45)), 0, 0)
def _paint(cid, base, lid, gaze, mo, up, mix, happy):
    """one face picture.  Figures from cast_kit bring their own printed face (glasses, beards): their module draws it, with the strongest expression of the moment"""
    cf = sys.modules.get("cast_faces")
    if cf and cid in cf.REG: return cf.paint(cid, max(mix, key=lambda q: q[1])[0], lid, gaze, tuple(mo[:3]), up)
    return (cf._paint0 if cf else FP.paint)(cid, base, lid, gaze, mo, up, mix, happy)
def _up(o):
    while o.parent: o = o.parent; yield o
def bake(n, fps, seqdir, f0=1):
    """keys every frame of every actor and prop used in this shot.  Returns {name: number of different faces}"""
    A = list(CAST.values()); ht = {}; faces = {}; r = lambda x, k: round(x * k) / k + 0.
    for a in A:
        f = a.f
        for q in "LR":
            ks = [k[1]["kind"] for k in a.hands[q]]; [morph_hands(f, q, x, y) for x, y in zip(ks, ks[1:]) if x != y]
        if a.auto:
            g = random.Random(a.seed); t = g.uniform(.5, 2.4)
            while t < n / fps - .2: a.blinks += [t] if all(abs(t - b) > 1.1 for b in a.blinks) else []; t += g.uniform(2.2, 4.6)
        a.own = getattr(sys.modules.get(type(f).__module__), "bake", None); a.drv = [] if a.own else _drivers(f); a.dir = os.path.join(seqdir, f.name); os.makedirs(a.dir, exist_ok=True); a.cache = {}
    for P in PROPS.values(): P["now"] = wm(P["obj"]); P["who"] = None; P["r"] = None; P["cut"] = 0.; o = P["obj"]; o.rotation_mode = "XYZ"
    held = {k for k in PROPS}
    for i in range(n):
        t = i / fps; fr = f0 + i
        _things(t)
        for m in MOVE.values():
            o = m["obj"]; [o.keyframe_insert(c, frame=fr) for c, q in (("location", "loc"), ("rotation_euler", "rot"), ("scale", "scl")) if m[q].k or (q == "rot" and m["shk"])]; [o.data.shape_keys.key_blocks[k].keyframe_insert("value", frame=fr) for k in m["key"]]
        for st, ky, tr in VALS.values(): st(tr.at(t)); ky(fr)
        for o, d, k, l0, r0 in SWAY.values(): o.location = l0 + Vector((.006 * d[0].at(t), 0, .009 * d[1].at(t))) * k; o.rotation_euler = (r0.x, r0.y + rad(.45 * d[2].at(t)) * k, r0.z); o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_euler", frame=fr)
        for a in A: a.body(t); _knees(a.f)
        for a in A: [a.sethand(q, t) for q in "LR"]
        for P in PROPS.values():
            w = [e for e in P["own"] if e[0] <= t + 1e-6][-1]; who = w[1:]; o = P["obj"]
            if who != P["who"]:      # a new owner takes the prop exactly where it is now: no jump
                old = P["who"]; now = P["now"] if not old or not old[0] else old[1](t) if old[0] == "path" else _hand_of(*old) @ P["r"]; P["now"] = now; P["who"] = who; P["r"] = P["e"] = None
                if who[0] == "path": P["e"] = (t, now.translation - who[1](t).translation, rot(now).to_quaternion())
                elif who[0]: P["r"] = P["rel0"] if not old and w[0] < -1e5 and "rel0" in P else _hand_of(*who).inverted() @ now      # held from the start: exactly the planned grip
            if who[0] == "path":
                M = who[1](t); t_, e, q = P["e"]; k = 1 - smooth((t - t_) / .12); P["now"] = Matrix.LocRotScale(M.translation + e * k, turn(rot(M).to_quaternion(), q, k), M.to_scale())
            elif who[0]: P["now"] = _hand_of(*who) @ P["r"]
            M = o.parent.matrix_world.inverted() @ P["now"] if o.parent else P["now"]; o.location = M.translation; o.rotation_euler = rot(M).to_euler("XYZ", o.rotation_euler); o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_euler", frame=fr)
        for a in A:
            f = a.f; lid, g, mo, up, mix, hap = a.face(t); printed = bool(FP.TB.FACE[a.cid]["brow"]); k = (r(lid, 20), (r(g[0], 5), r(g[1], 5)), tuple(r(x, 40) for x in mo), r(up, 5) if printed else 0., tuple((e, r(w, 12)) for e, w in mix) if printed else (("smile", 1.),), round(hap))
            if k not in a.cache: a.cache[k] = _paint(a.cid, a.base, *k)
            a.cache[k].save(os.path.join(a.dir, f"face_{i + 1:04d}.png"), compress_level=4); key = lambda o, p: o.keyframe_insert(p, frame=fr); key(f.root, "location"); key(f.torso, "location")
            for o in [f.root, f.torso, f.head, *f.arms.values(), *f.elbows.values(), *f.legs.values(), *(getattr(f, "knees", None) or {}).values(), f.props["handL"], f.props["handR"]]: key(o, "rotation_euler")
            for idb, path, ix, code, v in a.drv:
                x = eval(code, {"tan": math.tan, "sin": math.sin, "cos": math.cos, "min": min, "max": max, "abs": abs, "pi": math.pi, **{m: o.rotation_euler[c] for m, (o, c) in v.items()}})
                if path == "rotation_euler": idb.rotation_euler[ix] = x; idb.keyframe_insert(path, index=ix, frame=fr)
                else: kb = idb.path_resolve(path.rsplit(".", 1)[0]); kb.value = x; kb.keyframe_insert("value", frame=fr)
            if a.tash: [a.tash.data.shape_keys.key_blocks[x].keyframe_insert("value", frame=fr) for x in ("curl", "lift", "spread", "brow", "tilt")]
            for q in "LR":
                for o in f.hands[q].values():
                    if ht.get(o.name) != o.hide_render: ht[o.name] = o.hide_render; key(o, "hide_render"); key(o, "hide_viewport")
    for fn in {a.own for a in A if a.own}: print("figure bake (keyed, fixed)", fn([a.f for a in A if a.own == fn], f0, f0 + n - 1))      # sleeves, knees, aprons: the figure file knows its own drivers
    for a in A:
        for q in "LR":      # drop in-between hands that were never shown
            for k in [k for k in a.f.hands[q] if ">" in k and k not in a.used[q]]: bpy.data.objects.remove(a.f.hands[q].pop(k), do_unlink=True)
        _seqmat(a, os.path.join(a.dir, "face_0001.png"), f0, n); faces[a.f.name] = len(a.cache)
        if max(a.miss.values()) > .03: print(f"  {a.f.name}: arm too short by L {a.miss['L']:.2f} R {a.miss['R']:.2f} at the worst moment")
    return faces
def _seqmat(s, first, f0, n):
    f = s.f; src = next(iter(f.faces.values()))[0]; o = src.copy(); o.data = src.data.copy(); o.name = o.data.name = f"{f.name}_faceseq"; bpy.context.scene.collection.objects.link(o); m = src.data.materials[0].copy(); m.name = f"faceseq_{f.name}"; o.data.materials.clear(); o.data.materials.append(m); o.hide_render = o.hide_viewport = False
    for v in f.faces.values():
        for x in v: x.hide_render = x.hide_viewport = True
    im = bpy.data.images.load(first, check_existing=False); im.name = f"faceseq_{f.name}"; im.source = "SEQUENCE"
    for nd in m.node_tree.nodes:
        if nd.type == "TEX_IMAGE": nd.image = im; u = nd.image_user; u.frame_duration = n; u.frame_start = f0; u.frame_offset = 0; u.use_auto_refresh = True; u.use_cyclic = False
def save(path):
    """write the shot: single pictures packed, face sequences beside the file with relative paths"""
    path = os.path.abspath(path); keep = [i for i in bpy.data.images if i.source == "SEQUENCE"]; sp = [i.filepath for i in keep]; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    for i, p in zip(keep, sp): i.filepath = bpy.path.relpath(p, start=os.path.dirname(path)).replace("\\", "/")
    bpy.ops.wm.save_mainfile(compress=True); d = sum(len(i.animation_data.drivers) for c in (bpy.data.objects, bpy.data.shape_keys, bpy.data.materials, bpy.data.node_groups, bpy.data.cameras) for i in c if i.animation_data); print("SAVED", path, "drivers left:", d); return d
def check(n, fps, f0=1, res=(1920, 1080)):
    """smoothness of the baked shot, read back frame by frame: px per frame of every head and hand, biggest sudden change of speed (jolt), standing foot slip, camera"""
    from bpy_extras.object_utils import world_to_camera_view as V
    sc = bpy.context.scene; cam = sc.camera; R = {}; foot = {}; cm = []; shapes = {}; prop = {}
    for i in range(n):
        sc.frame_set(f0 + i); cm.append(np.r_[np.array(cam.matrix_world).ravel(), cam.data.lens])
        for a in CAST.values():
            f = a.f; q = {"head": f.head.matrix_world @ Vector((0, -.4, .5)), "handL": f.props["handL"].matrix_world @ Vector((0, 0, -.4)), "handR": f.props["handR"].matrix_world @ Vector((0, 0, -.4))}
            for k, p in q.items(): v = V(sc, cam, p); R.setdefault((f.name, k), []).append((v.x * res[0], v.y * res[1]))
            for s in "LR": foot.setdefault(f.name, []).append(f.legs[s].matrix_world @ Vector((0, 0, .12 - f.hips_z))); shapes.setdefault((f.name, s), []).append(sum(not o.hide_render for o in f.hands[s].values()))
        for k, P in PROPS.items(): v = V(sc, cam, P["obj"].matrix_world.translation); prop.setdefault(k, []).append((v.x * res[0], v.y * res[1]))
    print(f"camera movement {np.ptp(np.array(cm), axis=0).max():.5f}; exactly one hand shape per hand and frame: {all(x == 1 for v in shapes.values() for x in v)}")
    for (nm, k), v in [*R.items(), *(((a, "prop"), b) for a, b in prop.items())]: v = np.array(v); d = np.diff(v, axis=0); sp = np.linalg.norm(d, axis=1); ac = np.linalg.norm(np.diff(d, axis=0), axis=1); jk = np.linalg.norm(np.diff(d, 2, axis=0), axis=1); print(f"{nm:9s}{k:6s} px/frame median {np.median(sp):5.2f} max {sp.max():5.1f} (f{f0 + sp.argmax() + 1}) | speed change max {ac.max():5.1f} (f{f0 + ac.argmax() + 1}) | jolt {jk.max():5.1f} (f{f0 + jk.argmax() + 2}) | speed change / top speed {ac.max() / max(1, sp.max()):.2f}")
    for nm, v in foot.items():
        v = np.array([p[:] for p in v]).reshape(n, 2, 3); mv = np.linalg.norm(np.diff(v[:, :, :2], axis=0), axis=2); A_ = next(a for a in CAST.values() if a.f.name == nm); go = np.array([any(w[0] + .3 < i / fps < w[1] - .3 for w in A_.walks) for i in range(n - 1)])
        if go.any(): print(f"{nm:9s}feet: slip of the standing foot max {mv.min(1)[go].max():.4f}, median {np.median(mv.min(1)[go]):.4f} units/frame; lowest foot {v[..., 2].min():.3f}")
