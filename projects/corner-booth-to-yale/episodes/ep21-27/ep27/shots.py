"""Mysterious Era (Episode 27): every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../../studio/scenes/library"))
from stage import *
WY = 3.02      # front of the photo wall behind Booth Four
SPOTS = [(X + (c - 1.5) * 1.02, 6.55 - r * 1.26) for r in range(3) for c in range(4)]      # twelve photos, left to right, top to bottom
PICS = ("pf_noodles", "ph_box", "ph_noodles", "pf_broccoli", "ph_pot", "ph_dumpling", "ph_bath", "pf_box", "ph_broccoli", "pf_bath", "pf_dumpling", "pf_pot")
COLS = ("#D9A53A", "#2F6FB5", "#C01019", "#2F8F4E", "#F4EFE3", "#D9A53A")
def pc(s, a, b, at, lens=40, end=None, faces=(), at2=None, eye=(.3, -6, 4.3)): cam(s, [(0, a, at, lens), (end or s.len, b, at2 or at, lens)], faces, eye=eye)
def small(pic, i, k=1.): g, _ = frame((pic,), .74, .925, COLS[i % 6], f"ph{i}", glow=.62); g.scale = (k,) * 3; return g
def bigm(name="bm", pic="bigmenu", k=1.): g, _ = leaf((pic,), 1.0, 1.3, name); g.scale = (k,) * 3; return g
def gallery(s, covered=0, skip=(), lights=1.):
    """a wooden wall behind the booth with the twelve photos; the pennant hangs higher. covered = photos with a menu over them"""
    s.S["pennant"].location.z += 1.75; SK.block("gal_w", (4.9, .16, 5.2), (X, WY + .16, 5.15), FS.pmat("gal_wood", "#6B3F22", .55, .12, mottle=.08), None, .03); G, C = [], []; sp = bpy.data.lights.new("gal_l", "AREA"); sp.energy = 170 * lights; sp.size = 3.4; sp.color = (1, .92, .78); o = bpy.data.objects.new("gal_l", sp); bpy.context.scene.collection.objects.link(o); o.location = (X, WY - 2.6, 7.6); o.rotation_euler = (V(X, WY, 5) - o.location).to_track_quat("-Z", "Y").to_euler()
    m0 = bigm("cv") if covered else None
    for i, ((x, z), p) in enumerate(zip(SPOTS, PICS)):
        if i in skip: continue
        g = small(p, i, .96); g.location = (x, WY - .02, z); g.rotation_euler = RD(0, (-3, 2, -1, 3, 2, -2)[i % 6], 0); G.append(g)
        if i < covered: c = clone(m0, (x + .03, WY - .22, z)); c.rotation_euler = RD(0, (9, -7, 5, -11, 6, -4)[i % 6], 0); c.scale = (.80,) * 3; C.append(c)
    if m0: m0.location = (0, 0, -60)
    return G, C, sp
def ptr(s, m, tip, q="L"):
    """Mom's pointer: from her hand to tip(t)"""
    st = stick(.80); A.upd()
    def go(t): A.upd(); a = m.props["hand" + q].matrix_world.translation + V(0, -.12, 0); d = V(*tip(t)) - a; st.location = a; st.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); st.scale = (1.35, 1.35, d.length / 2.12)
    s.hooks.append(go); return st
def her(s, **k): return sit(s, "crush", name="CRUSH", **k)


