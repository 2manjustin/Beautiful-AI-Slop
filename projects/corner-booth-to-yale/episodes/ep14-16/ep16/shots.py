"""Episode 16, The Free Haircut: every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../../studio/scenes/library"))
from moves import *
import base, cast_new, places_school as PS
_place = base.place
base.place = lambda kind: PS.hallway() if kind == "hall" else PS.bathroom() if kind == "bath" else _place(kind)
class Shot(base.Shot):
    def __init__(s, kind="hall"): super().__init__(kind); s.set0 = list(s.env)      # the room itself throws no shadow on people
    def light(s, eye, at, faces=(), keep=()):
        if s.kind in ("hall", "bath"): s.wake(); SK.light(s.S, eye, at)
        else: s.wake(); gone("p5_s"); [setattr(o, "visible_shadow", False) for o in s.set0]; SK.light(dict(mood="day"), eye, at)
HAIR = lambda: bpy.data.materials.get("hair_black") or FS.pmat("s16_hair", "#1E2126", .35, .3)


# ---------------------------------------------------------------- hair and hood
def _grid(name, P, mat, parent):
    """rows of points -> smooth closed-round surface"""
    n = len(P[0]); vs = [p for r_ in P for p in r_]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)]; o = SK._mesh(name, vs, F, mat, parent); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
def _sq(a, A_, B_, e=.55): c, q = math.cos(a), math.sin(a); return A_ * math.copysign(abs(c) ** e, c), B_ * math.copysign(abs(q) ** e, q)
def bowl(f, code=False, book=False):
    """Mom's work: a crooked mushroom of hair. code = the front is cut into barcode stripes; book = pressed flat under the textbook"""
    m = HAIR(); [setattr(o, "hide_render", True) or setattr(o, "hide_viewport", True) for o in f.hp.children_recursive if o.type == "MESH"]; n = 96; P = []; g = SK.empty(f.name + "_bowl", (0, 0, 0), f.head)
    def edge(a):
        x, y = math.cos(a), math.sin(a); fr = max(0, -y); z = .52 + .10 * y * (y > 0) * -1 + fr ** .5 * (.31 + .17 * x) + .022 * math.sin(a * 11 + 1); z += .07 * (abs(x - .30) < .16) * (y < 0); return 1.06 if code and y < 0 and abs(x) < .74 else z
    for k, r_ in ((0, .86), (0, .97), (.02, 1.045), (.10, 1.06)): P.append([(*(lambda q: (q[0] * r_, q[1] * r_ + .02))(_sq(2 * math.pi * i / n, .74, .73)), edge(2 * math.pi * i / n) + k) for i in range(n)])
    for z, r_ in ((1.10, 1.045), (1.20, .99), (1.30, .88), (1.38, .70), (1.425, .45), (1.445, .20), (1.45, .02)): P.append([(*(lambda q: (q[0] * r_, q[1] * r_ + .02))(_sq(2 * math.pi * i / n, .74 * (1 + .010 * math.sin(i * 1.9)), .73 * (1 + .010 * math.sin(i * 1.9)), .55 + .45 * (1 - r_))), max(z, edge(2 * math.pi * i / n) + .12 if r_ > 1 else z)) for i in range(n)])
    if book: P = [[(x, y, min(z, 1.33 - .45 * abs(y))) for x, y, z in r_] for r_ in P]
    _grid(f.name + "_bowlm", P, m, g)
    if code:
        x = -.560
        for i, w in enumerate((.035, .035, .085, .030, .055, .030, .110, .035, .075, .030, .035, .035)): z = .69 if i in (0, 1, 5, 7, 10, 11) else .745; SK.block(f.name + "_bar", (w, .10, 1.14 - z), (x + w / 2, -.645, (1.14 + z) / 2), m, g, .006); x += w + (.044, .062, .040, .058, .044, .060, .040, .056, .044, .062, .040, 0)[i]
    return g
def hood(f, k0=0.):
    """hood of the blue jacket. h.set(k): 0 = open round the face, 1 = strings pulled, only the eyes look out"""
    m = bpy.data.materials.get("e_blue") or FS.pmat("s16_blue", "#1E56C8", .6, .1); w = FS.pmat("s16_string", "#F3EFE4", .6, .1); g = SK.empty(f.name + "_hoodie", (0, 0, 0), f.head); [setattr(o, "hide_render", True) or setattr(o, "hide_viewport", True) for o in f.hp.children_recursive if o.type == "MESH"]; n, J = 72, 26
    def pts(k):
        P = []; hx, hz = mix(.60, .40, k), mix(.60, .175, k); cz = mix(.60, .545, k)
        for j in range(J):
            u = j / (J - 1); R_ = []
            for i in range(n):
                a = 2 * math.pi * i / n; ox, oz = _sq(a, hx, hz, mix(.62, .85, k)); th = mix(.0, math.pi * .5, min(1, u * 2)) if u < .5 else math.pi * .5 + (u - .5) * math.pi; bx, bz = _sq(a, .82, .80, .60); pl = .035 * k * math.sin(a * 13) * math.exp(-u * 7)
                if u < .5: q = math.sin(th) ** .75; x, z, y = mix(ox, bx, q), mix(cz + oz, .60 + bz, q), mix(-.70 - .07 * k, -.36, 1 - math.cos(th)) - pl
                else: c = math.sin(th) ** .55; x, z, y = bx * c, .60 + bz * c, -.36 + 1.16 * (1 - math.cos(th - math.pi / 2) ** 1.4 if th < math.pi - 1e-6 else 1)
                R_.append((x, y, max(-.13, z)))
            P.append(R_)
        return [[(x * .97, y + .10, z) for x, y, z in P[0]]] + P
    o = _grid(f.name + "_hoodm", pts(k0), m, g); T_ = []; rim = PA.tube(f.name + "_rim", [(0, 0, 0)] * 0 or [(math.cos(2 * math.pi * i / 48), 0, math.sin(2 * math.pi * i / 48)) for i in range(49)], [.045] * 49, m, g, 96, 10)
    for x in (-1, 1): T_.append(PA.tube(f.name + "_str", [(0, 0, 0), (x * .03, -.03, -.25), (x * .02, -.02, -.55), (0, 0, -.80)], [.026] * 4, w, g, 24, 10)); E.sphere(f.name + "_knot", .05, (0, 0, -.82), w, T_[-1], seg=12)
    def put(k):
        for v, p in zip(o.data.vertices, [p for r_ in pts(k) for p in r_]): v.co = p
        o.data.update(); rim.scale = (mix(.60, .40, k), 1, mix(.60, .175, k)); rim.location = (0, -.70 - .07 * k, mix(.60, .545, k))
        for t, x in zip(T_, (-1, 1)): t.location = (x * mix(.34, .15, k), -.74 - .07 * k, mix(.06, .36, k)); t.scale.z = mix(.75, 1.15, k)
    g["k"] = -1.
    def set_(k):
        if abs(g["k"] - k) > 1e-4: put(k); g["k"] = k
    set_(k0); return set_


