"""The Voice Note (Episode 14 in the user's numbering): every shot. Run studio/scenes/look.py in this folder to check them."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../studio/scenes/library"))
from moves import *
import base, cast_new, places_school as PS
_place = base.place
base.place = lambda kind: PS.hallway() if kind == "hall" else _place(kind)
class Shot(base.Shot):
    def light(s, eye, at, faces=(), keep=()):
        if s.kind == "hall": s.wake(); SK.light(s.S, eye, at)
        elif s.kind == "kitchen": q = list(s.env); s.wake(); gone("p5_s"); [setattr(o, "visible_shadow", False) for o in q]; SK.light(dict(mood="day"), eye, at)
        else: super().light(eye, at, faces, keep)
def seat(s): f = CK.make("leo"); A.place(f, s.S["marks"]["booth4_leo"]); return f
BLUE = lambda: own("vn_blue", "#1F7BFF", .75, "#1F7BFF"); WHITE = lambda: own("vn_white", "#FFFFFF", .8, "#FFFFFF")
SKINC = "#F2B48A"


def sn(x): return (math.floor(x * 30) + .5) / 30      # a jump falls between two pictures, never inside one (doubled picture)
def qt(t): return round(t * 30) / 30
def creep(s, k=.05): s.hooks.append(lambda t: setattr(s.cam.data, "lens", s.cam.data.lens * (1 + k * t / s.len)))      # slow push in, no shot stands still
def snap(s, t0, k=.13): s.hooks.append(lambda t: setattr(s.cam.data, "lens", s.cam.data.lens * (1 + k * sm((t - t0) / .18))))      # fast zoom on a punchline
def kick(s, t0, a=.008):
    """the camera shakes for 0.15 s after a hit; a = share of the picture's width. Steps from picture to picture, so no picture is doubled"""
    def go(t):
        u = (round(t * 30) - math.ceil(t0 * 30 - 1e-6)) / 30
        if 0 <= u < .24: w = a * (s.tgt.location - s.cam.location).length * 20.2 / s.cam.data.lens * math.exp(-u * 13); d = V(math.cos(u * 88), 0, math.sin(u * 113 + 1)) * w; s.cam.location += d; s.tgt.location += d
    s.hooks.append(go)


