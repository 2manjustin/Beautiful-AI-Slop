"""shots3.py : my shots of Episode 2 V3 (s7c, s3, s6, s7b, s8). Times in seconds of the shot; N comes from the timing entry, so a length can change."""
import math, inspect, json, os, ep2_motion as Z
from mathutils import Vector
V = lambda *a: Vector(a); M, A, K = Z.M, Z.A, Z.K
TM = json.load(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/timing.json', encoding='utf-8'))['clips']
def entry(frames, beats, lines=()): return dict(length=frames / 24, frames=frames, beats=beats, lines=list(lines))
def patch(fn, *pairs):
    s = inspect.getsource(fn)
    for a, b in pairs: assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
    d = dict(Z.__dict__); exec(compile(s, fn.__name__ + "_v3", "exec"), d); return d[fn.__name__]

# ---- s7c: kitchen speedrun, no voice: shut grin, faster, tower ends at exactly 40 plates; three cuts with three different angles
def _more_plates():
    """six more plates on the clean tower: 34 -> 40"""
    s = Z.PROP["plate_stack"][0]; q = sorted([o for o in s.children_recursive if "_p" in o.name], key=lambda o: o.matrix_world.translation.z); step = (q[-1].matrix_world.translation.z - q[0].matrix_world.translation.z) / (len(q) - 1)
    for i in range(40 - len(q)):
        src = q[-1 - (i * 5) % 9]; n = src.copy(); n.name = f"{s.name}_p{len(q) + i}x"; Z.bpy.context.scene.collection.objects.link(n); m = src.matrix_world.copy(); m.translation.z = q[-1].matrix_world.translation.z + step * (i + 1); n.parent = s; n.matrix_parent_inverse = s.matrix_world.inverted(); n.matrix_world = m
    A.upd(); print("SOUNDS plates", len([o for o in s.children_recursive if "_p" in o.name]), "step", round(step, 4))
_c6 = patch(Z.clip6,
    ('hz = 2.6', 'hz = 3.7'), ('M.expr(leo, "manic")', 'M.expr(leo, "speedrun")'), ('[seg(k) for k in range(3) if i < count[k]]', '[(seg(k) if not (g is A0 and k == 2 and i >= 30) else (CUT[2] + round((i - 29) / (len(A0) - 30) * (fr(b["count40"]) - CUT[2])), N)) for k in range(3) if i < count[k]]'), ('rise=1.25', 'rise=2.1'),
    ('M.blink(leo, X(1.7), b["cut1"] + 1.2, b["cut2"] + 1.6)', 'M.blink(leo, 1.1, b["cut2"] + .9)'),
    ('b["cut1"] + .9, .25, .8)', 'b["cut1"] + .55, .2, .9)'), ('b["cut1"] + 1.7, .25, 1.)', 'b["cut1"] + 1.25, .2, 1.)'), ('"camera", b["cut2"] + .8, .3, .9)', '"camera", b["cut2"] + .7, .25, .9)'),
    ('h = ep2.hd(leo) if hasattr(ep2, "hd") else leo.head.matrix_world @ V(0, -leo.hd / 2, leo.CH + leo.hh * .5); q0', 'h = V(-39.561, .589, 3.739); q0'),
    ('s = (.04 * u, .13 + .05 * u, .02 + .10 * u)[k]', 's = (.04 + .10 * u, .27 + .07 * u, 0.)[k]'),
    ('(0, 0, 0))[k]); n_.location = e', '(-.50 + .15 * u, 1.0 + .5 * u, -1.55 + .10 * u))[k]); n_.location = e'),
    ('q = q0 if k != 1 else ((h + V(-.10, 0, -.55)) - e)', 'q = q0 if k == 0 else ((h + (V(.10, 0, -.44) if k == 1 else V(.26, 0, -.16))) - e)'))
import sys
def _speedrun():
    """extra face: wide manic eyes, sweat, shut happy mouth"""
    n = 0
    for m_ in ("cast_faces", "cast_faces_approved"):
        k = sys.modules.get(m_)
        if k: k.MOODS["speedrun"] = dict(base="shock", eye="wide", browup=-1.6, mouth="beam", sweat=1); n += 1
    assert n, "no face module"; M.EX["speedrun"] = tuple(M.EX["manic_closed"])
    if "manic_closed" in getattr(M, "BROW", {}): M.BROW["speedrun"] = "speedrun" if M.BROW["manic_closed"] == "manic_closed" else M.BROW["manic_closed"]
def s7c(c, b, N): _speedrun(); _more_plates(); return _c6(c, b, N)

# ---- the red timer in his hands: its way is a function of time, and the gripping hand is that function times a constant, so it cannot slide
from mathutils import Matrix, Quaternion
rad = math.radians; ss = M.smooth
def tw(x, *keys):
    """smooth curve through (time, value)"""
    v = keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]): v += (q - p) * ss((x - a) / max(1e-4, b - a))
    return v