# ---------------------------------------------------------------- props
def shears(name, col="#C9CDD3", s_=1., blunt=False, metal=.75):
    """scissors, tips up (+z), pivot at the zero point. set(deg) opens them"""
    g = SK.empty(name, (0, 0, 0)); st = FS.pmat("s16_steel", "#D3D7DC", .16, .5, metallic=metal) if not blunt else FS.pmat("s16_blunt", "#DDE3E8", .3, .3, metallic=.3); hm = FS.pmat("s16_h" + col, col, .3, .4, metallic=0 if blunt else metal); H_ = []
    for x in (-1, 1):
        h = SK.empty(name + f"_{x}", (0, x * .028, 0), g); L_ = 1.05 if blunt else 1.55; tip = [(x * .02, L_), (x * -.05, L_ - .02), (x * -.13, L_ - .14)] if blunt else [(x * .005, L_)]; P = [(x * .02, -.10), (x * .02, L_ * .6)] + tip + [(x * -.17, L_ * .35), (x * -.15, -.02), (x * -.08, -.14)]; P7.slab(name + "_bl", P if x < 0 else P[::-1], -.025, .025, st, h, .010, 2)
        PA.tube(name + "_sh", [(x * -.04, 0, -.06), (x * .05, 0, -.30), (x * .16, 0, -.52)], [.075, .07, .06], hm, h, 30, 12); o = P7.ring(name + "_ring", .22 if not blunt else .20, .062, hm, h, (x * .26, 0, -.76)); o.rotation_euler = RD(90, 0, 0); o.scale = (1, 1.35, 1); H_.append((h, x))
    E.cyl(name + "_pin", .06, .13, (0, 0, 0), FS.pmat("kit_steel", "#B9BBC0", .25, .2, metallic=.8), g, rot=(rad(90), 0, 0), seg=18); g.scale = (s_,) * 3
    def set_(d): [setattr(h.rotation_euler, "y", rad(-x * d / 2)) for h, x in H_]
    set_(24); return g, set_
def tuft(name="tuft", s_=1., n=9, seed=2):
    """a cut-off chunk of hair: two rows of thin strands, held together at the bottom, spread at the tips (nine thick slabs looked like bricks)"""
    g = SK.empty(name, (0, 0, 0)); r = random.Random(seed); m = HAIR(); N = n * 3
    for k in range(2):
        for i in range(N): x = (i + .5 * k) / (N - 1) - .5; h = 1.0 - abs(x) * .45 + r.uniform(-.16, .12); SK.block(name + "_b", (.085, .13 + r.uniform(0, .06), h), (x * 1.35, (k - .5) * .20 + r.uniform(-.03, .03), h / 2), m, g, .03, 2).rotation_euler = RD(r.uniform(-7, 7), x * 34 + r.uniform(-4, 4), r.uniform(-25, 25))
    g.scale = (s_,) * 3; return g
def bits(s, src, n=26, seed=4, rate=.05, t0=0, v=2.2):
    """small cut hair flying off"""
    r = random.Random(seed); m = HAIR(); O = [(SK.block("snip", (.035, .035, r.uniform(.12, .26)), (0, 0, -60), m, None, .008), r.uniform(-1, 1), r.uniform(-1, .2), r.uniform(.3, 1.2), r.uniform(-500, 500)) for _ in range(n)]
    def go(t):
        for i, (o, a, b, c, w) in enumerate(O): u = t - t0 - i * rate; o.location = src(t0 + i * rate) + V(a * v * u, b * v * .7 * u, c * v * u - 5.5 * u * u) if 0 < u < .8 else V(0, 0, -60); o.rotation_euler = RD(w * u, w * .7 * u, 0)
    s.hooks.append(go)
def hmirror(name="mir"):
    g = SK.empty(name, (0, 0, 0)); p = FS.pmat("s16_pink", "#E2712B", .35, .3); o = E.cyl(name + "_f", .62, .10, (0, 0, .95), p, g, rot=(rad(90), 0, 0), seg=48, bevel=.03); o = E.cyl(name + "_g", .52, .11, (0, -.004, .95), FS.pmat("s16_glass", "#DCEAF2", .06, .6, metallic=.6), g, rot=(rad(90), 0, 0), seg=48, bevel=.01); SK.block(name + "_h", (.17, .10, .75), (0, 0, .02), p, g, .04); return g
def calc(name="calc"):
    """AP Calculus textbook, open, face down: a roof whose ridge runs along x. The front cover looks at -y"""
    g = SK.empty(name, (0, 0, 0)); cv = FS.pmat("s16_cover", "#C4101A", .45, .2); pg = FS.pmat("s16_pages", "#EFE6CE", .9, 0); W_, D_ = 1.80, 1.35; SL = 24
    for y in (-1, 1):
        h = SK.empty(name + f"_h{y}", (0, 0, 0), g); h.rotation_euler.x = rad(-y * SL) if y > 0 else rad(SL); SK.block(name + "_c", (W_, D_, .05), (0, y * D_ / 2, 0), cv, h, .015); SK.block(name + "_p", (W_ - .12, D_ - .08, .13), (0, y * (D_ / 2 - .02), -.09), pg, h, .02)
        if y < 0:
            q = card(name + "_t", W_ - .10, D_ - .10, "calc", h, .35); q.rotation_euler.x = rad(-90); q.location = (0, -D_ + .05, .028)
    E.cyl(name + "_sp", .05, W_, (0, 0, .0), cv, g, rot=(0, rad(90), 0), seg=14); return g
def on_head(s, f, g, wob=None, off=(0, 0, 1.52)):
    """the book follows the head but stays level; wob(t) = degrees"""
    def go(t): A.upd(); g.location = f.head.matrix_world @ V(*off); g.rotation_euler = (0, rad(wob(t) if wob else 0), f.root.rotation_euler.z + f.head.rotation_euler.z)
    s.hooks.append(go)
def drops_(f, n=3, seed=1):
    m = own("s16_sweat", "#7CC8F2", .25, "#9ED8F8"); r = random.Random(seed); O = []
    for i in range(n): x = (-1, 1)[i % 2] * r.uniform(.34, .50); o = E.sphere("sweat", .055, (x, -.63, .7), m, f.head, seg=12); o.scale = (.8, .5, 1.3); O.append((o, x, r.uniform(0, 1)))
    return lambda t: [setattr(o, "location", V(x, -.625, .74 - .55 * ((t * .8 + p) % 1))) for o, x, p in O]
def walk(f, t, per=.5, a=20): q = math.sin(2 * math.pi * t / per); f.legs["L"].rotation_euler.x = rad(a * q); f.legs["R"].rotation_euler.x = rad(-a * q); f.root.location.z += .05 * abs(q); return q
def steam(s, b):      # three wisps over the open bag
    O = P8.soft_steam(b.name + "_v", b, ((-.28, 0, 1.15, 0), (.02, .05, 1.20, 2.), (.28, 0, 1.12, 4.)), .9); s.hooks.append(lambda t: P8.steam_at8(O, t))
