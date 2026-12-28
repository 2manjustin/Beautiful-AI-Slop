"""stage.py: short hands for building shots quickly, made for Episodes 21 to 27. `from stage import *` also gives everything of moves.py.
stand / sit put a person somewhere, act() poses them from a short list, cam() sets light and camera, hold() lets a prop follow a hand. Then the props these episodes share: TV, controller, big frame, pointer, food, foam."""
from moves import *
import base, cast_new, moves, places_school as PS
X = .15      # middle of Booth Four
ROOM_NO = ["ROOM 104"]      # sign on the classroom door; an episode may write another one
_place = base.place
def _rooms(kind):
    if kind == "hall": return PS.hallway(ROOM_NO[0], cool=True)
    if kind in ("class", "front"): return PS.classroom(kind == "front", room=ROOM_NO[0])
    return _place(kind)
base.place = _rooms
class Shot(base.Shot):
    def light(s, eye, at, faces=(), keep=()):
        if s.kind in ("hall", "class", "front"): s.wake(); SK.light(s.S, eye, at)
        elif s.kind == "kitchen": q = list(s.env); s.wake(); gone("p5_s"); [setattr(o, "visible_shadow", False) for o in q]; SK.light(dict(mood="day"), eye, at)      # the front wall goes, the room throws no shadow on people
        else: super().light(eye, at, faces, keep)


# ---------------------------------------------------------------- people
def sit(s, who="leo", mark="booth4_leo", name=None, dx=0, dy=0):
    f = CK.make(who, name=name) if isinstance(who, str) else who; m = dict(s.S["marks"][mark]); p = m["pos"]; m["pos"] = (p[0] + dx, p[1] + dy, p[2]); A.place(f, m); return f
def stand(who, x, y, rot=0, name=None, z=0): f = CK.make(who, name=name) if isinstance(who, str) else who; A.place(f, dict(pos=(x, y, z), rot=rot, seated=False)); return f
def room_for(*who): gone("table_table4", "laid_table4", "chair_4")      # free floor at the open side of Booth Four
def mir(h):
    """the same hand on the other side"""
    k, x, y, z, *r = h; r = list(r) + [None] * (3 - len(r)); f, u = r[0], r[1]; return (k, (2 * X - x) if k == "w" else -x, y, z, f and (-f[0], *f[1:]), u and (-u[0], *u[1:]), r[2])
DOWN = ("l", 1.0, -.32, 1.78, (0, -.4, -.8))                                       # hangs beside the body
TABLE_ = ("w", X + 1.0, .85, TZ + .24, (-.35, -.9, 0))                              # lies on the table of the booth
FIST = ("l", 1.12, -.72, 2.85, (0, -.4, .9), (0, -1, 0))                            # fist in the air beside the face
OPEN = ("l", 1.15, -.70, 2.45, (.3, -.7, .4), (0, 0, 1), "flat")                    # open hand, "what is this"
PAD = ("t", .40, -.98, .62, (-.55, -.75, .1))                                       # half of a game controller
CHEEK = ("h", .86, -.14, .20, (-.1, -.1, 1), (1, 0, 0), "flat")                     # flat on the cheek
CHEST = ("t", .34, -.92, .72, (-.8, -.35, .3))
def put(f, q, h):
    k, x, y, z, *r = h; r = list(r) + [None] * (3 - len(r)); p = V(x, y, z) if k == "w" else loc(f, x, y, z) if k == "l" else (f.head if k == "h" else f.torso).matrix_world @ V(x, y, z)
    if r[2] == "point" and not f.root.get("pt" + q): A.point_hand(f, q); f.root["pt" + q] = 1
    if k == "h": ear(f, q, p, r[0] or (0, -.3, 1), r[1] or (0, -1, 0), r[2] or "mitt")
    else: hand(f, q, p, r[0], r[1] or (0, 0, 1), r[2] or "mitt")
def act(s, f, K, **base_):
    """K = [(second, dict)], every entry keeps what the one before said. lean/tilt/turn = body forwards, sideways, around; nod/roll/yaw = head; dx dy dz rot = the whole person; R, L = hands (see DOWN, PAD ..), H = both hands, mirrored; step = legs apart in degrees"""
    A.upd(); P0, R0 = f.root.location.copy(), f.root.rotation_euler.z; o = dict(lean=0, tilt=0, turn=0, nod=0, roll=0, yaw=0, dx=0, dy=0, dz=0, rot=0, step=0, H=DOWN); o.update(base_)
    for t, d in K:
        if "H" in d: o.pop("R", None); o.pop("L", None)
        o.update(d); A.zero(f); f.root.location = P0 + V(o["dx"], o["dy"], o["dz"]); f.root.rotation_euler.z = R0 + rad(o["rot"]); f.torso.rotation_euler = RD(o["lean"], o["tilt"], o["turn"]); f.head.rotation_euler = RD(o["nod"], o["roll"], o["yaw"])
        if o["step"]: f.legs["L"].rotation_euler.x = rad(o["step"]); f.legs["R"].rotation_euler.x = rad(-o["step"])
        A.upd(); put(f, "R", o.get("R") or o["H"]); put(f, "L", o.get("L") or mir(o["H"])); s.pose(f, t)
def beat(n, dt, fn, t0=0.): return [(t0 + i * dt, fn(i, (-1) ** i)) for i in range(n)]
def feel(s, f, *K, line=None, chat=None, every=.13):
    """faces: (second, mood[, mouth[, gaze]]). line = the mouth follows the measured words; chat = (from, to) flaps in drafts without words"""
    for k in K: s.face(f, k[0], k[1], k[2] if len(k) > 2 else None, k[3] if len(k) > 3 else (0, 0))
    M_ = sorted((k[0], k[1]) for k in K); mood = lambda t: [m for q, m in M_ if q <= t + 1e-6][-1] if M_ and M_[0][0] <= t + 1e-6 else M_[0][1]
    if not line and chat and W.get(getattr(s, "line", None)):      # the real words of this line that fall inside the draft flapping
        lo, hi = chat[0] - .3, chat[1] + .02
        for i, (w, a, b) in enumerate(W[s.line]["words"]):
            a, b = a + s.off, min(b + s.off, hi)
            if b - a < .03 or b <= max(lo, 0): continue
            a = max(a, 0); n = max(1, round((b - a) / every)); [s.face(f, a + (b - a) * j / n, mood(a + (b - a) * j / n), VS[(i * 2 + j) % 6]) for j in range(n)]
            nx = W[s.line]["words"][i + 1][1] + s.off if i + 1 < len(W[s.line]["words"]) else 99
            if nx - b > .05: s.face(f, b, mood(b))
    elif line and W.get(line):
        for i, (w, a, b) in enumerate(W[line]["words"]):
            n = max(1, round((b - a) / every)); [s.face(f, s.off + a + (b - a) * j / n, mood(s.off + a), VS[(i * 2 + j) % 6]) for j in range(n)]; nx = W[line]["words"][i + 1][1] if i + 1 < len(W[line]["words"]) else 99
            if nx - b > .05: s.face(f, s.off + b, mood(s.off + b))
    elif chat: [s.face(f, chat[0] + i * every, mood(chat[0] + i * every), VS[i % 6]) for i in range(int((chat[1] - chat[0]) / every))]; s.face(f, chat[1], mood(chat[1]))
