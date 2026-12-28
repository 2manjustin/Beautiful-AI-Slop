"""Locked In, Party Of Forty (Episode 21): every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../../studio/scenes/library"))
from stage import *
EAT = V(1.75, -15.2, 6.75)      # the loudspeaker over the front window
def pc(s, a, b, at, lens=40, end=None, faces=(), at2=None, eye=(.3, -6, 4.3)): cam(s, [(0, a, at, lens), (end or s.len, b, at2 or at, lens)], faces, eye=eye)
def bio(k=1., id="bio"):
    g, _ = leaf(("book",), 1.0, 1.3, id); SK.block(id + "_t", (.98, .16, 1.28), (0, .10, 0), FS.pmat("st_paper", "#FBFAF5", .8, 0), g, .02); SK.block(id + "_k", (1.02, .04, 1.32), (0, .19, 0), FS.pmat("st_bio", "#1E7A46", .5, .1), g, .02); g.scale = (k,) * 3; g["prop"] = "book"; return g
def devon(s, x, y, rot): d = C7.make("DEVON"); A.place(d, dict(pos=(x, y, 0), rot=rot, seated=False)); return d
def jump(s, f, i=0, up=.16, dt=.17, H=FIST, **o): act(s, f, beat(int(s.len / dt) + 3, dt, lambda k, q: dict(dz=up * ((k + i) % 2), roll=5 * q * (-1) ** i, nod=-4)), H=H, **o)
def ontable(f): f.root.location.z += TZ + .02; A.upd()
def cloth(h, w=3.3, y=-1.02, id="cloth"):
    """red tablecloth on the front of a table of height h: zero = its upper edge"""
    g = SK.empty(id, (X, y, h)); m = FS.pmat("st_cloth", "#B3141E", .7, .05); [SK.block(id + "_f", (w / 11 + .02, .07 + .05 * (i % 2), h), ((i - 5) * w / 11, 0, -h / 2), m, g, .03) for i in range(11)]; SK.block(id + "_g", (w, .13, .10), (0, -.02, -h + .14), FS.pmat("st_gold", "#E8B63A", .35, .3), g, .02); g["prop"] = "tablecloth"; return g
def table(h=2.45, w=3.3, d=2.0):
    g = SK.empty("tab", (X, 0, 0)); SK.block("tab_t", (w + .1, d + .1, .14), (0, 0, h), FS.pmat("st_wood", "#C98F5A", .4, .2), g, .05); [SK.block("tab_l", (.16, .16, h), (x * (w / 2 - .15), y * (d / 2 - .15), h / 2), FS.pmat("st_wood2", "#4A2A18", .5, .15), g, .02) for x in (-1, 1) for y in (-1, 1)]; g["prop"] = "table"; return g
def under(s, sink_=-2.55, y=-.15):
    """Leo crouches: his body goes through the floor, the head stays under the table"""
    room_for(); gone("table_hero", "laid_hero"); f = stand("leo", X, y, 0, z=sink_); return f
def cards(P): return [(lambda g: (setattr(g, "location", V(*p)), setattr(g, "rotation_euler", RD(*r)), setattr(g, "scale", (k,) * 3), g)[-1])(leaf((n,), 1.0, 1.3, f"fc{i}")[0]) for i, (n, p, r, k) in enumerate(P)]


# ---------------------------------------------------------------- 1 hook
def a1(s):
    room_for(); disco(s, (X, .6, 4.2), 1.5, (.38, 1.0, 7.75), .72); confetti(s, 30); G = [kid(i, (x, 1.5 if i == 4 else .7, TZ - .1), r) for i, x, r in ((4, 1.35, -14), (3, -.70, 8))]; [(hat(f, i), jump(s, f, i, H=DOWN, **({"R": DOWN, "L": mir(FIST)} if i == 0 else {"R": FIST, "L": mir(DOWN)}))) for i, f in enumerate(G)]; T = s.b["whip"]
    s.light((.3, -6, 4.4), (X, 0, 4), [(X, -.2, 4)]); [s.camk(*k) for k in ((0, (.35, -6.1, 4.2), (X + .1, 1.0, 4.9), 32), (T, (.24, -5.5, 4.2), (X + .1, 1.0, 4.9), 32), (T + .12, (.5, -4.6, 3.9), (3.8, .3, 3.8), 34))]
def a2(s):
    room_for(); disco(s, (.6, -1.5, 3.6), .8, None); f = stand("leo", .15, -2.4, 4); g = bio(1.05); act(s, f, beat(int(s.len / .11) + 3, .11, lambda i, q: dict(roll=1.6 * q, lean=-5, nod=-2, yaw=-5)), H=("t", .80, -1.0, .30, (-.25, -.5, .8), (0, -1, 0))); hold(s, f, g, "B", (0, -.26, .02), (-6, 0, 0)); sweat(s, f, 7); T = s.b["poke"]; feel(s, f, (-9, "locked_in"), (T + .05, "terrified")); m, l = mic(1.45); pulse(s, l)
    fly(s, m, [(0, (3.6, -3.3, 3.2), (0, -58, 0), 1.45), (T, (1.80, -3.3, 3.35), (0, -58, 0), 1.45), (s.len, (1.74, -3.3, 3.35), (0, -58, 0), 1.45)]); G = [kid(i, (x, .3, 0), r) for i, x, r in ((0, -1.75, 12), (1, 2.2, -16))]; [(hat(k, i), jump(s, k, i)) for i, k in enumerate(G)]; pc(s, (.5, -8.6, 4.2), (.45, -7.5, 4.1), (.35, -2.4, 3.55), 38, faces=[(.15, -2.6, 3.9)])


# ---------------------------------------------------------------- 2 everybody parties
def b1(s): gone("div_rail"); P = Phone(("invite",), (.10, -.55, TZ - .02), 3.2, (-6, 0, 0)); T = s.b["buzz"]; s.hooks.append(lambda t: setattr(P.g.rotation_euler, "y", rad(3 * math.sin(t * 70) * (0 < t - T < .35)))); s.light((.3, -6, 4.), (.1, -.3, 3.3), [(.1, -.3, 3.4)]); s.camk(0, (.45, -6.6, 3.75), (.10, -.3, 3.5), 40); s.camk(s.len, (.22, -5.7, 3.7), (.10, -.3, 3.5), 40)
def b2(s):
    room_for(); disco(s, (.4, -1.4, 3.4), 1., None); confetti(s, 36, (-3, 3.4), (-3.4, .2), 6.6, 5.4); d = devon(s, .25, -2.2, 0); G = [d] + [kid(i, (x, y, z), r) for i, x, y, z, r in ((4, -1.55, -1.7, 0, 10), (5, 2.0, -1.7, 0, -10), (3, -.75, -.2, .75, 6), (0, 1.15, -.2, .75, -6), (7, -2.5, -.4, .9, 14), (8, 2.95, -.4, .9, -14))]
    for i, f in enumerate(G): hat(f, i); act(s, f, beat(int(s.len / .15) + 3, .15, lambda k, q, i=i: dict(dz=.18 * ((k + i) % 2), dy=1.5 * max(0, 1 - k * .15 / .32) if i else 1.2 * max(0, 1 - k * .15 / .3), roll=5 * q, nod=-3)), H=FIST); feel(s, f, (-9, ("huge_joy", "huge_grin")[i % 2] if i else "huge_grin"))
    pc(s, (.5, -9.4, 4.6), (.4, -8.6, 4.5), (.3, -1.8, 3.75), 35, faces=[(.25, -2.4, 3.9)])
def b3(s):
    disco(s, (X, .2, 3.4), .5, None); fill((X, 1.6, 2.9), (.3, -2.6, 2.6), 190); f = sit(s); g = bio(1.0); T = s.b["stomp"]; K_ = [kid(i, (x, .10, TZ + .02), r) for i, x, r in ((6, -1.45, 8), (3, 1.75, -8))]
    for i, k in enumerate(K_): act(s, k, beat(int(s.len / .2) + 3, .2, lambda j, q, i=i: dict(dz=.26 * ((j + i) % 2), step=16 * q, tilt=3 * q)), H=("l", 1.2, -.45, 3.9, (0, -.2, 1)))
    act(s, f, beat(int(s.len / .2) + 3, .2, lambda j, q: dict(dz=-.95 + .05 * (j % 2), nod=3 * q, lean=4)), H=("t", .78, -1.0, 1.0, (-.25, -.5, .8), (0, -1, 0))); hold(s, f, g, "B", (0, -.24, .06), (-10, 0, 0)); sweat(s, f, 6); feel(s, f, (-9, "deadpan"), (T + .4, "furious", None, (-3, 1)), (T + 1.0, "exhausted")); pc(s, (.4, -6.0, 2.7), (.25, -5.0, 2.6), (X, .8, 2.45), 38, faces=[(X, 1.7, 3), (X, .6, 2.4)])


# ---------------------------------------------------------------- 3 hide
def c1(s):
    f = under(s); table(); D = s.len * .72; act(s, f, [(i * .16, dict(dx=2.5 * (1 - sm(i * .16 / D)), rot=-62 * (1 - sm(i * .16 / D)), dz=.10 * (i % 2) * (i * .16 < D), roll=5 * (-1) ** i * (i * .16 < D), nod=-6)) for i in range(int(s.len / .16) + 3)], R=("w", .95, -1.3, .22, (-.2, -.95, 0)), L=("w", -.62, -1.3, .22, (.2, -.95, 0))); feel(s, f, (-9, "frantic"), (D, "smirk")); t_, l = torch(); t_.location = (.25, -1.75, .20); t_.rotation_euler = RD(0, 0, -62); l.energy = 260; g = bio(.72); g.location = (-.95, -1.2, .52); g.rotation_euler = RD(-14, 0, 12)
    disco(s, (X, 0, 2.4), .45, None); K_ = [kid(i, (x, y, 0), 180) for i, x, y in ((6, -2.35, 1.3), (4, 2.7, 1.2))]; [jump(s, k, i) for i, k in enumerate(K_)]; pc(s, (.8, -7.4, 2.9), (.4, -6.0, 2.3), (X, -.3, 1.45), 38, faces=[(X, -.6, 1.5)])
def c2(s):
    f = under(s); table(2.85); T = s.b["click"]; act(s, f, [(0, dict(nod=4)), (T, dict(nod=0, lean=3)), (s.len, dict(lean=5, nod=-2))], R=("l", .82, -1.0, 2.95, (-.2, -.9, .2)), L=("l", -.95, -.95, 2.80, (.3, -.6, .7), (0, -1, 0))); t_, l = torch(); hold(s, f, t_, "R", (-.02, -.24, .20), (-84, 0, 0)); g = cards((("cardA", (0, 0, 0), (0, 0, 0), .62),))[0]; hold(s, f, g, "L", (.20, -.34, .42), (-6, 4, 10)); s.hooks.append(lambda t: setattr(l, "energy", 0 if t < T else 60)); face_ = bpy.data.lights.new("tf", "AREA"); face_.size, face_.color = .8, (1, .93, .74); o = bpy.data.objects.new("tf", face_); bpy.context.scene.collection.objects.link(o); o.location = (.6, -2.9, 1.2); o.rotation_euler = (V(X, -.5, 1.5) - o.location).to_track_quat("-Z", "Y").to_euler(); s.hooks.append(lambda t: setattr(face_, "energy", 0 if t < T else 95))
    feel(s, f, (-9, "locked_in"), (T + .02, "smirk")); pc(s, (.4, -5.9, 2.0), (.3, -5.2, 1.95), (X, -.5, 1.5), 40, faces=[(X, -.6, 1.5)])
def c3(s):
    disco(s, (X, .2, 3.0), 1.0, None); T = s.b["stomp"]; K_ = [kid(i, (x, y, TZ + .02), r) for i, x, y, r in ((6, -.72, -.15, 8), (4, .98, -.2, -8), (0, .12, .75, 0))]
    for i, k in enumerate(K_): act(s, k, [(0, dict(dz=.95, step=26))] + [(T + .45 * j + d, dict(dz=(0 if d == 0 else .55), step=(4 if d == 0 else 24 * (-1) ** (i + j)))) for j in range(5) for d in (0, .24)], H=("l", 1.2, -.45, 3.9, (0, -.2, 1)))
    puffs(s, lambda t: V(X, -.4, TZ + .05), 8, T, .30, .5, 1.3, "dust"); bk = bio(.8); bk.rotation_euler = RD(-70, 0, 14); s.hooks.append(lambda t: setattr(bk, "location", V(X + .55, -.78, TZ + .24 + .16 * abs(math.sin(max(0, t - T) * 7)) * (t > T)))); pc(s, (.5, -5.4, 2.7), (.3, -4.7, 2.5), (X, -.1, 2.55), 40)


# ---------------------------------------------------------------- 4 Mom finds him
def d1(s):
    f = under(s); table(2.35); c = cloth(2.35); T = s.b["yank"]; m = stand("mom", 2.55, -.9, -34); c.location.z = 2.42
    s.hooks.append(lambda t: (setattr(c, "scale", (1, 1, max(.10, 1 - .9 * sm((t - T) / .16)))), setattr(c, "rotation_euler", RD(-70 * sm((t - T) / .16), 0, 0)))); act(s, m, [(0, dict(lean=16, nod=8, L=("w", 1.55, -1.6, 1.4, (-.8, -.3, -.2)))), (T, dict(lean=14, L=("w", 1.55, -1.6, 1.5, (-.8, -.3, 0)))), (T + .18, dict(lean=17, nod=12, L=("w", 1.45, -1.55, 2.75, (-.8, -.2, .3)))), (s.len, dict(lean=22, nod=12))], R=("l", 1.05, -.2, 2.1, (-.6, -.3, -.5)), roll=6)
    act(s, f, [(0, dict(nod=4)), (T, dict(nod=4)), (T + .15, dict(nod=-12, lean=-3, yaw=14, dx=-.25))], H=("l", .85, -.95, 2.95, (-.2, -.5, .8))); feel(s, f, (-9, "locked_in"), (T + .08, "terrified", None, (3, 3))); feel(s, m, (-9, "furious", None, (-3, -3)), chat=(.05, s.len)); t_, l = torch(); hold(s, f, t_, "L", (0, -.16, .10), (0, 0, 14)); pc(s, (1.0, -8.6, 3.8), (.95, -7.8, 3.6), (1.05, -.7, 2.55), 37, faces=[(X, -.6, 1.5), (2.2, -1.2, 3.7)])
def d2(s): m = stand("mom", .15, -2.6, 0); T = s.b["point"]; act(s, m, [(0, dict(lean=4)), (T, dict(lean=8, nod=3, yaw=0, R=("l", 1.25, -1.15, 3.25, (.75, -.6, .1), (0, 0, 1), "point"))), (T + .25, dict(lean=6, R=("l", 1.30, -1.0, 3.35, (.75, -.6, .1), (0, 0, 1), "point"))), (T + .5, dict(lean=9, R=("l", 1.25, -1.15, 3.25, (.75, -.6, .1), (0, 0, 1), "point"))), (s.len, dict(lean=11))], R=("l", 1.0, -.6, 2.6, (.3, -.6, .5), (0, 0, 1), "point"), L=("l", -.98, -.15, 1.95, (0, -.3, -.8))); disco(s, (X, -2, 3.6), .35, None); feel(s, m, (-9, "furious"), chat=(.02, s.len)); pc(s, (.75, -9.4, 4.1), (.7, -8.6, 4.05), (.62, -2.6, 3.4), 40, faces=[(.15, -2.6, 3.9)])
def d3(s):
    room_for(); disco(s, (X, -1, 3.4), .35, None); f = stand("leo", -.75, -1.6, 24); m = stand("mom", 1.75, -1.5, -30); g = rolltray(); T = s.b["shove"]; a, b = V(.95, -2.45, 2.55), V(-.10, -2.75, 2.45); at = lambda t: a.lerp(b, sm((t - T + .12) / .14)); s.hooks.append(lambda t: (setattr(g, "location", at(t)), setattr(g, "rotation_euler", RD(4, 0, 8))))
    h = lambda p, x: ("w", p[0] + x, p[1] + .15, p[2] - .06, (0, -.7, .5)); act(s, m, [(0, dict(lean=5, R=h(a, .92), L=h(a, -.55))), (T - .12, dict(lean=5)), (T + .02, dict(lean=17, nod=4, R=h(b, 1.02), L=("w", .55, -2.5, 2.2, (-.6, -.7, .3)))), (s.len, dict(lean=14))]); act(s, f, [(0, dict(lean=0, H=("l", .7, -.8, 2.3, (0, -.6, .6)))), (T - .02, dict()), (T + .06, dict(lean=-9, nod=-4, R=("w", .22, -2.55, 2.28, (.4, -.7, .4)), L=("w", -1.02, -2.55, 2.32, (.3, -.7, .5)))), (T + .3, dict(lean=-4)), (s.len, dict(roll=-5))]); puffs(s, lambda t: at(t) + V(0, 0, .5), 7, 0, .22, 1.2, .5, "stm")
    feel(s, m, (-9, "furious"), chat=(.02, s.len)); feel(s, f, (-9, "uhoh"), (T, "terrified")); pc(s, (.55, -9.2, 4.2), (.5, -8.4, 4.1), (.45, -1.8, 3.3), 38, faces=[(-.7, -1.7, 3.9), (1.6, -1.7, 3.9)])


# ---------------------------------------------------------------- 5 hijack
def e1(s): disco(s, (X, -2, 3.6), .7, None); f = stand("leo", .15, -2.6, 0); T = s.b["up"]; act(s, f, [(0, dict(lean=18, nod=12, dz=-.5)), (T, dict(lean=16, nod=14)), (T + .22, dict(lean=-3, nod=-3, dz=0)), (s.len, dict(lean=4, nod=5))], H=("t", .60, -.95, .30, (-.3, -.6, .7), (0, -1, 0))); feel(s, f, (-9, "deadpan"), (T + .15, "locked_in")); pc(s, (.4, -8.4, 3.8), (.2, -5.9, 3.9), (.15, -2.6, 3.7), 40, faces=[(.15, -2.6, 3.9)])
def e2(s):
    disco(s, (X, -1, 3.6), .8, None); room_for(); gone("table_hero", "laid_hero"); f = stand("leo", 1.45, -1.2, -24); d = devon(s, -1.15, -.9, 20); m, l = mic(1.35); T = s.b["grab"]; pulse(s, l); a, b = V(.02, -1.95, 3.02), V(.50, -2.35, 3.25); at = lambda t: a.lerp(b, sm((t - T) / .16))
    s.hooks.append(lambda t: (setattr(m, "location", at(t)), setattr(m, "rotation_euler", RD(18, 24 * (1 - 2 * sm((t - T) / .16)), 0)))); w = lambda p: ("w", p[0] + .12, p[1] + .10, p[2] - .16, (-.7, -.5, .4)); act(s, f, [(0, dict(lean=2)), (T - .10, dict(lean=6, L=w(a))), (T, dict(lean=8, L=w(a))), (T + .08, dict(lean=2, L=w(a.lerp(b, .5)))), (T + .16, dict(lean=-6, nod=-4, L=w(b))), (s.len, dict(roll=5))], R=DOWN, L=("l", -.9, -.8, 2.4, (0, -.6, .6)))
    act(s, d, [(0, dict(lean=3, L=("w", -.10, -1.75, 3.0, (.7, -.4, .5)))), (T, dict()), (T + .10, dict(lean=-7, nod=-6, L=mir(DOWN)))], R=DOWN); act_ = d; feel(s, d, (-9, "huge_grin"), (T + .06, "shock")); feel(s, f, (-9, "locked_in"), (T + .1, "manic")); pc(s, (.4, -8.4, 4.2), (.35, -7.4, 4.1), (.32, -1.4, 3.55), 37, faces=[(-1.1, -1, 3.9), (1.3, -1.4, 3.9)])
def e3(s):
    disco(s, (X, -2.2, 3.6), .35, None); f = stand("leo", .15, -2.6, 0); g = eggroll(1.55, True); T = s.b["shine"]; act(s, f, [(0, dict(lean=0, R=("l", 1.0, -.95, 2.6, (-.2, -.4, .9)))), (T + .18, dict(lean=-4, nod=-5, R=("l", 1.42, -.80, 3.75, (0, -.4, .9)))), (s.len, dict(roll=6))], L=MICH); hold(s, f, g, "R", (-.10, -.24, .46), lambda t: (0, 16 + 8 * math.sin(t * 5), 0)); m, l = mic(1.05); hold(s, f, m, "L", (.02, -.16, .10), (10, 26, 0)); G = [E.sphere(f"gl{i}", .05, (0, 0, -60), own("st_spark", "#FFF3B0", 5, "#FFF3B0"), None, seg=8) for i in range(6)]
    s.hooks.append(lambda t: (A.upd(), [setattr(o, "location", g.location + V(1.0 * math.cos(i * 1.05 + t * 2), -.3, .6 * math.sin(i * 1.05 + t * 2))) for i, o in enumerate(G)])); feel(s, f, (-9, "manic")); pc(s, (.7, -9.9, 4.2), (.65, -9.1, 4.2), (.72, -2.8, 3.8), 38, faces=[(.15, -2.6, 3.9)])
def host(s, f, m, side="L"): hold(s, f, m, side, (.02, -.16, .10), (10, 26 if side == "L" else -26, 0))
MICH = ("h", -.66, -.78, -.66, (.45, -.2, .85))
def fans(s, P, mood=("huge_joy", "huge_grin")):
    G = []
    for i, (n, x, y, z, r) in enumerate(P): f = kid(n, (x, y, z), r); hat(f, i); jump(s, f, i); feel(s, f, (-9, mood[i % 2])); G.append(f)
    return G
def e4(s):
    gone("laid_table4", "chair_4"); disco(s, (X, -.2, 4.6), .55, (X, 1.6, 7.6)); f = stand("leo", X, .1, 0); T = s.b["land"]; act(s, f, [(0, dict(dz=.0, dy=-1.6, lean=14, step=18)), (T * .55, dict(dz=TZ + .95, dy=-.5, lean=6, step=30)), (T, dict(dz=TZ + .02, dy=0, lean=9, step=9)), (T + .15, dict(dz=TZ + .02, lean=-3, nod=-4, R=("l", 1.25, -.6, 4.0, (.1, -.3, 1)))), (s.len, dict(roll=6, step=9))], R=("l", 1.05, -.7, 2.4, (0, -.3, .9)), L=MICH); m, l = mic(1.05); host(s, f, m); e = eggroll(1.5, True); hold(s, f, e, "R", (0, -.24, .40), (0, 14, 0)); feel(s, f, (-9, "locked_in"), (T, "huge_grin"))
    G = [kid(i, (x, y, 0), r) for i, x, y, r in ((4, -1.75, -1.5, 160), (3, 2.15, -1.6, -160))]; [(hat(k, i), jump(s, k, i, .12)) for i, k in enumerate(G)]; pc(s, (.6, -9.8, 4.3), (.4, -8.7, 4.2), (X, -.3, 4.55), 35, faces=[(X, -.2, 5.8)])


# ---------------------------------------------------------------- 6 forty kids shout biology
def f1(s):
    gone("laid_table4", "chair_4"); disco(s, (X, -.2, 5.2), .45, None); confetti(s, 20, (-2.3, 2.6), (-.8, .9), 8.4, 5); f = stand("leo", X, -.3, 0); ontable(f); m, l = mic(1.05); act(s, f, beat(int(s.len / .22) + 3, .22, lambda i, q: dict(lean=5 + 3 * q, roll=4 * q, dz=.05 * (i % 2), yaw=9 * (-1) ** (i // 2), R=("l", 1.62, -.75, 3.55 + .12 * q, (.2, -.4, .85)))), L=MICH, step=7); host(s, f, m); e = eggroll(1.45, True); hold(s, f, e, "R", (0, -.24, .40), (0, 14, 0)); feel(s, f, (-9, "huge_joy"), chat=(.02, s.len)); [(hat(k, i), jump(s, k, i, .12)) for i, k in enumerate(kid(n, (x, y, 0), r) for n, x, y, r in ((6, -2.0, -1.5, 160), (5, 2.9, -1.2, -160)))]; pc(s, (2.6, -8.6, 5.2), (2.2, -7.7, 5.3), (X + .15, -.3, 5.0), 36, faces=[(X, -.4, 5.8)])
def f2(s):
    room_for(); disco(s, (.4, -1.4, 3.4), 1., None); G = fans(s, ((5, .25, -2.5, 0, 0), (4, -1.55, -1.9, 0, 12), (3, 2.05, -1.9, 0, -12), (0, -.72, -.5, .85, 6), (7, 1.2, -.5, .85, -6))); [feel(s, k, (-9, "huge_joy"), chat=(.02 + .07 * i, s.len)) for i, k in enumerate(G)]; pc(s, (.5, -9.0, 4.5), (.4, -8.0, 4.4), (.3, -1.9, 3.75), 36, faces=[(.25, -2.6, 3.9)])
def f3(s):
    room_for(); disco(s, (X, -2, 3.6), .8, None); d = devon(s, .15, -2.4, 0); T = s.b["catch"]; e = eggroll(1.3); G = fans(s, ((8, -1.75, -.6, 0, 10), (6, 2.0, -.6, 0, -10))); act(s, d, [(0, dict(lean=2, nod=-4)), (T - .16, dict(dz=.0, nod=-14)), (T, dict(dz=.42, nod=-4, lean=-3)), (T + .18, dict(dz=0, lean=5, nod=0)), (T + .4, dict(lean=0)), (s.len, dict(roll=6))], H=FIST); feel(s, d, (-9, "huge_joy"), (T + .02, "shock", "AH"), (T + .4, "huge_grin"))
    def go(t): A.upd(); q = d.head.matrix_world @ V(0, -.72, .16); u = min(1, t / T); e.location = V(2.6, -4.2, 5.6).lerp(q, u) + V(0, 0, .8 * math.sin(math.pi * u)); e.rotation_euler = RD(0, 700 * (1 - u), 78 * u)
    s.hooks.append(go); pc(s, (.5, -8.4, 4.2), (.35, -7.3, 4.1), (.2, -2.4, 3.75), 38, faces=[(.15, -2.6, 3.9)])
def f4(s):
    gone("laid_table4", "chair_4"); disco(s, (X, -.2, 3.8), .8, None); tv(("kar",), (X, .3, TZ + .75), 1.0); G = [kid(i, (x, -2.6, -1.6), r) for i, x, r in ((1, -1.25, 172), (4, 1.55, -172))]; [(hat(k, i), jump(s, k, i, .13)) for i, k in enumerate(G)]; pc(s, (.4, -10.6, 4.6), (.25, -9.8, 4.5), (X, .2, 3.55), 40, faces=[(X, .2, 3.1)])


# ---------------------------------------------------------------- 7 alone, he thinks
def mess(n=16, seed=4):
    r = random.Random(seed)
    for i in range(n): c = FW[i % 5]; SK.block("cs", (.11, .11, .015), (r.uniform(-1.3, 1.6), r.uniform(-.75, .75), TZ + .02), own("cf" + c[1:], c, .7, c), None, .003).rotation_euler = RD(0, 0, r.uniform(0, 90))
    for x, y, i in ((-1.05, .15, 0), (1.35, -.05, 2)): c = ("#FF3B8D", "#35D07A", "#FFD23C")[i]; g = SK.empty("lh", (x, y, TZ + .02)); K.lathe("lh_c", [(0, .80), (.05, .78), (.34, 0), (0, 0)], own("st_hat" + c, c, .25, c), g); E.sphere("lh_p", .10, (0, 0, .82), FS.pmat("st_pom", "#FFFFFF", .8, 0), g, seg=14)
LAP = ("w", .80, .10, TZ + .62, (-.25, -.8, .5))
def alone(s, **k): gone("laid_table4"); mess(); f = sit(s); m, l = mic(1.0); pulse(s, l); act(s, f, **dict(dict(K=[(0, dict(lean=6)), (s.len, dict(lean=9, roll=5))], R=LAP, L=mir(TABLE_)), **k)); hold(s, f, m, "R", (0, -.16, .12), (14, -14, 0)); return f, m, l
def g1(s): T = s.b["sit"]; f, m, l = alone(s, K=[(0, dict(dz=.45, lean=2)), (T, dict(dz=0, lean=12, nod=8)), (T + .2, dict(dz=.04, lean=9)), (s.len, dict(dz=0, lean=8, nod=3))]); feel(s, f, (-9, "exhausted")); pc(s, (.5, -7.6, 4.6), (.35, -6.7, 4.5), (X, .9, 3.45), 38, faces=[(X, 1.6, 4)])
def g2(s): T = s.b["look"]; f, m, l = alone(s, K=[(0, dict(lean=5)), (T, dict(lean=5)), (T + .3, dict(yaw=-14, nod=8, roll=-5)), (T + 1.0, dict(yaw=-6, nod=3)), (s.len, dict(lean=9, nod=0))]); feel(s, f, (-9, "weak_smile"), (T + .1, "uhoh", None, (-3, -2)), (T + 1.0, "weak_smile"), chat=(.1, s.len)); pc(s, (.4, -5.0, 4.2), (.25, -4.1, 4.1), (X, .9, 3.65), 40, faces=[(X, 1.6, 4)])
def g3(s): f, m, l = alone(s); feel(s, f, (-9, "weak_smile"), chat=(.02, s.len)); s.light((.3, -6, 4.3), (X, .5, 3), [(X, 1.6, 4)]); s.camk(0, (.80, -4.2, 3.4), (.60, .1, 3.1), 42); s.camk(s.len, (.80, -3.5, 3.3), (.60, .1, 3.05), 42)
def g4(s): f, m, l = alone(s, K=[(0, dict(lean=8, roll=-4)), (s.len, dict(lean=10, roll=6, nod=5))]); feel(s, f, (-9, "weak_smile"), (s.len * .55, "sad"), chat=(.02, s.len - .1)); pc(s, (-3.3, -3.6, 4.5), (-2.9, -3.1, 4.4), (X + .1, .9, 3.55), 38, faces=[(X, 1.6, 4)])
def h1(s):
    T = s.b["freeze"]; f, m, l = alone(s, K=[(0, dict(lean=2, nod=-3, L=("w", -.62, .45, TZ + .95, (.3, -.8, .4)))), (T - .15, dict(lean=8, L=("w", -.55, .30, TZ + .42, (.3, -.8, .4)))), (T, dict()), (T + .10, dict(lean=-6, nod=-5)), (s.len, dict(lean=-7))]); g = bio(.8); hold(s, f, g, "L", (.46, -.24, .10), (-10, 0, 6)); feel(s, f, (-9, "satisfied"), (T, "uhoh"), (T + .22, "terrified"), chat=(.02, s.b["cut"])); pc(s, (.4, -5.9, 4.3), (.2, -4.3, 4.15), (X, .9, 3.5), 40, faces=[(X, 1.6, 4)])


# ---------------------------------------------------------------- 9 the whole street heard it
def street(): hide("suv", "sedan", "red", "hyd", "post2")
def lampon(at, eye, e, size): d = bpy.data.lights.new("sp21", "SPOT"); d.energy = e; d.color = (1, .93, .78); d.spot_size = rad(size); d.spot_blend = .3; o = bpy.data.objects.new("sp21", d); bpy.context.scene.collection.objects.link(o); o.location = eye; o.rotation_euler = (V(*at) - V(*eye)).to_track_quat("-Z", "Y").to_euler()
def crushout(s, x, y): c = stand("crush", x, y, 0, name="CRUSH"); p = K.get("phone", picture=SCR % "invite", id="cph"); act(s, c, [(0, dict(lean=-3, yaw=14)), (.25, dict(yaw=0, lean=-5)), (s.len, dict(lean=3, roll=5))], R=("l", .82, -.95, 2.75, (-.3, -.5, .8)), L=mir(DOWN)); hold(s, c, p, "R", (0, -.10, .10), (0, 0, 180)); return c
def i1(s): street(); s.wake(); lampon((1.75, -18.5, 3.6), (.6, -26, 7.5), 1500, 46); c = crushout(s, 1.75, -18.6); feel(s, c, (-9, "shock"), (.35, "huge_grin"), chat=(.05, s.len)); G = [kid(i, (x, -16.6, .25), r) for i, x, r in ((0, .0, 6), (4, 3.5, -6))]; [(hat(k, i), act(s, k, [(0, dict(nod=-6)), (s.len, dict(roll=6 * (-1) ** i))], H=CHEEK), feel(s, k, (-9, "shock"))) for i, k in enumerate(G)]; cam(s, [(0, (2.2, -25.2, 4.2), (1.75, -18.6, 3.65), 40), (s.len, (2.0, -23.9, 4.1), (1.75, -18.6, 3.65), 40)], eye=(1.6, -25, 5))
def i2(s): T = s.b["see"]; f, m, l = alone(s, K=[(0, dict(lean=-4)), (T, dict(lean=-2, yaw=0)), (T + .15, dict(yaw=-16, nod=9, lean=6)), (s.len, dict(lean=9, nod=10))]); feel(s, f, (-9, "uhoh"), (T, "terrified", None, (-3, -3))); pc(s, (-.2, -4.2, 2.7), (0, -3.4, 2.65), (.45, .7, 3.4), 34, faces=[(X, 1.6, 4), (.8, 0, 2.8)])
def i3(s):
    street(); s.wake(); g, c = loud(1.0); boom(s, g, c, EAT, 0.); waves(s, EAT, 0., 3, .95); lampon((1.75, -17.5, 4.5), (1.2, -27, 9), 2600, 50); P_ = ((4, -.45, -18.7, 0, 158), (3, 1.15, -19.3, 0, 176), (0, 2.75, -19.2, 0, -174), (5, 4.2, -18.6, 0, -156), (7, .35, -16.9, .3, 170), (8, 3.2, -16.9, .3, -170)); G = [kid(i, (x, y, z), r) for i, x, y, z, r in P_]
    for i, k in enumerate(G): hat(k, i); q = "R" if i % 2 else "L"; act(s, k, beat(int(s.len / .17) + 3, .17, lambda j, w, i=i: dict(dz=.16 * ((j + i) % 2), nod=-10)), **{q: ("l", .55 * (1 if q == "R" else -1), -.75, 4.15, (0, -.35, 1), (0, 0, 1), "point"), ("L" if q == "R" else "R"): (lambda h: mir(h) if q == "R" else h)(FIST)})
    cam(s, [(0, (1.5, -29.0, 6.0), (1.75, -17.0, 4.6), 38), (s.len, (1.7, -27.4, 5.8), (1.75, -17.0, 4.7), 38)], eye=(1.6, -24, 7))
def i4(s): T = s.b["scream"]; f, m, l = alone(s, K=beat(16, .1, lambda i, q: dict(roll=2.6 * q, lean=-5, nod=-3)), R=("l", .92, -.95, 2.95, (-.2, -.4, .9)), L=mir(("h", .98, -.20, .16, (-.1, -.1, 1), (1, 0, 0), "flat"))); feel(s, f, (-9, "terrified"), (T, "terrified_shout")); sweat(s, f, 5); pc(s, (.45, -5.2, 4.2), (.35, -4.0, 4.05), (X + .15, .9, 3.65), 40, faces=[(X, 1.6, 4)])


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "room" for k in ALL}; KIND.update(i1="street", i3="street")
import kinetics      # camera life
ALL = kinetics.live(ALL, dict(a2=dict(hit=("poke",)), b3=dict(hit=("stomp",)), c3=dict(hit=("stomp",)), d1=dict(hit=("yank",)), d3=dict(hit=("shove",)), e4=dict(hit=("land",)), f3=dict(hit=("catch",)), h1=dict(snap="freeze"), i4=dict(hit=("scream",))))
SHOW = {}; FINE = {"d1": ["Leo blocked"], **{k: [f"Kid{i} {w}" for i in range(10) for w in ("blocked", "cropped", "rarely", "away", "out")] for k in ("a1", "a2", "b2", "b3", "c1", "c3", "e4", "f2", "f3", "f4", "i1", "i3")}}      # party guests are a crowd
if os.path.exists(HERE + "/words21.json"): W.update(json.load(open(HERE + "/words21.json", encoding="utf-8")))