def student(k, pos, rot, mood="grin", **o): f = CK.make(k, name=k.upper() + str(len(bpy.data.objects)), lite=True, **o); A.place(f, dict(pos=pos, rot=rot, seated=False)); f.show(mood); return f
def crowd(L_, mood="grin"):
    KS = ("nia_a", "student", "nina", "hoops_leo"); return [student(KS[i % 4], (x, y, 0), r_, mood) for i, (x, y, r_) in enumerate(L_)]


# ---------------------------------------------------------------- hook
def a1(s):      # giant shears snap shut on a lock of black hair
    T, Q = s.b.get("whip", .8), s.b.get("snip", .12); g, st = shears("sh", "#C9CDD3", 1.55); g.location = (.10, -2.6, 2.9); tf = tuft("lock", .9, 6, 3); r0 = 26
    def go(t):
        k = sm((t - Q) / .07); o = mix(46, 0, k) if t < Q + .28 else 46 * sm((t - Q - .28) / .16); st(o); g.rotation_euler = RD(8, 26 + 3 * math.exp(-max(0, t - Q) * 9) * math.sin(t * 60), 0); u = max(0, t - Q - .05); tf.location = V(1.05 + .2 * u, -2.15, 3.62 - 7 * u * u); tf.rotation_euler = RD(180, 14 + 160 * u, 10)
    s.hooks.append(go); eye = (.2, -7, 4.2); s.light(eye, (.4, -2.5, 3.4)); s.camk(0, (.45, -7.4, 3.75), (.45, -2.6, 3.35), 46); s.camk(T, (.45, -6.9, 3.7), (.45, -2.6, 3.4), 46); s.camk(T + .12, (.7, -6.2, 3.7), (4.2, -1.8, 3.4), 46)
def a2(s):      # a chunk of hair lands in front, horror in the mirror
    f = CK.make("leo"); bowl(f); A.place(f, dict(pos=(-.15, -2.35, 0), rot=4, seated=False)); T = s.b.get("land", .30); m = hmirror(); tf = tuft("chunk", 1.15, 9, 5); tw = FS.pmat("s16_towel", "#F1EDE2", .9, 0, bump=.3, bscale=14); PA.tube("towel", [(math.cos(a) * .62, math.sin(a) * .50 + .02, 1.62 + .05 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 33)], [.17] * 33, tw, f.torso, 64, 14)
    for t, u in ((0, 0), (T, 0), (T + .14, 1), (T + .5, .8), (2, 1)): A.zero(f); f.torso.rotation_euler = RD(3 - 8 * u, 0, 0); f.head.rotation_euler = RD(-4 * u + 4, 0, -16); A.upd(); hand(f, "R", loc(f, 1.18, -.95, 3.0), (0, -.2, 1), (0, -1, 0)); hand(f, "L", loc(f, -.98, -.80, 2.7 + .7 * u), (.2, -.5, .8), (0, -.6, .6)); s.pose(f, t)
    dr = drop(tf, T - .45, (1.25, -4.2, 6.4), (1.25, -4.2, 1.02), 50, (120, 200, 60), .18, (-62, 6, 28)); s.hooks.append(lambda t: (dr(t), A.upd(), setattr(m, "location", f.props["handR"].matrix_world.translation + V(0, -.05, .10)), setattr(m, "rotation_euler", RD(-6, 0, 30 + math.sin(t * 40) * 1.5))))
    s.face(f, -9, "uhoh", None, (3, 0)); s.face(f, T + .05, "terrified_shout"); s.face(f, T + .7, "terrified"); eye = (.4, -9, 3.6); s.light(eye, (0, -2.4, 3.2)); s.camk(0, (.55, -9.8, 3.7), (.12, -2.4, 3.60), 36); s.camk(T, (.50, -9.6, 3.6), (.12, -2.4, 3.58), 36); s.camk(T + .12, (.42, -9.3, 3.6), (.10, -2.4, 3.62), 36); s.camk(2, (.35, -9.0, 3.7), (.05, -2.4, 3.70), 36)      # low in the picture: the headline must not cover the haircut
# ---------------------------------------------------------------- stakes
def b1(s):      # Mom and her masterpiece
    f = CK.make("leo"); bowl(f); m = CK.make("mom"); A.place(f, dict(pos=(-1.15, -2.3, 0), rot=6, seated=False)); A.place(m, dict(pos=(1.35, -2.15, 0), rot=-14, seated=False)); g, st = shears("sh", "#C9CDD3", .85); H_ = s.b.get("honk", .6)
    for i in range(10): t = i * .3; A.zero(m); m.torso.rotation_euler = RD(-3, 2 * (-1) ** i, 0); m.head.rotation_euler = RD(-3, 5 * (-1) ** i, 8); A.upd(); hand(m, "L", loc(m, -1.55, -.35, 3.05), (-.7, -.2, .6), (0, 0, 1)); hand(m, "R", loc(m, .85, -1.05, 2.05 + .06 * (-1) ** i), (0, -.2, 1), (0, -1, 0)); s.pose(m, t)
    for t, z in ((0, -4), (H_, -4), (H_ + .16, 30), (H_ + .8, 26), (3, 0)): A.zero(f); f.torso.rotation_euler = RD(4, 0, 0); f.head.rotation_euler = RD(3, 0, z); A.upd(); [hand(f, q, loc(f, x * 1.1, -.35, 1.75), (0, -.3, -1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), st(20 + 20 * math.sin(t * 16)), setattr(g, "location", m.props["handR"].matrix_world.translation + V(-.03, -.12, .62)), setattr(g, "rotation_euler", RD(6, 14, -10)))); s.face(m, -9, "smile"); s.face(f, -9, "deadpan"); s.face(f, H_, "uhoh"); eye = (.3, -9, 4); s.light(eye, (0, -2.3, 3.2)); s.camk(0, (.35, -10.4, 3.9), (.22, -2.3, 2.95), 35); s.camk(2.6, (.2, -9.6, 3.9), (.22, -2.3, 3.0), 35)
def b2(s):      # the feed: fresh fades
    f = CK.make("leo"); bowl(f); A.place(f, dict(pos=(0, -2.3, 0), rot=0, seated=False)); p = K.get("phone", id="ph", picture=SCR % "feed1"); p.scale = (2.0,) * 3; f.torso.rotation_euler.x = rad(4); O = {}
    for t, z in ((0, 0), (2, .05)): A.zero(f); f.torso.rotation_euler.x = rad(5); f.head.rotation_euler = RD(14, 0, -6); A.upd(); hand(f, "R", V(.85, -3.35, 1.95 + z), (-.5, -.2, .8), (.8, -.2, .2)); hand(f, "L", loc(f, -1.0, -.7, 1.9), (0, -1, 0)); s.pose(f, t)
    s.hooks.append(lambda t: (setattr(p, "location", V(.14, -3.65, 1.25 + .04 * sm(t / 1.5))), setattr(p, "rotation_euler", RD(-4, 0, -3)))); s.face(f, -9, "sad", None, (0, -2)); eye = (.2, -8, 4); s.light(eye, (.1, -2.6, 3.0)); s.camk(0, (.25, -8.0, 3.35), (.13, -3, 3.02), 46); s.camk(2.0, (.2, -7.3, 3.2), (.13, -3, 2.92), 46)
