"""ep3_motion.py CLIP : one clip of Episode 3 in motion -> work/<clip>/pack/<code>.blend. Staging = ../ep3.py, times = ../cues.json (length + hold)."""
import sys, os, math, json, time, hashlib, shutil
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); E3 = os.path.dirname(H); S5 = os.path.dirname(E3) + "/S5"; sys.path.insert(0, E3)
import ep3 as EP; import bpy
from mathutils import Vector, Matrix, Quaternion
import random, numpy as np
from ep3 import M, A, K, K3, FS, CF
CU = json.load(open(os.environ.get("CUES") or E3 + "/cues.json", encoding="utf-8")); FPS = CU["fps"]; V = lambda *a: Vector(a)
rad = math.radians; FACES = []
sm = lambda x: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(max(0., min(1., x)))


def curve(o, path, i, f):
    for c in EP_curves(o):
        if c.data_path == path and c.array_index == i: return c
def EP_curves(o):
    a = o.animation_data.action
    try: return list(a.fcurves)
    except AttributeError: return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
def key(o, path, f, v): setattr(o, path, v); o.keyframe_insert(path, frame=f)
def hold(o): [setattr(k, "interpolation", "CONSTANT") for c in EP_curves(o) for k in c.keyframe_points]


def pages(lap, plan, N, blink, typing=()):
    """plan = [(frame, page)]; the cursor of the page on show blinks (blink s on, blink s off), and stays on while typing"""
    O = [o for o in lap.children_recursive if "page" in o]; at = lambda f: [p for g, p in plan if g <= f][-1]; last = {}
    for f in range(1, N + 1):
        t = (f - 1) / FPS; p = at(f); quiet = next((t - b for a, b in reversed(typing) if t >= b), t); on = any(a <= t < b for a, b in typing) or int(quiet / blink) % 2 == 0
        for o in O:
            hid = o["page"] != p or ("cursor" in o.name and not on)
            if last.get(o.name) != hid: o.hide_render = o.hide_viewport = hid; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f); last[o.name] = hid
    [hold(o) for o in O if o.animation_data]


def ride(X, N, fn):
    """camera on every frame from fn(t) = (camera place, point it looks at)"""
    for f in range(1, N + 1): c, a = fn((f - 1) / FPS); key(X["cam"], "location", f, c); key(X["tgt"], "location", f, a)
    for o in (X["cam"], X["tgt"]): [setattr(k, "interpolation", "LINEAR") for c in EP_curves(o) for k in c.keyframe_points]


def curves(X, N):
    """camera read back frame by frame: way per frame along the view, and every place where it turns round"""
    P = []; sc = bpy.context.scene
    for f in range(1, N + 1): sc.frame_set(f); P.append(np.array(sc.camera.matrix_world.translation))
    P = np.array(P); d = np.diff(P, axis=0); sp = np.linalg.norm(d, axis=1); ax = d.sum(0); ax = ax / max(1e-9, np.linalg.norm(ax)); al = d @ ax; print("CAMERA speed per frame max", round(float(sp.max()), 4), "at f", int(sp.argmax()) + 2, "| frames that go back:", [int(i) + 2 for i in np.where(al < -1e-4)[0]][:30], "| every 6th:", [round(float(v), 4) for v in al[::6]])


def clip1a(c, b, N):
    """blank page, cursor blinks; on the words "Since birth." they are typed letter by letter; then the cursor goes on blinking, alone"""
    T = "Since birth."; W = [w for l in c["lines"] for w in l["words"]]; t0 = next(w[1] for w in W if w[0] == "Since"); t1 = next(w[2] for w in W if w[0] == "birth") - .04
    EP.P1b = dict(EP.P1b); PG = [EP.P1] + [dict(tag=f"two_{i}", title=EP.P1["title"], text=T[:i], zoom=EP.P1b["zoom"]) for i in range(1, len(T) + 1)]; EP.P1 = dict(EP.P1, zoom=EP.P1b["zoom"]); PG[0] = EP.P1; lap0 = EP.K.get
    def get(n, *a, **k):
        if n == "doc_laptop": k["pages"] = PG
        return lap0(n, *a, **k)
    EP.K.get = get
    try: X, S = EP.run("1a", save=False)
    finally: EP.K.get = lap0
    n = len(T); G = (0, 2, 3, 2, 3, 4, 8, 3, 2, 3, 2, 5); f0 = round(b["type"] * FPS); K_ = [f0 + sum(G[:i + 1]) for i in range(n)]      # uneven, tired: 2-3 frames a letter, a pause between the words
    pages(X["lap"], [(1, 0)] + [(1 + k, i + 1) for i, k in enumerate(K_)], N, .42, [((K_[0] - 5) / FPS, K_[-1] / FPS + .40)]); K_ = [k / FPS for k in K_]
    c0, a0 = X["cam"].location.copy(), X["tgt"].location.copy(); D = N / FPS; ride(X, N, lambda t: (c0.lerp(a0 + V(0, .0, .10), .13 * (t / D) ** .9), a0 + V(0, 0, .04 * t / D))); return X, dict(keys=[round(k, 3) for k in K_])


def clip8(c, b, N):
    """hard cut a little further back, ONE fast zoom with a soft stop on the approved frame, then only a very slow push; the boom shakes the picture and does not zoom"""
    X, S = EP.run("8", save=False); pages(X["lap"], [(1, 0)], N, .46); c0, a0 = X["cam"].location.copy(), X["tgt"].location.copy(); D = N / FPS; z0, bo = b["zoom"], b["boom"]; far = float(os.environ.get("FAR", .30))
    zoom = lambda x: 0. if x <= 0 else 1. if x >= 1 else (lambda q: q * q * (3 - 2 * q))(1 - (1 - x) ** 1.8)      # quick start, long soft stop
    def fn(t):
        x = (t - z0) / .75; u = zoom(x); k = -far * (1 - u) + .022 * max(0, t - z0) / (D - z0); s = math.exp(-7 * max(0, t - bo)) if t >= bo else 0; j = .018 * s * math.sin(55 * (t - bo)); return c0.lerp(a0, k) + V(j * .6, 0, j), a0 + V(j * .6, 0, j)
    ride(X, N, fn); return X, dict(scratch=[b["scratch"]], boom=[bo])

# ------------------------------------------------------------------ figures
def forget(f): M.FP._B.clear(); [M.CAST.pop(k) for k, a in list(M.CAST.items()) if a.f is f]
def loose(o): m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m; A.upd()
def world_hands(f): A.upd(); a = M.Actor(f, 1); return {q: dict(a.hands[q][0][1]) for q in "LR"}
def state(f): A.upd(); return f.root.location.copy(), [math.degrees(v) for v in f.torso.rotation_euler], [math.degrees(v) for v in f.head.rotation_euler]
def linear(o): [setattr(k, "interpolation", "LINEAR") for c in EP_curves(o) for k in c.keyframe_points]
def keys(f, spans, hz=9., lift=.10, base=None):
    """types: the hands take turns on the keys inside the spans, else they rest there"""
    a = M.actor(f); out = {}
    for i, q in enumerate("RL"):
        p = dict((base or {}).get(q) or a.hands[q][0][1]); W, Q = p.pop("W"), p.pop("Q")
        def fn(t, W=W, Q=Q, i=i):
            e = max([sm((t - x) / .12) * sm((y - t) / .10) for x, y in spans] or [0.]); u = 6.283 * hz / 2 * t + math.pi * i; k = max(0., math.sin(u)) ** .8; return W + V(.07 * math.sin(2.3 * t + 2 * i) * e, .04 * math.sin(3.7 * t + i) * e, lift * (.75 + .25 * math.sin(5.1 * t + i)) * k * e), Q
        out[q] = dict(fn=fn, pole=p["pole"], kind=p["kind"])
    return out
def slow(X, N, d0, d1, a1=None):
    """camera place from approved + d0 to approved + d1, even speed with soft ends"""
    c0, a0 = X["cam"].location.copy(), X["tgt"].location.copy(); D = N / FPS; e = lambda x: (lambda u: u - math.sin(6.283 * u) / 6.283 * .55)(max(0, min(1, x))); return lambda t: (c0 + V(*d0).lerp(V(*d1), e(t / D)), a0 + (V(*a1[0]).lerp(V(*a1[1]), e(t / D)) if a1 else V(0, 0, 0)))


def clip1b(c, b, N):
    """stares at the two words, eyes half shut; the head drops on to the table, cheek first, one small bounce; then he just lies there and breathes"""
    X, S = EP.run("1b", save=False); leo = X["leo"]; loc, tr, hr = state(leo); H_ = world_hands(leo); P = M.study(leo, lambda: None); s0, hit = b["slam"], b["thud"]; zt = K.table_z(None) if hasattr(K, "table_z") else None
    leo.root.location.z += X["drop"]; leo.torso.rotation_euler = (rad(9), 0, rad(-6)); leo.head.rotation_euler = (rad(9), 0, rad(24)); A.upd(); m = A.M(leo); zt = X["lap"].matrix_world.translation.z - .003
    A.arm(leo, "L", (m.px * 1.0, -(m.fr + .55 * m.L), 0), None, (.3, -1, .1), (.6, .4, -.6)) if False else None; A.rest_on(leo, "L", (m.px * 1.05, -(m.fr + .60 * m.L), 0), zt, fwd=(-.25, -1, 0)); A.hang(leo, A.M(leo), "R"); A.upd(); forget(leo); a = M.actor(leo); l1, t1, h1 = state(leo); M.idle(leo, .8, blinks=False); M.expr(leo, "exhausted"); D = (hit - s0) / .62
    for ch, v in (("z", loc.z - l1.z), ("lean", tr[0] - t1[0]), ("tilt", tr[1] - t1[1]), ("twist", tr[2] - t1[2]), ("pitch", hr[0] - h1[0]), ("roll", hr[1] - h1[1]), ("yaw", hr[2] - h1[2])): M.move(leo, ch, s0, v, D, "slam")
    a.adds += [("lean", 0, s0 + .1, lambda u: -3.5 * math.sin(math.pi * u) ** 2), ("pitch", 0, s0 + .1, lambda u: -4 * math.sin(math.pi * u) ** 2)]; a.to("L", s0 + .05, dict(H_["L"], arc=None), hit - s0, "smooth", (0, 0, .10)); a.hands["R"][0] = (-1e9, dict(P["R"]), 1e-6, "smooth"); a.calm.to(s0, .0, .2)
    a.adds.append(("lean", hit + .25, 99., lambda u: -.35 * (1 - math.cos(6.283 * (u * (99 - hit - .25)) / 2.9)) / 2)); M.expr(leo, "out_cold", hit - .10, .10); hop = lambda x: .035 * math.sin(math.pi * min(1, max(0, x / .16))); L_ = X["lap"]; z0 = L_.location.z
    for f in range(1, N + 1): key(L_, "location", f, (L_.location.x, L_.location.y, z0 + hop((f - 1) / FPS - hit)))
    cur = [o for o in L_.children_recursive if "cursor1" in o.name][0]
    for f in range(1, N + 1): cur.hide_render = cur.hide_viewport = int((f - 1) / FPS / .42) % 2 == 1; cur.keyframe_insert("hide_render", frame=f); cur.keyframe_insert("hide_viewport", frame=f)
    hold(cur); g = slow(X, N, (-.10, -.25, .03), (.05, .16, 0)); j = lambda t: .022 * math.exp(-9 * max(0, t - hit)) * math.sin(60 * (t - hit)) if t > hit else 0.
    def after():
        z = zt; w = []
        for f in range(1, N + 1): bpy.context.scene.frame_set(f); w.append(round(float(np.concatenate([A._co(o)[0] for o in A.meshes(leo.head)])[:, 2].min()) - z, 3))
        print("HEAD ABOVE TABLE f7-24", w[6:24], "later min max", min(w[24:]), max(w[24:]))
    FACES.append(after); return X, dict(thud=[hit]), lambda t: tuple(p + V(0, 0, j(t)) for p in g(t))


def steam(X, N, cup_at, birth, giant, face, seed=4, front=None, cup=None):
    """single soft blocks: each leaves the cup, climbs, grows, drifts away from its neighbours and melts; and one giant puff that passes his face"""
    for o in list(X["puff"].children_recursive): o.hide_render = o.hide_viewport = True
    m = FS._M["k3_puff"]; rs = random.Random(seed); g = X["puff"]; n = 0
    RIM, IN = .165, .62      # rim above the start point; how far a block of size 1 reaches from its middle
    def over(a, b, k=.05): h = max(k - abs(a - b), 0) / k; return max(a, b) + h * h * k / 4      # the larger one, with a soft change-over and exactly equal further away
    def ride_cup(t0, rise, side, size, L, x0=0.):
        """a block belongs to the cup until it is above the rim (goes along with it, straight up, nowhere near the wall); only then it drifts away.  cup = start point for every frame"""
        g = next((u / 400 for u in range(401) if rise(u / 400) > RIM + .03 + IN * size(t0 + u / 400 * L)), 1.); P_ = {}; at = None; f0 = max(1, int(math.floor(t0 * FPS)) + 1)
        for f in range(f0, N + 1):
            t = (f - 1) / FPS; u = max(0., (t - t0) / L); C1 = cup((f - 1) / FPS); w = sm((u - g) / .12); at = C1.copy() if at is None else at + (C1 - C0) * (1 - w); C0 = C1.copy(); q = side(u, t) * sm((u - g) / .16); P_[f] = at + V(x0 + q.x, q.y, rise(u))
        return lambda t: P_[max(f0, min(N, round(t * FPS) + 1))]
    def blob(path, size, spin):
        nonlocal n
        o = K3.block(f"stm{n}", (1, .86, .92), (0, 0, 0), m, None, .30, rot=(0, 0, 0)); n += 1; last = None; r0 = V(*[rs.uniform(-.25, .25) for _ in range(3)])
        for f in range(1, N + 1):
            t = (f - 1) / FPS; s = size(t); on = s > .004
            if on or last: o.location = path(t); o.scale = (max(s, .001),) * 3; o.rotation_euler = r0 + V(*spin) * t; [o.keyframe_insert(p, frame=f) for p in ("location", "scale", "rotation_euler")]
            if on != last: o.hide_render = o.hide_viewport = not on; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f); last = on
        for c in EP_curves(o): [setattr(k, "interpolation", "CONSTANT" if "hide" in c.data_path else "LINEAR") for k in c.keyframe_points]
    for t0, *sp_ in [q if isinstance(q, tuple) else (q,) for q in birth]:
        L = rs.uniform(2.0, 2.7); p0 = cup_at(max(0, t0)); dx, dy, w, ph, big = rs.uniform(-.80, -.18), rs.uniform(-.72, -.36), rs.uniform(.04, .11), rs.uniform(0, 6.28), rs.uniform(.30, .48); up = rs.uniform(1.25, 1.6); L, dx, big, up = (sp_[0], dx * sp_[1], big * sp_[2], up * sp_[3]) if sp_ else (L, dx, big, up); lf_ = sp_[4] if len(sp_) > 4 else 0.; p0 = p0 + V(-.09 * min(1, lf_), 0, 0)      # lf_ = blown to the left, away from his face
        size_ = lambda t: (lambda u: 0 if not 0 <= u < 1 else (.11 + (big - .11) * u ** .8) * sm(u / .10) * sm((1 - u) / .32))((t - t0) / L)
        path_ = lambda t: (lambda u: p0 + V(-lf_ * u + dx * u ** 1.4 + w * u * math.sin(ph + 2.6 * (t - t0)) * 2, dy * u, up * u ** .92))(max(0, (t - t0) / L))
        if cup is not None: lat = 0.; path_ = ride_cup(t0, lambda u: up * u ** .92, lambda u, t: V(lat - lf_ * u + dx * u ** 1.4 + w * u * math.sin(ph + 2.6 * (t - t0)) * 2, dy * u, 0), size_, L, -.12 * min(1, lf_))
        blob(path_, size_, (rs.uniform(-.5, .5), rs.uniform(-.4, .4), rs.uniform(-.5, .5)))
    if giant:
        a, z = giant; c0 = cup_at(a); q0, q1, q2, q3 = c0 + V(0, 0, 0), *((face + V(-.95, -.85, -.35), face + V(.25, -1.0, -.05), face + V(3.6, -.70, 2.3)) if front is None else [face + V(*v) for v in front])      # front = a way that stays in front of hand, pot and face
        def mid(t): u = max(0, min(1, (t - a) / (z - a))); u = u * .35 + sm(u) * .65; return q0 * (1 - u) ** 3 + q1 * 3 * u * (1 - u) ** 2 + q2 * 3 * u * u * (1 - u) + q3 * u ** 3
        for i in range(13):
            d = V(math.cos(2.4 * i) * (.13 + .042 * i), rs.uniform(-.20, .20), math.sin(2.4 * i) * (.10 + .034 * i)); s_ = rs.uniform(.54, .74) * (1.25 if i < 4 else 1); la = .022 * i; ph = rs.uniform(0, 6)
            def grow(t, la=la): u = (t - a - la) / (z - a); return 0 if not 0 <= u < 1 else (.12 + .88 * sm(u / .42))
            path_ = lambda t, d=d, la=la, ph=ph: mid(t - la) + d * (grow(t) * 1.1 + .9 * sm((t - a - .55 * (z - a)) / (.45 * (z - a)))) + V(0, 0, .03 * math.sin(3 * t + ph))
            size_ = lambda t, s_=s_, grow=grow: s_ * grow(t) * sm((z - t) / .12)
            if cup is not None:      # first straight up over the rim, then the swelling to the sides; from then on the old way exactly
                def path_(t, p_=path_, z_=size_, la=la):
                    q = p_(t) - c0; A = sm((t - a - la) / .24); need = RIM + .03 + IN * z_(t); zz = over(q.z, need * A); s_ide = sm((zz - need * .72) / (need * .28)) if q.z < need + .06 and A < 1 else 1.; return c0 + V(q.x * s_ide, q.y * s_ide, zz)
            blob(path_, size_, (rs.uniform(-.4, .4), rs.uniform(-.4, .4), rs.uniform(-.4, .4)))
    print("STEAM blocks", n)