def voiced(shots, ep):
    """after the voices are recorded: shots a1.. speak line epNN01, b1.. line epNN02 and so on; feel(chat=..) then uses the measured words"""
    def one(k, fn):
        def go(s): s.line = f"{ep}{ord(k[0]) - 96:02d}"; return fn(s)
        go.__module__ = fn.__module__; return go
    return {k: one(k, fn) for k, fn in shots.items()}
def cam(s, K, faces=(), eye=None):
    """K = [(second, eye, at, lens)]; light from `eye` (default: the last camera, further away) on `at`; faces = points that nothing may cover"""
    e, a = eye or K[-1][1], K[-1][2]; s.light(e, a, faces); [s.camk(*k) for k in K]
def hold(s, f, o, q="R", off=(0, -.10, .02), rot=(0, 0, 0)):
    """o follows a hand ("R", "L") or stays between both ("B"); rot = angles or a function of time"""
    def go(t):
        A.upd(); h = [f.props["hand" + k].matrix_world.translation for k in ("RL" if q == "B" else q)]; o.location = sum(h, V(0, 0, 0)) / len(h) + V(*off); o.rotation_euler = RD(*(rot(t) if callable(rot) else rot))
    s.hooks.append(go)
def fly(s, o, K):
    """o moves through K = [(second, (x, y, z), (rx, ry, rz)[, size])], eased"""
    def go(t):
        a = [k for k in K if k[0] <= t] or K[:1]; b = [k for k in K if k[0] > t]; a = a[-1]; b = b[0] if b else a; u = sm((t - a[0]) / (b[0] - a[0])) if b is not a else 0; o.location = V(*a[1]).lerp(V(*b[1]), u); o.rotation_euler = RD(*[mix(p, q, u) for p, q in zip(a[2], b[2])]); z = mix(a[3] if len(a) > 3 else 1, b[3] if len(b) > 3 else 1, u); o.scale = (z,) * 3
    s.hooks.append(go)
def pop(s, o, T, k=1.):
    """o jumps up to size k at second T"""
    s.hooks.append(lambda t: setattr(o, "scale", (max(.001, k * sm((t - T + .06) / .12) * (1 + .18 * math.exp(-max(0, t - T) * 9) * math.sin(max(0, t - T) * 28))),) * 3))
def sweat(s, f, n=4): s.hooks.append(drops_(f, n))
def jolt(s, f, T, a=.10): s.hooks.append(lambda t: setattr(f.root.location, "z", f.root.location.z + a * math.exp(-max(0, t - T) * 9) * abs(math.sin(max(0, t - T) * 22)) * (t > T)))


# ---------------------------------------------------------------- props
def glasses(f, col="#2A2526"):
    """square reading glasses, low on the nose"""
    g = SK.empty("rg", (0, -f.hd / 2 - .07, f.CH + f.hh * .47), f.head); m = FS.pmat("st_rg" + col, col, .3, .4)
    for x in (-1, 1): [SK.block("rg_b", (w, .05, h), (x * .27 + a, 0, b), m, g, .015) for w, h, a, b in ((.40, .035, 0, .13), (.40, .035, 0, -.13), (.035, .28, .19, 0), (.035, .28, -.19, 0))]; SK.block("rg_t", (.045, .62, .045), (x * (f.hw / 2 + .02), .30, .08), m, g, .01); SK.block("rg_h", (abs(f.hw / 2 - .44), .045, .045), (x * (.44 + f.hw / 2) / 2, 0, .08), m, g, .01)
    SK.block("rg_m", (.16, .05, .045), (0, 0, .04), m, g, .015); return g
def tv(pics, at=(X, .55, TZ), k=1., rot=0, id="tv", stand=True):
    """flat TV 3.2 x 1.8 on a foot, screen to -y. returns (group, set(name))"""
    g = SK.empty(id, at); dk = FS.pmat("st_tv", "#17181D", .32, .4); SK.block(id + "_b", (3.44, .16, 2.04), (0, .09, 1.24), dk, g, .06)
    if stand: SK.block(id + "_n", (.42, .16, .36), (0, .12, .16), dk, g, .03); SK.block(id + "_f", (1.5, .62, .08), (0, .08, .04), dk, g, .03)
    SK.block(id + "_l", (.10, .02, .04), (1.5, -.0, .27), own("st_led", "#FF3B30", 1.4, "#FF3B30"), g, .008); O = {}
    for n in pics: c = card(id + n, 3.2, 1.8, n, g, 1.0, -.004); c.location.z = .34; O[n] = c
    st = lambda n: [setattr(o, "hide_render", q != n) for q, o in O.items()]; st(pics[0]); g.scale = (k,) * 3; g.rotation_euler.z = rad(rot); g["prop"] = "tv"; return g, st
def controller(k=1., id="pad", col="#EDEEF2"):
    """wireless game controller, buttons to +z, front edge to -y"""
    g = SK.empty(id, (0, 0, 0)); w, d = FS.pmat("st_pad" + col, col, .35, .3), FS.pmat("st_padd", "#23262D", .5, .2); SK.block(id + "_b", (.86, .46, .20), (0, 0, 0), w, g, .09, 5)
    for x in (-1, 1): o = SK.block(id + "_g", (.26, .52, .20), (x * .40, .16, -.05), w, g, .09, 5); o.rotation_euler = RD(-14, 0, x * 16); E.cyl(id + "_s", .085, .10, (x * .15, .08, .13), d, g, seg=24, bevel=.02)
    [E.cyl(id + "_k", .042, .05, (.30 + a, -.06 + b, .115), own("st_k" + c, c, .7, c), g, seg=18, bevel=.01) for a, b, c in ((.075, 0, "#FF3B30"), (-.075, 0, "#2F7BFF"), (0, .075, "#FFD23C"), (0, -.075, "#35D07A"))]; SK.block(id + "_x", (.18, .06, .05), (-.30, -.06, .11), d, g, .01); SK.block(id + "_y", (.06, .18, .05), (-.30, -.06, .11), d, g, .01); SK.block(id + "_l", (.16, .02, .03), (0, -.235, .03), own("st_padl", "#35B6FF", 1.6, "#35B6FF"), g, .005); g.scale = (k,) * 3; g["prop"] = "controller"; return g
