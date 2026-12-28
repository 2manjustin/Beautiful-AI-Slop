"""The Wrong Sink (Episode 22): every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../../studio/scenes/library"))
from stage import *
def bib(f):
    """red dishwasher apron tied close to his body: waist band all around, two straps over the shoulders"""
    A.upd(); inv = f.torso.matrix_world.inverted(); B = max((o for o in f.torso.children_recursive if o.type == "MESH" and o.parent == f.torso), key=lambda o: o.dimensions.x * o.dimensions.z); P = [inv @ B.matrix_world @ V(*c) for c in B.bound_box]; (x0, x1), (y0, y1), (z0, z1) = [(min(q[k] for q in P), max(q[k] for q in P)) for k in range(3)]; w, h, y = x1 - x0, z1 - z0, y0 - .045
    m, dk = FS.pmat("s13_apron", "#A3202C", .75, .05), FS.pmat("s13_apron2", "#7C1620", .75, .05); g = SK.empty("bib", (0, 0, 0), f.torso); SK.block("bib_b", (w * .60, .07, h * .62), (0, y, z0 + h * .40), m, g, .05); SK.block("bib_s", (w * .84, .07, h * .42), (0, y, z0 + h * .02), m, g, .05); SK.block("bib_p", (w * .44, .06, h * .22), (0, y - .05, z0 + h * .22), dk, g, .04)
    SK.block("bib_w", (w + .07, y1 - y0 + .09, .12), (0, (y0 + y1) / 2, z0 + h * .22), dk, g, .03); [SK.block("bib_n", (.12, .06, h * .32), (s * w * .24, y + .005, z0 + h * .84), dk, g, .02) for s in (-1, 1)]; return g

def screen(s, pics, dt=.2, near=(8.3, 7.6), z=3.12, side=0):
    """the TV on the table of Booth Four fills the picture"""
    g, st = tv(pics, (X, .1, TZ)); flip(s, st, pics, dt) if dt else None; eye = (.3, -6, 4.0); s.light(eye, (X, .3, 3.0), [(X, 0, 3.1)]); s.camk(0, (.35 + side, .1 - near[0], 3.6), (X, .1, z), 43); s.camk(s.len, (.22 + side * .6, .1 - near[1], 3.5), (X, .1, z), 43); return g, st
def pc(s, a, b, at, lens=40, end=None, faces=(), at2=None): cam(s, [(0, a, at, lens), (end or s.len, b, at2 or at, lens)], faces, eye=(.3, -6, 4.3))
PAD_ = ("t", .54, -.98, .74, (-.45, -.80, .1))      # hands at the ends of a bigger controller
def headset(s, f): g, put_ = cans(f); s.hooks.append(lambda t: put_("ears")); return g
def flood(s, x=0, w=3.4, T=0., grow=(.6, 1.15), rise=.9):
    """the real sink: foam grows over the rim, water runs down its front"""
    at = (x, -.2, 0); sink(at, w); fm = foam("foam", 34, w * .92, 1.15, rise); fm.location = (x, -.25, 1.95); s.hooks.append(lambda t: setattr(fm, "scale", (mix(.9, 1.06, sm(t / s.len)), 1.1, mix(*grow, sm(t / s.len))))); f2_ = foam("foamb", 14, w * .8, .5, .55, 7, (.12, .24)); f2_.location = (x, -1.0, 0); s.hooks.append(lambda t: setattr(f2_, "scale", (1, 1, .3 + .9 * sm(t / 1.4)))); water(s, (x, -.2), w, T); bubbles(s, (x, -.5, 2.6), 18, rise=2.8, spread=w * .5)
def shelfs(): st = FS.pmat("sink_steel", "#A3A5A6", .30, .1, metallic=.75); [SK.block("bench", (1.5, 1.4, 2.1), (x, .1, 1.05), st, None, .05) for x in (-2.55, 2.55)]; dishes("dL", (-2.2, .15, 2.1), 15, 1); dishes("dR", (2.2, .15, 2.1), 11, 2)


# ---------------------------------------------------------------- 1 hook
def a1(s):
    """Leo in front of the TV that fires him; the first picture has his face and the words"""
    g, st = tv(("firedA",), (X, .1, TZ)); room_for(); g.scale = (.80,) * 3; g.location = (-1.05, -1.6, 2.50); SK.block("tvst", (2.4, .9, 2.45), (-1.05, -1.6, 1.225), FS.pmat("gal_wood", "#6B3F22", .55, .12, mottle=.08), None, .04); m = stand("mom", -1.05, -.75, 10, z=1.22); red(m); act(s, m, [(0, dict(lean=4, nod=-3)), (.30, dict(lean=9, nod=-7, tilt=5)), (s.len + .3, dict(lean=11, tilt=-5))], H=DOWN); feel(s, m, (-9, "smirk"), (.3, "huge_grin")); f = stand("leo", 1.42, -2.0, -10); c = controller(1.1); act(s, f, [(0, dict(lean=-6, nod=-3)), (.22, dict(lean=-9, roll=5, dz=.05)), (.44, dict(lean=-5, roll=-5, dz=0)), (.62, dict(lean=5, nod=-6)), (s.len + .3, dict(lean=9, nod=-8))], R=("l", 1.12, -.80, 3.30, (0, -.3, .95), (0, -1, 0), "flat"), L=("t", -.40, -1.02, .10, (.4, -.6, .4))); hold(s, f, c, "L", (.30, -.20, .06), (24, 0, 0)); feel(s, f, (-9, "terrified", "OH")); sweat(s, f, 5); pc(s, (.4, -10.4, 4.3), (.3, -9.2, 4.2), (.26, -1.6, 3.75), 36, faces=[(1.42, -2.0, 3.9), (-1.05, -1.3, 4)])
def a2(s):
    room_for(); m = sit(s, "mom"); red(m); mash(s, m, 1.15, lean=9, nod=3); feel(s, m, (-9, "locked_in"), (.35, "shouting"))
    f = stand("leo", 2.58, .45, -34); act(s, f, beat(9, .16, lambda i, q: dict(lean=6, nod=-4, yaw=-6 + 4 * q, R=("l", 1.12, -.80, 3.35, (0, -.3, .95), (0, -1, 0), "flat"), L=mir(DOWN)))); feel(s, f, (-9, "terrified", "OH"))
    pc(s, (1.1, -8.1, 4.5), (1.05, -7.5, 4.4), (1.32, .8, 3.42), 36, faces=[(X, 1.7, 3.9), (2.5, .1, 3.9)])


# ---------------------------------------------------------------- 2 stakes
def b1(s):
    f = sit(s); c = controller(1.35); act(s, f, [(0, dict(lean=-2, dz=.24, nod=-6)), (.28, dict(lean=-9, dz=-.04)), (.42, dict(dz=0)), (1.4, dict(nod=-2, roll=4))], H=PAD_); hold(s, f, c, "B", (0, -.24, .20), (62, 0, 0)); feel(s, f, (-9, "exhausted"), (.38, "huge_grin")); pc(s, (.4, -5.4, 4.2), (.2, -4.6, 4.1), (X, .9, 3.5), 40, faces=[(X, 1.7, 4)])
def b2(s): screen(s, ("car0", "car1", "car2"), max(.2, s.len / 3), (8.1, 7.7))
def b3(s): screen(s, ("wash0", "wash1", "wash2", "wash3", "wash4", "wash5"), max(.12, s.len / 6), (7.6, 6.7), side=-1.5)


# ---------------------------------------------------------------- 3 the loophole
def c1(s):
    room_for(); f = sit(s); mash(s, f, 1.15, lean=8, nod=2, yaw=-3); feel(s, f, (-9, "focused")); m = stand("mom", 3.75, 3.0, -30); act(s, m, [(0, dict(lean=4)), (.12, dict(lean=13, nod=-6)), (.5, dict(lean=9)), (1.2, dict(lean=12))], R=DOWN, L=("h", -.60, -.92, -.10, (.25, -.35, 1), (-1, .4, 0), "flat")); feel(s, m, (-9, "shouting"), chat=(.02, s.len)); pc(s, (1.0, -8.3, 4.5), (.95, -7.7, 4.4), (1.62, .9, 3.48), 36, faces=[(X, 1.7, 3.9), (3.6, 2.8, 3.9)])
def c2(s):
    f = sit(s); c = controller(1.1); T = s.b["shout"]; act(s, f, [(0, dict(yaw=0)), (.16, dict(yaw=24, lean=3, nod=-4)), (T, dict(lean=7)), (T + .12, dict(lean=10, nod=-7)), (s.len, dict(lean=7))], L=mir(("t", .30, -.98, .55, (-.55, -.75, .1))), R=("h", .74, -.92, -.16, (-.75, -.45, .55), (.5, -.6, .5), "flat")); hold(s, f, c, "L", (.30, -.18, .06), (30, 0, 0)); feel(s, f, (-9, "smirk"), (T, "shouting"), chat=(T, s.len - .1)); pc(s, (.4, -4.8, 4.2), (.2, -3.9, 4.1), (X + .1, 1.0, 3.62), 40, faces=[(X, 1.7, 4)])
def c3(s): kitchen_free(s); flood(s, 0, 3.4, -.35, (.55, 1.25)); shelfs(); cam(s, [(0, (.7, -7.2, 5.2), (.05, -.3, 2.45), 38), (s.len, (.3, -6.2, 4.9), (.05, -.3, 2.35), 38)], eye=(.5, -6.5, 5))


# ---------------------------------------------------------------- 4 sixty trays
def d1(s):
    m = stand("mom", .05, -2.5, 0); act(s, m, [(0, dict(dy=.5, step=14, lean=2)), (.10, dict(dy=0, step=0, lean=-3)), (s.len, dict(lean=0, nod=2))], R=("l", .55, -1.05, 1.42, (0, -1, .1)), L=("l", -.55, -1.05, 1.42, (0, -1, .1)))
    g, O = traytower(7); g.scale = (.98, .92, .94); hold(s, m, g, "B", (0, -.12, .17)); s.hooks.append(lambda t: [setattr(q.rotation_euler, "y", rad(1.6 * math.sin(t * 5 + i * .35))) for i, q in enumerate(O)]); feel(s, m, (-9, "deadpan"), (.14, "furious"), chat=(.1, s.len)); pc(s, (.25, -10.6, 3.9), (.2, -9.8, 3.9), (.05, -2.5, 3.30), 38, faces=[(-.15, -2.6, 3.9)])
def d2(s):
    room_for(); f = sit(s, dx=-.30); T = s.b["slam"]; g, O = traytower(9); g.scale = (.80, .86, .92); q = V(X + 1.02, -.20, TZ)
    c = controller(1.05); act(s, f, [(0, dict(lean=6)), (T, dict(lean=6)), (T + .08, dict(lean=-7, dz=.10, nod=-3)), (T + .35, dict(dz=0, lean=-4, yaw=-10)), (s.len, dict(yaw=-14))], H=PAD); hold(s, f, c, "B", (0, -.20, .10), (38, 0, 0)); feel(s, f, (-9, "focused"), (T + .03, "terrified"))
    m = stand("mom", 2.95, .25, -48); top = TZ + 9 * .20 * .92 + .10; K_ = [(T * u, dict(R=("w", X + 1.62, -.62, TZ + .05 + 1.5 * (1 - u * u), (-.6, .3, .1), (0, 0, 1), "flat"), L=("w", X + 1.12, -.25, top + 1.5 * (1 - u * u), (-1, -.2, 0), (0, 0, 1), "flat"), lean=4 + 9 * u)) for u in (0, .25, .5, .75, 1)]
    act(s, m, K_ + [(T + .3, dict(lean=9, nod=3, R=DOWN)), (s.len, dict(lean=11, R=DOWN))])
    s.hooks.append(lambda t: (A.upd(), setattr(g, "location", q + V(0, 0, max(0, m.props["handL"].matrix_world.translation.z - top) if t < T else 0)), setattr(g, "rotation_euler", RD(0, 2 * math.exp(-max(0, t - T) * 4) * math.sin(max(0, t - T) * 14) if t > T else 0, 6)))); feel(s, m, (-9, "furious"), chat=(.02, s.len - .1)); pc(s, (1.15, -8.5, 4.7), (1.1, -7.8, 4.6), (1.08, .7, 3.50), 36, faces=[(X + .3, 1.7, 3.9), (2.6, 0, 3.9)])


# ---------------------------------------------------------------- 5 boss mode
def e1(s):
    """Mom takes hold, both pull, she wins: the pull lasts long enough to be read"""
    room_for(); f = sit(s); T = s.b["grab"]; H = .30; m = stand("mom", 2.35, .35, -58); c = controller(1.25); P = V(X + .1, .85, TZ + .78); N = max(1, int((T - .04 - H) / .13)); pull = [(H + .13 * (i + 1), (-1) ** i) for i in range(N)]
    act(s, f, [(0, dict()), (H, dict(lean=3))] + [(t, dict(dx=-.10 * q, lean=2 - 4 * q, roll=4 * q)) for t, q in pull] + [(T + .10, dict(dx=0, lean=5, nod=-6, roll=0)), (T + .30, dict(lean=-6, nod=0, yaw=10, H=("l", .95, -.62, 2.95, (.2, -.2, 1), (0, -1, 0), "flat"))), (s.len, dict(yaw=12))], H=("t", .46, -1.0, .60, (-.4, -.85, .1)))
    act(s, m, [(0, dict(lean=6)), (H, dict(lean=17, R=DOWN, L=("w", X + .45, .72, TZ + .80, (-1, 0, 0))))] + [(t, dict(lean=15 - 4 * q, L=("w", X + .45 - .10 * q, .72, TZ + .80, (-1, 0, 0)))) for t, q in pull] + [(T + .20, dict(lean=-7, nod=-3, L=("l", -.70, -.95, 3.05, (0, -.5, .8)))), (s.len, dict(lean=0))], R=DOWN, L=("l", -.7, -.9, 2.4, (0, -1, .2)))
    def go(t): A.upd(); a = sum([f.props["hand" + q].matrix_world.translation for q in "RL"], V(0, 0, 0)) / 2 + V(0, -.20, .10); b = m.props["handL"].matrix_world.translation + V(-.14, -.27, .05); u = sm((t - T) / .12); c.location = a.lerp(b, u); c.rotation_euler = RD(38, 0, 20 * u)
    s.hooks.append(go); feel(s, f, (-9, "uhoh"), (H, "braced"), (T + .05, "terrified", "OH")); feel(s, m, (-9, "furious"), (T, "shouting"), chat=(.05, s.len)); pc(s, (1.0, -6.9, 4.5), (.95, -6.1, 4.4), (1.0, .9, 3.5), 38, faces=[(X, 1.7, 3.9), (2.2, .1, 3.9)])
def e2(s):
    m = sit(s, "mom"); red(m); mash(s, m, 1.2, dt=.0667, amp=.08, lean=11, nod=2); T = s.b["red"]; feel(s, m, (-9, "locked_in"), (T, "redder_locked_in")); pc(s, (.35, -4.6, 4.1), (.18, -3.2, 3.95), (X, 1.0, 3.55), 40, faces=[(X, 1.7, 4)])
def e3(s): screen(s, ("leave0", "leave1", "leave2"), max(.2, s.len / 3), (7.9, 7.2), side=1.5)


# ---------------------------------------------------------------- 6 she buys the shop
def f1(s):
    g, st = screen(s, ("ava", "avaF"), 0, (8.0, 7.2), side=-1.2); T = min(s.b["stamp"], s.len - .45); s.hooks.append(lambda t: (st("avaF" if t >= T else "ava"), setattr(g.rotation_euler, "x", rad(3 * math.exp(-max(0, t - T) * 9) * math.sin(max(0, t - T) * 40)) if t > T else 0)))
def f2(s): screen(s, ("boardA", "boardB"), .1667, (7.8, 7.0), z=2.86, side=1.3)
def f3(s):
    f = sit(s, dx=.25); printer((-.72, .0, TZ), 1.15, 14); slips(s, (-.72, -.1, TZ + .8), 17, 0, 2.2, up=3.0, k=.80, to=-.5); act(s, f, beat(12, .16, lambda i, q: dict(lean=-5, nod=-5 + 3 * q, yaw=7 * q, H=("t", .72, -1.05, .95 + .07 * q, (-.2, -.5, .9), (0, -1, 0), "flat")))); feel(s, f, (-9, "terrified", "OH"))
    g, _ = leaf(("slip2",), .52, .80, "stuck"); s.hooks.append(lambda t: (A.upd(), setattr(g, "matrix_world", f.head.matrix_world @ Matrix.Translation(V(.34, -f.hd / 2 - .07, f.CH + f.hh * .86)) @ Matrix.Rotation(rad(-14), 4, "Y") @ Matrix.Scale(.78, 4)) if t > .45 else setattr(g, "location", V(0, 0, -60)))); pc(s, (.4, -6.3, 4.4), (.25, -5.5, 4.3), (.05, .8, 3.45), 38, faces=[(X + .25, 1.7, 3.9)])


# ---------------------------------------------------------------- 7 the real kitchen
def stir(f, l, at):
    """the ladle goes from its bowl in the wok up through his hand"""
    A.upd(); d = (at - f.props["handR"].matrix_world.translation - V(0, -.10, 0)).normalized(); l.location = at - d * 1.62; l.rotation_mode = "QUATERNION"; l.rotation_quaternion = d.to_track_quat("Z", "Y")
def g1(s):
    f = stand("leo", -.35, 1.35); bib(f); w = s.S["wok"]; A.upd(); w.parent = None; w.location = V(.95, -.15, 2.16); w.scale = (1.05,) * 3; s.hooks.append(lambda t: P6.flame_at(s.S, t, .38 + .10 * math.sin(t * 7))); l = ladle(); puffs(s, lambda t: V(.9, .4, 4.4), 16, -1.3, .9, 1.7, 1.0)
    act(s, f, beat(int(s.len / .17) + 3, .17, lambda i, q: dict(lean=3 + 3 * q, nod=-3, yaw=9 * q, R=("w", 1.42, .30, 3.25 + .14 * q, (.2, -1, 0)), L=("h", -.82, -.30, .52, (0, .1, 1), (-1, -.3, 0), "flat")))); s.hooks.append(lambda t: stir(f, l, V(.95 + .10 * math.sin(t * 18), -.12, 2.66))); feel(s, f, (-9, "frantic"), (.5, "terrified"), chat=(.05, s.len)); sweat(s, f, 5); cam(s, [(0, (.7, -6.5, 4.7), (.28, .5, 3.65), 38), (s.len, (.5, -5.8, 4.6), (.28, .5, 3.68), 38)], eye=(.5, -6, 5))
def g2(s):
    kitchen_free(s); flood(s, 0, 3.2, -1.2, (.85, 1.30), .75); shelfs(); f = stand("leo", 0, 1.15); bib(f); sp = sponge(); act(s, f, beat(int(s.len / .1) + 3, .1, lambda i, q: dict(lean=3, nod=-9, roll=4 * q, R=("w", .55 + .22 * q, -.05, 3.25, (-.3, -1, 0)), L=("w", -.75, -.05 + .1 * q, 3.2 - .1 * q, (.3, -1, 0))))); hold(s, f, sp, "R", (-.05, -.22, -.12), (60, 0, 10)); feel(s, f, (-9, "terrified", "OH")); sweat(s, f, 5); cam(s, [(0, (.5, -7.0, 5.0), (0, .3, 3.2), 38), (s.len, (.3, -6.2, 4.9), (0, .3, 3.2), 38)], eye=(.4, -6, 5))
def g3(s): m = sit(s, "mom"); mash(s, m, 1.15, lean=8); headset(s, m); feel(s, m, (-9, "locked_in")); sipper(s, (-1.45, -2.6), 26, s.b["sip"], "R"); pc(s, (-.2, -10.0, 4.5), (-.3, -9.3, 4.4), (-.60, -.6, 3.45), 38, faces=[(X, 1.7, 3.9), (-1.45, -2.7, 3.9)])


# ---------------------------------------------------------------- 8 relief
def h1(s):
    room_for(); m = sit(s, "mom"); headset(s, m); f = stand("leo", 2.85, .25, -52); bib(f); T = s.b["finger"]; c = controller(1.15); K_ = beat(int(T / .1), .1, lambda i, q: dict(roll=q, R=("t", .40, -.98, .62 + .04 * q, (-.55, -.75, .1)), L=mir(("t", .40, -.98, .62 - .04 * q, (-.55, -.75, .1))))); act(s, m, K_ + [(T, dict()), (T + .10, dict(roll=0, L=("l", -1.50, -.66, 3.14, (-.35, -.1, 1), (-1, 0, 0), "flat"))), (T + .24, dict(L=("l", -1.32, -.70, 3.22, (.10, -.1, 1), (-1, 0, 0), "flat"))), (T + .38, dict(L=("l", -1.50, -.66, 3.14, (-.35, -.1, 1), (-1, 0, 0), "flat"))), (s.len, dict())], lean=8); hold(s, m, c, "R", (-.38, -.20, .10), (38, 0, 0)); feel(s, m, (-9, "locked_in"))
    act(s, f, [(0, dict(lean=3)), (T, dict(lean=14, nod=-3, L=("l", -.55, -1.3, 2.35, (0, -1, .1)))), (T + .15, dict(lean=5, nod=0)), (s.len, dict(lean=4))], R=("l", .9, -.4, 1.9, (0, -.6, -.6)), L=("l", -.6, -1.05, 2.3, (0, -1, .1))); feel(s, f, (-9, "weak_smile"), (T + .18, "uhoh"), chat=(.02, min(T + .1, s.b["cut"]))); pc(s, (.85, -8.2, 4.5), (.8, -7.6, 4.4), (.74, .9, 3.50), 36, faces=[(X, 1.7, 3.9), (2.3, 0, 3.9)])


# ---------------------------------------------------------------- 9 Mom works
def i1(s): m = sit(s, "mom"); headset(s, m); mash(s, m, 1.2, dt=.0667, lean=10, nod=2); feel(s, m, (-9, "locked_in"), chat=(.02, s.len)); pc(s, (.35, -4.3, 4.1), (.2, -3.4, 4.0), (X, 1.0, 3.62), 40, faces=[(X, 1.7, 4)])
GRIP = (-.3, -1, 0)
def foamy(s, f): fm = foam("fh", 7, .7, .5, .22, 4, (.10, .17)); s.hooks.append(lambda t: (A.upd(), setattr(fm, "matrix_world", f.head.matrix_world @ Matrix.Translation(V(.1, 0, f.CH + f.hh + .30)))))
def dripping(s, f, q="R", off=(-.05, -.24, -.12)):
    foamy(s, f); sp = sponge(); hold(s, f, sp, q, off, (60, 0, 10)); D = [SK.empty(f"dr{i}", (0, 0, -60)) for i in range(5)]; m = own("st_water", "#BFE9FF", .4, "#D6F1FF"); [setattr(E.sphere("dr_s", 1, (0, 0, 0), m, d, seg=12), "scale", (.05, .05, .075)) for d in D]
    def go(t):
        A.upd(); p = f.props["hand" + q].matrix_world.translation + V(*off)
        for i, d in enumerate(D): u = (t / .6 + i / 5) % 1; d.location = p + V(-.25 + .13 * i, -.05, -.15 - 1.5 * u * u)
    s.hooks.append(go); return sp
def i2(s): f = stand("leo", 1.75, -2.6, 4); bib(f); act(s, f, [(0, dict(nod=3)), (s.len, dict(nod=6, roll=5))], L=mir(DOWN), R=("t", .50, -1.08, 1.00, GRIP)); dripping(s, f); feel(s, f, (-9, "dead")); s.face(f, .45, "dead", None, (0, 0), 1.); s.face(f, .68, "dead"); pc(s, (1.95, -8.5, 3.8), (1.88, -8.2, 3.8), (1.70, -2.6, 3.42), 40, faces=[(1.75, -2.6, 3.9)])
def i3(s):
    f = stand("leo", 1.30, -2.3, 14); bib(f); g, O = traytower(26); g.location = (-1.0, -2.0, 0); g.scale = (1.05,) * 3; T = s.b["lean"]; s.hooks.append(lambda t: [setattr(q, "location", V((i * i * .0015) * sm((t - T) / .9) + .03 * math.sin(i * 1.7), .02 * math.sin(i * 2.3), i * .20)) or setattr(q.rotation_euler, "y", rad(i * .30 * sm((t - T) / .9))) for i, q in enumerate(O)]); act(s, f, [(0, dict()), (T + .2, dict(yaw=-22, nod=-10)), (s.len, dict(lean=-5, nod=-15, yaw=-24))], L=mir(DOWN), R=("t", .42, -1.05, .75, GRIP)); dripping(s, f); feel(s, f, (-9, "dead"), (T + .35, "uhoh")); pc(s, (.55, -11.9, 3.6), (.5, -11.0, 3.6), (.25, -2.2, 3.35), 36, faces=[(.95, -2.4, 3.9)])
def i4(s):
    room_for(); m = sit(s, "mom"); red(m); headset(s, m); T = s.b["look"]; c = mash(s, m, 1.15, dt=.1, lean=8, n=int(T / .1)); act(s, m, [(T + .02, dict()), (T + .16, dict(yaw=26, nod=1)), (s.len, dict(yaw=28, lean=10))], lean=8, H=PAD); feel(s, m, (-9, "locked_in"), (T + .08, "redder_deadpan", None, (2, 0)), chat=(.02, s.len)); f = stand("leo", 2.55, .15, -30); bib(f); act(s, f, [(0, dict(nod=4)), (T + .15, dict(nod=1, yaw=-8)), (s.len, dict(nod=0))], L=mir(DOWN), R=("t", .38, -1.08, .68, GRIP)); dripping(s, f); feel(s, f, (-9, "dead"), (T + .30, "uhoh")); pc(s, (1.3, -8.2, 4.5), (1.32, -7.6, 4.4), (1.35, .9, 3.48), 36, faces=[(X, 1.7, 3.9), (2.5, 0, 3.9)])


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "room" for k in ALL}; KIND.update(c3="kitchen", g1="kitchen", g2="kitchen")
import kinetics      # camera life
ALL = kinetics.live(ALL, dict(a2=dict(hit=(.05,)), d2=dict(hit=("slam",)), e1=dict(hit=("grab",)), e2=dict(snap="red"), f1=dict(hit=("stamp",)), i4=dict(snap="look")))
SHOW = {}; FINE = {}
if os.path.exists(HERE + "/words22.json"): W.update(json.load(open(HERE + "/words22.json", encoding="utf-8")))
ALL = voiced(ALL, "22")
