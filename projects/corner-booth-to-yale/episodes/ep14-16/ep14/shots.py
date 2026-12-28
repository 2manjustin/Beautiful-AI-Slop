"""Episode 14, The Special Brownie: every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../../studio/scenes/library"))
from moves import *
import base, cast_new
_place = base.place
def _place14(kind): return SK.restaurant(mood="day", focus="booth4_leo") if kind == "day" else _place(kind)
base.place = _place14
class Shot(base.Shot):
    def __init__(s, kind="room"):
        super().__init__(kind)
        s.day = kind == "day"
        if s.day: s.kind = "room"      # same booth, morning light
    def light(s, eye, at, faces=(), keep=()):
        super().light(eye, at, faces, keep)
        if s.day: P5.lamp("morning", "AREA", (-5.5, -4.5, 8.5), 1500, (1, .95, .82), 1.2, (.1, 1.4, 3.2)); P5.lamp("morning2", "AREA", (4, -6, 5), 260, (.80, .90, 1), 3, (.1, 1.4, 3.4))      # sun through the front window, sky from the other side


def seat(s, who="leo"): f = red(CK.make("leo") if who == "leo" else blazer()); A.place(f, s.S["marks"]["booth4_leo"]); return f
def blazer(): return CK.make("leo", dict(outfit="blazer", color="#22376E", under="#F4F2EC", tie="#8E2430"), "LEO_B")


# ---------------------------------------------------------------- props
def foil(name="foil", size=1.0, open_=1., seed=4, half=0, brownie=True, tape=True):
    """crumpled foil sheet, its edges stand up; open_ 0 = closed parcel. A dark brownie lies in it; half = bitten in two"""
    g = SK.empty(name, (0, 0, 0)); r = random.Random(seed); n = 17; m = FS.pmat("s14_foil", "#C9CED6", .30, .5, metallic=.35); W_ = 1.05 * size; vs = []; Z = {}
    for j in range(n):
        for i in range(n):
            u, v = 2 * i / (n - 1) - 1, 2 * j / (n - 1) - 1; e = max(abs(u), abs(v)); k = max(0, e - .52) / .48; h = (.62 + .20 * r.random()) * k ** 1.2 * size; inw = 1 - .42 * k * (1.7 - open_)
            z = .015 + h * (1.25 - .85 * open_ * (1 if v < 0 else .55)) + r.uniform(-1, 1) * .045 * (1 if e > .5 else .3); vs.append((u * W_ * inw * (1 + .06 * r.uniform(-1, 1)), v * W_ * .85 * inw * (1 + .06 * r.uniform(-1, 1)), max(.005, z)))
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]; T = [t for a, b, c, d in F for t in ((a, b, c), (a, c, d))]
    T += [tuple(q + n * n for q in t[::-1]) for t in T]; SK._mesh(name + "_s", vs + [(x, y, z - .012) for x, y, z in vs], T, m, g)
    if brownie: b = cake(name + "_c", half); b.parent = g; b.location = (0, -.02, .04); b.scale = (size,) * 3
    if tape: q = SK.empty(name + "_tp", (.02, -.86 * size, .13 * size), g); q.rotation_euler = RD(-52, 0, -5); SK.block(name + "_tb", (.98 * size, .012, .40 * size), (0, .008, .20 * size), FS.pmat("s14_tape", "#EADFB8", .7, .05), q, .004); card(name + "_tl", .96 * size, .39 * size, "tape", q, .35)
    return g
def cake(name="cake", half=0):
    """brownie: dark block, shiny crackled top, two pale nuts; half 1 = left piece, 2 = right piece with bite marks"""
    g = SK.empty(name, (0, 0, 0)); d = FS.pmat("s14_choc", "#4A2210", .75, .1, bump=.25, bscale=9); t = FS.pmat("s14_top", "#6B3418", .35, .35, bump=.2, bscale=6); nut = FS.pmat("s14_nut", "#D9A866", .6, .1); r = random.Random(7); w = .92 if not half else .50; SK.block(name + "_b", (w, .74, .30), (0, 0, .16), d, g, .05); SK.block(name + "_t", (w - .03, .71, .06), (0, 0, .325), t, g, .025)
    for i in range(7 if not half else 4): SK.block(name + "_f", (r.uniform(.12, .26), r.uniform(.10, .22), .035), (r.uniform(-.5, .5) * (w - .25), r.uniform(-.25, .25), .365), FS.pmat("s14_flake", "#8A4A25", .4, .3), g, .012).rotation_euler.z = r.uniform(0, 3)
    for i in range(4 if not half else 2): E.sphere(name + "_n", .055, (r.uniform(-.5, .5) * (w - .2), r.uniform(-.26, .26), .37), nut, g, seg=14).scale = (1.3, .9, .7)
    if half:
        for i, (y, z) in enumerate(((-.24, .20), (0, .26), (.24, .18), (-.12, .08), (.13, .07))): E.sphere(name + "_x", .13, ((.25 if half == 1 else -.25), y, z), d, g, seg=14).scale = (.55, 1, .8)
    return g
def lantern(name, k=.7):
    g = SK.empty(name, (0, 0, 0)); m = own("s13_lan", "#D8201C", .55, "#FF3A20"); o = E.sphere(name + "_l", 1, (0, 0, 0), m, g, seg=20); o.scale = (.55 * k, .55 * k, .46 * k); gd = FS.pmat("s13_gold", "#E8B63A"); [E.cyl(name + "_c", .26 * k, .10 * k, (0, 0, q * .45 * k), gd, g, seg=16, bevel=.01) for q in (1, -1)]; E.cyl(name + "_t", .03 * k, .55 * k, (0, 0, -.75 * k), gd, g, seg=8); return g
def fcookie(name="fc", s=1.):
    """fortune cookie: a folded round wafer bent in the middle. Two fat pointed wings, a pinch between them, an open seam with browned lips along the back, a long paper slip with red print out of the left wing (the first one, a thin ring, read as a croissant)"""
    g = SK.empty(name, (0, 0, 0)); m = FS.pmat("s14_cookie", "#E2B06A", .5, .2, bump=.05, bscale=8); n, k = 41, 20; vs = []; mid = []
    for i in range(n):
        q = 2 * i / (n - 1) - 1; a = rad(98) * q; r = .40 * max(0, 1 - abs(q) ** 1.7) ** .80 * (1 - .42 * math.exp(-(q / .13) ** 2)) + .003; R_ = .22 + .40 * abs(q) ** 1.3; c = V(R_ * math.sin(a) * 1.12, 0, R_ * math.cos(a)); mid.append((a, r, c))
        for j in range(k): b = 2 * math.pi * j / k; w = math.cos(b); y = .80 * r * math.sin(b) * (1 - .35 * max(0, w)); vs.append((c.x + math.sin(a) * r * w, y, c.z + math.cos(a) * r * w))
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]; o = SK._mesh(name + "_b", vs, F, m, g); [setattr(p, "use_smooth", True) for p in o.data.polygons]
    for side in (-1, 0, 1):      # the open seam: two browned lips and the dark gap between them
        vs = []; top, y0, y1 = (.075, .035, .095) if side else (.035, -.040, .040)
        for a, r, c in mid:
            h = min(1, r / .10)
            for rr, y in ((r - .10, y0), (r + top * h, y0), (r + top * h * .8, y1), (r - .10, y1)): vs.append((c.x + math.sin(a) * rr, (side or 1) * y * h, c.z + math.cos(a) * rr))
        F = [(i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j) for i in range(n - 1) for j in range(4)]; SK._mesh(f"{name}_r{side}", vs, F, FS.pmat("s14_cookie2", "#BC7A34", .55, .15) if side else FS.pmat("s14_cookie3", "#5A3212", .8, 0), g)
    e = SK.empty(name + "_pe", (-.52, -.20, -.06), g); e.rotation_euler = RD(0, -34, 0); SK.block(name + "_p", (.62, .014, .19), (-.30, 0, 0), FS.pmat("s14_slip", "#FBFAF4", .8, 0), e, .003); [SK.block(name + "_l", (w, .006, .026), (-.33, -.010, z), FS.pmat("s14_ink", "#D3202A", .8, 0), e, 0) for w, z in ((.44, .04), (.34, -.035))]
    g.scale = (s,) * 3; return g
def ricesack(at_, rot=0):
    g = SK.empty("sack", at_); g.rotation_euler.z = rad(rot); w = FS.pmat("s14_sack", "#EFE8D6", .85, 0, bump=.15, bscale=12); SK.block("sack_b", (1.35, .85, 1.55), (0, 0, .78), w, g, .20); SK.block("sack_t", (1.15, .30, .28), (0, 0, 1.60), w, g, .08); card("sack_l", .95, .95, "ricelab", g, .5, -.435).location.z = .30; return g
def grains(s, src, t0, n=50, seed=5, sp=2.6, every=.02, floor=TZ + .03):
    """dry rice: small white grains burst from src(t) and stay on the table"""
    r = random.Random(seed); m = FS.pmat("s14_rice", "#FFFDF4", .45, .2); me = SK.block("rice", (.055, .055, .13), (0, 0, -90), m, None, .02); O = []
    for i in range(n): o = bpy.data.objects.new("rice", me.data); bpy.context.scene.collection.objects.link(o); O.append((o, t0 + i * every, V(r.uniform(-1, 1), r.uniform(-1.2, .1), r.uniform(.2, 1.3)) * sp, r.uniform(0, 6)))
    def go(t):
        for o, tt, v, a in O:
            u = t - tt; o.hide_render = u < 0
            if u < 0: o.location = (0, 0, -90); continue
            p = src(tt); T = (v.z + math.sqrt(max(0, v.z ** 2 + 4 * 6.5 * max(.01, p.z - floor)))) / 13; q = min(u, T); o.location = (p.x + v.x * q, p.y + v.y * q, p.z + v.z * q - 6.5 * q * q); o.rotation_euler = (a + q * 9, a * 2, 0)
    s.hooks.append(go)
def coat(name="coat"):
    """the navy blazer in the air: body, two sleeves, lapels"""
    g = SK.empty(name, (0, 0, 0)); m = FS.pmat("s14_navy", "#22376E", .8, .05); d = FS.pmat("s14_navy2", "#182850", .8, .05); SK.block(name + "_b", (1.55, .30, 1.65), (0, 0, 0), m, g, .13); SK.block(name + "_i", (.55, .32, 1.1), (0, -.02, .25), FS.pmat("s14_lin", "#8E2430", .7, .1), g, .05)
    for x in (-1, 1): o = SK.block(name + "_s", (.42, .30, 1.45), (x * 1.0, .0, .10), m, g, .12); o.rotation_euler.y = rad(-x * 34); l = SK.block(name + "_l", (.20, .10, .85), (x * .26, -.18, .35), d, g, .03); l.rotation_euler.y = rad(x * 16)
    return g
def desk(s, pic="yi1000a", pics=(), at_=(.15, .60, TZ), rot=180, open=106): return lap(pic, at_=at_, rot=rot, open=open, pics=pics)
def parts(f): return [o for o in f.root.children_recursive]


# ---------------------------------------------------------------- hook
def a1(s):      # extreme close-up of the foil parcel, then the camera whips away
    g = foil("foil", 1.15, .75); g.location = (.10, -.10, TZ); g.rotation_euler.z = rad(8); T = s.b.get("whip", .53); cp = P7.tea_cup("cup"); cp.location = (1.35, .75, TZ)
    s.hooks.append(lambda t: setattr(g, "location", V(.10, -.10, TZ + .10 * abs(math.sin(t * 16)) * math.exp(-t * 7)))); eye = (.3, -3.2, 3.6); s.light(eye, (.1, -.1, 2.0), [(.1, -.1, 2.1)])
    s.camk(0, (.40, -3.5, 4.3), (.10, -.22, 2.12), 46); s.camk(T, (.30, -3.0, 3.95), (.10, -.22, 2.14), 46); s.camk(T + .12, (.6, -2.7, 3.7), (3.2, .6, 3.2), 44)
def a2(s):      # mid-bite, the eyes go red, the interview flashes
    f = seat(s); T = s.b.get("red", .42); g, sp = desk(s, "yi1000a", ("yi1000b",), (-.80, .28, TZ), 14, 100); blink(s, sp, "yi1000b", "yi1000a", .36, .20); fo = foil("foil", .78, 1., half=2, tape=False); fo.location = (1.20, .10, TZ); c = cake("bite", 1); c.scale = (.95,) * 3
    for t, l, h, k in ((0, 8, 6, 0), (.14, 12, 10, 1), (T - .05, 8, 0, 1), (T + .10, -6, -8, 0), (T + .45, -2, 0, 0), (2.2, 0, 2, 0)):
        A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(h, 0, 4); A.upd(); M = f.head.matrix_world; p = M @ V(.02, -.86, .20) if t < T else V(1.15, .60, 2.65); hand(f, "R", p + V(.62, .02, -.22), (-1, -.1, .25), (0, -.5, .8)); hand(f, "L", loc(f, -1.10, -.10, 1.75), (0, -.5, -.8)); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(c, "location", f.props["handR"].matrix_world.translation + V(-.52, -.04, .02)), setattr(c, "rotation_euler", RD(-24, 0, 6))))
    s.face(f, -9, "satisfied"); s.face(f, T - .10, "uhoh"); s.face(f, T, "red_terrified"); shake(f, s, T + .05, 9, .02); eye = (.2, -6, 4.2); s.light(eye, (.1, 1, 3.3), [(.15, 1.7, 3.9)]); s.camk(0, (.35, -4.9, 4.25), (.02, .9, 3.38), 40); s.camk(T, (.30, -4.5, 4.2), (.02, .9, 3.42), 40); s.camk(T + .12, (.22, -4.0, 4.15), (.02, 1.0, 3.48), 42); s.camk(2.2, (.2, -3.6, 4.1), (.02, 1.0, 3.48), 42)
# ---------------------------------------------------------------- stakes
def b1(s):      # the countdown, the bitten brownie beside it
    gone("div_rail")
    g, sp = desk(s, "yi1000a", ("yi959", "yi958")); T = s.b.get("tick", .95); s.hooks.append(lambda t: sp("yi1000a" if t < .30 else "yi959" if t < T + .35 else "yi958")); fo = foil("foil", .85, 1., half=2); fo.location = (-.72, 1.42, TZ); fo.scale = (.8,) * 3; fo.rotation_euler.z = rad(168); cp = P7.tea_cup("cup"); cp.location = (1.42, .95, TZ)
    eye = (.2, 5.0, 4.4); s.light(eye, (.15, .5, 2.6), [(.15, .5, 2.4)]); s.camk(0, (.35, 4.75, 3.95), (.10, .55, 2.55), 38); s.camk(3.2, (.15, 3.75, 3.35), (.10, .55, 2.50), 38)
def b2(s):      # classmates with a private coach on the phone in his hand
    f = seat(s); p = K.get("phone", id="ph", picture=SCR % "coach"); p.scale = (1.6,) * 3; f.torso.rotation_euler.x = rad(4); f.head.rotation_euler = RD(12, 0, -4)
    for t, z in ((0, .0), (1.8, .05), (3, .06)): hand(f, "R", V(.70, .64, 2.20 + z), (-.5, -.2, .8), (.8, -.2, .2)); hand(f, "L", loc(f, -.95, -1.05, 2.0), (0, -1, 0)); s.pose(f, t)
    s.hooks.append(lambda t: (setattr(p, "location", V(.16, .36, 1.84 + .05 * sm(t / 1.8))), setattr(p, "rotation_euler", RD(-6, 0, -3)))); s.face(f, -9, "red_sad", None, (0, -2)); eye = (.2, -5, 4); s.light(eye, (.15, 1.2, 3.4), [(.15, 1.9, 3.9)]); s.camk(0, (.25, -3.1, 3.5), (.15, 1, 3.08), 44); s.camk(2.0, (.2, -2.4, 3.35), (.15, 1, 2.92), 44)
def b3(s):      # the booth sways; the walls themselves are bent in the finished picture (warp14.py)
    f = seat(s); lt = [lantern(f"lb{i}", k) for i, k in enumerate((.9, .8))]; P = [(-1.75, 1.9, 5.2), (2.15, 2.0, 5.3)]; cp = [P7.tea_cup(f"c{i}") for i in range(2)]
    def go(t):
        for i, (g, p) in enumerate(zip(lt, P)): a = 20 * math.sin(t * 5 + i * 2); g.location = V(*p) + V(.45 * math.sin(t * 5 + i * 2), 0, .12 * math.cos(t * 7)); g.rotation_euler = RD(0, a, 0)
        for i, c in enumerate(cp): c.location = ((-1.05, 1.35)[i] + .16 * math.sin(t * 6 + i), .45, TZ); c.rotation_euler = RD(0, 7 * math.sin(t * 6 + i), 0)
    s.hooks.append(go)
    for i in range(9):
        t = i * .36; a = 1 if i % 2 else -1; A.zero(f); f.torso.rotation_euler = RD(7, 6 * a, 0); f.head.rotation_euler = RD(-4, -7 * a, 16 * a); A.upd(); [hand(f, q, V(.15 + x * 1.0, .85, TZ + .20), (-x * .2, -1, 0), (0, 0, 1), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "redder_uhoh"); s.face(f, .9, "redder_terrified"); eye = (.3, -7, 4.2); s.light(eye, (.15, 1.5, 3.8), [(.15, 1.8, 3.9)]); s.camk(0, (.35, -6.6, 4.0), (.15, 1.6, 3.95), 34); s.camk(3.0, (.05, -5.6, 3.9), (.15, 1.6, 3.95), 34)
# ---------------------------------------------------------------- the fix
def c1(s):      # five teacups, one after the other, the empty ones fly; the hand holds the cup at its side so the cup stays visible
    f = seat(s); D = s.b.get("cup", .35); C = [P7.tea_cup(f"c{i}") for i in range(5)]; [setattr(o, "scale", o.scale * .84) for o in C]; X = [(-.45, -.35), (.10, -.45), (.62, -.40), (1.12, -.20), (1.55, .10)]; order = [3, 1, 4, 0, 2]; r = random.Random(3); fly = [V(r.uniform(-1, 1), 0, 0) for _ in C]; mouth = lambda: f.head.matrix_world @ V(0, -.80, .34)
    for n in range(6):
        t = n * D; q = "R" if n % 2 == 0 else "L"; x = 1 if q == "R" else -1
        for dt, h, k in ((.0, 10, 0), (.40 * D, -16, 1), (.80 * D, -20, 1)):
            A.zero(f); f.torso.rotation_euler.x = rad(8 - 10 * k); f.head.rotation_euler.x = rad(h); A.upd(); p = V(X[order[min(n, 4)]][0], .45, 2.45) if not k else mouth() + V(x * .92, .10, -.42); hand(f, q, p, (-x, -.1, .2), (0, -.3, 1)); hand(f, "L" if q == "R" else "R", V(-x * 1.15, .85, 2.35), (x * .4, -.8, .3)); s.pose(f, t + dt)
    def go(t):
        A.upd()
        for n, i in enumerate(order):
            o = C[i]; t0 = n * D; u = t - t0; x = 1 if n % 2 == 0 else -1; h_ = V(-x * -.55, .55, 3.3)
            if u < .10 * D: o.location = (*X[i], TZ); o.rotation_euler = (0, 0, 0)
            elif u < D: h = f.props["hand" + "RL"[n % 2]].matrix_world.translation; w = sm((u / D - .10) / .3); o.location = V(*X[i], TZ).lerp(h + V(-x * .62, -.30, -.10), w); o.rotation_euler = RD(-58 * sm((u / D - .30) / .3), 0, 0)
            else: v = min(1, (u - D) / .22); o.location = h_.lerp(V(-.86, -.30, TZ + .36 + .23 * n), v) + V(0, 0, 1.1 * math.sin(math.pi * v) * (1 - v * .5)); o.rotation_euler = RD(180 * v, 0, 20 * n * v)      # empty: it joins the tower, upside down
    s.hooks.append(go); s.face(f, -9, "red_frantic"); [s.face(f, n * D + .36 * D, "red_squint" if n % 2 else "red_frantic", "OH") for n in range(5)]; [s.face(f, n * D, "red_frantic") for n in range(1, 5)]
    eye = (.2, -6, 4.2); s.light(eye, (.15, 1.2, 3.4), [(.15, 1.7, 3.9)]); s.camk(0, (.35, -5.2, 4.15), (.15, 1.2, 3.30), 40); s.camk(2.0, (.2, -4.4, 4.05), (.15, 1.2, 3.42), 40)
def c2(s):      # dry white rice, straight into the mouth
    f = seat(s); ricesack((-1.12, .62, TZ), 14); b = K.get("bowl", id="rb", food="rice", loc=(.20, -.02, TZ), r=.66); per = .50; mouth = lambda: f.head.matrix_world @ V(0, -.74, .28)
    for i in range(int(s.len / per) + 2):
        for dt, k in ((0, 0), (.42 * per, 1), (.72 * per, 1)): t = i * per + dt; A.zero(f); f.torso.rotation_euler.x = rad(14 - 6 * k); f.head.rotation_euler = RD(12 - 20 * k, 0, 3); A.upd(); hand(f, "R", V(.55, .15, TZ + .75) if not k else mouth() + V(.58, .06, -.16), (-1, -.05, .15), (0, -.4, 1)); hand(f, "L", V(-.52, .25, TZ + .42), (.7, -.5, 0), (0, 0, 1)); s.pose(f, t)
    [grains(s, lambda t: V(.12, .55, 3.18), .38 * per + i * per, 20, 5 + i, 1.15, .008) for i in range(5)]
    pile = E.sphere("fist", .20, (0, 0, 0), FS.pmat("s14_rice", "#FFFDF4", .45, .2), None, seg=16); s.hooks.append(lambda t: (A.upd(), setattr(pile, "location", f.props["handR"].matrix_world.translation + V(-.40, -.06, .06)), setattr(pile, "scale", (1.1, .9, .6) if (t / per) % 1 < .70 else (.01,) * 3)))
    s.face(f, -9, "red_frantic"); [s.face(f, i * per + d, "red_terrified", v) for i in range(6) for d, v in ((.0, None), (.30 * per, "AH"), (.62 * per, "AH"), (.80 * per, "EE"))]
    eye = (.3, -5.5, 4.1); s.light(eye, (.1, 1.2, 3.4), [(.15, 1.7, 3.9)]); s.camk(0, (.45, -4.6, 4.2), (-.05, 1.1, 3.22), 40); s.camk(2.4, (.35, -3.9, 4.1), (-.02, 1.1, 3.32), 40)
def c3(s):      # it only got worse
    f = seat(s); T = s.b.get("red", .25); M_ = FS.pmat("s14_rice", "#FFFDF4", .45, .2); A.zero(f); f.torso.rotation_euler.x = rad(6); f.head.rotation_euler = RD(-2, 0, 0); A.upd(); [hand(f, q, V(.15 + x * .95, .85, TZ + .20), (-x * .2, -1, 0), (0, 0, 1), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, 0); f.head.rotation_euler = RD(-4, 4, 0); s.pose(f, 1.6)
    r = random.Random(4)
    for i in range(9): o = SK.block("ricef", (.05, .04, .11), (r.uniform(-.34, .34), -f.hd / 2 - .02, f.CH + r.uniform(.02, .20)), M_, f.head, .015); o.rotation_euler.y = r.uniform(0, 3)
    s.face(f, -9, "red_deadpan"); s.face(f, T, "redder_dazed"); s.face(f, T + .30, "redder_terrified"); eye = (.2, -4, 4); s.light(eye, (.15, 1.8, 3.9), [(.15, 1.7, 3.9)]); s.camk(0, (.20, -2.4, 4.0), (.15, 1.8, 3.92), 46); s.camk(T, (.18, -1.6, 4.0), (.15, 1.8, 3.92), 46); s.camk(1.4, (.16, -1.2, 4.0), (.15, 1.8, 3.92), 46)
# ---------------------------------------------------------------- Mom
def d1(s):      # the navy blazer lands on his shoulders
    a = red(CK.make("leo")); b = red(blazer()); m = CK.make("mom"); T = s.b.get("throw", .45); c = coat(); H = T + .17
    for f, n in ((a, 0), (b, 1)):
        A.place(f, dict(pos=(-3.55, -4.6, 0), rot=-10, seated=False))
        for t, l, z in ((0, 4, -30), (T, 2, -34), (H, 14, -10), (H + .12, -5, 6), (H + .5, 2, 0), (2.4, 2, 0)): A.zero(f); f.torso.rotation_euler = RD(l, 0, 0); f.head.rotation_euler = RD(-l * .3, 4 if t < T else 0, z); A.upd(); [hand(f, q, loc(f, x * (1.05 if t < H else 1.30), -.65, 2.0 if t < H or t > H + .4 else 2.45), (0, -.8, -.3)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
        s.face(f, -9, "red_dazed"); s.face(f, H, "red_terrified_shout"); s.face(f, H + .45, "red_disbelief")
    A.place(m, dict(pos=(-6.35, -4.3, 0), rot=44, seated=False))
    for t, u in ((0, -.6), (T - .06, -1), (T + .08, 1), (T + .4, .8), (2.4, .4)): A.zero(m); m.torso.rotation_euler = RD(4 + 9 * max(0, u), 0, -14 * u); m.head.rotation_euler = RD(0, 0, -8); A.upd(); [hand(m, q, loc(m, x * .75, -.75 - .60 * max(0, u), 2.55 + .15 * u), (0, -.8, .4)) for q, x in (("R", 1), ("L", -1))]; s.pose(m, t)
    A.upd(); p0 = loc(m, 0, -1.35, 2.10); p1 = loc(a, 0, .05, 2.65)
    def go(t):
        a.root.location.z += -60 if t >= H else 0; b.root.location.z += -60 if t < H else 0; u = max(0, min(1, (t - T) / .17)); q = p0.lerp(p1, u); q.z += .55 * math.sin(math.pi * u); c.location = q if t < H else V(0, 0, -60); c.rotation_euler = RD(-20 * u, 25 * math.sin(math.pi * u), 50 - 60 * u)
    s.hooks.append(go); talk(s, m, "shouting", "1404"); eye = (-4.6, -12, 4); s.light(eye, (-4.6, -4.4, 3.4), [(-3.55, -4.6, 3.9), (-6.35, -4.3, 3.8), (-6.35, -4.3, 1.9), (-5.2, -4.4, 1.6), (-3.55, -4.6, 1.8)]); s.camk(0, (-4.8, -11.9, 4.0), (-4.98, -4.4, 3.0), 30); s.camk(H, (-4.8, -11.7, 4.0), (-4.95, -4.4, 3.0), 30); s.camk(H + .10, (-4.7, -11.1, 4.0), (-4.88, -4.4, 3.1), 30); s.camk(2.4, (-4.7, -10.7, 4.0), (-4.85, -4.4, 3.1), 30)
def d2(s):      # shoved into Booth Four, the laptop rings
    f = seat(s, "b"); L0 = f.root.location.copy(); m = CK.make("mom"); A.place(m, dict(pos=(-3.30, -.75, 0), rot=100, seated=False)); T = s.b.get("shove", .22); g, sp = desk(s, "ringa", ("ringb",), (.62, -.62, TZ), -10, 100); blink(s, sp, "ringb", "ringa", .34, .17)
    for t, x, l, y in ((0, -1.7, 4, -16), (T, -1.4, 6, -20), (T + .20, .22, 4, 20), (T + .36, 0, 12, -6), (T + .6, 0, 8, 0), (3, 0, 9, 0)): A.zero(f); f.root.location = L0 + V(x, 0, .30 * (x < -1)); f.torso.rotation_euler = RD(l, y, 0); f.head.rotation_euler = RD(0, -y * .4, 0 if t < T + .3 else -8); A.upd(); [hand(f, q, loc(f, k * 1.25, -.75, 3.1 if t < T + .3 else 2.05), (0, -.6, .6)) for q, k in (("R", 1), ("L", -1))]; s.pose(f, t)
    for t, u in ((0, .2), (T, .5), (T + .16, 1), (T + .5, .9), (T + .8, .2), (3, .2)): A.zero(m); m.torso.rotation_euler = RD(4 + 14 * u, 0, 0); m.head.rotation_euler = RD(-6 * u, 0, -38 if t < T + .3 else -52); A.upd(); hand(m, "R", loc(m, .5, -.7 - 1.0 * u, 3.0), (0, -1, .5)); hand(m, "L", loc(m, -.5, -.7 - 1.0 * u, 3.0) if t < T + .6 else loc(m, -.55, -1.25, 2.9), (0, -1, .5)); s.pose(m, t)
    s.face(f, -9, "red_terrified_shout"); s.face(f, T + .5, "red_uhoh"); s.face(f, T + 1.0, "red_dazed"); shake(m, s, T + .7, 9, .012); talk(s, m, "shouting", "1404"); eye = (.4, -7, 4.2); s.light(eye, (-.6, .6, 3.4), [(.15, 1.8, 3.9), (-2.9, -1.5, 3.8)]); s.camk(0, (.6, -8.4, 4.3), (-1.66, .2, 3.15), 31); s.camk(T + .3, (.5, -8.0, 4.3), (-1.62, .2, 3.15), 31); s.camk(2.6, (.4, -7.7, 4.2), (-1.62, .2, 3.15), 31)
# ---------------------------------------------------------------- the interview
def study(s):
    """his study: wood wall, two bookcases, a lamp, a blue pennant colour field"""
    wd = FS.pmat("s14_wood", "#6B3F22", .55, .15, bump=.05, bscale=3); wl = FS.pmat("s14_wall", "#3E5A4C", .85, 0); br = FS.pmat("s14_brass", "#C99A3C", .35, .4, metallic=.4); SK.block("st_w", (16, .2, 12), (0, 2.6, 4), wl, None, 0); SK.block("st_f", (16, 14, .2), (0, -3, -.1), wd, None, 0); r = random.Random(11); col = ("#8E2430", "#22376E", "#2F6B4B", "#C99A3C", "#5A3F24", "#E2D8C0", "#6B4FA0")
    for x0 in (-2.75, 2.75):
        SK.block("st_c", (3.0, .5, 8), (x0, 2.35, 4), FS.pmat("s14_wood2", "#4A2A16", .6, .1), None, .03)
        for j in range(5):
            z = 1.4 + j * 1.25; SK.block("st_s", (3.0, .75, .12), (x0, 2.05, z), wd, None, .02); x = x0 - 1.35
            while x < x0 + 1.25: w, h = r.uniform(.14, .30), r.uniform(.70, 1.02); SK.block("st_b", (w, .5, h), (x + w / 2, 2.0, z + .06 + h / 2), FS.pmat("s14_b" + str(k := r.randrange(7)), col[k], .7, .1), None, .02); x += w + .012
    q = SK.empty("st_p", (0, 2.44, 5.15)); SK.block("st_pf", (1.95, .08, 1.35), (0, 0, 0), br, q, .03); SK.block("st_pb", (1.75, .10, 1.15), (0, -.02, 0), FS.pmat("s14_blue", "#0F4DBA", .7, .1), q, .02)
    SK.block("st_d", (7, 2.0, .16), (0, -1.75, 1.95), wd, None, .04); w = bpy.context.scene.world; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .42, .32, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .45
    P5.lamp("skey", "AREA", (-3.2, -6.0, 6.6), 420, (1, .86, .68), 2.2, (0, 0, 3.6)); P5.lamp("sfill", "AREA", (3.6, -5.0, 4.5), 130, (.75, .85, 1), 2.5, (0, 0, 3.4)); P5.lamp("swarm", "AREA", (0, -.6, 7.4), 220, (1, .72, .42), 2.0, (0, 2.2, 3.4))
def frame_ui(s, eye, at, lens, d, name, thumb):
    """the edges of the call: green line, name, the small second window and the bar at the bottom; d = distance in front of the lens. The camera must stand still"""
    c = s.cam; c.location = V(*eye); s.tgt.location = V(*at); c.data.lens = lens; A.upd(); M = c.matrix_world.copy(); sw = max(c.data.sensor_width, .1); H_ = d * sw / lens; W_ = H_ * 9 / 16; g = SK.empty("ui", (0, 0, 0)); g.matrix_world = M @ Matrix.Translation((0, 0, -d)) @ Matrix.Rotation(rad(-90), 4, "X")
    gr = own("s14_green", "#38E07B", .8, "#38E07B"); t = .012 * W_
    for a, b in (((W_, .004, t), (0, 0, H_ / 2 - t / 2)), ((t, .004, H_), (-W_ / 2 + t / 2, 0, 0)), ((t, .004, H_), (W_ / 2 - t / 2, 0, 0))): SK.block("ui_l", a, b, gr, g, 0)
    card("ui_bar", W_, W_ * 220 / 1080, "bar", g, .75).location = (0, -.002, -H_ / 2); card("ui_n", W_ * .46, W_ * .46 * 120 / 620, name, g, .75).location = (-W_ * .235, -.003, -H_ / 2 + W_ * .225); q = SK.empty("ui_t", (W_ * .335, -.004, H_ * .16), g); k = W_ * .27; SK.block("ui_tb", (k * 1.06, .003, k * 1.36), (0, .002, k * .65), own("s14_white", "#FFFFFF", .5, "#FFFFFF"), q, 0); card("ui_tp", k, k * 1.3, thumb, q, .6)
UI = ((0, -6.4, 3.75), (0, 0, 3.60), 50)
def alum(s):
    f = CK.make("alum"); A.place(f, dict(pos=(0, 0, .15), rot=0, seated=False))
    for i in range(7): t = i * .5; A.zero(f); f.torso.rotation_euler = RD(3 + (i % 2), 0, 0); f.head.rotation_euler = RD(3 * (i % 2), (2, -4)[i % 2], (4, -3)[i % 2]); A.upd(); [hand(f, q, loc(f, x * .30, -1.10, 2.20 + .05 * (i % 2)), (-x * .8, -.3, .2), (0, -.2, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    return f
def e1(s): study(s); f = alum(s); frame_ui(s, *UI, 3.2, "name_y", "leo_cam"); s.camk(0, *UI); talk(s, f, "smile", "1405")      # the interviewer fills the window
def e2(s):      # what the webcam sees: Leo, far too close
    f = seat(s, "b"); eye, at, le = (.29, -1.05, 3.30), (.29, 1.4, 3.60), 34; drops_ = []
    for i in range(7): t = i * .34; A.zero(f); u = min(1, t / 1.0); f.torso.rotation_euler = RD(20 + 7 * u, 0, 0); f.head.rotation_euler = RD(-20 - 6 * u, (3, -5)[i % 2], (2, -3)[i % 2]); A.upd(); [hand(f, q, V(.15 + x * 1.05, .70, TZ + .22), (-x * .2, -1, 0), (0, 0, 1), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "red_terrified"); s.face(f, .45, "red_dazed"); s.face(f, .80, "red_terrified"); shake(f, s, 0, 9, .015); s.light((.15, -1.2, 3.6), (.15, 1.6, 3.8), [(.15, 1.3, 3.8)]); frame_ui(s, eye, at, le, 1.1, "name_l", "alum_cam"); s.camk(0, eye, at, le)
# ---------------------------------------------------------------- delirium
def hamlet(s, f, t, u=1., bob_=0.):      # the cookie held up at arm's length, he speaks to it
    A.zero(f); f.torso.rotation_euler = RD(-3, 3, 0); f.head.rotation_euler = RD(-3, 5, 30 * u); A.upd(); hand(f, "R", V(1.15, .95, 2.4).lerp(V(1.62, .62, 3.02 + bob_), u), (0, -.5, 1), (0, -1, 0)); hand(f, "L", loc(f, -.62, -.85, 2.35), (.8, -.2, .2), (0, -.4, 1)); s.pose(f, t)
def f1(s):      # lanterns orbit his head
    f = seat(s, "b"); c = fcookie("fc", 1.0); g, sp = desk(s, "call", (), (-.25, -.20, TZ), 180); T = s.b.get("lift", .15); hamlet(s, f, 0, .2); hamlet(s, f, T, .4); hamlet(s, f, T + .4, 1); hamlet(s, f, 2.6, 1, .08); L_ = [lantern(f"lo{i}", .62) for i in range(6)]
    def go(t):
        for i, o in enumerate(L_): a = 2 * math.pi * i / 6 + t * 1.9; o.location = V(.15 + 1.75 * math.cos(a), 1.95 + .95 * math.sin(a), 5.42 + .18 * math.sin(a * 2 + t * 2)); o.rotation_euler = RD(0, 14 * math.sin(a), 0)
        A.upd(); c.location = f.props["handR"].matrix_world.translation + V(-.10, -.22, .60); c.rotation_euler = RD(0, 16, 10)
    s.hooks.append(go); talk(s, f, "red_serene", "1406"); eye = (.3, -8, 4); s.light(eye, (.2, 1.3, 3.9), [(.15, 1.8, 3.9), (1.2, .8, 3.8)]); s.camk(0, (.9, -7.6, 3.7), (.45, 1.3, 3.85), 36); s.camk(2.6, (-.6, -6.9, 3.7), (.45, 1.3, 3.88), 36)
def f2(s):      # to the cookie, dead serious
    f = seat(s, "b"); c = fcookie("fc", 1.0); [hamlet(s, f, t, 1, b) for t, b in ((0, 0), (.5, .10), (1.0, 0), (1.6, .10), (2.2, 0))]; s.hooks.append(lambda t: (A.upd(), setattr(c, "location", f.props["handR"].matrix_world.translation + V(-.10, -.22, .60)), setattr(c, "rotation_euler", RD(0, 16 + 5 * math.sin(t * 5), 10 + 10 * math.sin(t * 3)))))
    talk(s, f, "red_for_yale" if 0 else "red_focused", "1406"); eye = (-.3, -5.2, 3.9); s.light(eye, (.5, 1.4, 3.8), [(.15, 1.8, 3.9), (1.2, .8, 3.8)]); s.camk(0, (-.35, -4.9, 3.75), (.86, 1.4, 3.66), 40); s.camk(2.2, (-.30, -4.4, 3.8), (.90, 1.4, 3.70), 40)
def f3(s):      # everything on the table floats, so does he
    f = seat(s, "b"); L0 = f.root.location.copy(); g, sp = desk(s, "call", (), (-.95, -.10, TZ), 160); T = s.b.get("float", .10); O = [(g, V(-.95, -.10, TZ), 1.15, (8, 14, 160))]; fc = fcookie("fc", 1.1); O.append((fc, V(1.75, .20, TZ + .4), .55, (10, -25, 12)))
    for i, (x, y) in enumerate(((.20, -.45), (.92, -.70), (-.30, .35))): o = P7.tea_cup(f"c{i}"); O.append((o, V(x, y, TZ), (.70, 1.95, 2.25)[i], (30 + 20 * i, -40 + 30 * i, 0)))
    ch = K.get("chopsticks", id="chp"); O.append((ch, V(.6, .4, TZ + .1), 1.9, (70, 30, 40)))
    def go(t):
        u = sm((t - T) / 1.5); D_ = (-.25, -.12, .42, .75, -1.10, .85)      # they drift apart, his face stays free, nothing touches
        for i, (o, p, h, r) in enumerate(O): o.location = p + V((D_[i] + .08 * math.sin(t * 2 + i)) * u, 0, h * u + .10 * math.sin(t * 3 + i) * u); o.rotation_euler = RD(r[0] * u, r[1] * u, r[2])
    s.hooks.append(go)
    for t, z in ((0, 0), (T, 0), (T + 1.4, .62), (3, .70)): k = z / .7; A.zero(f); f.root.location = L0 + V(0, 0, z); f.torso.rotation_euler = RD(-6 * k, 5 * k, 0); f.head.rotation_euler = RD(-6 * k, 6 * k, 0); A.upd(); [hand(f, q, loc(f, x * (1.1 + .75 * k), -.45, 2.2 + 1.25 * k), (x, -.2, .4 * k), (0, 0, 1), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    talk(s, f, "red_serene", "1406"); eye = (.2, -7, 4); s.light(eye, (.15, 1.3, 3.7), [(.15, 1.8, 4.2)]); s.camk(0, (.4, -5.9, 3.9), (.15, 1.3, 3.55), 38); s.camk(2.2, (.0, -5.4, 3.7), (.15, 1.3, 3.80), 38)
# ---------------------------------------------------------------- blackout
NM = 9
def g1(s):      # his square melts into wonton soup and runs over the keys
    gone("div_rail"); g, sp = desk(s, "call", tuple(f"melt{i}" for i in range(1, NM))); T = s.b.get("melt", .6); s.hooks.append(lambda t: sp("call" if t < T else f"melt{max(1, min(NM - 1, 1 + int((t - T) / .075)))}")); m = FS.pmat("s14_soup", "#E0A03C", .15, .5)
    r = random.Random(2); n = 40
    def pool(name, z, rx, ry, seed):      # a flat puddle with a wavy edge
        q = random.Random(seed); ph = [q.uniform(0, 6) for _ in range(3)]; vs = [(0, 0, z)]; R_ = [1 + .10 * math.sin(3 * a + ph[0]) + .07 * math.sin(5 * a + ph[1]) + .04 * math.sin(9 * a + ph[2]) for a in [2 * math.pi * i / n for i in range(n)]]
        for k, h in ((.82, z), (.97, z * .7), (1.0, 0)): vs += [(rx * k * R_[i] * math.cos(2 * math.pi * i / n), ry * k * R_[i] * math.sin(2 * math.pi * i / n), h) for i in range(n)]
        F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(2) for i in range(n)]; o = SK._mesh(name, vs, F, m, None); [setattr(p_, "use_smooth", True) for p_ in o.data.polygons]; return o
    keys = pool("soupk", .05, .74, .46, 1); tab = pool("soupt", .05, 1.15, .52, 2); WT = []
    for i, (x, y) in enumerate(((-.22, .98), (.42, 1.10), (.02, 1.62), (.78, 1.55))): w = K.get("dumpling", id=f"wt{i}"); w.scale = (.52,) * 3; w.rotation_euler.z = rad(40 * i); WT.append((w, x, y))
    def go(t):
        u, v = sm((t - T - .15) / .55), sm((t - T - .55) / .7); keys.scale = (.15 + .85 * u, max(.02, u), 1); keys.location = (.15, .62 + .42 * u, TZ + .115); keys.hide_render = u <= 0; tab.scale = (.3 + .7 * v, max(.02, v), 1); tab.location = (.15, 1.38 + .22 * v, TZ + .005); tab.hide_render = v <= 0
        for i, (w, x, y) in enumerate(WT): q = max(0, min(1, (t - T - .30 - .14 * i) / .35)); w.location = V(mix(.15 + (x - .15) * .6, x, q), mix(.68, y, q), mix(TZ + .20, TZ + (.15 if y < 1.3 else .04), q)); k_ = .52 * min(1, q * 3); w.scale = (max(.01, k_),) * 3; [setattr(k, "hide_render", q <= 0) for k in w.children_recursive if k.type == "MESH"]
    s.hooks.append(go); puffs(s, lambda t: V(.15, 1.0, TZ + .25), 4, T + .3, .30, .9, .7)
    eye = (.2, 5.0, 4.4); s.light(eye, (.15, .5, 2.6), [(.15, .5, 2.4)]); s.camk(0, (.35, 4.3, 3.7), (.12, .65, 2.46), 40); s.camk(T, (.28, 3.8, 3.4), (.12, .65, 2.46), 40); s.camk(2.4, (.18, 3.6, 3.45), (.14, .75, 2.36), 40)
def flop(s, f, t, u, tw=0): A.zero(f); f.torso.rotation_euler = RD(66 * u, 0, tw); f.head.rotation_euler = RD(10 * u, 8 * u, 4); A.upd(); [hand(f, q, V(.15 + x * mix(1.0, 1.45, u), mix(.9, .15, u), TZ + .22), (-x * .1, -1, 0), (0, 0, 1), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
def g2(s):      # sways and hits the table face first
    f = seat(s, "b"); T = s.b.get("flop", .3); flop(s, f, 0, .02, -4); flop(s, f, max(.05, T - .16), -.06, 4); down(s, f, T); down(s, f, T + .08, 6); down(s, f, T + .18, 0); down(s, f, 4, 0); C = [P7.tea_cup(f"c{i}") for i in range(4)]; P = [(-1.3, -.55), (1.55, -.45), (-1.55, .35), (1.75, .45)]
    def go(t):
        v = t - T
        for i, (o, p) in enumerate(zip(C, P)): h = max(0, 2.4 * v - 7 * v * v) if v > 0 else 0; o.location = V(*p, TZ + h * (1 + .3 * (i % 2))); o.rotation_euler = RD(0, 30 * h * (-1) ** i, 0)
    s.hooks.append(go); s.face(f, -9, "red_dazed"); s.face(f, T - .10, "dead"); eye = (.4, -6, 4.3); s.light(eye, (.15, .8, 3.0), [(.15, 1.6, 3.8), (.15, 0, 2.6)]); s.camk(0, (.45, -5.6, 4.2), (.15, .9, 3.45), 40); s.camk(T - .05, (.42, -5.3, 4.2), (.15, .9, 3.45), 40); s.camk(T + .12, (1.2, -5.6, 4.6), (.30, .3, 2.75), 38); s.camk(3, (1.1, -4.9, 4.5), (.32, .2, 2.70), 38)
def down(s, f, t, z=0, yaw=52): A.zero(f); f.torso.rotation_euler = RD(63, 0, 0); f.head.rotation_euler = RD(-6 + z, 0, 0); f.head.rotation_euler = RD(-30, yaw, 6 + z); A.upd(); hand(f, "R", V(1.55, .25, TZ + .22), (-.1, -1, 0), (0, 0, 1), "flat"); hand(f, "L", V(-1.25, .25, TZ + .22), (.1, -1, 0), (0, 0, 1), "flat"); s.pose(f, t)
def g3(s):      # at table height: out cold
    f = seat(s, "b"); down(s, f, 0); down(s, f, 1.2, 2); down(s, f, 3, -1); cp = P7.tea_cup("cup"); cp.location = (-1.45, -.35, TZ); fc = fcookie("fc", .7); fc.location = (-.85, -.72, TZ + .28); s.face(f, -9, "dead"); eye = (.6, -4.4, 3.0); s.light(eye, (.15, 0, 2.5), [(.15, -.1, 2.6)]); s.camk(0, (1.5, -5.2, 3.1), (.42, -.1, 2.62), 42); s.camk(2.6, (1.3, -4.6, 2.95), (.42, -.1, 2.58), 42)
# ---------------------------------------------------------------- next morning
def wrap(f):
    """a used cookie wrapper: crinkled clear-silver film, both ends pleated like a fan, a small red label"""
    g = SK.empty("wr", (f.hw * .365, -f.hd / 2 - .035, f.CH + f.hh * .10), f.head); g.scale = (.78,) * 3; g.rotation_euler = RD(4, 16, 10); m = FS.pmat("s14_film", "#E8EEF2", .18, .6); r = random.Random(3); n, k = 13, 6; vs = []
    for i in range(n):
        u = 2 * i / (n - 1) - 1; e = max(0, (abs(u) - .62) / .38); h = .15 * (1 - .55 * math.exp(-((abs(u) - .62) / .09) ** 2)) * (1 + .35 * e)
        for j in range(k): v = 2 * j / (k - 1) - 1; vs.append((u * .34 + (.03 * (j % 2) * (1 if u > 0 else -1) if e == 1 else 0), -.035 * (1 - abs(u)) - r.uniform(0, .03) - (.03 * (j % 2) if e else 0), .15 + v * h))
    F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]; T = [q for a, b, c, d in F for q in ((a, b, c), (a, c, d))]; T += [tuple(q + n * k for q in x[::-1]) for x in T]; SK._mesh("wr_b", vs + [(x, y + .012, z) for x, y, z in vs], T, m, g)
    o = card("wr_c", .27, .193, "wrapper", g, .25); o.location = (0, -.075, .055); return g
def h1(s):      # jolts up, the wrapper sticks to his cheek
    f = seat(s, "b"); wrap(f); T = s.b.get("jolt", .12); down(s, f, 0); down(s, f, T); g, sp = desk(s, "sleep", (), (-1.25, .20, TZ), 160)
    for t, l, z in ((T + .16, -12, -14), (T + .32, 4, 10), (T + .6, 0, -4), (1.4, 2, -18), (1.8, 2, -16), (3, 3, -16)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(-l * .4, 0, z); A.upd(); [hand(f, q, V(.15 + x * 1.05, .80, TZ + .22), (-x * .2, -1, 0), (0, 0, 1), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "dead"); s.face(f, T + .08, "terrified_shout"); s.face(f, T + .6, "confused"); s.face(f, 1.4, "disbelief"); eye = (.4, -6, 4.1); s.light(eye, (.15, 1, 3.4), [(.15, 1.7, 3.9), (.15, 0, 2.6)]); s.camk(0, (.5, -5.2, 3.7), (.15, .8, 3.0), 40); s.camk(T + .25, (.45, -4.9, 4.0), (.10, 1.2, 3.55), 40); s.camk(2.6, (.4, -4.1, 4.0), (.10, 1.2, 3.55), 40)
def h2(s):      # ping: green
    gone("div_rail"); g, sp = desk(s, "sleep", ("met",)); T = s.b.get("ping", .2); s.hooks.append(lambda t: sp("sleep" if t < T else "met")); cp = P7.tea_cup("cup"); cp.location = (1.45, 1.0, TZ); eye = (.2, 5.0, 4.4); s.light(eye, (.15, .5, 2.6), [(.15, .5, 2.4)]); s.camk(0, (.38, 4.6, 3.85), (.13, .6, 2.50), 40); s.camk(T, (.36, 4.5, 3.8), (.13, .6, 2.50), 40); s.camk(T + .14, (.28, 3.7, 3.35), (.14, .58, 2.46), 40); s.camk(3.4, (.16, 3.25, 3.15), (.15, .58, 2.44), 40)
def h3(s):      # he reads it twice, then the relief
    f = seat(s, "b"); wrap(f); T = s.b.get("get", .45); g, sp = desk(s, "met", (), (-1.15, .10, TZ), 160)
    for t, l, z, u in ((0, 9, -20, 0), (T, 11, -22, 0), (T + .18, -6, -6, 1), (T + .6, -2, -2, 1), (3, 1, 2, 1)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(4 - 6 * u, 0, z); A.upd(); [hand(f, q, V(.15 + x * mix(1.0, .95, u), mix(.80, .75, u), TZ + mix(.22, .78, u)), (-x * .3, -.6, .1 + .7 * u), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "confused"); s.face(f, T, "disbelief"); s.face(f, T + .55, "huge_joy"); eye = (.3, -6, 4.1); s.light(eye, (.15, 1.2, 3.7), [(.15, 1.7, 3.9)]); s.camk(0, (.38, -4.2, 4.0), (.12, 1.2, 3.62), 40); s.camk(T, (.35, -3.9, 4.0), (.12, 1.2, 3.62), 40); s.camk(T + .2, (.28, -3.1, 4.0), (.13, 1.3, 3.75), 41); s.camk(2.6, (.25, -2.7, 4.0), (.14, 1.3, 3.76), 41)
# ---------------------------------------------------------------- fresh disaster
def i1(s):      # passed: both fists up
    f = seat(s, "b"); L0 = f.root.location.copy(); wrap(f); T = s.b.get("fists", .4); g, sp = desk(s, "met", (), (-1.15, .10, TZ), 160)
    for t, l, a, z in ((0, 3, 0, 0), (T - .08, 8, 0, 0), (T + .10, -8, 1, .35), (T + .30, -4, 1, 0), (T + .5, -7, 1, .22), (T + .7, -4, 1, 0), (2, -4, 1, 0)): A.zero(f); f.root.location = L0 + V(0, 0, z); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(-l * .5, 0, 0); A.upd(); [hand(f, q, loc(f, x * (.95 if not a else 1.25), -.8 if not a else -.35, 2.2 if not a else 4.15), (0, -.6, .6) if not a else (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "disbelief"); talk(s, f, "huge_joy", "1409", frm=T - .1); eye = (.3, -6.4, 4.1); s.light(eye, (.15, 1.4, 3.8), [(.15, 1.8, 3.9)]); s.camk(0, (.4, -5.0, 4.0), (.15, 1.4, 3.6), 38); s.camk(T, (.4, -6.0, 4.0), (.15, 1.4, 3.85), 36); s.camk(1.6, (.35, -6.4, 4.0), (.15, 1.4, 3.9), 36)
def last(s, two):
    f = seat(s, "b"); wrap(f); g = red(CK.make("grandpa")); A.place(g, s.S["marks"]["booth4_left"]); fo = foil("foil", .82, 1., half=2 if not two else 0, brownie=False, tape=not two); fo.location = (-1.02, -.30, TZ); fo.rotation_euler.z = rad(40); c = cake("half", 2); cp = P7.tea_cup("cup"); B = s.b.get("bite", .8); S_ = s.b.get("sip", .05); W = s.b.get("wide", .75); mouth = lambda: g.head.matrix_world @ V(0, -.80, .40)
    if not two:
        for t, k in ((0, 0), (.42, .15), (B - .10, 1), (B, 1), (B + .25, .85), (3, .85)): A.zero(g); g.torso.rotation_euler = RD(6 + 4 * k, 0, -20); g.head.rotation_euler = RD(6 * k, 0, -14); A.upd(); hand(g, "R", V(-1.10, -.35, 2.45).lerp(g.head.matrix_world @ V(.66, -.80, .16), k), g.head.matrix_world.to_3x3() @ V(-1, -.1, .2), (0, 0, 1)); hand(g, "L", V(-1.15, .55, 2.10), (.6, -.6, 0)); s.pose(g, t)
        s.hooks.append(lambda t: (A.upd(), setattr(c, "location", g.props["handR"].matrix_world.translation + g.head.matrix_world.to_3x3() @ V(-.50, -.04, .02)), setattr(c, "rotation_euler", RD(-14, 0, 56)), setattr(cp, "location", V(-.85, .75, TZ)))); s.face(g, -9, "serene"); s.face(g, B - .28, "serene", "AH"); s.face(g, B, "satisfied"); [s.face(g, B + .12 * i, "satisfied", ("EE", None)[i % 2]) for i in range(1, 8)]
    else:
        for t, k in ((0, .6), (S_ + .10, 1), (W, 1), (W + .22, .35), (3, .30)): A.zero(g); g.torso.rotation_euler = RD(4, 0, -24); g.head.rotation_euler = RD(-7 * k, 0, -18); A.upd(); hand(g, "R", V(-1.05, -.20, 2.5).lerp(g.head.matrix_world @ V(.62, -.84, .10), k), g.head.matrix_world.to_3x3() @ V(-1, -.1, .1), (0, 0, 1)); hand(g, "L", loc(g, -1.18, .10, 1.55), (0, -.3, -1)); s.pose(g, t)      # this hand rests at his side: over the foil it hid the brownie
        c.location = (-1.02, -.30, TZ + .04); c.scale = (1.0,) * 3; s.hooks.append(lambda t: (A.upd(), setattr(cp, "location", g.props["handR"].matrix_world.translation + g.head.matrix_world.to_3x3() @ V(-.52, -.06, -.26)), setattr(cp, "rotation_euler", RD(0, -34 * sm((t - S_) / .1) * (1 - sm((t - W) / .15)), 0)))); s.face(g, -9, "sipping_closed"); s.face(g, W, "red_terrified"); s.face(g, W + .12, "red_disbelief")
    for t, u in ((0, 0), (.45, 0), (1.0, 1), (1.6, 1.15), (3, 1.2)) if two else ((0, 0), (3, 0)): A.zero(f); f.torso.rotation_euler = RD(6 + 26 * u, -16 * u, 0); f.head.rotation_euler = RD(-18 * u, 0, -30); A.upd(); hand(f, "R", V(.75, 1.0, 2.6).lerp(V(-.35, .55, 2.45), u), (-.7, -.7, .1), (0, 0, 1), "flat"); hand(f, "L", V(-.7, 1.1, 2.6).lerp(V(-.95, .95, 2.45), u), (-.7, -.7, .1), (0, 0, 1), "flat"); s.pose(f, t)
    talk(s, f, "terrified_shout", "1409")
    if two: eye = (1.1, -6.4, 4.1); s.light(eye, (-1.0, .6, 3.4), [(-2.0, .1, 3.8), (.15, 1.6, 3.8)]); s.camk(0, (2.2, -4.4, 4.0), (-1.55, .15, 3.30), 36); s.camk(W - .1, (2.2, -4.4, 4.0), (-1.45, .2, 3.30), 36); s.camk(W + .15, (2.3, -5.0, 4.0), (-1.05, .5, 3.25), 34); s.camk(3, (2.2, -4.7, 4.0), (-1.05, .5, 3.25), 34)
    else: eye = (2.7, -4.6, 3.9); s.light(eye, (-1.9, -.2, 3.4), [(-2.0, .1, 3.8)]); s.camk(0, (2.4, -4.2, 3.9), (1.2, 2.2, 3.7), 38); s.camk(.18, (2.6, -2.7, 3.9), (-1.65, -.15, 3.2), 38); s.camk(2.4, (2.0, -2.4, 3.85), (-1.65, -.15, 3.25), 39)
def i2(s): last(s, 0)
def i3(s): last(s, 1)


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "room" for k in ALL}; KIND.update(e1=None, **{k: "day" for k in ("h1", "h2", "i1", "i2", "i3")})
SHOW = {"a1": ["foil_c", "foil_tl"], "a2": ["bite"], "f1": ["fc_b"], "f2": ["fc_b"], "i2": ["half"]}
if os.path.exists(HERE + "/words14.json"): W.update(json.load(open(HERE + "/words14.json", encoding="utf-8")))
