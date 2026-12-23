"""acts_ep2.py - more poses for act_kit (any figure, any place); import after act_kit:  import act_kit as A, acts_ep2
typing  head_grip  polite  hips_with  over_edge  scrub  wipe_hands  peek      Every pose that moves takes a phase and can be keyed: A.pose(f, ...); A.key(f, frame, props)"""
import math
import bpy
import numpy as np
from mathutils import Vector, Matrix
import act_kit as A
from act_kit import pose_, arm, hang, rest_on, table_z, W, D, M, upd, sx, other, grips, look_at, Solid, meshes, hand_pts, body, _hold, _attach, _solve, _seat, _solids, let_go, size
rad = math.radians


def _press(f, s, d, pole, far=.9, B=None, fore=True):
    """moves the posed hand along world direction d (from `far` hand widths before its place) until it just touches the body -> rest gap"""
    B = B or body(f); d = Vector(d).normalized(); w = M(f).w * M(f).k; h = f.props["hand" + s]; upd(); R3 = h.matrix_world.to_3x3(); fw, bk = -R3.col[2].copy(), -R3.col[1].copy(); p0 = h.matrix_world.translation.copy(); po = D(f, pole, s)
    def go(t): f.reach(s, p0 + d * t, po); f.orient_hand(s, fw, bk); P = hand_pts(f, s); return B.depth(np.concatenate([P, A.fore_pts(f, s)]) if fore else P)[0]
    a, b = -far * w, 1.2 * w; go(a)
    for t in np.linspace(a, b, 10)[1:]:      # first contact from outside, then refine
        if go(t) > .008: b = t; break
        a = t
    for _ in range(7): c = (a + b) / 2; a, b = (a, c) if go(c) > .008 else (c, b)
    go(a); return B.gap(hand_pts(f, s))


def _flat_hand(f, m, s, p, z, S, fwd=(-.14, -1, 0), yaw=0):
    """flat closed hand with its underside at world height z, the elbow as LOW as table, laptop and body allow, so the arm hangs naturally from the shoulder"""
    f.set_hand(s, "slab"); best = None; h = f.props["hand" + s]; T = f.torso.matrix_world.to_3x3(); u = T @ Vector((fwd[0] * sx(s), fwd[1], 0)); u.z = 0; u = Matrix.Rotation(rad(yaw), 3, "Z") @ u
    def go(po):
        q = W(f, p, s); q.z = z + .38 * m.w * m.k
        for _ in range(3): e = f.reach(s, q, D(f, po, s)); f.orient_hand(s, u, (0, 0, 1)); q.z += z - hand_pts(f, s)[:, 2].min()
        a, b = h.matrix_world.translation, f.elbows[s].matrix_world.translation; fa = (a - b).normalized(); return e, b.z - a.z, math.degrees(fa.angle(u)), max(q_.depth(A.fore_pts(f, s, .12))[0] for q_ in S)
    for po in ((.15, .5, -1), (.4, .4, -1), (.7, .4, -.8), (1, .4, -.5), (1, .3, -.2), (1, .2, .1), (1, .1, .5), (1, -.1, 1), (.6, 0, 1)):
        e, up, bend, dep = go(po); sc = e * 10 + max(0, dep - .012) * 30 + max(0, bend - 50) / 40 + max(0, up) * 1.2
        if best is None or sc < best[0] - .01: best = (sc, po, bend, dep)
    e = go(best[1])[0]; return dict(err=e, bend=best[2], dep=best[3])