def frame(pics, w=1.0, h=1.3, col="#D9A53A", id="fr", back=None, glow=.62):
    """picture in a thick frame, middle at the zero point, front to -y. back = picture on the other side. returns (group, set(name))"""
    g = SK.empty(id, (0, 0, 0)); m = FS.pmat("st_fr" + col, col, .32, .35, metallic=.35 if col == "#D9A53A" else 0); b = .09 * max(1, w); SK.block(id + "_p", (w, .06, h), (0, .03, 0), WHITE(), g, .01); O = {}
    for a, c in ((w + 2 * b, b), (b, h)): [SK.block(id + "_e", (a, .15, c), ((0, 0, q * (h + b) / 2) if a > b else (q * (w + b) / 2, 0, 0)), m, g, .03) for q in (-1, 1)]
    for n in pics: c = card(id + n, w, h, n, g, glow, -.012); c.location.z = -h / 2; O[n] = c
    if back: c = card(id + "bk", w, h, back, g, glow, 0); c.rotation_euler.z = rad(180); c.location = (0, .072, -h / 2)
    st = lambda n: [setattr(o, "hide_render", q != n) for q, o in O.items()]; st(pics[0]); return g, st
def leaf(pics, w=1.0, h=1.3, id="leaf", glow=.62):
    """a stiff sheet of paper, middle at the zero point, front to -y. returns (group, set(name))"""
    g = SK.empty(id, (0, 0, 0)); SK.block(id + "_b", (w, .03, h), (0, .017, 0), FS.pmat("st_paper", "#FBFAF5", .8, 0), g, .006); O = {}
    for n in pics: c = card(id + n, w, h, n, g, glow, -.003); c.location.z = -h / 2; O[n] = c
    st = lambda n: [setattr(o, "hide_render", q != n) for q, o in O.items()]; st(pics[0]); return g, st
def stick(k=1.):
    """wooden pointer with a red tip: held at the zero point, tip up (+z)"""
    g = SK.empty("stick", (0, 0, 0)); E.cyl("stk_s", .045, 2.3, (0, 0, .95), FS.pmat("st_stick", "#C98F4E", .5, .15), g, seg=14, bevel=.01); E.sphere("stk_t", .085, (0, 0, 2.12), own("st_tip", "#E3121C", .5, "#E3121C"), g, seg=18); g.scale = (k,) * 3; return g
def foam(name="foam", n=26, w=2.2, d=1.0, h=.9, seed=2, r=(.16, .34)):
    """a heap of soap foam with bubbles, grows with scale. zero = middle of its foot"""
    g = SK.empty(name, (0, 0, 0)); R_ = random.Random(seed); m = own("st_foam", "#FFFFFF", .22, "#F4FAFF"); b = own("st_bub", "#BFE6FF", .35, "#CFEDFF")
    for i in range(n): x = R_.uniform(-1, 1); y = R_.uniform(-1, 1); z = R_.random() ** 1.3 * (1 - .75 * x * x); E.sphere(name + "_s", R_.uniform(*r) * (1 - .3 * z), (x * w / 2, y * d / 2, z * h), b if i % 6 == 5 else m, g, seg=18)
    return g
def bubbles(s, src, n=16, seed=5, rise=2.4, spread=.9, r=.09):
    """soap bubbles float up"""
    m = own("st_bub", "#BFE6FF", .35, "#CFEDFF"); R_ = random.Random(seed); O = [(E.sphere("bub", r * R_.uniform(.6, 1.5), (0, 0, -60), m, None, seg=14), R_.random(), R_.uniform(-1, 1), R_.uniform(-.4, .4)) for _ in range(n)]
    s.hooks.append(lambda t: [setattr(o, "location", V(*src) + V(x * spread + .10 * math.sin(t * 5 + p * 9), y, rise * ((t * .55 + p) % 1))) for o, p, x, y in O])
def dishes(name, at, n, seed=1, k=1.):
    """a crooked tower of dirty plates and steel trays"""
    r = random.Random(seed); g = SK.empty(name, at); w, st, gr = FS.pmat("ut_plate", "#F4EFE3", .25, .4), FS.pmat("sink_steel", "#A3A5A6", .30, .1, metallic=.75), FS.pmat("st_grease", "#8A4A1C", .3, .5)
    for i in range(n):
        q = SK.empty(name + "_p", (r.uniform(-.06, .06), r.uniform(-.05, .05), i * .15), g); q.rotation_euler = RD(r.uniform(-2, 2), r.uniform(-2, 2), r.uniform(0, 360))
        if i % 4 == 3: SK.block(name + "_t", (1.15, .82, .06), (0, 0, .05), st, q, .03)
        else: K.lathe(name + "_l", [(0, .02), (.30, .02), (.48, .12), (.52, .12), (.34, 0), (0, 0)], w, q); setattr(E.sphere(name + "_g", 1, (.38, 0, .11), gr, q, seg=10), "scale", (.10, .14, .03))
    g.scale = (k,) * 3; return g
def traytower(n=15, id="tower"):
    """Mom's tower of greasy wok trays, carried from below: zero = middle of its underside"""
    g = SK.empty(id, (0, 0, 0)); st, gr = FS.pmat("sink_steel", "#A3A5A6", .30, .1, metallic=.75), FS.pmat("st_grease", "#8A4A1C", .3, .5); r = random.Random(7); O = []
    for i in range(n):
        q = SK.empty(id + f"_{i}", (r.uniform(-.06, .06), r.uniform(-.03, .03), i * .20), g); q.rotation_euler = RD(0, r.uniform(-2.5, 2.5), r.uniform(-7, 7)); SK.block(id + "_a", (1.50, .92, .05), (0, 0, .03), st, q, .02); [SK.block(id + "_e", a, b, st, q, .02) for a, b in (((1.56, .06, .15), (0, -.46, .09)), ((1.56, .06, .15), (0, .46, .09)), ((.06, .92, .15), (-.75, 0, .09)), ((.06, .92, .15), (.75, 0, .09)))]
        [setattr(SK.block(id + "_g", (r.uniform(.10, .26), .03, r.uniform(.06, .13)), (r.uniform(-.6, .6), -.49, .08), gr, q, .012), "rotation_euler", RD(0, r.uniform(-9, 9), 0)) for _ in range(2)]; O.append(q)
    g["prop"] = "tower"; return g, O