# ---------------------------------------------------------------- 1 hook
def a1(s):
    """Leo throws himself in front of his own baby photo; his face and the photo are in the first picture"""
    room_for(); c = stand("crush", -1.95, -1.2, 16, name="CRUSH"); act(s, c, [(i * .16, dict(lean=3, roll=4 * (-1) ** i, yaw=16, nod=-3 * (i % 2))) for i in range(int(s.len / .16) + 3)], R=("l", .75, -1.0, 3.1, (.5, -.4, .8), (0, 0, 1), "point"), L=mir(DOWN)); feel(s, c, (-9, "huge_joy")); g, _ = frame(("ph_noodles",), .80, 1.0, "#D9A53A", "hero"); g.scale = (1.42,) * 3; g.location = (-.36, -2.0, 4.40); s.hooks.append(lambda t: setattr(g, "rotation_euler", RD(-4, 6 * math.exp(-t * 4) * math.sin(t * 28), 4))); f = stand("leo", 1.35, -2.1, -8); act(s, f, [(0, dict(lean=-4, tilt=7, R=("l", 1.10, -.80, 3.2, (0, -.3, .95), (0, -1, 0), "flat"))), (.25, dict(lean=5, tilt=-7)), (s.b["snap"] + .10, dict(lean=-8, tilt=8, dz=.05)), (s.len + .3, dict(lean=-6, roll=5, dz=0))], L=("w", .22, -2.85, 3.05, (-.6, -.3, .6), (0, -1, 0), "flat")); feel(s, f, (-9, "terrified", "OH")); sweat(s, f, 6); pc(s, (.55, -10.6, 4.4), (.45, -9.6, 4.3), (.0, -2.0, 3.70), 34, faces=[(1.55, -2.1, 3.9), (-.75, -1.8, 4.2)])
def cooly(s, f, slip=99, cross=False):
    """he leans on the table edge as if nothing mattered, and slips once"""
    a = ("w", 1.55, -.15, TZ + .26, (-.8, -.3, 0)); act(s, f, [(0, dict()), (slip, dict()), (slip + .10, dict(tilt=-17, nod=8, dx=-.12, dz=-.06, R=("l", .9, -.7, 2.9, (0, -.3, .9)))), (slip + .34, dict(tilt=-8, nod=-4, dx=0, dz=0, R=("h", .74, -.55, 1.0, (-.4, .1, 1), (0, -1, 0), "flat"))), (9, dict())], tilt=-10, roll=-5, nod=-5, L=a, R=("t", .52, -.98, .30, (-.5, -.6, -.3)))
def a2(s): room_for(); gallery(s); f = stand("leo", 2.35, -.35, -14); cooly(s, f, s.b["slip"]); sweat(s, f, 7); feel(s, f, (-9, "smirk"), (s.b["slip"] + .05, "uhoh"), (s.b["slip"] + .36, "smirk")); pc(s, (1.3, -7.0, 4.4), (1.35, -6.2, 4.3), (1.75, 0, 3.6), 38, faces=[(2.3, -.5, 3.9)])


# ---------------------------------------------------------------- 2 stakes
def hers(s, f, k=.80):
    m = bigm("hm", k=k); hold(s, f, m, "B", (0, -.18, .06), (-14, 0, 0)); return m
def b1(s): gallery(s); c = her(s); hers(s, c, .72); T = s.b["look"]; act(s, c, [(0, dict(nod=9)), (T, dict(nod=8)), (T + .25, dict(nod=-3, yaw=-10)), (s.len, dict(yaw=-14, roll=4))], H=("t", .70, -.98, .30, (-.3, -.6, .7), (0, -1, 0))); feel(s, c, (-9, "satisfied"), (T + .1, "smile", None, (-2, 0))); pc(s, (.5, -6.9, 4.4), (.35, -6.0, 4.3), (X, .9, 3.75), 40, faces=[(X, 1.7, 4)])
def b2(s): gone("div_rail"); ph = Phone(("cool", "cool2", "cool3"), (.10, -.30, TZ - .05), 3.2, (-6, 0, 0)); s.hooks.append(lambda t: ph.set(("cool", "cool2", "cool3")[min(2, int(t / .26))])); eye = (.3, -6, 4.0); s.light(eye, (.1, -.3, 3.3), [(.1, -.3, 3.4)]); s.camk(0, (.45, -6.6, 3.75), (.10, -.3, 3.3), 40); s.camk(s.len, (.22, -5.7, 3.7), (.10, -.3, 3.25), 40)
def b3(s):
    G, _, l = gallery(s); c = her(s); act(s, c, [(0, dict(nod=8)), (s.len, dict(nod=4))], H=TABLE_); feel(s, c, (-9, "smile")); [pop(s, g, s.b["lights"] + i * .055, .96) for i, g in enumerate(G)]; pc(s, (.5, -7.7, 5.2), (.3, -6.4, 5.2), (X, 1.6, 3.72), 36, faces=[(X, 1.7, 4)])


