"""Big Game, Small Ring (special 04): the shots. Run studio/scenes/look.py in this folder to check them.
NOT BUILT YET: b1, b2, b3 (the picture at 0:02). They wait for the user's word on the new second line."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../../studio/scenes/library"))
from stage import *
def pc(s, a, b, at, lens=40, end=None, faces=(), at2=None, eye=(.3, -6, 4.3)): cam(s, [(0, a, at, lens), (end or s.len, b, at2 or at, lens)], faces, eye=eye)
def many(f, n, dt, fn, **o): return beat(int(n / dt) + 3, dt, fn)
KN = dict(dz=-.72, step=48)      # down on one knee
BOXH = dict(R=("l", .60, -1.02, 2.08, (-.4, -.7, .5)), L=("l", -.60, -1.02, 2.08, (.4, -.7, .5)))
def beau(s, x, y, rot=0): return stand("beau", x, y, rot, name="CUSTOMER")
def bride(s, x, y, rot=0): return stand("bride", x, y, rot, name="BRIDE")
def cheer(s, f, i=0, up=.16, dt=.17, mood="huge_joy", H=FIST, **o): act(s, f, beat(int(s.len / dt) + 3, dt, lambda k, q: dict(dz=up * ((k + i) % 2), roll=5 * q * (-1) ** i, nod=-4)), H=H, **o); feel(s, f, (-9, mood))
def row(y=-.35, n=12, k=.78, skip=()):
    """the twelve buckets on the table and the counter board in front of it"""
    G = [];
    for i in range(n):
        if i + 1 in skip: continue
        x = X + ((i % 6) - 2.5) * .98; g, _ = bucket12(i + 1, k, 7, f"b{i}", i); g.location = (x, y + (.62 if i < 6 else -.38), TZ + (.42 if i < 6 else .04)); G.append(g)
    SK.block("brd", (6.2, 1.0, .10), (X, y - .38, TZ - .02), FS.pmat("st_wood", "#C98F5A", .4, .2), None, .03); SK.block("brd2", (6.2, 1.0, .46), (X, y + .62, TZ + .18), FS.pmat("st_wood", "#C98F5A", .4, .2), None, .03); return G


# ---------------------------------------------------------------- 1 hook
def a1(s):
    b, O = bucket12(None, 1.75, 12); b.location = (X, -.2, TZ + .02); d = diamond(1.55); P, T = s.b["plop"], s.b["whip"]; top = V(X, -.35, TZ + 2.35)
    def go(t): u = min(1, t / P); q = V(1.55, -.9, 6.4).lerp(top, u) + V(0, 0, 1.1 * math.sin(math.pi * u) * .6); d.location = q if t < P else top + V(0, 0, -.62 * sm((t - P) / .5)); d.rotation_euler = RD(20 * math.sin(t * 5), 330 * u * .9, 40 * u)
    s.hooks.append(go); sparkle(s, d, (0, 0, .4), 6, .75, .05); wingrain(s, (X, -.3, TZ + 2.0), 6, P, 1.3, 3.0, 4, 1.2); puffs(s, lambda t: V(X, .2, TZ + 2.2), 8, 0, .35, 1.7, .7, "stm"); s.light((.3, -6, 4.8), (X, 0, 3.6), [(X, -.2, 3.6)]); [s.camk(*k) for k in ((0, (.45, -6.6, 4.9), (X + .1, -.2, 4.05), 38), (T, (.3, -5.7, 4.7), (X, -.2, 3.75), 38), (T + .12, (.5, -5.2, 4.5), (3.8, .3, 3.8), 38))]
def a2(s): f = stand("leo", .15, -2.6, 0); b, O = bucket12(None, 1.1); b.location = (.15, -4.1, 1.55); puffs(s, lambda t: V(.15, -4.0, 2.9), 6, 0, .22, .7, .5, "stm"); act(s, f, beat(int(s.len / .1) + 3, .1, lambda i, q: dict(roll=2.2 * q, lean=6, nod=7)), H=("h", .98, -.20, .16, (-.1, -.1, 1), (1, 0, 0), "flat")); feel(s, f, (-9, "terrified_shout", None, (0, -3))); sweat(s, f, 5); pc(s, (.35, -9.0, 4.4), (.2, -7.8, 4.3), (.15, -2.8, 3.45), 39, faces=[(.15, -2.6, 3.9)])


# ---------------------------------------------------------------- 3 the curtain
def c1(s):
    room_for(); gone("table_hero", "laid_hero"); f = stand("leo", .35, -1.4, 0, z=.75); SK.block("stool", (1.7, 1.2, .75), (.35, -1.4, .38), FS.pmat("st_wood2", "#4A2A18", .5, .15), None, .04); c = curtain(3.3, 5.7, "roll", 17); c.rotation_euler = RD(0, 0, 0); T = s.b["tape"]; act(s, f, beat(int(s.len / .16) + 3, .16, lambda i, q: dict(nod=-12, roll=3 * q, dz=.04 * (i % 2), R=("l", .92, -.75, 4.62 + .05 * q, (0, -.2, 1)), L=("l", -.92, -.75, 4.62, (0, -.2, 1))))); s.hooks.append(lambda t: setattr(c, "location", V(.35, -.55, 6.05)))
    tp = [SK.block("tp", (.34, .04, 1.1), (.35 + x * 1.6, -.76, 6.35), FS.pmat("st_tape", "#E9E4D2", .5, .2), None, .01) for x in (-.85, .85)]; [setattr(o.rotation_euler, "y", rad(9 * (-1) ** i)) for i, o in enumerate(tp)]; feel(s, f, (-9, "locked_in"), (T + .3, "manic")); pc(s, (.6, -9.6, 4.6), (.5, -8.6, 4.6), (.35, -1.6, 4.55), 37, faces=[(.35, -1.6, 4.6)])
def split(s, drop=None, w=2.3):
    """candles left, football right"""
    room_for(); gone("table_hero", "laid_hero"); c = curtain(w, 7.5); q = V(X + .1, -.9, 7.6); c.rotation_euler = RD(0, 0, 52); s.hooks.append(lambda t: (setattr(c, "location", q), setattr(c, "scale", (1, 1, max(.04, sm((t - drop) / .22))) if drop is not None else (1, 1, 1)))); return c
def c2(s):
    split(s, s.b["drop"]); b, d = beau(s, -2.65, -1.3, 34), bride(s, -1.22, -1.5, -22); act(s, b, [(0, dict(lean=3)), (s.len, dict(lean=5, roll=4))], H=("t", .30, -1.0, .55, (-.8, -.4, .3))); feel(s, b, (-9, "weak_smile")); act(s, d, [(0, dict(yaw=-20)), (s.len, dict(yaw=-24, roll=-5))], H=CHEST); feel(s, d, (-9, "satisfied")); [E.cyl(n, r, h, (-1.95, -3.0, z), FS.pmat("st_cur", "#B0101E", .75, .05), None, seg=28, bevel=.03) for n, r, h, z in (("ctop", .75, .12, 1.45), ("cleg", .14, 1.45, .72))]; [candle(p, 1.2, f"cd{i}") for i, p in enumerate(((-2.2, -3.0, 1.51), (-1.7, -3.1, 1.51)))]
    for i, (x, y, r) in enumerate(((1.75, -1.5, -14), (3.0, -.5, -20), (2.6, .9, -8))): cheer(s, fan(i, (x, y, 0), r), i)
    pc(s, (.4, -11.5, 4.9), (.3, -10.8, 4.8), (.15, -.6, 3.75), 31.5)
def c3(s): c = curtain(5.4, 7.0, folds=21); c.location = (X, -.8, 7.8); f = stand("leo", .15, -2.6, 0); T = s.b["proud"]; act(s, f, [(0, dict(nod=0)), (T + .2, dict(nod=-6, lean=-6, roll=4)), (s.len, dict(lean=-7, roll=-4))], R=("l", 1.25, -.25, 1.95, (-.8, -.3, .1)), L=mir(("l", 1.25, -.25, 1.95, (-.8, -.3, .1)))); feel(s, f, (-9, "proud"), (T + .2, "smirk")); pc(s, (.4, -9.0, 4.2), (.3, -8.1, 4.1), (.15, -2.6, 3.45), 39, faces=[(.15, -2.6, 3.9)])


# ---------------------------------------------------------------- 4 touchdown
def d1(s): room_for(); [cheer(s, fan(i, (x, y, z), r), i, .42, .16, H=("l", 1.10, -.45, 4.35, (0, -.15, 1), (0, -1, 0))) for i, x, y, z, r in ((0, -1.95, -1.6, 0, 10), (1, .25, -2.6, 0, 0), (2, 2.45, -1.6, 0, -10), (3, -.85, -.3, .95, 6), (4, 1.35, -.3, .95, -6))]; confetti(s, 20, (-2.2, 2.6), (-3, 0)); pc(s, (.5, -10.4, 4.5), (.4, -9.4, 4.5), (.25, -1.9, 3.85), 36, faces=[(.25, -2.6, 4)])
def d2(s):
    T = s.b["rip"]; room_for(); c = curtain(4.6, 6.6, folds=19); b = beau(s, -.55, -2.3, 14); x_, dd = ringbox(1.0); act(s, b, [(0, dict(KN, nod=-6)), (T + .2, dict(nod=-8)), (T + .32, dict(lean=12, nod=2, roll=8)), (s.len, dict(lean=9, roll=-4))], **BOXH); hold(s, b, x_, "B", (0, -.16, .08), (0, 0, 14)); feel(s, b, (-9, "weak_smile"), (T + .25, "shock")); F = [fan(i, (x, .2, 0), r) for i, x, r in ((0, 1.55, -14), (1, .35, 0), (2, -1.45, 14))]
    [act(s, f, [(0, dict(dy=1.0)), (T, dict(dy=.6, dz=.3)), (T + .2, dict(dy=-.6, dz=.15, lean=5)), (T + .45, dict(dz=.3, lean=2)), (T + .62, dict(dz=0)), (s.len, dict(dz=.2))], H=FIST) for f in F]; [feel(s, f, (-9, "huge_joy")) for f in F]
    s.hooks.append(lambda t: (setattr(c, "location", V(X + .5 * sm((t - T) / .4), -.75 - 1.0 * sm((t - T) / .5), 7.6 - 6.6 * max(0, t - T) ** 1.6 / .55)), setattr(c, "rotation_euler", RD(-10 * sm((t - T) / .3), 5 * sm((t - T) / .35), 0)), [(setattr(o.location, "z", -3.3 - (.10 + 2.1 * (i / 18) ** 1.5) * sm((t - T - .012 * i) / .30)), setattr(o.rotation_euler, "y", rad((2.5 * math.sin(i * .9) + 3) * sm((t - T) / .3))), setattr(o.location, "y", .10 * math.sin(i * .8) * sm((t - T) / .3))) for i, o in enumerate(sorted(c.children, key=lambda o: o.location.x))])); pc(s, (.4, -10.4, 4.5), (.3, -9.6, 4.3), (.15, -1.4, 3.35), 37, faces=[(-.5, -2.4, 3.2)])
def d3(s):
    L_ = row(-.6); d = diamond(1.5); T = s.b["launch"]; D = s.len - .10; b, _ = ringbox(1.2, False); s.hooks.append(lambda t: (setattr(b, "location", V(-1.75, -1.5, 3.2 + .3 * sm((t - T) / .2))), setattr(b, "rotation_euler", RD(0, -30 * sm((t - T) / .2), 24)))); u = lambda t: min(1, max(0, (t - T) / D)); s.hooks.append(lambda t: (setattr(d, "location", V(-1.55, -1.5, 3.8).lerp(V(1.55, -.8, 3.35), u(t)) + V(0, 0, 1.9 * math.sin(math.pi * u(t)))), setattr(d, "rotation_euler", RD(0, 560 * u(t), 50 * u(t))))); sparkle(s, d, (0, 0, .3), 6, .7, .05); pc(s, (.5, -7.8, 4.6), (.35, -7.1, 4.6), (X, -.4, 3.85), 37)
def d4(s): row(-2.3); f = beau(s, .15, -.6, 0); f.root.location.z += .4; act(s, f, beat(int(s.len / .11) + 3, .11, lambda i, q: dict(roll=3 * q, lean=4, nod=-2)), H=("h", .98, -.20, .16, (-.1, -.1, 1), (1, 0, 0), "flat")); feel(s, f, (-9, "terrified_shout"), chat=(.02, s.len - .25)); puffs(s, lambda t: V(.15, -2.2, 3.2), 8, 0, .25, .9, 1.8, "stm"); pc(s, (.4, -9.4, 4.7), (.3, -8.4, 4.6), (.15, -1.4, 3.45), 38, faces=[(.15, -.7, 3.9)])


# ---------------------------------------------------------------- 5 bucket twelve walks
def e1(s): room_for(); k = stand("mei", .05, -2.6, 0); T = s.b["point"]; act(s, k, [(0, dict(dz=0)), (T, dict(dz=.12, lean=4, R=("l", 1.32, -.60, 2.55, (.9, -.35, .15), (0, 0, 1), "point")))] + [(T + .14 * i, dict(dz=.10 * (i % 2), roll=4 * (-1) ** i)) for i in range(1, int(s.len / .14) + 3)], R=("l", .8, -.6, 1.9, (.4, -.6, .4), (0, 0, 1), "point"), L=("l", -.82, -.6, 2.2, (0, -.4, .9))); feel(s, k, (-9, "terrified"), chat=(.02, s.len)); pc(s, (.5, -8.0, 3.4), (.4, -7.0, 3.3), (.25, -2.6, 2.75), 39, faces=[(.05, -2.7, 2.9)])
def e2(s):
    s.wake(); hide("suv", "sedan", "red", "hyd", "post2"); f = stand("courier", 1.4, -17.4, 0); b, _ = bucket12(12, 1.35); D = s.len; act(s, f, [(i * .17, dict(dy=-1.9 * min(1, i * .17 / D), dx=.8 * min(1, i * .17 / D), rot=14, dz=.06 * (i % 2), step=20 * (-1) ** i, roll=5 * (-1) ** (i // 2), nod=-3)) for i in range(int(D / .17) + 3)], H=("t", .84, -.95, .28, (-.4, -.7, .4))); hold(s, f, b, "B", (0, -.42, -.52), (0, 0, 14)); feel(s, f, (-9, "satisfied")); fill((1.75, -18.5, 3.4), (.4, -25, 6.5), 900, 3); cam(s, [(0, (2.2, -28.4, 4.4), (1.85, -18.2, 3.55), 38), (s.len, (2.1, -27.6, 4.3), (1.95, -18.6, 3.5), 38)], eye=(1.6, -26, 6))
def e3(s):
    kitchen_free(s); m = stand("mom", 0, .8); SK.block("cnt", (6, 1.3, .16), (0, -.6, 1.92), FS.pmat("sink_steel", "#A3A5A6", .30, .1, metallic=.75), None, .04); g, _ = bucket12(None, .95, 8, "kb"); g.location = (-1.35, -.65, 2.0); w = wingrain(s, (1.2, -.5, 2.1), 9, 0, .8, 3.6, 7); K.lathe("fry", [(0, 0), (.62, 0), (.70, .42), (.64, .42), (.56, .06), (0, .06)], FS.pmat("st_pan", "#23262D", .4, .4), None).location = (1.2, -.6, 2.0); puffs(s, lambda t: V(1.2, -.4, 2.6), 9, 0, .4, 1.6, .5, "stm")
    act(s, m, beat(int(s.len / .15) + 3, .15, lambda i, q: dict(lean=9 + 2 * q, nod=3 * q, R=("l", 1.10, -.9, 3.2 + .2 * q, (.2, -.6, .8), (0, 0, 1), "flat"))), L=("l", -1.15, -.25, 1.95, (.8, -.3, .1))); feel(s, m, (-9, "furious"), chat=(.02, s.len)); cam(s, [(0, (.5, -7.4, 5.0), (0, .4, 3.5), 38), (s.len, (.3, -6.4, 4.8), (0, .4, 3.55), 38)], eye=(.5, -6.5, 5))


# ---------------------------------------------------------------- 6 the wing dive
def f1(s):
    gone("laid_table4", "chair_4", "table_table4"); f = stand("leo", 0, 0, 0); T = s.b["dive"]; D = s.len - T; act(s, f, [(0, dict(step=10)), (s.len, dict(step=22, roll=0))], nod=-16, yaw=-52, R=("l", .70, -.55, 4.7, (0, -.1, 1)), L=("l", -.95, -1.05, 3.55, (0, -.7, .7))); feel(s, f, (-9, "manic")); feel(s, f, (.4, "terrified_shout"))
    def go(t): u = min(1, max(0, (t - T) / D)); f.root.location = V(-4.1 + 2.7 * u, -.55, 3.0 + 1.0 * math.sin(math.pi * u) - .5 * u); f.root.rotation_euler = RD(76 + 14 * u, 0, 78)
    s.hooks.append(go); c = stand("courier", 2.55, -.9, -40); b, _ = bucket12(12, 1.0); act(s, c, [(0, dict(lean=2)), (T, dict()), (T + .2, dict(lean=-9, nod=-5))], H=("t", .84, -.95, .28, (-.4, -.7, .4))); hold(s, c, b, "B", (0, -.42, -.42), (0, 0, -40)); feel(s, c, (-9, "satisfied"), (T + .1, "shock")); pc(s, (.5, -11.0, 4.3), (.4, -10.3, 4.2), (X + .1, -.5, 3.55), 32)
def f2(s):
    room_for(); T = s.b["hit"]; c = stand("courier", 1.65, -1.2, -34); f = stand("leo", -1.0, -1.7, 48); b, O = bucket12(12, 1.05); q0, q1 = V(.85, -2.5, 1.15), V(.22, -2.85, 1.15); at = lambda t: q0.lerp(q1, sm((t - T) / .14)); s.hooks.append(lambda t: (setattr(b, "location", at(t)), setattr(b, "rotation_euler", RD(0, -9 * sm((t - T) / .14), 0))))
    act(s, f, [(0, dict(lean=26, dx=-1.1, nod=-12, R=("w", -.6, -2.6, 2.7, (.8, -.4, 0)), L=("w", -.9, -2.7, 2.2, (.8, -.4, 0)))), (T, dict(lean=22, dx=0, R=("w", .62, -2.1, 1.75, (.8, -.5, .1)), L=("w", -.32, -3.2, 1.70, (.8, -.1, .1)))), (T + .16, dict(lean=14, nod=-6)), (s.len, dict(lean=11, roll=5))]); act(s, c, [(0, dict(lean=2, H=("l", .7, -.9, 2.6, (0, -.7, .4)))), (T, dict()), (T + .12, dict(lean=-13, nod=-6, H=("l", 1.15, -.6, 3.1, (0, -.4, .9), (0, 0, 1), "flat"))), (s.len, dict(lean=-9))]); feel(s, f, (-9, "manic")); feel(s, c, (-9, "satisfied"), (T, "shock")); wingrain(s, (.45, -2.7, 2.2), 9, T, 1.5, 2.6, 3); pc(s, (.5, -10.0, 4.3), (.4, -9.0, 4.2), (.30, -1.8, 3.25), 38, faces=[(-.9, -2, 3.8), (1.6, -1.4, 3.9)])
def f3(s):
    f = sit(s); b, O = bucket12(12, .88, 9); b.location = (X, -.15, TZ + .02); act(s, f, beat(int(s.len / .11) + 3, .11, lambda i, q: dict(lean=9, nod=5, roll=3 * q, dz=.12, R=("w", X + .66 + .10 * q, .05, TZ + 1.10 + .18 * q, (-.8, -.4, -.4)), L=("w", X - .66 + .10 * q, .05, TZ + 1.10 - .18 * q, (.8, -.4, -.4))))); [wingrain(s, (X + q * 1.25, -.1, TZ + .9), 6, -.4, .55, 3.0, 12 + q) for q in (-1, 1)]; feel(s, f, (-9, "manic"), (.55, "frantic"), (1.0, "manic")); sweat(s, f, 6); pc(s, (.45, -6.4, 4.9), (.3, -5.4, 4.7), (X, .5, 3.55), 39, faces=[(X, 1.2, 4)])
def f4(s):
    f = sit(s); b, O = bucket12(12, .95, 8); b.location = (X - .95, -.15, TZ + .02); d = diamond(1.25); T = s.b["ding"]; act(s, f, [(0, dict(lean=12, nod=6, R=("w", X + .72, .1, TZ + 1.1, (-.3, -.6, .5)))), (T, dict(lean=-2, nod=-4, R=("w", X + .82, -.05, TZ + 2.0, (-.3, -.4, .8)))), (s.len, dict(lean=-3, roll=6))], L=("w", X - 1.0, .62, TZ + 1.0, (.3, -.8, .3))); hold(s, f, d, "R", (-.02, -.20, .42), lambda t: (0, 0, 14 * math.sin(t * 4))); sparkle(s, d, (0, 0, .3), 7, .62, .05, T); m = own("st_drip", "#D8430C", .3, "#C93A08"); O2 = [E.sphere("drp", .055, (0, 0, -60), m, None, seg=10) for _ in range(5)]
    s.hooks.append(lambda t: [setattr(o, "location", d.location + V(.07 * (i - 2), -.05, -.28 - 1.1 * ((t * 1.1 + i * .23) % 1) ** 2)) for i, o in enumerate(O2)]); feel(s, f, (-9, "locked_in"), (T, "huge_joy")); pc(s, (.45, -5.8, 4.4), (.35, -4.9, 4.3), (X + .1, .7, 3.6), 39, faces=[(X, 1.6, 4)])


# ---------------------------------------------------------------- 7 she says yes
def g1(s):
    room_for(); b, w = beau(s, -.82, -1.9, 32), bride(s, .98, -1.9, -30); T = s.b["yes"]; d = diamond(.45); act(s, b, [(0, dict(lean=3)), (s.len, dict(lean=6, roll=6))], R=("w", .10, -2.95, 2.55, (.5, -.6, .4)), L=("l", -.95, -.4, 1.9, (0, -.5, -.6))); act(s, w, [(0, dict(lean=0)), (.35, dict(lean=4, dz=.06)), (.55, dict(dz=0)), (.75, dict(dz=.07)), (.95, dict(dz=0)), (s.len, dict(lean=7, roll=-6))], L=("w", .52, -3.0, 2.70, (-.6, -.5, .5)), R=DOWN); hold(s, w, d, "L", (-.02, -.16, .32), (0, 0, 0)); sparkle(s, d, (0, 0, .12), 5, .36, .04); feel(s, b, (-9, "huge_grin")); feel(s, w, (-9, "huge_joy")); [candle(p, 1.2, f"cd{i}") for i, p in enumerate(((-1.75, -3.0, 0), (1.95, -3.0, 0)))]; confetti(s, 16, (-2.2, 2.4), (-1.2, .6)); pc(s, (.45, -9.0, 4.3), (.3, -7.9, 4.2), (.10, -1.9, 3.4), 38, faces=[(-.8, -2, 3.9), (.9, -2, 3.8)])
def g2(s): room_for(); b, w = beau(s, -1.22, -2.3, 10), bride(s, 1.52, -2.3, -10); cheer(s, b, 0, .12, .19, "huge_grin"); cheer(s, w, 1, .12, .19); [cheer(s, fan(i, (x, y, z), r), i, .2, .17) for i, x, y, z, r in ((0, -2.1, -1.0, 0, 14), (1, 2.35, -1.0, 0, -14), (2, -.95, -.3, .95, 6), (4, 1.1, -.3, .95, -6))]; confetti(s, 40, (-2.8, 3.1), (-3.2, .2), 6.8, 5.2); pc(s, (.5, -11.4, 4.8), (.4, -10.6, 4.7), (.15, -1.8, 3.85), 36, faces=[(-.6, -2.4, 4), (.9, -2.4, 3.9)])
def kneeler(s, x, y, rot, K_=None, box=1.0, **k): f = stand("leo", x, y, rot); act(s, f, K_ or [(0, dict(KN)), (s.len, dict())], **dict(KN, **BOXH, **k)); g, d = ringbox(box); hold(s, f, g, "B", (0, -.18, .06), (0, 0, rot)); return f, g
def g3(s): room_for(); T = s.b["kneel"]; f, g = kneeler(s, .15, -2.4, 0, [(0, dict(dz=0, step=8, lean=6, nod=10)), (T, dict(dz=-.05, step=10, lean=12)), (T + .3, dict(KN, lean=6, nod=6)), (T + .55, dict(lean=3, nod=0)), (s.len, dict(lean=5, roll=6))]); feel(s, f, (-9, "satisfied"), (T + .5, "huge_grin")); [cheer(s, q, i, .08, .2) for i, q in enumerate((fan(1, (-2.0, .3, 0), 10), bride(s, 2.2, .3, -10)))]; pc(s, (.45, -8.8, 3.7), (.3, -7.9, 3.5), (.15, -2.4, 2.95), 39, faces=[(.15, -2.5, 3.2)])
def h1(s): room_for(); T = s.b["freeze"]; f, g = kneeler(s, .15, -2.4, 0, [(0, dict(KN, lean=9, nod=8)), (.4, dict(lean=-2, nod=-3)), (T - .05, dict(lean=2, roll=5)), (T + .08, dict(lean=-6, nod=-13, roll=0)), (s.len, dict())]); feel(s, f, (-9, "exhausted"), (.4, "huge_grin"), (T, "terrified", None, (0, 4)), chat=(.05, s.b["cut"])); d = fill((.15, -2.6, 2.9), (.4, -7.5, 4.6), 0, 1.6, (1, .9, .7)); s.hooks.append(lambda t: setattr(d, "energy", 170 * sm((t - T) / .1))); pc(s, (.4, -8.2, 3.9), (.25, -6.4, 3.9), (.15, -2.4, 3.0), 40, faces=[(.15, -2.5, 3.2)])


# ---------------------------------------------------------------- 9 her dad
def dad(s, x, y, rot): return stand("crushdad", x, y, rot, name="DAD")
HIP = ("l", 1.62, -.30, 2.45, (-.8, -.3, .1)); CROSS = dict(R=HIP, L=mir(HIP))
def daughter(s, x, y, rot): c = stand("crush", x, y, rot, name="CRUSH"); act(s, c, [(0, dict(nod=2)), (s.len, dict(roll=5, nod=5))], R=("h", .60, -.68, -.12, (-.5, -.2, .8), (0, -1, 0), "flat"), L=("h", -.60, -.68, -.12, (.5, -.2, .8), (0, -1, 0), "flat")); feel(s, c, (-9, "shock")); return c
def i1(s): room_for(); d = dad(s, -.95, -1.5, 6); c = daughter(s, 2.05, -1.9, -10); T = s.b["step"]; act(s, d, [(0, dict(dy=.5, step=12)), (T + .2, dict(dy=0, step=0, dz=.04)), (T + .3, dict(dz=0)), (s.len, dict(lean=8, nod=7))], H=DOWN); feel(s, d, (-9, "furious", None, (0, -3)), chat=(.25, s.len)); pc(s, (.7, -8.6, 1.6), (.6, -7.9, 1.7), (.75, -1.7, 3.6), 29, faces=[(-.3, -2.2, 4.7), (1.6, -1.5, 3.8)])
def i2(s): room_for(); f, g = kneeler(s, .15, -2.4, 0, [(0, dict(KN, nod=-14, lean=-5))] + [(i * .1, dict(roll=2.4 * (-1) ** i)) for i in range(1, int(s.len / .1) + 3)]); feel(s, f, (-9, "terrified", None, (0, 4))); sweat(s, f, 7); pc(s, (.4, -7.6, 4.7), (.25, -6.3, 4.5), (.15, -2.4, 2.95), 40, faces=[(.15, -2.5, 3.2)])
def i3(s): d = dad(s, .15, -2.2, 0); act(s, d, [(0, dict(lean=6, nod=4)), (s.len, dict(lean=14, nod=8))], **CROSS); feel(s, d, (-9, "furious", None, (0, -4)), chat=(.02, s.len)); pc(s, (.35, -8.2, 3.5), (.2, -7.0, 3.5), (.15, -2.5, 4.35), 40, faces=[(.15, -2.8, 4.8)])
def i4(s):
    room_for(); gone("table_hero", "laid_hero"); d = dad(s, -1.95, -.6, 22); c = daughter(s, .45, -.9, -2); act(s, d, [(0, dict(lean=9, nod=10, yaw=14)), (s.len, dict(lean=13, nod=12))], H=DOWN); feel(s, d, (-9, "furious", None, (3, -4)), chat=(.02, s.len)); f, g = kneeler(s, 2.10, -2.5, -34, [(0, dict(KN, nod=-12, yaw=-14))] + [(i * .1, dict(roll=2.4 * (-1) ** i)) for i in range(1, int(s.len / .1) + 3)], 1.1); feel(s, f, (-9, "terrified_shout", None, (-3, 4))); sweat(s, f, 5); pc(s, (.6, -10.2, 3.2), (.45, -9.6, 3.2), (.28, -1.2, 3.3), 27.5, faces=[(-.9, -1.2, 4.6), (1.2, -2.6, 3.2), (.75, .3, 3.8)])


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "room" for k in ALL}; KIND.update(e2="street", e3="kitchen")
import kinetics      # camera life
ALL = kinetics.live(ALL, dict(a1=dict(hit=("plop",)), a2=dict(snap="gasp"), d1=dict(hit=("jump",)), d2=dict(hit=("rip",)), f2=dict(hit=("hit",)), h1=dict(snap="freeze"), i1=dict(hit=("step",)), i4=dict(hit=("dead",))))
SHOW = {}; FINE = {k: [f"Fan{i} {w}" for i in range(6) for w in ("blocked", "cropped", "rarely", "away", "out", "dark")] + ["Bride cropped", "Bride dark", "Crush blocked"] for k in ALL}      # the fans are a crowd
FINE["f1"] = FINE["f1"] + ["Courier blocked"]      # Leo flies past him
if os.path.exists(HERE + "/wordssp04.json"): W.update(json.load(open(HERE + "/wordssp04.json", encoding="utf-8")))