def sink(at=(0, -.2, 0), w=3.4):
    """steel sink with a tap; the basin stands on the floor, its rim at z 2.16, front to -y"""
    g = SK.empty("sink", at); st, dk = FS.pmat("sink_steel", "#A3A5A6", .30, .1, metallic=.75), FS.pmat("st_sinkd", "#5C6066", .4, .2); SK.block("sk_f", (w, .10, 1.05), (0, -.62, 1.62), st, g, .04); [SK.block("sk_s", (.10, 1.3, 1.05), (x * (w / 2 - .05), 0, 1.62), st, g, .04) for x in (-1, 1)]; SK.block("sk_b", (w, .10, 1.05), (0, .62, 1.62), st, g, .04); SK.block("sk_i", (w - .1, 1.2, .06), (0, 0, 1.2), dk, g, 0); SK.block("sk_u", (w - .3, 1.0, 1.1), (0, .05, .56), dk, g, .04)
    PA.tube("sk_tap", [(.95, .60, 2.1), (.95, .60, 3.05), (.95, .45, 3.28), (.95, .10, 3.28), (.95, .0, 3.02)], [.075] * 5, st, g, 50, 14); w_ = own("st_water", "#BFE9FF", .4, "#D6F1FF"); j = E.cyl("sk_w", .06, 1.0, (.95, 0, 2.52), w_, g, seg=16); [E.cyl("sk_k", .12, .10, (.95 + x, .60, 2.24), own("st_k" + c, c, .4, c), g, seg=20, bevel=.02) for x, c in ((-.32, "#FF3B30"), (.32, "#2F7BFF"))]; g["prop"] = "sink"; return g
def water(s, at, w=3.4, T=0., n=9):
    """water runs over the front of the sink in sheets"""
    m = own("st_water", "#BFE9FF", .4, "#D6F1FF"); r = random.Random(3); O = [(SK.block("wt", (w / n * r.uniform(.45, .85), .10, 1), (0, 0, 0), m, None, .04, 4), at[0] + (i - (n - 1) / 2) * w / n, r.random()) for i in range(n)]
    def go(t):
        for o, x, p in O: h = max(.02, (t - T - p * .35) * 2.2); h = min(.75 + 1.25 * ((p * 7.3) % 1), h) - .10 * abs(math.sin(t * 6 + p * 9)); o.location = V(x, at[1] - .70, 2.20 - h / 2); o.scale = (1, 1, max(.02, h))
    s.hooks.append(go)
def slips(s, src, n=16, T=0., spread=1.2, seed=3, order="ORDER", up=2.6, k=.8, to=None):
    """order slips shoot out of a printer in arcs"""
    r = random.Random(seed); O = []
    for i in range(n): g, _ = leaf(("slip%d" % (i % 3),), .52, .80, f"slip{i}"); g.scale = (k,) * 3; O.append((g, T + i * .075, r.uniform(-1, 1), r.uniform(.7, 1.2), r.uniform(-240, 240)))
    def go(t):
        for g, t0, x, v, a in O:
            u = t - t0
            if u <= 0: g.location = V(0, 0, -60); continue
            e = min(u, .9); g.location = V(*src) + V(x * spread * e, (to or -1.4) * e, up * v * e - 2.6 * e * e); g.rotation_euler = RD(30 * math.sin(u * 6 + x), a * e * .4, 25 * x)
    s.hooks.append(go)
def kitchen_free(s, back=True):
    """the kitchen without the long prep table"""
    for k in ("desk", "dress8"):
        g = s.S.get(k)
        if g is not None: [setattr(o, "hide_render", True) or setattr(o, "hide_viewport", True) for o in g.children_recursive]; g.location.y += 300
def printer(at, k=1., rot=0):
    """order printer, slot on top"""
    g = SK.empty("prn", at); dk, gy = FS.pmat("st_prn", "#2B2E36", .45, .2), FS.pmat("st_prn2", "#D8DADF", .4, .2); SK.block("prn_b", (.86, .80, .62), (0, 0, .31), gy, g, .08); SK.block("prn_t", (.90, .84, .18), (0, 0, .62), dk, g, .06); SK.block("prn_s", (.60, .10, .04), (0, -.10, .72), FS.pmat("st_blk", "#08090B", .8, 0), g, 0); E.sphere("prn_l", .05, (.28, -.42, .60), own("st_led", "#FF3B30", 1.4, "#FF3B30"), g, seg=12); g.scale = (k,) * 3; g.rotation_euler.z = rad(rot); g["prop"] = "printer"; return g
def mash(s, f, k=1., id="pad", dt=.1, n=None, amp=.05, **o):
    """somebody hammers a controller; o goes to act()"""
    c = controller(k, id); act(s, f, beat(n or int(s.len / dt) + 3, dt, lambda i, q: dict(roll=1.2 * q, R=(*PAD[:3], PAD[3] + amp * q, *PAD[4:]), L=mir((*PAD[:3], PAD[3] - amp * q, *PAD[4:])))), **o); hold(s, f, c, "B", (0, -.20, .10), (38, 0, 0)); return c
def sipper(s, pos, rot, T, q="L"):
    """Grandpa stands with his tea and sips from second T on"""
    g = stand("grandpa", *pos, rot); cp = P7.tea_cup("cup"); x = -1 if q == "L" else 1
    for t, u in ((0, 0), (max(.02, T - .2), .1), (T + .08, 1), (T + 1, 1)): A.zero(g); g.torso.rotation_euler.x = rad(3); g.head.rotation_euler = RD(-3 * u, 0, 0); A.upd(); hand(g, q, loc(g, x * .72, -1.05, 2.45).lerp(g.head.matrix_world @ V(x * .62, -.78, -.02), u), (-x, -.1, .2), (0, -.3, 1)); hand(g, "R" if q == "L" else "L", loc(g, -x * 1.0, -.35, 1.75), (0, -.5, -.7)); s.pose(g, t)
    s.hooks.append(lambda t: (A.upd(), setattr(cp, "location", g.props["hand" + q].matrix_world.translation + V(-x * .54, -.06, -.06)))); s.face(g, -9, "smile"); s.face(g, T, "satisfied"); return g
def flip(s, setp, names, dt=.2): s.hooks.append(lambda t: setp(names[int(t / dt + 1e-6) % len(names)]))
def aunties(P, mood="huge_grin"):
    """the six aunties of the family chat: P = [(x, y, rotation)]"""
    C = (("#7A2E7E", "#2C2024", "curly", "round"), ("#C2406B", "#4A2E20", "bun", "square"), ("#2F7A74", "#A9AFB5", "curly", None), ("#D08A2B", "#26292E", "bob", "round"), ("#3E5F96", "#6E3D24", "curly", "sun"), ("#A3202C", "#A9AFB5", "bun", "round")); G = []
    for i, (x, y, r) in enumerate(P):
        c, h, k, g = C[i % 6]; f = CK.custom(dict(CK.PRESETS["auntie"], color=c, hair_color=h, hair=k, glasses=g, height=(.97, .92, .95, .99, .93, .96)[i % 6]), f"AUNT{i}", True); A.place(f, dict(pos=(x, y, 0), rot=r, seated=False)); f.show(mood); G.append(f)
    return G
