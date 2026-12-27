"""Episode 11 of the series, The Special Brownie, second script (the family dinner, approved December 27, 2026): every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../../studio/scenes/library"))
from moves import *
from gestures import play, strike
import base, cast_new, places_school as PS
class Shot(base.Shot):
    def light(s, eye, at, faces=(), keep=()):
        if s.kind == "kitchen": s.wake(); SK.light(dict(mood="day"), eye, at)
        else: super().light(eye, at, faces, keep)
def seat(s, dx=0.): f = red(CK.make("leo")); A.place(f, s.S["marks"]["booth4_leo"]); f.root.location.x += dx; return f


# ---------------------------------------------------------------- props
def foil(name="foil", size=1.0, open_=1., seed=4, half=0, brownie=True, tape=True):
    """crumpled foil sheet, its edges stand up; open_ 0 = closed parcel. A dark brownie lies in it; half = bitten in two"""
    g = SK.empty(name, (0, 0, 0)); r = random.Random(seed); n = 17; m = FS.pmat("s24_foil", "#C9CED6", .30, .5, metallic=.35); W_ = 1.05 * size; vs = []; Z = {}
    for j in range(n):
        for i in range(n):
            u, v = 2 * i / (n - 1) - 1, 2 * j / (n - 1) - 1; e = max(abs(u), abs(v)); k = max(0, e - .52) / .48; h = (.62 + .20 * r.random()) * k ** 1.2 * size; inw = 1 - .42 * k * (1.7 - open_)
            z = .015 + h * (1.25 - .85 * open_ * (1 if v < 0 else .55)) + r.uniform(-1, 1) * .045 * (1 if e > .5 else .3); vs.append((u * W_ * inw * (1 + .06 * r.uniform(-1, 1)), v * W_ * .85 * inw * (1 + .06 * r.uniform(-1, 1)), max(.005, z)))
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]; T = [t for a, b, c, d in F for t in ((a, b, c), (a, c, d))]
    T += [tuple(q + n * n for q in t[::-1]) for t in T]; SK._mesh(name + "_s", vs + [(x, y, z - .012) for x, y, z in vs], T, m, g)
    if brownie: b = cake(name + "_c", half); b.parent = g; b.location = (0, -.02, .04); b.scale = (size,) * 3
    if tape: q = SK.empty(name + "_tp", (.02, -.86 * size, .13 * size), g); q.rotation_euler = RD(-52, 0, -5); SK.block(name + "_tb", (.98 * size, .012, .40 * size), (0, .008, .20 * size), FS.pmat("s24_tape", "#EADFB8", .7, .05), q, .004); card(name + "_tl", .96 * size, .39 * size, "tape", q, .35)
    return g
def cake(name="cake", half=0):
    """brownie: a thick crumbly square, paler cracked crust that hangs over a little, chocolate chips and two walnuts; half 1 = left piece, 2 = right piece with bite marks (the flat slab with squares on top read as a chocolate bar)"""
    g = SK.empty(name, (0, 0, 0)); d = FS.pmat("s24_choc", "#3E1C0C", .85, .05, bump=.5, bscale=14); t = FS.pmat("s24_top", "#74401F", .60, .15, bump=.45, bscale=9); dk = FS.pmat("s24_chip", "#1E0C05", .35, .4); nut = FS.pmat("s24_nut", "#D9A866", .6, .1); r = random.Random(7); w = .92 if not half else .50; H = .50
    SK.block(name + "_b", (w, .80, H), (0, 0, H / 2), d, g, .07); n = 4 if not half else 2
    SK.block(name + "_u", (w * 1.01, .815, .06), (0, 0, H + .01), d, g, .028); P = [(r.uniform(-.5, .5) * w, r.uniform(-.40, .40)) for _ in range(17 if not half else 9)]      # thin shiny crust that broke into uneven flakes while it baked
    for i, (px, py) in enumerate(P):
        c = [(-w * .515, -.415), (w * .515, -.415), (w * .515, .415), (-w * .515, .415)]
        for j, (qx, qy) in enumerate(P):
            if j == i: continue
            nx, ny = qx - px, qy - py; m_ = (nx * (px + qx) + ny * (py + qy)) / 2; o_ = []
            for k in range(len(c)):
                (x0, y0), (x1, y1) = c[k], c[(k + 1) % len(c)]; e0, e1_ = nx * x0 + ny * y0 - m_, nx * x1 + ny * y1 - m_
                if e0 <= 0: o_.append((x0, y0))
                if e0 * e1_ < 0: u = e0 / (e0 - e1_); o_.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))
            c = o_
            if len(c) < 3: break
        if len(c) < 3: continue
        cx, cy = sum(q[0] for q in c) / len(c), sum(q[1] for q in c) / len(c); n_ = len(c); z0 = H + .03 + r.uniform(0, .014); L_ = lambda k, z, dx=r.uniform(-.05, .05), dy=r.uniform(-.05, .05): [(cx + (x - cx) * k, cy + (y - cy) * k, z + dx * (x - cx) + dy * (y - cy)) for x, y in c]
        SK._mesh(f"{name}_t{i}", L_(.94, z0 - .03) + L_(.94, z0 + .016) + L_(.86, z0 + .030), [tuple(range(2 * n_, 3 * n_))] + [(b_ * n_ + k, b_ * n_ + (k + 1) % n_, (b_ + 1) * n_ + (k + 1) % n_, (b_ + 1) * n_ + k) for b_ in (0, 1) for k in range(n_)], t, g)
    for i in range(8 if not half else 4): E.sphere(name + "_f", .050, (r.uniform(-.42, .42) * w, r.uniform(-.32, .32), H + .055), dk, g, seg=14).scale = (1, 1, .75)
    for i in range(7 if not half else 4): E.sphere(name + "_g", .045, (r.uniform(-.44, .44) * w, -.395, r.uniform(.08, H - .06)), dk if i % 3 else nut, g, seg=12).scale = (1, .5, .8)
    for i in range(4 if not half else 2): E.sphere(name + "_n", .080, (r.uniform(-.36, .36) * w, r.uniform(-.26, .26), H + .06), nut, g, seg=14).scale = (1.35, .9, .7)
    if half:
        for i, (y, z) in enumerate(((-.27, .36), (0, .43), (.27, .34), (-.14, .16), (.15, .14))): E.sphere(name + "_x", .15, ((.25 if half == 1 else -.25), y, z), d, g, seg=14).scale = (.55, 1, .85)
    return g
def handp(f, q, p, fwd, up, pole, kind="mitt"): f.set_hand(q, kind); f.reach(q, p, pole); f.orient_hand(q, fwd, up)      # like hand(), and the elbow leans to pole
def rest(f, q, x=None):      # a hand flat on the table edge in front of its owner
    k = 1 if q == "R" else -1; p = f.root.matrix_world @ V(k * .95, -.75, 0); hand(f, q, V(p.x, p.y, TZ + .20), tuple(f.root.matrix_world.to_3x3() @ V(-k * .2, -1, 0)), (0, 0, 1), "flat")
def fruit(name="fruit", s_=1.):
    """a plate of cut fruit: orange wedges, apple slices, melon cubes, two little forks of love"""
    g = SK.empty(name, (0, 0, 0)); PA.lathe(name + "_p", [(0, 0), (.55, 0), (.86, .10), (.90, .13), (.86, .13), (.55, .035), (0, .035)], FS.pmat("s24_plate", "#F4F1EA", .25, .4), g); r = random.Random(5)
    def wedge(n, x, y, z, a, col, rind, t=0):
        q = SK.empty(n, (x, y, z), g); q.rotation_euler = RD(t, 0, a); m = 12; R_ = .27; P = [(0, 0)] + [(R_ * math.cos(math.pi * i / m), R_ * math.sin(math.pi * i / m)) for i in range(m + 1)]
        P7.slab(n + "_i", [(R_ * .9 * math.cos(math.pi * i / m), R_ * .9 * math.sin(math.pi * i / m)) for i in range(m + 1)], -.07, .07, col, q, .01, 2); P7.slab(n + "_r", [(R_ * math.cos(math.pi * i / m), R_ * math.sin(math.pi * i / m)) for i in range(m + 1)] + [(R_ * .88 * math.cos(math.pi * i / m), R_ * .88 * math.sin(math.pi * i / m)) for i in range(m, -1, -1)], -.075, .075, rind, q, .008, 2)
    o1, o2 = FS.pmat("s24_or", "#FF9A1F", .35, .3), FS.pmat("s24_or2", "#F07A10", .5, .2); a1_, a2_ = FS.pmat("s24_ap", "#F7EFC8", .4, .2), FS.pmat("s24_ap2", "#C8202A", .35, .4); w1 = FS.pmat("s24_wm", "#EE3A48", .35, .3); w2 = FS.pmat("s24_wm2", "#2E8B3D", .5, .2)
    for i in range(4): wedge(f"{name}_o{i}", -.42 + .10 * i, -.26 + .06 * (i % 2), .05, 12 * i - 20, o1, o2)
    for i in range(4): wedge(f"{name}_a{i}", .22 + .12 * i, -.18 + .05 * i, .05, -14 * i + 20, a1_, a2_)
    for i in range(3): wedge(f"{name}_w{i}", -.24 + .26 * i, .26, .05, 4 * i - 6, w1, w2, -8)
    g.scale = (s_,) * 3; return g
def dinner(s, full=True):
    """the family table: three rice bowls, a plate of dumplings, chopsticks"""
    O = [K.get("bowl", id=f"rb{i}", food="rice", loc=(x, y, TZ), r=.40) for i, (x, y) in enumerate(((-.62, .28), (.95, .28), (-1.25, -.62)))]; O.append(K.get("plate", id="dish", food="bao", count=3, loc=(.25, -.45, TZ))); return O
def family(s, lx=1.0, mx=-.72, gpa=True):
    """Booth Four at dinner: Mom beside Leo on the back bench, Grandpa on the left bench"""
    f = seat(s, lx - .15); m = CK.make("mom"); A.place(m, s.S["marks"]["booth4_leo"]); m.root.location.x += mx - .15; g = None
    if gpa: g = red(CK.make("grandpa")); A.place(g, s.S["marks"]["booth4_left"]); A.zero(g); g.head.rotation_euler = RD(0, 0, -14); A.upd(); hand(g, "L", loc(g, -.8, -.95, 2.1), (.3, -.8, 0)); hand(g, "R", loc(g, .8, -.95, 2.1), (-.3, -.8, 0)); s.pose(g, 0); s.face(g, -9, "serene")
    return f, m, g
def rice(s, src, t0, n, seed, floor):
    r = random.Random(seed); m = FS.pmat("s24_rice", "#FFFDF4", .45, .2); O = [(SK.block("rg", (.05, .05, .11), (0, 0, -60), m, None, .018), V(r.uniform(-1, 1), r.uniform(-1, .1), r.uniform(.1, .8)), r.uniform(0, 6)) for _ in range(n)]
    def go(t):
        for i, (o, v, a) in enumerate(O): u = t - t0 - i * .03; p = src(t); o.location = p + v * .5 * u - V(0, 0, 5 * u * u) if 0 < u < .6 else V(0, 0, -60); o.rotation_euler = (a + 7 * u, a, 0)
    s.hooks.append(go)


# ---------------------------------------------------------------- hook
def bitten(s, f, still=99):      # the bitten brownie stays in his right hand
    c = cake("bite", 1); c.scale = (1.15,) * 3; s.hooks.append(lambda t: (A.upd(), setattr(c, "location", f.props["handR"].matrix_world.translation + V(-.60, -.06, -.12)), setattr(c, "rotation_euler", RD(-18, 0, 6))))
def a1(s):      # first picture: the brownie at his mouth, the eyes already red, the parcel with ??? in front of him
    f = seat(s); fo = foil("foil", .95, 1., half=2, tape=True); fo.location = (-.25, -.55, TZ); bitten(s, f)
    for t, l in ((0, 9), (.20, 13), (.45, 10)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(-4, 0, 4); A.upd(); hand(f, "R", f.head.matrix_world @ V(-.10, -.95, -.02) + V(.80, .02, -.20), (-1, -.1, .25), (0, -.5, .8)); hand(f, "L", loc(f, -.95, -.80, 2.45), (.2, -.8, .3)); s.pose(f, t)
    s.face(f, -9, "red_terrified"); shake(f, s, 0, 9, .02); eye = (.2, -6, 4.2); s.light(eye, (.1, 1, 3.3), [(.15, 1.7, 3.9)]); s.camk(0, (.35, -5.2, 4.0), (.10, .8, 3.35), 42); s.camk(.6, (.32, -4.8, 4.0), (.10, .8, 3.38), 42)
def a2(s):      # it sinks in: he looks at the brownie in his hand and flinches back
    f = seat(s); T = s.b.get("red", .42); fo = foil("foil", .78, 1., half=2, tape=True); fo.location = (.55, -.25, TZ); bitten(s, f)
    for t, l, h, z, u in ((0, 8, 0, 4, 0), (.16, 5, 6, 26, 1), (T - .05, 5, 6, 26, 1), (T + .10, -12, -4, 2, 1.1), (T + .45, -5, 2, 0, 1), (2.2, -4, 2, 0, 1)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(h, 0, z); A.upd(); hand(f, "R", (f.head.matrix_world @ V(-.10, -.95, -.02) + V(.80, .02, -.20)).lerp(V(1.32, .45, 2.80), u), (-1, -.1, .25), (0, -.5, .8)); hand(f, "L", loc(f, -.95, -.80, 2.45).lerp(loc(f, -1.0, -.85, 3.35), 1 if t > T else 0), (.15, -.25, 1) if t > T else (.2, -.8, .3), (0, 1, .2) if t > T else (0, 0, 1), "slab" if t > T else "mitt"); s.pose(f, t)
    s.face(f, -9, "red_uhoh", None, (5, -2)); s.face(f, T, "red_terrified_shout"); shake(f, s, T + .05, 9, .02); eye = (.2, -6, 4.2); s.light(eye, (.1, 1, 3.3), [(.15, 1.7, 3.9)]); s.camk(0, (.35, -4.9, 4.15), (.12, .9, 3.70), 42); s.camk(T, (.30, -4.7, 4.1), (.12, .9, 3.72), 42); s.camk(T + .12, (.22, -4.3, 4.1), (.10, 1.0, 3.80), 44); s.camk(2.2, (.2, -3.9, 4.05), (.10, 1.0, 3.82), 44)
def a3(s):      # the whole family is already at the table and looks at him
    f, m, g = family(s, 1.12, -.86); dinner(s)
    for t, z, y in ((0, 0, 0), (.25, 0, 0), (.45, -30, 0), (3, -28, 0)): A.zero(m); m.torso.rotation_euler.x = rad(3); m.head.rotation_euler = RD(0, 0, -z); A.upd(); rest(m, "L"); hand(m, "R", loc(m, .22, -1.22, 2.12), (-.6, -.7, 0)); s.pose(m, t)
    for t, l in ((0, 8), (.45, 8), (.62, -8), (.9, -4), (3, -4)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(-l * .4, 0, -4); A.upd(); hand(f, "L", loc(f, -.52, -1.05, 2.25), (.4, -.8, 0)); rest(f, "R"); s.pose(f, t)      # arms in front of him: beside him they went through Mom's sleeve
    s.face(m, -9, "smile"); s.face(f, -9, "red_uhoh"); s.face(f, .5, "red_terrified"); eye = (.1, -8, 4.2); s.light(eye, (0, 1.2, 3.4), [(1.0, 1.8, 3.9), (-.7, 1.8, 3.9), (-2.0, .1, 3.8)]); s.camk(0, (2.6, -7.4, 4.7), (-.50, 1.1, 3.55), 38); s.camk(1.6, (2.1, -6.8, 4.5), (-.46, 1.1, 3.62), 38)
# ---------------------------------------------------------------- stakes
def b1(s):      # other kids: in bed, door locked
    f = seat(s); p = K.get("phone", id="ph", picture=SCR % "room"); p.scale = (1.75,) * 3
    for t, z in ((0, .0), (1.8, .05), (3, .06)): A.zero(f); f.torso.rotation_euler.x = rad(4); f.head.rotation_euler = RD(12, 0, -4); A.upd(); hand(f, "R", V(.80, .50, 2.20 + z), (-.5, -.2, .8), (.8, -.2, .2)); hand(f, "L", loc(f, -.95, -1.05, 2.0), (0, -1, 0)); s.pose(f, t)
    s.hooks.append(lambda t: (setattr(p, "location", V(.16, .20, 1.74 + .05 * sm(t / 1.8))), setattr(p, "rotation_euler", RD(-6, 0, -3)))); s.face(f, -9, "red_sad", None, (0, -2)); eye = (.2, -5, 4); s.light(eye, (.15, 1.2, 3.4), [(.15, 1.9, 3.9)]); s.camk(0, (-2.5, -3.6, 4.7), (.15, .9, 3.10), 42); s.camk(2.2, (-2.0, -3.1, 4.5), (.15, .9, 3.12), 42)
def b4(s): b1(s); s.C = []; s.camk(0, (.24, -1.85, 2.56), (.16, .20, 2.40), 40); s.camk(.42, (.23, -1.78, 2.58), (.16, .20, 2.43), 40); s.camk(.60, (.20, -2.8, 4.45), (.15, .9, 3.06), 42); s.camk(2, (.18, -2.6, 4.50), (.15, .9, 3.09), 42)      # the phone, very close: in bed, door locked
def b2(s):      # Mom pats the free place beside her, smiling
    m = CK.make("mom"); A.place(m, s.S["marks"]["booth4_leo"]); m.root.location.x -= .85; T = s.b.get("pat", .3); dinner(s)
    for i in range(24): t = i * .12; k = 1 if t >= T and i % 2 == 0 else 0; A.zero(m); m.torso.rotation_euler = RD(4, 4, 0); m.head.rotation_euler = RD(0, 5, 12); A.upd(); hand(m, "R", V(.92, .95, 2.25 + .32 * k), (.75, -.6, -.1), (0, 0, 1), "flat"); rest(m, "L"); s.pose(m, t)
    s.face(m, -9, "smile"); s.face(m, .5, "grin"); eye = (.3, -6, 4.1); s.light(eye, (0, 1.2, 3.4), [(-.7, 1.8, 3.9)]); s.camk(0, (.5, -5.4, 4.1), (.05, 1.2, 3.45), 38); s.camk(2, (.4, -4.6, 4.0), (-.05, 1.2, 3.5), 38)
def b3(s):      # squeezed right next to her
    f, m, g = family(s, .82, -.72, False); dinner(s)
    for t, d in ((0, .5), (.16, -.06), (.3, .04), (3, 0)): A.zero(f); f.root.location.x = .82 + d; f.torso.rotation_euler = RD(2, -8 * d, 0); f.head.rotation_euler = RD(0, 0, 4); A.upd(); rest(f, "R"); hand(f, "L", loc(f, -.55, -.95, 2.35), (.4, -.8, 0)); s.pose(f, t)
    for t, z in ((0, 0), (.2, 24), (3, 26)): A.zero(m); m.torso.rotation_euler = RD(3, 4, 0); m.head.rotation_euler = RD(0, 0, z); A.upd(); rest(m, "L"); hand(m, "R", loc(m, .55, -.95, 2.3), (-.4, -.8, 0)); s.pose(m, t)
    s.face(f, -9, "red_terrified"); s.face(f, .6, "red_uhoh", None, (-5, 0)); s.face(m, -9, "smile"); eye = (.1, -6, 4.1); s.light(eye, (0, 1.2, 3.5), [(.9, 1.8, 3.9), (-.7, 1.8, 3.9)]); s.camk(0, (.15, -4.9, 4.1), (.05, 1.3, 3.72), 40); s.camk(1.6, (.1, -4.2, 4.1), (.05, 1.3, 3.76), 40)
# ---------------------------------------------------------------- act normal
def c1(s):      # upright like a robot
    f = seat(s); T = .25; dinner(s)
    play(s, f, [(0, "slump", dict(tilt=-5, nod=-16)), (T, "slump", dict(tilt=-5, nod=-16)), (T + .13, "attention", dict(R="table", L="table", nod=-4)), (T + .55, "attention", dict(R="table", L="table", look=-14)), (T + .95, "attention", dict(R="table", L="table", look=12))])
    s.face(f, -9, "red_dazed"); s.face(f, T, "red_terrified"); s.face(f, T + .5, "red_smile"); eye = (.2, -5, 4.1); s.light(eye, (.15, 1.3, 3.7), [(.15, 1.7, 3.9)]); s.camk(0, (-1.7, -3.8, 2.7), (.15, 1.4, 3.50), 42); s.camk(1.8, (-1.1, -3.0, 2.8), (.15, 1.4, 3.65), 42)
def wave_(f, s, t, k, b, l=0, near=False): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(0, 3 * b * k, 0); A.upd(); hand(f, "L", loc(f, -.52, -1.05, 2.25), (.4, -.8, 0)) if near else rest(f, "L"); p0 = loc(f, .95, -.75, TZ + .2); hand(f, "R", p0.lerp(loc(f, 1.28 + .16 * b, -.75, 3.55), k), (.30 * b, -.05, 1) if k > .5 else (0, -1, .2), (0, 1, 0) if k > .5 else (0, 0, 1), "slab"); s.pose(f, t)
def c2(s):      # the hand goes up in jerks, then waves like a machine
    f = seat(s); T = s.b.get("up", .15); dinner(s); wave_(f, s, 0, 0, 0); wave_(f, s, T, 0, 0); wave_(f, s, T + .12, .55, 0); wave_(f, s, T + .30, .55, 0); wave_(f, s, T + .42, 1, 0)
    for i in range(12): wave_(f, s, T + .60 + i * .18, 1, (-1) ** i)
    s.face(f, -9, "red_smile"); s.face(f, T + .42, "red_grin"); s.face(f, 1.3, "red_uhoh"); s.face(f, 1.7, "red_grin"); eye = (.2, -6, 4.1); s.light(eye, (.4, 1.3, 3.7), [(.15, 1.7, 3.9)]); s.camk(0, (3.1, -4.4, 3.9), (.62, 1.1, 3.62), 39); s.camk(2.4, (2.7, -4.0, 3.9), (.64, 1.1, 3.68), 39)
def c4(s):      # close: the hand beside his face will not stop, his eyes follow it
    f = seat(s); [wave_(f, s, i * .18, 1, (-1) ** i) for i in range(16)]; s.face(f, -9, "red_grin")
    for i in range(6): s.face(f, .25 + i * .36, "red_uhoh" if i % 3 == 1 else "red_grin", None, (4 if i % 2 else 7, 2))
    eye = (.3, -5, 4.1); s.light(eye, (.4, 1.4, 3.8), [(.15, 1.7, 3.9)]); s.camk(0, (.80, -3.5, 4.0), (.72, 1.3, 3.70), 42); s.camk(2.4, (.76, -2.9, 4.0), (.70, 1.3, 3.72), 42)
def c3(s):      # still waving; Mom and Grandpa have stopped eating
    f, m, g = family(s, 1.14, -.92); T = s.b.get("look", .35); dinner(s)
    for i in range(16): wave_(f, s, i * .18, 1, (-1) ** i, near=True)
    for t, z in ((0, 26), (T, 26), (T + .2, 34), (3, 34)): A.zero(m); m.torso.rotation_euler = RD(3 + (3 if t > T else 0), -3, 0); m.head.rotation_euler = RD(-2, 6 if t > T else 0, z); A.upd(); rest(m, "L"); hand(m, "R", loc(m, .22, -1.22, 2.12), (-.6, -.7, 0)); s.pose(m, t)
    s.face(f, -9, "red_grin"); s.face(f, 1.2, "red_uhoh"); s.face(m, -9, "flat"); s.face(m, T + .2, "deadpan"); s.face(g, -9, "satisfied"); s.face(g, T, "flat"); eye = (.1, -8, 4.2); s.light(eye, (0, 1.2, 3.4), [(1.0, 1.8, 3.9), (-.7, 1.8, 3.9), (-2.0, .1, 3.8)]); s.camk(0, (2.4, -9.9, 5.5), (.18, 1.0, 3.35), 38); s.camk(2.6, (2.0, -9.3, 5.3), (.20, 1.0, 3.42), 38)
# ---------------------------------------------------------------- questions: closer every time
def momface(s, line, d0, d1, beats, mood="deadpan"):
    m = CK.make("mom"); A.place(m, s.S["marks"]["booth4_leo"]); m.root.location.x -= .5
    play(s, m, beats)
    talk(s, m, mood, line); eye = (.2, -5, 4.1); s.light(eye, (-.4, 1.2, 3.7), [(-.4, 1.5, 3.9)]); s.camk(0, (-.36, d0, 4.0), (-.42, 1.2, 3.86), 44); s.camk(1.5, (-.40, d1, 4.0), (-.34, 1.1, 3.88), 44)
def leoface(s, line, d0, d1, mood, beats):
    f = seat(s, .1); shake(f, s, 0, 9, .012)
    play(s, f, beats)
    talk(s, f, mood, line, (-3, 0)); eye = (.1, -5, 4.1); s.light(eye, (.25, 1.4, 3.8), [(.25, 1.7, 3.9)]); s.camk(0, (.2, d0, 4.0), (.25, 1.6, 3.90), 44); s.camk(1.5, (.2, d1, 4.0), (.25, 1.6, 3.92), 44); return f
def d1(s): momface(s, "2404", -4.0, -3.3, [(0, "table", dict(look=8)), (.32, "lean", dict(tilt=5, look=8)), (.85, "lean", dict(tilt=-3, look=4)), (1.3, "point", dict(L="table", look=6))])
def d2(s): leoface(s, "2405", -5.0, -4.4, "red_uhoh", [(0, "recoil", dict(look=-6)), (.35, "shrug", dict(tilt=5, look=-6)), (.80, "shrug", dict(tilt=-5, look=8)), (1.2, "chest", dict(look=-6))])
def d3(s): momface(s, "2406", -2.4, -2.0, [(0, "lean", dict(look=6)), (.28, "slam", dict(tilt=6, look=2)), (.75, "slam", dict(tilt=-4, look=8))]); s.C = []; s.camk(0, (.9, -2.5, 2.7), (-.36, 1.1, 3.72), 46); s.camk(1.5, (.7, -2.0, 2.7), (-.34, 1.1, 3.80), 46)
def d4(s):      # a gulp, then the worst answer
    f = leoface(s, "2407", -1.7, -1.1, "red_terrified", [(0, "table", dict(look=-8)), (.35, "recoil", dict(look=-8)), (.8, "table", dict(look=-4))]); s.face(f, -9, "red_uhoh"); m = own("s24_sweat", "#7CC8F2", .25, "#9ED8F8"); D = [E.sphere("sweat", .06, (x, -.63, .7), m, f.head, seg=12) for x in (-.46, .48, -.38)]; [setattr(o, "scale", (.8, .5, 1.3)) for o in D]
    s.hooks.append(lambda t: [setattr(o, "location", V(o.location.x, -.63, .82 - .60 * ((t * .9 + i * .37) % 1))) for i, o in enumerate(D)])
# ---------------------------------------------------------------- one bite
def spoonful(s, f, t, k, h=0): A.zero(f); f.torso.rotation_euler.x = rad(8 - 4 * k); f.head.rotation_euler = RD(6 - 6 * k + h, 0, 0); A.upd(); hand(f, "R", V(.95, .15, 2.75).lerp(f.head.matrix_world @ V(.84, -.70, .19), k), (-1, -.1, .25), (0, -.5, .8)); hand(f, "L", V(-.62, .35, TZ + .34), (.7, -.5, 0), (0, 0, 1)); s.pose(f, t)
def spoon():
    g = SK.empty("spoon", (0, 0, 0)); st = FS.pmat("s24_spoon", "#F6F2EA", .25, .5); b = E.sphere("sp_b", .17, (-.42, 0, 0), st, g, seg=24); b.scale = (1.35, 1.05, .35); SK.block("sp_h", (.55, .07, .035), (-.02, 0, .03), st, g, .015); r = random.Random(3); m = FS.pmat("s24_rice", "#FFFDF4", .45, .2); q = SK.empty("sp_r", (-.42, 0, .04), g)
    for i in range(46): o = SK.block("sp_g", (.06, .06, .12), (max(-.17, min(.17, r.gauss(0, .08))), max(-.11, min(.11, r.gauss(0, .055))), min(.15, abs(r.gauss(0, .06))) + .02), m, q, .018); o.rotation_euler = (r.uniform(0, 3), r.uniform(0, 3), 0)
    return g, q
def e1(s):      # one spoon of rice, very careful
    f = seat(s); T = s.b.get("bite", .7); b = K.get("bowl", id="rb", food="rice", loc=(.10, .02, TZ), r=.62); g, q = spoon(); spoonful(s, f, 0, 0); spoonful(s, f, .15, 0); spoonful(s, f, T, 1); spoonful(s, f, T + .22, 1); spoonful(s, f, T + .45, .1); spoonful(s, f, 3, 0)
    s.hooks.append(lambda t: (A.upd(), setattr(g, "location", f.props["handR"].matrix_world.translation + V(-.52, -.12, .08)), [setattr(o, "hide_render", t > T + .12) for o in q.children])); s.face(f, -9, "red_uhoh"); s.face(f, T - .22, "red_dazed", "AH"); s.face(f, T + .15, "red_dazed"); [s.face(f, T + .35 + .16 * i, "red_dazed", ("EE", None)[i % 2]) for i in range(8)]
    eye = (.3, -5.5, 4.1); s.light(eye, (.1, 1.2, 3.4), [(.15, 1.7, 3.9)]); s.camk(0, (.40, -4.4, 4.2), (.14, 1.1, 3.55), 42); s.camk(T - .1, (.32, -3.7, 4.1), (.14, 1.1, 3.62), 42); s.camk(T + .1, (.30, -3.1, 4.05), (.14, 1.1, 3.74), 42); s.camk(3, (.26, -2.8, 4.0), (.14, 1.1, 3.76), 42)
def cheeks(s, f):      # a mouth full of rice: one cheek bulges, then the other
    m = next(o for o in f.head.children_recursive if o.type == "MESH" and "head" in o.name.lower()).data.materials[0]; C = [(E.sphere("chk", .27, (0, 0, 0), m, None, seg=28), a) for a in (-1, 1)]
    s.hooks.append(lambda t: (A.upd(), [(setattr(o, "location", f.head.matrix_world @ V(a * (.34 + .07 * u), -.33, .34)), setattr(o, "scale", (.92 + .24 * u, .78 + .24 * u, .82 + .2 * u))) for o, a in C for u in [.5 + .5 * a * math.sin(2 * math.pi * t / .64)]]))
def e2(s):      # he chews; the others are long gone, the cobweb has moved in
    f = seat(s); cheeks(s, f); b = K.get("bowl", id="rb", food="rice", loc=(.10, .02, TZ), r=.62); w = FS.pmat("s24_web", "#E8ECF0", .8, 0); A0 = V(-1.62, 1.35, 4.95)
    for i in range(8):
        t = i * .32; k = (-1) ** i; A.zero(f); f.torso.rotation_euler.x = rad(4); f.head.rotation_euler = RD(3 + 1.5 * k, 4 * k, 0); A.upd(); rest(f, "L"); rest(f, "R"); s.pose(f, t)
    [s.face(f, .16 * i, "red_dazed", ("EE", None)[i % 2]) for i in range(18)]; s.face(f, -9, "red_dazed"); L_ = [K.get("bowl", id=f"eb{i}", food=None, loc=(x, y, TZ), r=.36) for i, (x, y) in enumerate(((-1.05, .10), (-1.02, .12), (1.30, .12), (1.28, .15), (1.32, .13)))]; [setattr(o.location, "z", TZ + z) for o, z in zip(L_, (0, .16, 0, .16, .32))]
    eye = (.2, -4.5, 4.1); s.light(eye, (.15, 1.4, 3.7), [(.15, 1.7, 3.9)]); s.camk(0, (.25, -3.4, 4.0), (.15, 1.4, 3.68), 40); s.camk(.9, (.2, -2.9, 4.0), (.15, 1.4, 3.74), 41); s.camk(1.06, (.18, -1.7, 3.9), (.15, 1.4, 3.74), 42); s.camk(2.6, (.16, -1.45, 3.9), (.15, 1.4, 3.74), 42)
# ---------------------------------------------------------------- the dishes
def sink(s):
    """a steel basin full of foam on the prep table"""
    z = P8.P6.TABLE["z"]; st = FS.pmat("s24_steel", "#C8CCD2", .2, .5, metallic=.7); SK.block("snk", (2.3, .95, .46), (0, -.15, z + .23), st, None, .06); m = FS.pmat("s24_foam", "#FBFDFF", .35, .3); r = random.Random(8)
    for i in range(70): x, y = r.uniform(-1.05, 1.05), r.uniform(-.40, .40); E.sphere("foam", r.uniform(.09, .21), (x, -.15 + y, z + .46 + r.uniform(0, .10) * (1 - abs(x) / 1.4)), m, None, seg=14)
    return z
def stack(name, x, y, z, n, r_=.52, jit=.04, seed=1):
    r = random.Random(seed); G = SK.empty(name, (x, y, z)); p = FS.pmat("s24_plate", "#F4F1EA", .25, .4); b = FS.pmat("s24_band", "#A8302A", .4, .2)
    for i in range(n): q = SK.empty(f"{name}{i}", (r.uniform(-jit, jit), r.uniform(-jit, jit), i * .105), G); PA.lathe(name + "_p", [(0, 0), (r_ * .6, 0), (r_ * .97, .085), (r_, .11), (r_ * .96, .11), (r_ * .6, .035), (0, .035)], p, q); PA.lathe(name + "_b", [(r_ * .90, .083), (r_ * .97, .102), (r_ * .97, .112), (r_ * .90, .093)], b, q)
    return G
def leok(s, x=0., y=1.30): f = red(CK.make("leo")); A.place(f, dict(pos=(x, y, 0), rot=0, seated=False)); return f
def plate1(name="pl"): g = SK.empty(name, (0, 0, 0)); g.scale = (1.12,) * 3; PA.lathe(name + "_p", [(0, 0), (.34, 0), (.55, .085), (.57, .11), (.54, .11), (.34, .035), (0, .035)], FS.pmat("s24_plate", "#F4F1EA", .25, .4), g); PA.lathe(name + "_b", [(.50, .078), (.545, .10), (.545, .114), (.50, .092)], FS.pmat("s24_band", "#A8302A", .4, .2), g); return g
def f1(s):      # scrubbing like a machine
    z = sink(s); f = leok(s); p = plate1(); sp_ = SK.block("spg", (.40, .22, .28), (0, 0, -9), FS.pmat("s24_sponge", "#F2C531", .9, 0, bump=.3, bscale=12), None, .06); stack("sa", -1.95, -.10, z, 7, seed=2); stack("sb", 1.95, -.10, z, 4, seed=3)
    for i in range(40): t = i * .07; a = 2 * math.pi * i / 4; A.zero(f); f.torso.rotation_euler = RD(14, 0, 3 * math.sin(a)); f.head.rotation_euler = RD(-6, 3 * math.cos(a), 0); A.upd(); hand(f, "L", V(-.68, .16, z + .60), (.6, -.4, .5), (0, -.5, .8)); hand(f, "R", V(.60 + .16 * math.cos(a), .02, z + .62 + .12 * math.sin(a)), (-.7, -.4, .3), (0, -.5, .8)); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(p, "location", V(-.05, .04, z + .66)), setattr(p, "rotation_euler", RD(68, 0, 0)), setattr(sp_, "location", f.props["handR"].matrix_world.translation + V(-.34, -.22, .02)))); s.face(f, -9, "red_frantic"); r = random.Random(4); B = [(E.sphere("bub", r.uniform(.05, .11), (0, 0, -60), FS.pmat("s24_foam", "#FBFDFF", .35, .3), None, seg=12), r.uniform(-1, 1), r.uniform(0, 1), r.uniform(.8, 1.6)) for _ in range(16)]
    s.hooks.append(lambda t: [setattr(o, "location", V((.72 if x > 0 else -.72) + x * .5 + .1 * math.sin(5 * t + p_ * 9), -.45, z + .6 + ((t * v + p_ * 2) % 2.0))) for o, x, p_, v in B]); eye = (.2, -6, 4.4); s.light(eye, (0, .8, 3.4)); s.camk(0, (.3, -5.3, 5.1), (0, .8, 3.45), 42); s.camk(1.6, (.2, -4.6, 5.0), (0, .8, 3.5), 42)
def f2(s):      # every single plate, sparkling; he puts the last one on top
    z = P8.P6.TABLE["z"]; f = leok(s, .10, 1.45); T = s.b.get("top", .55); [stack(f"st{i}", x, y, z, n, .50, .05, i) for i, (x, y, n) in enumerate(((-2.0, -.05, 21), (-1.02, -.45, 13), (1.12, -.45, 11), (1.95, -.05, 20)))]; p = plate1(); top = z + 11 * .105
    for t, k in ((0, 0), (T - .25, 0), (T, 1), (T + .2, 1), (T + .4, .6), (3, .6)): A.zero(f); f.torso.rotation_euler = RD(6, 4 * k, 0); f.head.rotation_euler = RD(-3, 0, 8 * k); A.upd(); hand(f, "R", V(.95, .62, 4.35).lerp(V(1.25, .35, top + .38), k) if t <= T + .2 else V(1.35, .75, 3.7), (-.2, -.9, .1), (0, 0, 1), "flat"); hand(f, "L", loc(f, -.85, -.95, 2.85), (.4, -.7, .3)); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(p, "location", f.props["handR"].matrix_world.translation + V(-.08, -.42, .02) if t < T else V(1.12, -.45, top)))); m = own("s24_star", "#FFFFFF", 2.2, "#FFFFFF"); Sx = [(SK.empty(f"tw{i}", P_), i) for i, P_ in enumerate(((-2.25, -.62, z + 1.9), (-1.3, -1.0, z + 1.0), (1.35, -1.0, z + 1.3), (2.2, -.62, z + 2.0)))]
    for g, i in Sx: [SK.block("twb", (w, .012, h), (0, 0, 0), m, g, .004) for w, h in ((.34, .035), (.035, .34))]
    s.hooks.append(lambda t: [setattr(g, "scale", (max(.01, math.sin(t * 5 + i * 1.7)),) * 3) for g, i in Sx]); s.face(f, -9, "red_frantic"); s.face(f, T + .1, "red_huge_joy"); eye = (.2, -6, 4.4); s.light(eye, (0, .8, 3.6)); s.camk(0, (.3, -5.9, 4.7), (0, .6, 3.75), 47); s.camk(1.8, (.2, -5.3, 4.6), (0, .6, 3.8), 47)
def f3(s):      # she is standing right behind him
    z = P8.P6.TABLE["z"]; f = leok(s, -.62, 1.15); m = CK.make("mom"); A.place(m, dict(pos=(.98, 2.35, 0), rot=-12, seated=False)); T = s.b.get("turn", .45); stack("st0", -2.0, -.05, z, 16, .5, .05, 1); stack("st1", 1.35, -.35, z, 9, .5, .05, 2); p = plate1()
    for t, h in ((0, 6), (T, 6), (T + .12, -4), (3, -4)): A.zero(f); f.torso.rotation_euler.x = rad(h); f.head.rotation_euler = RD(-h * .3, 0, 0 if t <= T else 26); A.upd(); hand(f, "L", loc(f, -.86, -.98, 2.42), (.45, -.8, .2)); hand(f, "R", loc(f, .86, -.98, 2.42), (-.45, -.8, .2)); s.pose(f, t)
    A.zero(m); m.torso.rotation_euler.x = rad(-3); m.head.rotation_euler = RD(4, 0, -8); A.upd(); hand(m, "L", loc(m, .28, -.92, 2.62), (1, -.15, .1), (0, -1, .1)); hand(m, "R", loc(m, -.28, -1.04, 2.88), (-1, -.15, .1), (0, -1, .1)); s.pose(m, 0)
    s.hooks.append(lambda t: (A.upd(), setattr(p, "location", loc(f, 0, -1.42, 2.46)), setattr(p, "rotation_euler", RD(64, 0, 0)))); s.face(f, -9, "red_huge_joy"); s.face(f, T, "red_uhoh"); s.face(f, T + .2, "red_terrified", None, (5, 0)); s.face(m, -9, "deadpan"); eye = (.2, -6, 4.4); s.light(eye, (0, 1.5, 3.6)); s.camk(0, (-.1, -4.6, 4.3), (-.12, 1.4, 3.78), 41); s.camk(T, (.0, -4.6, 4.3), (-.08, 1.4, 3.78), 41); s.camk(1.6, (.1, -3.9, 4.3), (.0, 1.4, 3.84), 41)
# ---------------------------------------------------------------- caught
def g1(s):      # Mom, very close
    m = CK.make("mom"); A.place(m, dict(pos=(.2, 1.9, 0), rot=-4, seated=False))
    for t, l in ((0, 0), (.6, 6), (2, 9)): A.zero(m); m.torso.rotation_euler.x = rad(l); m.head.rotation_euler = RD(-l * .5, 4, -4); A.upd(); hand(m, "L", loc(m, .28, -.92, 2.62), (1, -.15, .1), (0, -1, .1)); hand(m, "R", loc(m, -.28, -1.04, 2.88), (-1, -.15, .1), (0, -1, .1)); s.pose(m, t)
    talk(s, m, "deadpan", "2410"); eye = (.2, -5, 4.2); s.light(eye, (.2, 1.8, 3.8)); s.camk(0, (.35, -2.9, 4.1), (.2, 1.8, 3.86), 42); s.camk(1.6, (.25, -1.9, 4.1), (.2, 1.8, 4.02), 42)
def egg(s):      # the thing to find on a second look: Mom keeps score on the kitchen wall
    [gone(n) for n in ("p6_ticket.003", "p6_ticket.004", "p6_panb", "p6_panh")]; PS.sign("egg", "0", 1.25, 1.0, "#FFF6D8", "#C8202A", (-1.62, 4.22, 4.62), 0, None, .7, "DISHES BY LEO", "#C8202A")
def g2(s):      # frozen, the plate shakes in his hands
    egg(s)
    z = P8.P6.TABLE["z"]; f = leok(s, 0, 1.2); p = plate1(); shake(f, s, 0, 9, .02); stack("st0", -1.7, -.05, z, 14, .5, .05, 1); stack("st1", 1.75, -.15, z, 11, .5, .05, 2)
    for t in (0, 2): A.zero(f); f.torso.rotation_euler.x = rad(-4); f.head.rotation_euler = RD(2, 0, 6); A.upd(); hand(f, "L", loc(f, -.86, -.98, 2.46), (.45, -.8, .2)); hand(f, "R", loc(f, .86, -.98, 2.46), (-.45, -.8, .2)); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(p, "location", loc(f, 0, -1.42, 2.50)), setattr(p, "rotation_euler", RD(64, 0, 0)))); s.face(f, -9, "red_terrified", None, (4, 0)); s.face(f, .55, "red_uhoh", None, (-4, 0)); s.face(f, .85, "red_terrified"); eye = (.2, -6, 4.3); s.light(eye, (0, 1, 3.6)); s.camk(0, (.2, -4.4, 4.3), (0, 1.1, 3.78), 40); s.camk(1.4, (.1, -3.5, 4.2), (0, 1.1, 3.84), 42)
def h1(s):      # the most suspicious sentence of all: arms wide open
    z = P8.P6.TABLE["z"]; f = leok(s, 0, 1.2); T = s.b.get("arms", .1); stack("st0", -1.75, -.05, z, 12, .5, .05, 1); stack("st1", 1.80, -.15, z, 9, .5, .05, 2)
    play(s, f, [(0, "stand", dict(nod=4)), (.26, "recoil", dict(look=-8)), (.52, "shrug", dict(tilt=5)), (1.00, "shrug", dict(tilt=-6, look=10, turn=6)), (1.42, "chest", dict(tilt=5, dy=-.15))])
    talk(s, f, "red_grin", "2411"); eye = (.2, -6, 4.3); s.light(eye, (0, 1, 3.6)); s.camk(0, (.25, -5.6, 4.3), (0, 1.1, 3.66), 42); s.camk(2.2, (.1, -4.7, 4.2), (0, 1.1, 3.74), 42)
def h3(s):      # the second half, very close: the smile that nobody believes
    f = leok(s, 0, 1.2); play(s, f, [(0, "chest", dict(tilt=5)), (.40, "shrug", dict(tilt=-5, look=6)), (.95, "chest", dict(tilt=5, look=-5, nod=5))])
    talk(s, f, "red_grin", "2411"); eye = (.2, -5, 4.3); s.light(eye, (0, 1, 3.8)); s.camk(0, (.15, -5.6, 4.2), (0, 1.1, 3.76), 42); s.camk(1.8, (.10, -4.8, 4.2), (0, 1.1, 3.78), 42)
def h2(s):      # she says it the only way she can
    m = CK.make("mom"); A.place(m, dict(pos=(0, 1.35, 0), rot=0, seated=False)); T = s.b.get("give", .25); g = fruit("fruit", .92)
    for t, u in ((0, 0), (T, 0), (T + .22, 1.05), (T + .4, 1), (3, 1)): A.zero(m); m.torso.rotation_euler.x = rad(2 + 5 * u); m.head.rotation_euler = RD(0, 5, 4 - 6 * u); A.upd(); [hand(m, q, loc(m, x * .82, -.70 - .45 * u, 2.46 + .18 * u), (-x * .35, -.8, .15), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(m, t)
    s.hooks.append(lambda t: (A.upd(), setattr(g, "location", (m.props["handR"].matrix_world.translation + m.props["handL"].matrix_world.translation) * .5 + V(0, -.42, .06)), setattr(g, "rotation_euler", RD(16, 0, 0)))); talk(s, m, "smile", "2412"); s.face(m, -9, "flat"); eye = (.2, -6, 4.5); s.light(eye, (0, 1, 3.5)); s.camk(0, (.2, -4.3, 4.75), (0, .9, 3.52), 40); s.camk(1.7, (.1, -3.5, 4.75), (0, .8, 3.50), 40)
# ---------------------------------------------------------------- fresh disaster
def i1(s):      # passed: both fists up
    f = seat(s); L0 = f.root.location.copy(); T = s.b.get("fists", .4); fr = fruit("fruit", .8); fr.location = (.15, -.25, TZ)
    play(s, f, [(0, "lean"), (T - .10, "slump", dict(nod=-8)), (T + .10, "throw", dict(amount=1.3)), (T + .40, "fists", dict(tilt=6)), (T + .62, "throw", dict(tilt=-6)), (T + .92, "fists", dict(tilt=-6)), (T + 1.14, "throw", dict(tilt=5))])
    s.face(f, -9, "red_disbelief"); talk(s, f, "red_huge_joy", "2413", frm=T - .1); eye = (.3, -6.4, 4.1); s.light(eye, (.15, 1.4, 3.8), [(.15, 1.8, 3.9)]); s.camk(0, (.4, -5.0, 4.1), (.15, 1.4, 3.72), 38); s.camk(T, (.4, -5.8, 4.1), (.15, 1.4, 3.9), 36); s.camk(1.6, (.35, -6.0, 4.1), (.15, 1.4, 3.92), 36)
def last(s, two):
    f = seat(s); g = red(CK.make("grandpa")); A.place(g, s.S["marks"]["booth4_left"]); fo = foil("foil", .95 if not two else .82, 1., half=2 if not two else 0, brownie=False, tape=not two); fo.location = (-1.02, -.40, TZ); fo.rotation_euler.z = rad(40); c = cake("half", 2); cp = P7.tea_cup("cup"); B = s.b.get("bite", .8); S_ = s.b.get("sip", .05); W = s.b.get("wide", .45)
    if not two:
        for t, k in ((0, 0), (.42, .15), (B - .10, 1), (B, 1), (B + .25, .8), (3, .8)): A.zero(g); g.torso.rotation_euler = RD(6 + 4 * k, 0, -20); g.head.rotation_euler = RD(8 * k, 0, -14); A.upd(); hand(g, "R", V(-1.10, -.35, 2.45).lerp(g.head.matrix_world @ V(.70, -.86, -.10), k), g.head.matrix_world.to_3x3() @ V(-1, -.1, .2), (0, 0, 1)); hand(g, "L", V(-1.15, .55, 2.10), (.6, -.6, 0)); s.pose(g, t)
        s.hooks.append(lambda t: (A.upd(), setattr(c, "location", g.props["handR"].matrix_world.translation + g.head.matrix_world.to_3x3() @ V(-.55, -.06, -.12)), setattr(c, "rotation_euler", RD(-10, 0, 56)), setattr(cp, "location", V(-.60, .85, TZ)))); s.face(g, -9, "serene"); s.face(g, B - .34, "serene", "AH"); s.face(g, B, "satisfied"); [s.face(g, B + .12 * i, "satisfied", ("EE", None)[i % 2]) for i in range(1, 8)]
    else:
        R0 = g.root.location.copy(); up_ = lambda t: 1.45 * sm((t - W) / .75) + .06 * math.sin(5 * max(0, t - W - .6))
        for t, k in ((0, .85), (S_ + .10, 1), (W - .12, 1), (W + .12, .0), (W + .3, 0), (W + .45, 0), (W + .6, 0), (W + .8, 0), (W + 1.0, 0), (W + 1.2, 0), (W + 1.5, 0)): A.zero(g); g.root.location = R0 + V(0, 0, up_(t)); g.torso.rotation_euler = RD(4, 9 * sm((t - W) / .75), -24); g.head.rotation_euler = RD(-7 * k, 0, -18); A.upd(); hand(g, "R", loc(g, 1.35, -.55, 3.3).lerp(g.head.matrix_world @ V(.62, -.84, .02), k), g.head.matrix_world.to_3x3() @ V(-1, -.1, .1) if k > .3 else (.8, -.3, .5), (0, 0, 1)); hand(g, "L", loc(g, -1.18, .10, 1.55).lerp(loc(g, -1.5, -.4, 3.2), sm((t - W) / .3)), V(0, -.3, -1).lerp(V(-.8, -.3, .5), sm((t - W) / .3))); s.pose(g, t)
        fl = lambda t: sm((t - W + .05) / .9); s.hooks.append(lambda t: (A.upd(), setattr(c, "location", V(-1.02, -.40, TZ + .04 + .95 * fl(t))), setattr(c, "rotation_euler", RD(25 * fl(t), -20 * fl(t), 40 * fl(t))), setattr(cp, "location", (g.props["handR"].matrix_world.translation + g.head.matrix_world.to_3x3() @ V(-.52, -.06, -.26)).lerp(V(-.10, -.1, TZ + 3.05), fl(t))), setattr(cp, "rotation_euler", RD(30 * fl(t), -34 * sm((t - S_) / .1) * (1 - fl(t)) + 40 * fl(t), 0)))); s.face(g, -9, "sipping_closed"); s.face(g, W - .05, "red_terrified"); s.face(g, W + .25, "red_disbelief")
    for t, u in ((0, 0), (.20, 0), (.60, 1), (1.6, 1.05), (3, 1.1)) if two else ((0, 0), (3, 0)): A.zero(f); f.torso.rotation_euler = RD(6 + 10 * u, -16 * u, 0); f.head.rotation_euler = RD(-10 * u, 6 * u, -30 + 26 * u); A.upd(); hand(f, "R", V(.75, 1.0, 2.6).lerp(V(-.42, .05, 2.62), u), (-.7, -.7, .1), (0, 0, 1), "flat"); hand(f, "L", V(-.7, 1.1, 2.6).lerp(V(-1.00, .35, 2.95), u), (-.5, -.8, .1), (0, 0, 1), "flat"); s.pose(f, t)
    talk(s, f, "red_terrified_shout", "2414")
    if two: eye = (1.1, -6.4, 4.1); s.light(eye, (-1.0, .6, 3.4), [(-2.0, .1, 3.8), (.15, 1.6, 3.8)]); s.camk(0, (2.2, -5.2, 4.0), (-1.05, .5, 3.45), 36); s.camk(W - .1, (2.2, -5.3, 4.0), (-1.0, .5, 3.45), 36); s.camk(W + .2, (1.5, -6.9, 4.0), (-.72, .6, 3.80), 33); s.camk(3, (1.4, -6.6, 4.0), (-.72, .6, 3.95), 33)
    else: eye = (2.7, -4.6, 3.9); s.light(eye, (-1.9, -.2, 3.4), [(-2.0, .1, 3.8)]); s.camk(0, (2.4, -4.2, 3.9), (1.2, 2.2, 3.7), 38); s.camk(.18, (2.6, -2.9, 3.9), (-1.65, -.15, 3.28), 37); s.camk(2.4, (2.0, -2.6, 3.85), (-1.65, -.15, 3.33), 38)
def i2(s): last(s, 0)
def i3(s): last(s, 1)


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
for k, a in dict(b2=dict(snap="pat"), c3=dict(snap="look"), d1=dict(up=.30), d3=dict(up=.36, snap=.05), d4=dict(up=.1, snap="gulp"), f3=dict(snap="turn"), g1=dict(up=.36), g2=dict(left=-.30, snap="drop"), h2=dict(up=-.12), i1=dict(hit="fists"), i2=dict(up=.15, snap="bite"), i3=dict(hit="wide")).items(): ALL[k] = framed(ALL[k], **a)
KIND = {k: "room" for k in ALL}; KIND.update({k: "kitchen" for k in ("f1", "f2", "f3", "g1", "g2", "h1", "h2", "h3")})
SHOW = {"a1": ["bite"], "a2": ["bite"], "i2": ["half"], "h2": ["fruit"]}
if os.path.exists(HERE + "/words24.json"): W.update(json.load(open(HERE + "/words24.json", encoding="utf-8")))