def jumps(N):
    """largest one-frame change of every elbow and hand: way of the joint against the body, and turn of the upper arm; a flip shows as one lonely peak"""
    sc = bpy.context.scene; out = {}
    for f in range(1, N + 1):
        sc.frame_set(f)
        for a in M.CAST.values():
            Ti = a.f.torso.matrix_world.inverted()
            for q in "LR": out.setdefault((a.f.cid, q), []).append((Ti @ a.f.elbows[q].matrix_world.translation, Ti @ a.f.props["hand" + q].matrix_world.translation, Ti @ a.f.arms[q].matrix_world.translation))
    for k, L in out.items():
        e = [(y[0] - x[0]).length for x, y in zip(L, L[1:])]; h = [(y[1] - x[1]).length for x, y in zip(L, L[1:])]; top = lambda d: [(i + 2, round(d[i], 2)) for i in sorted(range(len(d)), key=lambda i: -d[i])[:4]]
        def side(x, y):      # how far the elbow swings round the line shoulder - hand from one frame to the next (the line's own turn taken out)
            v = [(p[1] - p[2]).normalized() for p in (x, y)]; o = [(p[0] - p[2]) - w * (p[0] - p[2]).dot(w) for p, w in zip((x, y), v)]; return 0. if min(k.length for k in o) < .06 else math.degrees((v[0].rotation_difference(v[1]) @ o[0]).angle(o[1]))
        sw = [side(x, y) for x, y in zip(L, L[1:])]; print("CUTS SWING", *k, "elbow round the arm line, degrees:", [(i + 2, round(sw[i])) for i in sorted(range(len(sw)), key=lambda i: -sw[i])[:5]], "| elbow by frame at the peak:", [round(v, 2) for v in e[max(0, e.index(max(e)) - 5):e.index(max(e)) + 6]])
        flip = [i + 2 for i in range(1, len(e) - 1) if e[i] > .12 and e[i] > 2.5 * max(e[i - 1], e[i + 1], .02)]; print("CUTS JUMPS", *k, "elbow (frame, units):", top(e), "hand:", top(h), "| elbow flips:", flip)