def snap_phone(s, f, i, T=(), pic="cam", q="R"):
    """she photographs: phone up, a flash at every second of T"""
    p = K.get("phone", picture=SCR % pic, id=f"ap{i}"); hold(s, f, p, q, (0, -.10, .12), (0, 0, math.degrees(f.root.rotation_euler.z) + 180)); m = own("st_flash", "#FFFFFF", 6., "#FFFFFF"); b = E.sphere(f"fl{i}", .22, (0, 0, -60), m, None, seg=16); b.visible_shadow = False
    def go(t): A.upd(); on = any(0 <= t - x < .10 for x in T); b.location = f.props["hand" + q].matrix_world.translation + f.root.matrix_world.to_3x3() @ V(0, -.30, .45) if on else V(0, 0, -60)
    s.hooks.append(go); return p
def claps(s, f, dt=.17, ph=0, **o):
    act(s, f, beat(int(s.len / dt) + 3, dt, lambda i, q: dict(nod=2 * q, dz=.03 * (q > 0), H=("t", .10 if (i + ph) % 2 else .48, -1.12, .86, (-.45, -.6, .65), (1, 0, 0), "flat"))), **o)
def write(s, f, q, path, T, D, pen_col="#E3121C", tip=(0, 0, 0)):
    """a hand with a pen follows path(u) (world points), from second T for D seconds"""
    p = SK.empty("wpen", (0, 0, 0)); m = FS.pmat("st_pen" + pen_col, pen_col, .35, .3); E.cyl("wp_b", .055, .95, (0, 0, .62), m, p, seg=16, bevel=.01); E.cyl("wp_t", .03, .16, (0, 0, .07), FS.pmat("st_nib", "#14161C", .5, .2), p, seg=12); p.rotation_euler = RD(34, 26, 0); s.hooks.append(lambda t: setattr(p, "location", path(min(1, max(0, (t - T) / D))))); return p


# ---------------------------------------------------------------- party, school radio and Big Game props (Episodes 21, 25 and the Big Game special)
def mic(k=1., live=True, id="mic"):
    """karaoke microphone, held at the zero point, head up (+z). returns (group, lamp): the red LIVE lamp sits on the front of the handle"""
    g = SK.empty(id, (0, 0, 0)); dk, st = FS.pmat("st_mich", "#5B6474", .35, .4), FS.pmat("st_micr", "#D8DCE2", .25, .4, metallic=.7); K.lathe(id + "_h", [(0, -.78), (.11, -.76), (.15, .34), (.15, .40), (0, .40)], dk, g); E.cyl(id + "_c", .19, .09, (0, 0, .44), st, g, seg=24, bevel=.02); E.sphere(id + "_b", .25, (0, 0, .66), own("st_micb", "#E3121C", .45, "#D3101A"), g, seg=24); E.cyl(id + "_n", .262, .05, (0, 0, .66), st, g, seg=24, bevel=.01)
    l = E.sphere(id + "_l", .085, (0, -.20, .44), own("st_livem", "#FF3A30", 4., "#FF2A20"), g, seg=16); l.hide_render = not live; g.scale = (k,) * 3; g["prop"] = "mic"; return g, l
def pulse(s, o, hz=2.2, lo=.75, hi=1.35): s.hooks.append(lambda t: setattr(o, "scale", (lo + (hi - lo) * (.5 + .5 * math.sin(t * hz * 6.283)),) * 3))
def loud(k=1., id="pa", col="#AEB4BC"):
    """square loudspeaker box, front to -y, zero = middle of its back. returns (group, cone)"""
    g = SK.empty(id, (0, 0, 0)); m, d, b = FS.pmat("st_pa" + col, col, .5, .2), FS.pmat("st_pad2", "#2A2D34", .7, .1), FS.pmat("st_pab", "#6E757F", .5, .2); SK.block(id + "_b", (1.9, .55, 1.9), (0, -.27, 0), m, g, .10); c = SK.empty(id + "_c", (0, -.56, 0), g)
    for r, z, q in ((.74, .02, d), (.60, .05, b), (.24, .09, d)): E.cyl(id + "_k", r, .06, (0, -z, 0), q, c, rot=(rad(90), 0, 0), seg=36, bevel=.02)
    [E.sphere(id + "_s", .06, (x * .80, -.56, z * .80), b, g, seg=12) for x in (-1, 1) for z in (-1, 1)]; E.sphere(id + "_l", .055, (.66, -.57, -.78), own("st_live", "#FF1A22", 1.6, "#F01018"), g, seg=12); g.scale = (k,) * 3; g["prop"] = "loudspeaker"; return g, c
def boom(s, g, c, at, T=0., amp=1., rot=(0, 0, 0)):
    """the loudspeaker rattles from second T on: cone and box shake"""
    s.hooks.append(lambda t: (setattr(g, "location", V(*at) + (V(.022 * math.sin(t * 71), 0, .022 * math.sin(t * 83)) * amp if t > T else V(0, 0, 0))), setattr(g, "rotation_euler", RD(rot[0], rot[1] + (1.3 * amp * math.sin(t * 64) if t > T else 0), rot[2])), setattr(c, "scale", (1, 1 + (1.1 * amp * abs(math.sin(t * 38)) if t > T else 0), 1))))
def waves(s, at, T=0., n=3, r=1.0, col="#FFD23C", every=.28):
    """sound rings run out of a loudspeaker towards -y"""
    m = own("st_wave" + col, col, 1.6, col); O = []
    for i in range(n): g = SK.empty("wv", (0, 0, 0)); PA.tube("wv_t", [(math.cos(a), 0, math.sin(a)) for a in np.linspace(0, 6.2832, 40)], [.028] * 40, m, g, 10, 64); O.append(g)
    def go(t):
        for i, g in enumerate(O): u = ((t - T) / (every * n) + i / n) % 1; g.location = V(*at) + V(0, -.25 - u * 1.3, 0) if t > T else V(0, 0, -60); g.scale = (r * (.55 + 1.15 * u),) * 3
    s.hooks.append(go)