import props as P3_
TPOS, TLEO, TMOM = P3_.PLACE["timer"][:2], P3_.TIMER_LEO, P3_.TIMER_MOM      # within reach of the sitting Leo; -70 = turned to his side, stays from s3 to s5c
class Timer:
    def __init__(s, leo, way, minutes):
        """way(t) -> (x, y, z, yaw, tilt); minutes(t) -> knob"""
        import props as P3; s.P = P3; s.o = Z.bpy.data.objects["timer0"]; s.leo, s.way, s.min = leo, way, minutes; A.upd(); d = P3._part(s.o, "dial"); s.base = M.wm(s.o).inverted() @ M.wm(d.parent) @ d.matrix_parent_inverse @ Matrix.Translation(d.location); s.d = d
    def root(s, t): x, y, z, yaw, tilt = s.way(t); return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(yaw), 4, "Z") @ Matrix.Rotation(rad(tilt), 4, "X")
    def dial(s, t): return s.root(t) @ s.base @ Matrix.Rotation(rad(-6 * s.min(t)), 4, "Z")
    def set(s, t): s.o.rotation_mode = "XYZ"; s.o.matrix_world = s.root(t); s.d.rotation_euler = (0, 0, rad(-6 * s.min(t))); A.upd()
    def grip(s, side, t, on):
        """solves the grip with the timer as it stands at time t -> hand pose that follows the knob or the body from then on"""
        s.set(t); keep = {}
        def f(): M.actor(s.leo).body(t); keep["r"] = A.hold(s.leo, s.o, hand=side, at=None, only={"dial": "dial", "side": "steady"}.get(on), attach=False)
        P = M.study(s.leo, f); T = M.wm(s.leo.torso); p = P[side]; W = T @ p["TW"]; Q = M.rot(T).to_quaternion() @ p["Q"]; ref = s.dial if on == "dial" else s.root; rel = ref(t).inverted() @ (Matrix.Translation(W) @ Q.to_matrix().to_4x4()); r = keep["r"][side]
        print("SOUNDS grip", side, on, "err %.3f bend %.0f in the body %.3f" % (r["err"], r["bend"], r["dep"]), r["grip"].name)
        def fn(x): m = ref(x) @ rel; return m.translation.copy(), M.rot(m).to_quaternion()
        return dict(fn=fn, pole=p["pole"], kind=p["kind"])
    def key(s, N):
        for f in range(1, N + 1): s.set((f - 1) / Z.FPS); [s.o.keyframe_insert(c, frame=f) for c in ("location", "rotation_euler")]
    def reach(s, side, t0, t1, p):
        """largest miss of the wrist while it holds on"""
        w = (0, 0)
        for i in range(int((t1 - t0) * 24) + 1): x = t0 + i / 24; M.actor(s.leo).body(x); q = p["fn"](x)[0]; e = M.solve(s.leo, side, q, p["pole"])[2]; w = max(w, (round(e, 3), round(x, 2)))
        a = s.leo.arms[side]; S = M.wm(s.leo.torso) @ a.location; print("SOUNDS reach", side, "worst miss", w, "shoulder", [round(v, 2) for v in S], "wrist", [[round(v, 2) for v in p["fn"](x)[0]] for x in (t0, (t0 + t1) / 2, t1)], "arm", round(s.leo.L1 + s.leo.L2, 2), "fold", round(M.fold_limit(s.leo), 2))

