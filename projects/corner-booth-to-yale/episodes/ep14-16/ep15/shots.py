"""Episode 15, Four Monsters, Zero Sleep: every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../../studio/scenes/library"))
from moves import *
import base, cast_new
_place = base.place
base.place = lambda kind: SK.restaurant(mood="day", focus=dict(day="booth4_leo", dayc=(-10.9, 1.7), dayf=(-5, -4.6))[kind]) if str(kind).startswith("day") else _place(kind)
class Shot(base.Shot):
    def __init__(s, kind="room"):
        super().__init__(kind)
        if str(kind).startswith("day"): s.kind = "room"
def seat(s): f = red(CK.make("leo")); A.place(f, s.S["marks"]["booth4_leo"]); return f
NEON = "#39FF5A"


# ---------------------------------------------------------------- props
def can(name="can", crushed=0., seed=1, glow=.55):
    """energy drink can: neon green, violet lightning field, no brand; crushed 0..1 squeezes its waist and tilts the top"""
    g = SK.empty(name, (0, 0, 0)); g["prop"] = "can"; r = random.Random(seed); n = 28; P = [(0, 0), (.20, 0), (.245, .05), (.25, .12), (.25, .24), (.25, .36), (.25, .48), (.25, .60), (.25, .72), (.25, .84), (.21, .93), (.195, .95), (.18, .94), (0, .93)]; a0 = r.uniform(0, 6); H = 1 - .34 * crushed
    def pt(i, k):
        rr, z = P[k]; a = 2 * math.pi * i / n; w = math.exp(-((z - .48) / .20) ** 2) * crushed; rr *= 1 - w * (.42 + .22 * math.cos(2 * (a - a0))) ; q = .05 * crushed * math.sin(z * 26 + 3 * math.cos(a * 3 + a0)) * (0 < k < 12); return ((rr + q * .5) * math.cos(a) + .16 * w * math.cos(a0) + .12 * crushed * z * math.cos(a0), (rr + q * .5) * math.sin(a) + .16 * w * math.sin(a0), z * H + .05 * crushed * z * math.cos(a - a0))
    def part(nm, k0, k1, m): vs = [pt(i, k) for k in range(k0, k1 + 1) for i in range(n)]; F = [((k * n + i), (k * n + (i + 1) % n), ((k + 1) * n + (i + 1) % n), ((k + 1) * n + i)) for k in range(k1 - k0) for i in range(n)]; o = SK._mesh(f"{name}_{nm}", vs, F, m, g); [setattr(p, "use_smooth", True) for p in o.data.polygons]
    st = FS.pmat("s15_alu", "#C8CDD3", .3, .4, metallic=.3); ne = own("s15_neon" + str(glow), NEON, glow, NEON); dk = FS.pmat("s15_dark2", "#3B1F86", .35, .4); part("a", 0, 3, st); part("b", 3, 4, ne); part("c", 4, 7, dk); part("d", 7, 9, ne); part("e", 9, 13, st)
    if not crushed:
        for x0 in (0, math.pi):      # a green flash on the dark field
            for j, (dx, z, a) in enumerate(((.03, .52, 24), (-.03, .42, 24), (.0, .47, -62))): o = SK.block(name + "_z", (.05, .012, .17), (0, 0, 0), ne, g, .004); c = -math.pi / 2 + x0; o.location = (.256 * math.cos(c) + dx * (1 if x0 == 0 else -1), .256 * math.sin(c), z); o.rotation_euler = (0, rad(a), 0)
    return g
def arc(name, R_, w=.05, span=70, col="#2FA8FF"):
    """one Wi-Fi wave: part of a ring that opens towards +x"""
    m = own("s15_wifi", col, 1.3, col); g = SK.empty(name, (0, 0, 0)); PA.tube(name + "_t", [(R_ * math.cos(rad(a)), 0, R_ * math.sin(rad(a))) for a in np.linspace(-span, span, 25)], [w] * 25, m, g, 60, 10); return g
def router(at_, rot=0):
    g = SK.empty("router", at_); g.rotation_euler.z = rad(rot); d = FS.pmat("e11_dark", "#33363D", .4, .2); SK.block("rt_b", (1.0, .62, .24), (0, 0, .12), d, g, .05); [SK.block("rt_a", (.07, .05, .85), (x, .22, .62), d, g, .02) for x in (-.40, 0, .40)]; [E.sphere("rt_l", .045, (x, -.315, .13), own("s15_led", "#2FA8FF", 1.4, "#2FA8FF"), g, seg=12) for x in (-.3, -.15, 0, .15)]; return g
def waves(s, src, dst, n=5, per=.55, R0=.30, R1=1.0):
    """blue waves run from the router into his eyes"""
    O = [arc(f"wf{i}", 1.0, .055) for i in range(n)]
    def go(t):
        a, b = src(t), dst(t); d = b - a; yaw = math.atan2(d.y, d.x); tilt = math.atan2(d.z, d.xy.length)
        for i, o in enumerate(O): u = (t / per + i / n) % 1; k = mix(R0, R1, math.sin(math.pi * min(1, u * 1.15)) * .8 + .2) * (1 - .75 * max(0, u - .75) / .25); o.location = a + d * u - d.normalized() * k * .9; o.scale = (k,) * 3; o.rotation_euler = (0, -tilt, yaw)
    s.hooks.append(go)
def ghost(name, tint=NEON):
    """a neon green copy of Leo without a face"""
    f = CK.make("leo", None, name); m = own("s15_ghost", tint, .55, tint); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .42; A.upd()
    for o in f.root.children_recursive:
        if o.type == "MESH":
            if any(k in o.name.lower() for k in ("face", "shown")): o.hide_render = o.hide_viewport = True; continue
            o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
    return f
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
def broom():
    g = SK.empty("broom", (0, 0, 0)); E.cyl("br_s", .07, 4.4, (0, 0, 0), FS.pmat("s12_wood", "#B07A42", .6, .05), g, seg=16); SK.block("br_h", (.95, .30, .34), (0, 0, 2.3), FS.pmat("s12_red", "#D3141C", .35, .3), g, .05); SK.block("br_b", (1.0, .30, .62), (0, 0, 2.75), FS.pmat("s15_bris", "#D9B45A", .85, 0, bump=.3, bscale=20), g, .04); return g
def steel(name, s_=1.):
    """an office stapler with an open jaw, seen from the side: black foot, long red arm with a rounded nose and a steel strip, a row of staples"""
    g = SK.empty(name, (0, 0, 0)); red_ = FS.pmat("s15_stred", "#E0262C", .3, .4); d = FS.pmat("e11_dark", "#23262C", .4, .2); m = FS.pmat("s15_steel", "#C9CED6", .25, .4, metallic=.4)
    SK.block(name + "_b", (.34, 1.30, .10), (0, 0, .05), d, g, .04); SK.block(name + "_k", (.24, .20, .10), (0, -.50, .12), m, g, .02); SK.block(name + "_h", (.30, .24, .34), (0, .52, .22), d, g, .05)
    t = SK.empty(name + "_t", (0, .52, .30), g); t.rotation_euler.x = rad(-24); SK.block(name + "_s", (.24, 1.14, .13), (0, -.56, .02), m, t, .02); SK.block(name + "_u", (.32, 1.22, .24), (0, -.54, .20), red_, t, .10); SK.block(name + "_n", (.33, .22, .32), (0, -1.08, .14), red_, t, .08); g.scale = (s_,) * 3; return g
def fridge(at_, rot=0):
    """drinks fridge with an open front, the cans glow"""
    g = SK.empty("fridge", at_); g.rotation_euler.z = rad(rot); w = FS.pmat("s15_fr", "#E8ECEF", .35, .3); r_ = FS.pmat("s12_red", "#D3141C", .35, .3); [SK.block("fr_s", a, b, w, g, .04) for a, b in (((.16, 1.5, 5.6), (-1.25, 0, 2.8)), ((.16, 1.5, 5.6), (1.25, 0, 2.8)), ((2.6, .14, 5.6), (0, .72, 2.8)), ((2.6, 1.5, .5), (0, 0, .25)), ((2.6, 1.5, .16), (0, 0, 5.0)))]; SK.block("fr_t", (2.66, 1.56, .62), (0, 0, 5.40), r_, g, .06); SK.block("fr_l", (2.3, .05, .08), (0, -.55, 4.88), own("s15_white", "#EAF6FF", 1.6, "#EAF6FF"), g, .01)
    C = [can("cf", 0, 1, .55)]
    for j, z in enumerate((.52, 1.65, 2.78, 3.91)):
        z > .6 and SK.block("fr_p", (2.36, 1.2, .06), (0, .05, z - .03), FS.pmat("kit_steel", "#B9BBC0", .25, .2, metallic=.8), g, .01)
        for i in range(4): o = clone(C[0], (0, 0, 0)); o.parent = g; o.matrix_parent_inverse = Matrix(); o.location = (-.84 + i * .56, -.18, z); o.scale = (.95,) * 3; o.name = f"cf_{j}{i}"
    C[0].location = (0, 0, -60); return g


# ---------------------------------------------------------------- hook
def a1(s):      # four crushed cans, neon green; the camera whips away
    T = s.b.get("whip", .8); C = [can(f"c{i}", k, i + 2) for i, k in enumerate((.62, .72, .5, .75))]; P = [(-.62, .05, 0, 0), (.16, -.42, 86, 25), (.80, .18, 0, 40), (.12, .55, 0, 120)]
    for o, (x, y, tilt, yaw) in zip(C, P): o.scale = (1.45,) * 3; o.location = (x, y, TZ + (.34 if tilt else 0)); o.rotation_euler = RD(tilt, 0, yaw)
    s.hooks.append(lambda t: [setattr(o, "location", V(p[0], p[1], TZ + (.34 if p[2] else 0) + .16 * abs(math.sin(t * 13 + i)) * math.exp(-t * 6))) for i, (o, p) in enumerate(zip(C, P))]); eye = (.3, -3.6, 3.7); s.light(eye, (.1, 0, 2.3), [(.1, 0, 2.4)]); s.camk(0, (.35, -4.6, 3.75), (.10, -.05, 2.36), 42); s.camk(T, (.28, -4.0, 3.45), (.10, -.05, 2.38), 42); s.camk(T + .12, (.6, -3.2, 3.5), (3.2, .9, 3.5), 42)
def a2(s):      # vibrating hands, blue waves from the router into his eyes
    f = seat(s); T = s.b.get("hit", .35); router((-1.35, .10, TZ), 24); buzz(s, f, 0, 99, .035)
    for i in range(16):
        t = i * .1; a = (1, -1)[i % 2]; A.zero(f); f.torso.rotation_euler.x = rad(6); f.head.rotation_euler = RD(-2, 0, -16); A.upd(); hand(f, "R", V(.95, .55 + .05 * a, 2.75 + .07 * a), (-.2, -.7, .8), (0, -.5, 1)); hand(f, "L", V(-.35, .62 - .05 * a, 2.60 - .07 * a), (.2, -.7, .8), (0, -.5, 1)); s.pose(f, t)
    waves(s, lambda t: V(-1.3, .15, TZ + .95), lambda t: V(.10, 1.05, 4.05), 7, .60, .20, .60); s.face(f, -9, "red_terrified"); s.face(f, T, "red_unhinged"); eye = (.2, -6, 4.2); s.light(eye, (.0, 1, 3.4), [(.15, 1.7, 3.9)]); s.camk(0, (.30, -5.2, 4.0), (-.10, .9, 3.35), 40); s.camk(T, (.28, -4.8, 4.0), (-.10, .9, 3.38), 40); s.camk(T + .12, (.22, -4.1, 4.0), (-.08, 1.0, 3.48), 40); s.camk(1.6, (.2, -3.8, 4.0), (-.08, 1.0, 3.48), 40)
# ---------------------------------------------------------------- stakes
def clock(at_, rot=0, w=1.5):
    g = SK.empty("clk", at_); g.rotation_euler.z = rad(rot); SK.block("clk_b", (w + .16, .30, w * .44 + .16), (0, .16, w * .22 + .06), FS.pmat("e11_dark", "#33363D", .4, .2), g, .05); a = card("clk_a", w, w * .444, "clk_a", g, 1.); b = card("clk_b2", w, w * .444, "clk_b", g, .6); [setattr(o, "location", (0, 0, .06)) for o in (a, b)]; return g, lambda on: (setattr(a, "hide_render", not on), setattr(b, "hide_render", on))
def b1(s):      # 11:45 beside the exam at noon
    gone("div_rail"); g, sp = lap("noon_a", at_=(.15, .55, TZ), pics=("noon_b",)); blink(s, sp, "noon_a", "noon_b", .50, .34); c, on = clock((.15, .95, TZ), 180, 1.12); c.location = (.40, 1.72, TZ); c.rotation_euler.z = rad(186); s.hooks.append(lambda t: on((t % .5) < .34)); k = can("ck", .9, 5); k.location = (-.66, 1.62, TZ); k.scale = (1.1,) * 3; g.location = (-.05, .05, TZ); g.scale = (1.2,) * 3
    eye = (.2, 5.0, 4.4); s.light(eye, (.15, .5, 2.6), [(.15, .5, 2.4)]); s.camk(0, (.35, 4.9, 3.9), (.12, .50, 2.55), 38); s.camk(2.4, (.20, 4.1, 3.5), (.12, .50, 2.52), 38)
def b2(s):      # a classmate asleep on the phone
    f = seat(s); p = K.get("phone", id="ph", picture=SCR % "sleep8"); p.scale = (1.6,) * 3; f.torso.rotation_euler.x = rad(4); f.head.rotation_euler = RD(12, 0, -4); buzz(s, f, 0, 99, .02)
    for t, z in ((0, .0), (1.8, .05), (3, .06)): hand(f, "R", V(.70, .64, 2.20 + z), (-.5, -.2, .8), (.8, -.2, .2)); hand(f, "L", loc(f, -.95, -1.05, 2.0), (0, -1, 0)); s.pose(f, t)
    s.hooks.append(lambda t: (setattr(p, "location", V(.16, .36, 1.84 + .05 * sm(t / 1.8))), setattr(p, "rotation_euler", RD(-6, 0, -3)))); s.face(f, -9, "red_sad", None, (0, -2)); eye = (.2, -5, 4); s.light(eye, (.15, 1.2, 3.4), [(.15, 1.9, 3.9)]); s.camk(0, (.25, -3.1, 3.5), (.15, 1, 3.05), 44); s.camk(2.0, (.2, -2.4, 3.35), (.15, 1, 2.86), 44)
def tickets(name="tk", n=40):
    g = SK.empty(name, (0, 0, 0)); w = FS.pmat("s12_card", "#FBFAF4", .8, 0); r = random.Random(2)
    for i in range(n): SK.block(name + "_p", (.62, .92, .022), (r.uniform(-.05, .05), r.uniform(-.05, .05), .012 + i * .024), w, g, .003).rotation_euler.z = rad(r.uniform(-9, 9))
    o = card(name + "_f", .60, .90, "tick15", g, .4); o.rotation_euler.x = rad(-90); o.location = (0, -.45, .03 + n * .024); return g
def b3(s):      # Mom slams the stack of tickets on the table
    f = seat(s); m = CK.make("mom"); A.place(m, dict(pos=(-2.75, -1.35, 0), rot=50, seated=False)); T = s.b.get("slam", .45); g = tickets(); buzz(s, f, 0, 99, .05); [setattr(can(f"c{i}", .95, i), "location", p) for i, p in enumerate(((1.45, .35, TZ), (1.15, -.25, TZ), (1.75, -.15, TZ), (1.55, -.65, TZ)))]
    for t, u in ((0, 1), (T - .12, 1.15), (T, 0), (T + .5, 0), (T + .8, .3), (3, .3)): A.zero(m); m.torso.rotation_euler = RD(18 - 14 * u, 0, -6); m.head.rotation_euler = RD(-6, 0, -6); A.upd(); hand(m, "R", V(-1.10, -.25, 2.18).lerp(V(-1.35, -.45, 4.0), min(1, u)), (.7, .6, -.2), (0, 0, 1), "flat"); hand(m, "L", loc(m, -.95, -.35, 1.9), (0, -.5, -.6)); s.pose(m, t)
    for i in range(20): t = i * .16; a = (1, -1)[i % 2]; A.zero(f); k = t > T; f.torso.rotation_euler.x = rad(6 - 12 * k); f.head.rotation_euler = RD(-2, 0, -14); A.upd(); [hand(f, q, V(.15 + x * 1.0, .75, 2.35 + .10 * a * x + .5 * k), (-x * .2, -.8, .4), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(g, "location", m.props["handR"].matrix_world.translation + V(.05, .10, -.95) if t < T else V(-.62, -.10, TZ + .10 * math.exp(-(t - T) * 9) * abs(math.sin((t - T) * 22)))), setattr(g, "rotation_euler", RD(0, 0, 14))))
    s.face(f, -9, "red_uhoh"); s.face(f, T, "red_terrified_shout"); s.face(f, T + .5, "red_terrified"); s.face(m, -9, "shouting"); s.face(m, T + .3, "furious"); eye = (.6, -7, 4.2); s.light(eye, (-.8, .4, 3.4), [(.15, 1.8, 3.9), (-2.7, -1.3, 3.8)]); s.camk(0, (.6, -8.2, 4.3), (-1.42, .3, 3.2), 32); s.camk(T, (.6, -7.9, 4.3), (-1.40, .3, 3.2), 32); s.camk(2.8, (.5, -7.5, 4.2), (-1.38, .3, 3.2), 32)
# ---------------------------------------------------------------- hyper speed
def c1(s):      # runs with bags, green afterimages behind him; hand directions turn with him (room directions tore his sleeves), the camera keeps pace (doubled face)
    TURN = lambda x, y, z: tuple(Matrix.Rotation(rad(52), 3, 'Z') @ V(x, y, z))
    clear_way(); f = red(CK.make("leo")); G = [ghost(f"GH{i}") for i in range(3)]; bpy.data.materials["s15_ghost"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .15; D = s.len + .1; p0, p1 = V(-8.6, -4.5, 0), V(-3.7, -5.3, 0); B = [bag(f"bg{i}", (0, 0, 0), 0, .72, False, o) for i, o in enumerate(("12", "31"))]
    for k, q in enumerate([f] + G):
        A.place(q, dict(pos=(0, 0, 0), rot=52, seated=False))
        for i in range(int(D / .06) + 2): t = i * .06; tt = max(-.5, t - k * .13); A.zero(q); run(q, tt, p0, p1, D, per=.32); q.root.location.z = 0; q.head.rotation_euler.x = rad(-8); a = math.sin(2 * math.pi * tt / .32); A.upd(); [hand(q, h, loc(q, x * 1.50, -.50 - .32 * a * x, 1.95), TURN(0, -.6, -.8), TURN(0, -.8, .6)) for h, x in (("R", 1), ("L", -1))]; s.pose(q, t)
    s.hooks.append(lambda t: (A.upd(), [setattr(b, "location", f.props["hand" + q].matrix_world.translation + V(0, -.05, -1.35)) for b, q in zip(B, "RL")])); s.face(f, -9, "red_unhinged"); eye = (-4.2, -11.8, 3.8); s.light(eye, (-5.6, -4, 3.2), [(x, -5, z) for x in (-7.8, -6.8, -5.8, -4.8, -3.8) for z in (.7, 1.8, 3.6)]); s.camk(0, (-6.9, -11.9, 3.6), (-7.9, -4.8, 2.8), 32); s.camk(D, (-2.8, -11.9, 3.6), (-3.8, -5.2, 2.8), 32)
def c2(s):      # bags fly onto the pile, his arms are a blur; body and head sway slowly (a quick shake doubled his face)
    f = seat(s); gh = ghost("GH0"); A.place(gh, s.S["marks"]["booth4_leo"]); P = [(-1.35, -.35, TZ), (-.45, -.70, TZ), (.60, -.70, TZ), (1.55, -.35, TZ), (-1.0, -.40, TZ + .93), (1.15, -.45, TZ + .93), (-1.65, .35, TZ), (1.85, .40, TZ), (-1.60, .15, TZ + .93), (1.75, .25, TZ + .93)]
    for i, (o, p) in enumerate(zip(rows(P, s=.78, seed=5), P)): t0 = .04 + i * .12; s.hooks.append((lambda o, p, t0: lambda t: (lambda u: (setattr(o, "location", V(.15 + (.9 if p[0] > .15 else -.9), .95, 2.5).lerp(V(*p), u) + V(0, 0, .8 * math.sin(math.pi * u))), setattr(o, "rotation_euler", RD(0, 360 * (1 - u), 8 * (i % 3 - 1))), [setattr(k, "hide_render", t < t0) for k in o.children_recursive if k.type == "MESH"]))(max(0, min(1, (t - t0) / .16))))(o, p, t0))
    for q, off in ((f, 0), (gh, .5)):
        for i in range(50): t = i * .05; A.zero(q); q.torso.rotation_euler = RD(8, 0, 5 * math.sin(t * 7 + off)); q.head.rotation_euler = RD(-4, 0, -5 * math.sin(t * 7 + off)); A.upd(); [hand(q, h, V(.15 + x * (.75 + .25 * math.sin(t * 17 + off * 5)), .75, 2.75 + .50 * math.sin(t * 19 + x * 1.6 + off * 5)), (-x * .3, -.8, .2), (0, 0, 1)) for h, x in (("R", 1), ("L", -1))]; s.pose(q, t)
    s.hooks.append(lambda t: setattr(gh.root, "location", gh.root.location + V(.16 * math.sin(t * 40), .28, .06))); s.face(f, -9, "red_huge_joy" if 0 else "red_manic"); eye = (.2, -6, 4.2); s.light(eye, (.15, 1.2, 3.4), [(.15, 1.7, 3.9)]); s.camk(0, (.35, -5.9, 4.2), (.12, 1.0, 3.25), 38); s.camk(2.2, (.15, -5.2, 4.1), (.12, 1.0, 3.25), 38)
def c3(s):      # his arm goes straight through the table
    f = seat(s); T = s.b.get("phase", .45); R_ = [arc(f"rg{i}", 1, .045, 180, NEON) for i in range(2)]; gh = ghost("GH0"); A.place(gh, s.S["marks"]["booth4_leo"])
    for q in (f, gh):
        for i in range(30): t = i * .09; u = sm((t - T) / .10); a = (1, -1)[i % 2]; A.zero(q); q.torso.rotation_euler = RD(12, 4 * u, 0); q.head.rotation_euler = RD(6 + 12 * u, 0, -6 * u); A.upd(); hand(q, "R", V(.92, .55, 2.9).lerp(V(.95, -.35, .95), u) + V(.05 * a, 0, .05 * a), (0, -.4, -.9) if u > .3 else (0, -.9, .1), (0, -1, .3)); hand(q, "L", V(-.75, .75, TZ + .20 + .04 * a), (.2, -1, 0), (0, 0, 1), "flat"); s.pose(q, t)
    def go(t):
        gh.root.location += V(.07 * math.sin(t * 60) + .09, .10, .03); gh.root.location.z += -60 if t < T else 0
        for i, o in enumerate(R_): u = ((t - T) / .5 + i * .5) % 1; k = .22 + .55 * u if t > T else .001; o.location = (.92, .05, TZ + .03); o.rotation_euler = RD(90, 0, 0); o.scale = (k,) * 3
    s.hooks.append(go); buzz(s, f, 0, 99, .04); s.face(f, -9, "red_manic"); s.face(f, T + .12, "red_uhoh"); s.face(f, T + .7, "red_terrified_shout"); eye = (.8, -6, 2.8); s.light(eye, (.4, .8, 2.7), [(.15, 1.7, 3.9)]); s.camk(0, (.9, -5.6, 2.9), (.30, .8, 2.75), 40); s.camk(T, (.95, -5.3, 2.8), (.35, .8, 2.70), 40); s.camk(T + .2, (1.5, -5.6, 1.72), (.45, .6, 2.45), 38); s.camk(2.6, (1.4, -5.2, 1.66), (.45, .6, 2.45), 38)
# ---------------------------------------------------------------- the driver
def counter(s, up):
    d = CK.make("courier"); A.place(d, dict(pos=(-9.35, 1.75, 0), rot=6, seated=False)); f = red(CK.make("leo")); A.place(f, dict(pos=(-12.15, 2.75, .05), rot=62, seated=False)); buzz(s, f, 0, 99, .05); b = bag("bg", (-10.65, 1.55, CT), 20, .85, False, "22"); T = s.b.get("up", .12); S6 = [steel(f"st{i}", .72) for i in range(6)]
    for i in range(16):
        t = i * .2; a = (1, -1)[i % 2]; A.zero(d); k = sm((t - T) / .25) if up else 0; d.torso.rotation_euler = RD(4 - 4 * k, 0, (-16 if not up else 0)); d.head.rotation_euler = RD((6 if t < .7 else -5) if not up else -4, 0, (-10 if t < .7 else 2) if not up else 4); A.upd()
        if not up: hand(d, "R", V(-10.35, 1.05, 3.25 + .05 * a), (-.7, .1, -.4), (0, 0, 1)); hand(d, "L", loc(d, .1, -1.05, 2.6) if 0 else loc(d, .35, -1.05, 2.9), (-.8, 0, -.2), (0, 0, 1))
        else: hand(d, "R", loc(d, 1.05, -1.0, 2.6).lerp(loc(d, 1.20, -.9, 2.35), k), (.2, -1, .1), (0, 0, 1)); hand(d, "L", loc(d, -1.05, -1.0, 2.6).lerp(loc(d, -1.20, -.9, 2.35), k), (-.2, -1, .1), (0, 0, 1))
        s.pose(d, t); A.zero(f); f.head.rotation_euler = RD(0, 0, 0); f.torso.rotation_euler.x = rad(6); A.upd(); [hand(f, q, loc(f, x * .8, -.95, 2.6 + .06 * a * x), (-x * .3, -.7, .4)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    def go(t):
        A.upd()
        for i, o in enumerate(S6):
            if up:      # a tower of three on each hand, seen from the side, jaws open
                q = "RL"[i // 3]; k = 1 if q == "R" else -1; j = i % 3 - 1; M = d.root.matrix_world.to_3x3(); o.rotation_mode = "QUATERNION"; o.location = d.props["hand" + q].matrix_world.translation + M @ V(k * .10, -.10, .30 + .46 * (j + 1)); o.rotation_quaternion = (M @ Matrix.Rotation(rad(90 * k + 5 * j), 3, "Z")).to_quaternion()
            else: o.location = (0, 0, -60)
    s.hooks.append(go); s.face(d, -9, "confused"); talk(s, d, "confused" if not up else "deadpan", "1504"); s.face(f, -9, "red_huge_grin" if 0 else "red_manic"); s.face(f, .5 if up else 9, "red_uhoh"); return d, f
def d1(s): counter(s, 0); eye = (-7.6, -5.4, 4.2); s.light(eye, (-10.4, 2, 3.3), [(-9.35, 1.7, 3.9), (-12.1, 2.7, 3.9), (-9.4, 1.6, 2)]); s.camk(0, (-7.5, -5.6, 4.4), (-10.55, 2.0, 3.25), 33); s.camk(1.8, (-7.6, -5.0, 4.3), (-10.55, 2.0, 3.25), 33)
def d2(s): counter(s, 1); eye = (-7.6, -5.4, 4.2); s.light(eye, (-9.6, 1.7, 3.4), [(-9.35, 1.7, 3.9), (-12.1, 2.7, 3.9), (-9.4, 1.6, 2)]); s.camk(0, (-7.9, -5.6, 4.1), (-9.45, 1.8, 3.25), 31); s.camk(2.2, (-7.9, -5.1, 4.1), (-9.45, 1.8, 3.28), 31)
# ---------------------------------------------------------------- can number five
def e1(s):      # the eyelids drop
    f = seat(s); T = s.b.get("droop", .32); buzz(s, f, 0, T, .05)
    for t, l, h, z in ((0, 6, -4, 0), (T, 6, -2, 0), (T + .5, 12, 12, 8), (T + .75, 8, 4, 4), (T + 1.1, 15, 18, 10), (3, 16, 20, 10)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(h, z * .5, 0); A.upd(); [hand(f, q, V(.15 + x * 1.0, .80, TZ + .22), (-x * .2, -1, 0), (0, 0, 1), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "red_manic"); s.face(f, T, "red_uhoh"); s.face(f, T + .18, "exhausted"); s.face(f, T + .5, "exhausted", None, (0, 0), .55); s.face(f, T + .75, "exhausted", None, (0, 0), .25); s.face(f, T + 1.0, "exhausted", None, (0, 0), .8); eye = (.2, -5, 4.1); s.light(eye, (.15, 1.6, 3.8), [(.15, 1.7, 3.9)]); s.camk(0, (.25, -3.4, 4.0), (.15, 1.6, 3.80), 44); s.camk(T + .2, (.22, -2.7, 4.0), (.15, 1.6, 3.78), 44); s.camk(2.2, (.2, -2.2, 3.9), (.15, 1.5, 3.68), 44)
def e2(s):      # a fifth can out of the fridge; the can stays in front of him (it used to start behind his head and pass through his chest)
    f = red(CK.make("leo")); A.place(f, dict(pos=(-3.7, -5.3, 0), rot=16, seated=False)); fridge((-6.0, -4.5, 0), 14); T = s.b.get("crack", .6); c = can("five", 0, 1, .8); c.scale = (1.15,) * 3; buzz(s, f, T, 99, .03)
    for t, u in ((0, 0), (T - .30, .1), (T - .12, 1), (T + .1, 1), (2.6, 1)): A.zero(f); f.torso.rotation_euler = RD(6, 0, -22 * (1 - u)); f.head.rotation_euler = RD(2, 0, -34 * (1 - u)); A.upd(); hand(f, "R", loc(f, -.62, -1.62, 2.95).lerp(loc(f, .30, -1.12, 2.52), u), (-1, 0, .1) if u < .5 else (-.7, -.5, .1), (0, 0, 1)); hand(f, "L", loc(f, -1.30, -.35, 1.95).lerp(loc(f, -.42, -1.10, 2.62), u), (.7, -.4, .1), (0, 0, 1)); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(c, "location", f.props["handR"].matrix_world.translation + f.root.matrix_world.to_3x3() @ V(-.22, -.16, -.42)), setattr(c, "rotation_euler", RD(0, 0, 16))))
    fz = E.sphere("fizz", .06, (0, 0, -60), own("s15_fizz", "#B8FFC4", .9, "#B8FFC4"), None, seg=10); FZ = []; r = random.Random(3)
    for i in range(22): o = bpy.data.objects.new("fizz", fz.data); bpy.context.scene.collection.objects.link(o); FZ.append((o, r.uniform(-1, 1), r.uniform(-1, .3), r.uniform(.6, 1.3), r.uniform(0, .25)))
    fz.location = (0, 0, -60)
    def fizz(t):
        for o, a, b, z, d in FZ: u = t - T - d; o.location = c.location + V(a * 1.3 * u, b * u, 1.05 + 2.6 * z * u - 5 * u * u) if 0 < u < .6 else V(0, 0, -60)
    s.hooks.append(fizz); s.face(f, -9, "exhausted"); s.face(f, T, "red_manic"); eye = (-4.2, -11.6, 3.9); s.light(eye, (-4.6, -5, 3.2), [(-3.7, -5.4, 3.9), (-6, -5, 3)]); s.camk(0, (-4.2, -11.6, 3.9), (-4.65, -5.0, 3.05), 35); s.camk(T, (-4.1, -11.2, 3.9), (-4.45, -5.0, 3.15), 35); s.camk(T + .15, (-4.0, -10.8, 3.9), (-3.85, -5.2, 3.15), 40); s.camk(2.4, (-4.0, -10.4, 3.9), (-3.85, -5.2, 3.15), 40)
def e3(s):      # chugs, then the heart races
    f = seat(s); T = s.b.get("spike", .55); c = can("five", 0, 1, .8); c.scale = (1.15,) * 3; buzz(s, f, T, 99, .085)
    for t, k in ((0, .6), (.10, 1), (T - .08, 1), (T + .06, 0), (3, 0)): A.zero(f); f.torso.rotation_euler.x = rad(4 - 8 * k); f.head.rotation_euler.x = rad(-18 * k); A.upd(); M = f.head.matrix_world; hand(f, "R", V(1.05, .70, 2.75).lerp(M @ V(1.22, -1.02, .02), k), (-1, -.1, .2), (0, -.3, 1)); hand(f, "L", V(-.80, .80, 2.45), (.2, -.8, .4), (0, 0, 1)); s.pose(f, t)
    c.rotation_mode = "QUATERNION"
    def go(t):      # the can lies across his mouth, then he lowers it
        A.upd(); k = 1 - sm((t - T + .08) / .14); M = f.head.matrix_world; d = V(0, 0, 1).lerp(M.to_3x3() @ V(-.97, .06, -.20), k).normalized(); up = f.props["handR"].matrix_world.translation + V(-.42, -.12, -.42); c.location = up.lerp(M @ V(.10, -f.hd / 2 - .20, .16) - d * 1.06, k); c.rotation_quaternion = d.to_track_quat("Z", "Y")
    s.hooks.append(go)
    s.face(f, -9, "exhausted", "OH"); s.face(f, T, "red_unhinged"); s.face(f, T + .30, "red_terrified_shout"); s.face(f, T + .75, "red_unhinged"); eye = (.2, -5.6, 4.1); s.light(eye, (.15, 1.3, 3.6), [(.15, 1.7, 3.9)]); s.camk(0, (.35, -4.6, 4.0), (.18, 1.2, 3.55), 40); s.camk(T, (.3, -4.3, 4.0), (.18, 1.2, 3.6), 40); s.camk(T + .12, (.2, -2.9, 4.0), (.15, 1.5, 3.80), 42); s.camk(2.4, (.18, -2.5, 4.0), (.15, 1.5, 3.82), 42)
# ---------------------------------------------------------------- Mom
def mom_f(s, give):
    clear_way(); f = red(CK.make("leo")); m = CK.make("mom"); d = CK.make("courier"); b = broom(); T = s.b.get("thump", .30); G_ = s.b.get("give", .30); X = -3.70 if give else -4.0; bg = bag("bg", (0, 0, 0), 0, .80, True, "22"); buzz(s, f, 0, 99, .07, 4)
    A.place(f, dict(pos=(-3.2, -4.9, 0), rot=-22, seated=False)); A.place(m, dict(pos=(-6.1 + .15 * give, -4.7, 0), rot=36 if not give else 4, seated=False)); A.place(d, dict(pos=(-7.80, -4.9, 0), rot=10, seated=False)) if give else d.root.location.__setitem__(2, -60)
    for i in range(24):
        t = i * .12; a = (1, -1)[i % 2]; u = sm((t - T) / .12) if not give else 1; x = -.35 * (1 - u) + .35 * min(1, max(0, t - T)) if not give else .35 + .10 * t; A.zero(f); f.root.location = V(X + x - .35 * give, -4.9 + .5 * give, 0); f.torso.rotation_euler = RD(-10 * u if t < T + .5 or give else 0, 6 * u, 4 * a); f.head.rotation_euler = RD(6, 0, 8); f.legs["L"].rotation_euler.x = rad(18 * a); f.legs["R"].rotation_euler.x = rad(-18 * a); A.upd(); [hand(f, q, loc(f, k * 1.45, -.5, 2.7 + .22 * a * k), (k * .3, -.5, .7)) for q, k in (("R", 1), ("L", -1)) if give or k > 0]; (None if give else hand(f, "L", loc(f, -1.28, .12 - .08 * a, 1.72), (0, -.5, -.85), (0, -.85, .5))); s.pose(f, t)      # alone with Mom (f1) his left hand stays low: raised, it went into her cheek
    for t, u in (((0, -.5), (T - .08, -.7), (T + .06, 1), (T + .4, .8), (3, .9)) if not give else ((0, .9), (G_, .9), (3, 1.0))): A.zero(m); m.torso.rotation_euler = RD(6 + 6 * max(0, u), 0, 4); m.head.rotation_euler = RD(0, 0, 0 if not give else 6); A.upd(); hand(m, "L", loc(m, -.55, -.95 - .22 * u, 2.65) if not give else V(-7.02, -5.55, 2.95), (.8, -.4, .1) if not give else (-.9, -.2, .1)); hand(m, "R", loc(m, .45, -.75 - .22 * u, 2.45) if not give else loc(m, .62, -1.05, 2.45), (-.8, -.4, .1) if not give else (-.3, -.8, .1)); s.pose(m, t)
    if give: [(A.zero(d), setattr(d.torso, "rotation_euler", RD(-6, 0, 10)), setattr(d.head, "rotation_euler", RD(0, 0, 18 + k)), A.upd(), hand(d, "L", loc(d, -1.05, -.9, 2.55), (.6, -.6, .1)), hand(d, "R", loc(d, .95, -.8, 2.9), (-.2, -.8, .5)), s.pose(d, t)) for t, k in ((0, 0), (1, 4), (2.6, -2))]
    def go(t):
        A.upd(); l, r_ = m.props["handL"].matrix_world.translation, m.props["handR"].matrix_world.translation; dr = V(1, -.02, .06).normalized() if give else (l - r_).normalized().lerp(V(1, -.08, .05), .85).normalized(); b.location = l - dr * 1.25 + V(0, -.12, 0) if not give else r_ - dr * .95 + V(0, -.12, 0); b.rotation_mode = "QUATERNION"; b.rotation_quaternion = dr.to_track_quat("Z", "Y"); bg.location = (l + V(-.05, -.22, -1.20)) if give else V(0, 0, -60)
    s.hooks.append(go); talk(s, m, "shouting", "1506"); s.face(f, -9, "red_terrified_shout"); s.face(f, .55, "red_terrified"); s.face(d, -9, "terrified")
def f1(s): mom_f(s, 0); eye = (-4.4, -11.6, 4); s.light(eye, (-4.6, -4.7, 3.3), [(-4, -5, 3.9), (-6.1, -4.8, 3.8), (-7.6, -5.8, 3.9), (-4, -4.9, 1.5), (-6, -4.8, 1.5), (-5, -4.9, 1.2), (-7.5, -5.7, 1.2)]); s.camk(0, (-4.7, -11.9, 3.9), (-5.00, -4.7, 2.95), 31); s.camk(1.4, (-4.6, -11.5, 3.9), (-4.85, -4.7, 2.95), 31)
def f2(s): mom_f(s, 1); eye = (-5.4, -11.6, 4); s.light(eye, (-5.6, -5, 3.3), [(-4, -5, 3.9), (-6.1, -4.8, 3.8), (-7.6, -5.8, 3.9), (-4, -4.9, 1.5), (-6, -4.8, 1.5), (-5, -4.9, 1.2), (-7.5, -5.7, 1.2)]); s.camk(0, (-5.3, -11.85, 4.0), (-5.55, -4.9, 2.95), 25); s.camk(2.4, (-5.4, -11.7, 4.0), (-5.60, -4.9, 2.95), 25)
# ---------------------------------------------------------------- the exam
def g1(s):      # 11:59
    gone("div_rail"); g, sp = lap("t1158", at_=(.15, .60, TZ), pics=("t1159",)); T = s.b.get("tick", .1); s.hooks.append(lambda t: sp("t1158" if t < T else "t1159")); C = [can(f"c{i}", .85 + .05 * (i % 3), i + 2) for i in range(5)]; [(setattr(o, "location", p), setattr(o.rotation_euler, "z", i * 1.3)) for i, (o, p) in enumerate(zip(C, ((-.92, 1.05, TZ), (-1.15, 1.55, TZ), (1.20, 1.05, TZ), (1.40, 1.60, TZ), (.95, 1.55, TZ))))]
    eye = (.2, 5.0, 4.4); s.light(eye, (.15, .5, 2.6), [(.15, .5, 2.4)]); s.camk(0, (.35, 4.9, 3.9), (.14, .65, 2.45), 38); s.camk(2.8, (.18, 4.1, 3.55), (.14, .65, 2.42), 38)
def g2(s):      # slides in under the pennant
    f = seat(s); L0 = f.root.location.copy(); g, sp = lap("starta", at_=(.15, .20, TZ), rot=180); buzz(s, f, 0, 99, .02)
    for t, x, l, y in ((0, -2.0, 4, 20), (.36, .22, 6, -14), (.52, -.05, 10, 6), (.7, 0, 9, 0), (2.2, 0, 11, 0)): A.zero(f); f.root.location = L0 + V(x, 0, .10 * (x < -1)); f.torso.rotation_euler = RD(l, y, 0); f.head.rotation_euler = RD(2, -y * .5, 0); A.upd(); [hand(f, q, loc(f, k * (1.2 if t < .4 else .62), -.9 if t < .4 else -1.15, 2.5 if t < .4 else 2.0), (0, -.9, .2)) for q, k in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "red_manic"); s.face(f, .5, "red_locked_in"); eye = (.3, -6.6, 4.1); s.light(eye, (.1, 1.4, 3.7), [(.15, 1.8, 3.9)]); s.camk(0, (.4, -6.4, 4.0), (.05, 1.4, 3.65), 36); s.camk(1.8, (.3, -5.6, 4.0), (.12, 1.4, 3.65), 36)
def g3(s):      # the green button
    gone("div_rail"); g, sp = lap("starta", at_=(.15, .55, TZ), pics=("startb",)); T = s.b.get("click", .33); s.hooks.append(lambda t: sp("startb" if T <= t < T + .16 else "starta")); m = FS.pmat("s15_cur", "#FFFFFF", .5, .1); q = SK.empty("cur", (0, 0, 0)); d = FS.pmat("s15_curd", "#111111", .6, 0); P = [(0, 0), (0, -.34), (.085, -.27), (.145, -.40), (.20, -.375), (.145, -.245), (.25, -.24)]
    for k, (mt, y, e) in enumerate(((d, .004, 1.18), (m, 0, 1.))): cx, cz = .10, -.20; n = len(P); vs = [((x - cx) * e + cx, y, (z - cz) * e + cz) for x, z in P]; o = SK._mesh(f"cur_{k}", vs, [(0, 1, 2), (0, 2, 5), (0, 5, 6), (2, 3, 4), (2, 4, 5)], mt, q)
    lid = bpy.data.objects["lap_lid"]; q.parent = lid; q.matrix_parent_inverse = Matrix(); s.hooks.append(lambda t: (setattr(q, "location", V(.62, -.036, .20).lerp(V(.34, -.036, .38), sm(t / max(.05, T - .04)))), setattr(q, "scale", ((.82 if T - .02 <= t < T + .10 else 1.),) * 3)))
    eye = (.2, 5.0, 4.2); s.light(eye, (.15, .5, 2.6), [(.15, .5, 2.4)]); s.camk(0, (.30, 3.7, 3.35), (.15, .55, 2.48), 42); s.camk(T, (.22, 3.2, 3.15), (.15, .55, 2.48), 42); s.camk(T + .08, (.20, 2.9, 3.0), (.15, .55, 2.48), 42); s.camk(1.8, (.18, 2.75, 2.95), (.15, .55, 2.48), 42)
# ---------------------------------------------------------------- the crash
def h1(s):      # 59:59, his face changes over the screen
    f = seat(s); g, sp = lap("timer60", at_=(-.50, -.80, TZ), rot=12, open=100, pics=("timer",)); T = s.b.get("start", 1.2); s.hooks.append(lambda t: sp("timer60" if t < T else "timer"))
    for t, l in ((0, 8), (T, 9), (T + .3, 4), (3, 5)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(-2, 0, -6); A.upd(); [hand(f, q, V(.15 + x * .95, 1.0, TZ + .24), (-x * .2, -1, 0), (0, 0, 1), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "red_locked_in"); s.face(f, T + .06, "red_uhoh"); s.face(f, T + .35, "dazed"); eye = (.2, -6, 4.2); s.light(eye, (0, 1.0, 3.3), [(.15, 1.7, 3.9)]); s.camk(0, (.30, -5.3, 4.1), (-.24, .9, 3.28), 38); s.camk(T, (.25, -4.8, 4.1), (-.24, .9, 3.30), 38); s.camk(2.4, (.2, -4.4, 4.1), (-.24, .9, 3.32), 38)
def h2(s):      # the glow in all five cans runs out
    T = s.b.get("drain", .15); C = []; M_ = FS.pmat("s15_dead", "#3A463D", .6, .1); on = own("s15_neon0.55", NEON, .55, NEON); r = random.Random(1)
    for i, x in enumerate((-.94, -.40, .14, .68, 1.22)):
        a, b = can(f"h{i}", 0, i), can(f"d{i}", 0, i)
        for o in b.children_recursive:
            if o.type == "MESH" and o.data.materials[0] == on: o.data.materials[0] = M_
        for o in (a, b): o.location = (x, -.10 + .12 * (i % 2), TZ); o.scale = (1.15,) * 3
        C.append((a, b, T + i * .11, x, -.10 + .12 * (i % 2)))
    def go(t):
        for i, (a, b, t0, x, y) in enumerate(C):
            off = t >= t0; k = min(1, max(0, (t - t0 - .30 - .05 * i) / .28)); fall = i in (0, 2, 4); a.location.z = -60 if off else TZ      # 1, 3 and 5 topple towards us, 2 and 4 sink in: no can falls through another
            b.location = V(x, y - (.30 * k if fall else -.10 * k), TZ + (.29 * math.sin(1.5708 * k * k) * fall if off else -60 - TZ)); b.rotation_euler = RD(90 * k * k * fall, 0, (9, 0, 4, 0, -9)[i] * k * fall); b.scale = (1.15, 1.15, 1.15 * (1 - .42 * k * (not fall)))
    s.hooks.append(go); eye = (.2, -4.6, 3.6); s.light(eye, (.14, 0, 2.3), [(.14, 0, 2.4)]); s.camk(0, (.35, -5.6, 3.45), (.14, .1, 2.42), 38); s.camk(2.2, (.2, -5.1, 3.25), (.14, .1, 2.38), 38)
def down(s, f, t, z=0): A.zero(f); f.torso.rotation_euler = RD(63, 0, 0); f.head.rotation_euler = RD(-30, 52, 6 + z); A.upd(); hand(f, "R", V(1.55, .25, TZ + .22), (-.1, -1, 0), (0, 0, 1), "flat"); hand(f, "L", V(-1.60, .95, TZ + .22), (.1, -1, 0), (0, 0, 1), "flat"); s.pose(f, t)
def h3(s):      # face first onto the G key
    f = seat(s); T = s.b.get("thud", .22); U = s.b.get("sun", .6); g, sp = lap("g0", at_=(-.78, -.72, TZ), rot=16, open=104, pics=("timer", "g1", "g2", "g3")); s.hooks.append(lambda t: sp("timer" if t < T else ("g0", "g1", "g2", "g3")[min(3, int(max(0, t - T) / .28))])); A.zero(f); f.torso.rotation_euler.x = rad(4); f.head.rotation_euler = RD(8, 0, 0); A.upd(); [hand(f, q, V(.15 + x * .95, .75, TZ + .24), (-x * .2, -1, 0), (0, 0, 1), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, 0); s.pose(f, max(.03, T - .15)); down(s, f, T); down(s, f, T + .08, 4); down(s, f, T + .2); down(s, f, 4, 2)
    s.face(f, -9, "dazed"); s.face(f, T - .06, "dead"); eye = (.6, -5, 3.8); s.light(eye, (.1, .4, 2.9), [(.15, 1.6, 3.8), (.15, -.1, 2.6)]); s.camk(0, (.9, -6.0, 3.8), (-.12, .5, 3.05), 38); s.camk(T, (.9, -5.8, 3.7), (.05, .3, 2.85), 37); s.camk(T + .15, (1.2, -5.7, 3.6), (.14, 0, 2.62), 36); s.camk(2.6, (1.1, -5.3, 3.5), (.14, 0, 2.60), 36)
# ---------------------------------------------------------------- fresh disaster
def gmark(f): g = SK.empty("gm", (0, -f.hd / 2 - .022, f.CH + f.hh * .60), f.head); card("gm_c", .30, .30, "gmark", g, .45); return g
def i1(s):      # evening: he snaps up, a red G on his forehead
    f = seat(s); gmark(f); T = s.b.get("wake", .22); down(s, f, 0); down(s, f, T); g, sp = lap("g3", at_=(-.88, -.75, TZ), rot=22, open=104)
    for t, l, z in ((T + .16, -12, -12), (T + .32, 4, 12), (T + .55, 0, -16), (T + .8, 0, 14), (3, 2, 10)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(-l * .4, 0, z); A.upd(); [hand(f, q, V(.15 + x * 1.0, 1.05, TZ + .24), (-x * .2, -1, 0), (0, 0, 1), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "dead"); s.face(f, T + .08, "terrified_shout"); talk(s, f, "terrified_shout", "1509", frm=T + .1); eye = (.4, -6, 4.1); s.light(eye, (.15, 1, 3.4), [(.15, 1.7, 3.9), (.15, 0, 2.6)]); s.camk(0, (.5, -5.4, 3.7), (.05, .8, 3.0), 40); s.camk(T + .25, (.45, -5.0, 4.0), (.05, 1.2, 3.55), 40); s.camk(2.6, (.4, -4.2, 4.0), (.05, 1.2, 3.58), 40)
def i2(s):      # auto-submitted
    gone("div_rail"); g, sp = lap("g3", pics=("sub",)); T = s.b.get("ding", .05); s.hooks.append(lambda t: sp("g3" if t < T else "sub")); k = can("ck", 1., 5); k.location = (-1.0, 1.15, TZ); eye = (.2, 5.0, 4.4); s.light(eye, (.15, .5, 2.6), [(.15, .5, 2.4)]); s.camk(0, (.32, 4.1, 3.6), (.14, .58, 2.48), 40); s.camk(T + .12, (.28, 3.6, 3.3), (.14, .58, 2.46), 40); s.camk(1.8, (.18, 3.25, 3.15), (.15, .58, 2.45), 40)
def i3(s):      # both hands in his hair
    f = seat(s); gmark(f)
    for i in range(12): t = i * .16; A.zero(f); f.torso.rotation_euler.x = rad(7 + 2 * (i % 2)); f.head.rotation_euler = RD(-7, 0, (7, -7)[i % 2]); A.upd(); M = f.head.matrix_world; [hand(f, q, M @ V(x * (f.hw / 2 + .30), -.36, f.CH + f.hh * .30), (-x * .25, .1, 1), (x, -.3, 0), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    talk(s, f, "terrified_shout", "1509"); eye = (.3, -4, 4); s.light(eye, (.15, 2, 3.9), [(.15, 1.8, 3.9)]); s.camk(0, (.3, -4.2, 4.0), (.15, 2, 3.85), 42); s.camk(.22, (.25, -2.9, 4.0), (.15, 2, 3.9), 42); s.camk(2, (.2, -2.2, 4.0), (.15, 2, 3.94), 42)


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "day" for k in ALL}; KIND.update(d1="dayc", d2="dayc", c1="dayf", e2="dayf", f1="dayf", f2="dayf", i1="room", i2="room", i3="room")
SHOW = {"e2": ["five"], "d2": ["st1"]}
if os.path.exists(HERE + "/words15.json"): W.update(json.load(open(HERE + "/words15.json", encoding="utf-8")))