def hat(f, i=0):
    """paper party cone"""
    c = ("#FF3B8D", "#35D07A", "#FFD23C", "#2F9BFF", "#B25CFF")[i % 5]; g = SK.empty("ph_h", (.10 * (-1) ** i, 0, f.CH + f.hh * 1.02), f.head); g.rotation_euler = RD(0, 9 * (-1) ** i, 0); K.lathe("ph_c", [(0, .95), (.05, .93), (.42, 0), (0, 0)], own("st_hat" + c, c, .25, c), g); E.sphere("ph_p", .12, (0, 0, .97), FS.pmat("st_pom", "#FFFFFF", .8, 0), g, seg=14); [SK.block("ph_d", (.09, .03, .09), (r * math.sin(a), -r * math.cos(a), z), FS.pmat("st_pom", "#FFFFFF", .8, 0), g, .02) for r, a, z in ((.33, .3, .25), (.24, -.6, .46), (.35, -.9, .20), (.17, .5, .62))]; return g
def confetti(s, n=36, x=(-2.4, 2.7), y=(-1.2, .8), top=6.8, h=5., seed=3):
    r = random.Random(seed); O = [(SK.block("conf", (.09, .02, .09), (0, 0, -60), own("cf" + c[1:], c, .7, c), None, .01), r.uniform(*x), r.uniform(*y), r.random(), r.uniform(100, 500)) for c in (FW * 9)[:n]]
    s.hooks.append(lambda t: [(setattr(o, "location", V(a + .1 * math.sin(t * 6 + p * 9), b, top - h * ((t * .6 + p) % 1))), setattr(o, "rotation_euler", RD(w * t, w * .6 * t, 0))) for o, a, b, p, w in O])
def disco(s, at=(X, 0, 3.4), power=1., ball=(X, 1.2, 7.0), k=1., beat_=.24):
    """party light: a turning mirror ball and four coloured lamps that take turns"""
    if ball: g = SK.empty("ball", ball); E.sphere("ball_b", .62, (0, 0, 0), FS.pmat("st_mir", "#DDE3EE", .12, .5, metallic=.9), g, seg=22); [setattr(SK.block("ball_t", (.13, .02, .13), (.62 * math.cos(a) * math.cos(b), .62 * math.sin(a) * math.cos(b), .62 * math.sin(b)), own("st_mt%d" % ((i + j) % 4), c, .8, c), g, .005), "rotation_euler", (-b * 0, 0, a + math.pi / 2)) for j, b in enumerate((-.9, -.45, 0, .45, .9)) for i, (a, c) in enumerate((q * .57, FW[(q + j) % 5]) for q in range(11))]; g.scale = (k,) * 3; s.hooks.append(lambda t: setattr(g.rotation_euler, "z", t * 1.6))
    L_ = []
    for i, (c, p) in enumerate((((1, .08, .55), (-4.2, -3.2, 6.4)), ((.08, .45, 1), (4.4, -3.4, 6.4)), ((.62, .10, 1), (-1.6, -4.4, 7.0)), ((.10, 1, .55), (2.8, -1.6, 7.0)))): d = bpy.data.lights.new(f"dsc{i}", "AREA"); d.color, d.size, d.energy = c, 1.2, 1; o = bpy.data.objects.new(f"dsc{i}", d); bpy.context.scene.collection.objects.link(o); o.location = V(at[0] - X, at[1], 0) + V(*p); o.rotation_euler = (V(*at) - o.location).to_track_quat("-Z", "Y").to_euler(); L_.append(d)
    s.hooks.append(lambda t: [setattr(d, "energy", power * 420 * (1.25 if int(t / beat_ + 1e-6) % 4 in (i, (i + 2) % 4) else .35)) for i, d in enumerate(L_)])
def eggroll(k=1., gold=False, id="egr"):
    """one egg roll, lies along x"""
    g = SK.empty(id, (0, 0, 0)); m = own("st_egg_g", "#F0A008", .22, "#F0A008") if gold else FS.pmat("st_egg", "#C9822F", .42, .25, mottle=.12); d = FS.pmat("st_egg2", "#8E5418", .5, .2); K_ = SK.empty(id + "_r", (0, 0, 0), g); K_.rotation_euler = RD(0, 90, 0); K.lathe(id + "_b", [(0, -.42), (.13, -.42), (.175, -.34), (.18, .34), (.13, .42), (0, .42)], m, K_); [E.cyl(id + "_l", .184, .03, (x, 0, 0), d, g, rot=(0, rad(90), 0), seg=20, bevel=.005) for x in (-.16, .18)]; g.scale = (k,) * 3; g["prop"] = "eggroll"; return g
def rolltray(id="rtr", k=1.):
    """steel tray full of egg rolls, zero = its underside"""
    g = SK.empty(id, (0, 0, 0)); st = FS.pmat("sink_steel", "#A3A5A6", .30, .1, metallic=.75); SK.block(id + "_t", (1.7, 1.0, .06), (0, 0, .03), st, g, .03); [SK.block(id + "_e", a, b, st, g, .02) for a, b in (((1.76, .06, .14), (0, -.5, .08)), ((1.76, .06, .14), (0, .5, .08)), ((.06, 1.0, .14), (-.85, 0, .08)), ((.06, 1.0, .14), (.85, 0, .08)))]
    for i, (x, y, z, a) in enumerate([(-.42, -.28, .22, 3), (.42, -.27, .22, -4), (-.42, .05, .22, -3), (.42, .06, .22, 4), (-.42, .34, .22, 2), (.42, .34, .22, -2), (-.02, -.18, .50, 5), (.0, .16, .50, -6), (0, 0, .78, 8)]): r = eggroll(1., id=f"{id}r{i}"); r.parent = g; r.location = (x, y, z); r.rotation_euler = RD(0, 0, a)
    g.scale = (k,) * 3; g["prop"] = "rolls"; return g
def torch(id="torch"):
    """flashlight, shines along its own -y. returns (group, lamp data)"""
    g = SK.empty(id, (0, 0, 0)); y, d = FS.pmat("st_tor", "#FFC21E", .35, .3), FS.pmat("st_tord", "#1B1D24", .4, .3); E.cyl(id + "_b", .11, .62, (0, .12, 0), y, g, rot=(rad(90), 0, 0), seg=20, bevel=.02); E.cyl(id + "_h", .18, .20, (0, -.26, 0), d, g, rot=(rad(90), 0, 0), seg=24, bevel=.03); E.cyl(id + "_l", .15, .03, (0, -.37, 0), own("st_torl", "#FFF6CF", 5., "#FFF3C0"), g, rot=(rad(90), 0, 0), seg=24); l = bpy.data.lights.new(id, "SPOT"); l.energy, l.spot_size, l.color, l.shadow_soft_size = 0, rad(62), (1, .93, .74), .12; o = bpy.data.objects.new(id, l); bpy.context.scene.collection.objects.link(o); o.parent = g; o.location = (0, -.42, 0); o.rotation_euler = RD(90, 0, 180); g["prop"] = "flashlight"; return g, l