def ret(leo, side, t0, dur, frm, rest, lift=.44):
    """hand goes home in one calm arc: rises off the thing first, then travels; the elbow swings down evenly round the line shoulder-wrist, by the outside"""
    a = M.actor(leo); g = lambda p, t: p["fn"](t) if "fn" in p else (p["W"], p["Q"]); p0, p1 = frm["pole"].normalized(), V(*rest["pole"]).normalized(); sx = 1 if side == "R" else -1
    sm = lambda u: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(max(0., min(1., u))); new = dict(pole=p0, kind=rest["kind"])
    def fn(t):
        u = max(0., min(1., (t - t0) / dur)); (A0, Q0), (A1, Q1) = g(frm, t), g(rest, t); w = sm((u - .12) / .88); W = A0.lerp(A1, w) + V(0, 0, lift * math.sin(math.pi * u ** .55) ** 1.2 if 0 < u < 1 else 0)
        T = M.wm(leo.torso); d = (T.inverted() @ W - leo.arms[side].location).normalized(); flat = lambda q: (q - d * q.dot(d)).normalized()
        a0, a1 = flat(p0), flat(p1); an = math.atan2(d.dot(a0.cross(a1)), a0.dot(a1)); turn_ = lambda k: Quaternion(d, an * k) @ a0
        if turn_(.5).x * sx < 0: an -= math.copysign(2 * math.pi, an)
        new["pole"] = turn_(sm((u - .06) / .94)); q1 = Q1 if Q0.dot(Q1) >= 0 else -Q1; return W, Q0.slerp(q1, sm((u - .04) / .70))
    new["fn"] = fn; a.to(side, t0, new, .12, "smooth", (0, 0, 0)); new = a.hands[side][-1][1]; assert new["fn"] is fn; return t0 + dur      # the kit keeps a copy: the elbow is written into that one
def _grind():
    """wild but determined typing face: wide eyes, low straight brows, pressed mouth, no sweat"""
    for m_ in ("cast_faces", "cast_faces_approved"):
        k = sys.modules.get(m_)
        if k: k.MOODS["grind"] = dict(base="flat", eye="wide", browup=-2.6, mouth="press")
    M.EX["grind"] = tuple(M.EX["focused"])
    if "focused" in M.BROW: M.BROW["grind"] = "grind" if M.BROW["focused"] == "focused" else M.BROW["focused"]
    if hasattr(M, "_paint") and not getattr(M, "_grind_ok", 0):      # while another face still dominates, its brows blend towards flat ones
        old = M._paint; M._grind_ok = 1
        def pt(cid, base, lid, gaze, mo, up, mix, happy):
            if max(mix, key=lambda q: q[1])[0] != "grind": mix = tuple(("flat" if e == "grind" else e, w) for e, w in mix)
            return old(cid, base, lid, gaze, mo, up, mix, happy)
        M._paint = pt
def s3(c, b, N):
    """one hard twist on the knob with the timer standing beside the laptop, then he lifts it by the knob and slams it down. Calm and firm, no flinch"""
    leo = Z.FIG["TEEN"]; b0, b1, sl = b["twist"], b["twist_end"], b["slam"]; import props as P3; X, Y, ty = *TPOS, TLEO; z0 = 1.843; up = sl - .36
    F0, F1 = Z.fr(b0), Z.fr(b1); mi = lambda t: 10 * ss((t * Z.FPS + 1 - F0) / (F1 - F0))
    def way(t):
        k = ss((t - up) / .20); d = max(0., min(1., (t - sl + .13) / .13)) ** 1.8; bounce = .035 * max(0., math.sin(math.pi * min(1., max(0., (t - sl) / .11)))); j = math.sin(math.pi * max(0., min(1., (t - b0) / (b1 - b0))))
        return (tw(t, (up, .78), (sl, X)), tw(t, (up, .38), (sl, Y)), z0 + .42 * k * (1 - d) + bounce, tw(t, (up + .04, 10), (sl - .02, ty)) - 7 * j, -8 * k * (1 - d))
    M.move(leo, "lean", -1, 6, .001); M.move(leo, "lean", b0, 8, .25); M.move(leo, "lean", up, 3, .2); M.move(leo, "lean", sl - .16, 9, .17, "snap"); M.move(leo, "lean", sl + .3, 4, .5); M.move(leo, "roll", b0, -4, .3); M.move(leo, "roll", b1, 0, .25); M.react(leo, "nod", sl - .05, 1.1, .4)
    T = Timer(leo, way, mi); a = M.actor(leo); g = T.grip("R", (b1 + sl) / 2 + .1, "dial"); g["pole"] = V(.8, .25, 1.); T.reach("R", 0, sl + .2, g); rest = a.hands["R"][0][1]
    a.hands["R"][0] = (-1e9, g, 1e-6, "smooth"); ret(leo, "R", sl + .24, .80, g, rest)
    M.idle(leo, .6, blinks=False); M.expr(leo, "focused"); M.blink(leo, sl + .16, N / Z.FPS - .35); Z.say(leo, c, .85, 0.); Z.down_mouth(leo)
    M.look(leo, V(.62, -.6, 2.9), -1, .1, .7); M.look(leo, "camera", b1 - .12, .22, .95); M.look(leo, V(X, Y, 2.1), sl - .20, .18, .35); M.look(leo, "camera", sl + .22, .24, .9); M.look(leo, V(-.3, -.3, 2.7), c["lines"][-1]["words"][-1][2] - .05, .35, .7)
    T.key(N); P3.timer_twist(T.o, F0, F1, "00:00", "10:00"); q = Z.fr(sl); P3.sponge_squash(Z.bpy.data.objects["wet_sponge0"], q, .84); return dict(slam=[sl]), Z.push(N, .07, [leo], anchor="end")