@pose_
def typing(f, m, prop=None, table=None, lift=(0, 0), hunch=6, keep=True, dist=.30, lap=0, **k):
    """hands on a laptop's keys. lift = (right, left) how far each hand is off the keys: (0, 0) both touch, (.10, 0) / (0, .10) alternate for typing. keep=False puts the laptop in front of the figure, lap = degrees it is turned; the hands follow"""
    f.torso.rotation_euler = (rad(hunch), 0, 0); upd(); z = table_z(table); lz = z if z is not None else W(f, (0, 0, .12)).z
    if not keep: prop.rotation_euler = (0, 0, f.root.matrix_world.to_euler().z + math.pi + rad(lap)); q = W(f, (0, -(m.fr + .60 * m.L + dist), 0)); prop.location = (q.x, q.y, lz + .003); upd(); A._on_table(prop, table)
    P = [f.torso.matrix_world.inverted() @ g.matrix_world.translation for g in grips(prop) if g.get("use") == "type"]; kz = next(g for g in grips(prop) if g.get("use") == "type").matrix_world.translation.z - .008 * prop.scale.x; res = {}
    S = [body(f), Solid(meshes(prop))] + ([Solid(meshes(table))] if table is not None and not isinstance(table, (int, float)) else [])
    for s, up in zip("RL", lift): p = max(P, key=lambda v: v.x * sx(s)); res[s] = _flat_hand(f, m, s, (abs(p.x) + k.get("wide", .12), p.y + .55 * m.w, 0), kz + up, S, yaw=lap * .8); res[s]["gap"] = S[1].gap(hand_pts(f, s))
    e = max(r["err"] for r in res.values()); n_ = k.pop("again", 3)      # out of reach: the laptop comes closer
    if not keep and e > .012 and n_: return typing(f, m, prop, table, lift, hunch, keep, dist - e * 1.1, lap, again=n_ - 1, **k)
    f.head.rotation_euler = (0, 0, 0); look_at(f, prop, body_=0); return res


@pose_
def head_grip(f, m, table=None, drop=14, high=.66, back=.0, hunch=8, look=None, **k):
    """grips the own head with both hands, elbows out; look = target, turned to BEFORE the hands are set (never call look_at afterwards: the head would turn out of the hands); drop = how far the head sinks. high = place on the head (0 chin, 1 top)"""
    f.torso.rotation_euler = (rad(hunch), 0, 0); f.head.rotation_euler = (rad(drop), 0, 0); look_at(f, look, body_=0, max_yaw=k.get("max_yaw", 20)) if look is not None else None; upd(); inv = f.torso.matrix_world.inverted() @ f.head.matrix_world; B = body(f); res = {}
    T = f.torso.matrix_world.to_3x3()
    for s in "RL":      # the C closes on hair and temple from the side: one finger above, one below
        c = inv @ Vector((sx(s) * f.hw / 2, back * f.hd - .16 * f.hd, f.CH + f.hh * high)); po = k.get("pole", (.75, -.35, -1)); fw = Vector((-.86, 0, .50))
        arm(f, s, (c.x * sx(s) + 1.15 * m.w, c.y, c.z - .50 * m.w), fw, (.50, 0, .86), po, "cup", free=False, bend=70); g = _press(f, s, T @ Vector((-sx(s) * .86, 0, .50)), po, .4, B, fore=False); h = f.props["hand" + s]; R3 = h.matrix_world.to_3x3(); w0 = h.matrix_world.translation + T @ Vector((-sx(s) * .86, 0, .50)) * k.get("squeeze", .035); f.reach(s, w0, D(f, po, s)); f.orient_hand(s, -R3.col[2], -R3.col[1]); res[s] = dict(gap=g)
    return res


@pose_
def polite(f, m, side="R", high=.30, out=.20, target=None, **k):
    """one open C-hand held up beside the face: "one moment, please". The C is seen from the front"""
    hang(f, m, other(side)) if not k.get("table") else rest_on(f, other(side), (m.half * 1.1, -(m.fr + .5 * m.L), 0), table_z(k["table"]), (-.2, -1, 0)); f.head.rotation_euler = (rad(-4), 0, rad(3 * sx(side))); upd()
    e = arm(f, side, (m.px + out, -(m.fr + .30 * m.L), m.sz + high * m.L * .5), (.05, -.05, 1), (1, 0, 0), (.7, .1, -1), "cup")
    if target is not None: look_at(f, target, body_=0)
    return {side: dict(err=e)}