def fill(at, eye, e, size=1.2, col=(1, .93, .82)):
    """one soft extra lamp at `eye` that lights `at`"""
    d = bpy.data.lights.new("fill", "AREA"); d.energy, d.size, d.color = e, size, col; o = bpy.data.objects.new("fill", d); bpy.context.scene.collection.objects.link(o); o.location = eye; o.rotation_euler = (V(*at) - V(*eye)).to_track_quat("-Z", "Y").to_euler(); return d


def cordless(k=1., id="cph"):
    """chunky beige cordless phone of 1998, stands on the zero point, front to -y. returns (group, antenna: scale.z .1 = pushed in, 1 = out)"""
    g = SK.empty(id, (0, 0, 0)); m, d, w = FS.pmat("st_bei", "#D9C9A3", .5, .2), FS.pmat("st_beid", "#8C7F63", .6, .1), FS.pmat("st_bek", "#F6F0DF", .4, .2); SK.block(id + "_b", (.62, .30, 1.55), (0, 0, .78), m, g, .10, 5); SK.block(id + "_e", (.46, .06, .18), (0, -.15, 1.36), d, g, .04); SK.block(id + "_s", (.46, .04, .24), (0, -.15, 1.06), own("st_lcd", "#9BC47A", .9, "#A9E07A"), g, .02); SK.block(id + "_m", (.40, .05, .10), (0, -.15, .12), d, g, .03)
    [SK.block(id + "_k", (.12, .06, .10), (x, -.155, .30 + i * .15), w, g, .025) for i in range(4) for x in (-.155, 0, .155)]; a = SK.empty(id + "_a", (.22, .04, 1.52), g); [E.cyl(id + "_a%d" % i, r, h, (0, 0, z), FS.pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7), a, seg=12) for i, (r, h, z) in enumerate(((.045, .45, .2), (.034, .45, .6), (.024, .45, 1.0)))]; E.sphere(id + "_t", .055, (0, 0, 1.24), d, a, seg=12); g.scale = (k,) * 3; g["prop"] = "cordless"; return g, a
def lunchbox(id="lb", col="#C01019"):
    """tin lunchbox, zero = middle of its underside, opens to the back. returns (group, lid: rotation_euler.x 0 shut .. rad(-105) open)"""
    g = SK.empty(id, (0, 0, 0)); m, i_ = FS.pmat("st_lb" + col, col, .35, .3), FS.pmat("st_lbi", "#D8DCE2", .4, .2); SK.block(id + "_f", (1.9, 1.15, .06), (0, 0, .03), m, g, .02); [SK.block(id + "_w", a, b, m, g, .03) for a, b in (((1.9, .07, .52), (0, -.55, .27)), ((1.9, .07, .52), (0, .55, .27)), ((.07, 1.15, .52), (-.92, 0, .27)), ((.07, 1.15, .52), (.92, 0, .27)))]; SK.block(id + "_i", (1.8, 1.05, .03), (0, 0, .08), i_, g, 0)
    l = SK.empty(id + "_l", (0, .57, .53), g); SK.block(id + "_lt", (1.9, 1.15, .16), (0, -.57, .08), m, l, .05); SK.block(id + "_li", (1.76, 1.02, .03), (0, -.57, -.01), i_, l, 0); SK.block(id + "_lh", (.60, .10, .10), (0, -.57, .24), FS.pmat("st_gold", "#E8B63A", .35, .3), l, .04); SK.block(id + "_lc", (.22, .06, .20), (0, -1.16, 0), FS.pmat("st_gold", "#E8B63A", .35, .3), l, .02); g["prop"] = "lunchbox"; return g, l
def pouch(pic, k=1., id="pch"):
    """gray locking phone pouch with a window: the screen shines through. zero = middle, front to -y. returns (group, lock)"""
    g = SK.empty(id, (0, 0, 0)); m, d = FS.pmat("st_pch", "#5B6472", .75, .1, mottle=.06), FS.pmat("st_pchd", "#2B303A", .7, .1); SK.block(id + "_b", (1.15, .16, 1.95), (0, .02, -.05), m, g, .10, 5); SK.block(id + "_f", (1.15, .20, .42), (0, .0, .78), d, g, .08); SK.block(id + "_w", (.92, .03, 1.34), (0, -.065, -.22), d, g, .03); c = card(id + "p", .84, 1.26, pic, g, 1.0, -.09); c.location.z = -.85; l = SK.empty(id + "_k", (0, -.13, .78), g); E.cyl(id + "_kd", .16, .10, (0, 0, 0), own("st_lock", "#35D07A", .8, "#35D07A") if False else FS.pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7), l, rot=(rad(90), 0, 0), seg=28, bevel=.02); E.cyl(id + "_kr", .07, .04, (0, -.06, 0), own("st_live", "#FF1A22", 1.6, "#F01018"), l, rot=(rad(90), 0, 0), seg=18); g.scale = (k,) * 3; g["prop"] = "pouch"; return g, l
def diamond(k=1., id="dia"):
    """engagement ring, stands on its band: zero = middle of the band"""
    g = SK.empty(id, (0, 0, 0)); au = own("st_au", "#FFC94A", .25, "#F2B632"); PA.tube(id + "_r", [(.26 * math.cos(a), 0, .26 * math.sin(a)) for a in np.linspace(0, 6.2832, 40)], [.045] * 40, au, g, 12, 64); E.cyl(id + "_c", .10, .08, (0, 0, .30), au, g, seg=16, bevel=.01); d = own("st_dia", "#DDF4FF", .9, "#CDEEFF"); K.lathe(id + "_d", [(0, .30), (.21, .50), (.13, .60), (0, .60)], d, g); g.scale = (k,) * 3; g["prop"] = "ring"; return g
def sparkle(s, o, off=(0, -.1, .5), n=6, r=.5, size=.045, T=0.):
    """small stars circle around o"""
    G = [E.sphere(f"spk{i}", size, (0, 0, -60), own("st_spark", "#FFF3B0", 5, "#FFF3B0"), None, seg=8) for i in range(n)]; s.hooks.append(lambda t: [setattr(q, "location", o.matrix_world.translation + V(*off) + V(r * math.cos(i * 6.283 / n + t * 3), -.1, r * math.sin(i * 6.283 / n + t * 3)) if t >= T else V(0, 0, -60)) for i, q in enumerate(G)])
