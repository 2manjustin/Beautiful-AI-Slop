"""Question One (Episode 18 in the user's numbering): every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../studio/scenes/library"))
from school_moves import *
_p18 = base.place
base.place = lambda kind: PS.classroom(subject="AP EXAM TODAY") if kind == "class" else _p18(kind)
DSKIN, DSLEEVE = C7.SKIN, "#F0652A"      # Devon's hand and jacket
MENU = tuple(f"m{i}" for i in range(7)); DEV = tuple(f"d{i}" for i in range(6))


# ---------------------------------------------------------------- props and people
class Sheet:
    """an exam page, 1.0 x 1.3 times k: stands upright, middle at the zero point, text to -y"""
    def __init__(s, pics, k=1., id="sheet"):
        s.g = SK.empty(id, (0, 0, 0)); s.g["prop"] = "exam"; SK.block(id + "_b", (1.03, .03, 1.33), (0, .02, 0), FS.pmat("pg_pap", "#F6F3EA", .8, 0), s.g, .006); s.O = {}
        for n in pics: c = card(id + n, 1.0, 1.30, n, s.g, .82); c.location.z = -.65; s.O[n] = c
        s.g.scale = (k,) * 3; s.set(pics[0])
    def set(s, n): [setattr(o, "hide_render", q != n) for q, o in s.O.items()]
    def put(s, at, rot=(0, 0, 0)): s.g.location = at; s.g.rotation_euler = RD(*rot); return s
def devon(s, pos, rot=0, table=True):
    f = C7.make("DEVON"); A.place(f, PS.mark(*pos, rot)); table and PS.desk("dk_dev", *pos, rot=rot); return f
def flat(sh, x, y, rot=0, tilt=-90): return sh.put((x, y + Y0, DT + .06 + .60 * math.sin(rad(90 + tilt))), (tilt, 0, rot))      # the page on a desk; tilt -90 = lies flat
def pencil(id="pencil", k=1.): return pen(k, "#F2B632", id)
def page(s, pics, D, col="#F2B632", sleeve="#1E56C8", skin=SKINC, start=.0, still=False, last=None):
    """the page fills up, seen big, with a fist that writes; last = second at which the final picture comes"""
    PS.desk("dk", 0, 1.18, w=5.2, d=4.6); sh = Sheet(pics, 2.75).put((0, 0, DT + 1.55), (-38, 0, 0)); p = pen(1.15, col, "pencil"); h = fist(1.15, sleeve, skin=skin); arm = next(c for c in h.children if c.name == "fist_arm"); arm.rotation_euler = RD(0, 84, -46); sl = next(c for c in arm.children if c.name == "fist_s"); sl.scale.z *= 1.6; sl.location.z = 2.47; n = len(pics); J = [sn(start + max(.1, D - start) * j / n) for j in range(1, n)]      # new lines start between two pictures
    def go(t):
        u = max(0, min(.999, (t - start) / max(.1, D - start))); i = sum(t >= j for j in J) if last is None else (n - 1 if t >= sn(last) else 0); sh.set(pics[i]); r = min(1, max(0, u * n - i)); row = i if last is None else n; z = .42 - .155 * min(5, row + (0 if last is None else 1)); x = -.40 + .74 * r if last is None else -.05 + .45 * sm((t - last + .25) / .5) + .62 * sm((t - last - .30) / .22); A.upd(); w = 0 if still else 1
        q = sh.g.matrix_world @ V(x + .012 * math.sin(qt(t) * 70) * w, -.02, z + .022 * math.sin(qt(t) * 95) * w); p.location = h.location = q; p.rotation_euler = h.rotation_euler = RD(26, 24 + 5 * math.sin(qt(t) * 60) * w, 0)
    s.hooks.append(go); s.light((.3, -6, 5.2), (0, 0, 3.4)); s.camk(0, (.45, -7.0, 5.4), (.10, 0, 3.32), 38); s.camk(D, (.2, -6.1, 5.2), (.10, 0, 3.32), 38)
def scribbles(f, s, x=.34, T=0., sp=17., other=True, lean=13, head=(6, 0, 0)):
    """writes like a machine at his desk; returns nothing, the pencil goes with the right hand"""
    b0 = f.root.matrix_world.translation.copy(); p = pencil("pc" + f.name[:6] + str(len(bpy.data.objects)), .85)
    for i in range(int(s.len / .06) + 3): t = i * .06; b = (-1) ** i; w = 1 if t >= T else 0; A.zero(f); f.torso.rotation_euler = RD(lean, 0, 0); f.head.rotation_euler = RD(head[0], head[1], head[2] + 3 * math.sin(t * 6) * w); A.upd(); hand(f, "R", V(b0.x + x + .09 * b * w, b0.y - .80 + .06 * math.sin(t * 5) * w, DT + .52), (-.75, -.5, -.1), (.2, 0, 1)); hand(f, "L", V(b0.x - .78, b0.y - .76, DT + .20), (.5, -.8, 0), (0, 0, 1)); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(p, "location", f.props["handR"].matrix_world.translation + V(-.34, -.22, -.42)), setattr(p, "rotation_euler", RD(0, 14, 0))))
def showing(f, sh, k=1., off=(0, -.12, .30)):
    """the page follows the middle of both hands"""
    return lambda t: (A.upd(), setattr(sh.g, "location", (f.props["handL"].matrix_world.translation + f.props["handR"].matrix_world.translation) / 2 + V(*off)))
def projector(at, k=1., on=False):
    """overhead projector on a cart: glass plate with light, arm and mirror head. Returns (group, page place)"""
    g = SK.empty("ohp", at); st, dk = FS.pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7), FS.pmat("oh_dark", "#3A3F4A", .4, .25); SK.block("oh_b", (1.7, 1.5, .55), (0, 0, 2.05), FS.pmat("oh_body", "#8E98A8", .4, .25), g, .07); SK.block("oh_g", (1.35, 1.2, .05), (0, 0, 2.35), own("oh_glass", "#FFF6D8", 1.3 if on else .5, "#FFF6D8"), g, .01)
    SK.block("oh_a", (.13, .13, 2.0), (.78, .55, 3.25), dk, g, .03); SK.block("oh_a2", (.95, .12, .12), (.40, .55, 4.2), dk, g, .03); SK.block("oh_h", (.55, .55, .34), (0, .45, 4.15), dk, g, .07); E.cyl("oh_l", .20, .16, (0, .18, 4.12), own("oh_lens", "#FFFFFF", 2., "#FFFFFF"), g, rot=(rad(70), 0, 0), seg=24)
    SK.block("oh_c", (1.9, 1.7, .10), (0, 0, 1.72), dk, g, .03); SK.block("oh_c2", (1.9, 1.7, .10), (0, 0, .55), dk, g, .03); [SK.block("oh_p", (.09, .09, 1.6), (x, y, .92), st, g, .02) for x in (-.85, .85) for y in (-.75, .75)]; [E.sphere("oh_w", .11, (x, y, .11), dk, g, seg=12) for x in (-.85, .85) for y in (-.75, .75)]; g.scale = (k,) * 3; return g
def screen(s, pics, w=5.0, z=1.85):
    """roll-down screen in front of the whiteboard; returns set(picture)"""
    h = w * 1520 / 1400; g = SK.empty("bigscreen", (0, 5.85, z)); SK.block("bs_b", (w + .24, .06, h + .24), (0, .05, h / 2), FS.pmat("oh_dark", "#3A3F4A", .4, .25), g, .02); O = {}
    for n in pics: O[n] = card("bs_" + n, w, h, n, g, .95)
    st = lambda n: [setattr(o, "hide_render", q != n) for q, o in O.items()]; st(pics[0]); return st
def bill(s, f, q="L", off=(0, -.30, .10)):
    b = tenner(); s.hooks.append(lambda t: (A.upd(), setattr(b, "location", f.props["hand" + q].matrix_world.translation + V(*off)), setattr(b, "rotation_euler", RD(0, 9 + 5 * math.sin(t * 9), 0)))); return b


# ---------------------------------------------------------------- 1 hook
def a1(s):      # Leo caught in the first frame: his menu exam in his hands, her jaw drops behind him
    f = leo(s); sh = Sheet(("m6",), 1.24); m = teach((1.62, 1.9), -12); J = s.b.get("jaw", .15); W_ = s.b.get("whip", 1.1); mates(s, [(5, -2.6, 2.2, -10)], "shock")
    for i in range(12): t = i * .13; b = (-1) ** i; A.zero(f); f.torso.rotation_euler = RD(-1, 0, 1.0 * b); f.head.rotation_euler = RD(1, 0, 2 * b); A.upd(); [hand(f, q, V(x * 1.02, -.98, DT + .30 + .02 * b), (-x * .4, -.5, .6), (x * .4, -1, .1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    for t, u in ((0, .5), (J, .5), (J + .14, 1), (J + .5, .85), (3, 1)): A.zero(m); m.torso.rotation_euler = RD(14 - 8 * u, 0, 0); m.head.rotation_euler = RD(8 - 6 * u, 0, 8); A.upd(); [hand(m, q, loc(m, x * 1.0, -.80, 2.45 + .12 * u), (-x * .3, -.5, .7), (0, -1, 0)) for q, x in (("R", 1), ("L", -1))]; s.pose(m, t)
    s.hooks.append(lambda t: sh.put((0, -1.42, DT + .82 + .012 * math.sin(qt(t) * 60)), (-12, 1.6 * math.sin(qt(t) * 23), 0))); s.hooks.append(drops_(f, 4)); s.face(f, -9, "terrified"); s.face(m, -9, "terrified", "OH"); s.light((.3, -7, 4.3), (0, 0, 3.3)); s.camk(0, (.35, -7.4, 4.4), (.22, 0, 3.20), 39); s.camk(W_, (.30, -6.6, 4.35), (.22, 0, 3.24), 39); s.camk(W_ + .10, (-1.2, -6.0, 4.1), (4.4, 0, 3.0), 39)
def a2(s):      # flips it over, alien symbols
    f = leo(s); sh = Sheet(("q1", "q1g"), 1.18); T = s.b.get("flip", .1); mates(s, [(2, -2.9, 1.4, 0), (3, 3.1, 1.5, 0)], "smile"); C_ = sn(T + .10)
    for t, u in ((0, 0), (T + .2, 1), (2, 1.2)): A.zero(f); f.torso.rotation_euler = RD(6 - 8 * u, 0, 0); f.head.rotation_euler = RD(6 - 8 * u, 0, 0); A.upd(); [hand(f, q, V(x * 1.0, -.98, DT + .10), (-x * .4, -.5, .6), (x * .4, -1, .1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.hooks.append(lambda t: (sh.put((0, -1.44, DT + .74), (-14, 180 * 0, 0)), setattr(sh.g, "scale", (1.18 * max(.04, abs(math.cos(math.pi * sm((t - T) / .2)))), 1.18, 1.18)), sh.set("q1" if t < C_ else "q1g" if int(qt(t) / .2 + 1e-6) % 5 != 3 else "q1"))); s.hooks.append(drops_(f, 4)); s.face(f, -9, "smile"); s.face(f, T + .1, "terrified"); eyeline(s, (.35, -7.4, 4.4), (.2, -6.2, 4.3), 1.4, (.3, -7, 4.3), (0, 0, 3.12), 38)


# ---------------------------------------------------------------- 2 alien code
def b1(s):
    PS.desk("dk", 0, 1.18, w=5.2, d=4.6); sh = Sheet(("q1", "q1g"), 2.75).put((0, 0, DT + 1.62), (-26, 0, 0)); s.hooks.append(lambda t: sh.set("q1g" if int(qt(t) / .1667 + 1e-6) % 4 in (1, 2, 3) else "q1")); s.light((.3, -6, 5.0), (0, 0, 3.4)); s.camk(0, (.4, -7.2, 5.0), (.02, 0, 3.42), 38); s.camk(1.9, (.1, -5.8, 4.8), (0, 0, 3.42), 38)
def b2(s):      # in unison
    G = mates(s, [(5, -2.25, 0, 0), (2, 0, 0, 0), (3, 2.25, 0, 0), (9, -1.1, 3.4, 0), (4, 1.2, 3.4, 0)], "locked_in")
    for i, f in enumerate(G[:3]): scribbles(f, s, lean=12, head=(9, 0, 0)); sh = Sheet(("m1",), .78, f"ex{i}"); sh.set("none"); flat(sh, (-2.25, 0, 2.25)[i] - .05, 0)
    s.light((.3, -8, 4.4), (.1, 0, 3.2)); s.camk(0, (.4, -11.6, 4.8), (.05, 0, 3.0), 36); s.camk(1.5, (.3, -10.6, 4.7), (.05, 0, 3.05), 36)
def b3(s):      # one blink
    f = leo(s); T = s.b.get("blink", .5); mates(s, [(2, -2.9, 1.5, 0), (3, 3.0, 1.6, 0)], "locked_in"); sh = Sheet(("q1",), .80); flat(sh, 0, .05)
    for t in (0, 2): A.zero(f); f.torso.rotation_euler = RD(4, 0, 0); f.head.rotation_euler = RD(4, 0, 0); A.upd(); deskhands(f, .88); s.pose(f, t)
    s.face(f, -9, "flat", None, (0, -2)); s.face(f, T, "flat", None, (0, -2), 1.); s.face(f, T + .13, "flat", None, (0, -2)); eyeline(s, (.3, -5.6, 4.2), (.12, -4.0, 4.05), 1.2, (.2, -6, 4.2), (0, 0, 3.45), 40)


# ---------------------------------------------------------------- 3 page two
def c1(s):      # hopeful
    f = leo(s); T = s.b.get("flip", .5); mates(s, [(5, -2.9, 1.0, 0), (4, 3.0, 1.1, 0)], "locked_in"); a, b = Sheet(("q1",), 1.0, "p1"), Sheet(("q2",), 1.0, "p2"); flat(b, 0, .02, 0, -58)
    for t, u in ((0, 0), (T - .12, 0), (T + .16, 1), (3, 1)): A.zero(f); f.torso.rotation_euler = RD(8, 0, 0); f.head.rotation_euler = RD(4, 6 * u, 5 * u); A.upd(); hand(f, "L", V(-.62, -.74, DT + .40).lerp(V(-1.05, -.90, DT + 1.05), u), (.5, -.7, .3), (0, 0, 1)); hand(f, "R", V(.92, -.72, DT + .22), (-.4, -.8, 0), (0, 0, 1)); s.pose(f, t)
    def go(t): u = sm((t - T + .10) / .30); a.put((-.95 * u, Y0 + .02, DT + .38 + .9 * math.sin(math.pi * u) * .6), (-58, -150 * u, 0)); [setattr(o, "hide_render", True) for o in zs(a.g)] if u >= .999 else [setattr(o, "hide_render", False) for o in zs(a.g)]
    s.hooks.append(go); s.face(f, -9, "smirk"); s.face(f, T, "huge_grin"); eyeline(s, (.35, -7.0, 4.7), (.2, -5.9, 4.5), 1.5, (.2, -7, 4.4), (0, 0, 3.02), 38)
def c2(s):      # USING YOUR ANSWER FROM QUESTION 1
    PS.desk("dk", 0, 1.18, w=5.2, d=4.6); T = sn(s.b.get("slam", .4)); sh = Sheet(("q2", "q2r"), 2.75); s.hooks.append(lambda t: (sh.set("q2" if t < T else "q2r"), sh.put((.06 * math.sin(qt(t) * 60) * math.exp(-max(0, t - T) * 9) * (t > T), 0, DT + 1.62), (-26, 0, 0)))); s.light((.3, -6, 5.0), (0, 0, 3.4)); s.camk(0, (.4, -7.4, 5.0), (.02, 0, 3.42), 38); s.camk(T, (.35, -7.2, 5.0), (.02, 0, 3.42), 38); s.camk(T + .10, (.25, -6.2, 4.9), (.02, 0, 3.42), 38); s.camk(1.6, (.2, -5.9, 4.8), (.02, 0, 3.42), 38)
def c3(s):      # hope dies
    f = leo(s); T = s.b.get("drop", .1); mates(s, [(5, -2.9, 1.0, 0), (4, 3.0, 1.1, 0)], "locked_in"); sh = Sheet(("q2r",), 1.0); flat(sh, 0, .02, 0, -58)
    for t, u in ((0, 0), (T, 0), (T + .3, 1), (2, 1.2)): A.zero(f); f.torso.rotation_euler = RD(6 + 7 * u, 0, 0); f.head.rotation_euler = RD(2 + 9 * u, 0, 0); A.upd(); deskhands(f, .98); s.pose(f, t)
    s.face(f, -9, "huge_grin"); s.face(f, T, "uhoh"); s.face(f, T + .45, "dead"); eyeline(s, (.3, -6.8, 4.6), (.2, -5.6, 4.4), 1.3, (.2, -7, 4.4), (0, 0, 3.05), 38)


# ---------------------------------------------------------------- 4 Devon
def pairup(s, G=((9, -3.9, 3.4, 0), (4, 0, 3.6, 0), (5, 3.9, 3.4, 0)), lx=-1.30, dx=1.30, lrot=6, drot=-6): f, d = leo(s, pos=(lx, 0), rot=lrot), devon(s, (dx, 0), drot); mates(s, G, "locked_in"); return f, d
def d1(s):      # ten bucks
    f, d = pairup(s); L_, B = s.b.get("lean", .05), s.b.get("bill", .3); flat(Sheet(("q1",), .78, "e1"), -1.42, 0, 6); flat(Sheet(("blank",), .78, "e2"), 1.42, 0, -6); bill(s, d)
    for i in range(12): t = i * .11; b = (-1) ** i; u = sm((t - L_) / .22); v = sm((t - B + .15) / .16); A.zero(d); d.torso.rotation_euler = RD(6, -11 * u, -10 * u); d.head.rotation_euler = RD(2, 5 * u, -18 * u); A.upd(); hand(d, "L", V(.62, -.85, DT + .30).lerp(V(.02, -1.10, DT + .80 + .04 * b), v), (-.4, -.8, .3), (0, 0, 1)); hand(d, "R", V(1.98, -.80, DT + .22), (-.3, -.9, 0), (0, 0, 1)); s.pose(d, t)
    for t, u in ((0, 0), (B, 0), (B + .25, 1), (2, 1)): A.zero(f); f.torso.rotation_euler = RD(7, 0, 0); f.head.rotation_euler = RD(6 - 4 * u, 0, 20 * u); A.upd(); [hand(f, q, V(-1.36 + x * .74, -.82, DT + .22), (-x * .3, -.9, 0), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    talk(s, d, "smirk", "04", (-5, 0)); [s.face(d, .25 + i * .13, "smirk", VS[i % 6], (-5, 0)) for i in range(6) if not W]; s.face(f, -9, "dead"); s.face(f, B + .1, "flat", None, (6, 0)); eyeline(s, (.2, -9.6, 4.6), (.15, -8.6, 4.5), 1., (.1, -8, 4.4), (.02, 0, 3.12), 37)
def d2(s):      # his exam is blank
    page_ = Sheet(("blank",), 2.75).put((0, 0, DT + 1.55), (-32, 0, 0)); PS.desk("dk", 0, 1.18, w=5.2, d=4.6); p = pencil(k=1.25); h = fist(1.15, DSLEEVE, skin=DSKIN); T = s.b.get("tap", .1)
    def go(t): A.upd(); a = abs(math.sin(max(0, qt(t) - T) * 11)); q = page_.g.matrix_world @ V(.16, -.03 - .10 * a, -.05); p.location = h.location = q; p.rotation_euler = h.rotation_euler = RD(26, 24, 0)
    s.hooks.append(go); s.light((.3, -6, 5.0), (0, 0, 3.4)); s.camk(0, (.4, -6.9, 5.2), (.06, 0, 3.36), 38); s.camk(1.1, (.2, -6.0, 5.1), (.06, 0, 3.36), 38)
def d3(s):      # the look; his ego wakes up
    f = leo(s); T = s.b.get("look", .1); mates(s, [(5, -2.9, 1.4, 0)], "locked_in"); d = devon(s, (2.45, 1.2), -28); flat(Sheet(("q1",), .80), 0, .02)
    for t, u in ((0, 0), (T, 0), (T + .22, 1), (.75, 1), (.95, .2), (2, .1)): A.zero(f); f.torso.rotation_euler = RD(6 - 5 * u, 0, 0); f.head.rotation_euler = RD(3, 4 * u, 24 * u); A.upd(); deskhands(f, .88); s.pose(f, t)
    A.zero(d); d.torso.rotation_euler = RD(5, 0, 0); d.head.rotation_euler = RD(2, 0, -14); A.upd(); [hand(d, q, loc(d, x * .72, -.80, DT + .22 - d.root.location.z), (-x * .3, -.9, 0), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(d, 0)
    talk(s, d, "smirk", "04", (-4, 0)); [s.face(d, i * .13, "smirk", VS[i % 6], (-4, 0)) for i in range(8) if not W]; s.face(f, -9, "flat"); s.face(f, T + .1, "flat", None, (6, 0)); s.face(f, .92, "smirk"); eyeline(s, (.4, -7.8, 4.3), (.35, -6.8, 4.2), 1.3, (.2, -7, 4.3), (.72, 0, 3.32), 37)


# ---------------------------------------------------------------- 5 menu math
def e1(s):      # smirk
    f = leo(s); T = s.b.get("up", .15); p = pencil(k=1.0); mates(s, [(5, -2.9, 1.4, 0), (4, 3.0, 1.5, 0)], "locked_in")
    for t, u in ((0, 0), (T, 0), (T + .2, 1), (2, 1)): A.zero(f); f.torso.rotation_euler = RD(6 - 4 * u, 0, 0); f.head.rotation_euler = RD(3 - 5 * u, 5 * u, 6); A.upd(); hand(f, "R", V(.95, -.75, DT + .45).lerp(V(.90, -.80, DT + 1.10), u), (-.6, -.6, .3), (.2, 0, 1)); hand(f, "L", V(-.90, -.74, DT + .20), (.4, -.8, 0), (0, 0, 1)); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(p, "location", f.props["handR"].matrix_world.translation + V(-.36, -.16, -.50)), setattr(p, "rotation_euler", RD(0, 12 + 4 * math.sin(t * 13), 0)))); talk(s, f, "satisfied", "05"); [s.face(f, .2 + i * .13, "satisfied", VS[i % 6]) for i in range(5) if not W]; eyeline(s, (.35, -5.2, 4.2), (.2, -4.2, 4.1), .9, (.2, -6, 4.3), (.05, 0, 3.52), 40)
def e2(s): page(s, MENU[:4], s.len, start=s.b.get("write", .05))
def e3(s):      # like a machine
    f = leo(s); mates(s, [(5, -2.9, 1.0, 0), (4, 3.0, 1.1, 0)], "shock"); sh = Sheet(MENU[3:6], 1.0); flat(sh, -.05, .02, 0, -58); scribbles(f, s, .38, lean=11, head=(3, 0, 0)); s.hooks.append(lambda t: sh.set(MENU[3 + min(2, int(qt(t) / s.len * 3))])); talk(s, f, "satisfied", "05"); [s.face(f, .1 + i * .13, "satisfied", VS[i % 6]) for i in range(8) if not W]
    m = FS.pmat("pg_dust", "#6B7280", .9, 0); r = random.Random(2); O = [(E.sphere("dust", .03, (0, 0, 0), m, None, seg=8), r.uniform(-1, 1), r.uniform(.6, 1.4), r.uniform(0, 1)) for _ in range(16)]; s.hooks.append(lambda t: [setattr(o, "location", V(.25 + a * .5 * ((t * 2.2 + p_) % 1), -1.35 - .3 * ((t * 2.2 + p_) % 1), DT + .35 + v * ((t * 2.2 + p_) % 1) - 1.4 * ((t * 2.2 + p_) % 1) ** 2)) for o, a, v, p_ in O]); eyeline(s, (.35, -6.6, 4.7), (.2, -5.6, 4.5), 1.2, (.2, -7, 4.4), (0, 0, 3.02), 38)
def e4(s): page(s, ("m5", "m6"), s.len, last=s.b.get("x", .4))


# ---------------------------------------------------------------- 6 Devon copies
def f1(s):      # his eyes light up
    d = devon(s, (0, 0)); T = s.b.get("light", .7); mates(s, [(5, -2.9, 1.5, 0), (3, 3.0, 1.6, 0)], "locked_in"); m = own("qo_star", "#FFD23C", 1.4, "#FFD23C"); G = []
    for x in (-1, 1): g = SK.empty("spark", (0, 0, 0), d.head); [setattr(SK.block("sp", (.30, .02, .055), (0, 0, 0), m, g, .008), "rotation_euler", RD(0, a, 0)) for a in (0, 45, 90, 135)]; G.append((g, x))
    for t, u in ((0, 0), (T, 0), (T + .14, 1), (2, 1)): A.zero(d); d.torso.rotation_euler = RD(7 - 8 * u, 0, 0); d.head.rotation_euler = RD(5 - 7 * u, 0, -14); A.upd(); [hand(d, q, V(x * .85, -.78, DT + .22 + .35 * u), (-x * .3, -.8, .4 * u), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(d, t)
    s.hooks.append(lambda t: [(setattr(g, "location", V(x * .60, -d.hd / 2 - .10, d.CH + d.hh * .70)), setattr(g, "scale", (max(.01, .72 * sm((t - T) / .12) * (1 + .22 * math.sin(t * 16 + x))),) * 3), setattr(g, "rotation_euler", RD(0, 90 * t * x, 0))) for g, x in G]); s.face(d, -9, "confused", None, (-5, -2)); s.face(d, T, "huge_joy" if 0 else "huge_grin", None, (-4, 0)); eyeline(s, (.35, -6.2, 4.3), (.2, -4.9, 4.2), 1.3, (.2, -7, 4.3), (0, 0, 3.38), 39)
def f2(s):      # cranes his neck
    f, d = pairup(s); C_ = s.b.get("crane", .05); sh = Sheet(("m6",), .92, "e1"); flat(sh, -1.36, .02, 6, -62); flat(Sheet(("d1",), .78, "e2"), 1.42, 0, -6); scribbles(f, s, .38, lean=9, head=(5, 0, -8))
    for i in range(12): t = i * .1; u = sm((t - C_) / .3); b = (-1) ** i; A.zero(d); d.torso.rotation_euler = RD(10 * u, -15 * u, -14 * u); d.head.rotation_euler = RD(6, 6 * u, -26 * u + 2 * b); A.upd(); hand(d, "L", V(.55, -.88, DT + .24), (.2, -.9, 0), (0, 0, 1)); hand(d, "R", V(1.78 + .08 * b, -.84 + .05 * math.sin(t * 5), DT + .52), (-.75, -.5, -.1), (.2, 0, 1)); s.pose(d, t)
    p = pen(.85, "#2F7A4B", "pencil_d"); s.hooks.append(lambda t: (A.upd(), setattr(p, "location", d.props["handR"].matrix_world.translation + V(-.34, -.22, -.42)), setattr(p, "rotation_euler", RD(0, 14, 0))))      # he copies while he looks: the green pencil of f3
    s.face(f, -9, "smirk"); s.face(d, -9, "locked_in", None, (-6, -2)); eyeline(s, (.15, -9.2, 4.7), (.05, -8.0, 4.6), 1., (.1, -8, 4.4), (-.02, 0, 3.10), 37)
def f3(s): page(s, DEV, s.len, "#2F7A4B", DSLEEVE, DSKIN)


# ---------------------------------------------------------------- 7 impressed
def g1(s):      # both pages
    m = teach((0, .2), 0); a, b = Sheet(("m6",), 1.12, "e1"), Sheet(("d5",), 1.12, "e2"); T = s.b.get("gasp", .05)
    for i in range(8): t = i * .17; u = sm((t - T) / .2); w = (-1) ** i; A.zero(m); m.torso.rotation_euler = RD(5 - 7 * u, 0, 0); m.head.rotation_euler = RD(4 - 5 * u, 0, 9 * w * u); A.upd(); [hand(m, q, loc(m, x * 1.22, -1.0, 1.92 + .05 * w * x), (-x * .2, -.6, .6), (x * .3, -1, .1)) for q, x in (("R", 1), ("L", -1))]; s.pose(m, t)
    s.hooks.append(lambda t: (A.upd(), a.put(m.props["handL"].matrix_world.translation + V(.50, -.34, .58), (-6, -5, 0)), b.put(m.props["handR"].matrix_world.translation + V(-.50, -.36, .58), (-6, 5, 0)))); talk(s, m, "huge_joy", "07"); s.face(m, -9, "shock"); [s.face(m, .1 + i * .13, "shock", VS[i % 6]) for i in range(7) if not W]; eyeline(s, (.3, -7.0, 4.1), (.2, -6.2, 4.1), 1., (.2, -7, 4.2), (.02, 0, 3.22), 39)
def g2(s):      # side by side
    a, b = Sheet(("m6",), 1.95, "e1"), Sheet(("d5",), 1.95, "e2"); a.put((-1.02, 0, 3.9), (-4, -3, 0)); b.put((1.02, -.05, 3.8), (-4, 3, 0)); s.hooks.append(lambda t: (a.put((-1.02, 0, 3.92 + .03 * math.sin(t * 5)), (-4, -3 + math.sin(t * 4), 0)), b.put((1.02, -.05, 3.82 + .03 * math.sin(t * 5 + 1)), (-4, 3 + math.sin(t * 4 + 1), 0)))); m = FS.pmat("vn_skin", SKINC, .42, .15, sss=.1)
    for x, z in ((-1.35, 2.62), (1.35, 2.52)): SK.block("thb", (.40, .34, .66), (x, -.16, z + .10), m, None, .16, 6); SK.block("thb2", (.66, .50, .70), (x + .12 * (1 if x > 0 else -1), .20, z - .20), m, None, .18, 5); setattr(SK.block("thc", (.92, .74, 3.6), (x + .30 * (1 if x > 0 else -1), .30 - 1.45, z - .55 - 1.28), FS.pmat("qo_card", "#6B4FA0", .8, 0), None, .16), "rotation_euler", RD(-48, 0, 0))
    s.light((.3, -6, 4.4), (0, 0, 3.8)); s.camk(0, (.35, -8.7, 4.2), (0, 0, 3.55), 38); s.camk(1.7, (.1, -7.9, 4.1), (0, 0, 3.60), 38)
def g3(s):      # everybody else is blank
    T = s.b.get("shrug", .15); G = mates(s, [(5, -2.25, 0, 0), (2, 0, 0, 0), (3, 2.25, 0, 0), (9, -1.1, 3.4, 0), (4, 1.2, 3.4, 0)], "dead")
    for i, f in enumerate(G[:3]):
        x0 = (-2.25, 0, 2.25)[i]; sh = Sheet(("blank",), .95, f"ex{i}")
        for t, u in ((0, 0), (T + .06 * i, 0), (T + .06 * i + .2, 1), (3, 1)): A.zero(f); f.torso.rotation_euler = RD(6 - 6 * u, 0, 0); f.head.rotation_euler = RD(3, 8 * u * (-1) ** i, 0); A.upd(); [hand(f, q, V(x0 + x * .66, -.86, DT + .24 + .32 * u), (-x * .4, -.6, .5 * u), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
        s.hooks.append(lambda t, sh=sh, x0=x0, i=i: sh.put((x0, -1.18, DT + .22 + .40 * sm((t - T - .06 * i) / .2)), (-62 + 50 * sm((t - T - .06 * i) / .2), 0, 0)))
    s.light((.3, -8, 4.4), (.1, 0, 3.2)); s.camk(0, (.4, -11.6, 4.7), (.05, 0, 3.0), 36); s.camk(1.6, (.3, -10.4, 4.6), (.05, 0, 3.05), 36)


# ---------------------------------------------------------------- 8 fist bump
def h1(s):
    f, d = pairup(s, ((9, -3.9, 3.4, 0), (5, 3.9, 3.4, 0)), lrot=16, drot=-16); B, F_ = s.b.get("bump", .35), sn(s.b.get("flash", 1.18))
    for t, u in ((0, 0), (B - .16, -.12), (B, 1), (B + .10, .82), (B + .2, .95), (3, .9)):
        for p, x in ((f, -1), (d, 1)): A.zero(p); p.torso.rotation_euler = RD(5, 7 * x * -1 * max(0, u), 0); p.head.rotation_euler = RD(1, 0, -14 * x); A.upd(); hand(p, "R" if x < 0 else "L", V(x * .75, -.85, DT + .55).lerp(V(x * .66, -1.05, DT + 1.05), u), (-x, -.12, .1), (0, 0, 1), "slab"); hand(p, "L" if x < 0 else "R", V(x * 1.98, -.78, DT + .22), (-x * -.1, -.9, 0), (0, 0, 1)); s.pose(p, t)
    m = own("qo_star", "#FFD23C", 1.4, "#FFD23C"); g = SK.empty("spark", (0, -1.35, DT + 1.05)); [setattr(SK.block("sp", (.95, .02, .09), (0, 0, 0), m, g, .01), "rotation_euler", RD(0, a, 0)) for a in (0, 45, 90, 135)]; s.hooks.append(lambda t: setattr(g, "scale", (lambda k: k if k > .45 else .001)(math.sin(math.pi * max(0, min(1, (t - B) / .22)))) * V(1, 1, 1)))
    eye, at = V(.12, -8.6, 4.5), V(0, 0, 3.12); fl = SK.block("flash", (3, .02, 3), eye + (at - eye).normalized() * 1.0, own("qo_flash", "#FFFFFF", 3., "#FFFFFF"), None, 0); s.hooks.append(lambda t: setattr(fl, "hide_render", t < F_)); talk(s, d, "huge_grin", "08"); [s.face(d, .15 + i * .13, "huge_grin", VS[i % 6]) for i in range(7) if not W]; s.face(f, -9, "smirk"); s.light((.1, -8, 4.4), at); s.camk(0, (.15, -9.4, 4.55), at, 37); s.camk(F_ - .1, eye, at, 37)


# ---------------------------------------------------------------- 9 projector karma
def i1(s):      # she lays it on the glass
    m = teach((-1.15, .55), 38); projector((.85, -.2, 0), 1., True); st = screen(s, ("off", "board")); L_ = s.b.get("lay", .35); sh = Sheet(("m6",), .95); C_ = sn(s.len - .30)
    for i in range(18): t = i * .12; u = sm((t - L_ + .1) / .3); b = (-1) ** i; A.zero(m); m.torso.rotation_euler = RD(4 + 8 * u, 0, 6 * u); m.head.rotation_euler = RD(-1, 3 * b, -30 + 10 * u); A.upd(); hand(m, "R", V(.10, -.85, 3.35).lerp(V(.32, -.55, 2.62), u), (.7, -.5, -.1 * u), (0, 0, 1)); hand(m, "L", loc(m, -.95, -.75, 2.45 + .12 * b * u), (.1, -.8, .5), (0, .3, -1), "flat"); s.pose(m, t)
    def go(t): A.upd(); u = sm((t - L_ + .1) / .3); h = m.props["handR"].matrix_world.translation; sh.put((h + V(.36, -.60, .58)).lerp(V(.85, -.22, 2.42), u), (-8 - 74 * u, 0, 0)); st("off" if t < C_ else "board")
    s.hooks.append(go); talk(s, m, "huge_grin", "09"); [s.face(m, .5 + i * .13, "smile", VS[i % 6]) for i in range(12) if not W]; eyeline(s, (.3, -9.6, 4.6), (.2, -8.6, 4.5), 2., (.2, -8, 4.4), (0, 0, 3.25), 37)
def i2(s):      # ten feet tall
    st = screen(s, ("board",), 5.2, 1.7); G = [kid(i, (x, 1.0, 0), 180, "shock", True, 1.31) for k, (i, x) in enumerate(())]; s.light((.3, -5, 5.0), (0, 5, 4.6)); s.camk(0, (.4, -8.5, 4.3), (0, 5.8, 4.35), 40); s.camk(1., (.1, -6.4, 4.4), (0, 5.8, 4.45), 40)
def i3(s):      # Devon freezes, Leo sinks
    f, d = pairup(s, ((9, -3.9, 3.0, 0), (4, 0, 3.4, 0), (5, 3.9, 3.0, 0))); T = s.b.get("freeze", .05); flat(Sheet(("d5",), .78, "e2"), 1.42, 0, -6)
    for t, u in ((0, 0), (T, 0), (T + .16, 1), (2, 1)): A.zero(d); d.torso.rotation_euler = RD(5 - 9 * u, 0, 0); d.head.rotation_euler = RD(-2 * u, 0, 0); A.upd(); [(hand(d, q, d.head.matrix_world @ V(x * .86, -.34, -.12), None, (0, 0, 1), "flat"), d.reach(q, d.head.matrix_world @ V(x * .86, -.34, -.12), (x * .22, -.6, -1.)), d.orient_hand(q, (-x * .1, -.1, 1), (x, 0, 0))) if u > .5 else hand(d, q, V(1.36 + x * .74, -.82, DT + .22), (-x * .3, -.9, 0), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(d, t); A.zero(f); f.torso.rotation_euler = RD(4 + 10 * u, 0, 0); f.head.rotation_euler = RD(3 + 5 * u, 0, 0); A.upd(); [hand(f, q, V(-1.36 + x * .74, -.82, DT + .22), (-x * .3, -.9, 0), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(d, -9, "huge_grin"); s.face(d, T, "terrified", "AH"); s.face(f, -9, "smirk"); s.face(f, T + .1, "uhoh"); s.hooks.append(drops_(d, 5)); eyeline(s, (.1, -9.2, 4.5), (.05, -7.9, 4.4), .9, (.1, -8, 4.4), (0, 0, 3.12), 37)
def i4(s):      # = X
    st = screen(s, ("board",), 5.0, 2.55); C_ = sn(s.b.get("x", 1.05)); f, d = leo(s, pos=(-1.50, -1.0), rot=4), devon(s, (1.50, -1.0), -4)
    for p, x in ((f, -1), (d, 1)):
        b0 = p.root.matrix_world.translation.copy()
        for t, u in ((0, 0), (C_, .3), (C_ + .1, 1), (3, 1)): A.zero(p); p.torso.rotation_euler = RD(6 + 8 * u, 0, 0); p.head.rotation_euler = RD(4 + 5 * u, 0, 0); A.upd(); [hand(p, q, V(b0.x + y * .74, b0.y - .80, DT + .22), (-y * .3, -.9, 0), (0, 0, 1)) for q, y in (("R", 1), ("L", -1))]; s.pose(p, t)
    s.face(f, -9, "dead"); s.face(d, -9, "terrified"); s.hooks.append(drops_(d, 4)); s.light((.2, -7, 4.6), (0, -1., 3.4)); s.camk(0, (.15, -11.4, 6.5), (0, 2, 4.35), 36); s.camk(C_, (.12, -11.0, 6.5), (0, 2, 4.35), 36); s.camk(C_ + .08, (.1, -10.4, 6.4), (0, 2, 4.4), 36); s.camk(1.5, (.1, -10.2, 6.4), (0, 2, 4.4), 36)


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "class" for k in ALL}; KIND.update({k: "front" for k in ("g1", "g2", "i1", "i2", "i4")})
import kinetics      # camera life and room for the captions: guide of 2026-12-26
ALL = kinetics.live(ALL, dict(a1=dict(up=.07, hit=("jaw",)), c2=dict(up=.10, wide=.92, hit=("slam",)), c3=dict(up=.05), d1=dict(up=.03), e2=dict(up=.05), e4=dict(up=.10, hit=("x",)), f3=dict(up=.05), g1=dict(up=.12), g2=dict(up=.03),
                              h1=dict(hit=("bump",)), i2=dict(up=.11, wide=.94, snap="on"), i3=dict(hit=("freeze",)), i4=dict(up=.03, hit=("x",))))
SHOW = {}; FINE = {}
if os.path.exists(HERE + "/words_qo.json"): W.update(json.load(open(HERE + "/words_qo.json", encoding="utf-8")))