def put_in_hand(f, side, prop, n=0, deep=0.0):
    """the prop goes into the hand as the hand is now: grip n of the prop ("rod" kind) into the hole. deep > 0 = further towards the palm"""
    m = M(f); G = [g for g in grips(prop) if g["grip"] == "rod"][n]; h = f.props["hand" + side].matrix_world; R3 = h.to_3x3().normalized(); X, O = R3.col[0], -R3.col[2]; w = m.w * m.k; c = h.translation + O * (m.hole - deep) * w
    if prop.parent: let_go(f, prop)
    prop.rotation_euler = (0, 0, 0); prop.location = (0, 0, 0); upd(); gm = G.matrix_world.copy(); gr = gm.to_3x3().normalized(); T = Matrix((X, -O, X.cross(-O))).transposed(); Rm = T @ gr.transposed(); prop.rotation_euler = Rm.to_euler(); upd(); prop.location += c - G.matrix_world.translation; _attach(prop, f.props["hand" + side]); f._held = getattr(f, "_held", {}); f._held[side] = prop; return prop


@pose_
def hips_with(f, m, prop=None, side="R", glare=None, lean_=5, grip_=0, deep=-.34, **k):
    """fists really on the hips, elbows out; one of them can hold a small thing (sponge, cloth, ladle) that sticks out in front. glare = target looked down at"""
    f.torso.rotation_euler = (rad(lean_), 0, 0); upd(); B = body(f); T = f.torso.matrix_world.to_3x3(); res = {}; open_ = k.get("open_", 1.10)      # open_ = shoulder to wrist: short arms bent more than ~90 degrees get a long pointed elbow, so the hands sit low on the hips
    def hip(x, y, o=open_): return (x, y, m.sz - math.sqrt(max(.04, o ** 2 - (x - m.px) ** 2 - y * y)))
    for s in "RL":
        hold_ = prop is not None and s == side; po = k.get("pole", (1, .30, -.75))
        if hold_: arm(f, s, hip(m.half + .80 * m.w, -.10 * m.fr, k.get("open_prop", .92)), (-.34, -.90, -.28), (.90, -.34, .25), po, "cup", free=False, bend=78)
        else: arm(f, s, hip(m.half + 1.25 * m.w, -.30 * m.fr), (-.84, -.22, -.50), (-.30, -.55, .75), po, "slab", free=False, bend=70)
        res[s] = dict(gap=_press(f, s, T @ Vector((-sx(s), 0, 0)), po, .5, B, fore=False))
    if prop is not None: put_in_hand(f, side, prop, grip_, deep)
    if glare is not None: look_at(f, glare, body_=0, down=34)
    c = A.check(f); [c[s].update(res[s]) for s in "RL"]; return c


def _fore_on(f, m, s, e, nrm, out=.20, ahead=18):
    """elbow AND hand lie on a level top at e.z: the elbow a little outside the shoulder, the forearm runs inwards (ahead = degrees towards the front). Bent about 90 degrees, so the elbow stays blunt"""
    f.set_hand(s, "slab"); k = m.k; sh = f.arms[s].matrix_world.translation; o = f.root.matrix_world.to_3x3().normalized().col[0] * sx(s); lift = m.ad / 2; fw = Matrix.Rotation(rad(-ahead), 3, o.cross(nrm)) @ -o; h = f.props["hand" + s]
    for _ in range(6):
        dz = sh.z - (e.z + lift * k); ho = math.sqrt(max(.0025, (m.L1 * k) ** 2 - dz * dz)); a = min(out * k, ho * .9); el = sh + o * a + nrm * math.sqrt(ho * ho - a * a); el.z = sh.z - min(dz, m.L1 * k)
        q = el + fw * m.L2 * k; q.z = e.z + .40 * m.w * k
        for _ in range(3): err = f.reach(s, q, (el - sh).normalized()); f.orient_hand(s, fw, (0, 0, 1)); q.z += e.z + .004 - hand_pts(f, s)[:, 2].min()
        low = float(A.fore_pts(f, s)[:, 2].min()) - e.z
        if abs(low - .01) < .01: break
        lift -= (low - .01) / k * .8
    a, b = h.matrix_world.translation, f.elbows[s].matrix_world.translation; return dict(err=err, low=low, front=float((np.concatenate([hand_pts(f, s), A.fore_pts(f, s)]) @ np.array(nrm)).max() - e.dot(nrm)), elbow=float((b - e).dot(nrm)))