def cuts(a_, b_, frames):
    """frames on which two groups of things cut into each other"""
    from mathutils.bvhtree import BVHTree; out = {}
    def tr(roots):
        V_, F_ = [], []; dg = bpy.context.evaluated_depsgraph_get()
        for o in [q for r_ in roots for q in (r_, *r_.children_recursive)]:
            if o.type == "MESH" and not o.hide_render: e = o.evaluated_get(dg); me = e.to_mesh(); n = len(V_); V_ += [o.matrix_world @ v.co for v in me.vertices]; F_ += [tuple(i + n for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
        return BVHTree.FromPolygons(V_, F_)
    for f in frames:
        bpy.context.scene.frame_set(f); k = len(tr(a_).overlap(tr(b_)))
        if k: out[f] = k
    return out


def clip2(c, b, N):
    """the giant puff rolls past his face; one careful sip; he squints, coughs three times; then his eyes pop open"""
    X, S = EP.run("2", save=False); leo, cup = X["leo"], X["cup"]; face = leo.head.matrix_world @ V(0, -leo.hd / 2, leo.CH + leo.hh * .45); forget(leo); loose(cup); P0 = M.study(leo, lambda: None, [cup]); C = cup.matrix_world.copy(); at = M.wm(leo.torso).inverted() @ C.translation; lips, dn, co = b["sip"] + .25, b["sip"] + .85, b["cough"] + .20
    P = M.study(leo, lambda: A.pose(leo, "drink", prop=cup, side="L", tip=14), [cup]); T = M.wm(leo.torso); s_, rel1 = P["rel"][cup.name]; H0 = Matrix.LocRotScale(T @ P0["L"]["TW"], M.rot(T).to_quaternion() @ P0["L"]["Q"], None); C0 = H0 @ P0["rel"][cup.name][1]; H0 = Matrix.Translation(-(C0.to_3x3() @ V(0, 0, 1)).normalized() * .15) @ H0; R0 = H0.inverted() @ C0; P0["rel"][cup.name] = ("L", R0); P0["L"] = dict(P0["L"], TW=T.inverted() @ H0.translation); CL = Matrix.LocRotScale(T @ P[s_]["TW"], M.rot(T).to_quaternion() @ P[s_]["Q"], None) @ rel1; best = None      # the hand keeps the grip of the approved still; at the lips cup and hand turn round the cup's own axis until the wrist is straight
    for d_ in range(-180, 180, 5):
        H2 = CL @ Matrix.Rotation(rad(d_), 4, "Z") @ R0.inverted(); TW = T.inverted() @ H2.translation; Q_ = M.rot(T).to_quaternion().inverted() @ M.rot(H2).to_quaternion(); po = M.best_pole(leo, "L", TW, Q_); be = M._bend(leo, "L", T @ TW, Q_, po); hid = max(0, (H2.translation - CL.translation).x + .42) * 150
        if best is None or be + hid < best[0]: best = (be + hid, be, d_, dict(P0["L"], TW=TW, Q=Q_, pole=po))
    print("WRIST still", round(M._bend(leo, "L", T @ P0["L"]["TW"], P0["L"]["Q"], P0["L"]["pole"])), "lips", round(best[1]), "turn", best[2], "hand from cup", [round(v, 2) for v in (T @ best[3]["TW"] - CL.translation)]); low = P0; hd_ = P["head"]; P = dict(P0, L=best[3], head=hd_); forget(leo); a = M.actor(leo); M.pose_to(leo, low, -1, sides="L"); M.take(leo, cup, -1, P); T = M.wm(leo.torso); w = dict(a.hands["R"][0][1]); a.hands["R"][0] = (-1e9, w, 1e-6, "smooth")
    for t_ in (0., lips): pp = low["L"] if t_ == 0 else P["L"]; print("WRIST", t_, round(M._bend(leo, "L", T @ pp["TW"], pp["Q"], pp["pole"])))
    M.idle(leo, .9, blinks=False); M.expr(leo, "deadpan"); M.sip(leo, .75, lips, dn, P, "L", low["L"], tilt=9., dur=.55); [k[1].update(arc=V(*q)) for k, q in zip(a.hands["L"][1:], ((-.34, -.05, .14), (-.52, .05, .30)))];      # hand and cup swing round the spout
    y, p = P["head"]; h0 = [math.degrees(v) for v in leo.head.rotation_euler]
    M.look(leo, cup, -1, .1, .7); M.move(leo, "yaw", 1.0, y - h0[2], lips - 1.0); M.look(leo, (h0[2], 6), .9, .5, 1.); M.expr(leo, "sipping_closed", lips - .25, .2); M.expr(leo, "cough", dn + .08, .14); M.move(leo, "yaw", dn, 0, .4)
    for i, (t, k) in enumerate(((co, 1.), (co + .42, .8), (co + .95, .55))): a.adds += [("lean", t, t + .40, lambda u, k=k: 9 * k * (sm(u / .36) * sm((1 - u) / .62))), ("pitch", t, t + .40, lambda u, k=k: 9 * k * (sm(u / .38) * sm((1 - u) / .6))), ("z", t, t + .40, lambda u, k=k: -.05 * k * math.sin(math.pi * u) ** 2)]; M.blink(leo, t, t + .125)
    pop = b.get("pop", 4.35); M.look(leo, "camera", pop - .1, .22, .9); M.expr(leo, "amazed", pop, .08); a.adds += [("z", pop, pop + .5, lambda u: .09 * math.sin(math.pi * u) ** 2), ("lean", pop, 99, lambda u: -4 * sm(u * (99 - pop) / .25))]; M.look(leo, cup, pop + 1.2, .35, .8); M.look(leo, "camera", pop + 2.1, .3, .9)
    if X.get("stream"): pass
    def after():
        sc = bpy.context.scene; W = []
        for f in range(1, N + 1): sc.frame_set(f); W.append(M.wm(cup) @ V(0, 0, .46))
        print("CUTS cup/pot", cuts([cup], [X["pot"]], range(1, N + 1, 2)), "hand/pot", cuts([leo.props["handL"]], [X["pot"]], range(1, N + 1, 2)))
        rs = random.Random(9); B = [-2.4 + .30 * i for i in range(8)]; t = .05
        while t < N / FPS - .2: B += [t] if not lips - .15 < t < dn + .3 else []; t += rs.uniform(.17, .30)
        steam(X, N, lambda t: W[min(N - 1, max(0, round(t * FPS)))], B, (.10, 2.35), face)
    FACES.append(after); return X, dict(cough=[co]), slow(X, N, (0, .0, 0), (.0, .55, -.05))


O2 = json.loads(os.environ.get("P2", "{}")); CUPAT = O2.get("cup", (-38.27, .0, 2.345)); POTAT = O2.get("pot", (-37.02, -.42, 2.166)); FWD = O2.get("fwd", (0, -1, 0)); GRIP = O2.get("grip", .38); UPZ = O2.get("upz", 0); RESTD = O2.get("rest", (.90, .40, 0))
def clip2p(c, b, N):
    """pours the ancient tea, the giant puff climbs out of the cup and rolls past his face; one careful sip; he squints, coughs three times; then his eyes pop open"""
    X, S = EP.run("2", save=False); leo, cup = X["leo"], X["cup"]; face = leo.head.matrix_world @ V(0, -leo.hd / 2, leo.CH + leo.hh * .45); forget(leo); loose(cup); P0 = M.study(leo, lambda: None, [cup]); C = cup.matrix_world.copy(); at = M.wm(leo.torso).inverted() @ C.translation; lips, dn, co = b["sip"], b["down"], b["cough"]
    P = M.study(leo, lambda: A.pose(leo, "drink", prop=cup, side="L", tip=14), [cup]); T = M.wm(leo.torso); s_, rel1 = P["rel"][cup.name]; H0 = Matrix.LocRotScale(T @ P0["L"]["TW"], M.rot(T).to_quaternion() @ P0["L"]["Q"], None); C0 = H0 @ P0["rel"][cup.name][1]; H0 = Matrix.Translation(-(C0.to_3x3() @ V(0, 0, 1)).normalized() * .15) @ H0; R0 = H0.inverted() @ C0; P0["rel"][cup.name] = ("L", R0); P0["L"] = dict(P0["L"], TW=T.inverted() @ H0.translation); CL = Matrix.LocRotScale(T @ P[s_]["TW"], M.rot(T).to_quaternion() @ P[s_]["Q"], None) @ rel1; best = None      # the hand keeps the grip of the approved still; at the lips cup and hand turn round the cup's own axis until the wrist is straight
    for d_ in range(-180, 180, 5):
        H2 = CL @ Matrix.Rotation(rad(d_), 4, "Z") @ R0.inverted(); TW = T.inverted() @ H2.translation; Q_ = M.rot(T).to_quaternion().inverted() @ M.rot(H2).to_quaternion(); po = M.best_pole(leo, "L", TW, Q_); be = M._bend(leo, "L", T @ TW, Q_, po); hid = max(0, (H2.translation - CL.translation).x + .42) * 150
        if best is None or be + hid < best[0]: best = (be + hid, be, d_, dict(P0["L"], TW=TW, Q=Q_, pole=po))
    print("WRIST still", round(M._bend(leo, "L", T @ P0["L"]["TW"], P0["L"]["Q"], P0["L"]["pole"])), "lips", round(best[1]), "turn", best[2], "hand from cup", [round(v, 2) for v in (T @ best[3]["TW"] - CL.translation)]); low = P0; hd_ = P["head"]; P = dict(P0, L=best[3], head=hd_); forget(leo); a = M.actor(leo); Hs = Matrix.LocRotScale(T @ low["L"]["TW"], M.rot(T).to_quaternion() @ low["L"]["Q"], None); Cp = V(*CUPAT); Hp = Matrix.Translation(Cp - C.translation) @ Hs; q0 = dict(low["L"], TW=T.inverted() @ Hp.translation); q0["pole"] = M.best_pole(leo, "L", q0["TW"], q0["Q"]); print("WRIST pour", round(M._bend(leo, "L", Hp.translation, q0["Q"], q0["pole"]))); M.pose_to(leo, dict(low, L=dict(W=Hp.translation, Q=M.rot(Hp).to_quaternion(), pole=q0["pole"], kind=q0["kind"])), -1, sides="L"); M.take(leo, cup, -1, P); T = M.wm(leo.torso); w = dict(a.hands["R"][0][1]); 
    # the teapot: led by its own path (tilt and place of the spout), the right hand holds the handle all the way until it stands
    pot = X["pot"]; k_ = pot.scale.x; tip = V(-1.13, 0, 1.06) * k_; ph, stop, sd = b["pour"], b["stop"], b["set_down"]; E = V(*POTAT); up_ = Cp + V(.06, 0, .88)
    def pot_at(t):
        th = -rad(17 + 12 * sm((t + .05) / (ph + .05)) - 23 * sm((t - stop + .10) / .38) - 6 * sm((t - stop - .1) / .45)); R_ = Matrix.Rotation(th, 4, "Y"); o = up_ + V(0, 0, .20 * (1 - sm((t + .05) / (ph + .05)))) - R_ @ tip; u = sm((t - stop - .14) / (sd - stop - .14)); o = o.lerp(E, u) + V(.10, -.14, .24) * math.sin(math.pi * u) + V(.26, -.10, 0) * sm((t - stop + .04) / .18) * (1 - u) + V(0, 0, .25) * sm((t - stop + .08) / .20) * (1 - u); return Matrix.Translation(o) @ R_
    hp = V(1.18, 0, .64) * k_; fw = V(*FWD).normalized(); G_ = Matrix.LocRotScale(hp - fw * GRIP, M.handq(fw, (1, 0, UPZ)), None); po = V(.75, .25, -.6)
    def hold_pot(t): H = pot_at(t) @ G_; return H.translation, M.rot(H).to_quaternion()
    a.hands["R"][0] = (-1e9, dict(fn=hold_pot, pole=po, kind="cup"), 1e-6, "smooth"); wo = hold_pot(sd + .1); a.to("R", sd + .10, dict(W=wo[0] + V(.34, .30, .10), Q=wo[1], pole=po, kind="cup"), .26, "smooth", (0, 0, 0)); a.to("R", sd + .34, dict(w, W=w["W"] + V(*RESTD)), .45, "smooth")
    for f in range(1, N + 1): m_ = pot_at((f - 1) / FPS); key(pot, "location", f, m_.translation); key(pot, "rotation_euler", f, m_.to_euler("XYZ"))
    linear(pot); X["pot_at"] = pot_at; M.move(leo, "lean", -1, -3, .001); M.move(leo, "lean", stop + .1, 6, .45); M.move(leo, "lean", sd + .15, 0, .5); print("REACH R", [(round(t, 2), round((hold_pot(t)[0] - leo.arms["R"].matrix_world.translation).length, 2)) for t in (0, ph, stop, 1.5, sd)], "arm", round(leo.L1 + leo.L2, 2))
    tea = K.lathe("tea_stream", [(0, 0), (.040, 0), (.034, -.5), (.030, -1), (0, -1)], FS.pmat("k3_tea", "#7A3512", .18, .1, spec=.5), None, n=24); liq = next(o for o in cup.children_recursive if "_liq" in o.name); z1 = liq.location.z
    for f in range(1, N + 1):
        t = (f - 1) / FPS; m_ = pot_at(t); top = m_ @ tip + V(-.03, 0, -.03); bot = Cp.z + .30; h_ = top.z - bot; head_, tail = (t - ph + .06) / .13, (t - stop) / .11; on = head_ > 0 and tail < 1; a0_, a1_ = max(0, min(1, tail)) ** 2, max(0, min(1, head_)) ** 2
        tea.location = V(top.x, top.y, top.z - h_ * a0_); wv = 1 + .10 * math.sin(31 * t); tea.scale = (wv, wv, max(.001, h_ * (a1_ - a0_))); [tea.keyframe_insert(p_, frame=f) for p_ in ("location", "scale")]; tea.hide_render = tea.hide_viewport = not on; [tea.keyframe_insert(p_, frame=f) for p_ in ("hide_render", "hide_viewport")]
        u = sm((t - ph) / (stop - ph)); key(liq, "location", f, (0, 0, z1 - .20 * (1 - u))); key(liq, "scale", f, (.86 + .14 * u, .86 + .14 * u, 1))
    for o in (tea, liq): [setattr(k, "interpolation", "CONSTANT" if "hide" in c_.data_path else "LINEAR") for c_ in EP_curves(o) for k in c_.keyframe_points]
    for t_ in (0., lips): pp = low["L"] if t_ == 0 else P["L"]; print("WRIST", t_, round(M._bend(leo, "L", T @ pp["TW"], pp["Q"], pp["pole"])))
    M.idle(leo, .9, blinks=False); M.expr(leo, "deadpan"); M.sip(leo, max(sd - .05, lips - .95), lips, dn, P, "L", dict(low["L"], TW=low["L"]["TW"] + V(0, 0, .075)), tilt=9., dur=.66); [k[1].update(arc=V(*q)) for k, q in zip(a.hands["L"][1:], ((-.66, -.05, .42), (-.52, .05, .30)))];      # hand and cup swing round the spout
    y, p = P["head"]; h0 = [math.degrees(v) for v in leo.head.rotation_euler]
    M.look(leo, cup, -1, .1, .7); M.move(leo, "yaw", lips - .75, y - h0[2], .75); M.look(leo, (h0[2], 6), lips - .8, .5, 1.); M.blink(leo, 1.35); M.expr(leo, "sipping_closed", lips - .25, .2); M.expr(leo, "cough", dn + .08, .14); M.move(leo, "yaw", dn, 0, .4)
    for i, (t, k) in enumerate(((co, 1.), (co + .42, .8), (co + .95, .55))): a.adds += [("lean", t, t + .40, lambda u, k=k: 9 * k * (sm(u / .36) * sm((1 - u) / .62))), ("pitch", t, t + .40, lambda u, k=k: 9 * k * (sm(u / .38) * sm((1 - u) / .6))), ("z", t, t + .40, lambda u, k=k: -.05 * k * math.sin(math.pi * u) ** 2)]; M.blink(leo, t, t + .125)
    pop = b.get("pop", 4.35); M.look(leo, "camera", pop - .1, .22, .9); M.expr(leo, "amazed", pop, .08); a.adds += [("z", pop, pop + .5, lambda u: .09 * math.sin(math.pi * u) ** 2), ("lean", pop, 99, lambda u: -4 * sm(u * (99 - pop) / .25))]; M.look(leo, cup, pop + 1.45, .35, .8)
    if X.get("stream"): pass
    def after():
        sc = bpy.context.scene; W = []
        for f in range(1, N + 1): sc.frame_set(f); W.append(M.wm(cup) @ V(0, 0, .46))
        body = [o for o in pot.children_recursive if o.type == "MESH" and not o.name.endswith("_h")]; every = range(1, N + 1); print("CUTS cup/pot", cuts([cup], [pot], every), "handL/pot", cuts([leo.props["handL"]], [pot], every), "handR/pot body", cuts([leo.props["handR"]], body, every), "head/pot", cuts([leo.head], [pot], range(1, 60)))
        zc = 2.165; low_ = lambda R_: min(float(np.concatenate([A._co(o)[0] for o in A.meshes(q)])[:, 2].min()) for q in R_); L_ = []
        for f in range(1, 110, 3): sc.frame_set(f); L_.append((f, [round(low_([q]) - zc, 3) for q in (pot, cup, leo.props["handL"], leo.props["handR"])]))
        print("CUTS above counter pot/cup/L/R", [x for x in L_ if min(x[1]) < .0], "lowest", [min(x[1][i] for x in L_) for i in range(4)])
        rs = random.Random(9); B = []; t = ph + .40
        while t < N / FPS - .2: B += [t] if not lips - .15 < t < dn + .3 else []; t += rs.uniform(.17, .30)
        steam(X, N, lambda t: W[min(N - 1, max(0, round(t * FPS)))], B, (b["puff"], b["puff"] + 2.0), face)
    FACES.append(after); return X, dict(pour=[ph], pour_stop=[stop], pot_down=[sd], sip=[lips], cough=[co, co + .42, co + .95], eyes=[pop]), slow(X, N, (0, .0, 0), (.0, .55, -.05))


def clip2q(c, b, N):
    """pours the ancient tea, the giant puff climbs out of the cup and rolls past his face; one careful sip; he squints, coughs three times; then his eyes pop open"""
    X, S = EP.run("2", save=False); leo, cup = X["leo"], X["cup"]; face = leo.head.matrix_world @ V(0, -leo.hd / 2, leo.CH + leo.hh * .45); forget(leo); loose(cup); P0 = M.study(leo, lambda: None, [cup]); C = cup.matrix_world.copy(); at = M.wm(leo.torso).inverted() @ C.translation; lips, dn, co = b["sip"], b["down"], b["cough"]
    P = M.study(leo, lambda: A.pose(leo, "drink", prop=cup, side="L", tip=14), [cup]); T = M.wm(leo.torso); s_, rel1 = P["rel"][cup.name]; H0 = Matrix.LocRotScale(T @ P0["L"]["TW"], M.rot(T).to_quaternion() @ P0["L"]["Q"], None); C0 = H0 @ P0["rel"][cup.name][1]; H0 = Matrix.Translation(-(C0.to_3x3() @ V(0, 0, 1)).normalized() * .15) @ H0; R0 = H0.inverted() @ C0; P0["rel"][cup.name] = ("L", R0); P0["L"] = dict(P0["L"], TW=T.inverted() @ H0.translation); CL = Matrix.LocRotScale(T @ P[s_]["TW"], M.rot(T).to_quaternion() @ P[s_]["Q"], None) @ rel1; best = None      # the hand keeps the grip of the approved still; at the lips cup and hand turn round the cup's own axis until the wrist is straight
    for d_ in range(-180, 180, 5):
        H2 = CL @ Matrix.Rotation(rad(d_), 4, "Z") @ R0.inverted(); TW = T.inverted() @ H2.translation; Q_ = M.rot(T).to_quaternion().inverted() @ M.rot(H2).to_quaternion(); po = M.best_pole(leo, "L", TW, Q_); be = M._bend(leo, "L", T @ TW, Q_, po); hid = max(0, (H2.translation - CL.translation).x + .42) * 150
        if best is None or be + hid < best[0]: best = (be + hid, be, d_, dict(P0["L"], TW=TW, Q=Q_, pole=po))
    print("WRIST still", round(M._bend(leo, "L", T @ P0["L"]["TW"], P0["L"]["Q"], P0["L"]["pole"])), "lips", round(best[1]), "turn", best[2], "hand from cup", [round(v, 2) for v in (T @ best[3]["TW"] - CL.translation)]); low = P0; hd_ = P["head"]; P = dict(P0, L=best[3], head=hd_); forget(leo); a = M.actor(leo); Hs = Matrix.LocRotScale(T @ low["L"]["TW"], M.rot(T).to_quaternion() @ low["L"]["Q"], None); Cp = V(*CUPAT); Hp = Matrix.Translation(Cp - C.translation) @ Hs; q0 = dict(low["L"], TW=T.inverted() @ Hp.translation); q0["pole"] = M.best_pole(leo, "L", q0["TW"], q0["Q"]); print("WRIST pour", round(M._bend(leo, "L", Hp.translation, q0["Q"], q0["pole"]))); M.pose_to(leo, dict(low, L=dict(W=Hp.translation, Q=M.rot(Hp).to_quaternion(), pole=q0["pole"], kind=q0["kind"])), -1, sides="L"); M.take(leo, cup, -1, P); T = M.wm(leo.torso); w = dict(a.hands["R"][0][1]); 
    # the teapot: led by its own path (tilt and place of the spout), the right hand holds the handle all the way until it stands
    pot = X["pot"]; k_ = pot.scale.x; tip = V(-1.13, 0, 1.06) * k_; ph, stop, sd = b["pour"], b["stop"], b["set_down"]; E = V(*POTAT); up_ = Cp + V(.06, 0, .88)
    def pot_at(t):
        th = -rad(17 + 12 * sm((t + .05) / (ph + .05)) - 23 * sm((t - stop + .10) / .38) - 6 * sm((t - stop - .1) / .45)); R_ = Matrix.Rotation(th, 4, "Y"); o = up_ + V(0, 0, .20 * (1 - sm((t + .05) / (ph + .05)))) - R_ @ tip; u = sm((t - stop - .14) / (sd - stop - .14)); o = o.lerp(E, u) + V(.10, -.14, .24) * math.sin(math.pi * u) + V(.26, -.10, 0) * sm((t - stop + .04) / .18) * (1 - u) + V(0, 0, .25) * sm((t - stop + .08) / .20) * (1 - u); return Matrix.Translation(o) @ R_
    hp = V(1.18, 0, .64) * k_; fw = V(*FWD).normalized(); G_ = Matrix.LocRotScale(hp - fw * GRIP, M.handq(fw, (1, 0, UPZ)), None); po = V(.75, .25, -.6)
    def hold_pot(t): H = pot_at(t) @ G_; return H.translation, M.rot(H).to_quaternion()
    a.hands["R"][0] = (-1e9, dict(fn=hold_pot, pole=po, kind="cup"), 1e-6, "smooth"); wo = hold_pot(sd + .1); a.to("R", sd + .08, dict(W=wo[0], Q=wo[1], pole=po, kind="arch"), .17, "smooth", (0, 0, 0)); a.to("R", sd + .25, dict(W=wo[0] + V(*O2.get("let", (.50, .10, .06))), Q=wo[1], pole=po, kind="arch"), .22, "smooth", (0, 0, 0))      # opens round the handle first, then leaves sideways; a.to("R", sd + .47, dict(w, W=w["W"] + V(*RESTD), pole=po), .45, "smooth")
    for f in range(1, N + 1): m_ = pot_at((f - 1) / FPS); key(pot, "location", f, m_.translation); key(pot, "rotation_euler", f, m_.to_euler("XYZ"))
    linear(pot); X["pot_at"] = pot_at; M.move(leo, "lean", -1, -3, .001); M.move(leo, "lean", stop + .1, 6, .45); M.move(leo, "lean", sd + .15, 0, .5); print("REACH R", [(round(t, 2), round((hold_pot(t)[0] - leo.arms["R"].matrix_world.translation).length, 2)) for t in (0, ph, stop, 1.5, sd)], "arm", round(leo.L1 + leo.L2, 2))
    tea = K.lathe("tea_stream", [(0, 0), (.040, 0), (.034, -.5), (.030, -1), (0, -1)], FS.pmat("k3_tea", "#7A3512", .18, .1, spec=.5), None, n=24); liq = next(o for o in cup.children_recursive if "_liq" in o.name); z1 = liq.location.z
    for f in range(1, N + 1):
        t = (f - 1) / FPS; m_ = pot_at(t); top = pot_at(min(t, stop)) @ tip + V(.0, 0, -.08); bot = Cp.z + .30; h_ = top.z - bot; head_, tail = (t - ph + .06) / .13, (t - stop) / .11; on = head_ > 0 and tail < 1; a0_, a1_ = max(0, min(1, tail)) ** 2, max(0, min(1, head_)) ** 2
        tea.location = V(top.x, top.y, top.z - h_ * a0_); wv = 1 + .10 * math.sin(31 * t); tea.scale = (wv, wv, max(.001, h_ * (a1_ - a0_))); [tea.keyframe_insert(p_, frame=f) for p_ in ("location", "scale")]; tea.hide_render = tea.hide_viewport = not on; [tea.keyframe_insert(p_, frame=f) for p_ in ("hide_render", "hide_viewport")]
        u = sm((t - ph) / (stop - ph)); key(liq, "location", f, (0, 0, z1 - .20 * (1 - u))); key(liq, "scale", f, (.86 + .14 * u, .86 + .14 * u, 1))
    for o in (tea, liq): [setattr(k, "interpolation", "CONSTANT" if "hide" in c_.data_path else "LINEAR") for c_ in EP_curves(o) for k in c_.keyframe_points]
    for t_ in (0., lips): pp = low["L"] if t_ == 0 else P["L"]; print("WRIST", t_, round(M._bend(leo, "L", T @ pp["TW"], pp["Q"], pp["pole"])))
    M.idle(leo, .9, blinks=False); M.expr(leo, "deadpan"); M.sip(leo, max(sd - .05, lips - .95), lips, dn, P, "L", dict(low["L"], TW=low["L"]["TW"] + V(0, 0, .075)), tilt=9., dur=.66); [k[1].update(arc=V(*q)) for k, q in zip(a.hands["L"][1:], ((-.66, -.05, .42), (-.52, .05, .30)))];      # hand and cup swing round the spout
    y, p = P["head"]; h0 = [math.degrees(v) for v in leo.head.rotation_euler]
    M.look(leo, cup, -1, .1, .7); M.move(leo, "yaw", lips - .75, y - h0[2], .75); M.look(leo, (h0[2], 6), lips - .8, .5, 1.); M.blink(leo, 1.35); M.expr(leo, "sipping_closed", lips - .25, .2); M.expr(leo, "cough", dn + .08, .14); M.move(leo, "yaw", dn, 0, .4)
    for i, (t, k) in enumerate(((co, 1.), (co + .42, .8), (co + .95, .55))): a.adds += [("lean", t, t + .40, lambda u, k=k: 9 * k * (sm(u / .36) * sm((1 - u) / .62))), ("pitch", t, t + .40, lambda u, k=k: 9 * k * (sm(u / .38) * sm((1 - u) / .6))), ("z", t, t + .40, lambda u, k=k: -.05 * k * math.sin(math.pi * u) ** 2)]; M.blink(leo, t, t + .125)
    pop = b.get("pop", 4.35); M.look(leo, "camera", pop - .1, .22, .9); M.expr(leo, "amazed", pop, .08); a.adds += [("z", pop, pop + .5, lambda u: .09 * math.sin(math.pi * u) ** 2), ("lean", pop, 99, lambda u: -4 * sm(u * (99 - pop) / .25))]; M.look(leo, cup, pop + 1.45, .35, .8)
    if X.get("stream"): pass
    def after():
        sc = bpy.context.scene; W = []
        for f in range(1, N + 1): sc.frame_set(f); W.append(M.wm(cup) @ V(0, 0, .46))
        body = [o for o in pot.children_recursive if o.type == "MESH" and not o.name.endswith("_h")]; every = range(1, N + 1); print("CUTS cup/pot", cuts([cup], [pot], every), "handL/pot", cuts([leo.props["handL"]], [pot], every), "handR/pot body", cuts([leo.props["handR"]], body, every), "head/pot", cuts([leo.head], [pot], range(1, 60)))
        zc = 2.165; low_ = lambda R_: min(float(np.concatenate([A._co(o)[0] for o in A.meshes(q)])[:, 2].min()) for q in R_); L_ = []
        for f in range(1, 110, 3): sc.frame_set(f); L_.append((f, [round(low_([q]) - zc, 3) for q in (pot, cup, leo.props["handL"], leo.props["handR"])]))
        print("CUTS above counter pot/cup/L/R", [x for x in L_ if min(x[1]) < .0], "lowest", [min(x[1][i] for x in L_) for i in range(4)])
        rs = random.Random(9); up0 = lips - .95; B = [(ph + .40, up0 - ph - .42, .25, .55, .18)]; t = b["down"] + .75      # the little ones are gone before he lifts the cup; new ones only when it stands still again
        while t < N / FPS - .2: B += [(t, rs.uniform(1.5, 1.9), O2.get("dx", .22), .8, .85, O2.get("left", .80) * sm((t - 3.6) / .5) + .55 * sm((t - 4.7) / .5))]; t += rs.uniform(.24, .38)
        steam(X, N, lambda t: W[min(N - 1, max(0, round(t * FPS)))], B, (b["puff"], b["puff"] + 2.0), face, front=O2.get("front", ((-.80, -2.4, .35), (-.10, -2.0, .35), (3.3, -1.3, 2.5))), cup=lambda t: W[min(N - 1, max(0, round(t * FPS)))])
    def after2():
        st = [o for o in bpy.data.objects if o.name.startswith("stm")]; bad = {}
        for nm, g in (("handL", leo.props["handL"]), ("handR", leo.props["handR"]), ("head", leo.head), ("pot", pot), ("arms", leo.torso)): bad[nm] = cuts(st, [g], range(1, N + 1))
        print("CUTS steam against", bad); near = {}
        for f in range(130, N + 1, 2):      # nearest the steam gets to the face: world gap in units, and gap on the picture in px of 1080
            bpy.context.scene.frame_set(f); hb = EP.pbox([leo.head]); hp = [leo.head.matrix_world @ V(*c_) for o in [next(o for o in leo.head.children_recursive if o.name.endswith("_headm"))] for c_ in o.bound_box]; x0 = min(q.x for q in hp); on = [o for o in st if not o.hide_render]
            if on: near[f] = (round(x0 - max((o.matrix_world @ V(*c_)).x for o in on for c_ in o.bound_box), 2), int(hb[0] - max(EP.pbox([o])[2] for o in on)))
        print("CUTS steam left of the head (units, px)", near); print("CUTS handR/handle", cuts([leo.props["handR"]], [o for o in pot.children_recursive if o.name.endswith("_h")], range(1, 90)))
        from mathutils.bvhtree import BVHTree
        hd = next(o for o in pot.children_recursive if o.name.endswith("_h")); dp = []
        for f in range(36, 70):      # how deep the handle is inside the hand, units (the grip itself: about .07)
            bpy.context.scene.frame_set(f); o = next(o for o in leo.hands["R"].values() if not o.hide_render); m_ = o.matrix_world; T_ = BVHTree.FromPolygons([m_ @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); d = 0
            for v in hd.data.vertices:
                p = hd.matrix_world @ v.co; q, n, _, _ = T_.find_nearest(p, .25)
                if q is not None and (p - q).dot(n) < 0: d = max(d, (p - q).length)
            dp.append((f, round(d, 2), o.name.replace("TEEN_", "")))
        print("CUTS handle inside hand", dp)
    FACES.append(after); FACES.append(after2); return X, dict(pour=[ph], pour_stop=[stop], pot_down=[sd], sip=[lips], cough=[co, co + .42, co + .95], eyes=[pop]), slow(X, N, (0, .0, 0), (.0, .55, -.05))


def clip2s(c, b, N):
    """seen from inside the shelf over the sink: the pot with its label in front, his eyes behind it, the hand on the handle lifts it off"""
    X, S = EP.run("2", save=False); leo, pot, cup = X["leo"], X["pot"], X["cup"]; forget(leo); loose(cup); [setattr(o, q, True) for g in (cup, X["puff"]) for o in g.children_recursive for q in ("hide_render", "hide_viewport")]
    O = json.loads(os.environ.get("P2S", "{}")); z0 = O.get("z", 3.32); P0 = V(*O.get("at", (-36.66, -.08)), z0 + .001); yaw = rad(O.get("yaw", 8)); k_ = pot.scale.x; st = next(o for o in bpy.data.objects if o.name.startswith("k2_shelf")).data.materials[0]; g = pot.parent
    K3.block("sh_top", (4.6, 1.15, .09), (-37.4, .02, z0 - .045), st, None, .02)
    for i, x in enumerate((-39.15, -39.15, -39.15, -35.35, -35.35)): E_ = K.get("bowl_stack") if False else None; FS.E.cyl(f"sh_b{i}", .27, .12, (x, .02, z0 + .07 + (i % 3) * .13), FS.pmat("k2_bowl", "#D6D0C4", .4, .3), None, seg=40, bevel=.035) if hasattr(FS, "E") else None
    def pot_at(t):
        u = sm((t - b["lift"]) / (N / FPS - b["lift"] + .15)); return Matrix.Translation(P0 + V(.02 * u, -.04 * u, .25 * u)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(rad(-7 * math.sin(math.pi * min(1, u * 1.1))), 4, "Y")
    hp = V(1.18, 0, .64) * k_; fw = V(-.10, -1, 0).normalized(); fl = Matrix.Rotation(-yaw, 3, "Z") @ fw; G_ = Matrix.LocRotScale(hp - fl * GRIP, M.handq(fl, tuple(Matrix.Rotation(-yaw, 3, "Z") @ V(1, 0, 0))), None)
    LH = dict(W=V(*O.get("lw", (-38.42, .42)), z0 + O.get("lh", .345)), Q=M.handq(V(.12, -1, 0), (0, 0, 1)), pole=V(-.75, .25, -.6), kind="flat")
    a = M.actor(leo); fn = lambda G: (lambda t: (lambda H: (H.translation, M.rot(H).to_quaternion()))(pot_at(t) @ G)); a.hands["R"][0] = (-1e9, dict(fn=fn(G_), pole=V(.75, .25, -.6), kind="cup"), 1e-6, "smooth"); a.hands["L"][0] = (-1e9, LH, 1e-6, "smooth")
    print("REACH", [(q, [round((fn(G)(t)[0] - leo.arms[q].matrix_world.translation).length, 2) for t in (0, .8)]) for q, G in (("R", G_),)], round((LH["W"] - leo.arms["L"].matrix_world.translation).length, 2))
    M.idle(leo, .5, blinks=False); M.expr(leo, "worried" if "worried" in M.EX else "deadpan"); M.move(leo, "lean", -1, 3, .001); M.move(leo, "twist", -1, O.get("tw", -18), .001); M.look(leo, pot, -1, .1, O.get("hl", .25)); M.move(leo, "z", -1, .28, .001); M.move(leo, "z", b["lift"], .33, .6)
    for f in range(1, N + 1): m_ = pot_at((f - 1) / FPS); key(pot, "location", f, m_.translation); key(pot, "rotation_euler", f, m_.to_euler("XYZ"))
    linear(pot); X["cam"].location = V(*O.get("cam", (-37.24, -5.6, 4.02))); X["tgt"].location = V(*O.get("tgt", (-36.99, .3, 3.95))); X["cam"].data.lens = O.get("lens", 43); X["focus"].location = P0 + V(0, -.5, .5); X["cam"].data.dof.aperture_fstop = 2.0
    def after(): ev = range(1, N + 1); print("CUTS L/pot", cuts([leo.props["handL"]], [pot], ev), "R/pot body", cuts([leo.props["handR"]], [o for o in pot.children_recursive if o.type == "MESH" and not o.name.endswith("_h")], ev), "head/pot", cuts([leo.head], [pot], ev), "hands/shelf", cuts([leo.props["handL"], leo.props["handR"]], [bpy.data.objects["sh_top"]], ev), "low L over shelf", round(min((o.matrix_world @ v.co).z for o in leo.props["handL"].children_recursive if o.type == "MESH" and not o.hide_render for v in o.data.vertices) - z0, 3), "R shoulder", leo.arms["R"].matrix_world.translation[:])
    FACES.append(after); return X, dict(clink=[b["lift"]]), slow(X, N, (0, 0, 0), (.0, .10, .04))


def clip3(c, b, N):
    """slow floating pan past lantern planets that turn; huge eyes stare into nothing, then the look sinks down to the Crab Rangoon"""
    X, S = EP.run("3", save=False); leo = X["leo"]; hr = state(leo)[2]; forget(leo); leo.head.rotation_euler = (0, 0, 0); A.upd(); a = M.actor(leo); M.idle(leo, 1.2, blinks=False); M.expr(leo, "amazed"); M.look(leo, (10, -6), -1, .1, 1.); M.look(leo, (-9, -3), .5, 2.4, 1.); d = b["look_down"]; M.look(leo, (0, 0), d - .35, .5, 1.); M.look(leo, (hr[2], hr[0] / .8), d + .1, .7, 1.); M.expr(leo, "amazed_down", d + .12, .16)
    a.adds += [("roll", 0, 99, lambda u: 3.0 * math.sin(6.283 * u * 99 / 5.2) * (1 - .6 * sm((u * 99 - d) / 1.))), ("lean", d + .9, 99, lambda u: 5 * sm(u * (99 - d - .9) / 2.2))]
    P = X["planets"]; Q = [(o, o.location.copy(), o.rotation_euler.copy()) for o in P]; W = [(o, o.location.copy(), o.scale.x) for o in X["stars"]]
    big = [o for o in P if o.name.startswith("planet")]; mate = {o.name: min(big, key=lambda q: (q.location - o.location).length) for o in P}
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        for o, l, r in Q:
            i = big.index(mate[o.name]); u = V(.06 * math.sin(.7 * t + 2 * i), 0, .09 * math.sin(.9 * t + 1.7 * i)); key(o, "location", f, l + u)
            if o in big: key(o, "rotation_mode", f, "XYZ") if False else None; qn = r.to_quaternion() @ Quaternion((0, 0, 1), rad((26, -34, 30, -22)[i % 4]) * t); o.rotation_mode = "QUATERNION"; key(o, "rotation_quaternion", f, qn)
        for i, (o, l, s) in enumerate(W): key(o, "location", f, l + V(.10 * math.sin(.35 * t + i), 0, .05 * t + .05 * math.sin(.6 * t + 2 * i))); key(o, "scale", f, (s * (1 + .35 * math.sin(1.9 * t + 1.3 * i)),) * 3)
    [linear(o) for o, *_ in [*Q, *W]]
    def after():
        for f in (1, N // 2, N): bpy.context.scene.frame_set(f); print("f", f, "PINK RING px", [int(v) for v in EP.pbox([o for o in P if o.name.startswith("ring") or "ring" in o.name.lower()][-1:])], "PENNANT", [int(v) for v in EP.pbox([next(o for o in bpy.data.objects if o.name.lower().startswith("pennant"))])])
    FACES.append(after); return X, {}, slow(X, N, (-.60, .10, .14), (.75, .55, -.10), ((-.16, 0, .06), (.10, 0, -.10)))


def clip5(c, b, N):
    """200 words a minute in blue fire while equations and Shakespeare circle over his head; Grandpa shakes the upside-down pot, looks into it and understands nothing"""
    X, S = EP.run("5", save=False); leo, gp, pot, cam = X["leo"], X["gp"], X["pot"], X["cam"]; D = N / FPS; forget(leo); a = M.actor(leo); B = keys(leo, [(.05, 2.55), (2.72, 5.05), (5.2, b["bleep"] + .45), (b["bleep"] + .75, D)], hz=11, lift=.13)
    for q in "LR": a.hands[q][0] = (-1e9, B[q], 1e-6, "smooth")
    h0 = state(leo)[2]; M.idle(leo, 1.1, blinks=False); M.expr(leo, "godmode"); M.blink(leo, 2.6, 5.1); a.adds += [("roll", 0, D, lambda u: 2.6 * math.sin(6.283 * 1.15 * u * D)), ("z", 0, D, lambda u: .018 * abs(math.sin(6.283 * 1.15 * u * D))), ("yaw", 0, D, lambda u: 5 * math.sin(6.283 * .42 * u * D)), ("pitch", b["bleep"] - .1, b["bleep"] + .9, lambda u: -9 * sm(u / .2) * sm((1 - u) / .4)), ("lean", b["bleep"] - .1, b["bleep"] + .9, lambda u: -5 * sm(u / .2) * sm((1 - u) / .4))]
    M.CAST.pop(id(gp), None); hg = state(gp)[2]; [setattr(o, q, True) for o in pot.children_recursive if o.name.rsplit("_", 1)[-1][:1] in "lk" and o.type == "MESH" and o.parent.name.endswith("_lid") for q in ("hide_render", "hide_viewport")]      # empty and open: no lid, a dark inside
    K.lathe("pot_in", [(.0, .0), (.44, .0)], FS.pmat("k3_potin", "#120A06", .9, 0), pot, n=64).location = (0, 0, 1.045); A.upd(); loose(pot); ag = M.actor(gp); s = min("LR", key=lambda q: (M.wm(gp.props["hand" + q]).translation - pot.matrix_world.translation).length); P = M.study(gp, lambda: None, [pot]); g = b["gp_look"]
    TL = float(os.environ.get("TL", 78)); shake = lambda x: sum(math.sin(6.283 * 3.2 * (x - t0)) * sm((x - t0) / .12) * sm((t0 + e - x) / .2) for t0, e in ((.9, 1.1), (g + 2.6, .8)) if t0 < x < t0 + e); lift = lambda x: sm((x - g) / .6) * sm((g + 2.2 - x) / .5)
    P[s] = dict(P[s], off=lambda x: (V(0, float(os.environ.get("TY", 0)) * lift(x), .075 * shake(x) + float(os.environ.get("TZ", .32)) * lift(x)), 6 * shake(x) + TL * lift(x))); M.pose_to(gp, P, -1, sides=s); M.take(gp, pot, -1, P); M.idle(gp, .8, blinks=False); M.expr(gp, "worried"); M.look(gp, pot, -1, .1, .8); M.look(gp, leo, 2.2, .45, .9); M.look(gp, pot, g - .05, .4, 1.); M.move(gp, "roll", g, 9, .5); M.move(gp, "lean", g, 9, .6); M.move(gp, "pitch", g, 7, .5); M.move(gp, "pitch", g + 2.0, 0, .5); M.move(gp, "roll", g + 2.0, -5, .5); M.move(gp, "lean", g + 2.0, 0, .6); M.look(gp, leo, g + 3.5, .4, .9); M.look(gp, pot, g + 5.1, .4, .9); M.blink(gp, .6, 2.25, g + 1.4, g + 3.6, g + 5.0)
    F = [(o, o.scale.copy(), o.rotation_euler.copy(), i) for i, o in enumerate(o for o in X["fire"].children_recursive if o.type == "MESH")]; Li = [o for o in X["fire"].children_recursive if o.type == "LIGHT"]
    for f in range(1, N + 1):
        t = (f - 1) / FPS; on = .35 + .65 * sm((t - b["fire"]) / .5)
        for o, sc_, r, i in F: k = i // 2; o.scale = (sc_.x * (1 + .10 * math.sin(11 * t + k)), sc_.y, sc_.z * on * (1 + .20 * math.sin(9.3 * t + 2.1 * k) + .12 * math.sin(17.1 * t + 3.7 * k))); o.rotation_euler = (r.x + .10 * math.sin(7.1 * t + k), r.y + .13 * math.sin(8.3 * t + 1.9 * k), r.z); o.keyframe_insert("scale", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        for i, l in enumerate(Li): l.data.energy = 40 * on * (1 + .16 * math.sin(13 * t + i) + .10 * math.sin(23 * t + 2 * i)); l.data.keyframe_insert("energy", frame=f)
    # six texts on a flat ring over his head: near side low and larger, far side high and smaller
    fly = slow(X, N, (.0, .0, 0), (.10, .35, -.03)); T_ = [("E = mc²", 175, 0.063), ("“To be, or not to be”", 391, 0.236), ("π ≈ 3.14159", 234, 0.409), ("“All the world’s a stage”", 430, 0.618), ("a² + b² = c²", 229, 0.809), ("F = ma", 165, 0.939)]      # width in the picture and place on the ring (searched so that no two ever touch)
    [setattr(o, "hide_render", True) for o in X["words"]]; TX = dict((q[0], q) for q in K3.TEXTS); W = []; gold, cy = X["mats"]; per = 9.0
    from bpy_extras.object_utils import world_to_camera_view as WV; ride(X, N, fly); sc = bpy.context.scene; sc.frame_set(1)
    for i, (tx, *_) in enumerate(T_): t, fo, s0 = TX[tx]; o = K3.words3d(f"spin{i}", t, fo, 1., gold if "“" in t else cy, None); o.scale = (1, 1, .25); wd = o.dimensions.x; W.append((o, s0 * 1.2, wd))
    wpx = [q[1] for q in T_]; pos = [q[2] for q in T_]
    box = {}
    for f in range(1, N + 1):
        sc.frame_set(f); t = (f - 1) / FPS; Q = cam.matrix_world.to_quaternion(); O = cam.matrix_world.translation.copy()
        for i, (o, s_, wd) in enumerate(W):
            th = 6.283 * (pos[i] + t / per) + .9; near = (1 + math.sin(th)) / 2; ap = sm((t - b["words"] - .16 * i) / .35); y_ = 531 + 125 * math.sin(th); k_ = 0.68 + 0.22 * near; x_ = 540 + (540 - 70 - wpx[i] * k_ / 2) * math.cos(th); dz = (EP.at_px(x_, y_, 1.) - O).z if False else None
            F_ = cam.data.view_frame(scene=sc); xs, ys, d_ = [q.x for q in F_], [q.y for q in F_], F_[0].z; v = V(min(xs) + (max(xs) - min(xs)) * x_ / 1080, max(ys) - (max(ys) - min(ys)) * y_ / 1920, d_) / abs(d_); dr = Q @ v; ds = min(8.6, (6.0 - O.z) / max(dr.z, .01)) - .25 * near; o.location = O + dr * ds; z_ = s_ * k_ * ds / 8.6 * (ap + .18 * math.sin(math.pi * ap)); o.scale = (max(z_, .001), max(z_, .001), max(z_ * .25, .001)); o.rotation_euler = (Q @ Quaternion((0, 0, 1), rad(-7 * math.cos(th)))).to_euler("XYZ", o.rotation_euler); [o.keyframe_insert(p, frame=f) for p in ("location", "scale", "rotation_euler")]; h = ap < .01; o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f); u_ = 210 * s_ * k_ / 1.2 * 0 + wpx[i] * k_ / 2; hh = 30 * k_ * s_ / .3; box[(f, i)] = (x_ - u_, y_ - hh, x_ + u_, y_ + hh) if ap > .5 else None
    for o, *_ in W:
        for c_ in EP_curves(o): [setattr(k, "interpolation", "CONSTANT" if "hide" in c_.data_path else "LINEAR") for k in c_.keyframe_points]
    def after():
        bad = {}
        for f in range(1, N + 1):
            sc.frame_set(f); R = [EP.pbox([o]) if not o.hide_render else None for o, *_ in W]
            for i, r in enumerate(R):
                if r and (r[0] < 65 or r[2] > 1015 or r[1] < 385): bad.setdefault("edge", []).append((f, i, [int(v) for v in r]))
                for j in range(i): q = R[j]; r and q and r[0] < q[2] and r[2] > q[0] and r[1] < q[3] and r[3] > q[1] and bad.setdefault("cross", []).append((f, i, j))
        print("CUTS WORDS every frame", {k: (len(v), v[:7]) for k, v in bad.items()}); hb = EP.pbox([gp.head]); lb = EP.pbox([leo.head]); print("HEADS", [int(v) for v in lb], [int(v) for v in hb])
    FACES.append(after); return X, dict(fire=[b["fire"]], bleep=[b["bleep"]]), None


def clip7(c, b, N):
    """sleeps sitting up with the soy packet on his cheek; the rooster; rubs one eye; opens the laptop, sure of a masterpiece"""
    X, S = EP.run("7", save=False); leo, lap = X["leo"], X["lap"]; _, tr, hr = state(leo); lid = next(o for o in lap.children_recursive if o.name.endswith("_lid")); w, r_, o_ = b["wake"], b["rub"], b["open"]; zt = lap.matrix_world.translation.z - .003
    forget(leo); H_ = world_hands(leo); P = M.study(leo, lambda: None); K3.shut(lap, .42); A.upd(); LI = lid.matrix_world.inverted(); loc = LI @ H_["L"]["W"]; q42 = lid.matrix_world.to_quaternion(); lidk = lambda t: 1. - .58 * sm((t - o_) / .55) - .42 * sm((t - o_ - .35) / .75)
    def lid_at(t): K3.shut(lap, lidk(t)); return lid.parent.matrix_world @ lid.matrix_basis if lid.parent else lid.matrix_basis
    BL = K3.shut(lap, 0.); T_ = M.study(leo, lambda: A.pose(leo, "typing", table=X["lap"].parent, prop=None) if False else None); K3.shut(lap, .42); hs = {}
    # hand materials: the raised hand gets a slightly darker skin (review: .83 -> .79)
    for o in leo.hands["R"].values():
        for i, m in enumerate(o.data.materials):
            if m and "skin" in m.name:
                k = bpy.data.materials.get("skin_hand7") or m.copy(); k.name = "skin_hand7"; o.data.materials[i] = k
                if not k.get("done"):
                    k["done"] = 1; N_, L_ = k.node_tree.nodes, k.node_tree.links; p = next(n for n in N_ if n.type == "BSDF_PRINCIPLED"); I = p.inputs["Base Color"]; g = N_.new("ShaderNodeMixRGB"); g.blend_type = "MULTIPLY"; g.inputs[0].default_value = 1; g.inputs[2].default_value = (.93, .925, .92, 1); src = I.links[0].from_socket if I.links else None; L_.new(src, g.inputs[1]) if src else setattr(g.inputs[1], "default_value", I.default_value); L_.new(g.outputs[0], I)
    a = M.actor(leo); eye = dict(P["R"]); c0 = lambda t: sm((t - r_ - .35) / .2) * sm((r_ + 1.75 - t) / .25); eye["off"] = lambda x: (V(.055 * math.cos(6.283 * 1.9 * x), 0, .05 * math.sin(6.283 * 1.9 * x)) * c0(x), 7 * math.sin(6.283 * 1.9 * x) * c0(x))
    m = A.M(leo); keep = [(o, o.matrix_basis.copy()) for o in (leo.torso, leo.head, *leo.arms.values(), *leo.elbows.values(), *leo.props.values()) if hasattr(o, "matrix_basis")]; vis = {o: o.hide_render for q in "LR" for o in leo.hands[q].values()}
    A.rest_on(leo, "R", (m.px * 1.15, -(m.fr + .60 * m.L), 0), zt, fwd=(-.35, -1, 0)); A.upd(); down = world_hands(leo)["R"]
    [setattr(o, "matrix_basis", q) for o, q in keep]; [(setattr(o, "hide_render", h), setattr(o, "hide_viewport", h)) for o, h in vis.items()]; A.upd()
    a.hands["R"][0] = (-1e9, down, 1e-6, "smooth"); a.to("R", r_, eye, .42, "smooth", (0, -.10, .12)); a.to("R", r_ + 1.85, down, .50, "smooth", (0, -.12, .10))
    ty = b.get("hands", o_ + 1.35); W0, Q0 = H_["L"]["W"], H_["L"]["Q"]
    def left(t):
        M_ = lid_at(t); W = M_ @ loc; W = V(W.x, W.y, max(W.z, zt + .30)); W.y = max(W.y, W0.y - .55); return W, Q0
    a.hands["L"][0] = (-1e9, dict(fn=left, pole=H_["L"]["pole"], kind=H_["L"]["kind"]), 1e-6, "smooth")
    b0 = left(0.)[0] + V(-.34, .20, .003); a.to("L", o_ + 1.0, dict(W=b0, Q=Q0, pole=H_["L"]["pole"], kind=H_["L"]["kind"]), .45, "smooth", (-.10, -.05, .04))      # lets go of the lid, hand beside the laptop
    M.move(leo, "lean", -1, 17, .001); M.move(leo, "pitch", -1, 20, .001); M.move(leo, "roll", -1, -7, .001); M.move(leo, "z", -1, -.05, .001); [M.move(leo, ch, w, 0, .75, "settle") for ch in ("lean", "pitch", "z")]; M.move(leo, "roll", w + .1, 0, .8)
    M.idle(leo, 1., blinks=False); M.expr(leo, "out_cold"); M.expr(leo, "exhausted", w + .25, .16); M.blink(leo, w + .75, r_ + .3, r_ + .95, r_ + 1.95); a.adds.append(("roll", r_ + .3, r_ + 1.8, lambda u: 3 * math.sin(6.283 * 2.8 * u) * math.sin(math.pi * u))); h = (hr[2], hr[0] / .8); M.look(leo, h, -1, .1, 1.); M.look(leo, lap.matrix_world.translation + V(0, .35, .6), o_ - .35, .4, .85); pr = o_ + 1.05; M.expr(leo, "proud", pr, .25); M.move(leo, "lean", pr, 6, .7); M.move(leo, "z", pr, .05, .5); M.react(leo, "nod", pr + .6, .6); M.blink(leo, pr + 1.2)
    for f in range(1, N + 1): K3.shut(lap, lidk((f - 1) / FPS)); lid.keyframe_insert("rotation_euler", frame=f)
    linear(lid); return X, dict(rooster=[0.], hinge=[o_]), slow(X, N, (-.05, -.12, .03), (.05, .30, -.03))


def clip7r(c, b, N):
    """sleeps sitting up with the soy packet on his cheek; the rooster; rubs one eye; opens the laptop, sure of a masterpiece"""
    X, S = EP.run("7", save=False); leo, lap = X["leo"], X["lap"]; _, tr, hr = state(leo); lid = next(o for o in lap.children_recursive if o.name.endswith("_lid")); w, r_, o_ = b["wake"], b["rub"], b["open"]; zt = lap.matrix_world.translation.z - .003
    forget(leo); H_ = world_hands(leo); P = M.study(leo, lambda: None); K3.shut(lap, .42); A.upd(); LI = lid.matrix_world.inverted(); loc = LI @ H_["L"]["W"]; q42 = lid.matrix_world.to_quaternion(); lidk = lambda t: 1. - .58 * sm((t - o_) / .55) - .42 * sm((t - o_ - .35) / .75)
    def lid_at(t): K3.shut(lap, lidk(t)); return lid.parent.matrix_world @ lid.matrix_basis if lid.parent else lid.matrix_basis
    BL = K3.shut(lap, 0.); T_ = M.study(leo, lambda: A.pose(leo, "typing", table=X["lap"].parent, prop=None) if False else None); K3.shut(lap, .42); hs = {}
    # hand materials: the raised hand gets a slightly darker skin (review: .83 -> .79)
    for o in leo.hands["R"].values():
        for i, m in enumerate(o.data.materials):
            if m and "skin" in m.name:
                k = bpy.data.materials.get("skin_hand7") or m.copy(); k.name = "skin_hand7"; o.data.materials[i] = k
                if not k.get("done"):
                    k["done"] = 1; N_, L_ = k.node_tree.nodes, k.node_tree.links; p = next(n for n in N_ if n.type == "BSDF_PRINCIPLED"); I = p.inputs["Base Color"]; g = N_.new("ShaderNodeMixRGB"); g.blend_type = "MULTIPLY"; g.inputs[0].default_value = 1; g.inputs[2].default_value = (.93, .925, .92, 1); src = I.links[0].from_socket if I.links else None; L_.new(src, g.inputs[1]) if src else setattr(g.inputs[1], "default_value", I.default_value); L_.new(g.outputs[0], I)
    a = M.actor(leo); eye = dict(P["R"]); c0 = lambda t: sm((t - r_ - .35) / .2) * sm((r_ + 1.75 - t) / .25); eye["off"] = lambda x: (V(.055 * math.cos(6.283 * 1.9 * x), 0, .05 * math.sin(6.283 * 1.9 * x)) * c0(x), 7 * math.sin(6.283 * 1.9 * x) * c0(x))
    m = A.M(leo); keep = [(o, o.matrix_basis.copy()) for o in (leo.torso, leo.head, *leo.arms.values(), *leo.elbows.values(), *leo.props.values()) if hasattr(o, "matrix_basis")]; vis = {o: o.hide_render for q in "LR" for o in leo.hands[q].values()}
    A.rest_on(leo, "R", (m.px * 1.15, -(m.fr + .60 * m.L), 0), zt, fwd=(-.35, -1, 0)); A.upd(); down = world_hands(leo)["R"]
    [setattr(o, "matrix_basis", q) for o, q in keep]; [(setattr(o, "hide_render", h), setattr(o, "hide_viewport", h)) for o, h in vis.items()]; A.upd()
    from mathutils.bvhtree import BVHTree
    def loc_mesh(roots, inv):
        V_, F_ = [], []
        for o in roots:
            if o.type == "MESH" and not o.hide_render: n = len(V_); q_ = inv @ o.matrix_world; V_ += [q_ @ v.co for v in o.data.vertices]; F_ += [tuple(x + n for x in p.vertices) for p in o.data.polygons]
        return V_, F_
    HM = Matrix.LocRotScale(H_["L"]["W"], H_["L"]["Q"], None); HV, HF = loc_mesh(leo.props["handL"].children_recursive, M.wm(leo.props["handL"]).inverted()); HR, HRF = loc_mesh(leo.props["handR"].children_recursive, M.wm(leo.props["handR"]).inverted()); LV, LF = loc_mesh([o for o in lap.children_recursive if o.type == "MESH"], Matrix()); LX = M.wm(lap).to_3x3().col[0].normalized(); sg = 1 if (H_["L"]["W"] - M.wm(lap).translation).dot(LX) > 0 else -1; print("REACH hand mesh", len(HV), len(HR), "side", sg)
    def lap_tree(k): K3.shut(lap, k); A.upd(); return BVHTree.FromPolygons(*loc_mesh([o for o in lap.children_recursive if o.type == "MESH"], Matrix()))
    def touch(T_, W, Q, V_, F_, side, gap=.004):
        """slides a hand sideways along the hinge line until it just touches the laptop"""
        lo, hi = -.5, .9
        for _ in range(16):
            q = (lo + hi) / 2; D_ = Matrix.LocRotScale(W + LX * side * q, Q, None); hit = bool(BVHTree.FromPolygons([D_ @ v for v in V_], F_).overlap(T_)); lo, hi = (q, hi) if hit else (lo, q)
        return W + LX * side * (hi + gap)
    QM = H_["L"]["Q"].to_matrix(); HC = sum(HV, V(0, 0, 0)) / len(HV); LOW = min((QM @ v).z for v in HV); EH = float(os.environ.get("EH", .66)); down = dict(down, W=down["W"] + V(0, 0, zt + .004 - min((down["Q"].to_matrix() @ v + down["W"]).z for v in HR)))
    ks = [i / 24 for i in range(25)]; tab = []
    for k in ks: T_ = lap_tree(k); W = M.wm(lid) @ V(sg * .8, 0, EH) - QM @ HC; q_ = W.z - (zt + .004 - LOW); W.z = zt + .004 - LOW + (q_ + math.sqrt(q_ * q_ + .004)) / 2; tab.append(touch(T_, W, H_["L"]["Q"], HV, HF, sg))
    down = dict(down, W=max((touch(lap_tree(k), down["W"] + V(0, .20, 0), down["Q"], HR, HRF, -sg, .035) for k in (1., .9, .8, .7, .6, .5, .42, .3)), key=lambda q: -sg * q.dot(LX))); K3.shut(lap, .42); A.upd(); print("REACH L by lid", [(round(k, 2), [round(v, 2) for v in q], round((q - leo.arms["L"].matrix_world.translation).length, 2)) for k, q in list(zip(ks, tab))[::3]], "arm", round(leo.L1 + leo.L2, 2))
    a.hands["R"][0] = (-1e9, down, 1e-6, "smooth"); a.to("R", r_, eye, .42, "smooth", (0, -.10, .12)); a.to("R", r_ + 1.72, down, .52, "smooth", tuple(-LX * sg * .34 + V(0, .05, .16)))
    ty = b.get("hands", o_ + 1.35); W0, Q0 = H_["L"]["W"], H_["L"]["Q"]
    def left(t):
        x = max(0., min(1., lidk(t))) * 24; n = min(23, int(x)); return tab[n].lerp(tab[n + 1], x - n) + LX * sg * .03 * (1 - sm((t - w) / .6)), Q0
    go = float(os.environ.get("GO", o_ + .72))
    a.hands["L"][0] = (-1e9, dict(fn=left, pole=LX * sg * .75 + V(0, .25, -.6), kind=H_["L"]["kind"]), 1e-6, "smooth")
    out = left(go)[0] + LX * sg * .22 + V(0, .10, -.05); b0 = touch(lap_tree(0.), V(W0.x, W0.y, zt + .004 - LOW), Q0, HV, HF, sg, .10); K3.shut(lap, .42); A.upd(); kw = dict(Q=Q0, pole=LX * sg * .75 + V(0, .25, -.6), kind=H_["L"]["kind"]); a.to("L", go, dict(kw, W=out), .20, "smooth", (0, 0, 0)); a.to("L", go + .18, dict(kw, W=b0), .42, "smooth", (0, 0, 0))      # opens his hand sideways, then down beside the laptop
    M.move(leo, "lean", -1, 17, .001); M.move(leo, "pitch", -1, 20, .001); M.move(leo, "roll", -1, -7, .001); M.move(leo, "z", -1, -.05, .001); [M.move(leo, ch, w, 0, .75, "settle") for ch in ("lean", "pitch", "z")]; M.move(leo, "roll", w + .1, 0, .8)
    M.idle(leo, 1., blinks=False); M.expr(leo, "out_cold"); M.expr(leo, "exhausted", w + .25, .16); M.blink(leo, w + .75, r_ + .3, r_ + .95, r_ + 1.95); a.adds.append(("roll", r_ + .3, r_ + 1.8, lambda u: 3 * math.sin(6.283 * 2.8 * u) * math.sin(math.pi * u))); h = (hr[2], hr[0] / .8); M.look(leo, h, -1, .1, 1.); M.look(leo, lap.matrix_world.translation + V(0, .35, .6), o_ - .35, .4, .85); pr = o_ + 1.05; M.expr(leo, "proud", pr, .25); M.move(leo, "lean", pr, 6, .7); M.move(leo, "z", pr, .05, .5); M.react(leo, "nod", pr + .6, .6); M.blink(leo, pr + 1.2)
    for f in range(1, N + 1): K3.shut(lap, lidk((f - 1) / FPS)); lid.keyframe_insert("rotation_euler", frame=f)
    linear(lid)
    def after():
        sc = bpy.context.scene; ov, ds = {}, []
        for f in range(1, N + 1):
            sc.frame_set(f); T_ = BVHTree.FromPolygons(*loc_mesh([o for o in lap.children_recursive if o.type == "MESH"], Matrix())); TL_ = BVHTree.FromPolygons(*loc_mesh([o for o in lid.children_recursive if o.type == "MESH"], Matrix())); r_ = []
            for q in "LR": V_, F_ = loc_mesh(leo.props["hand" + q].children_recursive, Matrix()); h_ = BVHTree.FromPolygons(V_, F_); r_.append(len(h_.overlap(T_))); r_.append(min([TL_.find_nearest(v)[3] for v in V_] + [h_.find_nearest(v)[3] for v in loc_mesh([o for o in lid.children_recursive if o.type == "MESH"], Matrix())[0]])); r_.append(min(v.z for v in V_) - zt)
            if r_[0] or r_[3]: ov[f] = (r_[0], r_[3])
            if 78 <= f <= 122: ds.append((f, round(r_[1], 3), round(r_[4], 3), round(min(r_[2], r_[5]), 3)))
        print("CUTS hands/laptop all frames", ov); print("CUTS distance (f, L-lid, R-lid, lowest hand over table)", ds)
    FACES.append(after); return X, dict(rooster=[0.], hinge=[o_]), slow(X, N, (-.05, -.12, .03), (.05, .30, -.03))


def lips(f, c, open_=1., wide=None):
    """mouth on the word times of cues.json: ESTIMATED until the recorded lines are there"""
    for l in c["lines"]:
        if l["who"] == f.cid and not l["vo"]:
            if l.get("wav"): M.talk(f, wav=l["wav"], text=l.get("say") or l["text"], t0=l["at"])      # the real recording: mouth shapes from the words, opening and closed lips from the sound
            else: M.talk(f, words=[tuple(q) for q in l["words"]], t0=0.)
            k = M.actor(f).talks[-1]; k.o = k.o * open_; print("LIPS", "recording" if l.get("wav") else "estimated", "from", round(k.start, 2), "to", round(k.end, 2), flush=True)
            if wide is not None: k.w = np.minimum(k.w, wide)
def word(c, w, n=0): return [q[1] for l in c["lines"] for q in l["words"] if q[0].lower().strip(",.?!") == w.lower()][n]
def keyed(o, path, vals, how="LINEAR"):
    """plain keys on an object or a light, one value per frame"""
    for f, v in enumerate(vals, 1): setattr(o, path, v); o.keyframe_insert(path, frame=f)
    ad = o.animation_data; [setattr(k, "interpolation", how) for c_ in EP_curves(o) if c_.data_path == path for k in c_.keyframe_points]
def low_over(f, z, frames): 
    sc = bpy.context.scene; out = []
    for q in frames: sc.frame_set(q); out.append((q, *[round(min((o.matrix_world @ v.co).z for o in f.props["hand" + s].children_recursive if o.type == "MESH" and not o.hide_render for v in o.data.vertices) - z, 3) for s in "LR"]))
    return out


def clip4(c, b, N):
    """stares at the last rangoon; lightning; both fingers shoot out at it; the speech of his life, given to a snack"""
    X, S = EP.run("4", save=False); leo, rg = X["leo"], X["rangoon"]; D = N / FPS; bm, pt, th = b["boom"], b["point"], b["thunder"]; zt = X["plate"].matrix_world.translation.z - .003
    forget(leo); H_ = world_hands(leo); h0 = state(leo)[2]; m_ = A.M(leo); keep = [(o, o.matrix_basis.copy()) for o in (leo.torso, leo.head, *leo.arms.values(), *leo.elbows.values(), *leo.props.values())]; vis = {o: o.hide_render for q in "LR" for o in leo.hands[q].values()}
    leo.torso.rotation_euler.x = rad(8); A.upd(); [A.rest_on(leo, q, (m_.px * 1.05, -(m_.fr + .62 * m_.L), 0), zt, fwd=(-.30, -1, 0)) for q in "LR"]; A.upd(); down = world_hands(leo)
    [setattr(o, "matrix_basis", q) for o, q in keep]; [(setattr(o, "hide_render", h), setattr(o, "hide_viewport", h)) for o, h in vis.items()]; A.upd()
    a = M.actor(leo); W = lambda w, n=0: word(c, w, n); dip = lambda t: math.sin(math.pi * max(0, min(1, (t - W("dipped") + .05) / .55))) ** 2; jab = lambda t: sum(math.exp(-max(0, t - x) / .10) * sm((t - x + .06) / .06) for x in (W("Crispy"), W("guarded"), W("outside")) if t > x - .06)
    for q, sx_ in (("R", 1), ("L", -1)):
        P_ = dict(H_[q]); o_ = V(P_["W"].x - rg.matrix_world.translation.x, 0, 0).normalized(); P_["off"] = lambda t, o_=o_: (V(-.05 * o_.x * jab(t), 0, -.10 * dip(t) + .012 * math.sin(6.283 * .5 * t)), 0.)
        a.hands[q][0] = (-1e9, down[q], 1e-6, "smooth"); a.to(q, pt - .16, P_, .24, "hit", (.10 * o_.x, .10, .22))
    M.move(leo, "lean", -1, -16, .001); M.move(leo, "lean", bm - .05, -20, .22, "snap"); M.move(leo, "lean", pt - .16, 0, .30, "hit"); M.move(leo, "lean", W("Soft") - .1, -4, .5); M.move(leo, "lean", W("Waiting") - .05, 0, .6); M.move(leo, "lean", W("Yale") - .15, -3, .45)
    M.idle(leo, .8, blinks=False); M.expr(leo, "suspicious"); M.expr(leo, "epiphany", bm, .10); lips(leo, c); M.look(leo, rg, -1, .1, .9); M.look(leo, "camera", W("Soft") - .1, .3, .8); M.look(leo, rg, pt, .3, .15); M.look(leo, rg, W("cheesy") + .1, .3, .15); M.look(leo, "camera", W("Yale") - .2, .28, .9); M.blink(leo, .62, pt - .12, W("outside") + .4, W("Waiting") - .02)
    a.adds += [("browup", bm, bm + .5, lambda u: .5 * math.sin(math.pi * u)), ("z", bm, bm + .35, lambda u: .06 * math.sin(math.pi * u))]; M.react(leo, "nod", W("guarded") - .05, .5); M.move(leo, "roll", W("Soft"), 7, .4); M.move(leo, "roll", W("Waiting"), 0, .4)
    # lightning: two strikes, each one short double flicker (never more than three a second)
    on0 = lambda f, t0: (f - 1) / FPS - t0; lit = lambda t, t0: 1. if 0 <= t - t0 < .085 else .12 if .085 <= t - t0 < .17 else .95 * math.exp(-(t - t0 - .17) / .16) if .17 <= t - t0 < 1.0 else 0.
    bo = X["bolts"]; T_ = [(f - 1) / FPS for f in range(1, N + 1)]; sets = [(bm, [0]), (th, [0, 1])]
    for i, g in enumerate(bo):
        vis_ = [any(i in w_ and (0 <= t - t0 < .085 or .17 <= t - t0 < .42) for t0, w_ in sets) for t in T_]
        for o in [q for q in bpy.data.objects if q.name.startswith(f"bolt{i}")]: [keyed(o, p, [not v for v in vis_], "CONSTANT") for p in ("hide_render", "hide_viewport")]
    for i in range(2):
        l = bpy.data.objects[f"flash{i}"].data; e = l.energy; keyed(l, "energy", [e * 1.25 * max(lit(t, bm) * (1 if i == 0 else .4), lit(t, th)) for t in T_])
    c0, a0 = X["cam"].location.copy(), X["tgt"].location.copy(); rp = rg.matrix_world.translation.copy(); d_ = (a0 - c0)
    def cam(t): u = sm(t / (bm + .12)); v = (t / D); v = v - math.sin(6.283 * v) / 6.283 * .5; return c0 + V(0, -1.05 * (1 - u) + .10 * v, .16 * (1 - u)), a0 + V(0, 0, -.10 * (1 - u))
    def after():
        ev = range(1, N + 1); print("CUTS hands/rangoon+plate", cuts([leo.props["handL"], leo.props["handR"]], [rg, X["plate"]], ev), "hand/hand", cuts([leo.props["handL"]], [leo.props["handR"]], ev), "hands over table, lowest", min(low_over(leo, zt, range(1, N + 1, 2)), key=lambda q: min(q[1:])), "head/hands", cuts([leo.head], [leo.props["handL"], leo.props["handR"]], ev)); q = [EP.pbox([rg])]; print("REACH rangoon px", [int(v) for v in q[0]])
    FACES.append(after); return X, dict(boom=[bm], point=[pt], thunder=[th]), cam


def clip4r(c, b, N):
    """stares at the last rangoon; lightning; both fingers shoot out at it; the speech of his life, given to a snack"""
    X, S = EP.run("4", save=False); leo, rg = X["leo"], X["rangoon"]; D = N / FPS; bm, pt, th = b["boom"], b["point"], b["thunder"]; zt = X["plate"].matrix_world.translation.z - .003
    forget(leo); H_ = world_hands(leo); h0 = state(leo)[2]; m_ = A.M(leo); keep = [(o, o.matrix_basis.copy()) for o in (leo.torso, leo.head, *leo.arms.values(), *leo.elbows.values(), *leo.props.values())]; vis = {o: o.hide_render for q in "LR" for o in leo.hands[q].values()}
    leo.torso.rotation_euler.x = rad(8); A.upd(); [A.rest_on(leo, q, (m_.px * 1.05, -(m_.fr + .62 * m_.L), 0), zt, fwd=(-.30, -1, 0)) for q in "LR"]; A.upd(); down = world_hands(leo)
    [setattr(o, "matrix_basis", q) for o, q in keep]; [(setattr(o, "hide_render", h), setattr(o, "hide_viewport", h)) for o, h in vis.items()]; A.upd()
    a = M.actor(leo); W = lambda w, n=0: word(c, w, n); dip = lambda t: math.sin(math.pi * max(0, min(1, (t - W("dipped") + .05) / .55))) ** 2; jab = lambda t: sum(math.exp(-max(0, t - x) / .10) * sm((t - x + .06) / .06) for x in (W("Crispy"), W("guarded"), W("outside")) if t > x - .06)
    for q, sx_ in (("R", 1), ("L", -1)):
        P_ = dict(H_[q]); o_ = V(P_["W"].x - rg.matrix_world.translation.x, 0, 0).normalized(); P_["off"] = lambda t, o_=o_: (V(-.05 * o_.x * jab(t), 0, -.10 * dip(t) + .012 * math.sin(6.283 * .5 * t)), 0.)
        a.hands[q][0] = (-1e9, down[q], 1e-6, "smooth"); a.to(q, pt - .22, P_, .30, "smooth", (.06 * o_.x, .04, .10))
    M.move(leo, "lean", -1, -16, .001); M.move(leo, "lean", bm - .05, -20, .22, "snap"); M.move(leo, "lean", pt - .22, 0, .34, "smooth"); M.move(leo, "lean", W("Soft") - .1, -4, .5); M.move(leo, "lean", W("Waiting") - .05, 0, .6); M.move(leo, "lean", W("Yale") - .15, -3, .45)
    M.idle(leo, .8, blinks=False); M.expr(leo, "suspicious"); M.expr(leo, "epiphany", bm, .10); hs = (h0[2], (h0[0] - 9) / .8); lips(leo, c); M.look(leo, rg, -1, .1, .9); M.look(leo, "camera", W("Soft") - .1, .3, .8); M.look(leo, hs, pt - .1, .3, 1.); M.look(leo, hs, W("cheesy") + .1, .3, 1.); M.look(leo, "camera", W("Yale") - .2, .28, .9); M.blink(leo, .62, pt - .12, W("outside") + .4, W("Waiting") - .02)
    a.adds += [("browup", bm, bm + .5, lambda u: .5 * math.sin(math.pi * u)), ("z", bm, bm + .35, lambda u: .06 * math.sin(math.pi * u))]; M.react(leo, "nod", W("guarded") - .05, .5); M.move(leo, "roll", W("Soft"), 7, .4); M.move(leo, "roll", W("Waiting"), 0, .4)
    # lightning: two strikes, each one short double flicker (never more than three a second)
    on0 = lambda f, t0: (f - 1) / FPS - t0; lit = lambda t, t0: 1. if 0 <= t - t0 < .085 else .12 if .085 <= t - t0 < .17 else .95 * math.exp(-(t - t0 - .17) / .16) if .17 <= t - t0 < 1.0 else 0.
    bo = X["bolts"]; T_ = [(f - 1) / FPS for f in range(1, N + 1)]; sets = [(bm, [0]), (th, [0, 1])]
    for i, g in enumerate(bo):
        vis_ = [any(i in w_ and (0 <= t - t0 < .085 or .17 <= t - t0 < .42) for t0, w_ in sets) for t in T_]
        for o in [q for q in bpy.data.objects if q.name.startswith(f"bolt{i}")]: [keyed(o, p, [not v for v in vis_], "CONSTANT") for p in ("hide_render", "hide_viewport")]
    for i in range(2):
        l = bpy.data.objects[f"flash{i}"].data; e = l.energy; keyed(l, "energy", [e * 1.25 * max(lit(t, bm) * (1 if i == 0 else .4), lit(t, th)) for t in T_])
    c0, a0 = X["cam"].location.copy(), X["tgt"].location.copy(); rp = rg.matrix_world.translation.copy(); d_ = (a0 - c0)
    def cam(t): u = sm(t / (bm + .12)); v = (t / D); v = v - math.sin(6.283 * v) / 6.283 * .5; return c0 + V(0, -1.05 * (1 - u) + .10 * v, .16 * (1 - u)), a0 + V(0, 0, -.10 * (1 - u))
    def after():
        ev = range(1, N + 1); print("CUTS hands/rangoon+plate", cuts([leo.props["handL"], leo.props["handR"]], [rg, X["plate"]], ev), "hand/hand", cuts([leo.props["handL"]], [leo.props["handR"]], ev), "hands over table, lowest", min(low_over(leo, zt, range(1, N + 1, 2)), key=lambda q: min(q[1:])), "head/hands", cuts([leo.head], [leo.props["handL"], leo.props["handR"]], ev)); q = [EP.pbox([rg])]; print("REACH rangoon px", [int(v) for v in q[0]])
    FACES.append(after); return X, dict(boom=[bm], point=[pt], thunder=[th]), cam


def clip4v(c, b, N):
    """stares at the last rangoon; lightning; both fingers shoot out at it; the speech of his life, given to a snack"""
    X, S = EP.run("4", save=False); leo, rg = X["leo"], X["rangoon"]; D = N / FPS; bm, pt, th = b["boom"], b["point"], b["thunder"]; zt = X["plate"].matrix_world.translation.z - .003
    forget(leo); H_ = world_hands(leo); h0 = state(leo)[2]; m_ = A.M(leo); keep = [(o, o.matrix_basis.copy()) for o in (leo.torso, leo.head, *leo.arms.values(), *leo.elbows.values(), *leo.props.values())]; vis = {o: o.hide_render for q in "LR" for o in leo.hands[q].values()}
    leo.torso.rotation_euler.x = rad(8); A.upd(); [A.rest_on(leo, q, (m_.px * 1.05, -(m_.fr + .62 * m_.L), 0), zt, fwd=(-.30, -1, 0)) for q in "LR"]; A.upd(); down = world_hands(leo)
    [setattr(o, "matrix_basis", q) for o, q in keep]; [(setattr(o, "hide_render", h), setattr(o, "hide_viewport", h)) for o, h in vis.items()]; A.upd()
    a = M.actor(leo); W = lambda w, n=0: word(c, w, n); dip = lambda t: math.sin(math.pi * max(0, min(1, (t - W("dipped") + .05) / .55))) ** 2; jab = lambda t: sum(math.exp(-max(0, t - x) / .10) * sm((t - x + .06) / .06) for x in (W("Crispy"), W("guarded"), W("outside"), W("Soft"), W("sweet-and-sour") + .30, W("sauce")) if t > x - .06)
    for q, sx_ in (("R", 1), ("L", -1)):
        P_ = dict(H_[q]); o_ = V(P_["W"].x - rg.matrix_world.translation.x, 0, 0).normalized(); P_["off"] = lambda t, o_=o_: (V(-.05 * o_.x * jab(t), 0, -.10 * dip(t) + .012 * math.sin(6.283 * .5 * t)), 0.)
        a.hands[q][0] = (-1e9, down[q], 1e-6, "smooth"); a.to(q, pt - .22, P_, .30, "smooth", (.06 * o_.x, .04, .10))
    M.move(leo, "lean", -1, -16, .001); M.move(leo, "lean", bm - .05, -20, .22, "snap"); M.move(leo, "lean", pt - .22, 0, .34, "smooth"); M.move(leo, "lean", W("Soft") - .1, -4, .5); M.move(leo, "lean", W("Waiting") - .05, 0, .6); M.move(leo, "lean", W("Yale") - .15, -3, .45)
    M.idle(leo, .8, blinks=False); M.expr(leo, "suspicious"); M.expr(leo, "epiphany", bm, .10); hs = (h0[2], (h0[0] - 9) / .8); lips(leo, c); M.look(leo, rg, -1, .1, .9); M.look(leo, "camera", W("Soft") - .1, .3, .8); M.look(leo, hs, pt - .1, .3, 1.); M.look(leo, hs, W("cheesy") + .1, .3, 1.); M.look(leo, "camera", W("Yale") - .2, .28, .9); M.blink(leo, .62, pt - .12, W("outside") + .4, W("Waiting") - .02)
    a.adds += [("browup", bm, bm + .5, lambda u: .5 * math.sin(math.pi * u)), ("z", bm, bm + .35, lambda u: .06 * math.sin(math.pi * u))]; M.react(leo, "nod", W("guarded") - .05, .5); M.react(leo, "nod", W("sauce") - .05, .5); M.blink(leo, W("inside") + .42, W("in") + .05); M.move(leo, "roll", W("Soft"), 7, .4); M.move(leo, "roll", W("Waiting"), 0, .4)
    # lightning: two strikes, each one short double flicker (never more than three a second)
    on0 = lambda f, t0: (f - 1) / FPS - t0; lit = lambda t, t0: 1. if 0 <= t - t0 < .085 else .12 if .085 <= t - t0 < .17 else .95 * math.exp(-(t - t0 - .17) / .16) if .17 <= t - t0 < 1.0 else 0.
    bo = X["bolts"]; T_ = [(f - 1) / FPS for f in range(1, N + 1)]; sets = [(bm, [0]), (th, [0, 1])]
    for i, g in enumerate(bo):
        vis_ = [any(i in w_ and (0 <= t - t0 < .085 or .17 <= t - t0 < .42) for t0, w_ in sets) for t in T_]
        for o in [q for q in bpy.data.objects if q.name.startswith(f"bolt{i}")]: [keyed(o, p, [not v for v in vis_], "CONSTANT") for p in ("hide_render", "hide_viewport")]
    for i in range(2):
        l = bpy.data.objects[f"flash{i}"].data; e = l.energy; keyed(l, "energy", [e * 1.25 * max(lit(t, bm) * (1 if i == 0 else .4), lit(t, th)) for t in T_])
    c0, a0 = X["cam"].location.copy(), X["tgt"].location.copy(); rp = rg.matrix_world.translation.copy(); d_ = (a0 - c0)
    def cam(t): u = sm(t / (bm + .12)); v = (t / D); v = v - math.sin(6.283 * v) / 6.283 * .5; return c0 + V(0, -1.05 * (1 - u) + .10 * v, .16 * (1 - u)), a0 + V(0, 0, -.10 * (1 - u))
    def after():
        ev = range(1, N + 1); print("CUTS hands/rangoon+plate", cuts([leo.props["handL"], leo.props["handR"]], [rg, X["plate"]], ev), "hand/hand", cuts([leo.props["handL"]], [leo.props["handR"]], ev), "hands over table, lowest", min(low_over(leo, zt, range(1, N + 1, 2)), key=lambda q: min(q[1:])), "head/hands", cuts([leo.head], [leo.props["handL"], leo.props["handR"]], ev)); q = [EP.pbox([rg])]; print("REACH rangoon px", [int(v) for v in q[0]])
    FACES.append(after); return X, dict(boom=[bm], point=[pt], thunder=[th]), cam


def clip6(c, b, N):
    """slams the laptop shut, throws himself back, and shoots the pennant with both fingers"""
    X, S = EP.run("6", save=False); leo, lap = X["leo"], X["lap"]; O = json.loads(os.environ.get("P6", "{}")); lap.location.x -= O.get("near", .46); A.upd(); D = N / FPS; sh, ln, gn = b["shut"], b["lean"], b["guns"]; zt = lap.matrix_world.translation.z - .003; forget(leo); H_ = world_hands(leo); lid = next(o for o in lap.children_recursive if o.name.endswith("_lid")); lx_ = O.get("fwd", 30)
    m_ = A.M(leo); keep = [(o, o.matrix_basis.copy()) for o in (leo.torso, leo.head, *leo.arms.values(), *leo.elbows.values(), *leo.props.values())]; vis = {o: o.hide_render for q in "LR" for o in leo.hands[q].values()}
    leo.torso.rotation_euler.x += rad(lx_); A.upd(); OT = "R" if O.get("hand", "R") == "L" else "L"; A.rest_on(leo, OT, (m_.px * O.get("lx", 1.25), -(m_.fr + O.get("ly", .62) * m_.L), 0), zt, fwd=(-.10, -1, 0)); A.upd(); down = world_hands(leo)[OT]; print("REACH shoulder of the slamming hand, leaned:", [round(v, 2) for v in leo.arms["L" if OT == "R" else "R"].matrix_world.translation], "lid", [[round(v, 2) for v in M.wm(lid) @ V(x, .02, .86)] for x in (-.6, 0, .6)])
    [setattr(o, "matrix_basis", q) for o, q in keep]; [(setattr(o, "hide_render", h), setattr(o, "hide_viewport", h)) for o, h in vis.items()]; A.upd(); a = M.actor(leo); W = lambda w, n=0: word(c, w, n)
    K0 = O.get("k0", .74); lidk = lambda t: K0 + (1 - K0) * max(0, min(1, (t + .02) / (sh + .02))) ** 2 - .022 * math.sin(math.pi * max(0, min(1, (t - sh) / .12))); up, fw = V(0, 1, 0), V(0, 0, -1)
    def on_lid(x, h=.86, gap=O.get("gap", .20)):
        L_ = V(x, .02, h) + up * gap - fw * .42; Q_ = M.handq(fw, up)
        def fn(t): K3.shut(lap, lidk(t)); mw = M.wm(lid); return mw @ L_, M.rot(mw).to_quaternion() @ Q_
        return fn
    # the slamming hand comes from above, palm down; for every lid angle it is lowered until it just touches, so it can never cut into the laptop
    from mathutils.bvhtree import BVHTree
    def loc_mesh(roots, inv):
        V_, F_ = [], []
        for o in roots:
            if o.type == "MESH": n = len(V_); q_ = inv @ M.wm(o); V_ += [q_ @ v.co for v in o.data.vertices]; F_ += [tuple(x + n for x in p.vertices) for p in o.data.polygons]
        return V_, F_
    HQ = M.handq(V(*O.get("fw", (.30, -1, 0))), (0, 0, 1)); hm = leo.hands["R"]["slab"]; HV, HF = loc_mesh([hm], M.wm(leo.props["handR"]).inverted()); XY = O.get("xy", (-.72, .80)); ks = [K0 + (1 - K0) * n / 16 for n in range(-1, 17)]; tz = []
    for k in ks:
        K3.shut(lap, k); A.upd(); LT = BVHTree.FromPolygons(*loc_mesh([o for o in lap.children_recursive if o.type == "MESH"], Matrix())); lo, hi = zt, zt + 2.2
        for _ in range(16): q_ = (lo + hi) / 2; D_ = Matrix.LocRotScale(V(*XY, q_), HQ, None); hit = q_ < zt + .2 or bool(BVHTree.FromPolygons([D_ @ v for v in HV], HF).overlap(LT)); lo, hi = (q_, hi) if hit else (lo, q_)
        tz.append(hi + .006)
    def slam(t): x = max(0., min(16.999, (lidk(t) - ks[0]) / (ks[1] - ks[0]))); n = int(x); return V(*XY, tz[n] + (tz[n + 1] - tz[n]) * (x - n)), HQ
    print("REACH slam z", [round(z_, 2) for z_ in tz[::4]])
    sho = {q: leo.arms[q].matrix_world.translation.copy() for q in "LR"}; lx = {q: (M.wm(lap).inverted() @ sho[q]).x for q in "LR"}; side = {q: O.get("sx", -.12) for q in "LR"}; print("REACH", {q: (side[q], [round((on_lid(side[q])(t)[0] - sho[q]).length, 2) for t in (0, sh)]) for q in "LR"}, "arm", round(leo.L1 + leo.L2, 2))
    T = M.wm(leo.torso); Ti = T.inverted(); Rq = M.rot(T).to_quaternion()
    for q in "LR":
        G = H_[q]; g = dict(TW=Ti @ G["W"], Q=Rq.inverted() @ G["Q"], pole=G["pole"], kind=G["kind"]); fwd_ = (G["Q"].to_matrix() @ V(0, 0, -1)); rec = [(gn + .24, 1.), (W("statue"), .7), (W("me"), .8), (W("bed"), .8)]
        kick = lambda t: sum(k * math.exp(-(t - x) / .09) * sm((t - x) / .04) for x, k in rec if t >= x); lf = Rq.inverted() @ fwd_
        g["off"] = lambda t, lf=lf: (-lf * .10 * kick(t) + V(0, 0, .05 * kick(t)), 0.); wind = dict(g, off=None, TW=g["TW"] - lf * .42 + V(0, 0, -.10 if q == "R" else .12)); wind.pop("off")
        a.hands[q][0] = (-1e9, dict(fn=slam, pole=V(.75 if q == "R" else -.75, .25, -.6), kind="slab") if q != OT else down, 1e-6, "smooth"); a.to(q, ln - .02 + (.05 if q == "L" else 0), wind, .55, "smooth", (0, 0, .16)); a.to(q, gn - .06 + (.07 if q == "L" else 0), g, .20, "hit", (0, 0, .04))
    M.move(leo, "lean", -1, lx_, .001); M.move(leo, "lean", ln - .05, -4, .50, "settle"); M.move(leo, "lean", ln + .6, 0, .4); M.idle(leo, .8, blinks=False); M.expr(leo, "smug"); lips(leo, c)
    h0 = [math.degrees(v) for v in leo.head.rotation_euler]; hp = (h0[2], h0[0] / .8); M.look(leo, lap, -1, .1, .9); M.look(leo, hp, ln, .40, 1.); M.look(leo, "camera", W("They're") - .05, .35, .85); M.look(leo, hp, W("statue") - .1, .35, 1.); M.look(leo, "camera", W("Time") - .1, .35, .9); M.blink(leo, sh, ln + .1, W("They're"), W("Time") + .05); a.adds += [("pitch", gn - .06, gn + .3, lambda u: -5 * math.sin(math.pi * u)), ("lean", W("me") - .05, W("me") + .5, lambda u: -3 * math.sin(math.pi * u))]; M.move(leo, "roll", W("Time"), 6, .5)
    for f in range(1, N + 1): K3.shut(lap, lidk((f - 1) / FPS)); lid.keyframe_insert("rotation_euler", frame=f)
    linear(lid)
    def after():
        ev = range(1, N + 1); print("CUTS hands/laptop", {q: cuts([leo.props["hand" + q]], [lap], ev) for q in "LR"}, "hand/hand", cuts([leo.props["handL"]], [leo.props["handR"]], ev), "head/hands", cuts([leo.head], [leo.props["handL"], leo.props["handR"]], ev), "lowest over table f1-40", min(low_over(leo, zt, range(1, 41)), key=lambda q: min(q[1:])))
    FACES.append(after); shake = lambda t: .035 * math.exp(-(t - sh) / .10) * math.sin(6.283 * 11 * (t - sh)) if t > sh else 0.; fly = slow(X, N, (.10, -.16, .02), (-.10, .32, -.03)); return X, dict(shut=[sh], guns=[gn, gn + .24]), lambda t: (lambda c_, a_: (c_ + V(0, 0, shake(t)), a_ + V(0, 0, shake(t) * .6)))(*fly(t))


KD = float(os.environ.get("KD", -24))
def clip6r(c, b, N):
    """slams the laptop shut, throws himself back, and shoots the pennant with both fingers"""
    X, S = EP.run("6", save=False); leo, lap = X["leo"], X["lap"]; O = json.loads(os.environ.get("P6", "{}")); lap.location.x -= O.get("near", .46); A.upd(); D = N / FPS; sh, ln, gn = b["shut"], b["lean"], b["guns"]; zt = lap.matrix_world.translation.z - .003; forget(leo); H_ = world_hands(leo); lid = next(o for o in lap.children_recursive if o.name.endswith("_lid")); lx_ = O.get("fwd", 30)
    m_ = A.M(leo); keep = [(o, o.matrix_basis.copy()) for o in (leo.torso, leo.head, *leo.arms.values(), *leo.elbows.values(), *leo.props.values())]; vis = {o: o.hide_render for q in "LR" for o in leo.hands[q].values()}
    leo.torso.rotation_euler.x += rad(lx_); A.upd(); OT = "R" if O.get("hand", "R") == "L" else "L"; A.rest_on(leo, OT, (m_.px * O.get("lx", 1.25), -(m_.fr + O.get("ly", .62) * m_.L), 0), zt, fwd=(-.10, -1, 0)); A.upd(); down = world_hands(leo)[OT]; print("REACH shoulder of the slamming hand, leaned:", [round(v, 2) for v in leo.arms["L" if OT == "R" else "R"].matrix_world.translation], "lid", [[round(v, 2) for v in M.wm(lid) @ V(x, .02, .86)] for x in (-.6, 0, .6)])
    [setattr(o, "matrix_basis", q) for o, q in keep]; [(setattr(o, "hide_render", h), setattr(o, "hide_viewport", h)) for o, h in vis.items()]; A.upd(); a = M.actor(leo); W = lambda w, n=0: word(c, w, n)
    K0 = O.get("k0", .74); lidk = lambda t: K0 + (1 - K0) * max(0, min(1, (t + .02) / (sh + .02))) ** 2 - .022 * math.sin(math.pi * max(0, min(1, (t - sh) / .12))); up, fw = V(0, 1, 0), V(0, 0, -1)
    def on_lid(x, h=.86, gap=O.get("gap", .20)):
        L_ = V(x, .02, h) + up * gap - fw * .42; Q_ = M.handq(fw, up)
        def fn(t): K3.shut(lap, lidk(t)); mw = M.wm(lid); return mw @ L_, M.rot(mw).to_quaternion() @ Q_
        return fn
    # the slamming hand comes from above, palm down; for every lid angle it is lowered until it just touches, so it can never cut into the laptop
    from mathutils.bvhtree import BVHTree
    def loc_mesh(roots, inv):
        V_, F_ = [], []
        for o in roots:
            if o.type == "MESH": n = len(V_); q_ = inv @ M.wm(o); V_ += [q_ @ v.co for v in o.data.vertices]; F_ += [tuple(x + n for x in p.vertices) for p in o.data.polygons]
        return V_, F_
    HQ = M.handq(V(*O.get("fw", (.30, -1, 0))), (0, 0, 1)); hm = leo.hands["R"]["slab"]; HV, HF = loc_mesh([hm], M.wm(leo.props["handR"]).inverted()); XY = O.get("xy", (-.72, .80)); ks = [K0 + (1 - K0) * n / 16 for n in range(-1, 17)]; tz = []
    for k in ks:
        K3.shut(lap, k); A.upd(); LT = BVHTree.FromPolygons(*loc_mesh([o for o in lap.children_recursive if o.type == "MESH"], Matrix())); lo, hi = zt, zt + 2.2
        for _ in range(16): q_ = (lo + hi) / 2; D_ = Matrix.LocRotScale(V(*XY, q_), HQ, None); hit = q_ < zt + .2 or bool(BVHTree.FromPolygons([D_ @ v for v in HV], HF).overlap(LT)); lo, hi = (q_, hi) if hit else (lo, q_)
        tz.append(hi + .006)
    def slam(t): x = max(0., min(16.999, (lidk(t) - ks[0]) / (ks[1] - ks[0]))); n = int(x); return V(*XY, tz[n] + (tz[n + 1] - tz[n]) * (x - n)), HQ
    print("REACH slam z", [round(z_, 2) for z_ in tz[::4]])
    def perp(q, W_, pole):
        """elbow direction of a solved arm, square to the line shoulder - hand: with it the elbow cannot tip over"""
        _, _, _, E_ = M.solve(leo, q, W_, pole); A_ = M.wm(leo.arms[q]).translation; d_ = (W_ - A_).normalized(); e_ = (E_ - A_); e_ = e_ - d_ * e_.dot(d_); return (M.rot(M.wm(leo.torso)).inverted() @ e_).normalized()
    sho = {q: leo.arms[q].matrix_world.translation.copy() for q in "LR"}; lx = {q: (M.wm(lap).inverted() @ sho[q]).x for q in "LR"}; side = {q: O.get("sx", -.12) for q in "LR"}; print("REACH", {q: (side[q], [round((on_lid(side[q])(t)[0] - sho[q]).length, 2) for t in (0, sh)]) for q in "LR"}, "arm", round(leo.L1 + leo.L2, 2))
    T = M.wm(leo.torso); Ti = T.inverted(); Rq = M.rot(T).to_quaternion()
    for q in "LR":
        G = dict(H_[q]); G["W"] = G["W"] - (G["Q"].to_matrix() @ V(0, 0, -1)) * (O.get("back", .15) if q == "L" else 0); G["pole"] = perp(q, G["W"], G["pole"]); g = dict(TW=Ti @ G["W"], Q=Rq.inverted() @ G["Q"], pole=G["pole"], kind=G["kind"]); fwd_ = (G["Q"].to_matrix() @ V(0, 0, -1)); rec = [(gn + .17 + (.04 if q == "L" else 0), 1.), (W("statue"), .35), (W("me"), .35), (W("bed"), .45)]
        kick = lambda t: sum(k * math.exp(-max(0, t - x - .08) / .14) * sm((t - x) / .125) for x, k in rec if t >= x); lf = Rq.inverted() @ fwd_
        g["off"] = lambda t, lf=lf: (-lf * .30 * kick(t) + V(0, 0, .32 * kick(t)), KD * kick(t)); wind = dict(g, off=None, TW=g["TW"] - lf * (.42 if q == "R" else .28) + V(0, 0, -.10 if q == "R" else .20)); wind.pop("off")
        a.hands[q][0] = (-1e9, dict(fn=slam, pole=V(.75 if q == "R" else -.75, .25, -.6), kind="slab") if q != OT else down, 1e-6, "smooth"); a.to(q, ln - .02 + (.05 if q == "L" else 0), wind, .55, "smooth", (0, 0, .16)); a.to(q, gn - .10 + (.04 if q == "L" else 0), g, .20, "hit", (0, 0, .04))
    M.move(leo, "lean", -1, lx_, .001); M.move(leo, "lean", ln - .05, -4, .50, "settle"); M.move(leo, "lean", ln + .6, 0, .4); M.idle(leo, .8, blinks=False); M.expr(leo, "smug"); lips(leo, c)
    h0 = [math.degrees(v) for v in leo.head.rotation_euler]; hp = (h0[2], h0[0] / .8); M.look(leo, lap, -1, .1, .9); M.look(leo, hp, ln, .40, 1.); M.look(leo, "camera", W("They're") - .05, .35, .85); M.look(leo, hp, W("statue") - .1, .35, 1.); M.look(leo, "camera", W("Time") - .1, .35, .9); M.blink(leo, sh, ln + .1, W("They're"), W("Time") + .05); a.adds += [("pitch", gn - .06, gn + .3, lambda u: -5 * math.sin(math.pi * u)), ("lean", W("me") - .05, W("me") + .5, lambda u: -3 * math.sin(math.pi * u))]; M.move(leo, "roll", W("Time"), 6, .5)
    for f in range(1, N + 1): K3.shut(lap, lidk((f - 1) / FPS)); lid.keyframe_insert("rotation_euler", frame=f)
    linear(lid)
    def after():
        ev = range(1, N + 1); print("CUTS hands/laptop", {q: cuts([leo.props["hand" + q]], [lap], ev) for q in "LR"}, "hand/hand", cuts([leo.props["handL"]], [leo.props["handR"]], ev), "head/hands", cuts([leo.head], [leo.props["handL"], leo.props["handR"]], ev), "lowest over table f1-40", min(low_over(leo, zt, range(1, 41)), key=lambda q: min(q[1:])))
    FACES.append(after); shake = lambda t: .035 * math.exp(-(t - sh) / .10) * math.sin(6.283 * 11 * (t - sh)) if t > sh else 0.; fly = slow(X, N, (.10, -.16, .02), (-.10, .32, -.03)); return X, dict(shut=[sh], guns=[gn, gn + .24]), lambda t: (lambda c_, a_: (c_ + V(0, 0, shake(t)), a_ + V(0, 0, shake(t) * .6)))(*fly(t))


def clip6s(c, b, N):
    """slams the laptop shut, throws himself back, and shoots the pennant with both fingers"""
    X, S = EP.run("6", save=False); leo, lap = X["leo"], X["lap"]; O = json.loads(os.environ.get("P6", "{}")); lap.location.x -= O.get("near", .46); A.upd(); D = N / FPS; sh, ln, gn = b["shut"], b["lean"], b["guns"]; zt = lap.matrix_world.translation.z - .003; forget(leo); H_ = world_hands(leo); lid = next(o for o in lap.children_recursive if o.name.endswith("_lid")); lx_ = O.get("fwd", 30)
    m_ = A.M(leo); keep = [(o, o.matrix_basis.copy()) for o in (leo.torso, leo.head, *leo.arms.values(), *leo.elbows.values(), *leo.props.values())]; vis = {o: o.hide_render for q in "LR" for o in leo.hands[q].values()}
    leo.torso.rotation_euler.x += rad(lx_); A.upd(); OT = "R" if O.get("hand", "R") == "L" else "L"; A.rest_on(leo, OT, (m_.px * O.get("lx", 1.25), -(m_.fr + O.get("ly", .62) * m_.L), 0), zt, fwd=(-.10, -1, 0)); A.upd(); down = world_hands(leo)[OT]; print("REACH shoulder of the slamming hand, leaned:", [round(v, 2) for v in leo.arms["L" if OT == "R" else "R"].matrix_world.translation], "lid", [[round(v, 2) for v in M.wm(lid) @ V(x, .02, .86)] for x in (-.6, 0, .6)])
    [setattr(o, "matrix_basis", q) for o, q in keep]; [(setattr(o, "hide_render", h), setattr(o, "hide_viewport", h)) for o, h in vis.items()]; A.upd(); a = M.actor(leo); W = lambda w, n=0: word(c, w, n)
    K0 = O.get("k0", .74); lidk = lambda t: K0 + (1 - K0) * max(0, min(1, (t + .02) / (sh + .02))) ** 2 - .022 * math.sin(math.pi * max(0, min(1, (t - sh) / .12))); up, fw = V(0, 1, 0), V(0, 0, -1)
    def on_lid(x, h=.86, gap=O.get("gap", .20)):
        L_ = V(x, .02, h) + up * gap - fw * .42; Q_ = M.handq(fw, up)
        def fn(t): K3.shut(lap, lidk(t)); mw = M.wm(lid); return mw @ L_, M.rot(mw).to_quaternion() @ Q_
        return fn
    # the slamming hand comes from above, palm down; for every lid angle it is lowered until it just touches, so it can never cut into the laptop
    from mathutils.bvhtree import BVHTree
    def loc_mesh(roots, inv):
        V_, F_ = [], []
        for o in roots:
            if o.type == "MESH": n = len(V_); q_ = inv @ M.wm(o); V_ += [q_ @ v.co for v in o.data.vertices]; F_ += [tuple(x + n for x in p.vertices) for p in o.data.polygons]
        return V_, F_
    HQ = M.handq(V(*O.get("fw", (.30, -1, 0))), (0, 0, 1)); hm = leo.hands["R"]["slab"]; HV, HF = loc_mesh([hm], M.wm(leo.props["handR"]).inverted()); XY = O.get("xy", (-.72, .80)); ks = [K0 + (1 - K0) * n / 16 for n in range(-1, 17)]; tz = []
    for k in ks:
        K3.shut(lap, k); A.upd(); LT = BVHTree.FromPolygons(*loc_mesh([o for o in lap.children_recursive if o.type == "MESH"], Matrix())); lo, hi = zt, zt + 2.2
        for _ in range(16): q_ = (lo + hi) / 2; D_ = Matrix.LocRotScale(V(*XY, q_), HQ, None); hit = q_ < zt + .2 or bool(BVHTree.FromPolygons([D_ @ v for v in HV], HF).overlap(LT)); lo, hi = (q_, hi) if hit else (lo, q_)
        tz.append(hi + .006)
    def slam(t): x = max(0., min(16.999, (lidk(t) - ks[0]) / (ks[1] - ks[0]))); n = int(x); return V(*XY, tz[n] + (tz[n + 1] - tz[n]) * (x - n)), HQ
    print("REACH slam z", [round(z_, 2) for z_ in tz[::4]])
    def perp(q, W_, pole):
        """elbow direction of a solved arm, square to the line shoulder - hand: with it the elbow cannot tip over"""
        _, _, _, E_ = M.solve(leo, q, W_, pole); A_ = M.wm(leo.arms[q]).translation; d_ = (W_ - A_).normalized(); e_ = (E_ - A_); e_ = e_ - d_ * e_.dot(d_); return (M.rot(M.wm(leo.torso)).inverted() @ e_).normalized()
    sho = {q: leo.arms[q].matrix_world.translation.copy() for q in "LR"}; lx = {q: (M.wm(lap).inverted() @ sho[q]).x for q in "LR"}; side = {q: O.get("sx", -.12) for q in "LR"}; print("REACH", {q: (side[q], [round((on_lid(side[q])(t)[0] - sho[q]).length, 2) for t in (0, sh)]) for q in "LR"}, "arm", round(leo.L1 + leo.L2, 2))
    T = M.wm(leo.torso); Ti = T.inverted(); Rq = M.rot(T).to_quaternion()
    for q in "LR":
        G = dict(H_[q]); G["W"] = G["W"] - (G["Q"].to_matrix() @ V(0, 0, -1)) * (O.get("back", .15) if q == "L" else 0); G["pole"] = perp(q, G["W"], G["pole"]); g = dict(TW=Ti @ G["W"], Q=Rq.inverted() @ G["Q"], pole=G["pole"], kind=G["kind"]); fwd_ = (G["Q"].to_matrix() @ V(0, 0, -1)); rec = [(gn + .17 + (.04 if q == "L" else 0), 1.), (W("statue"), .35), (W("me"), .35), (W("bed"), .45)]
        kick = lambda t: sum(k * math.exp(-max(0, t - x - .08) / .14) * sm((t - x) / .125) for x, k in rec if t >= x); lf = Rq.inverted() @ fwd_
        g["off"] = lambda t, lf=lf: (-lf * .45 * kick(t) + V(0, 0, .48 * kick(t)), -36 * kick(t)); wind = dict(g, off=None, TW=g["TW"] - lf * (.42 if q == "R" else .28) + V(0, 0, -.10 if q == "R" else .20)); wind.pop("off")
        a.hands[q][0] = (-1e9, dict(fn=slam, pole=V(.75 if q == "R" else -.75, .25, -.6), kind="slab") if q != OT else down, 1e-6, "smooth"); a.to(q, ln - .02 + (.05 if q == "L" else 0), wind, .55, "smooth", (0, 0, .16)); a.to(q, gn - .10 + (.04 if q == "L" else 0), g, .20, "hit", (0, 0, .04))
    M.move(leo, "lean", -1, lx_, .001); M.move(leo, "lean", ln - .05, -4, .50, "settle"); M.move(leo, "lean", ln + .6, 0, .4); M.idle(leo, .8, blinks=False); M.expr(leo, "smug"); lips(leo, c)
    h0 = [math.degrees(v) for v in leo.head.rotation_euler]; hp = (h0[2], h0[0] / .8); M.look(leo, lap, -1, .1, .9); M.look(leo, hp, ln, .40, 1.); M.look(leo, "camera", W("They're") - .05, .35, .85); M.look(leo, hp, W("statue") - .1, .35, 1.); M.look(leo, "camera", W("Time") - .1, .35, .9); M.blink(leo, sh, ln + .1, W("They're"), W("Time") + .05); a.adds += [("pitch", gn - .06, gn + .3, lambda u: -5 * math.sin(math.pi * u)), ("lean", W("me") - .05, W("me") + .5, lambda u: -3 * math.sin(math.pi * u))]; M.move(leo, "roll", W("Time"), 6, .5)
    for f in range(1, N + 1): K3.shut(lap, lidk((f - 1) / FPS)); lid.keyframe_insert("rotation_euler", frame=f)
    linear(lid)
    def after():
        ev = range(1, N + 1); print("CUTS hands/laptop", {q: cuts([leo.props["hand" + q]], [lap], ev) for q in "LR"}, "hand/hand", cuts([leo.props["handL"]], [leo.props["handR"]], ev), "head/hands", cuts([leo.head], [leo.props["handL"], leo.props["handR"]], ev), "lowest over table f1-40", min(low_over(leo, zt, range(1, 41)), key=lambda q: min(q[1:])))
    FACES.append(after); shake = lambda t: .035 * math.exp(-(t - sh) / .10) * math.sin(6.283 * 11 * (t - sh)) if t > sh else 0.; fly = slow(X, N, (.10, -.16, .02), (-.10, .32, -.03)); return X, dict(shut=[sh], guns=[gn, gn + .24]), lambda t: (lambda c_, a_: (c_ + V(0, 0, shake(t)), a_ + V(0, 0, shake(t) * .6)))(*fly(t))


def clip9(c, b, N):
    """still proud of his masterpiece; Mom comes up behind the booth and reads over his shoulder; he freezes, eyes dead into the camera; the inside of him shuts down"""
    X, S = EP.run("9", save=False); leo, mom, lap = X["leo"], X["mom"], X["lap"]; D = N / FPS; fz, sd = b["freeze"], b["shutdown"]; W = lambda w, n=0: word(c, w, n)
    forget(leo); a = M.actor(leo); h0 = [math.degrees(v) for v in leo.head.rotation_euler]; hc = (h0[2], h0[0] / .8); M.idle(leo, .35, blinks=False); M.expr(leo, "proud"); M.look(leo, lap.matrix_world.translation + V(0, .35, .6), -1, .1, .85); M.expr(leo, "deadpan", fz, .10); M.look(leo, hc, fz + .28, .55, 1.); M.blink(leo, W("tea") + .1); a.adds += [("z", fz, fz + .22, lambda u: .035 * math.sin(math.pi * u))]
    M.move(leo, "pitch", sd, 5, .9); M.move(leo, "lean", sd, 3, .9); M.blink(leo, sd - .02)
    forget(mom); am = M.actor(mom); T = M.wm(mom.torso)
    for q in "LR": p = dict(am.hands[q][0][1]); w_, q_ = p.pop("W"), p.pop("Q"); p["TW"] = T.inverted() @ w_; p["Q"] = M.rot(T).to_quaternion().inverted() @ q_; am.hands[q][0] = (-1e9, p, 1e-6, "smooth")
    M.move(mom, "z", -1, -1.5, .001); M.move(mom, "dy", -1, .5, .001); M.move(mom, "z", -.16, 0, .36, "settle"); M.move(mom, "dy", -.02, 0, .36, "settle"); M.idle(mom, .5, blinks=False); M.expr(mom, "deadpan"); lips(mom, c, .85, .3); hm = [math.degrees(v) for v in mom.head.rotation_euler]; sc_ = (hm[2], hm[0] / .8); M.look(mom, sc_, -1, .1, 1.); M.look(mom, leo, W("And") - .12, .35, .8); M.look(mom, sc_, W("Go") + 1.3, .5, 1.); M.blink(mom, W("And") - .05, W("Go") - .08, 5.3); M.react(mom, "nod", W("dishes") - .1, .55); M.move(mom, "roll", W("who"), 5, .4); M.move(mom, "roll", W("Go") - .05, 0, .35)
    def after():
        ev = range(1, N + 1); dv = [o for o in bpy.data.objects if o.type == "MESH" and ("divider" in o.name.lower() or "booth_top" in o.name.lower())]; print("CUTS hands Leo/laptop", cuts([leo.props["handL"], leo.props["handR"]], [lap], range(1, N + 1, 4)), "mom head/leo head", cuts([mom.head], [leo.head], ev), "mom hands/leo", cuts([mom.props["handL"], mom.props["handR"]], [leo.head, leo.torso], ev), "divider parts", len(dv)); q = EP.pbox([mom.head]); print("HEADS mom", [int(v) for v in q], "leo", [int(v) for v in EP.pbox([leo.head])])
    FACES.append(after); return X, dict(rise=[0.], freeze=[fz], shutdown=[sd]), slow(X, N, (0, -.10, 0), (.02, .42, -.06))


def clip9r(c, b, N):
    """still proud of his masterpiece; Mom comes up behind the booth and reads over his shoulder; he freezes, eyes dead into the camera; the inside of him shuts down"""
    X, S = EP.run("9_r2", save=False); leo, mom, lap = X["leo"], X["mom"], X["lap"]; D = N / FPS; fz, sd = b["freeze"], b["shutdown"]; W = lambda w, n=0: word(c, w, n)
    forget(leo); a = M.actor(leo); h0 = [math.degrees(v) for v in leo.head.rotation_euler]; hc = (h0[2], h0[0] / .8); M.idle(leo, .35, blinks=False); M.expr(leo, "proud"); M.look(leo, lap.matrix_world.translation + V(0, .35, .6), -1, .1, .85); M.expr(leo, "deadpan", fz, .10); M.look(leo, hc, fz + .28, .55, 1.); M.blink(leo, W("tea") + .1); a.adds += [("z", fz, fz + .22, lambda u: .035 * math.sin(math.pi * u))]
    M.move(leo, "pitch", sd, 5, .9); M.move(leo, "lean", sd, 3, .9); M.blink(leo, sd - .02)
    forget(mom); am = M.actor(mom); T = M.wm(mom.torso)
    for q in "LR": p = dict(am.hands[q][0][1]); w_, q_ = p.pop("W"), p.pop("Q"); p["TW"] = T.inverted() @ w_; p["Q"] = M.rot(T).to_quaternion().inverted() @ q_; am.hands[q][0] = (-1e9, p, 1e-6, "smooth")
    M.move(mom, "z", -1, -1.7, .001); M.move(mom, "dy", -1, 1.0, .001); M.move(mom, "z", -.04, .20, .30, "smooth"); M.move(mom, "dy", .16, 0, .20, "smooth"); M.move(mom, "z", .29, 0, .13, "smooth"); M.idle(mom, .5, blinks=False); M.expr(mom, "deadpan"); lips(mom, c, .85, .3); hm = [math.degrees(v) for v in mom.head.rotation_euler]; sc_ = (hm[2], hm[0] / .8); M.look(mom, sc_, -1, .1, 1.); M.look(mom, leo, W("And") - .12, .35, .8); M.look(mom, sc_, W("Go") + 1.3, .5, 1.); M.blink(mom, W("And") - .05, W("Go") - .08, 5.3); M.react(mom, "nod", W("dishes") - .1, .55); M.move(mom, "roll", W("who"), 5, .4); M.move(mom, "roll", W("Go") - .05, 0, .35)
    def after():
        parts = lambda *n: [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o.name.startswith(n)]; every = range(1, N + 1); print("CUTS Mom: column", cuts([mom.root], [*parts("column"), *parts("pennant")], every), "divider", cuts([mom.root], parts("div"), every), "bench", cuts([mom.root], parts("hero_back"), every), "Leo", cuts([mom.root], [leo.root], every))
        ev = range(1, N + 1); dv = [o for o in bpy.data.objects if o.type == "MESH" and ("divider" in o.name.lower() or "booth_top" in o.name.lower())]; print("CUTS hands Leo/laptop", cuts([leo.props["handL"], leo.props["handR"]], [lap], range(1, N + 1, 4)), "mom head/leo head", cuts([mom.head], [leo.head], ev), "mom hands/leo", cuts([mom.props["handL"], mom.props["handR"]], [leo.head, leo.torso], ev), "divider parts", len(dv)); q = EP.pbox([mom.head]); print("HEADS mom", [int(v) for v in q], "leo", [int(v) for v in EP.pbox([leo.head])])
    FACES.append(after); return X, dict(rise=[0.], freeze=[fz], shutdown=[sd]), slow(X, N, (0, -.10, 0), (.02, .42, -.06))


ACT = {"1a": clip1a, "8": clip8, "1b": clip1b, "2": clip2, "2_pourb": clip2p, "2_shelf": clip2s, "3": clip3, "5": clip5, "5_r2": clip5, "7_r2": clip7r, "4": clip4, "4_r2": clip4r, "4_r3": clip4v, "6_r2": clip6r, "6_r3": clip6s, "6_r4": clip6s, "9_r2": clip9r, "2_shelf_r2": clip2s, "2_pourb_r2": clip2q, "6": clip6, "9": clip9, "7": clip7}
def main(w):
    t0 = time.time(); c = CU["clips"][w]; N = round((c["length"] + c.get("hold", 0)) * FPS); d = f"{H}/work/{w}" + os.environ.get("SUF", ""); os.makedirs(d, exist_ok=True); M.begin(); X, snd, *cam = ACT[w](c, c["beats"], N); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
    if cam and cam[0]: ride(X, N, cam[0])
    if M.CAST: M.bake(N, FPS, d + "/faces")
    [g() for g in FACES]; curves(X, N)
    if M.CAST: M.check(N, FPS, res=(1080, 1920)); jumps(N)
    for f in () if w not in ("1a", "8") else sorted({1, 12, 30, N // 2, N - 1, N}):      # where the picture edges and the last line are
        sc.frame_set(f); lid = next(o for o in X["lap"].children_recursive if o.get("page") == 0 and "screen" in o.name); q = EP.px([lid.matrix_world @ V(x, 0, z) for x in (-.775, .775) for z in (.115, 1.025)]); print("SCREEN f", f, "x", int(q[:, 0].min()), int(q[:, 0].max()), "y", int(q[:, 1].min()), int(q[:, 1].max()))
        if w == "8": cu = next(o for o in X["lap"].children_recursive if "cursor0" in o.name); print("   'Please.' ends at y", int(max(EP.px([cu.matrix_world @ V(*v) for v in cu.bound_box])[:, 1])))
    json.dump(snd, open(d + "/sounds.json", "w")); code = hashlib.md5(f"{w}{time.time()}".encode()).hexdigest()[:10]; shutil.rmtree(d + "/pack", ignore_errors=True); bpy.context.preferences.filepaths.save_version = 0; raw = d + "/build.blend"; bpy.ops.wm.save_as_mainfile(filepath=raw); sys.path.insert(0, S5 + "/studio_farm"); import portable; portable.make_portable(raw, d + "/pack", code); os.remove(raw)
    json.dump(dict(code=code, frames=N, camera="moving", warnings=[], seconds=round(time.time() - t0)), open(d + "/built.json", "w")); print("BUILT", w, code, N, snd, flush=True)
if __name__ == "__main__": main(sys.argv[1])
