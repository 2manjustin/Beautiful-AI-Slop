"""What Page Are We On? (Episode 17 in the user's numbering): every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../studio/scenes/library"))
from school_moves import *
X = .15      # middle of Booth Four
def bard(s, f, T=0., low=0.):
    """he reads like an actor: the tape high in his right hand, the left arm sweeps out"""
    for i in range(12):
        t = i * .25; u = sm((t - T) / .4); a = math.sin(t * 2.4); A.zero(f); f.torso.rotation_euler = RD(-5 * u, 0, -4 * a); f.head.rotation_euler = RD(-5 * u + 3 * a, 0, 10); A.upd(); ear(f, "R", loc(f, 1.18, -.62, 3.62 - low + .06 * a), (-.2, -.5, .8), (.9, 0, .2)); hand(f, "L", loc(f, -.95, -.6, 2.3).lerp(loc(f, -1.42, -.75, 3.05 + .16 * a), u), (-.6, -.6, .5), (0, .3, -1), "flat"); s.pose(f, t)


# ---------------------------------------------------------------- 1 hook
def a1(s):      # Leo caught in the first frame: the graded receipt in his hand, the teacher claps in tears on one side, Mom storms up on the other
    te = teach((-1.42, 1.5), 12); f = leo(s, True, (-.05, 0), 0, False); m = CK.make("mom"); A.place(m, dict(pos=(1.40, 1.5, 0), rot=-14, seated=False)); tp = Tape(("recB",), 1.42); hang(s, f, tp, "R", (-.02, -.50, .16), lambda t: (2, 3 * math.sin(qt(t) * 21) + 11 * math.exp(-max(0, t - 1.62) * 5) * math.sin(max(0, t - 1.62) * 22), 0)); W_ = s.b.get("whip", 2.)
    clapping(s, te, 0, .40, 4); s.hooks.append(tear(te)); s.face(te, -9, "smile")
    for i in range(18): t = i * .18; b = (-1) ** i; u = sm((t - .60) / .15) * (1 - sm((t - 1.75) / .15)); A.zero(f); k = sm((t - 1.60) / .12); f.torso.rotation_euler = RD(-3 + 4 * k, 4 * k, 1.2 * b); f.head.rotation_euler = RD(3, -5 * k, 13 * u + 1.5 * b); A.upd(); hand(f, "R", loc(f, .84, -.98, 2.56 + .03 * b), (-.3, -.5, .8), (0, -1, 0)); hand(f, "L", loc(f, -.80, -.95, 2.30 + .03 * b), (.3, -.5, .8), (0, -1, 0)); s.pose(f, t)
    M0 = m.root.location.copy(); GR = 1.62      # she leans in at once, then her hand clamps on his shoulder
    for t in sorted([i * .18 for i in range(18)] + [.09, GR - .08, GR, GR + .06, GR + .14]): b = math.sin(t * 17); a = sm(t / .30); v = sm((t - GR + .08) / .14); A.zero(m); m.root.location = M0 + V(.10 * v, .25 * (1 - a) - .62 * v, 0); m.torso.rotation_euler = RD(2 + 7 * a + 5 * v + 1.5 * b, 0, 0); m.head.rotation_euler = RD(3, 0, 4 * b); A.upd(); ear(m, "R", loc(m, .95, -.55, 3.35 + .10 * b), (-.1, -.4, .9), (.9, 0, .2)); hand(m, "L", loc(m, -.80, -.75, 2.3).lerp(V(.84, -.50, 3.10), v), (-.6, -.7, -.2 * v), (0, -.3 * v, 1)); s.pose(m, t)
    s.face(m, -9, "furious")      # mouth shut: the voice is Leo's
    s.face(f, -9, "terrified"); s.face(f, .60, "terrified", None, (5, 0)); s.face(f, 1.75, "terrified"); s.hooks.append(drops_(f, 4)); s.light((.2, -7, 4.3), (0, 0, 3.5)); s.camk(0, (.10, -7.3, 4.1), (.02, 0, 3.22), 38); s.camk(1.62, (.10, -6.9, 4.1), (.02, 0, 3.25), 38); s.camk(1.66, (.24, -6.5, 4.08), (.16, 0, 3.14), 38); s.camk(W_, (.24, -6.2, 4.08), (.16, 0, 3.17), 38); s.camk(W_ + .10, (-1.2, -5.4, 4.1), (4.6, 0, 3.0), 38)
def a2(s):      # locked in fake eye contact with the desk
    f = leo(s); mates(s, [(2, -2.9, .5, 0), (3, 3.2, .7, 0), (0, -2.0, 3.6, 0)], "smile"); g, _ = pad(.72); g.location = (0, Y0, DT + .06); g.rotation_euler.z = rad(4)
    for t, u in ((0, 0), (.4, .6), (2, 1)): A.zero(f); f.torso.rotation_euler = RD(7 + 3 * u, 0, 0); f.head.rotation_euler = RD(9 + 3 * u, 0, 0); A.upd(); deskhands(f, .92); s.pose(f, t)
    s.face(f, -9, "locked_in", None, (0, -4)); s.hooks.append(drops_(f, 2)); eyeline(s, (.35, -7.0, 4.5), (.2, -5.6, 4.35), 1.3, (.3, -7, 4.3), (0, 0, 3.0), 38)


# ---------------------------------------------------------------- 2 last night, this morning
def b1(s):      # 300 rangoons
    f = CK.make("leo"); A.place(f, s.S["marks"]["booth4_leo"]); gone("div_rail"); r = random.Random(3); n = 0
    for lay in range(6):
        for i in range(8 - lay): 
            for q in range(3 if lay < 3 else 2): P6.rangoon(f"rg{n}", None, (X + (i - (7 - lay) / 2) * .40 + r.uniform(-.05, .05), -.55 + q * .42 + r.uniform(-.05, .05), TZ + .02 + lay * .22), r.uniform(0, 90), 1.); n += 1
    s.S["warm"] = 1; k1 = P6.rangoon("rg_h", None, (0, 0, 0), 20, 1.05)
    for i in range(8): t = i * .3; u = (1 - math.cos(t * 3.4)) / 2; A.zero(f); f.torso.rotation_euler = RD(6 + 4 * u, 0, 0); f.head.rotation_euler = RD(4 + 16 * u, 5 * u, 0); A.upd(); hand(f, "R", V(X + 1.08, .45, TZ + 1.05 - .10 * u), (-.3, -.7, .5), (.3, .2, 1)); hand(f, "L", V(X - 1.10, .62, TZ + .60), (.2, -.9, 0), (0, 0, 1)); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(k1, "location", f.props["handR"].matrix_world.translation + V(-.10, -.20, .26)))); s.face(f, -9, "dead"); s.face(f, 1.0, "dead", None, (0, 0), .6); eye = (.2, -6, 4.3); s.light(eye, (X, 1.0, 3.5), [(X, 1.7, 3.9)]); s.camk(0, (.35, -6.2, 4.5), (X, .9, 3.22), 38); s.camk(2, (.2, -5.3, 4.4), (X, .9, 3.26), 38)
def b2(s):      # hands shoot up
    T = s.b.get("up", .12); G = mates(s, [(5, -2.25, 0, 0), (2, 0, 0, 0), (3, 2.25, 0, 0), (9, -1.1, 3.4, 0), (4, 1.2, 3.4, 0)], "huge_grin")
    for j, f in enumerate(G[:3]):
        b0 = f.root.matrix_world.translation.copy(); d = .07 * j
        for i in range(9): t = i * .15; u = sm((t - T - d) / .14); w = math.sin(t * 13 + j) * u; A.zero(f); f.torso.rotation_euler = RD(3 - 6 * u, 0, (-4 * w)); f.head.rotation_euler = RD(-6 * u, 3 * w, 0); A.upd(); hand(f, "R", V(b0.x + .70, b0.y - .72, DT + .20).lerp(loc(f, .82 + .05 * w, -.30, 4.05 - f.root.location.z + .55), u), (-.3, -.8, .0) if u < .5 else (.1 * w, -.1, 1), (0, 0, 1) if u < .5 else (.2, 1, 0), "mitt" if u < .5 else "flat"); hand(f, "L", V(b0.x - .70, b0.y - .72, DT + .20), (.4, -.8, 0), (0, 0, 1)); s.pose(f, t)
    s.camk(0, (.4, -11.8, 4.5), (.10, 0, 3.15), 36); s.camk(1.5, (.3, -10.8, 4.4), (.10, 0, 3.25), 36); s.light((.3, -8, 4.4), (.15, 0, 3.4))
def b3(s):      # glazed eyes
    f = leo(s); mates(s, [(2, -2.9, 1.5, 0), (3, 3.0, 1.6, 0)], "smile"); T = s.b.get("blink", .35)
    for t, u in ((0, 0), (1, 1), (2.5, 1.6)): A.zero(f); f.torso.rotation_euler = RD(6 + 2 * u, 0, 0); f.head.rotation_euler = RD(5 + 3 * u, 3 * u, 0); A.upd(); deskhands(f, .88); s.pose(f, t)
    s.face(f, -9, "dead", None, (0, -2)); s.face(f, T, "dead", None, (0, -2), .9); s.face(f, T + .25, "dead", None, (0, -2)); s.light((.2, -6, 4.2), (0, 0, 3.5)); s.camk(0, (.3, -5.2, 4.15), (0, 0, 3.42), 40); s.camk(1.8, (.12, -3.7, 4.05), (0, 0, 3.58), 40)


# ---------------------------------------------------------------- 3 fake notes
def c1(s):      # death-grip
    f = leo(s); mates(s, [(5, -2.9, .9, 8), (4, 3.0, 1.0, -8)], "smile"); g, st = pad(.86, ("pg0", "pg1", "pg2", "pg3")); g.location = (-.05, Y0 + .02, DT + .06); p = pen(.95); T = s.b.get("grip", .9)
    for i in range(26): t = i * .09; b = (-1) ** i; u = sm((t - T) / .15); A.zero(f); f.torso.rotation_euler = RD(13, 0, 0); f.head.rotation_euler = RD(3, 0, 6 * math.sin(t * 5)); A.upd(); hand(f, "R", V(.42 + .10 * b * u, -.78, DT + .55), (-.75, -.5, -.1), (.2, 0, 1)); hand(f, "L", V(-.78, -.74, DT + .20), (.5, -.8, 0), (0, 0, 1)); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(p, "location", f.props["handR"].matrix_world.translation + V(-.38, -.24, -.46)), setattr(p, "rotation_euler", RD(0, 14, 0)), st(f"pg{min(3, max(0, int(qt(t - T) * 5)))}"))); s.face(f, -9, "locked_in", None, (-6, 0)); s.face(f, .5, "locked_in", None, (6, 0)); s.face(f, T, "locked_in", None, (0, -3)); s.hooks.append(drops_(f, 2)); eyeline(s, (.35, -6.4, 4.7), (.2, -5.3, 4.5), 2.0, (.2, -7, 4.4), (0, -.2, 2.95), 38)
def c2(s):      # zig-zags
    PS.desk("dk", 0, 1.18, w=5.2, d=4.6); K_ = 2.9; pics = tuple(f"pg{i}" for i in range(9)); g, st = pad(K_, pics); g.location = (0, 0, DT + 1.52); g.rotation_euler.x = rad(50); g2, _ = pad(K_, ("full",), "pad2"); g2.location = (-1.3, .95, DT + 1.45); g2.rotation_euler = RD(50, 0, 11); p = pen(1.15); h = fist(1.15); arm = next(c for c in h.children if c.name == "fist_arm"); arm.rotation_euler = RD(0, 84, -46); sl = next(c for c in arm.children if c.name == "fist_s"); sl.scale.z *= 1.6; sl.location.z = 2.47; D = s.len; J = [sn(D * (j / 13 - .06) / .94) for j in range(1, 13)]      # new lines start between two pictures
    def go(t):
        k = min(1, .06 + .94 * t / D); st(f"pg{min(8, max(0, int(qt(t) / D * 8.6)))}"); row_ = sum(t >= j for j in J); r = min(1, max(0, k * 13 - row_)); x = (-.38 + .75 * r) + .02 * math.sin(qt(t) * 60); y = .65 - (140 + row_ * 88) / 1000 + .03 * math.sin(qt(t) * 90); A.upd(); q = g.matrix_world @ V(x, y, .05); p.location = h.location = q; p.rotation_euler = h.rotation_euler = RD(18, 24 + 5 * math.sin(qt(t) * 60), 0)
    s.hooks.append(go); s.light((.3, -6, 5.2), (0, 0, 3.4)); s.camk(0, (.5, -6.4, 6.0), (.10, 0, 3.40), 38); s.camk(D, (.2, -5.6, 5.7), (.10, 0, 3.30), 38)


# ---------------------------------------------------------------- 4 called on
def d1(s):      # she stops at his desk and points
    f = leo(s, pos=(-.75, .6), rot=8); m = teach((1.62, -.55), -46); mates(s, [(0, -3.6, 1.6, 0), (5, 2.6, 3.4, 0)], "smile"); g, _ = pad(.72); g.location = (-.75, .6 + Y0, DT + .06); P = s.b.get("point", 1.)
    for i in range(14): t = i * .16; u = sm((t - P + .22) / .16); w = min(1, t / .16); A.zero(m); m.torso.rotation_euler = RD(3 + 9 * u, 0, 8 * u); m.head.rotation_euler = RD(4, 0, -6); A.upd(); hand(m, "L", loc(m, -.12, -1.0, 2.30).lerp(loc(m, -.42, -1.55, 3.05), u), (-.1, -1, .05), (0, 0, 1), "slab" if u > .5 else "mitt"); hand(m, "R", loc(m, 1.0, -.25, 1.95), (-.6, -.2, -.5)); s.pose(m, t)
    for t, u in ((0, 0), (.2, 0), (.34, 1), (3, .9)): A.zero(f); f.torso.rotation_euler = RD(10 - 13 * u, 0, 0); f.head.rotation_euler = RD(12 - 14 * u, 0, 14 * u); A.upd(); deskhands(f, .85); s.pose(f, t)
    talk(s, m, "smile", "04"); [s.face(m, .3 + i * .14, "smile", VS[i % 6]) for i in range(11) if not W]; s.face(f, -9, "locked_in", None, (0, -4)); s.face(f, .22, "terrified"); s.light((.2, -8, 4.3), (.3, 0, 3.4)); s.camk(0, (.45, -8.9, 4.4), (.35, 0, 3.12), 37); s.camk(2, (.4, -7.8, 4.35), (.35, 0, 3.18), 37)
def d2(s):      # dangerous smile
    m = teach((0, .2), 0); L_ = s.b.get("lean", .05)
    for i in range(9): t = i * .18; b = (-1) ** i; u = sm((t - L_) / .3); A.zero(m); m.torso.rotation_euler = RD(3 + 10 * u, 0, 0); m.head.rotation_euler = RD(-1, 6 * u, 3 * b); A.upd(); hand(m, "L", loc(m, -.72, -1.25, 2.55 + .08 * b), (.1, -1, .25), (0, 0, 1), "slab"); hand(m, "R", loc(m, 1.0, -.25, 1.95), (-.6, -.2, -.5)); s.pose(m, t)
    talk(s, m, "menacing", "04"); [s.face(m, i * .14, "menacing", VS[i % 6]) for i in range(8) if not W]; eyeline(s, (.3, -6.0, 3.9), (.15, -4.8, 3.9), 1.3, (.2, -7, 4.2), (.02, 0, 3.55), 40)
def d3(s):      # everybody looks at him
    f = leo(s); G = mates(s, [(2, -2.6, .5, 45), (4, 2.7, .5, -45), (0, -1.75, 3.2, 25), (3, 1.9, 3.2, -25)], "curious" if 0 else "smile"); T = s.b.get("turn", .05)
    for t, u in ((0, 0), (.3, 1), (1, 1)): A.zero(f); f.torso.rotation_euler = RD(-4 * u, 0, 0); f.head.rotation_euler = RD(-2, 0, 0); A.upd(); deskhands(f, .85); s.pose(f, t)
    s.hooks.append(lambda t: [setattr(q.head.rotation_euler, "z", rad(a * sm((t - T) / .12))) for q, a in zip(G, (45, -45, 25, -25))]); s.face(f, -9, "terrified"); s.hooks.append(drops_(f, 5)); eyeline(s, (.3, -8.0, 4.5), (.15, -6.4, 4.35), .7, (.2, -8, 4.4), (0, 0, 3.22), 37)


# ---------------------------------------------------------------- 5 panic
def e1(s):      # 404
    f = leo(s); c = SK.empty("err", (0, .1, 5.62)); SK.block("er_b", (2.30, .10, 1.55), (0, .06, 0), own("pg_err", "#101826", .4, "#101826"), c, .06); q = card("er_f", 2.18, 1.4533, "e404", c, .9); q.location.z = -.727; T = s.b.get("err", .05)
    s.hooks.append(lambda t: (setattr(c, "scale", (max(.01, sm((t - T) / .12) * (1 + .12 * math.exp(-max(0, t - T - .1) * 14) * math.sin(max(0, t - T) * 30))),) * 3), setattr(c, "rotation_euler", RD(0, 3 * math.sin(qt(t) * 11), 0))))
    for t, u in ((0, 0), (.5, 1), (1.5, 1)): A.zero(f); f.torso.rotation_euler = RD(-3, 0, 0); f.head.rotation_euler = RD(-3 * u, 0, 0); A.upd(); deskhands(f, .85); s.pose(f, t)
    s.face(f, -9, "dazed"); s.hooks.append(drops_(f, 4)); eyeline(s, (.25, -8.4, 4.6), (.15, -7.8, 4.55), 1., (.2, -7, 4.4), (0, 0, 4.15), 38)
def e2(s):      # the first strip
    f = leo(s); T = s.b.get("snatch", .3); g, _ = pad(.66); g.location = (-.45, Y0, DT + .06); g.rotation_euler.z = rad(8); tp = Tape(("rec",), .92); tp.g.location = (.62, Y0 - .1, DT + .20); mates(s, [(2, -3.0, 1.4, 10), (4, 3.1, 1.5, -10)], "smile")
    for t, u, v in ((0, 0, 0), (T - .08, -.15, 0), (T + .06, 1, 0), (T + .22, 1, 0), (T + .50, 1, 1), (T + 1.2, 1, 1.06), (4, 1, 1)): A.zero(f); f.torso.rotation_euler = RD(8 + 5 * u - 9 * v, 0, 0); f.head.rotation_euler = RD(6 + 6 * u - 10 * v, 0, -10 * v); A.upd(); hand(f, "R", V(.98, -.62, DT + .55).lerp(V(.80, Y0 + .30, DT + .30), min(1, max(0, u))).lerp(V(1.02, -.95, DT + 1.55), min(1, v)), (-.1, -1, -.1 + .7 * min(1, v)), (0, .2, 1)); hand(f, "L", V(-.92, -.72, DT + .20), (.4, -.8, 0), (0, 0, 1)); s.pose(f, t)
    def go(t): A.upd(); h = f.props["handR"].matrix_world.translation; k = sm((t - T - .22) / .30); tp.g.location = (.62, Y0 - .1, DT + .20) if t < T + .05 else h + V(.02, -.46, .12); tp.unroll(.03 + .50 * k)
    s.hooks.append(go); s.face(f, -9, "terrified", None, (5, -4)); s.face(f, T + .5, "uhoh", None, (4, 2)); s.face(f, T + 1.2, "locked_in"); s.hooks.append(drops_(f, 4)); eyeline(s, (.35, -7.8, 4.8), (.25, -6.7, 4.5), 2.2, (.2, -7, 4.4), (.22, 0, 3.05), 38)
def e3(s):      # up
    f = leo(s, True); tp = Tape(("rec",), 1.); T = s.b.get("up", .08); mates(s, [(2, -2.8, 1.2, 35), (4, 3.2, 1.4, -35)], "shock"); Z0 = f.root.location.copy()
    for t, u in ((0, -.55), (T, -.55), (T + .20, 1.06), (T + .32, 1), (2, 1)): A.zero(f); f.root.location = Z0 + V(0, 0, .55 * min(0, u - 1) * .75); f.torso.rotation_euler = RD(6 - 10 * max(0, u), 0, 0); f.head.rotation_euler = RD(-4, 0, 8); A.upd(); ear(f, "R", loc(f, 1.40 - .22 * max(0, u), -1.05 + .43 * max(0, u), 2.35 + 1.25 * max(0, u)), (-.2, -.5, .8), (.9, 0, .2)); hand(f, "L", loc(f, -1.0, -.6, 2.1), (0, -.7, -.3)); s.pose(f, t)
    hang(s, f, tp, "R", (0, -.62, .16), sway); s.hooks.append(lambda t: tp.unroll(mix(.5, 1, sm((t - T) / .3)))); s.face(f, -9, "braced"); s.light((.2, -8, 4.4), (0, 0, 3.8)); s.camk(0, (.35, -8.6, 4.3), (.15, 0, 3.0), 36); s.camk(T + .22, (.3, -8.2, 4.2), (.15, 0, 3.35), 36); s.camk(1, (.3, -8.0, 4.2), (.15, 0, 3.35), 36)


# ---------------------------------------------------------------- 6 Shakespeare
def f1(s):
    f = leo(s, True); tp = Tape(("rec",), 1.); bard(s, f, s.b.get("arm", .4) - .3); hang(s, f, tp, "R", (0, -.62, .16), sway); mates(s, [(2, -2.9, 1.6, 20), (4, 3.3, 1.7, -20)], "shock"); talk(s, f, "proud", "06"); [s.face(f, .4 + i * .13, "proud", VS[i % 6]) for i in range(7) if not W]; eyeline(s, (.4, -8.4, 4.1), (.25, -7.3, 4.1), 1.4, (.2, -8, 4.3), (.12, 0, 3.35), 37)
def f2(s):      # the tape
    tp = Tape(("rec",), 3.1); tp.g.location = (0, 0, 6.0); s.hooks.append(lambda t: setattr(tp.g, "rotation_euler", RD(2 * math.sin(t * 2.2), 1.6 * math.sin(t * 2.8), 5 * math.sin(t * 1.7)))); z = lambda v: 6.0 - 3.19 * 3.1 * v; L_ = s.len; s.light((.3, -6, 4.4), (0, 0, 4.2)); s.camk(0, (.3, -5.2, z(.17)), (0, 0, z(.185)), 40); s.camk(L_, (.2, -4.9, z(.235)), (0, 0, z(.25)), 40)
def f3(s):      # slow clap
    m = teach((0, .2), 0); clapping(s, m, 0, .34, 3); s.hooks.append(tear(m)); s.face(m, -9, "smile"); eyeline(s, (.25, -6.0, 4.0), (.15, -5.4, 4.0), .7, (.2, -7, 4.2), (0, 0, 3.42), 40)
def f4(s):      # why are you clapping?!
    f = leo(s, True, (-.35, .5), 6, False); m = teach((2.34, -.5), -52); tp = Tape(("rec",), .95); hang(s, f, tp, "L", (0, -.62, .16), sway); mates(s, [(0, -3.4, 2.2, -20), (3, 2.4, 3.6, -10)], "smile"); T = s.b.get("peek", .05)
    for i in range(10): t = i * .22; u = sm((t - T) / .16); b = (-1) ** i; A.zero(f); f.torso.rotation_euler = RD(-3 + 6 * u, 0, 0); f.head.rotation_euler = RD(2, 4 * u, 22 * u + 2 * b); A.upd(); ear(f, "L", loc(f, -1.05, -.70, 3.35 - .35 * u), (.2, -.5, .8), (-.9, 0, .2)); hand(f, "R", loc(f, .50, -.95, 1.98 + .10 * b * u), (.2, -.9, .3), (0, .3, -1), "flat"); s.pose(f, t)
    clapping(s, m, 0, .34, 3); s.hooks.append(tear(m)); s.face(m, -9, "smile"); talk(s, f, "confused", "06", (4, 0)); [s.face(f, .1 + i * .13, "confused", VS[i % 6], (4, 0)) for i in range(11) if not W]; s.light((.2, -8, 4.3), (.2, 0, 3.5)); s.camk(0, (.4, -9.8, 4.2), (.60, 0, 3.15), 37); s.camk(1.9, (.35, -9.0, 4.2), (.60, 0, 3.20), 37)


# ---------------------------------------------------------------- 7 A plus
def g1(s):      # hand on her heart
    m = teach((0, .2), 0); T = s.b.get("heart", .1); tp = Tape(("rec",), .86); hang(s, m, tp, "R", (.04, -.62, .16), sway)
    for i in range(15): t = i * .2; b = math.sin(t * 5); u = sm((t - T) / .2); A.zero(m); m.torso.rotation_euler = RD(-3 + 4 * b, 0, 4 * b); m.head.rotation_euler = RD(-4 + 4 * b, 6, 5 * b); A.upd(); hand(m, "L", loc(m, -.7, -.85, 2.2).lerp(m.torso.matrix_world @ V(-.12, -.80, .92), u), (.8, -.1, .45), (0, -1, 0)); ear(m, "R", loc(m, 1.02, -.80, 3.15 + .08 * b), (-.1, -.5, .8), (.9, 0, .2)); s.pose(m, t)
    s.hooks.append(tear(m)); talk(s, m, "huge_joy", "07"); [s.face(m, .3 + i * .14, "huge_joy", VS[i % 6]) for i in range(16) if not W]; eyeline(s, (.5, -7.2, 4.0), (.4, -6.7, 4.0), 2.7, (.2, -7, 4.2), (.34, 0, 3.30), 40)
def g2(s):      # the marker
    tp = Tape(("rec", "recB0", "recB"), 3.1); tp.g.location = (0, 0, 6.0); p = pen(1.5, "#E3121C", "mark"); h = fist(1.5, "#6B4FA0"); T = s.b.get("write", .05); Z = 6.0 - 3.19 * 3.1 * .14
    P_ = ((0, -.75, -.65), (.18, -.30, .72), (.34, -.02, -.62), (.44, -.62, -.10), (.54, -.10, -.08), (.64, .45, .30), (.74, .45, -.35), (.82, .15, 0), (.92, .82, .05), (1.12, 2.6, -1.4), (9, 2.6, -1.4))
    def go(t):
        u = max(0, t - T) * 1.7; a = [q for q in P_ if q[0] <= u][-1]; b = next(q for q in P_ if q[0] > u); k = (u - a[0]) / (b[0] - a[0]); p.location = h.location = (mix(a[1], b[1], k), -.16 - (.35 * sm((u - .92) / .15)), Z + mix(a[2], b[2], k) - .1); p.rotation_euler = h.rotation_euler = RD(66, 28, 0); tp.set("rec" if u < sn(.36) else "recB0" if u < sn(.84) else "recB")
    s.hooks.append(go); s.light((.3, -6, 4.6), (0, 0, 4.4)); s.camk(0, (.3, -6.6, Z + .1), (.12, 0, Z - .30), 40); s.camk(1.1, (.2, -5.9, Z + .05), (.12, 0, Z - .30), 40)
def g3(s):      # 14 missed calls
    PS.desk("dk", 0, 1.0, w=4.4, d=2.2); P = Phone(("miss", "miss2"), (0, -.25, DT + .02), 2.5, (-8, 0, 0), id="ph"); s.hooks.append(rattle(P.g, (0, -.25, DT + .02), 0, .035)); s.hooks.append(lambda t: (setattr(P.g.rotation_euler, "x", rad(-8)), P.set("miss" if int(qt(t) / .1667 + 1e-6) % 2 == 0 else "miss2"))); rays(s, lambda t: V(0, -.2, DT + 1.25), 3, R1=1.25); s.light((.3, -6, 4.0), (0, -.2, 3.2)); s.camk(0, (.4, -6.2, 3.7), (0, -.2, 2.95), 40); s.camk(.8, (.2, -5.4, 3.6), (0, -.2, 2.98), 40)


# ---------------------------------------------------------------- 8 relief, 9 Mom
def h1(s):      # no way
    f = leo(s, True, (-.70, .5), 0, False); m = teach((1.95, -.2), -50); tp = Tape(("recB",), 1.12); hang(s, m, tp, "L", (-.12, -.62, .16), sway); C = s.b.get("cut", 1.); mates(s, [(5, -3.4, 2.2, -20)], "smile")
    for t, u in ((0, 0), (.3, 1), (C, 1.1), (C + .08, .4), (2, .4)): A.zero(f); f.torso.rotation_euler = RD(3 + 5 * u, 0, 0); f.head.rotation_euler = RD(4 + 3 * u, 0, 26 * min(1, u)); A.upd(); [hand(f, q, loc(f, x * .92, -.62, 2.35), (-x * .3, -.8, .3), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    for t, b in ((0, 0), (.5, 1), (2, 0)): A.zero(m); m.torso.rotation_euler = RD(5, 0, 0); m.head.rotation_euler = RD(2, 5 * b, 0); A.upd(); hand(m, "L", loc(m, -.55, -1.15, 3.62 + .05 * b), (-.2, -.8, .5), (0, 0, 1)); hand(m, "R", loc(m, 1.0, -.25, 1.95), (-.6, -.2, -.5)); s.pose(m, t)
    s.face(m, -9, "proud"); talk(s, f, "huge_grin", "08", (5, 0)); [s.face(f, .15 + i * .13, "shock", VS[i % 6], (5, 0)) for i in range(6) if not W]; s.face(f, C, "uhoh"); s.light((.2, -8, 4.3), (.2, 0, 3.5)); s.camk(0, (.4, -8.4, 4.2), (.40, 0, 3.25), 37); s.camk(1.1, (.35, -7.7, 4.2), (.40, 0, 3.30), 37)
def i1(s):      # BANG
    m = CK.make("mom"); T = s.b.get("bang", .03); door(s, T); A.place(m, dict(pos=(3.35, 5.75, 0), rot=0, seated=False)); M0 = m.root.location.copy(); G = mates(s, [(2, .55, 3.4, 0)], "shock")
    for i in range(12): t = i * .1; b = (-1) ** i; u = sm((t - .12) / .36); A.zero(m); m.root.location = M0 + V(0, .85 - 1.45 * u, 0); m.torso.rotation_euler = RD(7 * u, 0, 0); m.head.rotation_euler = RD(3, 0, 2 * b); A.upd(); [hand(m, q, loc(m, x * (1.25 - .2 * u), -.35, 2.65 - .75 * u), (0, -.6, .2 - .6 * u)) for q, x in (("R", 1), ("L", -1))]; s.pose(m, t)
    s.hooks.append(lambda t: setattr(m.root.location, "z", m.root.location.z - (30 if round(t * 30) < 3 else 0)))      # she is not there before the door is open
    s.face(m, -9, "furious"); talk(s, m, "shouting", "09"); [s.face(m, .5 + i * .12, "shouting", VS[i % 6]) for i in range(5) if not W]; s.light((3.0, -4, 4.4), (3.3, 5, 3.6)); s.camk(0, (3.0, -4.2, 4.3), (3.20, 5, 3.2), 36); s.camk(.22, (3.1, -2.8, 4.2), (3.25, 5, 3.3), 36); s.camk(1, (3.1, -2.4, 4.2), (3.25, 5, 3.35), 36)
def i2(s):      # down the aisle
    door(s, -9); f = leo(s, True, (-1.15, .4), 0); m = CK.make("mom"); A.place(m, dict(pos=(1.62, 3.6, 0), rot=4, seated=False)); M0 = m.root.location.copy(); mates(s, [(4, 3.7, .6, -40), (3, -3.9, 2.0, 40)], "shock"); D = s.len
    for i in range(26): t = i * .08; u = min(1, t / D); A.zero(m); m.root.location = M0 + V(.05 * u, -4.3 * u, 0); q = walk(m, t, .46, 24); m.torso.rotation_euler = RD(10, 0, 5 * q); m.head.rotation_euler = RD(-3, 0, -5 * q); A.upd(); [(m.set_hand(k, "mitt"), setattr(m.arms[k], "rotation_euler", RD(26 * q * x - 6, 0, 0)), setattr(m.elbows[k], "rotation_euler", RD(-38 + 12 * q * x, 0, 0))) for k, x in (("R", 1), ("L", -1))]; s.pose(m, t)      # swung from the shoulder: reaching for a point made the arm spin
    for t, u in ((0, .3), (.4, 1), (3, 1.3)): A.zero(f); f.torso.rotation_euler = RD(-6 * u, 0, -4 * u); f.head.rotation_euler = RD(-2, 0, 22); A.upd(); [hand(f, k, loc(f, x * .80, -.85, 2.75), (0, -.3, .9), (0, -1, 0)) for k, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(m, -9, "shouting"); talk(s, m, "shouting", "09"); [s.face(m, i * .12, "shouting", VS[i % 6]) for i in range(14) if not W]; s.face(f, -9, "terrified"); s.light((.4, -9, 4.4), (.5, 0, 3.6)); s.camk(0, (.35, -9.6, 4.4), (.42, 0, 3.1), 37); s.camk(D, (.35, -9.0, 4.3), (.42, 0, 3.25), 37)
def i3(s):      # snatched out of the teacher's hand
    te = teach((-1.35, .1), 34); m = CK.make("mom"); A.place(m, dict(pos=(1.35, .0, 0), rot=-36, seated=False)); tp = Tape(("recB",), .98); G = s.b.get("grab", .33); mates(s, [(4, -3.9, 2.8, -30), (0, .1, 3.4, 0), (5, 3.9, 2.8, 30)], "shock")
    for t, u in ((0, 0), (G - .12, .2), (G, 1), (G + .14, 2), (G + .3, 1.9), (2, 2)): A.zero(m); a = min(1, u); b = max(0, u - 1); m.torso.rotation_euler = RD(6 + 6 * a - 8 * b, 0, 0); m.head.rotation_euler = RD(2, 0, 0); A.upd(); hand(m, "L", loc(m, -.8, -.7, 2.4).lerp(V(.16, -1.18, 3.15), a).lerp(loc(m, -.50, -1.10, 3.10), b), (-.5, -.8, .2), (0, 0, 1)); hand(m, "R", loc(m, 1.05, -.4, 1.95), (0, -.7, -.3)); s.pose(m, t)
    for t, u in ((0, 0), (G + .02, 0), (G + .18, 1), (2, .8)): A.zero(te); te.torso.rotation_euler = RD(4 - 10 * u, 0, 0); te.head.rotation_euler = RD(2 - 4 * u, 0, 0); A.upd(); hand(te, "R", V(-.22, -1.18, 3.02).lerp(loc(te, .95, -.7, 3.0), u), (.4, -.8, .4), (0, 0, 1)); hand(te, "L", loc(te, -1.0, -.4, 2.0).lerp(loc(te, -.95, -.7, 3.0), u), (0, -.5, .6 * u)); s.pose(te, t)
    def go(t): A.upd(); a, b = te.props["handR"].matrix_world.translation + V(.14, -.60, .16), m.props["handL"].matrix_world.translation + V(-.10, -.60, .16); tp.g.location = a.lerp(b, sm((t - G) / .08)); tp.g.rotation_euler = RD(3 * math.sin(t * 3), 22 * math.exp(-max(0, t - G) * 5) * math.sin(max(0, t - G) * 16), 0)
    s.hooks.append(go); s.face(te, -9, "smile"); s.face(te, G + .04, "shock"); talk(s, m, "shouting", "09"); [s.face(m, i * .12, "shouting", VS[i % 6]) for i in range(10) if not W]; s.light((0, -8, 4.3), (0, 0, 3.6)); s.camk(0, (.1, -8.9, 4.2), (0, 0, 3.22), 37); s.camk(1.2, (.05, -8.0, 4.2), (0, 0, 3.28), 37)
def i4(s):      # before they riot!
    f = leo(s, True, (-1.55, 1.9), 0); m = CK.make("mom"); A.place(m, dict(pos=(.30, -.6, 0), rot=-4, seated=False)); tp = Tape(("recB",), .92); hang(s, m, tp, "R", (.02, -.62, .16), lambda t: (0, 9 * math.sin(qt(t) * 17), 0)); mates(s, [(4, 3.4, 3.2, 0)], "shock")
    for i in range(14): t = i * .09; b = (-1) ** i; A.zero(m); m.torso.rotation_euler = RD(9 + 2 * b, 0, 0); m.head.rotation_euler = RD(-3 + 3 * b, 0, 0); A.upd(); ear(m, "R", loc(m, .98, -.75, 3.15 + .10 * b), (-.1, -.5, .8), (.9, 0, .2)); hand(m, "L", loc(m, -.75, -1.15, 2.35 - .08 * b), (.1, -1, .2), (0, 0, 1), "slab"); s.pose(m, t)
    for t, u in ((0, 0), (.5, 1), (2, 1)): A.zero(f); f.torso.rotation_euler = RD(4 * u, 0, 0); f.head.rotation_euler = RD(8 * u, 0, 10); A.upd(); [hand(f, k, loc(f, x * 1.0, -.3, 1.8), (0, -.4, -.8)) for k, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "terrified"); talk(s, m, "shouting", "09"); [s.face(m, i * .12, "shouting", VS[i % 6]) for i in range(8) if not W]; s.light((.2, -8, 4.3), (.2, -.6, 3.7)); s.camk(0, (.3, -8.6, 4.0), (.36, -.6, 3.25), 38); s.camk(1., (.3, -7.6, 4.0), (.40, -.6, 3.30), 38)


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "class" for k in ALL}; KIND.update(b1="room", **{k: "front" for k in ("d2", "f2", "f3", "g1", "g2", "g3")})
import kinetics      # camera life and room for the captions: guide of 2026-12-26
ALL = kinetics.live(ALL, dict(a1=dict(cuts=((1.32, 1.14, (.05, 0, .42)),)), d1=dict(snap="point"), d3=dict(snap="turn"), e1=dict(hit=("err",)), e2=dict(up=.05), f2=dict(up=.10, wide=.78), g1=dict(cuts=((1.98, 1.16, (.10, 0, .45)),)), g2=dict(up=.11, wide=.78), g3=dict(up=.06), i1=dict(hit=("bang",)), i3=dict(snap="grab", hit=("grab",))))
SHOW = {}; FINE = {"a1": ["Teacher cropped", "Teacher covered"]}
if os.path.exists(HERE + "/words_pg.json"): W.update(json.load(open(HERE + "/words_pg.json", encoding="utf-8")))