@pose_
def over_edge(f, m, edge=None, normal=None, rise=1.0, lean_=16, hands="RL", wide=.95, gap=.10, look=None, move=True, roll=0, forearms=False, **k):
    """somebody behind a divider, bench back, counter or window sill. edge = world point on the top of the edge (nearest to the spot wanted), normal = horizontal direction towards the front side.
    rise = height of the CHIN above the edge (torso units): -.9 hidden, .10 only the head (use hands=""), 1.0 leaning over with both hands on the edge. lean_ = bent forward over it. hands = which hands lie on the edge. Key rise for a pop-up.
    forearms=True lays both forearms along the top, .3 in front of `edge`: the divider must be that deep. roll = the body bends sideways, degrees (+ = towards the own left, world +x when facing -y): with lean_=30 the head comes over the edge beside somebody's ear"""
    e = Vector(edge); nrm = Vector(normal if normal is not None else (0, -1, 0)); nrm.z = 0; nrm.normalize(); f.torso.rotation_euler = (rad(lean_), rad(roll), 0)
    if move: f.root.rotation_euler.z = math.atan2(nrm.x, -nrm.y); upd(); f.root.location = (0, 0, 0); upd(); P = np.concatenate([A._co(o)[0] for o in meshes(f) if "_torso_m" in o.name or "_flap" in o.name]); c = f.head.matrix_world @ Vector((0, 0, f.CH)); P = P[P[:, 2] < c.z - rise * m.k]; front = float((P @ np.array(nrm)).max()) if len(P) else 0; f.root.location = e - nrm * (front + gap) ; f.root.location.z = e.z + rise * m.k - c.z; upd()
    res = {}
    for s in "RL":
        if s in hands: q = f.torso.matrix_world.inverted() @ e; res[s] = dict(err=rest_on(f, s, (m.px * wide, q.y + .55 * m.w, 0), e.z, (-.05, -1, 0), (.8, .45, .1), "flat" if "flat" in f.hands[s] else "slab"))
        else: hang(f, m, s)
        if forearms and s in hands: res[s] = _fore_on(f, m, s, e, nrm, k.get("out", .20), k.get("ahead", 18))
    f.head.rotation_euler = (0, 0, 0)
    if look is not None: look_at(f, look, body_=0, down=38)
    return res


def _again(f, s, prop, S):
    """second and later phases keep the first choice of grip, so a cycle never jumps"""
    C = f.__dict__.setdefault("_choice", {}); key = (s, prop.name); T = f.torso.matrix_world.to_3x3(); m = M(f); upd()
    if key in C:
        i, R0, pole = C[key]; g = grips(prop)[i]; Gm = g.matrix_world.to_3x3().normalized(); e = _seat(f, s, g, Gm @ R0, m, T @ pole, S, Solid(meshes(prop))); return dict(err=e)
    r = _solve(f, s, prop, S, only="scrub"); g = r["grip"]; Gm = g.matrix_world.to_3x3().normalized(); w = f.props["hand" + s].matrix_world.translation; sh = f.arms[s].matrix_world.translation; el = f.elbows[s].matrix_world.translation; v = (w - sh).normalized(); p = (el - sh); p = (p - v * p.dot(v)).normalized(); C[key] = (grips(prop).index(g), Gm.transposed() @ f.props["hand" + s].matrix_world.to_3x3().normalized(), T.transposed() @ p); return r


