"""Where's The Other Two? (Episode 23): every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../../studio/scenes/library"))
from stage import *
FR = V(1.62, 3.26, 5.42)      # the gold frame on the wall over Booth Four
WIN = V(1.75, -13.95, 4.05)      # and in the front window
def pc(s, a, b, at, lens=40, end=None, faces=(), at2=None, eye=(.3, -6, 4.3)): cam(s, [(0, a, at, lens), (end or s.len, b, at2 or at, lens)], faces, eye=eye)
def gold(pics=("f3",), at=FR, k=1.): g, st = frame(pics, 1.0, 1.3, back="back"); g.location = at; g.scale = (k,) * 3; return g, st
def test(pics=("p98",), k=1., id="leaf"): g, st = leaf(pics, 1.0, 1.3, id); g.scale = (k,) * 3; return g, st
def miller(s, **k): m = sit(s, "miller", name="MILLER", **k); return m
def bright(at, eye, e=700, size=38): return SK.lamp("spot23", "SPOT", eye, e, (1, .93, .78), .25) if False else _spot(at, eye, e, size)
def _spot(at, eye, e, size): d = bpy.data.lights.new("spot23", "SPOT"); d.energy = e; d.color = (1, .93, .78); d.spot_size = rad(size); d.spot_blend = .25; o = bpy.data.objects.new("spot23", d); bpy.context.scene.collection.objects.link(o); o.location = eye; o.rotation_euler = (V(*at) - V(*eye)).to_track_quat("-Z", "Y").to_euler(); return o


# ---------------------------------------------------------------- 1 hook
def a1(s):
    """Leo with the 98 beside his face, Mom already leans in; both faces and the number are in the first picture"""
    room_for(); m = stand("mom", -1.95, -1.5, 14); glasses(m); f = stand("leo", 1.28, -2.0, -8); g, _ = test(k=1.02); act(s, f, [(0, dict(lean=-5, tilt=5, yaw=8)), (.30, dict(lean=-9, tilt=8)), (s.len + .3, dict(lean=-9, roll=2))], R=("l", 1.0, -.6, 2.1, (0, -.6, .5)), L=("w", .10, -3.0, 2.86, (-.5, -.3, .7), (0, -1, 0))); s.hooks.append(lambda t: (setattr(g, "location", (-.42, -2.95, 3.62)), setattr(g, "rotation_euler", RD(-6, 4 * math.sin(t * 40) * math.exp(-t * 3), 3)))); act(s, m, [(0, dict(lean=6, nod=0)), (.14, dict(lean=11, nod=-5)), (s.len + .3, dict(lean=15, nod=-8))], H=DOWN); feel(s, m, (-9, "furious")); feel(s, f, (-9, "terrified")); sweat(s, f, 6); pc(s, (.35, -10.4, 4.3), (.2, -9.2, 4.2), (-.08, -1.9, 3.45), 33, faces=[(1.15, -2, 3.9), (-1.2, -1.4, 3.9)])
def a2(s):
    m = sit(s, "mom"); glasses(m); g, _ = test(k=1.0); T = s.b["point"]; q = V(-.72, .30, TZ + .70); act(s, m, [(0, dict(lean=6)), (T, dict(lean=13, nod=-3, R=("w", .06, -.30, TZ + .55, (-1, -.05, 0), (0, 0, 1), "point"))), (T + .2, dict(R=("w", .34, -.30, TZ + .55, (-1, -.05, 0), (0, 0, 1), "point"))), (T + .35, dict(R=("w", .06, -.30, TZ + .55, (-1, -.05, 0), (0, 0, 1), "point"))), (s.len, dict(lean=17, nod=-5))], R=("w", 1.0, .6, TZ + 1.1, (-1, -.2, 0), (0, 0, 1), "point"), L=("w", -1.15, .95, TZ + .24, (.35, -.9, 0))); s.hooks.append(lambda t: (setattr(g, "location", q), setattr(g, "rotation_euler", RD(-6, 0, -8))))
    feel(s, m, (-9, "deadpan")); pc(s, (.5, -5.4, 4.3), (.35, -4.5, 4.2), (.05, .9, 3.5), 40, faces=[(X, 1.7, 4), (-.4, .5, 3)])


# ---------------------------------------------------------------- 2 stakes
def b1(s): f = sit(s); g, _ = test(k=1.0); act(s, f, [(0, dict(lean=4)), (.2, dict(lean=-4, nod=-4)), (s.len, dict(lean=-2, roll=4))], H=("t", .74, -1.02, .36, (-.25, -.5, .8), (0, -1, 0))); hold(s, f, g, "B", (0, -.20, .46), (-6, 0, 0)); feel(s, f, (-9, "proud"), (.9, "weak_smile")); pc(s, (.4, -5.8, 4.2), (.25, -5.0, 4.1), (X, .9, 3.45), 40, faces=[(X, 1.7, 4), (X, .7, 3)])
def b2(s):
    f = kid(5, (.80, .6, 0), -4, "huge_grin"); P = Phone(("cake",), (0, 0, 0), 2.2, id="ph"); inhand(s, f, P, "L", (-.70, -.30, -1.25), (-4, 0, -6)); act(s, f, beat(9, .2, lambda i, q: dict(roll=5 * q, dz=.05 * (q > 0), L=("l", -1.0, -.9, 2.85, (-.4, -.5, .7)), R=("l", 1.1, -.5, 3.0 + .15 * q, (0, -.2, 1))))); r = random.Random(3); O = [(SK.block("conf", (.09, .02, .09), (0, 0, -60), own("cf" + c[1:], c, .7, c), None, .01), r.uniform(-1.9, 2.1), r.random(), r.uniform(100, 500)) for c in FW * 6]
    s.hooks.append(lambda t: [(setattr(o, "location", V(x + .1 * math.sin(t * 6 + p * 9), -.4 + p, 6.4 - 4.6 * ((t * .8 + p) % 1))), setattr(o, "rotation_euler", RD(w * t, w * .6 * t, 0))) for o, x, p, w in O]); pc(s, (.3, -7.7, 4.2), (.2, -7.0, 4.1), (.05, 0, 3.5), 38, faces=[(.95, .3, 3.9)])
def b3(s): m = sit(s, "mom"); glasses(m); T = s.b["glare"]; act(s, m, [(0, dict(lean=4)), (T + .15, dict(lean=17, nod=-6)), (s.len, dict(lean=24, nod=-12))], H=("w", X + .9, .75, TZ + .24, (-.35, -.9, 0))); feel(s, m, (-9, "deadpan"), (s.len * .55, "furious")); g, _ = test(k=.8); g.rotation_euler = RD(-90, 0, 0); g.location = (X, -.05, TZ + .03); pc(s, (.35, -5.4, 4.1), (.25, -4.6, 4.0), (X, .9, 3.5), 40, faces=[(X, 1.5, 4)])


# ---------------------------------------------------------------- 3 red pen
def c1(s):
    f = sit(s); g, _ = test(k=1.05); g.rotation_euler = RD(-78, 0, 0); g.location = (X - .1, -.05, TZ + .16); p = SK.empty("rpen", (0, 0, 0)); E.cyl("rp_b", .07, 1.5, (0, 0, .15), FS.pmat("st_penr", "#E3121C", .35, .3), p, seg=16, bevel=.01); T = s.b["pen"]; act(s, f, [(0, dict(lean=6, nod=8)), (.35, dict(nod=0, yaw=-16)), (.65, dict(yaw=14)), (T, dict(yaw=0, nod=8, R=("w", .72, .25, TZ + 1.25, (-.4, -.8, .3)))), (s.len, dict(lean=13, nod=12, R=("w", .55, .15, TZ + .70, (-.4, -.8, -.1))))], R=("w", 1.0, .65, TZ + .62, (-.4, -.8, .1)), L=("w", -.75, .75, TZ + .30, (.35, -.9, 0))); hold(s, f, p, "R", (-.08, -.20, -.10), (18, 26, 0)); feel(s, f, (-9, "uhoh"), (.65, "smirk")); pc(s, (.5, -5.6, 5.0), (.3, -4.7, 4.9), (X, .7, 3.2), 40, faces=[(X, 1.6, 3.9)])
def c2(s):
    g, st = test(("f0", "f1", "f2", "f3"), 1.9); q = V(X, -.1, TZ + 1.28); g.location = q; g.rotation_euler = RD(-7, 0, 0); T, D = s.b["draw"], max(.7, s.len - .45); s.hooks.append(lambda t: st("f%d" % min(3, max(0, int((t - T) / D * 3.99 + .75 if t > T else 0)))))
    S_ = [[(.19, .26), (.26, .19), (.26, .50)], [(.47, .19), (.35, .33), (.47, .50), (.60, .33), (.455, .195)], [(.70, .20), (.61, .37), (.715, .51), (.825, .33), (.69, .21)]]
    def path(u): i = min(2, int(u * 3)); P = S_[i]; w = min(1, (u * 3 - i) / .85) * (len(P) - 1); j = min(len(P) - 2, int(w)); a, b = P[j], P[j + 1]; x, y = mix(a[0], b[0], w - j), mix(a[1], b[1], w - j); return g.matrix_world @ V(x - .5, -.05, .65 - y * 1.3)
    p = write(s, None, "R", path, T, D); f = sit(s); th = thumb("thumb", .62, 0); s.hooks.append(lambda t: (setattr(th, "location", p.location + V(.30, -.52, .48)), setattr(th, "rotation_euler", RD(14, -52, 0)))); act(s, f, [(0, dict(lean=-10))], H=DOWN); f.root.location.y += 60; s.P.clear(); s.F.clear()
    s.light((.3, -6, 4), (X, 0, 3), [(X, -.2, 3.2)]); s.camk(0, (.35, -5.4, 3.6), (X, -.1, 3.28), 42); s.camk(s.len, (.24, -4.8, 3.5), (X, -.1, 3.30), 42)
def c3(s): f = sit(s); g, _ = test(("f3",), .95); act(s, f, [(0, dict(lean=0)), (.2, dict(lean=-10, nod=-5, roll=5)), (s.len, dict(lean=-11))], R=("t", .62, -1.05, .62, (-.2, -.5, .8), (0, -1, 0)), L=mir(FIST)); hold(s, f, g, "R", (-.44, -.22, .52), (-6, -5, 0)); feel(s, f, (-9, "smirk")); pc(s, (.35, -5.0, 4.1), (.25, -4.4, 4.05), (X + .05, .9, 3.5), 40, faces=[(X, 1.7, 4)])


# ---------------------------------------------------------------- 4 the front window
def shop(k=1.75, at=WIN):
    hide("suv", "sedan", "red", "hyd", "post2"); g, st = gold(("f3",), at, k); return g, st
OUT = [(-1.55, -18.3, 156), (-.35, -19.3, 168), (1.0, -19.9, 176), (2.5, -19.9, -176), (3.85, -19.3, -168), (5.05, -18.3, -156)]
def d1(s):
    shop(2.3, WIN + V(0, -.5, -.35)); s.wake(); T = s.b["light"]; sp = _spot(WIN, (1.75, -20.5, 8.5), 2600, 26); s.hooks.append(lambda t: setattr(sp.data, "energy", 0 if t < T else 2600)); G = aunties([(-1.9, -18.0, 150), (-.80, -18.9, 160), (.15, -20.0, 168), (3.35, -20.0, -168), (4.30, -18.9, -160), (5.4, -18.0, -150)]); [(act(s, f, beat(9, .19, lambda i, q, k=k: dict(nod=-4, roll=3 * q * (-1) ** k, dz=.05 * (q > 0), R=("l", .55, -.95, 4.20, (-.2, -.5, .8)), L=mir(("l", .75, -.80, 3.95, (-.2, -.5, .8)))))), snap_phone(s, f, k, [T + .25 + k * .17, T + .95 + k * .11])) for k, f in enumerate(G)]
    cam(s, [(0, (1.5, -30.0, 9.8), (1.75, -16.0, 4.0), 40), (s.len, (1.7, -27.6, 9.2), (1.75, -16.0, 4.1), 40)], eye=(1.6, -24, 7))
def d2(s):
    shop(1.45, WIN + V(.75, 0, .25)); s.wake(); _spot(WIN + V(.3, 0, 0), (1.75, -20.5, 8.5), 600, 34); m = stand("mom", .75, -15.4, 4); act(s, m, [(0, dict(lean=0)), (.2, dict(lean=-5, nod=-6)), (.5, dict(roll=5)), (.9, dict(roll=-4))], R=("l", 1.05, -.60, 2.40, (.3, -.7, .5), (0, 0, 1), "flat"), L=mir(("l", 1.05, -.60, 2.25, (.1, -.8, .4), (0, 0, 1), "flat"))); feel(s, m, (-9, "huge_grin"), chat=(.02, s.len)); cam(s, [(0, (1.3, -22.0, 4.3), (1.45, -14.8, 3.75), 41), (s.len, (1.3, -21.2, 4.2), (1.45, -14.8, 3.8), 41)], eye=(1.4, -21, 6))
def d3(s):
    hide("suv", "sedan", "red"); s.wake(); _spot((1.75, -19.5, 3), (1.75, -14.0, 7.5), 1100, 80); G = aunties([(-.12, -19.0, 168), (1.75, -18.7, 180), (3.85, -19.1, -168), (-.75, -20.6, 170), (.92, -20.6, 176), (2.60, -20.6, -174)]); R_ = random.Random(2)
    for k, f in enumerate(G): f.root.location.z += 0 if k < 3 else .95; act(s, f, beat(9, .2, lambda i, q, k=k: dict(roll=4 * q * (-1) ** k, dz=.05 * (q * (-1) ** k > 0), R=("l", .80, .30, 1.78, (0, .3, -.8)) if k == 2 else ("l", .95, -.95, 2.75, (-.2, -.5, .8)), L=mir(("l", .55, -1.0, 2.60, (-.2, -.5, .8))) if k == 2 else mir(("l", .74 if k == 1 else 1.05, -1.15 if k == 1 else -.6, 2.25 + .1 * q, (0, -.3, 1)))))); snap_phone(s, f, k, [.1 + k * .13, .75 + ((k * 5) % 6) * .12], q="L" if k == 2 else "R"); feel(s, f, (-9, ("huge_grin", "huge_joy")[k % 2]))
    A.upd(); cam(s, [(0, (1.85, -14.15, 5.3), (1.85, -19.2, 3.40), 23), (s.len, (1.85, -14.5, 5.2), (1.85, -19.2, 3.45), 23)], eye=(1.75, -14.2, 6)); gone("awn_win")


# ---------------------------------------------------------------- 5 the teacher
def e1(s): f = stand("leo", .15, -2.6, 0); T = s.b["see"]; tr = K.get("tray", id="tr1"); act(s, f, [(0, dict(yaw=24, step=10)), (T + .2, dict(yaw=0, step=0, lean=-4)), (.7, dict(lean=-7, nod=-3)), (s.len, dict(lean=-6))], H=("t", 1.02, -1.05, .70, (-.1, -1, .1), (0, 0, 1))); hold(s, f, tr, "B", (0, -.35, -.02)); feel(s, f, (-9, "satisfied"), (T + .12, "uhoh"), (.75, "terrified")); pc(s, (.45, -8.9, 4.1), (.3, -8.1, 4.0), (.15, -2.6, 3.50), 40, faces=[(.15, -2.6, 3.9)])
def e2(s): gone("table_table4", "laid_table4", "chair_4"); gold(); _spot(FR, (.6, -1.5, 7.2), 500, 26); m = stand("miller", 0, 0, 0); m.root.location = V(4.75, .55, 0); K_ = [(i * .15, dict(dx=-1.9 * min(1, i * .15 / 1.1), dy=.35 * min(1, i * .15 / 1.1), rot=-40, step=22 * (-1) ** i, lean=3, H=("l", 1.0, -.3 * (-1) ** i, 1.85, (0, -.5, -.7)))) for i in range(9)]; m.root.rotation_euler.z = 0; act(s, m, K_); feel(s, m, (-9, "satisfied")); pc(s, (.6, -8.8, 4.7), (.75, -8.0, 4.6), (1.35, .8, 3.85), 35, faces=[(3.4, 1.6, 4)])
def e3(s): gold(); _spot(FR, (.6, -1.5, 7.2), 450, 26); m = miller(s); T = s.b["sit"]; act(s, m, [(0, dict(dz=.30, lean=9)), (T + .1, dict(dz=0, lean=2)), (T + .25, dict(nod=0)), (s.len - .16, dict(nod=-20, yaw=24))], H=TABLE_); feel(s, m, (-9, "satisfied"), (T + .35, "satisfied", None, (3, 4))); pc(s, (.6, -6.7, 4.6), (.65, -6.2, 4.6), (.75, 1.2, 3.95), 36, faces=[(X, 1.7, 4), tuple(FR + V(0, -.2, 0))])
def e4(s): f = stand("leo", .15, -2.6, 0); act(s, f, beat(12, .1, lambda i, q: dict(roll=2.5 * q, lean=-3, nod=-2, H=("l", 1.12, -.80, 3.35, (0, -.3, .95), (0, -1, 0), "flat")))); feel(s, f, (-9, "terrified", "OH")); sweat(s, f, 6); pc(s, (.35, -8.0, 4.0), (.2, -6.2, 3.95), (.15, -2.6, 3.75), 40, faces=[(.15, -2.6, 3.9)])


# ---------------------------------------------------------------- 6 forty minutes
def bigmenu(s, k=1.35): g, _ = leaf(("bigmenu",), 1.0, 1.3, "bm"); g.scale = (k,) * 3; return g
def wallshot(s, leo=(2.62, 1.25, -14), **kw):
    gone("table_table4", "laid_table4", "chair_4") if leo else None; g, st = gold(); _spot(FR, (.6, -1.5, 7.2), 420, 26); m = miller(s, dx=-.35); act(s, m, [(0, dict(lean=4, nod=9))], H=TABLE_) if kw.get("m", 1) else None; f = stand("leo", *leo); sweat(s, f, 5); return g, st, m, f
def f1(s):
    g, st, m, f = wallshot(s, (4.6, -.6, -14)); b = bigmenu(s, 1.30); D = .95; at = lambda t: V(3.60, -.30, 4.75).lerp(V(1.60, 1.55, 5.28), min(1, max(0, t / D)) ** .8)
    def k(i): u = min(1, i * .12 / D) ** .8; q = at(i * .12); return dict(dx=-1.98 * u, dy=1.85 * u, step=34 * (-1) ** i * (u < 1), lean=4, tilt=6, yaw=26, nod=-6, dz=.10 * (i % 2) * (u < 1), R=("l", 1.0, -.32, 1.78 + .10 * (i % 2) * (u < 1), (0, -.4, -.8)), L=("w", q.x + .52, q.y - .04, q.z - .30, (-.5, -.2, .8), (0, -1, 0)))
    act(s, f, [(i * .12, k(i)) for i in range(16)]); s.hooks.append(lambda t: (setattr(b, "location", at(t)), setattr(b, "rotation_euler", RD(-3, 7 * math.sin(t * 16) * (t < D), 0)))); feel(s, f, (-9, "terrified")); feel(s, m, (-9, "satisfied", None, (0, -3))); pc(s, (1.3, -9.4, 4.7), (1.25, -8.6, 4.6), (1.45, .8, 3.85), 34, faces=[(-.2, 1.7, 4)])
def f2(s):
    g, st, m, f = wallshot(s); b = bigmenu(s, 1.30); T = s.b["slap"]; act(s, f, [(0, dict(lean=-6)), (T, dict(lean=9, tilt=9, nod=-6)), (T + .15, dict(lean=5)), (T + .5, dict(yaw=22)), (s.len, dict(yaw=20, tilt=7))], R=DOWN, L=("w", 1.95, 1.75, 5.15, (-.5, -.2, .8), (0, -1, 0))); fly(s, b, [(0, (1.80, 1.7, 5.30), (-5, 10, -6)), (T, tuple(FR + V(0, -.45, -.02)), (0, -3, 0)), (9, tuple(FR + V(0, -.45, -.02)), (0, -3, 0))]); feel(s, f, (-9, "terrified", "OH"), (T + .5, "manic")); feel(s, m, (-9, "satisfied", None, (0, -3)), (T + .35, "confused", None, (3, 2))); act(s, m, [(0, dict(lean=4, nod=8)), (T + .2, dict(nod=8)), (T + .5, dict(nod=-3, yaw=16))], H=TABLE_); pc(s, (1.4, -9.2, 4.8), (1.45, -8.2, 4.7), (1.50, 1.0, 4.0), 36, faces=[(-.2, 1.7, 4)])
def f3(s):
    g, st, m, f = wallshot(s); T_ = [K.get("tray", id=f"tq{i}") for i in range(3)]; B_ = [P7.tea_cup(f"tc{i}") for i in range(3)]
    st = FS.pmat("st_traym", "#7E1B1B", .35, .1); [setattr(q, "material", st) for r_ in T_ for o in r_.children_recursive for q in o.material_slots]
    act(s, f, beat(9, .16, lambda i, q: dict(lean=-2, dx=.62, dy=-.3, tilt=4 * q, nod=-6, dz=.05 * (q > 0), R=("l", 1.42, -.60, 4.90 + .12 * q, (0, -.1, 1), (0, 1, 0), "flat"), L=("w", 2.26, 1.36, 4.80 + .03 * q, (-.5, -.2, .8), (0, -1, 0))))); H_ = f.props
    def go(t):
        A.upd(); P = [H_["handR"].matrix_world.translation + V(.06, 0, .74), H_["handL"].matrix_world.translation + V(0, 0, .16), f.head.matrix_world @ V(0, 0, f.CH + f.hh + .62)]
        for i, (o, c, p) in enumerate(zip(T_, B_, P)): a = t * (420 + 80 * i) * (-1) ** i; o.location = p; o.rotation_euler = RD(0, 7 * math.sin(t * 11 + i), a); o.scale = (.95,) * 3; c.location = p + V(.12 * math.cos(rad(a)), .12 * math.sin(rad(a)), .10); c.scale = (1.5,) * 3
    s.hooks.append(go); s.hooks.append(lambda t: (setattr(T_[1], "location", V(1.58 + 1.1 * (1 - sm(t / .30)), .84, 5.04 + .04 * math.sin(t * 14))), setattr(T_[1], "rotation_euler", RD(68, 6 * math.sin(t * 12), 0)), setattr(T_[1], "scale", (.92,) * 3), setattr(T_[0].rotation_euler, "x", rad(4)), [setattr(o, "location", V(0, 0, -60)) for o in (B_[1], T_[2], B_[2])])); feel(s, f, (-9, "terrified", "OH")); feel(s, m, (-9, "satisfied", None, (0, -3))); pc(s, (1.6, -9.5, 4.5), (1.7, -8.9, 4.4), (2.30, .9, 4.1), 33, faces=[(-.2, 1.7, 4)])
def f4(s):
    g, st, m, f = wallshot(s); T = max(.12, s.b["flip"]); s.hooks.append(lambda t: setattr(g, "rotation_euler", RD(0, 0, 180 * sm((t - T) / .32) + 14 * math.exp(-max(0, t - T - .32) * 5) * math.sin(max(0, t - T - .32) * 14)))); act(s, f, [(0, dict(lean=5, R=DOWN)), (T, dict()), (T + .3, dict(lean=-4)), (s.len, dict())], L=("w", 2.1, 2.0, 5.2, (-.4, .5, .5))); feel(s, f, (-9, "manic")); feel(s, m, (-9, "satisfied", None, (0, -3))); pc(s, (1.6, -7.3, 4.8), (1.5, -6.5, 4.9), (1.50, 1.2, 4.35), 36, faces=[(-.2, 1.7, 4)])
def f5(s):
    g, st, m, f = wallshot(s, m=0); T = s.b["turn"]; act(s, m, [(0, dict(yaw=0, lean=2)), (T, dict(yaw=0)), (T + .40, dict(yaw=44, nod=-14)), (s.len, dict(yaw=50, nod=-18))], H=TABLE_); act(s, f, beat(10, .09, lambda i, q: dict(roll=2 * q, dx=.15, dy=-1.0, lean=-6, nod=-4, R=("l", 1.12, -.80, 3.35, (0, -.3, .95), (0, -1, 0), "flat"), L=mir(DOWN)))); feel(s, f, (-9, "terrified")); feel(s, m, (-9, "confused")); pc(s, (1.2, -8.8, 4.7), (1.25, -7.6, 4.65), (1.35, 1.0, 3.95), 36, faces=[(-.2, 1.7, 4)])


# ---------------------------------------------------------------- 7 the plot twist
def g1(s):
    m = miller(s); g, _ = gold(k=.95); act(s, m, [(0, dict(nod=8)), (.3, dict(nod=-3, lean=3)), (.8, dict(roll=5)), (s.len, dict(roll=-3, lean=6))], H=("t", .80, -.98, .46, (-.3, -.7, .5), (0, -1, 0))); hold(s, m, g, "B", (0, -.20, .36), (-10, 0, 0)); feel(s, m, (-9, "smile"), (.25, "huge_grin"), chat=(.02, s.len)); pc(s, (.4, -5.9, 4.3), (.25, -5.0, 4.2), (X, .9, 3.4), 40, faces=[(X, 1.7, 4)])
def g2(s):
    N_ = tuple(f"s{i}" for i in range(6)); g, st = gold(N_, V(X, -.1, TZ + 1.40), 1.75); g.rotation_euler = RD(-7, 0, 0); T, D = s.b["sign"], max(.5, s.len - .35); s.hooks.append(lambda t: st("s%d" % min(5, max(0, int((t - T) / D * 5.99))))); path = lambda u: g.matrix_world @ (V(mix(-.36, .34, (u * 2) % 1 if u < 1 else 1), -.05, .65 - (.78 if u < .5 else .94) * 1.3 + .05 * math.sin(u * 60))); A.upd(); p = write(s, None, "R", path, T, D); th = thumb("thumb", .62, 0, ("st_cuffg", "#1F6B3A"), ("st_slvg", "#1F6B3A")); s.hooks.append(lambda t: (setattr(th, "location", p.location + V(.30, -.52, .48)), setattr(th, "rotation_euler", RD(14, -80, 0))))
    s.light((.3, -6, 4), (X, 0, 3), [(X, -.2, 3.2)]); s.camk(0, (.35, -5.7, 3.6), (X, -.1, 2.80), 42); s.camk(s.len, (.24, -5.1, 3.5), (X, -.1, 2.80), 42)
def g3(s):
    room_for(); m = miller(s); g, _ = gold(("s5",), k=.90); act(s, m, [(0, dict(lean=5)), (.25, dict(lean=-3, nod=-3)), (s.len, dict(roll=5))], H=("t", .78, -.98, .50, (-.2, -.5, .8), (0, -1, 0))); hold(s, m, g, "B", (0, -.20, .34), (-6, 0, 0)); feel(s, m, (-9, "huge_grin"), chat=(.02, s.len - .1)); f = stand("leo", 2.6, .35, -34); act(s, f, [(0, dict(lean=-4)), (.5, dict(lean=6)), (s.len, dict(lean=8))], H=("l", 1.05, -.4, 1.9, (0, -.5, -.7))); feel(s, f, (-9, "disbelief"), (.7, "huge_joy")); pc(s, (1.0, -7.3, 4.6), (.95, -6.6, 4.5), (1.0, .9, 3.5), 37, faces=[(X, 1.7, 4), (2.5, .1, 3.9)])
def g4(s):
    G = aunties([(-1.55, -2.5, 12), (.15, -2.9, 0), (1.85, -2.5, -12), (-.72, -1.2, 6), (1.02, -1.2, -6)]); gone("table_table4", "laid_table4", "chair_4")
    for k, f in enumerate(G): f.root.location.z += 1.1 if k > 2 else 0; claps(s, f, ph=k); feel(s, f, (-9, ("huge_joy", "huge_grin")[k % 2]))
    pc(s, (.4, -11.2, 5.0), (.25, -10.4, 4.9), (.15, -2.2, 3.75), 38, faces=[(.15, -2.8, 3.8)])


# ---------------------------------------------------------------- 8 relief
def h1(s):
    room_for(); f = sit(s); g, _ = gold(("s5",), k=.84); T = s.b["paper"]; m = stand("mom", 2.45, .10, -42); act(s, f, [(0, dict(lean=-3, dz=.05)), (.3, dict(lean=-7, nod=-6)), (T, dict(lean=-6, yaw=12)), (T + .2, dict(lean=-9, nod=0, yaw=0)), (s.len, dict())], H=("t", .80, -.98, .22, (-.3, -.6, .7), (0, -1, 0))); hold(s, f, g, "B", (0, -.20, .36), (-8, 0, 0)); feel(s, f, (-9, "huge_joy"), (T + .42, "uhoh"), chat=(.02, s.b["cut"]))
    act(s, m, [(0, dict(lean=3)), (T - .1, dict(lean=3)), (T + .14, dict(lean=10, nod=3)), (s.len, dict(lean=13, nod=4))], R=DOWN, L=("l", -.95, -.45, 1.9, (0, -.6, -.6))); feel(s, m, (-9, "deadpan")); pc(s, (1.0, -7.0, 4.6), (.95, -6.4, 4.5), (1.0, .9, 3.6), 39, faces=[(X, 1.7, 4), (2.6, -.1, 3.9)])


# ---------------------------------------------------------------- 9 Mei
def i1(s): m = stand("mom", .15, -2.6, 0); g, _ = leaf(("mei",), 1.0, 1.3, "wk"); g.scale = (.95,) * 3; act(s, m, [(0, dict(lean=2)), (s.len, dict(lean=6, nod=2))], R=("t", .50, -1.08, .50, (-.3, -.5, .8), (0, -1, 0)), L=("l", -.98, -.15, 1.95, (0, -.3, -.8))); hold(s, m, g, "R", (-.72, -.20, .50), (-5, 0, 4)); feel(s, m, (-9, "deadpan"), chat=(.02, s.len)); pc(s, (.4, -8.5, 4.0), (.32, -8.1, 3.9), (.15, -2.6, 3.0), 40, faces=[(.15, -2.6, 3.9)])
def i2(s):
    g, _ = leaf(("mei",), 1.0, 1.3, "wk"); g.scale = (1.9,) * 3; g.location = (X, -.1, TZ + 1.28); s.hooks.append(lambda t: setattr(g, "rotation_euler", RD(-7, 3 * math.exp(-t * 6) * math.sin(t * 30), 0))); T = s.b["ding"]; m = own("st_star", "#FFF3B0", 2.2, "#FFF3B0"); O = [SK.empty(f"gl{i}", (0, 0, -60)) for i in range(6)]
    for o in O: [setattr(SK.block("gl_b", (.05, .03, .62), (0, 0, 0), m, o, .01), "rotation_euler", RD(0, a, 0)) for a in (0, 90)]
    s.hooks.append(lambda t: [(setattr(o, "location", V(X + 1.0 * math.cos(i * 1.05 + .3), -.40, 2.45 + .75 * math.sin(i * 1.05 + .3))), setattr(o, "scale", (max(.001, math.sin(max(0, min(1, (t - T - i * .06) / .34)) * math.pi)),) * 3), setattr(o, "rotation_euler", RD(0, t * 90, 0))) for i, o in enumerate(O)]); s.light((.3, -6, 4), (X, 0, 3), [(X, -.2, 3.2)]); s.camk(0, (.35, -5.5, 3.6), (X, -.1, 3.12), 42); s.camk(s.len, (.24, -4.9, 3.5), (X, -.1, 3.14), 42)
def dumpl(s, f, q="R", k=1.5): d = K.get("dumpling", id="dmp"); d.scale = (k,) * 3; hold(s, f, d, q, (-.10, -.20, .14), (8, 0, 18)); return d
def i3(s):
    f = sit(s, "mei", dz_=0) if False else stand("mei", .75, -2.5, -4); act(s, f, beat(8, .22, lambda i, q: dict(roll=4 * q, nod=2 * q, dz=.02 * q)), R=("h", .56, -.86, .02, (-.6, -.3, .6), (0, -1, 0)), L=mir(("l", .75, -.5, 1.4, (0, -.6, -.6)))); dumpl(s, f, "R", 1.35); [s.face(f, i * .16, "satisfied", ("EH", "MBP")[i % 2]) for i in range(9)]; g, _ = leaf(("meib",), 1.0, 1.3, "wkb"); g.scale = (1.35,) * 3; s.hooks.append(lambda t: (setattr(g, "location", V(-.72, -3.0, 2.95 + .02 * math.sin(t * 5))), setattr(g, "rotation_euler", RD(-4, 3, 8)))); m = stand("mom", -2.55, -2.3, 24); act(s, m, [(0, dict())], R=("w", -1.62, -2.95, 2.20, (1, -.2, .3)), L=("l", -.98, -.15, 1.95, (0, -.3, -.8))); feel(s, m, (-9, "deadpan")); pc(s, (.2, -9.0, 3.6), (.15, -8.3, 3.5), (.05, -2.7, 2.75), 38, faces=[(.75, -2.6, 2.7)])
def i4(s):
    room_for(); m = stand("mom", -1.55, -1.7, 8); f = stand("leo", 2.65, -1.45, -10); k = stand("mei", .62, -2.75, 0); g, _ = leaf(("mei",), 1.0, 1.3, "wk"); act(s, m, [(0, dict(lean=2)), (s.len, dict(lean=5))], R=("t", .60, -1.04, .66, (-.2, -.3, .9), (0, -1, 0)), L=("l", -.98, -.15, 1.95, (0, -.3, -.8))); hold(s, m, g, "R", (-.72, -.20, .06), (-4, 0, 4)); feel(s, m, (-9, "deadpan"), chat=(.02, s.len)); T = s.b["drop"]; h, _ = gold(("s5",), k=.72); act(s, f, [(0, dict(lean=0)), (T, dict()), (T + .4, dict(lean=9, nod=8, H=("t", .74, -.90, .10, (-.3, -.7, .2), (0, -1, 0)))), (s.len, dict(nod=10))], H=("t", .74, -.98, .50, (-.3, -.6, .7), (0, -1, 0))); hold(s, f, h, "B", (0, -.20, .12), (-8, 0, 0)); feel(s, f, (-9, "uhoh"), (T + .2, "dead"))
    act(s, k, beat(9, .2, lambda i, q: dict(roll=4 * q, dz=.02 * q)), R=("h", .56, -.86, .02, (-.6, -.3, .6), (0, -1, 0)), L=mir(("l", .75, -.4, 1.35, (0, -.6, -.6)))); dumpl(s, k, "R", 1.3); [s.face(k, i * .16, "satisfied", ("EH", "MBP")[i % 2]) for i in range(10)]; pc(s, (.6, -11.4, 4.3), (.55, -10.9, 4.2), (.45, -1.9, 3.1), 31, faces=[(-.6, -1.9, 3.9), (1.55, -1.6, 3.9), (.5, -2.9, 2.6)])


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "room" for k in ALL}; KIND.update(d1="street", d2="street", d3="street")
import kinetics      # camera life
ALL = kinetics.live(ALL, dict(a2=dict(hit=("point",)), b3=dict(hit=(.03,)), e4=dict(snap="gasp"), f2=dict(hit=("slap",)), f5=dict(snap="turn"), i2=dict(hit=("ding",)), i4=dict(hit=("drop",))))
SHOW = {}; FINE = {"i3": ["Mom out"], **{k: [f"Aunt{i} {w}" for i in range(6) for w in ("blocked", "cropped", "rarely", "away")] + ["ap partly"] for k in ("d1", "d3", "g4")}}      # six aunties are a crowd
if os.path.exists(HERE + "/words23.json"): W.update(json.load(open(HERE + "/words23.json", encoding="utf-8")))
ALL = voiced(ALL, "23")