# ---------------------------------------------------------------- 3 flip it
def c1(s):
    room_for(); gallery(s, skip=(1, 2, 5, 6)); f = stand("leo", 1.25, -2.35, 24); g, _ = frame(("ph_dumpling",), .80, 1.0, "#D9A53A", "hero", back="ph_pot"); g.scale = (1.55,) * 3; q = V(-.45, -2.15, 4.25); T = s.b["spin"]; turn = lambda k: 180 * (math.floor(k) + sm((k % 1 - .39) / .22)); D = max(.6, s.len - T - .25); u = lambda t: sm((t - T) / D); s.hooks.append(lambda t: (setattr(g, "location", q), setattr(g, "rotation_euler", RD(0, 0, turn(5 * u(t)))))); PA.tube("cord", [(-.45, -2.15, 5.1), (-.45, -2.15, 9)], [.025] * 2, FS.pmat("e11_dark", "#33363D", .4, .2), None, 8, 8)
    act(s, f, [(0, dict(lean=4)), (T - .08, dict(lean=4, R=DOWN)), (T + .08, dict(lean=5, nod=8, R=DOWN)), (T + .3, dict(lean=3, nod=-5, R=DOWN)), (s.len, dict(lean=6))], R=DOWN, L=("w", .46, -2.75, 4.05, (-.7, -.3, .6))); sweat(s, f, 4); feel(s, f, (-9, "frantic"), (T + .15, "manic"), (T + D * .8, "uhoh")); pc(s, (.6, -10.0, 4.7), (.6, -9.2, 4.6), (.60, -2.2, 4.0), 38, faces=[(1.5, -2.3, 3.9), (-.3, -2.1, 4.3)])
def c2(s): g, _ = frame(("ph_pot",), .80, 1.0, "#D9A53A", "hero"); g.scale = (2.45,) * 3; g.location = (X, -.1, TZ + 1.50); s.hooks.append(lambda t: setattr(g, "rotation_euler", RD(-6, 5 * math.exp(-t * 5) * math.sin(t * 26), 0))); s.light((.3, -6, 4), (X, 0, 3), [(X, -.2, 3.2)]); s.camk(0, (.35, -6.0, 3.7), (X, -.1, 3.30), 42); s.camk(s.len, (.24, -4.8, 3.6), (X, -.1, 3.45), 42)
def horror(s, f): act(s, f, beat(int(s.len / .1) + 3, .1, lambda i, q: dict(roll=2.5 * q, lean=-3, nod=-2, H=("l", 1.12, -.80, 3.35, (0, -.3, .95), (0, -1, 0), "flat"))))
def c3(s): gallery(s); f = stand("leo", .15, -2.6, 0); horror(s, f); feel(s, f, (-9, "terrified", "OH")); sweat(s, f, 4); pc(s, (.35, -8.0, 4.0), (.2, -7.0, 3.95), (.15, -2.6, 3.75), 40, faces=[(.15, -2.6, 3.9)])