@pose_
def scrub(f, m, prop=None, sponge=None, side="R", phase=0.0, at=None, tilt=40, radius=.42, hunch=7, face=0, **k):
    """scrubs a plate (prop, held by the other hand) with a sponge in circles; phase 0..1 = one round. at = body coordinates of the plate's middle, tilt = how far the plate leans up towards the washer.
    The grip is chosen at the first call and kept for the other phases"""
    f.torso.rotation_euler = (rad(hunch), 0, rad(3 * math.sin(2 * math.pi * phase)) * sx(side)); upd(); o = other(side); a = at or (-.12, -(m.fr + .80 * m.L), m.sz * .50); T = f.torso.matrix_world.to_3x3()
    for q in (prop, sponge):
        if q.parent: let_go(f, q)
    n = (T @ Vector((0, math.sin(rad(tilt)), math.cos(rad(tilt))))).normalized(); X = (T @ Vector((sx(side), 0, 0))).normalized(); Y = n.cross(X); R3 = Matrix((X, Y, n)).transposed(); prop.rotation_euler = R3.to_euler(); prop.location = W(f, a, side); upd(); S = _solids(f); r1 = _again(f, o, prop, S); _attach(prop, f.props["hand" + o])
    P = np.concatenate([A._co(q)[0] for q in meshes(prop)]) ; L = (P - np.array(prop.matrix_world.translation)) @ np.array(R3); pr = float(np.abs(L[:, 0]).max()); b = 2 * math.pi * phase; c = prop.matrix_world.translation + X * pr * (.10 + radius * math.cos(b) * .8) + Y * pr * radius * math.sin(b)
    near = L[np.hypot(L[:, 0] - (c - prop.matrix_world.translation).dot(X), L[:, 1] - (c - prop.matrix_world.translation).dot(Y)) < pr * .45]; top = float(near[:, 2].max()) if len(near) else .07 * prop.scale.x; top = min(top, float(L[:, 2].max()) * .62)
    sponge.rotation_euler = (R3 @ Matrix.Rotation(.35 * math.sin(b), 3, "Z")).to_euler(); sponge.location = c + n * (top + .004); upd(); r2 = _again(f, side, sponge, S); _attach(sponge, f.props["hand" + side]); f._held = {side: sponge, o: prop}; f.head.rotation_euler = (0, 0, 0); look_at(f, prop, body_=0, down=k.get("down", 17)); upd(); return {o: r1, side: r2}


@pose_
def wipe_hands(f, m, phase=0.0, amp=.16, low=.30, **k):
    """rubs both palms down the front of the jacket; phase 0..1 = down and up again"""
    f.torso.rotation_euler = (rad(4), 0, 0); f.head.rotation_euler = (rad(12), 0, 0); upd(); z = (low + amp * math.cos(2 * math.pi * phase)) * m.th; B = body(f); res = {}
    for s in "RL":
        po = (1, -.10, .0); arm(f, s, (m.half * 1.12, -(m.fr + .50 * m.w), z), (-.62, .0, -.60), (.0, -1, .05), po, "flat", free=False, bend=64); res[s] = dict(gap=_press(f, s, f.torso.matrix_world.to_3x3() @ Vector((0, 1, 0)), po, .3, B, fore=False))
    return res


