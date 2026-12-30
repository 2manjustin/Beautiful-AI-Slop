"""Episode 12 of the series, Four Monsters, Zero Sleep, second script (cramming all night, approved December 27, 2026): every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../../studio/scenes/library"))
from moves import *
from gestures import play, strike
import base, cast_new, places_school as PS
_place = base.place
SK.MOOD["nite"] = dict(SK.MOOD["night"], gain=.27, tint=(.72, .86, 1.25), down=.12, lan=.30, world=(.30, .34, .52), win=.4, rig=(500, 470, 420, (.90, .96, 1.10)))      # 2 AM: the room goes blue and dark, faces stay readable
SK.STREET["nite"] = "night"
def _p(kind):
    if kind == "nite": PL.night_windows(); return SK.restaurant(mood="nite", focus="booth4_leo")
    return SK.restaurant(mood="day", focus=dict(day="booth4_leo", dayf=(-5, -4.6))[kind]) if str(kind).startswith("day") else _place(kind)
base.place = _p
class Shot(base.Shot):
    def __init__(s, kind="room"):
        super().__init__(kind)
        if str(kind).startswith(("day", "nite")): s.kind = "room"
def seat(s, dx=0.): f = red(CK.make("leo")); A.place(f, s.S["marks"]["booth4_leo"]); f.root.location.x += dx; return f
NEON = "#39FF5A"


# ---------------------------------------------------------------- props
def can(name="can", crushed=0., seed=1, glow=.55):
    """energy drink can: neon green, violet lightning field, no brand; crushed 0..1 squeezes its waist and tilts the top"""
    g = SK.empty(name, (0, 0, 0)); g["prop"] = "can"; r = random.Random(seed); n = 28; P = [(0, 0), (.20, 0), (.245, .05), (.25, .12), (.25, .24), (.25, .36), (.25, .48), (.25, .60), (.25, .72), (.25, .84), (.21, .93), (.195, .95), (.18, .94), (0, .93)]; a0 = r.uniform(0, 6); H = 1 - .34 * crushed
    def pt(i, k):
        rr, z = P[k]; a = 2 * math.pi * i / n; w = math.exp(-((z - .48) / .20) ** 2) * crushed; rr *= 1 - w * (.42 + .22 * math.cos(2 * (a - a0))) ; q = .05 * crushed * math.sin(z * 26 + 3 * math.cos(a * 3 + a0)) * (0 < k < 12); return ((rr + q * .5) * math.cos(a) + .16 * w * math.cos(a0) + .12 * crushed * z * math.cos(a0), (rr + q * .5) * math.sin(a) + .16 * w * math.sin(a0), z * H + .05 * crushed * z * math.cos(a - a0))
    def part(nm, k0, k1, m): vs = [pt(i, k) for k in range(k0, k1 + 1) for i in range(n)]; F = [((k * n + i), (k * n + (i + 1) % n), ((k + 1) * n + (i + 1) % n), ((k + 1) * n + i)) for k in range(k1 - k0) for i in range(n)]; o = SK._mesh(f"{name}_{nm}", vs, F, m, g); [setattr(p, "use_smooth", True) for p in o.data.polygons]
    st = FS.pmat("s25_alu", "#B4BAC2", .45, .15, metallic=.3); ne = own("s25_neon" + str(glow), NEON, glow, NEON); dk = FS.pmat("s25_dark2", "#3B1F86", .35, .4); part("a", 0, 3, st); part("b", 3, 4, ne); part("c", 4, 7, dk); part("d", 7, 9, ne); part("e", 9, 13, st)
    if crushed < .3: SK.block(name + "_tab", (.10, .16, .02), (0, -.03, .955 * H), st, g, .008); E.cyl(name + "_hole", .055, .012, (0, -.10, .945 * H), FS.pmat("s25_hole", "#15161A", .6, 0), g, seg=14)
    if not crushed:
        for x0 in (0, math.pi):      # a green flash on the dark field
            for j, (dx, z, a) in enumerate(((.03, .52, 24), (-.03, .42, 24), (.0, .47, -62))): o = SK.block(name + "_z", (.05, .012, .17), (0, 0, 0), ne, g, .004); c = -math.pi / 2 + x0; o.location = (.256 * math.cos(c) + dx * (1 if x0 == 0 else -1), .256 * math.sin(c), z); o.rotation_euler = (0, rad(a), 0)
    return g
def arc(name, R_, w=.05, span=70, col="#2FA8FF"):
    """one Wi-Fi wave: part of a ring that opens towards +x"""
    m = own("s25_wifi", col, 1.3, col); g = SK.empty(name, (0, 0, 0)); PA.tube(name + "_t", [(R_ * math.cos(rad(a)), 0, R_ * math.sin(rad(a))) for a in np.linspace(-span, span, 25)], [w] * 25, m, g, 60, 10); return g
def router(at_, rot=0):
    g = SK.empty("router", at_); g.rotation_euler.z = rad(rot); d = FS.pmat("e11_dark", "#33363D", .4, .2); SK.block("rt_b", (1.0, .62, .24), (0, 0, .12), d, g, .05); [SK.block("rt_a", (.07, .05, .85), (x, .22, .62), d, g, .02) for x in (-.40, 0, .40)]; [E.sphere("rt_l", .045, (x, -.315, .13), own("s25_led", "#2FA8FF", 1.4, "#2FA8FF"), g, seg=12) for x in (-.3, -.15, 0, .15)]; return g
def waves(s, src, dst, n=5, per=.55, R0=.30, R1=1.0):
    """blue waves run from the router into his eyes"""
    O = [arc(f"wf{i}", 1.0, .055) for i in range(n)]
    def go(t):
        a, b = src(t), dst(t); d = b - a; yaw = math.atan2(d.y, d.x); tilt = math.atan2(d.z, d.xy.length)
        for i, o in enumerate(O): u = (t / per + i / n) % 1; k = mix(R0, R1, math.sin(math.pi * min(1, u * 1.15)) * .8 + .2) * (1 - .75 * max(0, u - .75) / .25); o.location = a + d * u - d.normalized() * k * .9; o.scale = (k,) * 3; o.rotation_euler = (0, -tilt, yaw)
    s.hooks.append(go)
def buzz(s, f, t0=0, t1=99, amp=.045, seed=1):
    """he trembles: head, torso and place change with every picture"""
    r = random.Random(seed); Q = [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)) for _ in range(199)]
    def go(t):
        if t0 <= t < t1:
            a = Q[round(t * 30) % 199]      # one position for the whole picture: its two moments lie a quarter picture beside it, int() put them in different positions (doubled face)
            f.root.location = f.root.location + V(a[0], a[1] * .4, 0) * amp; f.head.rotation_euler.y += a[2] * amp * 1.2; f.torso.rotation_euler.y += a[1] * amp * .5
    s.hooks.append(go)
def clear_way(dy=1.8):
    """the laid table in the middle of the dining room goes back by dy, its front chair away: the figures ran and stood inside it (c1, f1, f2)"""
    hide("chair_s")
    for n in ("chair", "chair_e", "table_table3", "laid_table3"):
        o = bpy.data.objects.get(n)
        if o and o.parent is None: o.location.y += dy
    A.upd()
def fridge(at_, rot=0):
    """drinks fridge with an open front, the cans glow"""
    g = SK.empty("fridge", at_); g.rotation_euler.z = rad(rot); w = FS.pmat("s25_fr", "#E8ECEF", .35, .3); r_ = FS.pmat("s12_red", "#D3141C", .35, .3); [SK.block("fr_s", a, b, w, g, .04) for a, b in (((.16, 1.5, 5.6), (-1.25, 0, 2.8)), ((.16, 1.5, 5.6), (1.25, 0, 2.8)), ((2.6, .14, 5.6), (0, .72, 2.8)), ((2.6, 1.5, .5), (0, 0, .25)), ((2.6, 1.5, .16), (0, 0, 5.0)))]; SK.block("fr_t", (2.66, 1.56, .62), (0, 0, 5.40), r_, g, .06); SK.block("fr_l", (2.3, .05, .08), (0, -.55, 4.88), own("s25_white", "#EAF6FF", 1.6, "#EAF6FF"), g, .01)
    C = [can("cf", 0, 1, .55)]
    for j, z in enumerate((.52, 1.65, 2.78, 3.91)):
        z > .6 and SK.block("fr_p", (2.36, 1.2, .06), (0, .05, z - .03), FS.pmat("kit_steel", "#B9BBC0", .25, .2, metallic=.8), g, .01)
        for i in range(4): o = clone(C[0], (0, 0, 0)); o.parent = g; o.matrix_parent_inverse = Matrix(); o.location = (-.84 + i * .56, -.18, z); o.scale = (.95,) * 3; o.name = f"cf_{j}{i}"
    C[0].location = (0, 0, -60); return g
def clock(at_, rot=0, w=1.5):
    g = SK.empty("clk", at_); g.rotation_euler.z = rad(rot); SK.block("two_b", (w + .16, .30, w * .44 + .16), (0, .16, w * .22 + .06), FS.pmat("e11_dark", "#33363D", .4, .2), g, .05); a = card("clk_a", w, w * .444, "two_a", g, 1.); b = card("clk_b2", w, w * .444, "two_b", g, .6); [setattr(o, "location", (0, 0, .06)) for o in (a, b)]; return g, lambda on: (setattr(a, "hide_render", not on), setattr(b, "hide_render", on))
def gmark(f):
    """the G key pressed into his forehead: the red outline of the key and the letter, skin in between"""
    g = SK.empty("gm", (0, -f.hd / 2 - .004, f.CH + f.hh * .60 + .165), f.head); m = FS.pmat("s25_imprint", "#D3262B", .8, .05); a_, r_ = .165, .05; Q = [(sx * (a_ - r_) + r_ * math.cos(a), sz * (a_ - r_) + r_ * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [math.radians(a0 + 30 * i) for i in range(4)]]; Q.append(Q[0])
    G_ = [(.082 * math.cos(math.radians(a)), .098 * math.sin(math.radians(a))) for a in range(48, 361, 12)] + [(.082, 0), (.020, 0)]; PA.tube("gm_g", [(x, 0, z) for x, z in G_], [.021] * len(G_), m, g, 72, 8); g.scale = (1.15, .5, 1.15); return g
def glow(s, f, eye, e=60): return s.face_light(f, eye, e)
def rest(f, q):
    k = 1 if q == "R" else -1; p = f.root.matrix_world @ V(k * .95, -.75, 0); hand(f, q, V(p.x, p.y, TZ + .20), tuple(f.root.matrix_world.to_3x3() @ V(-k * .2, -1, 0)), (0, 0, 1), "flat")
def guide(pic_="cover", th=.42, w=1.5, pics=()):
    """the study guide: a brick of paper with coloured tabs; its top faces up, its text reads from -y. returns g, setp"""
    g = SK.empty("gd", (0, 0, 0)); h = w / 1.5; pg = FS.pmat("s25_pg", "#F3EFE0", .9, 0); r = random.Random(3); n = max(1, round(th / .035))
    for i in range(n): SK.block("gd_p", (w - .05 + r.uniform(-.02, .02), h - .05 + r.uniform(-.02, .02), .036), (r.uniform(-.012, .012), r.uniform(-.012, .012), .018 + i * th / n), pg, g, .004)
    for i in range(8): SK.block("gd_t", (.14, .10, .012), (w / 2 + .03, -h * .38 + i * h * .105, th * (.15 + .1 * i)), FS.pmat("s25_t" + str(i % 4), ("#E11D2A", "#22B45A", "#2F7BFF", "#FFB400")[i % 4], .6, .1), g, .004)
    O = {}
    for i, p in enumerate((pic_, *pics)): z = th + .012; O[p] = SK._mesh(f"gd_{p}", [(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)], [(0, 1, 2, 3)], K.pic(SCR % p, .80, .5), g, None, [(0, 0), (1, 0), (1, 1), (0, 1)])
    def setp(k): [setattr(o, "hide_render", q != k) for q, o in O.items()]
    setp(pic_); return g, setp
def marker():
    g = SK.empty("mk", (0, 0, 0)); y = own("s25_y", "#FFF021", .35, "#FFF021"); E.cyl("mk_b", .15, .90, (0, 0, .62), y, g, seg=20); E.cyl("mk_c", .11, .14, (0, 0, .12), FS.pmat("s25_mk", "#22252B", .5, .1), g, seg=20); SK.block("mk_t", (.09, .05, .10), (0, 0, .0), y, g, .01); return g
def smears(f):      # highlighter on his face
    y = own("s25_y2", "#FFF021", .25, "#FFF021"); [setattr(SK.block("sm", (w, .012, .085), (x, -f.hd / 2 - .012, f.CH + f.hh * z), y, f.head, .004), "rotation_euler", RD(0, a, 0)) for x, z, w, a in ((-.36, .30, .30, 12), (.40, .24, .26, -16), (.22, .80, .42, 6))]
def cans4(P, crushed=0., s_=1.15):
    C = [can(f"c{i}", crushed if not isinstance(crushed, tuple) else crushed[i], i + 2) for i in range(len(P))]
    for i, (o, p) in enumerate(zip(C, P)): o.location = p; o.rotation_euler.z = i * 1.3; o.scale = (s_,) * 3
    return C


# ---------------------------------------------------------------- hook
def a1(s):      # first picture: 2:00 AM, he fights with the study guide that is still wrapped in plastic; it rips, scraps and pages fly, the brick slams on the table
    f = seat(s); R_ = .98; T = R_ + .30; g, sp = guide("coverw", .42, 1.62, ("cover",)); c, on = clock((.12, -1.02, TZ), 0, .80); s.hooks.append(lambda t: on((t % .5) < .36)); C = [can("c0", .62, 2), can("c1", .5, 3)]; P = [(-1.38, -.35, 0, 0), (-1.05, .30, 0, 62)]
    for o, (x, y, tilt, yaw) in zip(C, P): o.scale = (.95,) * 3; o.rotation_euler = RD(tilt, 0, yaw)
    tug = lambda t: math.sin(t * 2 * math.pi * 3.2) * (.5 + .5 * min(1, t / R_)); X0, Y0, Z0 = .10, -.12, TZ + 1.32
    def pose(t, dx, dz, w, tilt, nod):      # both hands hold the brick at its edges, w = how far they are from its middle
        A.zero(f); f.torso.rotation_euler = RD(8, tilt * .5, 0); f.head.rotation_euler = RD(nod, -tilt, -tilt * .6); A.upd(); hand(f, "R", V(X0 + dx + w, Y0 - .10, Z0 + dz + .02 * tilt), (-.85, -.35, .25), (-.2, -.6, .8)); hand(f, "L", V(X0 + dx - w, Y0 - .10, Z0 + dz - .02 * tilt), (.85, -.35, .25), (.2, -.6, .8)); s.pose(f, t)
    for i in range(9): t = i * R_ / 8; k = (1, -1)[i % 2] * (.6 + .05 * i); pose(t, .05 * k, .05 * k, .95 + .03 * (i % 2), 7 * k, 4)
    pose(R_ + .06, 0, .22, 1.62, 0, -6)
    play(s, f, [(T + .10, "recoil"), (T + .42, "hair", dict(tilt=5)), (T + .80, "hair", dict(tilt=-5))])
    def brick(t):
        sp("coverw" if t < R_ else "cover")
        if t < R_: q = tug(t); g.location = V(X0 + .035 * q, Y0 + .20, Z0 + .03 * q - .54); g.rotation_euler = RD(90, 5 * q, 0)
        else: u = min(1, (t - R_) / (T - R_)); h = max(0, t - T); z = mix(Z0 - .54, TZ, u * u) + .55 * math.sin(math.pi * u) * .5 + (.10 * abs(math.sin(h * 20)) * math.exp(-h * 9) if h else 0); g.location = V(X0 + .02, mix(Y0 + .20, -.20, u), z); g.rotation_euler = RD(mix(90, 0, u * u), 0, 4 * u)
        [setattr(o, "location", V(p[0], p[1], TZ + (.26 * abs(math.sin((t - T) * 13 + i)) * math.exp(-(t - T) * 6) if t > T else 0))) for i, (o, p) in enumerate(zip(C, P))]
    s.hooks.append(brick); r = random.Random(8); pl = FS.pmat("s25_plastic", "#DCEBFA", .08, .9); pg = FS.pmat("s25_pg", "#F3EFE0", .9, 0); D = []
    for i in range(34):      # scraps of plastic and loose pages
        page = i % 3 == 0; w, h = (.34, .44) if page else (r.uniform(.12, .34), r.uniform(.16, .46)); n = 4; vs = [(w * (x / n - .5) * (1 if page else 1 - .25 * ((y + i) % 2)), .05 * math.sin(x * 1.7 + y + i) * (.6 if page else 1.4), h * (y / n - .5)) for y in range(n + 1) for x in range(n + 1)]; o = SK._mesh(f"scrap{i}", vs, [(y * 5 + x, y * 5 + x + 1, y * 5 + x + 6, y * 5 + x + 5) for y in range(n) for x in range(n)], pg if page else pl, None)
        a = r.uniform(0, 6.28); D.append((o, V((1 if math.cos(a) > 0 else -1) * r.uniform(1.0, 3.4), r.uniform(-1.3, .1), r.uniform(.6, 3.2)), (r.uniform(-400, 400), r.uniform(-400, 400), r.uniform(-300, 300)), r.uniform(-.5, .5), r.uniform(-.3, .3)))
    def fly(t):
        u = t - R_
        for o, v, w, x, z in D:
            if u <= 0: o.location = V(0, 0, -60); continue
            q = (1 - math.exp(-2.2 * u)) / 2.2; o.location = V(X0 + x + v.x * q, Y0 - .30 + v.y * q, max(TZ + .03, Z0 + z + v.z * q - 1.5 * u * u)); o.rotation_euler = RD(*(k * q for k in w))
    s.hooks.append(fly); s.face(f, -9, "red_unhinged"); s.face(f, .55, "red_terrified", "EE"); s.face(f, R_ + .02, "red_terrified", "OH"); s.face(f, T + .45, "red_terrified", None, (0, -4)); eye = (.2, -6, 4.2); s.light(eye, (.15, 1, 3.4), [(.15, 1.7, 3.9), (.10, -.4, 2.9)]); s.camk(0, (.30, -5.5, 3.75), (.13, .6, 3.05), 42); s.camk(R_, (.28, -5.0, 3.75), (.13, .6, 3.08), 42); s.camk(R_ + .16, (.25, -5.7, 3.85), (.13, .6, 3.08), 42); s.camk(2.4, (.2, -5.3, 3.85), (.13, .6, 3.10), 42)
def a2(s):      # alone in the dark, lit by the laptop
    f = seat(s); T = s.b.get("hit", .30); g, sp = lap("starta", at_=(-.62, -.55, TZ), rot=150, open=112); cans4([(1.35, .10, TZ), (1.62, -.45, TZ)], .6); buzz(s, f, T, 99, .03)
    play(s, f, [(0, "slump", dict(nod=-20)), (T + .10, "recoil"), (T + .55, "table", dict(tilt=-3)), (1.15, "lean", dict(tilt=4, look=-8))])
    s.face(f, -9, "red_dazed"); s.face(f, T, "red_terrified"); eye = (.2, -6, 4.2); s.light(eye, (.15, 1, 3.4), [(.15, 1.7, 3.9)]); s.camk(0, (.35, -5.6, 4.2), (.18, .9, 3.45), 40); s.camk(T, (.3, -5.2, 4.1), (.18, .9, 3.48), 40); s.camk(T + .12, (.2, -4.9, 4.0), (.15, 1.1, 3.66), 42); s.camk(1.5, (.2, -3.7, 4.0), (.15, 1.1, 3.72), 42)
# ---------------------------------------------------------------- stakes
def b1(s):      # everyone else is asleep
    f = seat(s); p = K.get("phone", id="ph", picture=SCR % "sleep8"); p.scale = (1.75,) * 3
    for t, z in ((0, .0), (1.8, .05), (3, .06)): A.zero(f); f.torso.rotation_euler.x = rad(4); f.head.rotation_euler = RD(12, 0, -4); A.upd(); hand(f, "R", V(.80, .50, 2.20 + z), (-.5, -.2, .8), (.8, -.2, .2)); hand(f, "L", loc(f, -.95, -1.05, 2.0), (0, -1, 0)); s.pose(f, t)
    s.hooks.append(lambda t: (setattr(p, "location", V(.16, .20, 1.74 + .05 * sm(t / 1.8))), setattr(p, "rotation_euler", RD(-6, 0, -3)))); s.face(f, -9, "red_sad", None, (0, -2)); eye = (.2, -5, 4); s.light(eye, (.15, 1.2, 3.4), [(.15, 1.9, 3.9)]); s.camk(0, (.25, -3.9, 4.0), (.15, 1, 3.22), 44); s.camk(.70, (.25, -3.7, 3.95), (.15, 1, 3.20), 44); s.camk(.86, (.23, -1.95, 2.66), (.16, .20, 2.48), 40); s.camk(2.2, (.22, -1.65, 2.62), (.16, .20, 2.46), 40)
def b2(s):      # four empty cans in a row in front of him, he adds the last one
    f = seat(s); C = cans4([(-.95, -.42, TZ), (-.25, -.50, TZ), (.45, -.50, TZ), (1.15, -.42, TZ)], (0., 0., 0., 0.), 1.05); T = .40; buzz(s, f, T + .1, 99, .035); q = C[3]
    for t, k in ((0, 0), (.10, 0), (T, 1), (T + .25, 1), (T + .45, 2), (3, 2)): A.zero(f); f.torso.rotation_euler = RD(5, 0, 0); f.head.rotation_euler = RD(2, 5 * (k == 2), 4); A.upd(); hand(f, "R", (V(1.55, .55, 3.05), V(1.62, -.25, TZ + .62), V(1.35, .85, TZ + .22))[k], (-.8, -.6, 0), (0, 0, 1)); rest(f, "L"); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(q, "location", f.props["handR"].matrix_world.translation + V(-.46, -.17, -.62) if t < T else V(1.15, -.42, TZ)))); s.face(f, -9, "red_manic"); [s.face(f, T + .3 + .22 * i, "red_manic", None, (0, 0), (0, .55)[i % 2]) for i in range(7)]
    eye = (.2, -6, 4.2); s.light(eye, (.15, 1, 3.4), [(.15, 1.7, 3.9)]); s.camk(0, (-1.5, -4.6, 2.45), (.15, .9, 3.25), 42); s.camk(2.2, (-.6, -4.3, 2.40), (.12, .9, 3.30), 42)
def b3(s):      # he sees it
    f = seat(s); T = s.b.get("hit", .35); r_ = router((-1.30, -.35, TZ), 30); r_.scale = (1.25,) * 3; buzz(s, f, 0, 99, .03)
    play(s, f, [(0, "table", dict(look=-14)), (T + .10, "recoil", dict(look=-16)), (T + .60, "fists", dict(tilt=5, look=-14)), (T + 1.0, "fists", dict(tilt=-5, look=-10)), (T + 1.3, "lean", dict(look=-14))])
    waves(s, lambda t: V(-1.25, -.30, TZ + 1.1), lambda t: V(-.66, .8, 4.02), 6, .60, .24, .62); s.face(f, -9, "red_terrified"); s.face(f, T, "red_unhinged"); eye = (.2, -6, 4.2); s.light(eye, (.0, 1, 3.4), [(.15, 1.7, 3.9)]); s.camk(0, (.30, -5.4, 4.0), (-.18, .9, 3.35), 40); s.camk(T, (.28, -5.0, 4.0), (-.18, .9, 3.38), 40); s.camk(T + .12, (.22, -4.4, 4.0), (-.16, 1.0, 3.45), 40); s.camk(1.6, (.2, -4.1, 4.0), (-.16, 1.0, 3.45), 40)
# ---------------------------------------------------------------- the study guide
def c1(s):      # it lands on the table
    T = s.b.get("slam", .22); g, _ = guide("cover", .55, 1.75); c = cans4([(-1.22, .05, TZ), (1.46, 0, TZ)], 0., 1.); f = seat(s); play(s, f, [(0, "lean", dict(nod=8)), (T, "lean", dict(nod=8)), (T + .13, "recoil", dict(amount=1.3)), (.80, "recoil", dict(tilt=4)), (1.15, "hair", dict(tilt=-4, nod=8))]); s.face(f, -9, "red_uhoh", None, (0, -3)); s.face(f, T + .02, "red_terrified", "OH"); s.face(f, .85, "red_terrified", None, (0, -5)); s.hooks.append(lambda t: (setattr(g, "location", V(.12, -.25, TZ + 2.2 * (1 - min(1, t / T) ** 2) + (.10 * abs(math.sin((t - T) * 20)) * math.exp(-(t - T) * 9) if t > T else 0))), setattr(g, "rotation_euler", RD(0, 0, 4)), [setattr(o, "location", V(o.location.x, o.location.y, TZ + (.22 * abs(math.sin((t - T) * 14 + i)) * math.exp(-(t - T) * 6) if t > T else 0))) for i, o in enumerate(c)]))
    r = random.Random(4); m = FS.pmat("s25_dust", "#E9DCC2", .9, 0); D = [(E.sphere("dust", r.uniform(.010, .026), (0, 0, -60), m, None, seg=10), r.uniform(0, 6.28), r.uniform(.8, 1.6)) for _ in range(20)]; s.hooks.append(lambda t: [setattr(o, "location", V(.12 + math.cos(a) * (.9 + v * (t - T)), -.25 + math.sin(a) * (.6 + v * (t - T)), TZ + .06 + .6 * v * (t - T) - 1.6 * (t - T) ** 2) if 0 < t - T < .45 else V(0, 0, -60)) for o, a, v in D])
    eye = (.3, -6, 5.0); s.light(eye, (.1, .8, 3.0), [(.1, -.4, 2.5), (.15, 1.7, 3.9)]); s.camk(0, (.35, -6.0, 5.7), (.12, .45, 2.70), 40); s.camk(T, (.3, -5.8, 5.6), (.12, .45, 2.70), 40); s.camk(2, (.2, -5.4, 5.5), (.12, .45, 2.72), 40)
def c2(s):      # taller than he is
    f = seat(s); G_ = []; r = random.Random(6)
    for i in range(5): g, _ = guide("cover", .42, 1.30); g.location = (-1.0 + r.uniform(-.05, .05), -.05, TZ + i * .44); g.rotation_euler.z = rad(r.uniform(-9, 9)); G_.append(g)
    play(s, f, [(0, "table", dict(look=-30)), (.35, "table", dict(nod=-6, look=-28)), (.80, "recoil", dict(look=-28, nod=-14)), (1.15, "shrug", dict(look=0, tilt=4, L="table"))])
    s.face(f, -9, "red_uhoh", None, (-4, 0)); s.face(f, .55, "red_terrified", None, (-3, 3)); s.face(f, .95, "red_terrified"); eye = (.2, -6, 4); s.light(eye, (0, 1, 3.5), [(.15, 1.7, 3.9)]); s.camk(0, (3.0, -3.9, 2.4), (-.15, .7, 3.05), 44); s.camk(1.3, (2.5, -4.1, 3.5), (-.10, .8, 3.45), 44)
def c3(s):      # machine speed
    f = seat(s); g, sp = guide("page0", .42, 1.75, pics=("page1", "page2")); g.location = (.12, -.45, TZ); k = marker(); buzz(s, f, 0, 99, .02)
    for i in range(40): t = i * .06; a = (1, -1)[i % 2]; A.zero(f); f.torso.rotation_euler = RD(15, 0, 3 * a); f.head.rotation_euler = RD(6, 0, 3 * a); A.upd(); hand(f, "R", V(.72 + .42 * a, .05 - .30 * min(1, t), TZ + 1.05), (-.3, -.8, -.2), (0, -.2, 1)); hand(f, "L", V(-.92, .25, TZ + .62), (.2, -1, 0), (0, 0, 1), "flat"); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(k, "location", f.props["handR"].matrix_world.translation + V(-.40, -.66, -.62)), setattr(k, "rotation_euler", RD(-14, 30, 0)), setattr(k, "scale", (1.15,) * 3), sp("page0" if t < .16 else "page1" if t < .42 else "page2"))); s.face(f, -9, "red_manic"); eye = (.2, -6, 4.6); s.light(eye, (.1, .8, 3.2), [(.15, 1.6, 3.9)]); s.camk(0, (.3, -4.6, 5.0), (.12, .6, 3.02), 40); s.camk(1.0, (.2, -3.9, 4.9), (.12, .6, 3.04), 40)
def c4(s):      # everything
    f = seat(s); smears(f); g, sp = guide("page2", .10, 1.75); g.rotation_euler = RD(74, 0, 0); k = marker()
    for t, u in ((0, 0), (.14, 1.06), (.26, 1), (2, 1)): A.zero(f); f.torso.rotation_euler.x = rad(4 - 6 * u); f.head.rotation_euler = RD(0, 0, 0); A.upd(); hand(f, "L", V(-.92, .35, TZ + .30 + .72 * u), (.2, -.8, .5), (0, -.3, 1)); hand(f, "R", V(1.22, .35, TZ + .30 + .72 * u), (-.2, -.8, .5), (0, -.3, 1)); s.pose(f, t)
    s.hooks.append(lambda t: (setattr(g, "location", V(.15, -.15, TZ + .28 + .72 * min(1, t / .14))), setattr(k, "location", V(1.25, -.55, TZ + .12)), setattr(k, "rotation_euler", RD(90, 0, 60)))); s.face(f, -9, "red_huge_joy"); s.face(f, .5, "red_unhinged"); eye = (.2, -6, 4.2); s.light(eye, (.1, .8, 3.4), [(.15, 1.6, 3.9)]); s.camk(0, (.25, -5.2, 4.2), (.15, .9, 3.35), 42); s.camk(1.2, (.2, -4.4, 4.1), (.15, .9, 3.40), 42)
# ---------------------------------------------------------------- the friend
def d1(s):      # types, hopeful
    f = seat(s); p = K.get("phone", id="ph", picture=SCR % "chat0"); p.scale = (1.35,) * 3
    for i in range(16): t = i * .11; a = (1, -1)[i % 2]; A.zero(f); f.torso.rotation_euler.x = rad(7); f.head.rotation_euler = RD(8, 0, 0); A.upd(); hand(f, "R", V(.72, .45, 2.45 + .03 * a), (-.6, -.5, .5), (.3, -.3, .9)); hand(f, "L", V(-.42, .45, 2.45 - .03 * a), (.6, -.5, .5), (-.3, -.3, .9)); s.pose(f, t)
    s.hooks.append(lambda t: (setattr(p, "location", V(.15, .28, 2.02)), setattr(p, "rotation_euler", RD(-24, 0, 180)))); s.face(f, -9, "red_uhoh", None, (0, -3)); s.face(f, .5, "red_grin", None, (0, -3)); eye = (.2, -5, 4); s.light(eye, (.15, 1.2, 3.5), [(.15, 1.8, 3.9)]); s.camk(0, (2.7, -3.6, 4.4), (.10, 1, 3.30), 42); s.camk(1.6, (2.3, -3.2, 4.3), (.10, 1, 3.38), 42)
def chat_(s, a, b=None, T=9):      # the phone stands at the left, Leo hangs over it at the right
    f = seat(s, .62); gd, _ = guide("cover", .62, 1.35); gd.location = (-.50, -.55, TZ); P = [K.get("phone", id=f"ph{i}", picture=SCR % q) for i, q in enumerate((a, b) if b else (a,))]
    for p in P: p.scale = (1.80,) * 3; p.rotation_euler = RD(-6, 0, 7); p.location = (-.52, -.62, TZ + .66)
    if b: s.hooks.append(lambda t: [setattr(p, "location", V(-.52, -.62, TZ + .66 if (i == 1) == (t >= T) else -60)) for i, p in enumerate(P)])
    eye = (.2, -6, 4.0); s.light(eye, (.15, .8, 3.2), [(-.5, -.7, 2.9), (.75, 1.6, 3.9)]); return f
def d2(s):      # he stares at the phone: please, please
    T = s.b.get("dots", 1.) + .25; f = chat_(s, "chat0", "chat1", T); play(s, f, [(0, "table", dict(look=-10)), (.45, "fists", dict(look=-14, tilt=-4)), (.85, "fists", dict(look=-14, tilt=4)), (T - .05, "table", dict(look=-12)), (T + .15, "lean", dict(look=-16, tilt=-6)), (T + .75, "lean", dict(look=-14, tilt=3))]); s.face(f, -9, "red_grin", None, (-4, -3)); s.face(f, .9, "red_uhoh", None, (-4, -3)); s.face(f, T + .08, "red_grin", None, (-4, -3)); s.camk(0, (.3, -5.8, 3.9), (.14, .5, 3.10), 40); s.camk(2.1, (.25, -5.2, 3.85), (.14, .5, 3.10), 40)
def d3(s): f = chat_(s, "chat2"); play(s, f, [(0, "lean", dict(look=-14)), (.12, "lean", dict(look=-14)), (.32, "recoil", dict(look=-12)), (.62, "shrug", dict(look=-8, tilt=5))]); s.face(f, -9, "red_grin", None, (-4, -3)); s.face(f, .16, "red_terrified", "OH", (-4, -3)); s.camk(0, (.25, -5.2, 3.85), (.14, .5, 3.10), 40); s.camk(1.2, (.22, -4.9, 3.8), (.14, .5, 3.10), 40)
def d4(s):      # dead stare
    f = seat(s); A.zero(f); f.torso.rotation_euler.x = rad(3); A.upd(); rest(f, "L"); rest(f, "R"); s.pose(f, 0); s.face(f, -9, "dead"); eye = (.2, -5, 4.1); s.light(eye, (.15, 1.4, 3.8), [(.15, 1.7, 3.9)]); s.camk(0, (.6, -10.5, 5.2), (.15, 1.5, 3.3), 34); s.camk(1.2, (.6, -9.9, 5.2), (.15, 1.5, 3.3), 34)
# ---------------------------------------------------------------- bargaining
def cheek(s, f, t, z=0, e=0): A.zero(f); f.torso.rotation_euler = RD(66, 0, 0); f.head.rotation_euler = RD(-58, 16 + z, 0); A.upd(); hand(f, "R", V(1.62, .35, TZ + .22), (-.1, -1, 0), (0, 0, 1), "flat"); hand(f, "L", V(-1.50, .95, TZ + .22), (.1, -1, 0), (0, 0, 1), "flat"); s.pose(f, t)
def nap(s, pic_, mood, d0, d1, lid=0.):
    f = seat(s, .22); cheek(s, f, 0); cheek(s, f, 3, 3); buzz(s, f, 0, 99, .008); p = K.get("phone", id="ph", picture=SCR % pic_); p.scale = (1.45,) * 3; p.location = (-.70, -.62, TZ + .02); p.rotation_euler = RD(-8, 0, 10); can("cz").location = (1.45, -.45, TZ)
    s.face(f, -9, mood, None, (-3, 0), lid); eye = (.2, -5, 3.6); s.light(eye, (0, .2, 2.7), [(.15, 0, 2.6)]); s.camk(0, (.35, d0 - .5, 3.5), (.10, .1, 2.66), 39); s.camk(2.2, (.30, d1 - .5, 3.45), (.10, .1, 2.68), 39); return f
def e1(s): f = nap(s, "al4", "red_dazed", -5.0, -4.4, .35); s.face(f, 1.1, "red_uhoh", None, (-4, 0))
def e4(s): nap(s, "al4", "red_dazed", -5.0, -4.4, .35); s.C = []; s.camk(0, (-.10, -3.6, 3.3), (-.58, -.50, 2.52), 42); s.camk(2, (-.16, -3.1, 3.2), (-.58, -.50, 2.52), 42)      # the phone, close: four hours
def e2(s): f = nap(s, "al3", "red_uhoh", -4.5, -4.3); s.C = []; s.camk(0, (.10, -4.1, 3.4), (-.18, -.1, 2.64), 39); s.camk(.55, (.10, -3.9, 3.4), (-.18, -.1, 2.64), 39); s.camk(.70, (.45, -3.0, 3.3), (.42, .1, 2.86), 40); s.camk(2, (.45, -2.7, 3.3), (.42, .1, 2.88), 40)
def e3(s): f = nap(s, "al2", "red_terrified", -4.1, -3.7); s.C = []; s.camk(0, (-.12, -3.1, 3.2), (-.56, -.50, 2.52), 42); s.camk(.32, (-.12, -3.0, 3.2), (-.56, -.50, 2.52), 42); s.camk(.46, (.62, -2.3, 3.2), (.62, .1, 2.94), 40); s.camk(2, (.62, -1.7, 3.15), (.62, .1, 2.96), 40)
# ---------------------------------------------------------------- morning: Mom is proud
def morning(s): 
    f = seat(s, 1.04); m = CK.make("mom"); A.place(m, s.S["marks"]["booth4_leo"]); m.root.location.x -= 1.26; g, _ = guide("page2", .30, 1.2); g.location = (1.0, -.45, TZ); return f, m
def f1(s):      # she slides in and folds her hands: so proud
    f, m = morning(s); T = s.b.get("pat", .55); buzz(s, f, 0, 99, .02); L0 = m.root.location.copy(); cans4([(-.25, -.95, TZ), (.22, -.85, TZ)], 0., .95)
    for t, x, k, y in ((0, -1.5, 0, 0), (.26, .06, 0, 6), (.36, 0, 0, 2), (T, 0, 1, 6), (T + .2, 0, 1, -4), (T + .5, 0, 1, 6), (T + .8, 0, 1, -2), (3, 0, 1, 4)): A.zero(m); m.root.location = L0 + V(x, 0, 0); m.torso.rotation_euler = RD(3, y * .5, 0); m.head.rotation_euler = RD(0, y, 24); A.upd(); [hand(m, q, loc(m, a * .62, -1.0, 2.2).lerp(loc(m, a * .30, -1.02, 2.88), k), (-a * .45, -.35, .8 * k + .1), (0, -1, .2) if k > .5 else (0, 0, 1)) for q, a in (("R", 1), ("L", -1))]; s.pose(m, t)
    for t, z in ((0, 0), (.22, 0), (.36, 20), (T + .4, 20), (T + .6, -4), (3, -4)): A.zero(f); f.torso.rotation_euler.x = rad(5); f.head.rotation_euler = RD(3, 0, -z); A.upd(); hand(f, "L", loc(f, -.42, -1.05, 2.25), (.4, -.8, 0)); rest(f, "R"); s.pose(f, t)
    talk(s, m, "smile", "2506"); s.face(f, -9, "red_unhinged"); s.face(f, .3, "red_terrified", None, (-5, 0)); s.face(f, T + .6, "red_uhoh"); eye = (.1, -6, 4.2); s.light(eye, (0, 1.2, 3.6), [(.9, 1.8, 3.9), (-.8, 1.8, 3.9)]); s.camk(0, (.34, -5.8, 4.3), (.08, 1.2, 3.72), 38); s.camk(1.6, (.20, -4.9, 4.2), (.08, 1.2, 3.76), 38)
def f2(s):
    f, m = morning(s); T = s.b.get("give", .2); p = K.get("plate", id="dish", food="bao", count=3); buzz(s, f, 0, 99, .03)
    for t, k in ((0, 0), (T, 0), (T + .2, 1.05), (T + .35, 1), (3, 1)): A.zero(m); m.torso.rotation_euler = RD(3 + 4 * k, 4, 0); m.head.rotation_euler = RD(0, 5, 24); A.upd(); rest(m, "L"); hand(m, "R", loc(m, .5, -1.0, 2.35).lerp(V(-.05, .42, 2.36), k), (.4, -.9, 0), (0, 0, 1)); s.pose(m, t)
    s.hooks.append(lambda t: (A.upd(), setattr(p, "location", m.props["handR"].matrix_world.translation + V(.34, -.82, -.30))))
    A.zero(f); f.torso.rotation_euler.x = rad(4); f.head.rotation_euler = RD(2, 4, 6); A.upd(); rest(f, "R"); hand(f, "L", loc(f, -.42, -1.05, 2.25), (.4, -.8, 0)); s.pose(f, 0)
    talk(s, m, "grin", "2506"); s.face(f, -9, "red_grin"); [s.face(f, .25 + .18 * i, "red_grin", None, (0, 0), (.6, 0)[i % 2]) for i in range(6)]; eye = (.1, -6, 4.2); s.light(eye, (0, 1.2, 3.6), [(.9, 1.8, 3.9), (-.8, 1.8, 3.9)]); s.camk(0, (.24, -4.9, 4.2), (.10, 1.2, 3.70), 35); s.camk(1.4, (.16, -4.3, 4.1), (.10, 1.2, 3.74), 35)
# ---------------------------------------------------------------- can number five
def g1(s):      # a fifth can out of the fridge; the can stays in front of him (it used to start behind his head and pass through his chest)
    f = red(CK.make("leo")); A.place(f, dict(pos=(-3.7, -5.3, 0), rot=16, seated=False)); fridge((-6.0, -4.5, 0), 14); T = s.b.get("crack", .6); c = can("five", 0, 1, .8); c.scale = (1.15,) * 3; buzz(s, f, T, 99, .03)
    for t, u in ((0, 0), (T - .30, .1), (T - .12, 1), (T + .1, 1), (2.6, 1)): A.zero(f); f.torso.rotation_euler = RD(6, 0, -22 * (1 - u)); f.head.rotation_euler = RD(2, 0, -34 * (1 - u)); A.upd(); hand(f, "R", loc(f, -.62, -1.62, 2.95).lerp(loc(f, .30, -1.12, 2.52), u), (-1, 0, .1) if u < .5 else (-.7, -.5, .1), (0, 0, 1)); hand(f, "L", loc(f, -1.30, -.35, 1.95).lerp(loc(f, -.42, -1.10, 2.62), u), (.7, -.4, .1), (0, 0, 1)); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(c, "location", f.props["handR"].matrix_world.translation + f.root.matrix_world.to_3x3() @ V(-.22, -.16, -.42)), setattr(c, "rotation_euler", RD(0, 0, 16))))
    fz = E.sphere("fizz", .034, (0, 0, -60), own("s25_fizz", "#F4FFF0", .5, "#F4FFF0"), None, seg=20); FZ = []; r = random.Random(3)
    for i in range(64): o = bpy.data.objects.new("fizz", fz.data); bpy.context.scene.collection.objects.link(o); q = r.uniform(.45, 1.25); o.scale = (q,) * 3; FZ.append((o, r.choice((-1, 1)) * r.uniform(.25, 1), r.uniform(-1, -.2), r.uniform(.5, 1.0), r.uniform(0, .45)))
    fz.location = (0, 0, -60)
    def fizz(t):
        for o, a, b, z, d in FZ: u = t - T - d; o.location = c.location + V(a * 1.5 * u, b * u, 1.0 + 1.9 * z * u - 5 * u * u) if 0 < u < .55 else V(0, 0, -60)
    s.hooks.append(fizz); s.face(f, -9, "exhausted"); s.face(f, T, "red_manic"); eye = (-4.2, -11.6, 3.9); s.light(eye, (-4.6, -5, 3.2), [(-3.7, -5.4, 3.9), (-6, -5, 3)]); s.camk(0, (-4.2, -11.6, 3.9), (-4.65, -5.0, 3.05), 35); s.camk(T, (-4.1, -11.2, 3.9), (-4.05, -5.0, 3.15), 37); s.camk(T + .15, (-4.0, -10.8, 3.9), (-3.85, -5.2, 3.15), 40); s.camk(2.4, (-4.0, -10.4, 3.9), (-3.85, -5.2, 3.15), 40)
def g2(s):      # chugs, then the heart races
    f = seat(s); T = s.b.get("spike", .55); c = can("five", 0, 1, .8); c.scale = (1.15,) * 3; buzz(s, f, T, 99, .085)
    for t, k in ((0, .6), (.10, 1), (T - .08, 1), (T + .06, 0), (3, 0)): A.zero(f); f.torso.rotation_euler.x = rad(4 - 8 * k); f.head.rotation_euler.x = rad(-18 * k); A.upd(); M = f.head.matrix_world; hand(f, "R", V(1.05, .70, 2.75).lerp(M @ V(1.16, -.76, .30), k), (-1, -.1, .2), (0, -.3, 1)); hand(f, "L", V(-.80, .80, 2.45), (.2, -.8, .4), (0, 0, 1)); s.pose(f, t)
    c.rotation_mode = "QUATERNION"
    def go(t):      # the can lies across his mouth, then he lowers it
        A.upd(); k = 1 - sm((t - T + .08) / .14); M = f.head.matrix_world; d = V(0, 0, 1).lerp(M.to_3x3() @ V(-.86, .10, -.44), k).normalized(); up = f.props["handR"].matrix_world.translation + V(-.50, -.46, -.46); c.location = up.lerp(M @ V(.10, -f.hd / 2 - .20, .16) - d * 1.06, k); c.rotation_quaternion = d.to_track_quat("Z", "Y")
    s.hooks.append(go)
    s.face(f, -9, "exhausted", "OH"); s.face(f, T, "red_unhinged"); s.face(f, T + .30, "red_terrified_shout"); s.face(f, T + .75, "red_unhinged"); eye = (.2, -5.6, 4.1); s.light(eye, (.15, 1.3, 3.6), [(.15, 1.7, 3.9)]); s.camk(0, (.35, -4.6, 4.0), (.18, 1.2, 3.55), 40); s.camk(T, (.3, -4.3, 4.0), (.18, 1.2, 3.6), 40); s.camk(T + .12, (.2, -2.9, 4.0), (.15, 1.5, 3.80), 42); s.camk(2.4, (.18, -2.5, 4.0), (.15, 1.5, 3.82), 42)
# ---------------------------------------------------------------- the exam
def h1(s):      # slides in under the pennant
    PS.sign("egg", "LEO", 1.45, 1.05, "#FFF6D8", "#8E1A1C", (1.80, 3.28, 4.55), 0, None, .6, "PAID IN RICE", "#C9A24B")      # the thing to find on a second look
    f = seat(s); L0 = f.root.location.copy(); g, sp = lap("starta", at_=(.15, .20, TZ), rot=180); buzz(s, f, 0, 99, .02)
    for t, x, l, y in ((0, -2.0, 4, 20), (.36, .22, 6, -14), (.52, -.05, 10, 6), (.62, 0, 9, 0)): A.zero(f); f.root.location = L0 + V(x, 0, .10 * (x < -1)); f.torso.rotation_euler = RD(l, y, 0); f.head.rotation_euler = RD(2, -y * .5, 0); A.upd(); [hand(f, q, loc(f, k * (1.2 if t < .4 else .62), -.9 if t < .4 else -1.15, 2.5 if t < .4 else 2.0), (0, -.9, .2)) for q, k in (("R", 1), ("L", -1))]; s.pose(f, t)
    f.home = L0; play(s, f, [(.82, "fists", dict(tilt=-3)), (1.02, "fists", dict(tilt=4, amount=.6)), (1.26, "lean")])
    s.face(f, -9, "red_manic"); s.face(f, .5, "red_locked_in"); eye = (.3, -6.6, 4.1); s.light(eye, (.1, 1.4, 3.7), [(.15, 1.8, 3.9)]); s.camk(0, (.4, -6.4, 4.0), (.05, 1.4, 3.65), 36); s.camk(1.8, (.3, -5.6, 4.0), (.12, 1.4, 3.65), 36)
def h2(s):      # the green button
    gone("div_rail"); g, sp = lap("starta", at_=(.15, .55, TZ), pics=("startb",)); T = s.b.get("click", .33); s.hooks.append(lambda t: sp("startb" if T <= t < T + .16 else "starta")); m = FS.pmat("s25_cur", "#FFFFFF", .5, .1); q = SK.empty("cur", (0, 0, 0)); d = FS.pmat("s25_curd", "#111111", .6, 0); P = [(0, 0), (0, -.34), (.085, -.27), (.145, -.40), (.20, -.375), (.145, -.245), (.25, -.24)]
    for k, (mt, y, e) in enumerate(((d, .004, 1.18), (m, 0, 1.))): cx, cz = .10, -.20; n = len(P); vs = [((x - cx) * e + cx, y, (z - cz) * e + cz) for x, z in P]; o = SK._mesh(f"cur_{k}", vs, [(0, 1, 2), (0, 2, 5), (0, 5, 6), (2, 3, 4), (2, 4, 5)], mt, q)
    lid = bpy.data.objects["lap_lid"]; q.parent = lid; q.matrix_parent_inverse = Matrix(); s.hooks.append(lambda t: (setattr(q, "location", V(.62, -.036, .20).lerp(V(.34, -.036, .38), sm(t / max(.05, T - .04)))), setattr(q, "scale", ((.82 if T - .02 <= t < T + .10 else 1.),) * 3)))
    eye = (.2, 5.0, 4.2); s.light(eye, (.15, .5, 2.6), [(.15, .5, 2.4)]); s.camk(0, (.30, 3.7, 3.35), (.15, .55, 2.48), 42); s.camk(T, (.22, 3.2, 3.15), (.15, .55, 2.48), 42); s.camk(T + .08, (.20, 2.9, 3.0), (.15, .55, 2.48), 42); s.camk(1.8, (.18, 2.75, 2.95), (.15, .55, 2.48), 42)
# ---------------------------------------------------------------- the crash
def i1(s):      # 59:59, his face changes over the screen
    f = seat(s); g, sp = lap("timer60", at_=(-.74, -.72, TZ), rot=16, open=100, pics=("timer",)); T = s.b.get("start", 1.2); s.hooks.append(lambda t: sp("timer60" if t < T else "timer"))
    for t, l in ((0, 8), (T, 9), (T + .3, 5), (T + .8, 14), (3, 15)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(-2, 0, -6); A.upd(); [hand(f, q, V(.15 + x * .95, 1.0, TZ + .24), (-x * .2, -1, 0), (0, 0, 1), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "red_locked_in"); s.face(f, T + .06, "red_uhoh"); s.face(f, T + .35, "exhausted", None, (0, 0), .3); s.face(f, T + .55, "exhausted", None, (0, 0), .65); eye = (.2, -6, 4.2); s.light(eye, (0, 1.0, 3.3), [(.15, 1.7, 3.9)]); s.camk(0, (.30, -5.3, 4.1), (-.24, .9, 3.28), 38); s.camk(T, (.25, -4.8, 4.1), (-.24, .9, 3.30), 38); s.camk(T + .30, (.24, -4.6, 4.1), (-.20, .9, 3.34), 38); s.camk(T + .48, (1.6, -2.4, 4.4), (.52, 1.1, 4.15), 40); s.camk(3.2, (1.6, -1.95, 4.4), (.52, 1.1, 4.18), 40)
def i2(s):      # the glow in all five cans runs out, and in his eyes too; the cans topple and shoot off the table at us
    f = seat(s); T = s.b.get("drain", .15); C = []; M_ = FS.pmat("s25_dead", "#3A463D", .6, .1); on = own("s25_neon0.55", NEON, .55, NEON); X = (-.68, -.29, .10, .49, .88)
    for i, x in enumerate(X):
        a, b = can(f"h{i}", 0, i), can(f"d{i}", 0, i)
        for o in b.children_recursive:
            if o.type == "MESH" and o.data.materials[0] == on: o.data.materials[0] = M_
        for o in (a, b): o.location = (x, -.45, TZ); o.scale = (.72,) * 3
        C.append((a, b, T + i * .11, x))
    def go(t):
        for i, (a, b, t0, x) in enumerate(C):
            off = t >= t0; a.location.z = -60 if off else TZ; k = min(1, max(0, (t - T - .78 - (0, .10, .04, .14, .07)[i]) / .24)); u = max(0, t - T - 1.02 - (0, .10, .04, .14, .07)[i]); y = -.45 - .30 * k - 1.0 * u - 5.0 * u * u; z = TZ + .26 * math.sin(1.5708 * k * k); fall = max(0, u - .22); b.location = V(x + (x - .10) * .5 * u, y, z - 9 * fall * fall if off else -60); b.rotation_euler = RD(90 * k * k + 160 * fall, 0, (14, -8, 5, -12, 10)[i] * k + (60, -40, 30, -70, 50)[i] * u)
    s.hooks.append(go); buzz(s, f, 0, T + .5, .03)
    play(s, f, [(0, "lean"), (T + .55, "recoil"), (T + .85, "hair", dict(tilt=4)), (T + 1.25, "hair", dict(tilt=-5, nod=6)), (T + 1.75, "slump", dict(quick=.25, nod=-14))])
    s.face(f, -9, "red_unhinged"); s.face(f, T + .25, "red_uhoh"); s.face(f, T + .55, "red_terrified_shout"); s.face(f, T + .95, "exhausted", None, (0, 0), .3); s.face(f, T + 1.3, "dead"); eye = (.2, -5.2, 3.6); s.light(eye, (.14, .8, 3.2), [(.14, 0, 2.4), (.15, 1.7, 3.9)])
    s.camk(0, (.25, -5.2, 2.85), (.14, .5, 3.05), 42); s.camk(T + .70, (.2, -4.8, 2.80), (.14, .5, 3.05), 42); s.camk(T + .95, (.2, -5.5, 3.1), (.14, .5, 3.00), 42); s.camk(2.4, (.2, -5.0, 3.2), (.14, .6, 3.15), 42)
def down(s, f, t, z=0): A.zero(f); f.torso.rotation_euler = RD(63, 0, 0); f.head.rotation_euler = RD(-30, 52, 6 + z); A.upd(); hand(f, "R", V(1.55, .25, TZ + .22), (-.1, -1, 0), (0, 0, 1), "flat"); hand(f, "L", V(-1.60, .95, TZ + .22), (.1, -1, 0), (0, 0, 1), "flat"); s.pose(f, t)
def gkeys(s, src, T, n=9, per=.13):
    """keys with a G pop out from under his face, one after the other"""
    d = FS.pmat("s25_key", "#22252E", .5, .2); O = []; r = random.Random(5)
    for i in range(n): g = SK.empty(f"gk{i}", (0, 0, -60)); SK.block("gk_b", (.34, .13, .34), (0, .07, .17), d, g, .03); card(f"gk_f{i}", .33, .33, "gkey", g, .7, -.001); O.append((g, T + .04 + i * per, r.uniform(-1.25, -.15), r.uniform(-.9, -.3), r.uniform(3.6, 5.0), r.uniform(-260, 260), r.uniform(.9, 1.25)))
    def go(t):
        for g, t0, vx, vy, vz, w, k in O:
            u = t - t0; g.location = src + V(vx * u, vy * u, vz * u - 5.2 * u * u) if 0 < u < 1.1 else V(0, 0, -60); g.scale = (k * min(1, max(.01, u / .08)),) * 3; g.rotation_euler = RD(0, w * u * .35, 0)
    s.hooks.append(go)
def lie(f, face=(-.12, -1, .12), up=(-.86, 0, -.22)):
    """turns the head so that the face looks along `face` and its top points along `up`, whatever the body does"""
    A.upd(); y = -V(*face).normalized(); z = V(*up); z = (z - y * z.dot(y)).normalized(); x = y.cross(z); f.head.rotation_euler = (f.head.parent.matrix_world.to_3x3().normalized().inverted() @ Matrix((x, y, z)).transposed()).to_euler(); A.upd()
def i3(s):      # his face drops on the keyboard in front of the screen: keys with a G fly out and the screen fills with Gs
    f = seat(s, .95); T = s.b.get("thud", .22); g, sp = lap("g0", at_=(-.42, -.12, TZ), rot=8, open=100, pics=("timer", "g1", "g2", "g3")); s.hooks.append(lambda t: sp("timer" if t < T else ("g0", "g1", "g2", "g3")[min(3, int(max(0, t - T) / .28))]))
    def fall(t, l, side, h, y=0): A.zero(f); f.torso.rotation_euler = RD(l, side, 0); f.head.rotation_euler = RD(h, 0, 0); y and lie(f, up=(-.86, 0, y)); A.upd(); hand(f, "R", V(2.05, .20, TZ + .22), (0, -1, 0), (0, 0, 1), "flat"); hand(f, "L", V(1.86, -.45, TZ + .22) if l > 15 else V(.58, .10, TZ + .22), (0, -1, 0), (0, 0, 1), "flat"); s.pose(f, t)
    def reach(q):      # the body angles that bring the middle of his head to q
        best = (9e9,)
        for l in range(20, 100, 5):
            for side in range(-60, 10, 5):
                A.zero(f); f.torso.rotation_euler = RD(l, side, 0); A.upd(); lie(f); d = (f.head.matrix_world @ V(0, 0, f.CH + f.hh * .5) - q).length
                if d < best[0]: best = (d, l, side)
        if os.environ.get("SAY"): print("REACH", best, tuple(q))
        return best[1:]
    P0, P1 = reach(V(.10, -.72, TZ + .72)), reach(V(.14, -.68, TZ + .92)); fall(0, 6, 0, 4); fall(max(.03, T - .13), 4, 0, -4); fall(T, *P0, 0, -.10); fall(T + .09, *P1, 0, .05); fall(T + .20, *P0, 0, -.08); fall(4, *P0, 0, -.10); gkeys(s, V(-.62, -.55, TZ + .15), T)
    s.face(f, -9, "exhausted", None, (0, 0), .6); s.face(f, T - .06, "dead"); s.face(f, T + .2, "exhausted", None, (0, 0), 1.); eye = (.3, -5, 3.8); s.light(eye, (.1, .4, 2.9), [(.95, 1.6, 3.8), (.2, .0, 2.6)]); s.camk(0, (.3, -5.3, 4.1), (.18, .5, 3.10), 38); s.camk(T, (.3, -5.1, 4.0), (.16, .4, 2.95), 38); s.camk(T + .15, (.25, -4.7, 3.9), (.12, .1, 2.68), 39); s.camk(2.6, (.2, -3.7, 3.65), (.12, .1, 2.72), 39)
# ---------------------------------------------------------------- fresh disaster
def j1(s):      # evening: he snaps up, a red G on his forehead
    f = seat(s); gmark(f); T = s.b.get("wake", .22); down(s, f, 0); down(s, f, T); g, sp = lap("g3", at_=(-1.02, -.55, TZ), rot=24, open=104); ck, _ = clock((.24, -.80, TZ), -4, .72); [setattr(o, "location", V(0, 0, -60)) for o in bpy.data.objects if o.name.startswith("clk_")]; card("clk_e", .72, .32, "eight", ck, 1.).location = (0, -.003, .06)
    play(s, f, [(T + .16, "recoil"), (T + .55, "shrug", dict(look=-14, tilt=-3)), (T + .95, "shrug", dict(look=14, tilt=4)), (T + 1.35, "recoil", dict(look=-8))])
    s.face(f, -9, "dead"); s.face(f, T + .08, "terrified_shout"); talk(s, f, "terrified_shout", "2510", frm=T + .1); eye = (.4, -6, 4.1); s.light(eye, (.15, 1, 3.4), [(.15, 1.7, 3.9), (.15, 0, 2.6)]); s.camk(0, (.65, -5.6, 3.7), (.22, .8, 3.0), 42); s.camk(T, (.65, -5.5, 3.7), (.22, .8, 3.0), 42); s.camk(T + .25, (.45, -5.0, 4.0), (-.22, 1.2, 3.50), 40); s.camk(2.6, (.4, -4.2, 4.0), (-.20, 1.2, 3.52), 40)
def j2(s):      # auto-submitted: the screen in front, he reads it and shrinks
    f = seat(s, .30); gmark(f); T = s.b.get("ding", .05); g, sp = lap("g3", at_=(-.30, -.60, TZ), rot=8, open=102, pics=("sub",)); s.hooks.append(lambda t: sp("g3" if t < T else "sub"))
    play(s, f, [(0, "lean", dict(look=-6)), (T + .22, "recoil", dict(look=-6)), (.62, "grip", dict(tilt=3)), (1.45, "grip", dict(tilt=-5, dy=.10, nod=10, quick=.5))]); s.face(f, -9, "terrified", None, (0, -4)); s.face(f, T + .08, "terrified", "OH", (0, -4)); s.face(f, 1.0, "terrified", None, (0, -5)); eye = (.2, -6, 4.2); s.light(eye, (.15, .8, 3.3), [(.30, 1.7, 3.9), (-.2, -.6, 2.6)]); s.camk(0, (.30, -6.1, 4.4), (.05, .5, 2.86), 40); s.camk(1.7, (.2, -5.5, 4.3), (.05, .5, 2.88), 40)
def j3(s):      # slams the table, throws his arms up, ends with both hands in his hair
    f = seat(s); gmark(f); play(s, f, [(0, "recoil"), (.20, "slam"), (.62, "slam", dict(tilt=5, look=-8)), (.84, "throw"), (1.18, "hair", dict(tilt=-4)), (1.40, "hair", dict(tilt=5, nod=-4))])
    [s.face(f, -9 if not i else .13 * i, "terrified_shout", ("AH", "OH", "AH", "EE")[i % 4]) for i in range(13)]; eye = (.3, -4, 4); s.light(eye, (.15, 2, 3.9), [(.15, 1.8, 3.9)]); s.camk(0, (-.9, -4.9, 2.9), (.15, 2, 3.65), 42); s.camk(.22, (-.5, -4.0, 3.0), (.15, 2, 3.65), 42); s.camk(.90, (-.1, -4.5, 3.0), (.15, 2, 3.85), 42); s.camk(1.18, (.0, -3.3, 3.1), (.15, 2, 3.95), 42); s.camk(2, (.3, -2.7, 3.1), (.15, 2, 4.0), 42)


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghij" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
for k, a in dict(a2=dict(snap="hit"), b2=dict(up=-.15), b3=dict(snap="hit"), c1=dict(hit="slam"), d4=dict(snap=.12), e1=dict(up=.22, left=-.08), e4=dict(up=.12), e2=dict(up=.22, left=-.08), e3=dict(up=.22, left=-.06), g2=dict(hit="spike"), i1=dict(up=.50, left=-.22), i2=dict(up=.10), i3=dict(left=-.15, hit="thud"), j1=dict(up=.36, left=-.10, snap="wake"), j2=dict(snap="ding", up=.30), j3=dict(hit="boom")).items(): ALL[k] = framed(ALL[k], **a)
KIND = {k: "nite" if k[0] in "abcde" else "room" if k[0] == "j" else "dayf" if k == "g1" else "day" for k in ALL}
SHOW = {"g1": ["five"]}
if os.path.exists(HERE + "/words25.json"): W.update(json.load(open(HERE + "/words25.json", encoding="utf-8")))