def b3(s):      # crash zoom
    f = CK.make("leo"); bowl(f); A.place(f, dict(pos=(0, -2.3, 0), rot=0, seated=False)); T = s.b.get("zoom", .3)
    for t, l in ((0, 0), (T, 0), (T + .3, 3), (3, 5)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(l, 3, 0); A.upd(); [hand(f, q, loc(f, x * 1.1, -.35, 1.75), (0, -.3, -1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "flat"); s.face(f, T + .35, "sad", None, (0, 4)); s.face(f, T + .9, "deadpan"); eye = (.2, -8, 4.1); s.light(eye, (0, -2.3, 3.9)); s.camk(0, (.4, -9.4, 4.0), (0, -2.3, 3.4), 40); s.camk(T, (.35, -9.1, 4.0), (0, -2.3, 3.45), 40); s.camk(T + .14, (.2, -6.0, 4.25), (0, -2.3, 3.98), 44); s.camk(3, (.15, -5.5, 4.2), (0, -2.3, 3.98), 44)
# ---------------------------------------------------------------- hide
def c1(s):      # sneaks along the lockers
    f = CK.make("leo"); hd = hood(f, .15); D = 1.9; crowd(((2.2, 9.5, 70), (3.6, 10.2, -60)))
    for i in range(20):
        t = i * .1; A.place(f, dict(pos=(-3.35 + .2 * t, 3.4 - 2.7 * t, 0), rot=12, seated=False)); A.zero(f); f.root.location = V(-3.35 + .2 * t, 3.4 - 2.7 * t, 0); q = walk(f, t, .62, 24); f.torso.rotation_euler = RD(12, 0, 6 * q); f.head.rotation_euler = RD(-6, 0, 11 + 17 * math.sin(t * 5.2)); A.upd(); [hand(f, h, loc(f, x * .62, -1.0, 2.75 + .10 * q * x), (-x * .3, -.4, .8)) for h, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "worried"); s.face(f, .5, "worried", None, (5, 0)); s.face(f, 1.0, "worried", None, (-5, 0)); eye = (-1.2, -8, 4); s.light(eye, (-3, 1.5, 3.2), [(-3.2, 2.6, 3.9), (-3.1, 1.2, 3.9), (-3.0, 0, 3.9)]); s.camk(0, (-1.0, -8.6, 3.9), (-2.2, 3, 3.2), 34); s.camk(2, (-1.3, -8.0, 3.9), (-2.6, 1, 3.1), 34)
def c2(s):      # the crush laughs down the hall
    c = CK.make("crush"); A.place(c, dict(pos=(-.95, 5, 0), rot=26, seated=False)); n = student("nina", (1.15, 5.2, 0), -34, "grin")
    for i in range(14):
        t = i * .16; b = (-1) ** i; A.zero(c); c.torso.rotation_euler = RD(-3 + 3 * b, 0, 0); c.head.rotation_euler = RD(-6 + 4 * b, 4 * b, 10); A.upd(); hand(c, "R", loc(c, .55, -.95, 2.9 + .05 * b), (-.4, -.3, .8)); hand(c, "L", loc(c, -.95, -.55, 2.1), (.3, -.8, 0)); s.pose(c, t)
        A.zero(n); n.torso.rotation_euler = RD(-2 - 3 * b, 0, 0); n.head.rotation_euler = RD(-4 - 3 * b, 0, -10); A.upd(); [hand(n, h, loc(n, x * .9, -.6, 2.2 + .06 * b), (-x * .3, -.8, .2)) for h, x in (("R", 1), ("L", -1))]; s.pose(n, t)
    s.face(c, -9, "grin"); s.face(c, .45, "smile", "AH"); s.face(c, .8, "grin"); eye = (0, -4, 4); s.light(eye, (0, 5, 3.4)); s.camk(0, (-.3, -4.4, 3.9), (.05, 5, 3.15), 42); s.camk(2, (-.1, -3.4, 3.9), (.05, 5, 3.2), 42)
def c3(s):      # zip: only the dot-eyes stay
    f = CK.make("leo"); hd = hood(f, 0); A.place(f, dict(pos=(-3.0, 1.2, 0), rot=6, seated=False)); T = s.b.get("zip", .3); s.hooks.append(lambda t: hd(round(sm((t - T) / .20), 3)))
    for t, u in ((0, 0), (T - .05, 0), (T + .20, 1), (T + .5, .9), (3, 1)): A.zero(f); f.torso.rotation_euler.x = rad(2 + 3 * u); f.head.rotation_euler = RD(2 + 2 * u, 0, 0); A.upd(); [hand(f, q, loc(f, x * (.30 + .30 * u), -1.06, 2.72 - .15 * u), (-x * .3, -.2, .9), (0, -1, .2)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "worried"); s.face(f, T + .1, "uhoh"); s.face(f, T + .5, "uhoh", None, (6, 0)); s.face(f, T + .8, "uhoh", None, (-6, 0)); eye = (-2.6, -5, 4.1); s.light(eye, (-3, 1, 3.8)); s.camk(0, (-2.6, -4.6, 4.0), (-3.0, 1.2, 3.55), 44); s.camk(T, (-2.65, -4.2, 4.0), (-3.0, 1.2, 3.6), 44); s.camk(T + .2, (-2.75, -3.1, 4.0), (-3.0, 1.2, 3.72), 46); s.camk(2.4, (-2.8, -2.7, 4.0), (-3.0, 1.2, 3.72), 46)
def c4(s):      # hugs the lockers, slides along
    f = CK.make("leo"); hood(f, 1.); HN = "R"; crowd(((1.6, 9.5, 40), (3.0, 10.4, -40)))
    for i in range(16):
        t = i * .12; q = math.sin(t * 9); y = 2.4 - 1.25 * t - .10 * q; A.place(f, dict(pos=(-3.95, y, 0), rot=-78, seated=False)); A.zero(f); f.root.location = V(-3.95, y, 0); f.torso.rotation_euler = RD(4, 0, 0); f.head.rotation_euler = RD(0, 0, 62 + 8 * q); f.legs["L"].rotation_euler.y = rad(8 * q); f.legs["R"].rotation_euler.y = rad(-8 * q); A.upd(); [hand(f, h, loc(f, x * 1.40, -.62, (2.25 if h == HN else 3.5) + .06 * q * x), (0, -.3, 1), (0, 1, 0), "flat") for h, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "uhoh"); eye = (-.5, -7, 4); s.light(eye, (-3.8, 1.5, 3.3)); s.camk(0, (-.8, -6.6, 3.9), (-3.0, 2.0, 3.1), 36); s.camk(2, (-1.1, -6.0, 3.9), (-3.1, .8, 3.1), 36)
# ---------------------------------------------------------------- ambush
def d1(s):      # the teacher steps out and points
    m = CK.make("hallteacher"); f = CK.make("leo"); hood(f, 1.); T = s.b.get("step", .1); d = s.S["doors_room"]; s.hooks.append(lambda t: setattr(d.rotation_euler, "z", rad(90 + 74 * sm((t + .15) / .22)))); A.place(f, dict(pos=(-1.50, .2, 0), rot=14, seated=False))
    for i, (t, u, b) in enumerate(((0, 0, 0), (T + .22, 1, 0), (T + .36, 1, 1), (T + .8, 1, .7), (T + 1.0, 1, 1.1), (3, 1, .9))): A.place(m, dict(pos=(0, 0, 0), rot=-34, seated=False)); A.zero(m); m.root.location = V(mix(3.9, 1.65, u), mix(3.2, 1.0, u), 0); m.torso.rotation_euler = RD(4 + 8 * b, 0, 10 * b); m.head.rotation_euler = RD(-2, 0, -6); A.upd(); hand(m, "L", loc(m, -.9, -.8, 2.4).lerp(loc(m, -.62, -1.55, 3.30), min(1, b)), (-.2, -1, .1), (0, 0, 1), "slab"); hand(m, "R", loc(m, 1.05, -.30, 1.95), (-.5, -.3, -.5)); s.pose(m, t)
    for t, u in ((0, 0), (T + .16, 0), (T + .32, 1), (3, .8)): A.zero(f); f.torso.rotation_euler.x = rad(4 - 14 * u); f.head.rotation_euler = RD(0, 0, 14); A.upd(); [hand(f, q, loc(f, x * (.7 + .4 * u), -.9, 2.5 + .75 * u), (0, -.5, .9)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    talk(s, m, "furious", "1604"); s.face(f, -9, "uhoh"); s.face(f, T + .2, "terrified"); eye = (0, -8, 4.1); s.light(eye, (0, .6, 3.4)); s.camk(0, (-.2, -9.4, 4.0), (.10, .8, 3.0), 34); s.camk(T + .3, (-.1, -8.9, 4.0), (.08, .8, 3.05), 34); s.camk(2.6, (0, -8.4, 4.0), (.08, .8, 3.1), 34)
def d2(s):      # her finger, his eyes in the hole
    m = CK.make("hallteacher"); f = CK.make("leo"); hood(f, 1.); A.place(f, dict(pos=(-.55, 1, 0), rot=10, seated=False)); A.place(m, dict(pos=(1.75, .15, 0), rot=-66, seated=False)); dr = drops_(f, 3); s.hooks.append(dr)
    for i in range(12): t = i * .16; b = (-1) ** i; A.zero(m); m.torso.rotation_euler = RD(8, 0, 6); m.head.rotation_euler = RD(-2, 0, 24 + 3 * b); A.upd(); hand(m, "R", loc(m, .95, -.35, 1.95), (-.5, -.3, -.5)); hand(m, "L", loc(m, -.55, -1.40, 3.42 + .09 * b), (-.1, -1, .3), (0, 0, 1), "slab"); s.pose(m, t)
    for t, u in ((0, .6), (.5, 1), (3, 1.2)): A.zero(f); f.torso.rotation_euler.x = rad(-8 * u); f.head.rotation_euler = RD(-2, 0, 4); A.upd(); [hand(f, q, loc(f, x * .42, -1.02, 2.75), (-x * .3, -.2, .9), (0, -1, .2)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    talk(s, m, "furious", "1604"); s.face(f, -9, "terrified"); s.face(f, .5, "uhoh", None, (6, 0)); s.face(f, .9, "terrified"); eye = (.2, -6, 4.1); s.light(eye, (.2, .8, 3.6)); s.camk(0, (.25, -6.8, 4.0), (.35, .8, 3.42), 40); s.camk(2.2, (.2, -6.0, 4.0), (.30, .8, 3.48), 40)
# ---------------------------------------------------------------- the obvious fix
def e1(s):      # dives into the bathroom
    f = CK.make("leo"); bowl(f); d = s.S["doors_boys"]; T = s.b.get("dive", .1); s.hooks.append(lambda t: setattr(d.rotation_euler, "z", rad(-90 - 72 * sm((t - T) / .16)))); D = max(.9, s.len); p0, p1 = V(1.2, 3.8, 0), V(-4.3, 8.9, 0)
    for i in range(18):
        t = i * .08; u = min(1, t / D); A.place(f, dict(pos=(0, 0, 0), rot=-50, seated=False)); A.zero(f); f.root.location = p0.lerp(p1, u); q = walk(f, t, .30, 42); f.torso.rotation_euler = RD(16, 0, 8 * q); f.head.rotation_euler = RD(-4, 0, 28); A.upd(); [hand(f, h, loc(f, x * 1.22, -.42 - .34 * q * x, 2.15 + .16 * q * x), (0, -.7, .5)) for h, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "terrified_shout"); eye = (1.5, -5, 4); s.light(eye, (-1.5, 6, 3.2)); s.camk(0, (2.2, -4.6, 3.9), (-.6, 6, 3.3), 36); s.camk(1.6, (1.6, -3.2, 3.9), (-2.6, 7.5, 3.3), 38)
def e2(s):      # snip snip snip; the grips sit in his fingers (they floated in front of the hand)
    f = CK.make("leo"); b0 = bowl(f); A.place(f, s.S["marks"]["sink"]); g, st = shears("ss", "#F07F1E", .90, True)
    for i in range(20): t = i * .1; b = (-1) ** i; A.zero(f); f.torso.rotation_euler = RD(12, 0, 3 * b); f.head.rotation_euler = RD(4, 3 * b, -4); A.upd(); hand(f, "R", loc(f, 1.10 + .05 * b, -1.22, 3.52 + .05 * b), (-.6, -.2, .6), (0, -1, 0)); hand(f, "L", loc(f, -1.02, -.85, 2.9), (.3, -.4, .8), (0, -1, 0)); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), st(26 + 26 * math.sin(t * 38)), setattr(g, "location", f.props["handR"].matrix_world.translation + V(-.52, -.40, .56)), setattr(g, "rotation_euler", RD(6, -48 + 5 * math.sin(t * 30), 0)))); bits(s, lambda t: V(-.1 + .5 * math.sin(t * 13), -1.0, 4.15), 30, rate=.045); s.face(f, -9, "frantic"); s.face(f, .5, "squint"); s.face(f, .9, "frantic"); eye = (.2, -7, 4.2); s.light(eye, (0, 0, 3.6)); s.camk(0, (.25, -6.6, 4.1), (.03, 0, 3.55), 40); s.camk(2, (.15, -5.8, 4.1), (.03, 0, 3.6), 40)
def e3(s):      # a barcode
    f = CK.make("leo"); bowl(f, True); A.place(f, s.S["marks"]["sink"]); T = s.b.get("scan", .8); g, st = shears("ss", "#F07F1E", 1.05, True); ln = SK.block("scan", (1.65, .02, .035), (0, 0, -60), own("s16_scan", "#FF1A1A", 4., "#FF1A1A"), None, .005); tw = SK.block("scan2", (1.65, .015, .13), (0, 0, -60), own("s16_scan2", "#FF5A4A", 1.1, "#FF5A4A"), None, .02)
    for t, l, h in ((0, 16, 20), (.12, 16, 20), (.42, -4, -5), (T, -2, -4), (T + .3, 3, 3), (3, 4, 4)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(h, 0, 0); A.upd(); hand(f, "R", loc(f, 1.20, -.75, 2.75), (0, -.4, .9), (0, -1, 0)); hand(f, "L", loc(f, -1.15, -.70, 2.45), (0, -.5, .8)); s.pose(f, t)
    def go(t):
        A.upd(); g.location = f.props["handR"].matrix_world.translation + V(.02, -.12, .50); g.rotation_euler = RD(6, 12, 0); st(16); on = T <= t < T + .42; u = (t - T) / .42; q = f.head.matrix_world @ V(0, -.80, mix(1.16, .66, u if u < .5 else 1 - u)); ln.location = q if on else V(0, 0, -60); tw.location = q + V(0, .01, 0) if 0 else V(0, 0, -60)
    s.hooks.append(go); s.face(f, -9, "squint"); s.face(f, .36, "flat"); s.face(f, .60, "terrified"); s.face(f, T + .45, "dead" if 0 else "terrified_shout"); eye = (.2, -6, 4.2); s.light(eye, (0, 0, 3.9)); s.camk(0, (.25, -5.6, 4.1), (0, 0, 3.55), 40); s.camk(.42, (.2, -5.0, 4.2), (0, 0, 3.85), 42); s.camk(.55, (.16, -3.9, 4.3), (0, 0, 3.98), 44); s.camk(2.6, (.12, -3.4, 4.3), (0, 0, 4.0), 44)
# ---------------------------------------------------------------- the huzz
def pair(s, fx=-1.0, cx=1.25, y=1., cr=-32, fr=26, code=True): f = CK.make("leo"); bowl(f, code, True); c = CK.make("crush"); g = calc(); A.place(f, dict(pos=(fx, y, 0), rot=fr, seated=False)); A.place(c, dict(pos=(cx, y, 0), rot=cr, seated=False)); return f, c, g
def stiff(s, f, T_=((0, 0), (3, 0)), salute=False):
    for t, u in T_: A.zero(f); f.torso.rotation_euler.x = rad(-5 - 2 * u); f.head.rotation_euler = RD(3, 0, -10 + 2 * u); A.upd(); [hand(f, q, loc(f, x * 1.12, -.20, 1.72), (0, -.2, -1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
def f1(s):      # out with a book on his head, she walks up
    f, c, g = pair(s); T = s.b.get("meet", .55); on_head(s, f, g, lambda t: 3 * math.sin(t * 9)); L0, C0 = f.root.location.copy(), c.root.location.copy()
    for i in range(16):
        t = i * .1; u = min(1, t / T); A.zero(f); f.root.location = L0 + V(-1.4, 1.6, 0) * (1 - u); walk(f, t if u < 1 else 0, .55, 20); f.torso.rotation_euler.x = rad(-4); f.head.rotation_euler = RD(2, 0, -14); A.upd(); [hand(f, q, loc(f, x * 1.25, -.5, 2.0 + (.10 * math.sin(t * 9) if u < 1 else 0)), (0, -.6, -.4)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
        A.zero(c); c.root.location = C0 + V(1.3, 2.6, 0) * (1 - min(1, t / (T + .1))); walk(c, t if t < T + .1 else 0, .5, 20); c.head.rotation_euler = RD(-2, 0, 8); A.upd(); hand(c, "L", loc(c, -1.1, -.7, 2.4 + .9 * sm((t - T + .2) / .2)), (0, -.4, .9), (0, -1, 0), "flat"); hand(c, "R", loc(c, .95, -.4, 1.95), (0, -.8, -.3)); s.pose(c, t)
    talk(s, c, "smile", "1606"); s.face(f, -9, "smirk"); s.face(f, T, "uhoh"); eye = (.1, -8, 4.1); s.light(eye, (.1, 1, 3.4)); s.camk(0, (.15, -8.6, 4.1), (-.05, 1.4, 3.15), 34); s.camk(1.4, (.12, -8.0, 4.1), (-.02, 1.0, 3.2), 35)
def f2(s):      # she looks up at it
    f, c, g = pair(s, -1.15, 1.05); on_head(s, f, g); stiff(s, f)
    for i in range(12): t = i * .2; b = (-1) ** i; k = sm(t / .4); A.zero(c); c.torso.rotation_euler = RD(3, 0, 4); c.head.rotation_euler = RD(-10 * k, 4 * b, 2); A.upd(); hand(c, "L", loc(c, -.62, -.95, 2.4 + .70 * k + .05 * b), (-.5, -.7, .5), (0, 0, 1), "slab"); hand(c, "R", loc(c, .55, -.9, 2.25), (-.6, -.5, .3)); s.pose(c, t)
    talk(s, c, "curious" if 0 else "smile", "1606", (0, -3)); s.face(f, -9, "uhoh"); s.face(f, .7, "uhoh", None, (5, 0)); s.face(f, 1.2, "terrified"); eye = (.2, -7, 4.1); s.light(eye, (.3, 1, 3.6)); s.camk(0, (.05, -7.6, 4.2), (-.02, 1, 3.42), 36); s.camk(2.2, (.1, -6.9, 4.2), (-.02, 1, 3.45), 36)
def f3(s):      # the book itself
    f, c, g = pair(s, -.2, 2.3, 1., -52, 0); on_head(s, f, g, lambda t: 1.5 * math.sin(t * 7)); stiff(s, f); dr = drops_(f, 3); s.hooks.append(dr)
    for i in range(10): t = i * .2; A.zero(c); c.head.rotation_euler = RD(-6, 3 * (-1) ** i, 6); A.upd(); hand(c, "L", loc(c, -.7, -1.1, 2.6), (-.4, -.8, .3)); hand(c, "R", loc(c, .7, -.8, 2.2), (-.5, -.6, .2)); s.pose(c, t)
    talk(s, c, "grin" if 0 else "smile", "1606"); s.face(f, -9, "terrified", None, (0, 4)); s.face(f, .7, "uhoh"); eye = (.1, -5, 4.4); s.light(eye, (0, 1, 3.9)); s.camk(0, (.15, -5.2, 4.75), (.05, 1, 4.0), 41); s.camk(1.8, (.05, -4.5, 4.7), (.02, 1, 4.02), 41)
# ---------------------------------------------------------------- posture training
def g1(s):
    f, c, g = pair(s, 0, 2.6, 1., -60, 0); on_head(s, f, g); stiff(s, f, ((0, 0), (.2, 1), (3, 1))); dr = drops_(f, 5); s.hooks.append(dr); talk(s, f, "nervous" if 0 else "uhoh", "1607"); s.face(c, -9, "smile"); eye = (.1, -5, 4.2); s.light(eye, (0, 1, 3.8)); s.camk(0, (.15, -4.6, 4.35), (0, 1, 3.92), 43); s.camk(1.6, (.08, -3.9, 4.3), (0, 1, 3.92), 43)
def g2(s):      # like a soldier
    f, c, g = pair(s, -1.05, 1.15); on_head(s, f, g); dr = drops_(f, 3); s.hooks.append(dr)
    for t, u in ((0, 0), (.18, 1), (3, 1)): A.zero(f); f.torso.rotation_euler.x = rad(-4 - 5 * u); f.head.rotation_euler = RD(4, 0, -12); A.upd(); hand(f, "L", loc(f, -1.10, -.2, 1.72), (0, -.2, -1)); hand(f, "R", loc(f, 1.12, -.20, 1.72).lerp(loc(f, .95, -.95, 3.45), u), (-.5, -.3, .8), (0, -1, .2), "slab"); s.pose(f, t)
    for i in range(10): t = i * .2; A.zero(c); c.head.rotation_euler = RD(-3, 7, 4); c.torso.rotation_euler.x = rad(-2); A.upd(); hand(c, "L", loc(c, -.35, -.95, 2.55), (.6, -.5, .3)); hand(c, "R", loc(c, .42, -.9, 2.35), (-.6, -.5, .3)); s.pose(c, t)
    talk(s, f, "forced" if 0 else "uhoh", "1607"); s.face(c, -9, "smile"); eye = (.1, -7.5, 4.1); s.light(eye, (.05, 1, 3.4)); s.camk(0, (.15, -8.3, 4.0), (.05, 1, 3.25), 37); s.camk(1.8, (.12, -7.6, 4.0), (.05, 1, 3.28), 37)
def g3(s):      # it slips
    f, c, g = pair(s, 0, 2.6, 1., -60, 0); T = s.b.get("wob", .2); w = lambda t: 13 * math.exp(-max(0, t - T) * 1.1) * math.sin((t - T) * 11) if t > T else 0; on_head(s, f, g, w); dr = drops_(f, 5); s.hooks.append(dr)
    for i in range(20): t = i * .1; A.zero(f); f.torso.rotation_euler = RD(-6, w(t) * -.25, 0); f.head.rotation_euler = RD(3, w(t) * -.2, 0); A.upd(); [hand(f, q, loc(f, x * (1.12 + .18 * sm((t - T) / .2)), -.40, 1.72 + .85 * sm((t - T) / .2)), (x * .5, -.4, .3)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    talk(s, f, "terrified", "1607", (0, 3)); s.face(c, -9, "smile"); eye = (.1, -5, 4.3); s.light(eye, (0, 1, 3.8)); s.camk(0, (.10, -5.2, 4.4), (0, 1, 3.85), 42); s.camk(T + .15, (.08, -4.6, 4.4), (0, 1, 3.92), 42); s.camk(2, (.05, -4.0, 4.35), (0, 1, 3.95), 42)
# ---------------------------------------------------------------- fake-out
def h1(s):      # she laughs and leaves
    f, c, g = pair(s, -1.05, 1.15); on_head(s, f, g); stiff(s, f); T = s.b.get("wave", 1.2); C0 = c.root.location.copy()
    for i in range(24):
        t = i * .1; b = (-1) ** (i // 2); u = max(0, t - T); A.place(c, dict(pos=tuple(C0), rot=-32 + 70 * sm(u / .3), seated=False)); A.zero(c); c.root.location = C0 + V(1.1 * u, -.5 * u, 0); walk(c, u, .5, 18 if u else 0); c.torso.rotation_euler.x = rad(-3 + 2 * b); c.head.rotation_euler = RD(-5 + 3 * b, 0, 8 - 30 * sm(u / .3)); A.upd(); k = sm((t - T + .15) / .15); hand(c, "L", loc(c, -.35, -.95, 2.55).lerp(c.root.location + V(-1.15 + .10 * b, -.95, 3.55), k), (0, -.2, 1), tuple(c.root.matrix_world.to_3x3() @ V(.6 * k, -1, 0)), "flat"); hand(c, "R", loc(c, .75, -.7, 2.1), (-.4, -.6, 0)); s.pose(c, t)
    s.face(c, -9, "grin"); s.face(c, .35, "smile", "AH"); s.face(c, .6, "grin"); s.face(c, T, "smile"); s.face(f, -9, "uhoh"); s.face(f, .8, "grin"); eye = (.1, -7.5, 4.1); s.light(eye, (.05, 1, 3.4)); s.camk(0, (.10, -8.2, 4.0), (.10, 1, 3.25), 37); s.camk(2, (.15, -7.6, 4.0), (.15, 1, 3.28), 37)
def h2(s):      # backs away, breathes out
    f = CK.make("leo"); bowl(f, True, True); g = calc(); on_head(s, f, g, lambda t: 1.5 * math.sin(t * 5)); T = s.b.get("sigh", .15); A.place(f, dict(pos=(0, 1, 0), rot=0, seated=False))
    for i in range(24): t = i * .1; u = sm((t - T) / .5); A.zero(f); f.root.location = V(0, .4 + .85 * t, 0); walk(f, t, .8, 14); f.torso.rotation_euler.x = rad(-8 + 14 * u); f.head.rotation_euler = RD(6 - 4 * u, 0, 0); A.upd(); [hand(f, q, loc(f, x * 1.0, -.65, 3.0 - 1.0 * u), (0, -.8, -.3)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "exhausted"); s.face(f, T + .1, "exhausted", "OH"); s.face(f, T + .65, "smile"); eye = (.1, -6.5, 4.1); s.light(eye, (0, 1, 3.5)); s.camk(0, (.15, -6.8, 4.1), (0, .8, 3.45), 38); s.camk(2.2, (.1, -6.4, 4.1), (0, 2.4, 3.45), 38)
# ---------------------------------------------------------------- Mom
def i1(s):      # BANG
    m = CK.make("mom"); T = s.b.get("burst", .08); b = bag("lunch", (0, 0, 0), 0, .95, True, "14"); steam(s, b); s.hooks.append(lambda t: PS.swing(s.S, sm((t - T) / .12) * (1 + .05 * math.sin(max(0, t - T) * 22) * math.exp(-max(0, t - T) * 5)))); crowd(((-3.6, 18.6, 40), (3.5, 18.2, -46)), "flat")
    for i in range(20): t = i * .1; A.place(m, dict(pos=(0, 0, 0), rot=0, seated=False)); A.zero(m); m.root.location = V(0, 24.6 - 4.3 * max(0, t - T), 0); q = walk(m, t, .42, 30); m.torso.rotation_euler = RD(6, 0, 7 * q); m.head.rotation_euler = RD(-4, 0, 0); A.upd(); hand(m, "R", loc(m, 1.15, -.75, 3.35 + .06 * q), (0, -.4, .8)); hand(m, "L", loc(m, -1.45, -.30 + .30 * q, 2.15), (0, -.8, -.2)); s.pose(m, t)
    s.hooks.append(lambda t: setattr(m.root, "location", m.root.location - V(0, 0, 60 if t < T + .10 else 0)))      # she stands in the door until it is open: her hand showed through the closed door
    s.hooks.append(lambda t: (A.upd(), setattr(b, "location", m.props["handR"].matrix_world.translation + V(.05, -.12, -1.62)), setattr(b, "rotation_euler", RD(0, 6 * math.sin(t * 9), 8)))); talk(s, m, "shouting", "1609"); eye = (.2, 11, 4); s.light(eye, (0, 20.5, 3.3)); s.camk(0, (.35, 9.6, 3.4), (0, 24, 3.2), 42); s.camk(T + .15, (.3, 10.0, 3.4), (.05, 22, 3.15), 42); s.camk(1.9, (.25, 9.4, 3.5), (.05, 18, 3.05), 42)
def end_(s, T, book=False):
    f = CK.make("leo"); bowl(f, True, book); m = CK.make("mom"); g = calc(); b = bag("lunch", (0, 0, 0), 0, .85, True, "14"); A.place(f, dict(pos=(-.95, 1, 0), rot=10, seated=False)); A.place(m, dict(pos=(1.45, 1.25, 0), rot=-30, seated=False)); steam(s, b); return f, m, g, b
def i2(s):      # smack
    T = s.b.get("slap", .6); f, m, g, b = end_(s, T, True); c = CK.make("crush"); A.place(c, dict(pos=(-3.0, 4.2, 0), rot=26, seated=False)); st = student("student", (3.9, 4.2, 0), -30, "smile")
    for t, u in ((0, 0), (T - .26, 0), (T - .10, -.4), (T, .55), (T + .10, 1), (T + .5, .9), (3, .8)): A.zero(m); m.torso.rotation_euler = RD(2 + 6 * max(0, u), 0, -14 * u); m.head.rotation_euler = RD(-2, 0, -10); A.upd(); hand(m, "L", loc(m, -.95, -.6, 2.7).lerp(V(.55, .55, 5.05), sm(u * 1.6 + .5) if u < .5 else 1) if u < .8 else V(-1.75, .05, 4.75), (-.9, -.2, .2), (0, -.2, 1), "flat"); hand(m, "R", loc(m, 1.15, -.6, 2.6), (0, -.6, .3)); s.pose(m, t)
    for t, u in ((0, 0), (T, 0), (T + .10, 1), (T + .35, .3), (3, .5)): A.zero(f); f.torso.rotation_euler = RD(-6, -7 * u, 0); f.head.rotation_euler = RD(2, -8 * u, -6); A.upd(); [hand(f, q, loc(f, x * (1.1 + .25 * u), -.45, 1.75 + 1.3 * u), (x * .3, -.5, .7)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    P0 = [None]
    def go(t):
        A.upd(); q = f.head.matrix_world @ V(0, 0, 1.52); u = max(0, t - T); g.location = V(q.x, q.y, q.z) + V(-4.2 * u, -2.6 * u, 2.6 * u - 5.5 * u * u); g.rotation_euler = RD(90 * u, -420 * u, 160 * u); b.location = m.props["handR"].matrix_world.translation + V(.05, -.10, -1.45); b.rotation_euler = RD(0, 0, -20)
    s.hooks.append(go); talk(s, m, "shouting", "1609"); s.face(f, -9, "terrified"); s.face(f, T, "squint"); s.face(f, T + .18, "terrified_shout"); s.face(f, T + .7, "terrified"); s.face(c, -9, "smile"); s.face(c, T + .2, "shocked"); eye = (.2, -8, 4.2); s.light(eye, (.2, 1, 3.5)); s.camk(0, (.15, -8.6, 4.1), (.05, 1, 3.4), 31); s.camk(T, (.15, -8.2, 4.1), (.0, 1, 3.4), 31); s.camk(T + .14, (.1, -7.6, 4.2), (-.12, 1, 3.55), 31); s.camk(2.2, (.05, -7.3, 4.2), (-.12, 1, 3.6), 31)
def i3(s):      # everybody sees it
    f, m, g, b = end_(s, 0); g.location = (0, 0, -60); [f_.head.__setattr__("rotation_euler", RD(-6, 0, 0)) for f_ in crowd(((-3.9, 6.6, 34), (3.6, 6.2, -34)), "flat")]
    c = CK.make("crush"); A.place(c, dict(pos=(-3.0, 4.2, 0), rot=24, seated=False)); A.zero(c); A.upd(); [hand(c, q, loc(c, x * .42, -.92, 2.80), (-x * .4, -.2, .9)) for q, x in (("R", 1), ("L", -1))]; s.pose(c, 0)
    for i in range(8): t = i * .16; k = (-1) ** i; A.zero(m); m.torso.rotation_euler = RD(3, 0, -4); m.head.rotation_euler = RD(-3, 4 * k, -6); A.upd(); hand(m, "L", loc(m, -1.05, -1.05, 4.05 + .07 * k), (-.8, .1, .4), (0, 0, 1), "flat"); hand(m, "R", loc(m, 1.15, -.6, 2.6), (0, -.6, .3)); s.pose(m, t); A.zero(f); f.torso.rotation_euler.x = rad(4); f.head.rotation_euler = RD(4, 0, -4); A.upd(); [hand(f, q, loc(f, x * 1.1, -.3, 1.72), (0, -.3, -1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(b, "location", m.props["handR"].matrix_world.translation + V(.05, -.10, -1.45)))); talk(s, m, "shouting", "1609"); s.face(f, -9, "terrified"); s.face(f, .35, "dead"); s.face(c, -9, "shocked"); eye = (.1, -7, 4.2); s.light(eye, (0, 1, 3.7)); s.camk(0, (.10, -8.2, 4.2), (-.05, 1, 3.45), 30); s.camk(.18, (.0, -7.8, 4.25), (-.12, 1, 3.55), 30); s.camk(1.2, (-.05, -7.4, 4.25), (-.14, 1, 3.60), 30)


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "hall" for k in ALL}; KIND.update({k: "kitchen" for k in ("a1", "a2", "b1", "b2", "b3")}, e2="bath", e3="bath")
SHOW = {"a1": ["sh"], "f3": ["calc_t"]}
if os.path.exists(HERE + "/words16.json"): W.update(json.load(open(HERE + "/words16.json", encoding="utf-8")))