@pose_
def peek(f, m, edge=None, into=None, normal=None, prop=None, lean_=16, show_=.90, depth=.12, hand=True, look=None, move=True, high=.42, far=.80, **k):
    """looks round a door post: ONLY the head and one hand (with prop in it) come out, judged from the camera `look`. edge = world point at the foot of the post's edge on its hidden face, into = direction from the post into the opening,
    normal = direction towards the viewer's room. show_ = visible part of the head (1 = all of it). The head is slid sideways on the hidden shoulders (f.head.location: key it too)"""
    i = Vector(into).normalized(); nrm = Vector(normal).normalized(); E_ = Vector(edge); cam = Vector(look) if look is not None else E_ + nrm * 50; i0, n0 = np.array(i), np.array(nrm); base = f.__dict__.setdefault("_head0", f.head.location.copy()); f.head.location = base
    def cross(P):      # where the sight lines through P pass the plane of the post's edge, measured from the edge into the opening
        c = np.array(cam); e = np.array(E_); a = (P - c) @ n0; t = ((e - c) @ n0) / a; return ((c + (P - c) * t[:, None]) - e) @ i0
    if move: f.root.rotation_euler.z = math.atan2(nrm.x, -nrm.y)
    upd(); right = f.root.matrix_world.to_3x3().normalized().col[0]; s = "R" if right.dot(i) > 0 else "L"; f.torso.rotation_euler = (0, rad(lean_ * sx(s)), 0); f.head.rotation_euler = (0, 0, 0); upd(); [hang(f, m, q) for q in "RL"]; pts = lambda head: np.concatenate([A._co(o)[0] for o in meshes(f) if (o in H_) == head and not (not head and o in A_)])
    H_ = set(meshes(f.head)); A_ = set(meshes(f.arms[s])) if hand else set()
    if move:
        f.root.location = (0, 0, E_.z); upd(); P = pts(False); f.root.location += nrm * (E_.dot(nrm) - float((P @ n0).max()) - depth); upd()
        for _ in range(6): f.root.location += i * (-.05 - float(cross(pts(False)).max())); upd()
    if look is not None: look_at(f, look, body_=0)
    f.head.rotation_euler.y = rad(k.get("tilt", 9) * sx(s)); upd()
    for _ in range(6): c = cross(pts(True)); w_ = float(c.max() - c.min()); f.head.location += f.torso.matrix_world.to_3x3().inverted() @ (i * (-(1 - show_) * w_ - float(c.min()))) / m.k; upd()
    if hand:
        wi = f.torso.matrix_world.to_3x3().transposed(); up = wi @ Vector((0, 0, 1)); ou = wi @ (i * .75 + nrm * .66).normalized(); sh = f.arms[s].matrix_world.translation; q = f.torso.matrix_world.inverted() @ (sh + (i * .90 + nrm * .42).normalized() * m.L * far * m.k + Vector((0, 0, (high - .75) * m.L * m.k))); lo = lambda v: (v.x * sx(s), v.y, v.z); side_ = wi @ (nrm * .75 - i * .66).normalized()
        arm(f, s, lo(q), lo(ou), lo(side_), lo(-up + ou * .2), "cup", bend=64, free=False)      # the C lies level and closes round an upright neck
        if prop is not None:
            h = f.props["hand" + s].matrix_world; R3 = h.to_3x3().normalized(); hole = h.translation - R3.col[2] * m.hole * m.w * m.k; kn = Vector(prop.get("neck", prop.get("knot", (0, 0, size(prop)[1][2]))))
            if prop.parent: let_go(f, prop)
            prop.rotation_euler = (0, 0, f.root.rotation_euler.z); prop.location = (0, 0, 0); upd(); prop.location = hole - prop.matrix_world @ kn; _attach(prop, f.props["hand" + s]); f._held = {s: prop}
    c = A.check(f); c["body_out"] = round(float(cross(pts(False)).max()), 3); return c