def ringbox(k=1., ring=True, id="rbx"):
    """red velvet box, open, lid to the back; zero = its underside. returns (group, ring)"""
    g = SK.empty(id, (0, 0, 0)); m, w = FS.pmat("st_vel", "#A30F22", .8, .05, mottle=.05), FS.pmat("st_sat", "#FBF6EA", .5, .1); SK.block(id + "_b", (.72, .62, .36), (0, 0, .18), m, g, .06); SK.block(id + "_i", (.60, .50, .05), (0, 0, .36), w, g, .02); l = SK.empty(id + "_l", (0, .30, .38), g); l.rotation_euler = RD(-14, 0, 0); SK.block(id + "_lt", (.72, .30, .66), (0, .06, .34), m, l, .06); SK.block(id + "_li", (.58, .04, .52), (0, -.10, .34), w, l, .02); d = diamond(.62, id + "_dia"); d.parent = g; d.location = (0, -.02, .50); g.scale = (k,) * 3; g["prop"] = "ringbox"
    if not ring: d.location = (0, 0, -60)
    return g, d
def bucket12(n=None, k=1., wings=9, id="bkt", seed=1):
    """striped paper bucket heaped with buffalo wings, zero = its underside, rim z 1.0; n = number on the front. returns (group, wings)"""
    g = SK.empty(id, (0, 0, 0)); r_, w = FS.pmat("st_bkr", "#D3141C", .45, .2), FS.pmat("st_bkw", "#FBF6EA", .5, .1); N = 14
    for i in range(N):
        a, b = i * 6.28319 / N, (i + 1) * 6.28319 / N; SK._mesh(f"{id}_s{i}", [(.46 * math.cos(a), .46 * math.sin(a), 0), (.46 * math.cos(b), .46 * math.sin(b), 0), (.62 * math.cos(b), .62 * math.sin(b), 1.), (.62 * math.cos(a), .62 * math.sin(a), 1.)], [(0, 1, 2, 3)], r_ if i % 2 else w, g)
    PA.tube(id + "_rim", [(.625 * math.cos(a), .625 * math.sin(a), 1.) for a in np.linspace(0, 6.2832, 40)], [.035] * 40, w, g, 10, 56); E.cyl(id + "_in", .60, .04, (0, 0, .90), FS.pmat("st_sauce", "#8E1406", .3, .5), g, seg=28)
    if n is not None: c = card(id + "n", .62, .62, "n%d" % n, g, .7, -.60); c.location.z = .20; c.rotation_euler.x = rad(-8)
    r = random.Random(seed); m = own("st_wing", "#E8480C", .28, "#C93A08"); bn = FS.pmat("p7_bone", "#E9DCC0", .5, .1); O = []
    for i in range(wings): a = i * 2.4; q = .36 * math.sqrt((i + .5) / wings) * 1.25; e = SK.empty(f"{id}_w{i}", (q * math.cos(a), q * math.sin(a), 1.0 + .34 * (1 - q / .48)), g); e.rotation_euler = RD(r.uniform(-24, 24), r.uniform(-60, -15), r.uniform(0, 360)); setattr(E.sphere(f"{id}_m{i}", .20, (0, 0, 0), m, e, seg=16), "scale", (1.25, .9, .85)); setattr(E.sphere(f"{id}_k{i}", .11, (.22, 0, .02), m, e, seg=12), "scale", (1.3, .9, .9)); E.cyl(f"{id}_b{i}", .04, .24, (.40, 0, .03), bn, e, rot=(0, rad(90), 0), seg=10, bevel=.01); O.append(e)
    g.scale = (k,) * 3; g["prop"] = "bucket"; return g, O
def wingrain(s, src, n=12, T=0., spread=1.6, up=3.4, seed=4, k=1., to=-.8):
    """single wings fly up out of a bucket"""
    r = random.Random(seed); m = own("st_wing", "#E8480C", .28, "#C93A08"); bn = FS.pmat("p7_bone", "#E9DCC0", .5, .1); O = []
    for i in range(n): e = SK.empty(f"wr{i}", (0, 0, -60)); setattr(E.sphere(f"wr_m{i}", .20, (0, 0, 0), m, e, seg=16), "scale", (1.25, .9, .85)); E.cyl(f"wr_b{i}", .04, .24, (.36, 0, .03), bn, e, rot=(0, rad(90), 0), seg=10, bevel=.01); e.scale = (k,) * 3; O.append((e, T + r.uniform(0, .5), r.uniform(-1, 1), r.uniform(.7, 1.15), r.uniform(-500, 500)))
    def go(t):
        for e, t0, x, v, a in O: u = t - t0; e.location = V(*src) + V(x * spread * u, to * u, up * v * u - 3.4 * u * u) if 0 < u < 1.3 else V(0, 0, -60); e.rotation_euler = RD(a * u, a * .6 * u, 40 * x)
    s.hooks.append(go)
def curtain(w=3.0, h=5.0, id="cur", folds=13):
    """red curtain, hangs from the zero point down, front to -y"""
    g = SK.empty(id, (0, 0, 0)); m, m2 = FS.pmat("st_cur", "#B0101E", .75, .05), FS.pmat("st_cur2", "#8C0A17", .75, .05); [SK.block(f"{id}_{i}", (w / folds + .05, .12 + .10 * (i % 2), h), ((i - (folds - 1) / 2) * w / folds, 0, -h / 2), m if i % 2 else m2, g, .05) for i in range(folds)]; g["prop"] = "curtain"; return g
def candle(at, k=1., id="cdl"):
    g = SK.empty(id, at); E.cyl(id + "_c", .10, .55, (0, 0, .30), FS.pmat("st_wax", "#FBF3DF", .5, .1), g, seg=16, bevel=.02); E.cyl(id + "_p", .22, .05, (0, 0, .025), FS.pmat("st_gold", "#E8B63A", .35, .3), g, seg=20, bevel=.01); setattr(E.sphere(id + "_f", .075, (0, 0, .70), own("st_flame", "#FFB43A", 5., "#FFC65A"), g, seg=12), "scale", (.8, .8, 1.7)); g.scale = (k,) * 3; return g
FANS = [dict(hair="buzz", hair_color="brown", skin="fair", color="#C01019", accent="#FFFFFF", text="12", body="broad"), dict(hair="hightop", hair_color="black", skin="dark", color="#1D56C8", accent="#FFD23C", text="28"), dict(hair="messy", hair_color="ginger", skin="fair", color="#C01019", accent="#FFFFFF", text="7", stubble=True), dict(hair="curly", hair_color="black", skin="tan", color="#1D56C8", accent="#FFD23C", text="4", body="broad"), dict(hair="ponytail_fringe", hair_color="chestnut", skin="light", color="#C01019", accent="#FFFFFF", text="88", lashes=True, body="slim")]
def fan(i, pos, rot, mood="huge_joy"):
    """football fan in a jersey"""
    f = CK.custom(dict(FANS[i % 5], age="adult", outfit="jersey", height=(1.03, 1.05, 1., 1.02, .97)[i % 5]), f"FAN{i}", True); A.place(f, dict(pos=pos, rot=rot, seated=False)); f.show(mood); return f
