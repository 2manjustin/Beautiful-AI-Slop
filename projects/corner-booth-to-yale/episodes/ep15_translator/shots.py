"""The Unpaid Translator (Episode 15 in the user's numbering): every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../studio/scenes/library"))
from moves import *
import base, cast_new, moves, places_school as PS
_place = base.place
base.place = lambda kind: PS.hallway(cool=True) if kind == "hall" else office() if kind == "office" else _place(kind)
class Shot(base.Shot):
    def light(s, eye, at, faces=(), keep=()):
        if s.kind in ("hall", "office"): s.wake(); SK.light(s.S, eye, at)
        else: super().light(eye, at, faces, keep)
def seat(s): f = CK.make("leo"); A.place(f, s.S["marks"]["booth4_leo"]); return f
def crooked(s, a=15): p = s.S["pennant"]; p.rotation_euler.y += rad(a)      # it fell in e3 and hangs crooked until the end
def landlord(who="landlord"):
    """his bushy brows are sculpted: they frown on the red face and rise on the pale one"""
    f = CK.make(who, name="LANDLORD"); m = FS.pmat("ut_brow", "#3E2616", .7, .05); w = who == "landlord_pale"
    for x in (-1, 1): SK.block("ld_brow", (.36, .11, .12), (x * .31, -f.hd / 2 - .04, f.CH + f.hh * (.73 if w else .665)), m, f.head, .045).rotation_euler = RD(0, x * (14 if w else -20), 0)
    return f
RED = "#E3121C"
X = .15      # middle of Booth Four


# ---------------------------------------------------------------- props and places
def office():
    """the landlord's office: green wall, key board, RENT DUE sign, desk. He stands behind the desk at (0, 1, 0)"""
    g = SK.empty("office", (0, 0, 0)); PS.world((.86, .74, .58), .75); wall, low, tr = FS.pmat("of_wall", "#5E7F5A", .8, 0, mottle=.05), FS.pmat("of_low", "#6B3F22", .5, .1, mottle=.08), FS.pmat("of_trim", "#3F2414", .45, .15)
    SK.block("of_f", (16, 18, .1), (0, -3, -.05), FS.pmat("of_floor", "#8A5A34", .4, .2, mottle=.08), g, 0); SK.block("of_b", (16, .2, 8), (0, 4.1, 4), wall, g, 0); SK.block("of_l", (16, .1, 2.6), (0, 3.97, 1.3), low, g, 0); SK.block("of_r", (16, .2, .18), (0, 3.93, 2.65), tr, g, .02)
    PS.sign("of_due", "RENT DUE", 2.9, 1.15, "#C01019", "#FFFFFF", (-.30, 3.93, 6.55), -0, g, .45, "NO EXCUSES", "#FFFFFF")
    SK.block("of_kb", (1.9, .10, 1.7), (1.85, 3.94, 4.75), low, g, .03); gold = FS.pmat("of_gold", "#E2B23C", .3, .4, metallic=.5)
    for i in range(12): x, z = 1.85 + (i % 4 - 1.5) * .42, 5.25 - (i // 4) * .5; E.cyl("of_kr", .10, .04, (x, 3.84, z), gold, g, rot=(rad(90), 0, 0), seg=16); SK.block("of_ks", (.06, .04, .24), (x, 3.84, z - .19), gold, g, .01)
    SK.block("of_d", (4.6, 1.7, .16), (0, -.75, 1.92), low, g, .04); SK.block("of_df", (4.3, .12, 1.8), (0, -1.45, .95), low, g, .03); [SK.block("of_bill", (.62, .82, .03), (-1.75 + i * .03, -.8, 2.02 + i * .032), FS.pmat("of_pap", "#F3EFE4", .8, 0), g, .004) for i in range(9)]
    PS.lamps(g, [(0, -2, 7.4), (0, 2, 7.4)], 300); return dict(mood="day", obj=g, marks={})
def handset(name="hs", k=1., parent=None):
    """red receiver: lies along x, both cups look down"""
    g = SK.empty(name, (0, 0, 0), parent); r = FS.pmat("ut_red", "#D3141C", .28, .45); SK.block(name + "_b", (1.05, .20, .17), (0, 0, .12), r, g, .07); [E.cyl(name + "_c", .19, .24, (x, 0, .02), r, g, seg=26, bevel=.05) for x in (-.50, .50)]; g.scale = (k,) * 3; return g
def landline(at, k=1., rot=0, lying=True):
    """old red desk telephone, front to -y. Returns (phone, receiver): the receiver lies on top"""
    g = SK.empty("landline", at); r, dk, w = FS.pmat("ut_red", "#D3141C", .28, .45), FS.pmat("ut_dark", "#2A1214", .5, .1), FS.pmat("ut_key", "#F6F1E4", .4, .1)
    SK.block("ll_a", (1.30, 1.00, .24), (0, 0, .12), r, g, .08); SK.block("ll_b", (1.02, .74, .30), (0, .08, .36), r, g, .10); [SK.block("ll_c", (.16, .40, .22), (x, .10, .58), r, g, .05) for x in (-.27, .27)]
    f = SK.empty("ll_f", (0, -.36, .33), g); f.rotation_euler.x = rad(-38); SK.block("ll_p", (.80, .05, .46), (0, 0, 0), dk, f, .03); [SK.block("ll_k", (.15, .05, .085), ((i % 3 - 1) * .23, -.035, .15 - (i // 3) * .10), w, f, .015) for i in range(12)]
    SK.block("ll_led", (.16, .04, .08), (.50, -.50, .15), own("ut_led", "#FF3B30", 1.6, "#FF3B30"), g, .015); h = handset("hs", 1., g); h.location = (0, .10, .66); g.scale = (k,) * 3; g.rotation_euler.z = rad(rot); g["prop"] = "landline"; return g, h
def caller(face="red", k=1.):
    """the caller's picture on a solid card, middle at the zero point"""
    g = SK.empty("caller", (0, 0, 0)); SK.block("cl_b", (1.32, .10, 1.56), (0, .055, 0), own("ut_card" + face, RED if face == "red" else "#6B7280", .5, RED if face == "red" else "#6B7280"), g, .05); c = card("cl_f", 1.22, 1.464, "call_" + face, g, .75); c.location.z = -.732; g.scale = (k,) * 3; return g
def rays(s, src, n=3, col="#FF4A3D", R1=1.0, on=lambda t: True, name="ry", w=.05):
    """angry sound waves to both sides"""
    m = own("ut_" + name, col, 1.2, col); O = [(SK.empty(f"{name}{i}{q}", (0, 0, -60)), i, q) for i in range(n) for q in (0, 180)]
    for g, i, q in O: PA.tube(g.name + "_t", [(math.cos(rad(a)), 0, math.sin(rad(a))) for a in np.linspace(-38, 38, 15)], [w] * 15, m, g, 40, 8)
    def go(t):
        for g, i, q in O: u = (t / .42 + i / n) % 1; k = mix(.55, R1, u); g.location = src(t) if on(t) else V(0, 0, -60); g.scale = (k * (1 - .0 * u),) * 3; g.rotation_euler = RD(0, q, 0); [setattr(c, "hide_render", u > .92) for c in g.children]
    s.hooks.append(go)
def rattle(o, at, rot=0, a=.03, on=lambda t: True):
    """a thing that jumps on the table while it rings or shouts (nearest picture, see studio/scenes/README.md)"""
    def go(t): t = qt(t); q = on(t); o.location = V(*at) + (V(a * math.sin(t * 47), 0, a * 1.6 * abs(math.sin(t * 31))) if q else V(0, 0, 0)); o.rotation_euler = RD(0, 60 * a * math.sin(t * 41) if q else 0, rot)
    return go
def napkin(name="nap"):
    """one white paper napkin, folded into a small roof"""
    g = SK.empty(name, (0, 0, 0)); m = FS.pmat("ut_nap", "#FBFAF5", .85, 0); [setattr(SK.block(name + "_a", (.86, .035, .62), (0, x * .15, .27), m, g, .012), "rotation_euler", RD(x * 28, 0, 0)) for x in (-1, 1)]; return g
def eggroll(name="roll", k=1.):
    """a cold egg roll, lies along x, wrapped in a napkin at its left half"""
    g = SK.empty(name, (0, 0, 0)); g["prop"] = "eggroll"; m = FS.pmat("ut_roll", "#C98638", .55, .15, bump=.35, bscale=9, mottle=.12); d = FS.pmat("ut_rolld", "#9A5C22", .6, .1); r = random.Random(4); w = FS.pmat("ut_nap", "#FBFAF5", .85, 0)
    K.lathe(name + "_b", [(0, -.62), (.15, -.61), (.21, -.55), (.225, -.40), (.23, 0), (.225, .40), (.21, .55), (.15, .61), (0, .62)], m, g).rotation_euler = RD(0, 90, 0); [setattr(E.sphere(name + "_s", 1, (r.uniform(.02, .52), .21 * math.sin(a), .21 * math.cos(a)), d, g, seg=10), "scale", (.055, .035, .035)) for a in [r.uniform(-1.9, 1.9) for _ in range(9)]]
    K.lathe(name + "_n", [(.24, -.56), (.27, -.54), (.265, -.22), (.29, -.14), (.27, -.14), (.245, -.22), (.24, -.54)], w, g).rotation_euler = RD(0, 90, 0); [setattr(SK.block(name + "_f", (.30, .03, .28), (-.38, y, z), w, g, .012), "rotation_euler", RD(a, 0, 8)) for y, z, a in ((-.24, -.18, 24), (.24, -.18, -24))]
    ic = own("ut_ice", "#9FDCFF", .8, "#9FDCFF"); [setattr(E.sphere(name + "_i", 1, (x, -.20, z), ic, g, seg=8), "scale", (.062, .03, .062)) for x, z in ((-.02, .10), (.18, .00), (.36, .12), (.50, .00), (.26, .17))]; g.scale = (k,) * 3; return g
def spatula(name="spat"):
    """Mom's wooden spatula: held at the zero point, blade up (+z)"""
    g = SK.empty(name, (0, 0, 0)); w = FS.pmat("s13_wood2", "#B9783F", .55, .15); E.cyl(name + "_s", .06, 1.42, (0, 0, .59), w, g, seg=14, bevel=.02); SK.block(name + "_b", (.50, .08, .74), (0, 0, 1.55), w, g, .035); return g
def carry(s, f, o, q="R", off=(0, -.10, .02), rot=lambda t: (0, 0, 0)): s.hooks.append(lambda t: (A.upd(), setattr(o, "location", f.props["hand" + q].matrix_world.translation + V(*off)), setattr(o, "rotation_euler", RD(*rot(t)))))
def freehall(): gone("table_table4", "laid_table4", "chair_4")      # room for Mom at the side of the booth
def clockcard(pics=("clock5", "clock5b"), k=1.):
    g = SK.empty("clock", (0, 0, 0)); SK.block("ck_b", (1.62, .34, 1.06), (0, .18, .53), FS.pmat("ut_ck", "#26090B", .4, .3), g, .06); O = {n: card("ck_" + n, 1.50, .93, n, g, 1.0, -.002) for n in pics}; [setattr(o.location, "z", .065) for o in O.values()]; g.scale = (k,) * 3
    return g, lambda n: [setattr(o, "hide_render", k_ != n) for k_, o in O.items()]
def bigphone(s, pics, k=3.2, at=(.10, -.30, TZ - .05), rot=(-6, 0, 0)): gone("div_rail"); return Phone(pics, at, k, rot)
def macrocam(s, a, b, T, z=3.5, lens=40): eye = (.3, -6, 4.0); s.light(eye, (.1, -.3, 3.3), [(.1, -.3, 3.4)]); s.camk(0, (.35, -.3 - a, z + .25), (.10, -.3, z), lens); s.camk(T, (.18, -.3 - b, z + .2), (.10, -.3, z), lens)


# ---------------------------------------------------------------- 1 hook
def a1(s):      # RENT REDUCED, whip
    g, setp = lap("rentA", (X, .10, TZ), 0, 104, ("rentB",)); g.scale = (1.55,) * 3; T = s.b.get("whip", 1.3); s.hooks.append(lambda t: setp("rentA" if int(qt(t) / .1334 + 1e-6) % 2 else "rentB")); m = own("vn_tick", "#FFD23C", .9, "#FFD23C"); tr = [SK.block("tick", (.34, .04, .08), (0, 0, -60), m, None, .02) for i in range(10)]; c = V(X, .60, TZ + 1.02)
    def go(t):
        for i, o in enumerate(tr): a = rad(18 + i * 36); u = min(1, t / .30); o.location = c + V(math.cos(a) * (1.32 + .22 * u), -.12, math.sin(a) * (.92 + .22 * u)) if t < .45 else V(0, 0, -60); o.rotation_euler = RD(0, -math.degrees(a), 0); o.scale = (max(.05, 1 - .5 * u),) * 3
    s.hooks.append(go); eye = (.3, -6, 4.0); s.light(eye, (X, .3, 2.9), [(X, .5, 3.0)]); s.camk(0, (.25, -4.9, 3.75), (X, .5, 3.02), 44); s.camk(T, (.18, -4.3, 3.6), (X, .5, 2.98), 44); s.camk(T + .12, (.5, -4.0, 3.8), (3.6, .6, 3.6), 44)
def momleaves(s, p0=(2.25, 1.15), p1=(3.7, .1), rot=128, T=1.3):
    """Mom walks away from the booth, seen from behind"""
    freehall(); m = CK.make("mom"); A.place(m, dict(pos=(*p0, 0), rot=rot, seated=False))
    for i in range(24): t = i * .1; A.zero(m); m.root.location = V(*p0, 0).lerp(V(*p1, 0), t / T); q = walk(m, t, .62, 22); m.torso.rotation_euler = RD(2, 0, 4 * q); A.upd(); [hand(m, h, loc(m, x * 1.05, -.45 * q * x, 1.75), (0, -.3, -1)) for h, x in (("R", 1), ("L", -1))]; s.pose(m, t)
    s.face(m, -9, "deadpan"); return m
def a2(s):      # a single napkin
    f = seat(s); n = napkin(); n.location = (X - .02, -.50, TZ); n.scale = (.74,) * 3; n.rotation_euler = RD(0, 0, 14); momleaves(s)
    for t, h in ((0, 11), (1.0, 14), (3, 15)): A.zero(f); f.torso.rotation_euler.x = rad(7); f.head.rotation_euler = RD(h, 0, 0); A.upd(); [hand(f, q, V(X + x * .86, .85, TZ + .22), (-x * .35, -.9, 0), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "dead", None, (0, -2)); eye = (.4, -6, 4.3); s.light(eye, (X, 1.2, 3.4), [(X, 1.7, 3.9), (3, 1, 3.9)]); s.camk(0, (-1.8, -5.0, 4.2), (-1.2, 1.0, 3.2), 38); s.camk(.12, (.95, -6.2, 4.45), (.92, 1.0, 3.12), 38); s.camk(2.5, (.85, -5.7, 4.4), (.88, 1.0, 3.10), 38)


# ---------------------------------------------------------------- 2 stakes
def b1(s):      # page 1 .. 40
    f = seat(s); N_ = [f"lease{n}" for n in (1, 9, 17, 26, 33, 40)]; g, setp = lap(N_[0], (X, -.15, TZ), 0, 100, N_[1:]); g.scale = (1.12,) * 3; T = s.b.get("run", .1); E_ = min(1.15, s.len - .35)
    def go(t): t = qt(t); i = max(0, min(5, int((t - T) / (E_ - T) * 6))); setp(N_[i])
    s.hooks.append(go)
    for t, l, h in ((0, 3, 2), (E_, -2, -3), (3, -5, -4)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(h, 0, 3); A.upd(); [hand(f, q, V(X + x * 1.22, .62, TZ + .26), (-x * .25, -.95, 0), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.hooks.append(drops_(f, 3)); s.face(f, -9, "worried", None, (0, -4)); s.face(f, T + .5, "uhoh", None, (0, -4)); s.face(f, E_, "terrified", None, (0, -3)); eye = (.2, -5, 4.2); s.light(eye, (X, 1.2, 3.4), [(X, 1.7, 4.0)]); s.camk(0, (.35, -5.6, 4.15), (X, .8, 3.35), 40); s.camk(3, (.2, -4.7, 4.1), (X, .8, 3.36), 40)
def b2(s):      # the landline, the caller
    gone("div_rail"); at = (X, -.45, TZ); g, h = landline(at, 1.30); s.hooks.append(rattle(g, at, 0, .028)); s.hooks.append(lambda t: setattr(h, "location", V(0, .10, .66 + .10 * abs(math.sin(qt(t) * 23))))); c = caller("red", 1.12); T = s.b.get("pop", .12); C0 = V(X, .15, TZ + 2.20)
    s.hooks.append(lambda t: (setattr(c, "location", C0 + V(0, 0, .04 * math.sin(t * 9))), setattr(c, "scale", (max(.001, 1.12 * sm((t - T + .06) / .14) * (1 + .16 * math.exp(-max(0, t - T) * 9) * math.sin(max(0, t - T) * 28))),) * 3), setattr(c, "rotation_euler", RD(-4, 3.5 * math.sin(qt(t) * 27), 0)))); rays(s, lambda t: V(X, -.40, TZ + .55), 3, R1=1.28, w=.045)
    eye = (.3, -6, 4.0); s.light(eye, (X, -.2, 3.0), [(X, -.2, 3.2)]); s.camk(0, (.45, -6.0, 3.85), (X, -.2, 3.25), 41); s.camk(2.4, (.2, -5.2, 3.75), (X, -.2, 3.25), 41)
def b3(s):      # gas money
    f = kid(4, (-.30, 1, 0), 6, "smile"); T = s.b.get("cash", .35); P = Phone(("cash",), (0, 0, 0), 1.45, id="ph"); inhand(s, f, P, "R", (0, -.24, .08), (-4, 0, -6)); N_ = [moves._note(f"n20{i}", SCR % "ten") for i in range(5)]; r = random.Random(3); Q = [(r.uniform(-1.3, 1.5), r.uniform(0, 1), r.uniform(-25, 25)) for _ in N_]
    for t, u in ((0, 0), (T, 0), (T + .15, 1), (T + .5, .6), (3, .8)): A.zero(f); f.torso.rotation_euler = RD(-4 * u, 0, 0); f.head.rotation_euler = RD(2 - 7 * u, 5 * u, 6); A.upd(); hand(f, "R", loc(f, 1.12, -.9, 2.45), (-.3, -.3, .9), (0, -1, 0)); hand(f, "L", loc(f, -1.05, -.35, 1.75), (0, -.6, -.6)); s.pose(f, t)
    def go(t):
        for i, (o, (x, p, a)) in enumerate(zip(N_, Q)): u = (t - T) * .75 - p * .35; x = -1.55 + .30 * (i % 2) if i < 3 else 1.75 - .25 * (i % 2); o.location = V(x + .10 * math.sin(t * 5 + i), .4 - .2 * (i % 2), 5.9 - 3.4 * u + (i % 3) * .55) if u > 0 else V(0, 0, -60); o.rotation_euler = RD(-8, a + 14 * math.sin(t * 6 + i), 12 * math.sin(t * 4 + i)); o.scale = (.78,) * 3
    s.hooks.append(go); s.face(f, -9, "smile"); s.face(f, T + .1, "huge_grin"); eye = (.2, -8, 4.1); s.light(eye, (0, 1, 3.4)); s.camk(0, (.35, -6.8, 4.0), (.20, 1, 3.40), 38); s.camk(2.2, (.3, -6.1, 4.0), (.24, 1, 3.44), 38)


# ---------------------------------------------------------------- 3 the shortcut
def c1(s):      # SPEAKER MODE
    P = bigphone(s, ("tr", "tr_on")); T = min(s.b.get("tap", 1.0), s.len - .35); C_ = sn(T + .04); th = thumb("thumb", .92, 0); p1 = P.p(.74, .72, .05); rays(s, lambda t: P.p(.5, .70, .10), 3, "#35D07A", 1.15, lambda t: t > C_, "rg")
    def go(t): u = sm((t - T + .20) / .20) * (1 - .55 * sm((t - T - .10) / .2)); th.location = p1 + V(.14 * (1 - u), -.75 * (1 - u) - .03, -.55 * (1 - u)); th.rotation_euler = RD(16, -62, 0); P.set("tr" if t < C_ else "tr_on"); e = max(0, t - T); P.g.location = V(.10, -.30 + .08 * math.exp(-e * 12) * (e > 0), TZ - .05)
    s.hooks.append(go); macrocam(s, 5.3, 4.7, 2.2, 3.42)
def c2(s):      # between Mom and the landline
    freehall(); f = seat(s); m = CK.make("mom"); A.place(m, dict(pos=(2.80, .75, 0), rot=-44, seated=False)); at = (-.78, -.35, TZ); g, h = landline(at, .82, 10); s.hooks.append(rattle(g, at, 10, .02)); P = Phone(("tr_on",), (0, 0, 0), 1.05, id="ph"); T, D = s.b.get("slide", .1), s.b.get("talk", .5); p0, p1 = V(.10, .62, TZ + .02), V(.55, -.55, TZ + .02)
    s.hooks.append(lambda t: (setattr(P.g, "location", p0.lerp(p1, sm((t - T) / .34)) + V(0, 0, .03)), setattr(P.g, "rotation_euler", RD(-24, 0, 16 * sm((t - T) / .34)))))
    for t, u in ((0, 0), (T, 0), (T + .30, 1), (T + .6, .55), (3, .45)): A.zero(f); f.torso.rotation_euler = RD(6 + 16 * u, 0, 0); f.head.rotation_euler = RD(-2 - 8 * u, 0, 16); A.upd(); hand(f, "R", V(.66 + .18 * u, .98 - .62 * u, TZ + .42), (0, -1, -.1), (0, 0, 1)); hand(f, "L", V(-.72, .92, TZ + .26), (.4, -.9, 0), (0, 0, 1)); s.pose(f, t)
    for i in range(16): t = i * .14; b = (-1) ** i; u = sm((t - D + .2) / .2); A.zero(m); m.torso.rotation_euler = RD(6 + 8 * u, 0, 2 * b * u); m.head.rotation_euler = RD(6 + 3 * b * u, 0, 6); A.upd(); hand(m, "R", loc(m, .98, -.95, 2.45 + .16 * b * u), (-.2, -.8, .5), (0, 0, 1), "flat"); hand(m, "L", loc(m, -.80, -.62, 2.30 - .10 * b * u), (.3, -.7, .4)); s.pose(m, t); s.face(m, t, "frantic" if u else "worried", VS[i % 6] if u > .5 else None)
    s.face(f, -9, "grin"); s.face(f, D + .2, "smirk"); eye = (.6, -8, 4.4); s.light(eye, (1.0, .8, 3.3), [(X, 1.7, 3.9), (2.5, .4, 3.9)]); s.camk(0, (.85, -8.8, 4.8), (1.05, .8, 3.05), 37); s.camk(2.2, (.85, -8.1, 4.7), (1.08, .8, 3.08), 37)


# ---------------------------------------------------------------- 4 greedy donkey
def d1(s):
    P = bigphone(s, ("donkey", "donkey2")); s.hooks.append(lambda t: (P.set("donkey" if int(qt(t) / .1667 + 1e-6) % 2 == 0 else "donkey2"), setattr(P.g, "scale", (3.2 * (1 + .03 * abs(math.sin(qt(t) * 16))),) * 3), setattr(P.g, "rotation_euler", RD(-6, 2.2 * math.sin(qt(t) * 37), 0)))); macrocam(s, 5.2, 4.3, 1.4, 3.45)
def ear(f, q, p, fwd, up, kind="mitt"):      # a hand up at the head: the elbow points outwards, not across the chest
    x = 1 if q == "R" else -1; hand(f, q, p, None, up, kind); f.reach(q, p, (x, -.35, -.55)); f.orient_hand(q, fwd, up)
def boss(s, who, pose, moods):
    """the landlord at his desk with the receiver at his ear"""
    f = landlord(who); A.place(f, dict(pos=(0, .95, 0), rot=4, seated=False)); h = handset("lh", 1.12)
    for t, l, y, b in pose: A.zero(f); f.torso.rotation_euler = RD(l, 0, 0); f.head.rotation_euler = RD(-l * .3, 0, y); A.upd(); H = f.head.matrix_world; ear(f, "R", H @ V(1.06, -.06, .16), (-.25, -.25, 1), (1, .3, 0)); b(f, t); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(h, "location", f.head.matrix_world @ V(.86, -.24, .44)), setattr(h, "rotation_euler", RD(math.degrees(f.head.matrix_world.to_euler().x), 82, 0)))); [s.face(f, *m) for m in moods]; return f
def d2(s):      # bright red
    f = boss(s, "landlord", [(i * .1, 9 + 4 * (-1) ** i, 5 * (-1) ** (i // 2), lambda f, t, i=i: hand(f, "L", loc(f, -.98, -.80, 2.62 + .30 * (-1) ** (i // 2)), (.15, -.5, .8), (0, -1, 0))) for i in range(24)], [(-9, "shouting", "AH")])
    talk(s, f, "shouting", "04"); [s.face(f, i * .13, "shouting", VS[i % 6]) for i in range(14) if not W]; m = own("ut_steam", "#FFFFFF", .5, "#F6F6F6"); O = [(E.sphere("puff", .17, (0, 0, -60), m, None, seg=14), q, i / 4) for i in range(4) for q in (-1, 1)]
    s.hooks.append(lambda t: [(setattr(o, "location", f.head.matrix_world @ V(q * (.72 + .75 * ((t * 1.5 + p) % 1)), .1, .78 + .55 * ((t * 1.5 + p) % 1))), setattr(o, "scale", (.5 + 1.2 * math.sin(math.pi * ((t * 1.5 + p) % 1)),) * 3), setattr(o, "hide_render", (t * 1.5 + p) % 1 > .93)) for o, q, p in O]); eye = (.2, -7, 4.2); s.light(eye, (0, 1, 3.6)); s.camk(0, (.35, -6.6, 4.0), (.05, .9, 3.70), 40); s.camk(1.8, (.15, -5.5, 4.0), (.05, .9, 3.78), 40)
def d3(s):      # 5:00 PM
    f = seat(s); at = (-.52, -.45, TZ); g, h = landline(at, .84); s.hooks.append(rattle(g, at, 0, .035)); s.hooks.append(lambda t: setattr(h, "location", V(0, .10, .66 + .16 * abs(math.sin(qt(t) * 21))))); rays(s, lambda t: V(-.52, -.42, TZ + .36), 2, R1=.86, w=.035); c, setc = clockcard(k=.76); T = min(.6, s.b.get("slam", .3)); C1 = V(.80, -.62, TZ)
    def go(t): u = min(1, max(0, (t - T + .16) / .16)); e = max(0, t - T); c.location = C1 + V(3.0 * (1 - u) ** 2, 0, .7 * (1 - u) ** 2 + .16 * abs(math.sin(e * 14)) * math.exp(-e * 7)); c.rotation_euler = RD(0, 9 * math.sin(e * 22) * math.exp(-e * 6), -8); setc("clock5" if int(qt(t) / .2667 + 1e-6) % 2 == 0 or t < T + .3 else "clock5b")
    s.hooks.append(go)
    for t, u in ((0, 0), (T, .2), (T + .14, 1), (3, .8)): A.zero(f); f.torso.rotation_euler.x = rad(5 - 11 * u); f.head.rotation_euler = RD(3 - 5 * u, 0, -5 * u); A.upd(); [ear(f, q, f.head.matrix_world @ V(x * .88, -.14, .22 + .1 * u), (-x * .1, -.1, 1), (x, 0, 0), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.hooks.append(drops_(f, 4)); s.face(f, -9, "uhoh"); s.face(f, T, "terrified", "AH"); s.face(f, T + .5, "terrified"); eye = (.2, -6, 4.3); s.light(eye, (X, 1.0, 3.4), [(X, 1.7, 4.0)]); s.camk(0, (.30, -6.2, 4.35), (.15, .7, 3.35), 39); s.camk(2.4, (.15, -5.7, 4.3), (.15, .7, 3.35), 39)


# ---------------------------------------------------------------- 5 Mom
def e1(s):      # by the collar
    f = CK.make("leo"); m = CK.make("mom"); A.place(f, dict(pos=(-.86, -2.7, 0), rot=30, seated=False)); A.place(m, dict(pos=(1.62, -2.7, 0), rot=-34, seated=False)); sp = spatula(); T = s.b.get("grab", .1); F0 = f.root.location.copy()
    for i in range(22):
        t = i * .1; b = (-1) ** i; u = sm((t - T + .08) / .12); A.zero(f); f.root.location = F0 + V(.10 * u, 0, .03 * u); f.torso.rotation_euler = RD(-4 * u + 3 * b * u, 9 * u, 0); f.head.rotation_euler = RD(-6 * u - 3 * b * u, 0, -10); A.upd(); hand(f, "R", loc(f, .84, -.62, 1.62), (-.1, -.7, -.4)); hand(f, "L", loc(f, -1.08, -.45, 2.10 + .06 * b), (0, -.6, .5)); s.pose(f, t)
        A.zero(m); m.torso.rotation_euler = RD(8 + 2 * b * u, 0, 0); m.head.rotation_euler = RD(-2 + 3 * b, 0, 8); A.upd(); hand(m, "L", loc(m, -.7, -.9, 2.4).lerp(f.torso.matrix_world @ V(.30, -.72, 1.10), u), (-1, .15, .1), (0, 0, 1)); hand(m, "R", loc(m, 1.05, -.65, 2.95 + .16 * b), (0, -.4, .9), (0, -1, 0)); s.pose(m, t)
    carry(s, m, sp, "R", (0, -.10, .02), lambda t: (12, 5 + 7 * math.sin(t * 16), 0)); talk(s, m, "frantic", "05"); [s.face(m, .1 + i * .13, "shouting", VS[i % 6]) for i in range(16) if not W]; s.face(f, -9, "uhoh"); s.face(f, T, "terrified", "AH"); s.face(f, T + .5, "terrified")
    eye = (.3, -9, 4.4); s.light(eye, (.25, -2.6, 3.5), [(-.7, -2.7, 3.9), (1.1, -2.7, 3.9)]); s.camk(0, (.55, -12.5, 4.3), (.60, -2.6, 3.25), 35); s.camk(1.8, (.5, -11.7, 4.25), (.60, -2.6, 3.32), 35)
def e2(s):      # not donkey!
    m = CK.make("mom"); A.place(m, dict(pos=(.15, -2.6, 0), rot=6, seated=False)); sp = spatula(); T = s.b.get("stab", .25)
    for i in range(16): t = i * .1; b = (-1) ** i; u = sm((t - T + .1) / .1); A.zero(m); m.torso.rotation_euler = RD(9 + 4 * u, 0, 3 * b); m.head.rotation_euler = RD(-6 + 3 * b, 0, 4 * b); A.upd(); hand(m, "R", loc(m, 1.02, -.85, 2.75 + .12 * b), (0, -.4, .9), (0, -1, 0)); hand(m, "L", loc(m, -1.12, -.70, 2.65 - .10 * b), (-.3, -.7, .4), (0, 0, 1), "flat"); s.pose(m, t)
    carry(s, m, sp, "R", (0, -.10, .02), lambda t: (14, 4 + 8 * math.sin(t * 18), 0)); talk(s, m, "frantic", "05"); [s.face(m, i * .13, "shouting", VS[i % 6]) for i in range(10) if not W]; eye = (.3, -9, 4.4); s.light(eye, (.15, -2.5, 3.6), [(.15, -2.6, 3.9)]); s.camk(0, (.50, -9.6, 4.2), (.45, -2.6, 3.50), 40); s.camk(1.2, (.45, -8.7, 4.15), (.45, -2.6, 3.58), 40)
def e3(s):      # the pennant tips
    f = seat(s); p = s.S["pennant"]; p0, r0 = p.location.copy(), p.rotation_euler.copy(); T = s.b.get("tip", .7); c, setc = clockcard(("clock458",), .80); c.location = (-.52, -.45, TZ); c.rotation_euler = RD(0, 0, 8); at = (.78, -.40, TZ); g, h = landline(at, .66, -8); s.hooks.append(rattle(g, at, -8, .022)); rays(s, lambda t: V(.78, -.38, TZ + .30), 2, R1=.85, w=.035)
    def go(t): e = max(0, t - T); u = sm(e / .30); p.rotation_euler = r0.copy(); p.rotation_euler.y = r0.y + rad(80 * u + 9 * math.sin(e * 15) * math.exp(-e * 4) * (e > .2)); p.location = p0 + V(-.62 * u, -.02, -.05 * u)
    s.hooks.append(go)
    for i in range(24): t = i * .1; b = (-1) ** i; k = max(.35, 1 - t / 1.2); A.zero(f); f.torso.rotation_euler = RD(3 * b * k, 3 * b * k, 0); f.head.rotation_euler = RD(-3 * b * k, -6 * b * k, 5); A.upd(); [hand(f, q, V(X + x * 1.0, .92, TZ + .42 + .05 * b), (-x * .3, -.9, .2), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.hooks.append(drops_(f, 5)); s.face(f, -9, "terrified"); s.face(f, T, "terrified", "AH"); s.face(f, T + .35, "uhoh"); eye = (.2, -6, 4.4); s.light(eye, (X, 1.0, 3.6), [(X, 1.7, 4.0)]); s.camk(0, (.15, -6.3, 4.4), (-.02, .9, 3.62), 38); s.camk(2.4, (.1, -5.6, 4.35), (-.02, .9, 3.66), 38)


# ---------------------------------------------------------------- 6 lawyer mode
def f1(s):      # smirk, collar
    crooked(s); f = seat(s); T = s.b.get("collar", .25)
    for t, u in ((0, 0), (T, 1), (T + .16, .4), (T + .32, 1), (2, .8)): A.zero(f); f.torso.rotation_euler = RD(5, 0, 0); f.head.rotation_euler = RD(5 - 5 * u, 4 * u, 8); A.upd(); [hand(f, q, f.torso.matrix_world @ V(x * .64, -.78, .76 + .10 * u), (-x * .30, .10, 1), (x * .2, -1, 0)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    talk(s, f, "smirk", "06"); s.face(f, -9, "smirk"); [s.face(f, .55 + i * .12, "smirk", VS[i % 6]) for i in range(3) if not W]; eye = (.2, -6, 4.2); s.light(eye, (X, 1.2, 3.7), [(X, 1.7, 3.9)]); s.camk(0, (.45, -3.4, 4.05), (X, 1.2, 3.76), 40); s.camk(1.2, (.25, -2.5, 4.0), (X, 1.2, 3.84), 40)
def f2(s):      # Section 9
    crooked(s); g, setp = lap("sec9", (X, .10, TZ), 0, 104); g.scale = (1.55,) * 3; T = min(s.b.get("slam", 1.3), s.len - .40); th = thumb("thumb", .86, 0); q = V(X + .66, .36, TZ + .74)
    def go(t): u = sm((t - T + .16) / .16); e = max(0, t - T); th.location = q + V(.25 * (1 - u), -1.0 * (1 - u), -.75 * (1 - u)); th.rotation_euler = RD(14, -32, 0); g.location = V(X, .10 + .06 * math.exp(-e * 14) * (e > 0), TZ); g.rotation_euler.x = rad(2.5 * math.exp(-e * 9) * math.sin(e * 40)) if e > 0 else 0
    s.hooks.append(go); eye = (.3, -6, 4.0); s.light(eye, (X, .3, 2.9), [(X, .5, 3.0)]); s.camk(0, (.5, -5.0, 3.8), (X, .5, 2.98), 43); s.camk(T, (.3, -4.2, 3.65), (X, .5, 2.95), 43); s.camk(T + .10, (.26, -3.9, 3.6), (X, .5, 2.95), 43); s.camk(2.6, (.22, -3.75, 3.6), (X, .5, 2.95), 43)
def f3(s):      # the broken AC
    crooked(s); g, setp = lap("sec9", (X, .10, TZ), 0, 104); g.scale = (1.55,) * 3; T, D = s.b.get("photo", .3), min(s.b.get("stamp", 1.1), s.len - .3); p = SK.empty("photo", (0, 0, 0)); SK.block("ph_b", (2.02, .05, 1.76), (0, .03, 0), WHITE(), p, .015); c = card("ph_f", 1.90, 1.634, "ac", p, .8); c.location.z = -.817; q = V(X, .02, TZ + 1.08)
    st = SK.empty("stamp", (0, 0, -60)); SK.block("st_b", (1.98, .08, .50), (0, 0, 0), own("ut_st", "#FFD23C", .8, "#FFD23C"), st, .04); txt("CODE VIOLATION", .195, FS.pmat("ut_ink", "#14161C", .6, 0), st, (0, -.05, 0), .012)
    def go(t): u = min(1, max(0, (t - T + .16) / .16)); e = max(0, t - T); p.location = q + V(.9, -2.4, 1.5) * (1 - u) ** 1.5 if u > 0 else V(0, 0, -60); p.rotation_euler = RD(-12, -4 + 30 * (1 - u) + 3 * math.sin(e * 38) * math.exp(-e * 8), 0); k = min(1, max(0, (t - D + .10) / .10)); st.location = q + V(.04, -.12 - 1.0 * (1 - k), 1.02) if k > 0 else V(0, 0, -60); st.rotation_euler = RD(-12, -9, 0); st.scale = (.74 + .8 * (1 - k),) * 3
    s.hooks.append(go); eye = (.3, -6, 4.0); s.light(eye, (X, .3, 2.9), [(X, .5, 3.0)]); s.camk(0, (.4, -5.2, 3.8), (X, .4, 3.05), 42); s.camk(T, (.3, -5.1, 3.75), (X, .4, 3.08), 42); s.camk(2.4, (.18, -4.6, 3.7), (X, .3, 3.12), 42)
def f4(s):      # the gavel
    crooked(s); f = seat(s); at = (-.58, -.50, TZ); g, h = landline(at, .74, 8); s.hooks.append(lambda t: (setattr(g, "location", V(*at) + V(0, 0, .10 * math.exp(-max(0, t - T) * 9) * abs(math.sin(max(0, t - T) * 20)))), setattr(g, "rotation_euler", RD(0, 0, 8)))); sp = spatula(); T = min(s.b.get("gavel", .5), s.len - .45); rot = lambda t: (mix(-10, 88, sm((t - T + .12) / .12)) - 16 * math.exp(-max(0, t - T) * 9) * (t > T), 0, mix(0, -24, sm((t - T + .12) / .12)))
    for t, u in ((0, 0), (T - .14, -.12), (T, 1), (T + .12, .93), (T + .3, 1), (3, 1)): A.zero(f); f.torso.rotation_euler = RD(4 + 13 * max(0, u), 0, 0); f.head.rotation_euler = RD(-2 - 9 * u, 0, 10); A.upd(); hand(f, "R", V(mix(1.30, .92, max(0, u)), mix(1.0, .62, u), mix(TZ + 1.55, TZ + .34, u)), (0, -.5, .8) if u < .5 else (0, -1, .1), (0, -1, .3) if u < .5 else (0, 0, 1)); hand(f, "L", V(-.52, .72, TZ + .26), (.3, -.9, 0), (0, 0, 1)); s.pose(f, t)
    carry(s, f, sp, "R", (0, -.10, .0), rot); talk(s, f, "smirk", "06"); [s.face(f, .1 + i * .13, "smirk", ("EH", "AH")[i % 2]) for i in range(8) if not W]; eye = (.2, -6, 4.3); s.light(eye, (X, 1.0, 3.5), [(X, 1.6, 3.9)]); s.camk(0, (.35, -6.1, 4.3), (.22, .8, 3.38), 39); s.camk(T, (.3, -5.8, 4.3), (.22, .8, 3.36), 39); s.camk(T + .08, (.28, -5.5, 4.25), (.22, .8, 3.30), 39); s.camk(2.4, (.22, -5.2, 4.25), (.22, .8, 3.30), 39)


# ---------------------------------------------------------------- 7 he folds
def grandpa(s, pos, rot, T, nod=None, q="L"):
    """Grandpa sips; nod = second at which he nods proudly"""
    g = CK.make("grandpa"); A.place(g, dict(pos=pos, rot=rot, seated=False)); cp = P7.tea_cup("cup"); x = -1 if q == "L" else 1
    K_ = [(0, 1 if nod else 0, 0), (T - .25, 1 if nod else 0, 0), (T, 1, 0), (T + .8, 1, 0), (4, 1, 0)] if not nod else [(0, 1, 0), (nod - .1, .55, 0), (nod + .12, .15, 10), (nod + .30, .1, -5), (nod + .50, .1, 10), (nod + .70, .1, -3), (nod + .95, .1, 7), (4, .1, 0)]
    for t, u, n in K_: A.zero(g); g.torso.rotation_euler.x = rad(3); g.head.rotation_euler = RD(-3 * u + n, 0, 0); A.upd(); hand(g, q, loc(g, x * .72, -1.05, 2.45).lerp(g.head.matrix_world @ V(x * .62, -.78, -.02), u), (-x, -.1, .2), (0, -.3, 1)); hand(g, "R" if q == "L" else "L", loc(g, -x * 1.0, -.35, 1.75), (0, -.5, -.7)); s.pose(g, t)
    s.hooks.append(lambda t: (A.upd(), setattr(cp, "location", g.props["hand" + q].matrix_world.translation + V(-x * .54, -.06, -.06)))); s.face(g, -9, "proud" if nod else "smile"); s.face(g, T, "proud" if nod else "satisfied"); return g
def g1(s):      # dead quiet
    freehall(); crooked(s); f = seat(s); m = CK.make("mom"); A.place(m, dict(pos=(2.55, .60, 0), rot=-42, seated=False)); at = (.42, -.50, TZ); g, h = landline(at, 1.0)
    for t, u in ((0, 0), (.35, 1), (2, 1.2)): A.zero(f); f.torso.rotation_euler = RD(5 + 9 * u, 0, 0); f.head.rotation_euler = RD(4, 0, 6); A.upd(); [hand(f, q, V(X + x * .92 - .1, .78, TZ + .26), (-x * .3, -.9, 0), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t); A.zero(m); m.torso.rotation_euler = RD(6 + 9 * u, 0, 0); m.head.rotation_euler = RD(6, 0, 4); A.upd(); hand(m, "R", loc(m, .62, -.95, 2.12), (-.8, -.4, .2), (0, 0, 1)); hand(m, "L", loc(m, -.62, -.95, 2.02), (.8, -.4, .2), (0, 0, 1)); s.pose(m, t)
    s.face(f, -9, "flat", None, (2, -4)); s.face(m, -9, "worried", None, (-2, -4)); eye = (.6, -8, 4.4); s.light(eye, (1.0, .8, 3.4), [(X, 1.5, 3.9), (2.2, .3, 3.9)]); s.camk(0, (1.0, -7.9, 4.6), (1.18, .7, 3.22), 37); s.camk(2.0, (.95, -6.6, 4.4), (1.18, .7, 3.22), 37)
def g2(s):      # pale
    f = boss(s, "landlord_pale", [(0, 0, 0, lambda f, t: hand(f, "L", loc(f, -.98, -.85, 1.50 + .98), (.25, -.95, 0), (0, 0, 1))), (.25, 3, -6, lambda f, t: hand(f, "L", loc(f, -.98, -.85, 1.50 + .84), (.25, -.95, 0), (0, 0, 1))), (.6, 6, 5, lambda f, t: hand(f, "L", loc(f, -.98, -.85, 1.50 + .96), (.25, -.95, 0), (0, 0, 1))), (2.4, 9, 0, lambda f, t: hand(f, "L", loc(f, -.98, -.85, 1.50 + .86), (.25, -.95, 0), (0, 0, 1)))], [(-9, "uhoh")])
    s.hooks.append(drops_(f, 6)); talk(s, f, "uhoh", "07"); [s.face(f, .1 + i * .15, "uhoh", VS[i % 6]) for i in range(8) if not W]; eye = (.2, -7, 4.2); s.light(eye, (0, 1, 3.6)); s.camk(0, (.3, -5.6, 4.0), (.05, .9, 3.74), 40); s.camk(1.6, (.2, -6.4, 4.05), (.05, .9, 3.70), 40)
def g3(s):      # proud Grandpa
    crooked(s); f = seat(s); T = s.b.get("nod", .25); grandpa(s, (-1.30, -2.55, 0), 14, .0, T + .15); at = (.72, -.55, TZ); g, h = landline(at, .82, -6); s.hooks.append(rattle(g, at, -6, .012)); rays(s, lambda t: V(.72, -.53, TZ + .36), 2, "#8FB7D9", .82, name="rb", w=.035)
    for t, u in ((0, 0), (.4, 1), (3, 1)): A.zero(f); f.torso.rotation_euler = RD(-4 * u, 0, 0); f.head.rotation_euler = RD(-3 * u, 5 * u, 8); A.upd(); [hand(f, q, f.torso.matrix_world @ V(x * .62, -.78, .66 + .06 * math.sin(t * 5)), (-x * .42, .10, 1), (x * .2, -1, 0)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "smirk"); eye = (.1, -9, 4.4); s.light(eye, (-.5, -.6, 3.5), [(X, 1.7, 3.9), (-1.4, -2.6, 3.9)]); s.camk(0, (-.20, -9.9, 4.5), (-.58, -.6, 3.45), 38); s.camk(2.6, (-.3, -9.3, 4.4), (-.60, -.6, 3.50), 38)


# ---------------------------------------------------------------- 8 the hand
def h1(s):
    crooked(s); f = seat(s); at = (.98, -.10, TZ); g, h = landline(at, .85, -6, False); h.parent = None; h.scale = (.85,) * 3; T, D, S_ = s.b.get("click", .12), s.b.get("hand", 1.0), s.b.get("shadow", 1.5); A.upd(); up = g.matrix_world @ V(0, .10, .66)
    for t, u, v in ((0, 0, 0), (T, 1, 0), (T + .22, 1, 0), (T + .5, .4, 0), (D - .1, .4, 0), (D + .12, .4, 1), (4, .4, 1)):
        A.zero(f); f.torso.rotation_euler = RD(5 + 5 * v, 0, 0); f.head.rotation_euler = RD(-3 - 3 * v, 5 * v, 0); A.upd(); hand(f, "R", V(1.05, .75, TZ + 1.35).lerp(up + V(0, .20, .22), u) if t < T + .3 else V(1.10, .95, TZ + .45), (0, -1, -.1), (0, 0, 1)); hand(f, "L", V(-.62, .95, TZ + .30).lerp(V(-.34, .02, TZ + .86), v), (.12, -1, .12) if v < .5 else (.85, -.55, .10), (0, 0, 1) if v < .5 else (0, .35, -1), "mitt" if v < .5 else "flat"); s.pose(f, t)
    s.hooks.append(lambda t: (setattr(h, "location", up + V(0, 0, .95 * (1 - sm(t / T)))), setattr(h, "rotation_euler", RD(0, -14 * (1 - sm(t / T)), -6)))); m = CK.make("mom"); A.place(m, dict(pos=(3.9, -3.3, 0), rot=176, seated=False)); A.upd(); M0 = m.root.location.copy()
    for i in range(12): t = S_ - .1 + i * .06; u = min(1, i * .06 / .42); A.zero(m); m.root.location = M0 + V(-2.05 * u, 0, 0); walk(m, t, .5, 14); A.upd(); [hand(m, q, loc(m, x * 1.0, -.3, 1.8), (0, -.4, -.8)) for q, x in (("R", 1), ("L", -1))]; s.pose(m, t)
    talk(s, f, "huge_grin", "08"); [s.face(f, .1 + i * .13, "huge_grin", VS[i % 6]) for i in range(13) if not W]; s.face(f, S_ + .22, "uhoh"); eye = (.2, -7, 4.3); s.light(eye, (X, 1.0, 3.5), [(X, 1.7, 3.9)]); s.camk(0, (.35, -5.9, 4.25), (.20, .9, 3.45), 37); s.camk(2.2, (.2, -5.4, 4.2), (.20, .9, 3.45), 37)


# ---------------------------------------------------------------- 9 the payout
def i1(s):
    m = CK.make("mom"); A.place(m, dict(pos=(.15, -2.6, 0), rot=0, seated=False))
    for t, z in ((0, 0), (.45, 5), (1.4, 5)): hips(s, m, 4, z, 0, 2); s.pose(m, t)
    talk(s, m, "deadpan", "09"); [s.face(m, .05 + i * .14, "deadpan", VS[i % 6]) for i in range(6) if not W]; eye = (.3, -9, 3.4); s.light(eye, (.15, -2.5, 3.6), [(.15, -2.6, 3.9)]); s.camk(0, (.25, -8.3, 3.2), (.15, -2.6, 3.55), 40); s.camk(1.6, (.2, -7.3, 3.2), (.15, -2.6, 3.65), 40)
def plates(name, at, n, seed=1):
    r = random.Random(seed); w = FS.pmat("ut_plate", "#F4EFE3", .25, .4); b = FS.pmat("ut_band", "#2F6FB5", .4, .2); g = SK.empty(name, at)
    for i in range(n): q = SK.empty(name + "_p", (r.uniform(-.05, .05), r.uniform(-.04, .04), i * .135), g); q.rotation_euler = RD(r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5), 0); K.lathe(name + "_l", [(0, .02), (.30, .02), (.46, .11), (.50, .11), (.34, 0), (0, 0)], w, q); K.lathe(name + "_b", [(.455, .105), (.50, .105), (.505, .125), (.45, .125)], b, q)
    return g
def i2(s):      # flashback: free dumplings
    f = seat(s); plates("tA", (-1.02, -.05, TZ), 12, 2); plates("tB", (1.32, -.05, TZ), 15, 5); D = [K.get("dumpling", id=f"dp{i}") for i in range(2)]; [setattr(o, "scale", (1.55,) * 3) for o in D]; B = K.get("plate", id="full", food="bao", count=0); B.location = (X, -.35, TZ); Z = [K.get("dumpling", id=f"pd{i}") for i in range(5)]
    for i, o in enumerate(Z): o.location = (X + (i % 3 - 1) * .34 + .17 * (i // 3), -.42 + .16 * (i // 3), TZ + .10 + .20 * (i // 3)); o.scale = (1.15,) * 3
    for i in range(20):
        t = i * .17; b = i % 2; A.zero(f); f.torso.rotation_euler = RD(6, 0, 0); f.head.rotation_euler = RD(-2 + 4 * b, 4 * (-1) ** i, 0); A.upd()
        for q, x, up in (("R", 1, b), ("L", -1, 1 - b)): hand(f, q, f.head.matrix_world @ V(x * .80, -.80, mix(-.62, -.12, up)), (-x * .8, -.2, .5), (0, -1, 0))
        s.pose(f, t); s.face(f, t, "huge_grin", ("AH", "MBP", "EH")[i % 3])
    [s.hooks.append(lambda t, o=o, q=q, x=x: (A.upd(), setattr(o, "location", f.props["hand" + q].matrix_world.translation + V(-x * .26, -.20, .16)), setattr(o, "rotation_euler", RD(10, 0, x * 20)))) for o, q, x in zip(D, "RL", (1, -1))]
    eye = (.2, -6, 4.3); s.light(eye, (X, 1.0, 3.4), [(X, 1.7, 3.9)]); s.camk(0, (.35, -5.6, 4.3), (.15, .8, 3.28), 39); s.camk(2.2, (.2, -4.9, 4.2), (.15, .8, 3.34), 39)
def openhand(s, f, u=1.): hand(f, "L", V(-.34, .42, TZ + .92 - .10 * u), (.88, -.48, .08), (0, .35, -1), "flat")
def i3(s):      # THWAP
    freehall(); crooked(s); f = seat(s); m = CK.make("mom"); A.place(m, dict(pos=(2.55, -.15, 0), rot=-62, seated=False)); r = eggroll("roll", 1.10); T = min(s.b.get("slap", .3), s.len - .18)
    for t, u in ((0, 0), (T, 0), (T + .05, 1), (T + .16, .3), (2, .4)): A.zero(f); f.torso.rotation_euler = RD(9, 0, 0); f.head.rotation_euler = RD(10, 0, 0); A.upd(); openhand(s, f, 2.2 * u); hand(f, "R", V(1.02, .95, TZ + .28), (-.3, -.9, 0), (0, 0, 1)); s.pose(f, t)
    P1 = lambda: f.props["handL"].matrix_world.translation + V(.30, -.16, .42)
    for i in range(10): t = i * .07; u = min(1, max(0, (t - T + .2) / .2)); A.zero(m); m.torso.rotation_euler = RD(10, 0, 0); m.head.rotation_euler = RD(4, 0, 0); A.upd(); hand(m, "L", V(mix(1.62, .98, u), mix(-.20, .05, u), TZ + 1.45 - .15 * u * u), (-1, .1, -.25), (0, 0, 1)); hand(m, "R", loc(m, .95, -.3, 1.8), (0, -.4, -.8)); s.pose(m, t)
    s.hooks.append(lambda t: (A.upd(), setattr(r, "location", (P1() if t >= T else P1() + V(1.10, -.40, .10) * (1 - min(1, max(0, (t - T + .2) / .2)) ** 2))), setattr(r, "rotation_euler", RD(0, 8 * math.sin(max(0, t - T) * 40) * math.exp(-max(0, t - T) * 12), 12)))); s.face(f, -9, "huge_grin"); s.face(f, T + .03, "uhoh", None, (0, -4)); s.face(m, -9, "deadpan"); eye = (.2, -6, 4.2); s.light(eye, (X, .5, 3.1), [(X, 1.5, 3.8)]); s.camk(0, (.75, -6.6, 4.6), (.92, .5, 3.25), 40); s.camk(T, (.72, -6.2, 4.55), (.90, .5, 3.20), 40); s.camk(1.2, (.68, -5.8, 4.5), (.86, .5, 3.18), 40)
def i4(s):      # the end is the beginning
    crooked(s); f = seat(s); r = eggroll("roll", 1.10); momleaves(s)
    for t, h in ((0, 10), (.8, 13), (3, 14)): A.zero(f); f.torso.rotation_euler = RD(8, 0, 0); f.head.rotation_euler = RD(h, 0, 0); A.upd(); openhand(s, f, 1); hand(f, "R", V(1.02, .95, TZ + .28), (-.3, -.9, 0), (0, 0, 1)); s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(r, "location", f.props["handL"].matrix_world.translation + V(.30, -.16, .42)), setattr(r, "rotation_euler", RD(0, 0, 12)))); s.face(f, -9, "dead", None, (0, -2)); eye = (.4, -6, 4.3); s.light(eye, (X, 1.2, 3.4), [(X, 1.7, 3.9), (3, 1, 3.9)]); s.camk(0, (.95, -6.0, 4.5), (.92, 1.0, 3.15), 38); s.camk(1.6, (.80, -5.2, 4.4), (.82, 1.0, 3.15), 38)


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "room" for k in ALL}; KIND.update(b3="hall", d2="office", g2="office")
import kinetics      # camera life and room for the captions: guide of 2026-12-26
ALL = kinetics.live(ALL, dict(b1=dict(up=.12), c1=dict(up=.07), c2=dict(up=.04), d1=dict(hit=("bray",)), d2=dict(hit=("yell",)), d3=dict(up=.13, hit=("slam",)), e1=dict(hit=("grab",)), e3=dict(up=.15),
                              f2=dict(up=.03, hit=("slam",)), f3=dict(up=.08, hit=("stamp",)), f4=dict(up=.05, hit=("gavel",)), g2=dict(snap="gulp", size=.12), g3=dict(cuts=((1.36, 1.4, (-.15, 0, .55)),)), i3=dict(snap="slap", hit=("slap",))))
SHOW = {}; FINE = {k: ["Mom out", "Mom rarely", "Mom away"] for k in ("a2", "i4")}      # she walks away, seen from behind
if os.path.exists(HERE + "/words_ut.json"): W.update(json.load(open(HERE + "/words_ut.json", encoding="utf-8")))