@pose_
def startled(f, m, away=None, amount=1.0, table=None, target=None, **k):
    """jerks away from somebody who popped up beside him: body leans away, both hands fly off the keys. away = world point it comes from; amount 0..1 can be keyed"""
    p = f.torso.matrix_world.inverted() @ A.aim_point(away) if away is not None else Vector((1, 0, 0)); q = 1 if p.x > 0 else -1; f.torso.rotation_euler = (rad(-3 * amount), rad(-11 * q * amount), rad(5 * q * amount)); upd(); res = {}
    for s in "RL":      # the hand next to the visitor stays low, so it never covers the face that popped up
        if sx(s) == q: res[s] = dict(err=arm(f, s, (m.px * .92, -(m.fr + .52 * m.L), m.sz - k.get("near", .52) * m.L), (-.10, -1, .25), (.25, 0, 1), (.8, .3, -.8), "cup"))
        else: res[s] = dict(err=arm(f, s, (m.px + k.get("far_out", .04), -(m.fr + k.get("far_front", .50) * m.L), m.sz - .14 * m.L), (.10, -.25, 1), (.92, -.35, 0), (.5, .2, -1), "cup"))
    if target is not None or away is not None: look_at(f, target if target is not None else away, body_=0, max_yaw=k.get("max_yaw", 46))
    return res


@pose_
def hands_front(f, m, low=.20, **k):
    """relaxed: hands together in front of the body, one over the other, elbows a little out"""
    f.torso.rotation_euler = (rad(2), 0, 0); upd(); B = body(f); T = f.torso.matrix_world.to_3x3(); res = {}
    for s, y in (("L", 0), ("R", .62 * m.w)):
        po = (1, .35, -.45); arm(f, s, (.62 * m.w + .05, -(m.fr + .60 * m.w + y), low * m.th + .30 * m.w), (-.72, -.05, -.62), (.10, -1, .05), po, "slab", free=False, bend=60)
        if s == "L": res[s] = dict(gap=_press(f, s, T @ Vector((0, 1, 0)), po, .3, B, fore=False)); B2 = Solid([A.hand_obj(f, "L")] + [o for o in meshes(f) if "_torso_m" in o.name or "_flap" in o.name])
        else: res[s] = dict(gap=_press(f, s, T @ Vector((0, 1, 0)), po, .3, B2, fore=False))
    return res


@pose_
def sip(f, m, prop=None, side="R", table=None, tip=26, back=30, turn=0, grip_z=.11, aside=0, **k):
    """drinks with the head tilted back and the cup raised, so that chin and collar (a bow tie) stay visible below it. grip_z = how low the hand sits on the cup. aside = cup moved along the lips (+ = world +x for a figure facing -y): towards a camera that stands on that side, so that the cup covers the mouth in the picture"""
    hang(f, m, other(side)); f.head.rotation_euler = (rad(-back), 0, rad(turn)); upd(); let_go(f, prop) if prop.parent else None; prop.rotation_euler = (0, 0, 0); prop.location = (0, 0, 0); upd(); lo, hi = size(prop); r = -float(lo[1]); h = float(hi[2]); y = f.torso.matrix_world.to_euler().z + rad(turn); flip = math.pi if side == "L" else 0
    Rm = Matrix.Rotation(y, 3, "Z") @ Matrix.Rotation(rad(-tip), 3, "X") @ Matrix.Rotation(flip, 3, "Z"); prop.rotation_euler = Rm.to_euler(); rim = Rm @ Matrix.Rotation(flip, 3, "Z") @ Vector((0, r * .9, h)); prop.location = A.mouth(f) + D(f, (0, -1, 0)) * .03 + Matrix.Rotation(y, 3, "Z") @ Vector((aside * m.k, 0, 0)) - rim; upd(); B = body(f); f._eyes = A.mouth(f).z + .10 * m.k
    for _ in range(6):
        d, v = B.depth(np.concatenate([A._co(o)[0] for o in meshes(prop)]))
        if d < .008: break
        prop.location += D(f, (0, -1, 0)) * d * 1.1; upd()
    for g in grips(prop):
        if g.get("use") == "sip": g.location.z = grip_z
    for _ in range(5):
        res = _hold(f, prop, side, None, table=table, only="sip"); e = res[side]["err"]
        if e < .015: break
        prop.location += (f.arms[side].matrix_world.translation - prop.location).normalized() * e * 1.1; upd()
    f._eyes = None; _attach(prop, f.props["hand" + side]); return res