# ---------------------------------------------------------------- 4 the guided tour
def d1(s):
    room_for(); gallery(s); c = her(s); act(s, c, [(0, dict(nod=5)), (.35, dict(nod=-3, yaw=22)), (s.len, dict(yaw=20))], H=TABLE_); feel(s, c, (-9, "smile", None, (2, 0))); m = stand("mom", 3.85, .5, -36); T = s.b["stop"]; act(s, m, [(i * .12, dict(dx=-1.15 * min(1, i * .12 / T), dz=.05 * (i % 2) * (i * .12 < T), step=14 * (-1) ** i if i * .12 < T else 0, lean=2)) for i in range(5)] + [(T + .3, dict(step=0, dz=0, lean=-5, nod=-4)), (s.len, dict(roll=6))], L=("l", -.95, -.80, 2.6, (0, -.4, .9)), R=DOWN); ptr(s, m, lambda t: (X + mix(1.9, 1.5, sm(t / T)), 2.7, 3.80 + .06 * math.sin(t * 9))); feel(s, m, (-9, "huge_grin"), chat=(.02, s.len)); pc(s, (1.0, -8.2, 4.8), (.98, -7.4, 4.7), (1.05, .9, 3.75), 37, faces=[(X, 1.7, 4), (2.4, .3, 3.9)])
def exhibit(s, pic, side, col):
    """one photo close, Mom beside it with her pointer; side = +1: she stands on the right"""
    gone("table_table4", "laid_table4", "chair_4"); gallery(s); g, _ = frame((pic,), .80, 1.0, col, "hero"); g.scale = (1.9,) * 3; q = V(X - side * .72, -1.1, 4.05); T = s.b["tap"]; m = stand("mom", X + side * 1.30, -1.95, -side * 22); H_ = "L" if side > 0 else "R"; PA.tube("cord", [(q.x, q.y, q.z + 1.02), (q.x, q.y, 9)], [.025] * 2, FS.pmat("e11_dark", "#33363D", .4, .2), None, 8, 8); tap = lambda t: abs(math.sin((t - T) * 9)) * math.exp(-max(0, t - T) * 1.2) if t > T else 1
    s.hooks.append(lambda t: (setattr(g, "location", q), setattr(g, "rotation_euler", RD(-3, 2.5 * math.exp(-max(0, t - T) * 5) * math.sin(max(0, t - T) * 30), side * 7)))); a = ("l", -1.05, -.95, 2.45, (.3, -.8, .3)); act(s, m, [(i * .18, dict(roll=6 * (-1) ** i, nod=-3 * (i % 2), dz=.04 * (i % 2))) for i in range(int(s.len / .18) + 3)], lean=5, **({"L": a, "R": DOWN} if side > 0 else {"R": mir(a), "L": mir(DOWN)}))
    if side > 0: act(s, m, [(9, dict())], lean=5, L=a, R=DOWN)
    ptr(s, m, lambda t: q + V(side * .30, -.45 - .55 * tap(t), -.70), H_); feel(s, m, (-9, "huge_grin"), chat=(.02, s.len - .1)); pc(s, (.4, -9.0, 4.4), (.3, -8.1, 4.35), (X + side * .22, -1.2, 3.72), 38, faces=[(X + side * 1.3, -1.6, 3.9), tuple(q)])
def d2(s): exhibit(s, "ph_pot", 1, "#D9A53A")
def d3(s): exhibit(s, "ph_bath", -1, "#C01019")