def s6(c, b, N):
    """turns the timer round on its knob, taps it on "fifty-five", then types like mad"""
    leo = Z.FIG["TEEN"]; t0, t1, tp, ty = b["turn"], b["turn_end"], b["tap"], b["type"]; import props as P3; X, Y, y0, y1 = *TPOS, TLEO, TMOM; D = N / Z.FPS
    way = lambda t: (X, Y, 1.843 + .035 * math.sin(math.pi * max(0., min(1., (t - t0) / (t1 - t0)))), tw(t, (t0, y0), (t1, y1)), 0.)
    M.move(leo, "lean", -1, 5, .001); M.move(leo, "lean", t1 + .1, 1, .5); M.move(leo, "lean", tp - .3, 5, .3); M.move(leo, "lean", tp + .6, 1, .5); M.move(leo, "lean", ty - .15, 9, .25); M.react(leo, "nod", Z.word(c, "all") - .05, .8, .5)
    T = Timer(leo, way, lambda t: 8 + 55 / 60); a = M.actor(leo); g = T.grip("R", (t0 + t1) / 2, "dial"); T.reach("R", 0, t1 + .1, g); Z.keys(leo, [(ty, D + 1)], hz=9, lift=.13); rest = dict(a.hands["R"][0][1]); a.hands["R"][0] = (-1e9, g, 1e-6, "smooth")
    tap = lambda x: sum(k * math.sin(math.pi * max(0., min(1., (x - t + .13) / .26))) ** 2 for t, k in ((tp - .13, .20), (tp + .17, .12)))
    fw = V(.02, -.42, -1).normalized(); A.point_hand(leo, "R"); top = T.root(D).translation + V(0, .02, .88) - fw * 1.70 * A.M(leo).w * leo.root.scale.x; M.hand(leo, "R", t1 + .08, min(.5, tp - .27 - t1 - .08), W=top, fwd=tuple(fw), up=(0, -1, .4), kind="point", pole=(.8, .25, .9)); a.hands["R"][-1][1]["off"] = lambda x: (V(0, 0, tap(x)), 0.); ret(leo, "R", tp + .70, .80, dict(a.hands["R"][-1][1]), rest, .22)
    _grind(); M.idle(leo, .6, blinks=False); M.expr(leo, "focused"); Z.say(leo, c, .9, .12); M.expr(leo, "smile", Z.word(c, "all") - .1, .3); M.expr(leo, "grind", ty - .04, .12); M.blink(leo, t1 + .15, tp + .6, ty - .1)
    M.look(leo, V(X, Y, 2.3), -1, .1, .9); M.look(leo, "camera", t1 + .05, .3, .95); M.look(leo, V(X, Y, 2.4), tp - .22, .2, .6); M.look(leo, "camera", tp + .45, .3, .95); M.look(leo, V(-.3, .2, 2.4), ty - .15, .22, .75)
    T.key(N); P3.timer_tick(T.o, Z.fr(tp + .9), N, "08:55"); return dict(tap=[tp]), Z.push(N, .10, [leo], anchor="end")

S = {"s7c": ("6", TM["s7c"], s7c), "s3": ("s3", TM["s3"], s3), "s6": ("s6", TM["s6"], s6)}

# s7c with the sponge of all other shots (green scouring side below, props.py 18:25): same size and grips as before, so the motion is untouched
def _green():
    import props; Z.K.REG["sponge"] = lambda g, n, **k: Z.K.REG["wet_sponge"](g, n, w=.56, d=.36, h=.25, wet=True)
S["s7c_g"] = ("6", TM["s7c"], s7c, _green)

# the wet coat mirrored a light as a hard pale rectangle: matt sponge, green side kept
def _green_matt():
    import props; Z.K.REG["sponge"] = lambda g, n, **k: Z.K.REG["wet_sponge"](g, n, w=.56, d=.36, h=.25, wet=False)
S["s7c_m"] = ("6", TM["s7c"], s7c, _green_matt)