# ---------------------------------------------------------------- props
def txt(t, h, mat, parent, at=(0, 0, 0), depth=.02):
    """flat letters as a mesh, middle at `at`, readable from -y"""
    c = bpy.data.curves.new("txt", "FONT"); c.body = t; c.font = bpy.data.fonts.load(IX, check_existing=True); c.size = h; c.extrude = depth; c.align_x, c.align_y = "CENTER", "CENTER"; c.resolution_u = 4; o = bpy.data.objects.new("txt", c); bpy.context.scene.collection.objects.link(o); A.upd(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    q = bpy.data.objects.new("txtm", me); bpy.context.scene.collection.objects.link(q); me.materials.clear(); me.materials.append(mat); q.parent = parent; q.location = at; q.rotation_euler = RD(90, 0, 0); return q
class Phone:
    """a phone with several pictures. p(u, v, d) = world point over the screen: u 0..1 from the left, v 0..1 from the top, d in front of it"""
    def __init__(s, pics, at=(0, 0, 0), k=1., rot=(0, 0, 0), id="ph", case="#2B3140"):
        s.g = K.get("phone", id=id, picture=SCR % pics[0], case=case); s.g.location = at; s.g.scale = (k,) * 3; s.g.rotation_euler = RD(*rot); s.k = k; s.O = {pics[0]: [o for o in s.g.children_recursive if o.name.startswith(id + "_screen")]}; w, z0, h = .41, .055, .85
        for i, n in enumerate(pics[1:]): s.O[n] = [SK._mesh(f"{id}_p{i}", [(-w / 2, -.0415, z0), (w / 2, -.0415, z0), (w / 2, -.0415, z0 + h), (-w / 2, -.0415, z0 + h)], [(0, 1, 2, 3)], K.pic(SCR % n, .85, .3), s.g, None, [(0, 0), (1, 0), (1, 1), (0, 1)])]
        s.set(pics[0])
    def set(s, n): [setattr(o, "hide_render", k != n) for k, L_ in s.O.items() for o in L_]
    def l(s, u, v, d=0): return V((u - .5) * .41, -.042 - d, .905 - v * .85)
    def p(s, u, v, d=0): A.upd(); return s.g.matrix_world @ s.l(u, v, d)
def vnote(name="vn", k=1., parent=None):
    """the blue 0:15 voice note as a solid thing, front to -y, 1.5 wide. b = its bars, wave(t, a) makes them dance"""
    g = SK.empty(name, (0, 0, 0), parent); SK.block(name + "_b", (1.5, .12, .46), (0, 0, 0), BLUE(), g, .05); w = WHITE(); SK._mesh(name + "_play", [(-.64, -.075, -.12), (-.42, -.075, 0), (-.64, -.075, .12)], [(0, 1, 2)], w, g); B = []
    for i, h in enumerate((.10, .20, .28, .15, .32, .21, .34, .16, .25, .12, .20)): B.append((SK.block(name + "_w", (.035, .03, 1.), (-.32 + i * .058, -.07, 0), w, g, .012), h)); B[-1][0].scale.z = h
    txt("0:15", .17, w, g, (.53, -.065, 0), .012); g.scale = (k,) * 3; g["n"] = 1
    return g, lambda t, a=1.: [setattr(o.scale, "z", h * (1 if not a else .55 + .65 * abs(math.sin(t * (9 + i % 4 * 2.3) + i * 1.7)))) for i, (o, h) in enumerate(B)]
def thumb(name="thumb", k=1., sweat=3):
    """Leo's thumb seen huge: tip at the zero point, runs down (-z), its pad looks to +y (towards the screen)"""
    g = SK.empty(name, (0, 0, 0)); m = FS.pmat("vn_skin", SKINC, .42, .15, sss=.1); SK.block(name + "_t", (.46, .40, .95), (0, 0, -.40), m, g, .19, 6); SK.block(name + "_h", (.62, .52, 1.3), (.04, -.02, -1.32), m, g, .20, 5); SK.block(name + "_n", (.27, .05, .30), (0, -.20, -.20), FS.pmat("vn_nail", "#FBD3B8", .25, .4), g, .024, 4); SK.block(name + "_c", (.92, .78, .40), (.05, -.02, -2.05), FS.pmat("vn_cuffw", "#F3EFE4", .6, .1), g, .10); SK.block(name + "_s", (1.02, .88, 2.2), (.06, -.02, -3.25), FS.pmat("vn_blue_s", "#1E56C8", .6, .1), g, .16)
    w = own("s16_sweat", "#7CC8F2", .25, "#9ED8F8"); r = random.Random(3)
    for i in range(sweat): o = E.sphere(name + "_d", .05, ((-.12, .15, -.02, .2)[i % 4], -.215 - .04 * (i % 2 == 0) * 0, (-.52, -.66, -.86, -1.1)[i % 4]), w, g, seg=14); o.scale = (.9, .5, 1.35)
    g.scale = (k,) * 3; return g
def tack(name="tack", k=1.):
    """giant gold thumbtack: point at the zero point, runs up (+z)"""
    g = SK.empty(name, (0, 0, 0)); m = FS.pmat("vn_gold", "#FFC02A", .18, .6, metallic=.55); K.lathe(name + "_h", [(0, .42), (.17, .42), (.20, .46), (.17, .56), (.15, .78), (.19, .92), (.36, .98), (.40, 1.04), (.36, 1.12), (0, 1.15)], m, g); K.lathe(name + "_n", [(0, 0), (.035, .12), (.04, .44), (0, .44)], FS.pmat("kit_steel", "#B9BBC0", .25, .2, metallic=.8), g); g.scale = (k,) * 3; return g
def meme(i, k=1., name=None):
    n = name or f"mm{i}"; g = SK.empty(n, (0, 0, -60)); SK.block(n + "_b", (.66, .035, .66), (0, .02, 0), WHITE(), g, .012); c = card(n + "_f", .60, .60, f"meme{i % 10}", g, .75, -.004); c.location.z = -.30; g.scale = (k,) * 3; return g
def drops_(f, n=3, seed=1):
    m = own("s16_sweat", "#7CC8F2", .25, "#9ED8F8"); r = random.Random(seed); O = []
    for i in range(n): x = (-1, 1)[i % 2] * r.uniform(.34, .50); o = E.sphere("sweat", .055, (x, -.63, .7), m, f.head, seg=12); o.scale = (.8, .5, 1.3); O.append((o, x, r.uniform(0, 1)))
    return lambda t: [setattr(o, "location", V(x, -.625, .74 - .55 * ((t * .8 + p) % 1))) for o, x, p in O]
def walk(f, t, per=.5, a=20): q = math.sin(2 * math.pi * t / per); f.legs["L"].rotation_euler.x = rad(a * q); f.legs["R"].rotation_euler.x = rad(-a * q); f.root.location.z += .05 * abs(q); return q
def inhand(s, f, P, q="R", off=(-.30, -.16, -.55), rot=(0, 0, 0)):
    """the phone goes with the hand"""
    s.hooks.append(lambda t: (A.upd(), setattr(P.g, "location", f.props["hand" + q].matrix_world.translation + V(*off)), setattr(P.g, "rotation_euler", RD(*rot))))
def holdup(s, f, P, at, sway=.03, w=.40):
    """he holds the big phone in front of him with both hands, screen to us"""
    P.g.location = at; k = P.k
    return lambda t: [hand(f, q, V(at[0] + x * (.25 * k + .30), at[1] + .10, at[2] + w * k + sway * math.sin(t * 5)), (-x, -.1, .25), (0, -.3, 1)) for q, x in (("R", 1), ("L", -1))]


KID = [dict(hair="messy", hair_color="ginger", skin="fair", freckles=True, outfit="hoodie", color="#2F7A74", accent="#F2C94C"), dict(hair="puffs", hair_color="black", skin="brown", lashes=True, outfit="hoodie", color="#E8B43A", accent="#F6F1E4", body="slim"), dict(hair="short", hair_color="black", skin="tan", glasses="square", outfit="tshirt", color="#F0EDE6", accent="#D9483B", pattern="stripes"),
       dict(hair="ponytail_fringe", hair_color="red", skin="porcelain", lashes=True, outfit="hoodie", color="#5E4B9A", accent="#F2C94C", body="slim"), dict(hair="hightop", hair_color="black", skin="dark", outfit="jersey", color="#E2712B", accent="#F6F1E4", text="7"), dict(hair="bob", hair_color="chestnut", skin="light", lashes=True, glasses="round", outfit="sweater", color="#C9466B", accent="#F3D9A8", under="#F6F1EA", body="slim"),
       dict(hair="buzz", hair_color="brown", skin="brown", outfit="hoodie", color="#2F6B4B", accent="#F6F1E4"), dict(hair="afro", hair_color="black", skin="dark", outfit="tshirt", color="#5FA7B8", accent="#F6F1E4"), dict(hair="long", hair_color="blond", skin="light", lashes=True, outfit="sweater", color="#8E6FC0", accent="#F6F1E4", under="#F6F1EA", body="slim"), dict(hair="tousled", hair_color="brown", skin="tan", hat="beanie", hat_color="#C9772B", outfit="jacket", color="#3E5F96", under="#F2E6C8", accent="#D8D2C4")]
def kid(i, pos, rot, mood="huge_grin", seated=False, seat_=1.3): f = CK.custom(dict(KID[i % 10], age="teen", height=(1., .95, 1.03, .97)[i % 4]), f"KID{i}", True); A.place(f, dict(pos=pos, rot=rot, seated=seated, seat=seat_)); f.show(mood); return f
def swayers(s, G, a=1., v=6.):
    Z = [(f, f.torso.rotation_euler.copy(), f.head.rotation_euler.copy()) for f in G]; s.hooks.append(lambda t: [(setattr(f.torso.rotation_euler, "x", p.x + rad(4 * a * math.sin(t * v + i * 1.7))), setattr(f.head.rotation_euler, "z", q.z + rad(9 * a * math.sin(t * v * .5 + i * 2.3)))) for i, (f, p, q) in enumerate(Z)])


# ---------------------------------------------------------------- 1 hook
def macro(s, pics, k=3.2, at=(.10, -.30, TZ - .05), rot=(-6, 0, 0)): gone("div_rail"); return Phone(pics, at, k, rot)
def a1(s):      # the voice note rockets into the wrong chat, then the camera whips away
    P = macro(s, ("chat", "seen1")); T, D = s.b.get("whip", .9), sn(s.b.get("land", .42)); n, wv = vnote("vn", .76); tr = [SK.block("tick", (.30, .04, .07), (0, 0, -60), own("vn_tick", "#FFD23C", .9, "#FFD23C"), None, .02) for i in range(10)]; p1 = P.p(.5, .50, .07); p0 = p1 + V(1.0, -1.9, -1.45)
    def go(t):
        u = min(1, .18 + .82 * t / D); e = 1 - (1 - u) ** 2; n.location = p0.lerp(p1, e); n.scale = (.76 * (1 + .14 * math.exp(-max(0, t - D) * 14) * (t >= D)),) * 3; n.rotation_euler = RD(-6, 16 * (1 - e), -12 * (1 - e)); wv(t, 1); P.g.location = V(.10, -.30 + .10 * math.exp(-max(0, t - D) * 12) * (t >= D), TZ - .05)
        for i, o in enumerate(tr): a = rad(18 + i * 36); k = (t - D) / .30; o.location = p1 + V(math.cos(a) * (.70 + .30 * k), -.06, math.sin(a) * (.34 + .34 * k)) if 0 <= k < 1 else V(0, 0, -60); o.rotation_euler = RD(0, -math.degrees(a), 0); o.scale = (max(.05, 1 - k),) * 3
    s.hooks.append(go); eye = (.3, -6, 4.0); s.light(eye, (.1, -.3, 3.3), [(.1, -.3, 3.4)]); s.camk(0, (.34, -5.3, 3.75), (.10, -.3, 3.52), 41); s.camk(D, (.26, -5.0, 3.72), (.10, -.3, 3.52), 41); s.camk(T, (.22, -4.8, 3.72), (.10, -.3, 3.52), 41); s.camk(T + .12, (.5, -4.2, 3.8), (3.4, .4, 3.6), 42); kick(s, D)
def a2(s):      # frozen
    f = seat(s); P = Phone(("seen1", "seen3"), (0, 0, -60), 1.15, id="ph"); T = sn(s.b.get("ping", .35)); s.hooks.append(lambda t: P.set("seen1" if t < T else "seen3")); at = (.15, .46, TZ + .02); H = holdup(s, f, P, at, 0)
    K_ = ((0, 0, 2), (.10, -5, -5), (T, -3, -2), (T + .1, -6, -5), (2, -5, -3))
    for t in sorted({k[0] for k in K_} | {i * .05 for i in range(33)}):      # many small steps; leaning forward would push the hands through the phone
        (t0, l0, h0), (t1, l1, h1_) = next(((a, b) for a, b in zip(K_, K_[1:]) if a[0] <= t <= b[0])); u = sm((t - t0) / (t1 - t0)); l, h = l0 + (l1 - l0) * u, h0 + (h1_ - h0) * u; A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(h, 0, 2); A.upd(); H(0); s.pose(f, t)
    s.face(f, -9, "uhoh"); s.face(f, .08, "terrified"); s.face(f, T, "terrified", "AH"); shake(f, s, .10, 9, .018); s.hooks.append(drops_(f, 3)); eye = (.2, -6, 4.2); s.light(eye, (.15, 1.2, 3.5), [(.15, 1.7, 3.9)]); s.camk(0, (-1.6, -4.4, 4.0), (-1.6, 1.0, 3.55), 40); s.camk(.12, (.25, -4.3, 4.05), (.15, 1.0, 3.42), 40); s.camk(2, (.18, -3.3, 4.0), (.15, 1.1, 3.50), 40); kick(s, sn(.10))


# ---------------------------------------------------------------- 2 stakes
def b1(s):      # the slip: from CRUSH down to AP CALC
    P = macro(s, ("list", "listx")); T, D = s.b.get("slip", 1.1), s.b.get("send", 1.5); D = sn(max(D, T + .18)); th = thumb("thumb", .92); n, wv = vnote("vn", .42); q0, q1, q2 = P.p(.86, .42, .34), P.p(.86, .41, .05), P.p(.86, .69, .05)
    def go(t):
        w = .04 * math.sin(t * 17)
        if t < T: p = q0.lerp(q0 + V(0, .10, .02), abs(math.sin(t * 5))) + V(w, 0, 0)
        else: u = sm((t - T) / max(.10, D - T)); p = q1.lerp(q2, u) + V(.10 * math.sin(math.pi * u), 0, 0)
        if t > D + .12: p = q2 + V(.55, -.45, -.75) * sm((t - D - .12) / .22)
        th.location = p + V(0, -.15, .10); th.rotation_euler = RD(14, -24 - 10 * (t > T) * sm((t - T) / .1), 0); P.set("list" if t < D else "listx"); e = max(0, t - D); n.location = P.p(.5, .66, .10).lerp(P.p(.5, .84, .08), sm(e / .22)) if e > 0 else V(0, 0, -60); n.scale = (.72 * min(1, .25 + e / .16) * (1 + .12 * math.sin(e * 24) * math.exp(-e * 7)),) * 3; n.rotation_euler = RD(-6, 0, 0); wv(t); P.g.location = V(.10 + (.035 * math.sin(e * 60) * math.exp(-e * 8) if e > 0 else 0), -.30, TZ - .05)
    s.hooks.append(go); eye = (.3, -6, 4.0); s.light(eye, (.1, -.3, 3.3), [(.1, -.3, 3.4)]); s.camk(0, (.4, -5.7, 3.7), (.12, -.3, 3.42), 40); s.camk(T, (.3, -5.3, 3.7), (.12, -.3, 3.42), 40); s.camk(D + .1, (.22, -4.8, 3.65), (.12, -.3, 3.36), 40); s.camk(3.5, (.2, -4.6, 3.65), (.12, -.3, 3.36), 40); kick(s, D)
def b2(s):      # a normal guy: "hey"
    f = CK.make("student"); A.place(f, dict(pos=(-.35, 1, 0), rot=6, seated=False)); T = min(s.b.get("hey", .9), s.len * .36); P = Phone(("hey",), (0, 0, 0), 1.35, id="ph"); inhand(s, f, P, "R", (0, -.24, .08), (-4, 0, -6))
    for t, u in ((0, 0), (T - .1, 0), (T + .05, 1), (T + .4, .7), (3, .8)): A.zero(f); f.torso.rotation_euler = RD(-3, 0, 0); f.head.rotation_euler = RD(4 - 7 * u, 5 * u, 6); A.upd(); hand(f, "R", loc(f, 1.12, -.9, 2.45), (-.3, -.3, .9), (0, -1, 0)); hand(f, "L", loc(f, -1.0, -.35, 1.75), (0, -.6, -.6)); s.pose(f, t)
    g = SK.empty("heyb", (0, 0, 0)); SK.block("hey_b", (1.45, .16, .74), (0, 0, 0), own("vn_green", "#19B35A", .7, "#19B35A"), g, .07); txt("hey", .56, WHITE(), g, (0, -.10, .04)); SK._mesh("hey_t", [(-.55, -.02, -.30), (-.20, -.02, -.30), (-.62, -.02, -.62)], [(0, 1, 2)], own("vn_green", "#19B35A", .7, "#19B35A"), g)
    s.hooks.append(lambda t: (setattr(g, "location", V(1.35, .55, 4.55 + .03 * math.sin(t * 4))), setattr(g, "scale", (max(.001, sm((t - T + .05) / .12) * (1 + .25 * math.exp(-max(0, t - T) * 12) * math.sin(max(0, t - T) * 30))),) * 3))); s.face(f, -9, "smile"); s.face(f, T + .1, "smirk"); eye = (.2, -8, 4.1); s.light(eye, (0, 1, 3.4)); s.camk(0, (.35, -6.6, 4.0), (.30, 1, 3.40), 38); s.camk(max(1.8, s.len + .1), (.3, -6.1, 4.0), (.32, 1, 3.44), 38); creep(s)
def b3(s):      # SEEN BY 14/40
    f = seat(s); N_ = [f"seen{n}" for n in (1, 2, 3, 4, 5, 6)]; P = Phone(N_, (0, 0, 0), 1.95, id="ph", rot=(-5, 0, 0)); T = s.b.get("rise", .1); E_ = max(.5, s.len - .25); at = (.15, .30, TZ - .30); H = holdup(s, f, P, at, 0, .30)
    for t, l, h in ((0, 2, 4), (T, 2, 2), (E_, -4, -4), (4, -8, -6)): A.zero(f); f.torso.rotation_euler.x = rad(l); f.head.rotation_euler = RD(h, 0, -3); A.upd(); H(0); s.pose(f, t)
    def go(t): t = qt(t); i = max(0, min(5, int((t - T) / (E_ - T) * 6))); P.set(N_[i]); u = ((t - T) / (E_ - T) * 6) % 1 if T < t < E_ else 1; P.g.scale = (1.95 * (1 + .035 * (1 - u)),) * 3
    s.hooks.append(go); s.hooks.append(drops_(f, 4)); s.face(f, -9, "uhoh", None, (0, -4)); s.face(f, T + .5, "terrified", None, (0, -3)); s.face(f, E_, "terrified", "AH"); eye = (.2, -5, 4.2); s.light(eye, (.15, 1.2, 3.5), [(.15, 1.7, 3.9)]); s.camk(0, (.35, -5.2, 4.0), (.15, .8, 3.50), 38); s.camk(E_, (.25, -4.6, 3.95), (.15, .8, 3.50), 38); s.camk(4, (.2, -4.3, 3.95), (.15, .8, 3.50), 38); snap(s, E_)
def b4(s):      # the counter, close
    N_ = [f"seen{n}" for n in (7, 9, 10, 11, 12, 13, 14)]; P = macro(s, N_, 2.7); E_ = min(.95, s.len * .6)
    def go(t): t = qt(t); u = t / E_ * 7; P.set(N_[min(6, int(u))]); P.g.scale = (2.7 * (1 + .03 * (1 - u % 1) * (u < 7)),) * 3
    s.hooks.append(go); eye = (.3, -6, 4.0); s.light(eye, (.1, -.3, 3.3), [(.1, -.3, 3.4)]); s.camk(0, (.35, -5.8, 3.5), (.12, -.3, 2.76), 40); s.camk(2.4, (.15, -5.0, 3.4), (.12, -.3, 2.74), 40); snap(s, E_, .10)


# ---------------------------------------------------------------- 3 the leaked audio
def c1(s):      # the waveform
    P = macro(s, ("wave",)); w = own("vn_wv", "#46A6FF", 1.2, "#46A6FF"); B = [SK.block("wv", (.021, .02, 1.), P.l(.09 + i * .82 / 12, .52, .012), w, P.g, .008) for i in range(13)]; W_ = W.get("03", {}).get("words", [])
    def go(t):
        v = any(a - .03 <= t - s.off <= b + .03 for _, a, b in W_) if W_ else t > s.b.get("play", .1)
        for i, o in enumerate(B): e = 1 - abs(i - 6) / 8.5; o.scale.z = .02 + (.34 * e * abs(math.sin(t * (11 + i % 5 * 2.1) + i * 1.9)) + .03 if v else 0)
        P.g.scale = (3.2 * (1 + (.012 * math.sin(t * 40) if v else 0)),) * 3
    s.hooks.append(go); eye = (.3, -6, 4.0); s.light(eye, (.1, -.3, 3.3), [(.1, -.3, 3.4)]); s.camk(0, (.45, -5.6, 3.8), (.10, -.3, 3.62), 40); s.camk(2.2, (.15, -4.7, 3.7), (.10, -.3, 3.60), 40)
def c2(s):      # flashback: smooth operator
    f = seat(s); P = Phone(("rec",), (0, 0, 0), 1.2, id="ph"); inhand(s, f, P, "R", (-.06, -.24, .10), (-6, 0, -14)); T = s.b.get("wink", .45); PH = sparkles()
    for i in range(8): t = i * .3; b = (-1) ** i; A.zero(f); f.torso.rotation_euler = RD(9, 5 + 2 * b, 0); f.head.rotation_euler = RD(-5 + 3 * b, 9, 14); A.upd(); hand(f, "R", loc(f, .90, -1.12, 2.25), (-.3, -.2, .9), (0, -1, 0)); hand(f, "L", loc(f, -.80, -1.05, 2.10 + .03 * b), (.5, -.6, .1)); s.pose(f, t)
    s.hooks.append(PH); talk(s, f, "smirk", "03"); s.face(f, T, "smirk", None, (3, 0)); eye = (.2, -6, 4.2); s.light(eye, (.15, 1.2, 3.5), [(.15, 1.7, 3.9)]); s.camk(0, (.45, -4.6, 4.05), (.20, 1.1, 3.55), 40); s.camk(2.4, (.30, -3.9, 4.0), (.20, 1.1, 3.60), 40)
def sparkles():
    m = own("vn_spark", "#FF8FC4", 1., "#FF8FC4"); O = []; r = random.Random(4)
    for i in range(7):
        g = SK.empty(f"hs{i}", (0, 0, -60)); [setattr(E.sphere("hs_a", .10, (x, 0, .05), m, g, seg=14), "scale", (1, .6, 1)) for x in (-.075, .075)]; o = SK.block("hs_c", (.20, .10, .20), (0, 0, -.02), m, g, .03); o.rotation_euler = RD(0, 45, 0); O.append((g, r.uniform(-1.5, 1.7), r.random(), r.uniform(.7, 1.3)))
    return lambda t: [(setattr(g, "location", V(.15 + (x if abs(x) > .85 else .9 * math.copysign(1, x)) * .82 + .06 * math.sin(t * 4 + p * 6), 1.0, 2.6 + 2.6 * ((t * .45 + p) % 1))), setattr(g, "scale", (k * math.sin(math.pi * ((t * .45 + p) % 1)) + .001,) * 3)) for g, x, p, k in O]
def c3(s):      # he hears it again and slides under the table
    f = seat(s); T = s.b.get("sink", .1); P = Phone(("wave",), (-.52, .10, TZ), .95, (-12, 0, -10), id="ph")
    for t, u in ((0, 0), (T, 0), (T + .75, 1), (3, 1.15)): A.zero(f); f.root.location.z -= .82 * u; f.torso.rotation_euler.x = rad(6); f.head.rotation_euler = RD(6 - 4 * u, 0, 0); A.upd(); [hand(f, q, f.head.matrix_world @ V(x * .86, -.12, .34), (-x * .1, -.1, 1), (x, 0, 0), "flat") for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.face(f, -9, "terrified"); s.face(f, T + .3, "uhoh"); s.face(f, T + .6, "dead"); eye = (.2, -6, 4.2); s.light(eye, (.15, 1.2, 3.4), [(.15, 1.7, 3.9), (.15, 1.7, 3.2)]); s.camk(0, (.30, -4.4, 4.0), (.05, 1.1, 3.45), 41); s.camk(1.6, (.2, -3.9, 3.8), (.05, 1.1, 3.22), 41); kick(s, sn(.05))


# ---------------------------------------------------------------- 4 the obvious fix
def d1(s):      # UNSEND does nothing
    P = macro(s, ("unsend",)); T, R_ = s.b.get("slam", .14), sn(max(.41, s.b.get("red", .2))); th = thumb("thumb", .92); g = SK.empty("btn", P.l(.5, .60, .02), P.g); k = 1 / P.k; g.scale = (k,) * 3; A_ = []
    for nm, c, e, t_ in (("grey", "#8D929B", .35, "UNSEND"), ("red", "#E3121C", .9, "EXPIRED")): q = SK.empty("btn_" + nm, (0, 0, 0), g); SK.block("btn_b" + nm, (1.18, .16, .46), (0, 0, 0), own("vn_b" + nm, c, e, c), q, .06); txt(t_, .235 if nm == "grey" else .22, WHITE(), q, (0, -.09, 0 if nm == "grey" else -.07)); nm == "red" and txt("UNSEND", .12, WHITE(), q, (0, -.09, .13)); A_.append(q)
    def go(t):
        hit = [T + i * .27 for i in range(9)]; d = min(abs(t - h) for h in hit); u = 1 - sm(d / .10); th.location = P.p(.80, .665, .10) + V(.05, -.10 - .42 * (1 - u), -.02 - .22 * (1 - u)); th.rotation_euler = RD(16, -30, 0); r = t >= R_
        for q, on in zip(A_, (not r, r)): [setattr(o, "hide_render", not on) for o in q.children_recursive]
        g.location = P.l(.5, .60, .02) + V((.012 * math.sin(t * 70) if r else 0), .012 * u, 0)
    s.hooks.append(go); eye = (.3, -6, 4.0); s.light(eye, (.1, -.3, 3.3), [(.1, -.3, 3.4)]); s.camk(0, (.4, -5.4, 3.7), (.14, -.3, 3.42), 40); s.camk(max(1.4, s.len + .1), (.2, -4.7, 3.65), (.14, -.3, 3.36), 40); [kick(s, T + i * .27, .007) for i in range(4)]
def d2(s):      # Mach 5
    f = seat(s); P = Phone(("bury",), (0, 0, 0), 1.1, (-52, 0, 180), id="ph"); P.g.location = (.15, .25, TZ + .32); M_ = [meme(i, 1.05) for i in range(9)]; r = random.Random(8); Q = [(r.uniform(-1.7, 1.7), r.uniform(.8, 1.2)) for _ in M_]
    for i in range(int(s.len / .0667) + 3): t = i * .0667; b = (-1) ** i; A.zero(f); f.torso.rotation_euler = RD(15, 2 * b, 0); f.head.rotation_euler = RD(6, 3 * b, 0); A.upd(); [hand(f, q, V(.15 + x * .52, .42, TZ + .62 + .16 * b * x), (-x * .5, -.8, -.2), (0, 0, 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    def go(t):
        for i, (o, (x, v)) in enumerate(zip(M_, Q)): u = ((t + .22) * 1.5 - i / 9) % 1; x_ = (1 if i % 2 else -1) * (.70 + .07 * abs(x)); o.location = V(.15 + x_ * min(1, u * 4.5), .15 - .55 * u, TZ + .62 + 3.0 * u * v); o.rotation_euler = RD(-8, 12 * x * u, 0); o.scale = (.62 * sm(u * 5) + .001,) * 3
    s.hooks.append(go); s.face(f, -9, "frantic", None, (0, -3)); s.face(f, .45, "terrified", None, (0, -3)); s.face(f, .75, "frantic", None, (0, -3)); eye = (.2, -6, 4.2); s.light(eye, (.15, 1.2, 3.4), [(.15, 1.7, 3.9)]); s.camk(0, (.3, -5.2, 4.1), (.15, 1.0, 3.42), 39); s.camk(1.6, (.15, -4.4, 4.05), (.15, 1.0, 3.45), 39)
def d3(s):      # thirty memes on top of it
    P = macro(s, ("bury",)); n, wv = vnote("vn", .82); n.location = P.p(.56, .31, .05); n.rotation_euler = RD(-6, 0, 0); r = random.Random(12); O = []; N = 15
    for i in range(N): u, v = ((i * .38 + .22) % 1) * .76 + .12, .90 - .62 * (i / N) + r.uniform(-.03, .03); O.append((meme(i, .92, f"m{i}"), u, v, r.uniform(-16, 16), i * (s.len - .45) / N))
    def go(t):
        wv(t)
        for i, (o, u, v, a, t0) in enumerate(O): k = min(1, max(0, (t - t0 + .10) / .16)); o.location = P.p(u, v, .10 + .028 * i + 1.0 * (1 - k) ** 2) + V(0, 0, 1.3 * (1 - k)) if k > 0 else V(0, 0, -60); o.rotation_euler = RD(-6, a + 60 * (1 - k), 0)
    s.hooks.append(go); eye = (.3, -6, 4.0); s.light(eye, (.1, -.3, 3.3), [(.1, -.3, 3.4)]); s.camk(0, (.35, -5.6, 3.75), (.10, -.3, 3.45), 40); s.camk(2.2, (.15, -4.9, 3.7), (.10, -.3, 3.42), 40)


# ---------------------------------------------------------------- 5 it backfires
def e1(s):      # Mom
    m = CK.make("mom"); A.place(m, dict(pos=(0, -2.3, 0), rot=6, seated=False)); L_ = ladle(); T = s.b.get("yell", .05)
    for i in range(12): t = i * .16; b = (-1) ** i; A.zero(m); m.torso.rotation_euler = RD(12, 0, 3 * b); m.head.rotation_euler = RD(-8 + 3 * b, 0, 0); A.upd(); hand(m, "R", loc(m, 1.12, -.75, 2.80 + .10 * b), (0, -.4, .9), (0, -1, 0)); hand(m, "L", loc(m, -1.10, -.80, 2.45), (-.3, -.7, .4), (0, 0, 1), "flat"); s.pose(m, t)
    s.hooks.append(lambda t: (A.upd(), setattr(L_, "location", m.props["handR"].matrix_world.translation + V(-.02, -.10, .02)), setattr(L_, "rotation_euler", RD(10, 10 + 6 * math.sin(t * 20), 0)))); s.face(m, -9, "shouting"); [s.face(m, .1 + i * .13, "shouting", VS[i % 6]) for i in range(8)]
    eye = (.3, -9, 4.2); s.light(eye, (0, -2.3, 3.4)); s.camk(0, (.4, -10.3, 3.9), (.08, -2.3, 3.15), 38); s.camk(.14, (.3, -8.9, 3.95), (.08, -2.3, 3.30), 38); s.camk(max(1.6, s.len + .1), (.25, -8.4, 3.95), (.08, -2.3, 3.32), 38); snap(s, T + .10)
def e2(s):      # he flinches, the phone jumps
    f = seat(s); T = s.b.get("flinch", .1); P = Phone(("menu",), (0, 0, 0), 1.15, id="ph"); R0 = V(.15, .30, TZ + .12)
    for t, u in ((0, 0), (T, 0), (T + .10, 1), (T + .30, .5), (T + .45, .9), (T + .65, .4), (3, .6)): A.zero(f); f.root.location.z += .12 * u * (t < T + .2); f.torso.rotation_euler = RD(-10 * u, 0, 0); f.head.rotation_euler = RD(8 - 14 * u, 0, 26 * min(1, u * 1.5) if t < T + .3 else 0); A.upd(); [hand(f, q, V(.15 + x * (.60 + .30 * u), .68 - .23 * u, TZ + .62 + .9 * u * (.7 + .3 * x)), (-x * (1 - .4 * u), -.1 - .5 * u, .22), (0, -.3 * (1 - u), 1)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.hooks.append(lambda t: (setattr(P.g, "location", R0 + V(.14 * math.sin(max(0, t - T) * 7), -.15, max(0, 3.6 * max(0, t - T) - 5.6 * max(0, t - T) ** 2))), setattr(P.g, "rotation_euler", RD(-10, 22 * math.sin(max(0, t - T) * 9), 10 * math.sin(max(0, t - T) * 6))))); s.face(f, -9, "frantic", None, (0, -3)); s.face(f, T, "terrified", "AH"); s.face(f, T + .4, "terrified", None, (0, 4)); eye = (.2, -6, 4.2); s.light(eye, (.15, 1.2, 3.5), [(.15, 1.7, 3.9)]); s.camk(0, (.3, -5.1, 4.05), (.15, 1.0, 3.42), 39); s.camk(1.4, (.2, -4.5, 4.05), (.15, 1.0, 3.50), 39)
def e3(s):      # PIN MESSAGE
    P = macro(s, ("menu", "pinned")); T, D = s.b.get("hit", .3), s.b.get("tack", .6); D = max(D, T + .16); C_ = sn(T + .06); th = thumb("thumb", .92); tk = tack("tack", .75); n, wv = vnote("vn", .86); p1 = P.p(.95, .79, .05); q = P.p(.97, .305, .10)
    def go(t):
        u = sm((t - T + .14) / .14); v = sm((t - T - .10) / .18); th.location = p1 + V(0, -.62 * (1 - u) - .9 * v, -.5 * (1 - u) - 1.8 * v); th.rotation_euler = RD(16, -34, 0); P.set("menu" if t < C_ else "pinned"); n.location = P.p(.5, .305, .06) if t >= C_ else V(0, 0, -60); n.rotation_euler = RD(-6, 0, 0); wv(t, 1); k = min(1, max(0, (t - D + .13) / .13)); e = max(0, t - D)
        tk.location = q + V(.75, -2.6, 1.9) * (1 - k) ** 1.4 if t > D - .13 else V(0, 0, -60); tk.rotation_euler = RD(62 + 7 * math.sin(e * 45) * math.exp(-e * 7), 0, 20); P.g.location = V(.10, -.30 + .16 * math.exp(-e * 9) * (e > 0) * math.cos(e * 40), TZ - .05)
    s.hooks.append(go); eye = (.3, -6, 4.0); s.light(eye, (.1, -.3, 3.3), [(.1, -.3, 3.4)]); s.camk(0, (.4, -5.2, 3.6), (.14, -.3, 3.05), 41); s.camk(T + .08, (.35, -5.0, 3.6), (.14, -.3, 3.08), 41); s.camk(D, (.28, -5.1, 3.75), (.26, -.3, 3.45), 38); s.camk(2.4, (.30, -4.7, 3.8), (.28, -.3, 3.50), 38); kick(s, D, .016)


# ---------------------------------------------------------------- 6 dread
def f1(s):      # everybody turns round
    f = CK.make("leo"); T = min(.28, s.b.get("turn", .45)); A.place(f, dict(pos=(0, 2.0, 0), rot=0, seated=False)); G = [kid(i, (x, y, 0), 0, "flat") for i, (x, y) in enumerate(((-2.15, 4.2), (2.2, 4.4), (-3.5, 6.4), (3.6, 6.6), (-1.55, 8.8), (1.6, 9.2)))]; P = Phone(("seen39",), (0, 0, 0), .95, id="ph", rot=(-20, 0, 180)); 
    for i in range(14): t = i * .1; A.zero(f); f.root.location = V(0, 2.6 - .8 * min(t, T), 0); q = walk(f, t if t < T else 0, .6, 16); f.torso.rotation_euler.x = rad(7); f.head.rotation_euler = RD(2, 0, 0 if t < T else 24 * math.sin((t - T) * 9)); A.upd(); [hand(f, h, loc(f, x * .42, -.98, 2.45), (-x * .5, -.4, .7)) for h, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    s.hooks.append(lambda t: (A.upd(), setattr(P.g, "location", loc(f, 0, -1.12, 2.25)), [setattr(g.root.rotation_euler, "z", rad(mix(180 + (-25, 30, 20, -20, 10, -12)[i], math.degrees(math.atan2(-(g.root.location.x), (g.root.location.y - 0))) * -1 * 0 + (28, -28, 20, -20, 10, -10)[i], sm((t - T + .02 * i) / .14)))) for i, g in enumerate(G)]))
    s.face(f, -9, "worried"); s.face(f, T + .1, "terrified"); eye = (.1, -8, 4.1); s.light(eye, (0, 2, 3.4)); s.camk(0, (.15, -7.6, 4.2), (0, 2, 3.25), 34); s.camk(1.4, (.1, -6.6, 4.2), (0, 2, 3.35), 34); snap(s, T + .16)
def f2(s):      # SEEN BY 39/40
    P = Phone(("seen39", "seen39b"), (0, 0, 1.9), 2.7, (-6, 0, 0)); T = s.b.get("pulse", .1); th = thumb("thumb", .92)
    def go(t): t = qt(t); q = ((t - T) % .72); on = q < .12 or .17 < q < .29; P.set("seen39" if on else "seen39b"); P.g.scale = (2.7 * (1 + .03 * on),) * 3; th.location = P.p(1.02, .86, .02) + V(.04, 0, 0); th.rotation_euler = RD(8, -26, 0)
    s.hooks.append(go); eye = (.3, -6, 4.0); s.light(eye, (0, 0, 3.4)); s.camk(0, (.30, -5.5, 3.4), (.05, 0, 2.86), 40); s.camk(2.0, (.1, -4.9, 3.3), (.05, 0, 2.84), 40)
LX, LY = -4.55, 2.35      # hinge of the open locker
def locker(s, deg=0):
    g = SK.empty("odoor", (LX, LY, 0)); a, dk, st = FS.pmat("sc_lock", PS.LOCK, .38, .25), FS.pmat("sc_dark", "#4A1F16", .7, 0), FS.pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7); SK.block("od_d", (1.75, .10, 5.75), (.875, 0, 3.12), a, g, .035); [SK.block("od_v", (.85, .03, .055), (.85, y, 5.55 - .15 * k), dk, g, .01) for k in range(4) for y in (-.06, .06)]; SK.block("od_h", (.13, .10, .42), (1.55, .10, 2.95), st, g, .03); g.rotation_euler.z = rad(deg); return g
def flyer(g):      # the joke to look twice for: a notice taped to the locker door
    c = card("lost", .84, 1.08, "lost", g, .75, -.075); c.location = (1.22, 0, 3.55); c.rotation_euler.y = rad(3); [setattr(SK.block("lost_t", (.26, .012, .09), (1.22 + x, -.082, 4.60), FS.pmat("vn_tape", "#F2E6B8", .6, .1), g, 0), "rotation_euler", RD(0, a, 0)) for x, a in ((-.32, 32), (.36, -30))]
def hideleo(s, pos=(-3.55, 1.05, 0), q="L"):
    f = CK.make("leo"); A.place(f, dict(pos=pos, rot=16 if q == "L" else -4, seated=False)); P = Phone(("seen39",), (0, 0, 0), .9 if q == "L" else 1.05, id="ph"); inhand(s, f, P, q, (.04, -.24, .06), (-10, 0, 8)); return f, P
def f3(s):      # hunched behind the locker door
    g = locker(s); flyer(g); f, P = hideleo(s, (-2.02, 3.45, 0), "R"); T = s.b.get("hide", .1); G = [kid(3, (-1.0, 8.0, 0), 20, "grin"), kid(4, (.6, 8.6, 0), -24, "grin")]; swayers(s, G); s.hooks.append(lambda t: setattr(g.rotation_euler, "z", rad(-34 * (1 - sm((t - T + .1) / .35)))))
    for t, u, z in ((0, 0, 40), (T + .25, 1, 10), (.9, 1.05, -26), (1.3, 1.0, -26), (1.7, 1.1, 8), (3.2, 1.15, 0)): A.zero(f); f.root.location.z -= .10 * u; f.torso.rotation_euler = RD(6 + 10 * u, 0, 0); f.head.rotation_euler = RD(-6, 0, z); A.upd(); hand(f, "L", loc(f, -.58, -.85, 1.70), (.4, -.6, .3), (0, -1, 0)); hand(f, "R", loc(f, .62, -1.02, 1.95), (-.4, -.4, .8), (0, -1, 0)); s.pose(f, t)
    shake(f, s, T + .2, 9, .016); s.hooks.append(drops_(f, 6)); s.face(f, -9, "terrified"); s.face(f, .9, "uhoh", None, (5, 0)); s.face(f, 1.7, "dead"); eye = (-2.4, -6, 4.1); s.light(eye, (-3.4, 1, 3.5)); s.camk(0, (-1.5, -4.0, 4.0), (-2.25, 3, 3.30), 38); s.camk(2.6, (-1.7, -2.6, 4.0), (-2.30, 3, 3.45), 38)


# ---------------------------------------------------------------- 7 Devon
def g1(s):      # slides in
    g = locker(s); f, P = hideleo(s); d = C7.make("DEVON"); T = s.b.get("slide", .05); A.place(d, dict(pos=(-1.20, .9, 0), rot=-20, seated=False)); D0 = d.root.location.copy(); Q = Phone(("wave",), (0, 0, 0), 1.35, id="pd"); n, wv = vnote("vn", .62); s.hooks.append(lambda t: (setattr(n, "location", Q.g.location + V(-.10, -.10, 1.75 + .05 * math.sin(t * 9))), setattr(n, "rotation_euler", RD(-6, 8 * math.sin(t * 7), 0)), wv(t))); inhand(s, d, Q, "R", (-.02, -.24, .08), (-6, 0, -8)); s.hooks.append(s.hooks.pop(-2))
    for t, u, b in ((0, 0, 0), (T + .28, 1, 0), (T + .45, 1, 1), (T + .75, 1, .3), (T + 1.0, 1, 1), (3, 1, .4)): A.zero(d); d.root.location = D0 + V(4.2, -.3, 0) * (1 - u); d.torso.rotation_euler = RD(4 - 6 * b, 16 * (1 - u), 0); d.head.rotation_euler = RD(-6 * b, -6 * b, -6); d.legs["L"].rotation_euler.y = rad(18 * (1 - u)); d.legs["R"].rotation_euler.y = rad(-14 * (1 - u)); A.upd(); hand(d, "R", loc(d, 1.12, -.60, 2.55 + .15 * b), (0, -.4, .9), (0, -1, 0)); hand(d, "L", loc(d, -.85, -.95, 2.0 + .25 * b), (-.2, -.8, .4)); s.pose(d, t)
    for t, u in ((0, 0), (T + .2, 0), (T + .32, 1), (3, .5)): A.zero(f); f.torso.rotation_euler = RD(14 - 18 * u, -5 * u, 0); f.head.rotation_euler = RD(-4, 0, 30 * u); A.upd(); hand(f, "L", loc(f, -.62, -1.0, 1.98), (.5, -.4, .7), (0, -1, 0)); hand(f, "R", loc(f, .98, -.70, 1.90 + .25 * u), (-.2, -.8, .3), (0, -1, 0)); s.pose(f, t)
    talk(s, d, "huge_grin", "07"); s.face(f, -9, "uhoh"); s.face(f, T + .2, "terrified", "AH"); s.face(f, T + .8, "uhoh"); eye = (-1.8, -7, 4.1); s.light(eye, (-2.4, 1, 3.5)); s.camk(0, (-1.9, -7.4, 4.0), (-2.12, 1, 3.15), 31); s.camk(max(1.4, s.len + .1), (-1.9, -7.0, 4.0), (-2.05, 1, 3.25), 31); creep(s)
def g2(s):      # FREE DUMP-LINGS
    T = s.b.get("peace", .2); G = [CK.make("nina"), CK.make("hoops_leo"), CK.make("nia_a")]; Y = (1.5, .2, 1.5); X = (-2.0, -.30, 2.25); B = [kid(i + 5, (x, y, 0), r_) for i, (x, y, r_) in enumerate(((-3.0, 5.0, 14), (-1.1, 5.6, 6), (1.2, 5.4, -6), (3.1, 5.1, -14)))]; swayers(s, B, 1.4, 9)
    for k, f in enumerate(G):
        A.place(f, dict(pos=(X[k], Y[k] + 1.2, 0), rot=(12, 0, -12)[k], seated=False)); L0 = f.root.location.copy()
        for i in range(int(s.len / .17) + 3):
            t = i * .17; b = (-1) ** (i + k); A.zero(f); f.root.location = L0 + V(0, -.55 * t, .10 * (b > 0)); f.torso.rotation_euler = RD(-3, 4 * b, 0); f.head.rotation_euler = RD(-6, -6 * b, 0); A.upd(); q = ("L", "R", "R")[k]; x = -1 if q == "L" else 1; hand(f, q, loc(f, x * (.98, 1.12, .98)[k], (-.45, .05, -.45)[k], (3.4, 4.55, 3.4)[k] + .14 * b), (0, -.3, 1), (0, -1, 0)); o = "R" if q == "L" else "L"; hand(f, o, loc(f, -x * .95, -.75, 2.35 - .08 * b), (0, -.8, .3)); s.pose(f, t)
        s.face(f, -9, "huge_grin"); [s.face(f, i * .17 + k * .05, "huge_grin", VS[(i + k) % 6] if i % 3 != 2 else None) for i in range(int(s.len / .17) + 1)]; peace(s, f, ("L", "R", "R")[k])
    eye = (.1, -8, 4.1); s.light(eye, (0, 1, 3.5)); s.camk(0, (.2, -7.6, 3.9), (.05, 1.5, 3.45), 27); s.camk(2.6, (.05, -7.4, 3.9), (.05, 1.0, 3.45), 27); creep(s, .06)
def peace(s, f, q):
    """two raised fingers on the mitt"""
    g = SK.empty(f.name + "_pc", (0, 0, 0)); m = f.skin if getattr(f, "skin", None) else FS.pmat("vn_skin", SKINC, .42, .15)
    for a in (-1, 1): SK.block(f.name + "_fg", (.13, .14, .46), (a * .10, 0, .26), m, SK.empty(f.name + f"_fe{a}", (0, 0, 0), g), .055, 4).parent.rotation_euler = RD(0, a * 15, 0)
    s.hooks.append(lambda t: (A.upd(), setattr(g, "location", f.props["hand" + q].matrix_world.translation + V(0, -.04, .30))))
def g3(s):      # shakes him like a champion
    g = locker(s); f = CK.make("leo"); d = C7.make("DEVON"); A.place(f, dict(pos=(-2.75, 1.0, 0), rot=12, seated=False)); A.place(d, dict(pos=(-.62, 1.0, 0), rot=-26, seated=False)); L0 = f.root.location.copy(); kid(4, (1.3, 5.4, 0), -20); kid(8, (-.4, 6.2, 0), 0); kid(1, (2.8, 5.8, 0), -26)
    for i in range(14): t = i * .1; b = (-1) ** i; A.zero(f); f.torso.rotation_euler = RD(3 * b, 5 * b, 0); f.head.rotation_euler = RD(-5 * b, -7 * b, 14); A.upd(); [hand(f, q, loc(f, x * 1.05, -.45, 1.95 + .1 * b), (0, -.6, -.3)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t); A.zero(d); d.torso.rotation_euler = RD(5, 3 * b, 8); d.head.rotation_euler = RD(-6, 5 * b, -8); A.upd(); hand(d, "L", f.torso.matrix_world @ V(.05, -.78, 1.12), (-1, .25, 0), (0, 0, 1)); hand(d, "R", loc(d, 1.35, -.05, 3.85 + .15 * b), (0, -.3, 1), (0, -1, 0)); s.pose(d, t)
    talk(s, d, "huge_grin", "07"); s.face(f, -9, "disbelief"); s.face(f, .5, "uhoh"); eye = (-1.6, -7, 4.1); s.light(eye, (-1.9, 1, 3.5)); s.camk(0, (-1.7, -6.9, 4.0), (-1.42, 1, 3.40), 30); s.camk(1.4, (-1.5, -6.5, 4.0), (-1.40, 1, 3.45), 30); creep(s)


# ---------------------------------------------------------------- 8 his crush
def two(s): f = CK.make("leo"); c = CK.make("crush"); A.place(f, dict(pos=(-1.05, 1, 0), rot=26, seated=False)); A.place(c, dict(pos=(1.1, 1, 0), rot=-32, seated=False)); return f, c
def h1(s):      # taps his shoulder
    f, c = two(s); c.root.location.x += .60; T = s.b.get("tap", .8); C0 = c.root.location.copy()
    for i in range(24):
        t = i * .1; u = min(1, t / max(.2, T - .10)); A.zero(c); c.root.location = C0 + V(.8, .9, 0) * (1 - u); walk(c, t if u < 1 else 0, .5, 20); c.torso.rotation_euler = RD(2, 0, 6 * (u >= 1)); c.head.rotation_euler = RD(-3, 4 * math.sin(t * 5), 4); A.upd(); k = sm((t - T + .14) / .12) * (1 if t < T + .35 else 1 - sm((t - T - .35) / .2)); k *= 1 - .35 * (T + .08 < t < T + .2); hand(c, "L", loc(c, -.75, -.75, 2.4).lerp(f.torso.matrix_world @ V(.66, -.74, 1.30), k), (-1, .3, 0), (0, 0, 1)); hand(c, "R", loc(c, .95, -.4, 1.95), (0, -.8, -.3)); s.pose(c, t)
    for t, u in ((0, 0), (T, 0), (T + .08, 1), (T + .3, .2), (3, 0)): A.zero(f); f.torso.rotation_euler = RD(-2, -4 * u, 0); f.head.rotation_euler = RD(3, -5 * u, 8 + 12 * (t >= T)); A.upd(); [hand(f, q, loc(f, x * (1.0 - .35 * (x > 0) * 0), -.55, 1.95 + .25 * u), (0, -.7, -.2)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, t)
    talk(s, c, "smile", "08"); s.face(f, -9, "dead"); s.face(f, T - .12, "terrified"); s.face(f, T + .38, "huge_grin"); eye = (.1, -8, 4.1); s.light(eye, (.1, 1, 3.4)); s.camk(0, (.15, -8.0, 4.0), (.30, 1.2, 3.20), 34); s.camk(2.2, (.3, -7.2, 4.0), (.30, 1.0, 3.28), 34); creep(s)
def h2(s):      # she smiles
    f, c = two(s)
    for i in range(10): t = i * .2; b = (-1) ** i; A.zero(c); c.torso.rotation_euler = RD(3, 0, 4); c.head.rotation_euler = RD(-3, 6 + 2 * b, 8); A.upd(); hand(c, "L", loc(c, -.55, -1.0, 2.75 + .04 * b), (-.5, -.7, .5), (0, 0, 1), "slab"); hand(c, "R", loc(c, .70, -.75, 2.2), (-.5, -.6, .2)); s.pose(c, t)
    A.zero(f); f.head.rotation_euler = RD(2, 0, 34); A.upd(); [hand(f, q, loc(f, x, -.5, 1.95), (0, -.7, -.2)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, 0)
    talk(s, c, "smile", "08"); s.face(f, -9, "huge_grin"); eye = (-.4, -6, 4.1); s.light(eye, (1.0, 1, 3.6)); s.camk(0, (.5, -5.2, 4.0), (1.32, 1, 3.45), 41); s.camk(1.7, (.8, -4.6, 4.0), (1.36, 1, 3.50), 41); creep(s)


# ---------------------------------------------------------------- 9 forty kids
def chop(name, k=1.):
    g = SK.empty(name, (0, 0, 0)); m = FS.pmat("vn_chop", "#E3B066", .5, .15); [setattr(E.cyl(name + "_s", .035, 1.35, (x, 0, .30), m, g, seg=10, bevel=.008), "rotation_euler", RD(0, x * 40, 0)) for x in (-.07, .07)]; g.scale = (k,) * 3; return g
def forty(s, front=True, leo=None, column=False):
    """Booth Four full of kids: on the bench, on both sides, behind it and in the aisle. Every second one bangs chopsticks, the others hold up a phone with the pinned voice note. column = the wooden column with the pennant is in the picture (x -1.1 to 3.1, y 3.4 to 4.9): nobody stands inside it"""
    P_ = [(-1.55, .75, 40), (1.9, .75, -40), (-1.35, 2.25, 14), (1.65, 2.25, -14), (-2.75, 1.7, 34), (3.05, 1.7, -34), (-2.5, 3.6, 16), (-.95, 3.9, 6), (.55, 4.1, 0), (2.0, 3.8, -10), (3.4, 3.5, -20), (-3.9, 2.9, 30), (-3.6, 5.2, 14), (-2.0, 5.6, 8), (-.4, 5.8, 0), (1.2, 5.7, -4), (2.8, 5.5, -12), (4.4, 4.9, -22)]; H_ = [0, 0, .25, .25, 0, 0, .9, 1.05, 1.15, 1.0, .9, .3, 1.7, 1.8, 1.9, 1.8, 1.7, 1.3]; G = []
    if leo is not None: P_, H_ = P_[5:], H_[5:]
    for i, (xyr, z) in enumerate(zip(P_, H_)):
        x, y, r_ = xyr
        if column and 3.4 < y < 4.9 and -2 < x < 4: continue
        f = kid(i, (x, y, z), r_, ("huge_grin", "grin", "huge_grin", "smile")[i % 4]); f.root.location.z = z; A.upd(); q, o = ("R", "L") if i % 2 else ("L", "R"); a = 1 if q == "R" else -1; hand(f, q, loc(f, a * .85, -.85, 3.55 if i % 3 else 3.1), (0, -.3, 1), (0, -1, 0)); hand(f, o, loc(f, -a * .8, -.9, 2.5), (0, -.6, .6), (0, -1, 0)); A.upd(); G.append(f)
        if i % 3 == 1: p = Phone(("pinned",), (0, 0, 0), .95, id=f"kp{i}"); s.hooks.append(lambda t, p=p, f=f, q=q, r_=r_: (setattr(p.g, "location", f.props["hand" + q].matrix_world.translation + V(0, -.20, .05)), setattr(p.g, "rotation_euler", RD(-4, 0, r_ * .4))))
        else: c = chop(f"ch{i}"); s.hooks.append(lambda t, c=c, f=f, q=q, i=i: (setattr(c, "location", f.props["hand" + q].matrix_world.translation + V(0, -.12, .05)), setattr(c, "rotation_euler", RD(0, 18 * math.sin(t * 15 + i), 0))))
    Z = [f.root.location.copy() for f in G]; s.hooks.insert(0, lambda t: ([setattr(f.root, "location", z + V(0, 0, .13 * abs(math.sin(t * 7.5 + i * .5)))) for i, (f, z) in enumerate(zip(G, Z))], A.upd())); swayers(s, G, .8, 7.5); return G
def momcook(s, pos, rot, k=1.):
    m = CK.make("mom"); A.place(m, dict(pos=pos, rot=rot, seated=False)); L_ = ladle()
    for i in range(16): t = i * .14; b = (-1) ** i; A.zero(m); m.torso.rotation_euler = RD(7, 0, 4 * b); m.head.rotation_euler = RD(-4 + 3 * b, 0, 0); A.upd(); hand(m, "R", loc(m, 1.12, -.85, 2.75 + .14 * b * k), (0, -.4, .9), (0, -1, 0)); hand(m, "L", loc(m, -1.05, -.75, 2.75 - .12 * b), (-.4, -.6, .5), (0, 0, 1), "flat"); s.pose(m, t)
    s.hooks.append(lambda t: (A.upd(), setattr(L_, "location", m.props["handR"].matrix_world.translation + V(-.02, -.10, .02)), setattr(L_, "rotation_euler", RD(10, 10 + 6 * math.sin(t * 20), 0)))); talk(s, m, "shouting", "09"); return m
def i1(s):      # wall to wall
    G = forty(s); m = momcook(s, (.15, -2.6, 0), 0); eye = (.3, -10, 4.6); s.light(eye, (.15, .5, 3.6), [(.15, -2.6, 3.8)] + [tuple(f.head.matrix_world.translation) for f in G]); s.camk(0, (.4, -10.4, 5.4), (.15, 1, 3.45), 37); s.camk(1.4, (.25, -9.4, 5.2), (.15, 1, 3.45), 37); kick(s, sn(0))
def i2(s):      # Mom
    G = forty(s); m = momcook(s, (.15, -2.6, 0), 0, 1.3); eye = (.3, -9, 4.4); s.light(eye, (.15, -2.4, 3.6), [(.15, -2.6, 3.8)] + [tuple(f.head.matrix_world.translation) for f in G]); s.camk(0, (.4, -9.2, 4.2), (.32, -2.4, 3.50), 36); s.camk(2.2, (.32, -8.2, 4.15), (.36, -2.4, 3.58), 36); snap(s, .05, .12)
def i4(s):      # chopsticks on the table, all together
    G = forty(s, leo=1, column=True); T_ = [(-.62, 1.72, 1.3, 8, True), (.98, 1.72, 1.3, -8, True), (-2.15, .95, 0, 40, False), (2.45, .95, 0, -40, False)]; D = [(-.45, .35), (.80, .35), (-.80, -.25), (1.15, -.25)]
    for i, ((x, y, z, r_, sit), (tx, ty)) in enumerate(zip(T_, D)):
        f = kid((0, 1, 6, 3)[i] + 20, (x, y, z), r_, "huge_grin", sit); q, o = ("R", "L") if x < 0 else ("L", "R"); a = 1 if q == "R" else -1; c = chop(f"tc{i}", .8)
        for n in range(int(s.len / .1) + 3): t = n * .1; u = n % 2; A.zero(f); f.torso.rotation_euler.x = rad(6 + 5 * u); f.head.rotation_euler = RD(-5 + 6 * u, (-1) ** (n // 4) * 4, 0); A.upd(); hand(f, q, V(tx, ty, TZ + (.72 if u else 1.15)), (0, -.3, 1), (0, -1, 0)); hand(f, o, loc(f, -a * .95, -.75, (2.5 if u else 2.9) - z * .5), (0, -.5, .8), (0, -1, 0)); s.pose(f, t)
        s.hooks.append(lambda t, c=c, f=f, q=q, a=a: (A.upd(), setattr(c, "location", f.props["hand" + q].matrix_world.translation + V(0, -.10, -.02)), setattr(c, "rotation_euler", RD(168, 10 * a, 0)))); [s.face(f, n * .16, "huge_grin", VS[(n + i) % 6] if n % 3 != 2 else None) for n in range(int(s.len / .16) + 1)]
    eye = (.2, -6, 4.4); s.light(eye, (.15, 1.2, 3.4), [(x, y, 3.8) for x, y, *_ in T_]); s.camk(0, (.35, -7.0, 4.9), (.15, .9, 2.88), 30); s.camk(1.5, (.2, -6.2, 4.7), (.15, .9, 2.90), 30)
def i3(s):      # Leo squashed, the pinned note comes back, Grandpa sips
    f = seat(s); G = forty(s, leo=1); g = CK.make("grandpa"); A.place(g, dict(pos=(-2.0, 1.55, 1.3), rot=10, seated=True, seat=1.3)); cp = P7.tea_cup("cup"); P = Phone(("pinned",), (0, 0, 0), 1.9, id="big"); n, wv = vnote("vn", .50); tk = tack("tack", .70); T = s.b.get("sip", .5); k = kid(21, (1.65, 1.35, 0), -16, "huge_grin")
    A.zero(f); f.torso.rotation_euler.x = rad(6); f.head.rotation_euler = RD(2, 0, 0); A.upd(); [hand(f, q, V(.15 + x * .52, .95, TZ - .45), (0, -.8, -.2)) for q, x in (("R", 1), ("L", -1))]; s.pose(f, 0); f.head.rotation_euler = RD(6, 5, 0); s.pose(f, 1.4)
    for t, u in ((0, 0), (T - .25, 0), (T, 1), (T + .8, 1), (3, 1)): A.zero(g); g.torso.rotation_euler.x = rad(6); g.head.rotation_euler = RD(-4 * u, 0, 0); A.upd(); hand(g, "L", loc(g, -.55, -1.05, 1.55).lerp(g.head.matrix_world @ V(-.62, -.78, -.02), u), (1, -.1, .2), (0, -.3, 1)); hand(g, "R", loc(g, .52, -.62, .62), (0, -.8, -.3)); s.pose(g, t)
    def go(t): A.upd(); cp.location = g.props["handL"].matrix_world.translation + V(.54, -.06, -.06); cp.rotation_euler = RD(-26 * sm((t - T + .2) / .2), 0, 0); P.g.location = V(.84, -.75, 1.55 + .05 * abs(math.sin(t * 8))); P.g.rotation_euler = RD(-6, 4, -8); n.location = P.p(.5, .305, .03); n.rotation_euler = RD(-6, 4, -8); wv(t); tk.location = P.p(.80, .28, .05); tk.rotation_euler = RD(62, 0, 24)
    s.hooks.append(go); s.face(f, -9, "terrified"); s.face(f, .45, "dead"); s.face(g, -9, "smile"); s.face(g, T, "satisfied"); eye = (.2, -7, 4.4); s.light(eye, (.0, 1.4, 3.6), [(.15, 1.7, 3.9), (-1.3, 1.3, 3.8)] + [tuple(q.head.matrix_world.translation) for q in G]); s.camk(0, (.3, -6.6, 4.5), (-.28, 1, 2.98), 32); s.camk(1.8, (.05, -5.9, 4.4), (-.30, 1, 2.96), 32); snap(s, T + .12)

ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "room" for k in ALL}; KIND.update({k: "hall" for k in ("b2", "f1", "f2", "f3", "g1", "g2", "g3", "h1", "h2")}, e1="kitchen")
SHOW = {"i3": ["cup"]}; FINE = {"h2": ["Leo cropped", "Leo out"], "i3": ["kp partly", "Grandpa blocked"], "i4": ["kp partly"], "i2": ["kp partly"]}      # single close-ups of one of the two; the crowd's phones are only background
if os.path.exists(HERE + "/words_vn.json"): W.update(json.load(open(HERE + "/words_vn.json", encoding="utf-8")))