# ---------------------------------------------------------------- 5 cover everything
def e1(s):
    gallery(s); c = her(s); act(s, c, [(0, dict(yaw=-24)), (s.len * .8, dict(yaw=24, lean=-6))], H=("t", .60, -.8, .9, (-.2, -.3, .9), (0, -1, 0))); feel(s, c, (-9, "disbelief")); f = stand("leo", -3.0, -1.9, 0); D = s.len * .95
    act(s, f, [(i * .1, dict(dx=6.1 * min(1, i * .1 / D), tilt=5 - 4 * (i % 2), lean=6, yaw=14, nod=4, dz=.07 * (i % 2), step=32 * (-1) ** (i // 2), H=("t", .56, -1.0, .55, (-.3, -.6, .7), (0, -1, 0)))) for i in range(int(D / .1) + 3)]); m = bigm(k=.95); m2 = bigm("bm2", k=.95); hold(s, f, m, "B", (.10, -.42, .18), (-4, 9, 0)); hold(s, f, m2, "B", (-.12, -.36, .22), (-4, -8, 0)); feel(s, f, (-9, "terrified")); sweat(s, f, 4); pc(s, (.4, -9.0, 4.6), (.3, -8.4, 4.5), (X, .5, 3.65), 34, faces=[])
def e2(s):
    room_for(); G, C, _ = gallery(s, 12); T = s.b["slap"]; Q = [c.location.copy() for c in C]; R_ = [tuple(math.degrees(a) for a in c.rotation_euler) for c in C]; when_ = [T + .35 * (i // 4) + .05 * (i % 4) for i in range(12)]
    def go(t):
        for c, q, r, w in zip(C, Q, R_, when_): u = min(1, max(0, (t - w + .14) / .14)); c.location = q + V(.5, -2.2, -1.2) * (1 - u) ** 1.5 if u > 0 else V(0, 0, -60); c.rotation_euler = RD(r[0] - 50 * (1 - u), r[1] + 40 * (1 - u), 0); c.scale = (.80 * (1 + .12 * math.exp(-max(0, t - w) * 14)),) * 3
    s.hooks.append(go); f = stand("leo", .15, -1.75, 178); s.hooks.append(lambda t: None); act(s, f, [(T + .35 * i + d, dict(dx=(-.85, 1.0, -.1)[i], tilt=(-1) ** i * 9, dz=(.75 if d == 0 else .42), H=("l", .95, -.75, (3.6 if d == 0 else 2.6), (0, -.6, .8), (0, 0, 1), "flat"))) for i in range(3) for d in (0, .2)] + [(T + 1.05, dict(rot=-90)), (T + 1.18, dict(rot=-180, dx=.05, dz=0, tilt=0, H=DOWN)), (s.len, dict(lean=-3))]); sweat(s, f, 6); feel(s, f, (-9, "frantic"), (T + 1.0, "weak_smile")); pc(s, (.5, -7.8, 5.2), (.35, -7.0, 5.0), (X, 1.4, 4.75), 38, eye=(.3, -6, 5), at2=(X, 1.4, 3.55))
def e3(s): gallery(s, 12); m = stand("mom", .15, -2.6, 0); g, _ = frame(("ph_broccoli",), .80, 1.0, "#2F8F4E", "hero"); g.scale = (1.15,) * 3; act(s, m, [(0, dict(roll=6)), (.3, dict(roll=-6, lean=4)), (.65, dict(roll=7)), (1.1, dict(roll=-4))], R=("t", .60, -.98, .62, (-.3, -.6, .7), (0, -1, 0)), L=("h", -.92, -.30, -.02, (.1, -.1, 1), (-1, 0, 0), "flat")); hold(s, m, g, "R", (-.76, -.20, .26), (-6, 0, 4)); feel(s, m, (-9, "huge_joy"), chat=(.1, s.len)); pc(s, (.4, -8.6, 4.0), (.3, -7.8, 4.0), (.15, -2.6, 3.05), 40, faces=[(.15, -2.6, 3.9)])
def e4(s): gallery(s, 12); c = her(s); act(s, c, [(0, dict(yaw=-36, nod=-6)), (.35, dict(yaw=36, nod=-6)), (.75, dict(yaw=-14, nod=-8)), (s.len, dict(yaw=0, nod=0))], H=TABLE_); feel(s, c, (-9, "confused", None, (-3, 2)), (.25, "confused", None, (3, 2)), (.8, "weak_smile")); pc(s, (.4, -6.2, 4.4), (.25, -5.2, 4.3), (X, .9, 3.85), 40, faces=[(X, 1.7, 4)])


# ---------------------------------------------------------------- 6 ironic art
def crossed(f, dy=0): return dict(R=("t", -.42, -.86, .64 + dy, (-1, .25, .1), (0, 0, 1)), L=("t", .40, -1.10, .40 + dy, (1, .1, .15), (0, 0, 1)))
def f1(s): room_for(); gallery(s, 12); f = stand("leo", 2.32, -.35, -6); act(s, f, [(0, dict(tilt=0)), (.35, dict(tilt=-13, roll=-6, nod=-6)), (s.len, dict(tilt=-12))], R=("l", 1.42, -.30, 2.30, (-.8, -.3, .1)), L=("w", 1.50, -.35, TZ + .26, (-.6, -.7, 0))); sweat(s, f, 8); feel(s, f, (-9, "smirk"), chat=(.15, s.len)); c = her(s, dx=-.55); act(s, c, [(0, dict(yaw=16))], H=TABLE_); feel(s, c, (-9, "smile", None, (3, 0))); pc(s, (1.0, -7.8, 4.5), (1.0, -7.0, 4.4), (1.02, .5, 3.65), 38, faces=[(-.2, 1.7, 4), (1.7, -.4, 3.9)])
def f2(s): gallery(s, 12); c = her(s); T = s.b["bite"]; act(s, c, [(0, dict(yaw=12)), (T, dict(yaw=10)), (T + .2, dict(nod=7, yaw=4, roll=5)), (s.len, dict(nod=3, roll=-4))], L=mir(TABLE_), R=("h", .42, -.98, -.34, (-.5, -.2, .8), (0, -1, 0), "flat")); feel(s, c, (-9, "weak_smile"), (T + .1, "huge_grin")); pc(s, (.35, -5.0, 4.2), (.2, -4.2, 4.1), (X, .9, 3.65), 40, faces=[(X, 1.7, 4)])
def f3(s):
    G, C, _ = gallery(s, 12); f = stand("leo", .35, -2.4, 0); T = s.b["slip"]; act(s, f, [(0, dict(tilt=-6, roll=-5)), (T + .3, dict(tilt=-6, yaw=0)), (T + .5, dict(yaw=-10, nod=-4)), (s.len, dict(yaw=-8, tilt=-8))], H=DOWN); sweat(s, f, 10); k = C[3]; q = k.location.copy(); s.hooks.append(lambda t: (setattr(k, "location", q + V(.25 * max(0, t - T), -.15, -3.2 * max(0, t - T) ** 2)), setattr(k, "rotation_euler", RD(-60 * min(1, max(0, t - T) * 2), 6 + 60 * max(0, t - T), 0)))); feel(s, f, (-9, "smirk"), (T + .2, "uhoh"), (T + .6, "weak_smile"), chat=(.02, s.len - .3)); pc(s, (.4, -8.6, 4.2), (.3, -7.6, 4.2), (.15, -2.2, 3.95), 40, faces=[(.35, -2.5, 3.9)])


# ---------------------------------------------------------------- 7 she likes it
def g1(s): gallery(s, 12, skip=()); c = her(s); g, _ = frame(("ph_dumpling",), .80, 1.0, "#D9A53A", "hero"); g.scale = (1.05,) * 3; act(s, c, [(i * .2, dict(roll=5 * (-1) ** i, nod=-4 * (i % 2), dz=.03 * (i % 2), lean=2)) for i in range(int(s.len / .2) + 3)], H=("t", .74, -.98, .34, (-.3, -.6, .7), (0, -1, 0))); hold(s, c, g, "B", (0, -.20, .42), (-8, 0, 0)); feel(s, c, (-9, "huge_joy"), (.45, "huge_grin"), chat=(.3, s.len - .1)); pc(s, (.4, -6.2, 4.3), (.2, -4.7, 4.1), (X, .9, 2.62), 40, faces=[(X, 1.7, 4), (X, .6, 3.1)])
def g2(s):
    room_for(); gallery(s, 12); c = stand("crush", .75, -1.6, 24, name="CRUSH"); T = s.b["take"]; m = bigm("tk", "bigmenu", .72)
    act(s, c, [(i * .13, dict(dx=1.9 * sm((i * .13 - T) / .85), dy=-.3 * sm((i * .13 - T) / .85), rot=26 * sm((i * .13 - T) / .4), step=(18 * (-1) ** i if i * .13 > T else 0), yaw=-18, L=("l", -.95, -.35, 1.9, (0, -.5, -.7)), R=("l", .72, -.95, 3.25 + .12 * (-1) ** i, (-.2, -.3, .9), (0, -1, 0)))) for i in range(int(s.len / .13) + 3)]); hold(s, c, m, "R", (-.12, -.52, .20), (-4, 6, 10)); feel(s, c, (-9, "huge_grin"), chat=(.02, s.len)); f = stand("leo", -1.05, -.6, 24); act(s, f, [(0, dict(lean=2)), (s.len, dict(lean=5, roll=5))], H=DOWN); feel(s, f, (-9, "weak_smile")); pc(s, (.4, -10.2, 4.4), (.8, -9.8, 4.4), (.80, -1.0, 3.45), 36, faces=[(-1, -.7, 3.9)])
def g3(s): gallery(s, 12); f = stand("leo", .15, -2.6, 0); T = s.b["sigh"]; act(s, f, [(0, dict(dz=.07, lean=-3, nod=-5)), (T + .25, dict(dz=0, lean=10, nod=7)), (s.len, dict(lean=9))], H=DOWN); feel(s, f, (-9, "braced"), (T, "satisfied")); pc(s, (.35, -8.5, 4.0), (.25, -7.9, 4.0), (.15, -2.6, 3.55), 40, faces=[(.15, -2.6, 3.9)])


# ---------------------------------------------------------------- 8 which menu
def h1(s):
    gallery(s, 12); f = stand("leo", .15, -2.6, 0); T = s.b["freeze"]; act(s, f, [(0, dict(nod=-6, dz=.06, R=("h", .10, -.86, 1.12, (-1, -.1, .25), (0, -1, 0), "flat"))), (T - .08, dict(nod=2, dz=0, lean=4, R=("h", .86, -.80, .92, (-.8, -.2, .5), (0, -1, 0), "flat"))), (T + .14, dict(lean=-6, nod=-2, R=DOWN)), (T + .45, dict(lean=9, nod=2)), (s.len, dict(lean=13))], L=mir(DOWN)); feel(s, f, (-9, "satisfied"), (T, "uhoh"), (T + .5, "terrified"), chat=(.02, s.b["cut"])); pc(s, (.4, -8.7, 4.0), (.2, -6.0, 3.95), (.15, -2.6, 3.7), 40, faces=[(.15, -2.6, 3.9)])


# ---------------------------------------------------------------- 9 five thousand menus
def i1(s): gallery(s, 12); f = stand("leo", .15, -2.6, 0); horror(s, f); feel(s, f, (-9, "terrified"), (s.b["yell"] - .04, "terrified"), chat=(s.b["yell"], s.len)); pc(s, (.35, -8.2, 4.0), (.15, -6.3, 3.95), (.15, -2.6, 3.75), 40, faces=[(.15, -2.6, 3.9)])
def i2(s): c = stand("crush", .15, -2.3, 0, name="CRUSH"); act(s, c, [(i * .2, dict(roll=5 * (-1) ** i, nod=-4 * (i % 2), dz=.04 * (i % 2))) for i in range(int(s.len / .2) + 3)], H=("t", .98, -.90, .10, (-.3, -.6, .7), (0, -1, 0))); m = bigm("cov", "cover", 1.62); hold(s, c, m, "B", (0, -.24, .10), (-8, 0, 0)); feel(s, c, (-9, "huge_joy")); pc(s, (.45, -9.2, 4.0), (.25, -7.9, 3.6), (.15, -2.6, 3.25), 40, faces=[(.15, -2.4, 4.0)], at2=(.15, -2.8, 2.85))
def pile(at, n, seed=1, k=.9):
    """a tall stack of new menus, the cover on top and one leaning on its front"""
    r = random.Random(seed); g = SK.empty(f"pile{seed}", at); m = FS.pmat("st_stk", "#B3141E", .5, .1); w = FS.pmat("st_paper", "#FBFAF5", .8, 0); [setattr(SK.block("pl", (1.0, 1.3, .13), (r.uniform(-.05, .05), r.uniform(-.05, .05), .07 + i * .14), m if i % 2 else w, g, .012), "rotation_euler", RD(0, 0, r.uniform(-6, 6))) for i in range(n)]; g.scale = (k,) * 3; g["prop"] = "pile"; return g
def fcover(at, k, rot): m = bigm(f"fc{at[0]:.1f}{at[2]:.1f}", "cover", k); m.location = at; m.rotation_euler = RD(*rot); return m
def i3(s): gone("table_table4", "laid_table4", "chair_4"); g = sipper(s, (.15, -2.3), 0, s.b["slurp"], "R"); pile((-1.15, -2.7, 0), 17, 3); fcover((-1.15, -3.32, 1.25), .82, (-6, 3, 0)); m = bigm("gv", "cover", .85); hold(s, g, m, "L", (-.18, -.40, .22), (-5, -4, 0)); K_ = [(kid(1, (2.05, -1.7, 0), -26, "huge_grin"), .95), (kid(7, (-1.75, -.9, 0), 22, "huge_grin"), 1.0)]; [(act(s, f, [(0, dict(nod=5)), (.4, dict(nod=-2, roll=5)), (s.len, dict(roll=-4))], H=("t", .70, -.98, .32, (-.3, -.6, .7), (0, -1, 0))), hold(s, f, bigm(f"km{i}", "cover", .78), "B", (0, -.20, .12), (-6, 0, 0))) for i, (f, _) in enumerate(K_)]; pc(s, (.4, -10.4, 4.2), (.3, -9.7, 4.1), (.15, -2, 3.3), 33, faces=[(.15, -2.4, 3.8)])
def i4(s):
    gone("table_table4", "laid_table4", "chair_4"); f = stand("leo", .15, -2.0, 0); horror(s, f); feel(s, f, (-9, "terrified"), chat=(.02, s.len)); [pile(a, n, i + 5) for i, (a, n) in enumerate((((-1.30, -2.3, 0), 24), ((1.62, -2.2, 0), 28), ((-.55, -3.2, 0), 9), ((.85, -3.3, 0), 11)))]; fcover((-1.30, -2.95, 2.1), .86, (-5, 3, 4)); fcover((1.62, -2.85, 2.3), .86, (-5, -3, -4)); fcover((.15, -3.95, .85), 1.0, (-10, 2, 0)); m0 = bigm("rn", "cover", .5); R_ = random.Random(6); O = [(clone(m0, (0, 0, -60), 0, .5), R_.uniform(-2.3, 2.6), R_.random(), R_.uniform(-1, 1)) for _ in range(12)]; m0.location = (0, 0, -60)
    s.hooks.append(lambda t: [(setattr(o, "location", V(x, -1.4 + 1.2 * abs(a), 7.0 - 4.6 * ((t * .75 + p) % 1))), setattr(o, "rotation_euler", RD(30 * math.sin(t * 5 + p * 9), 160 * a * t, 40 * a))) for o, x, p, a in O]); pc(s, (.4, -10.6, 4.3), (.25, -8.9, 4.2), (.15, -2.2, 3.35), 38, faces=[(.15, -2.1, 3.9)])


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "room" for k in ALL}
import kinetics      # camera life
ALL = kinetics.live(ALL, dict(c3=dict(snap="gasp"), d2=dict(hit=("tap",)), d3=dict(hit=("tap",)), e2=dict(hit=("slap",)), h1=dict(snap="freeze"), i1=dict(hit=("yell",)), i4=dict(hit=(.05,))))
SHOW = {}; FINE = {"g1": ["cv never"], "e1": ["Crush blocked", "cv partly"], "e2": ["Leo away"], "g2": ["st partly"], "h1": ["Leo blocked"]}
if os.path.exists(HERE + "/words27.json"): W.update(json.load(open(HERE + "/words27.json", encoding="utf-8")))
ALL = voiced(ALL, "27")
