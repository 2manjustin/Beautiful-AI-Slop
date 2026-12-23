"""cast_ep4.py - the new people of Episode 4 "Projectile Motion", for the current kit (S5 scripts). Nothing of the kit is changed; importing this only ADDS presets, a body size and the baby's faces.
  import cast_ep4 as C4
  dad, mum = C4.make("dad4"), C4.make("mum4")        any name of C4.PEOPLE; (always make them here: this is where they get their face painter)
  p = C4.feed_phone("dad4")                          phone with a no-brand video feed;  C4.review_phone() = one star of five
  b = C4.baby(); ch = C4.highchair(pos, rot); C4.sit_baby(b, ch); C4.scream(b)
  C4.hold_out(leo, b)                                Leo holds the toy at arm's length;  C4.carry_free(b) lets go
  C4.fly(b, pos, spin=(x, y, z))                     full scream all the way, arms and legs stuck out stiff; turns around its own middle. far=True = simpler, larger face for when it is tiny
  C4.buzz(b, phase, amount)                          jackhammer head for one frame (plain rotation, key it yourself)
The baby is one hard plastic toy: only whole limbs turn, nothing bends or squashes, it never looks hurt."""
import hashlib, math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
import bpy
from mathutils import Vector, Matrix, Euler
import brick_engine as E, figure_sculpt as FS, figure_b as FB, figure_e as FE, cast_kit as CK, cast_faces as CF, room as R, props_kit as K, act_kit as A
from PIL import Image, ImageDraw, ImageFont
rad = math.radians; TEX = os.path.join(H, "tex"); os.makedirs(TEX, exist_ok=True); loft, lathe, tube, pbr, empty = FB.loft, FB.lathe, FB.tube, FB.pbr, FB.empty

# ---------------------------------------------------------------- people
PEOPLE = {
    # Booth Two: tired, neat, both glued to the phone
    "dad4": dict(build=.92, height=1.04, hair="messy", hair_color="chestnut", skin="light", brows="bar", stubble=True, glasses="round", glasses_color="#2B2A2E", outfit="hoodie", color="#6F7F8E", accent="#EDE9E1", bottom_color="#33435F", shoes="#E9E6E0"),
    "mum4": dict(body="slim", hair="ponytail_fringe", hair_color="blond", skin="fair", lashes=True, lips="#C4625A", outfit="sweater", color="#D98C9A", bottom_color="#3E5F96", shoes="#E9E6E0", tie_color="#3C8C86"),
    # 1 whiny: small, round, buttoned up.  2 furious: health inspector.  3 loud: holds up the review
    "angry1": dict(build=1.16, height=.90, hair="sides", hair_color="ginger", skin="porcelain", brows="thick", brow_color="#A5501C", moustache="pencil", blush=True, outfit="shirt", color="#A9C7DC", accent="#5E86A8", pattern="check", bow_tie="#D9A53A", bottom_color="#6B5138", shoes="#4A2C1E"),
    "angry2": dict(body="slim", height=1.05, hair="bob", hair_color="platinum", skin="light", lashes=True, brows="thin", brow_color="#7A5C36", lips="#B5273A", glasses="square", glasses_color="#B5273A", outfit="suit", color="#8C2F5E", under="#F0EDE6", bottom="skirt", bottom_color="#8C2F5E", shoes="#221A17"),
    "angry3": dict(build=1.14, height=1.08, hair="hightop", hair_color="black", skin="dark", brows="thick", beard="goatee", outfit="polo", color="#E3C13C", accent="#26315A", bottom_color="#26315A", shoes="#F0EDE6"),
    # the slow clap
    "clapper": dict(age="old", build=1.04, height=1.0, hair="buzz", hair_color="grey", skin="brown", brows="bushy", moustache="thick", outfit="cardigan", color="#33557F", under="#F1E6CF", tie="#A8323A", bottom_color="#4A4E58", shoes="#3A241A")}
CK.PRESETS.update(PEOPLE)
def make(id, name=None, lite=False, exprs=None): return _own(CK.make(id, None, name or id.upper(), lite, exprs))


# ---------------------------------------------------------------- faces: these people have their own small painter, made of cast_faces' pen strokes.
# (The kit's chain paints added characters with the family painter, which knows only two kinds of brows, and the studio's approved painter does not know new faces.)
MINE = set(); FP, BK = CF.FP, CF.BK
MOODS = dict(CF.MOODS, angry=dict(base="angry", mouth="droop"), shouting=dict(base="angry", eye="big", browup=-.5, mouth="roar"), baby_scream=dict(base="angry", eye="crush", browup=4., mouth="wail"), baby_scream_far=dict(base="angry", eye="crush", browup=7., mouth="far"), baby_calm=dict(base="smile", eye="shine", mouth="beam"),
             scroll=dict(base="flat", eye="cut", lid=.46, gaze=(0, -2.4), browup=-1., mouth="flat"))


def _shape(q, y, a, t, b, w, teeth, narrow=0., p=.72):
    """big open mouth: rounded box from b to t around the mouth line, tongue below, teeth = "milk" | "row" """
    sg = lambda v, p: math.copysign(abs(v) ** p, v); T = [2 * math.pi * i / 80 for i in range(80)]; P = [((a - narrow * math.sin(u)) * sg(math.cos(u), p), (t + b) / 2 + (t - b) / 2 * sg(math.sin(u), p)) for u in T]; q.poly(P, (92, 24, 26, 255))
    h = t - b; lo = b + .40 * h; red = (214, 92, 88, 255); X = lambda z: (a - narrow * sg((z - (t + b) / 2) / (h / 2), 1 / p)) * max(0, 1 - abs((z - (t + b) / 2) / (h / 2)) ** (2 / p)) ** (p / 2); n = 24; Z = [b + (lo - b) * i / n for i in range(n + 1)]
    arch = [(X(lo) * u, lo + .07 * h * (1 - u * u)) for u in [1 - i / 10 for i in range(21)]]; q.poly([(X(z), z) for z in Z] + arch + [(-X(z), z) for z in Z[::-1]], red); W = (252, 249, 242, 255)
    if teeth == "milk":
        k = h / 32
        for s in (-1, 1): q.poly([(s * .5, t), (s * 6.4 * k, t), (s * 6.0 * k, t - 6.2 * k), (s * 4.6 * k, t - 7.4 * k), (s * 1.6 * k, t - 7.4 * k), (s * .5, t - 6.4 * k)], W)
    else: Z = [t - .24 * h * i / n for i in range(n + 1)]; q.poly([(X(z), z) for z in Z] + [(-X(z), z) for z in Z[::-1]], W)
    q.stroke(P + P[:3], w, BK)


def paint(cid, ex="smile", lid=0., gaze=(0, 0), mo=None, browup=0.):
    """one face of an Episode 4 person: ex = any expression or mood, mo = (open, wide, smile) while talking"""
    F = CF.REG[cid]; q = CF.Pen0(); M = MOODS.get(ex); base = M["base"] if M else ex; g = (M or {}).get("gaze", (0, 0)); gz = (g[0] + gaze[0], g[1] + gaze[1]); m = mo if mo is not None else (M or {}).get("mouth"); lid = max(lid, {"blink": 1., "half": .5, "squint": .8, "grin_closed": 1.}.get(ex, 0))
    CF._marks(q, F); by = F["by"]; F["by"] = by + browup + (M or {}).get("browup", 0); CF._brows(q, F, base); F["by"] = by; e, ey, rx, ry = F["ex"], F["ey"], F["rx"], F["ry"]
    if M and M.get("eye") == "crush":
        for s in (-1, 1): q.stroke([(s * (e + 8.5), ey + 7.5), (s * (e - 6.5), ey), (s * (e + 8.5), ey - 7.0)], 5.4 if m == "far" else 4.2, BK, .1)      # > <
    elif M and lid < .8: CF._eyesM(q, F, M, lid, gz)
    else: FP.eyes(q, cid, lid, gz)
    y = F["my"]
    if m is None: CF._mouth(q, F, base, False)
    elif m == "wail": _shape(q, y, 23., y + 13, y - 19, 2.3, "milk", 2.5)
    elif m == "far": _shape(q, y, 31., y + 17, y - 22, 3.2, "milk", 0, .70)
    elif m == "roar": k = .72 if F.get("tash") else 1; _shape(q, y, 16.5 * k, y + (3 if F.get("tash") else 8), y - 12.5 * (.92 if F.get("tash") else 1), 2.2, "row", 3.2 * k)
    elif isinstance(m, str): CF._mouthM(q, cid, F, m)
    else:
        op, wd, sm = tuple(m)[:3]
        if F.get("lips"):      # lip colour under the moving mouth, as in cast_faces.paint
            ro, sp = max(0., -wd), max(0., wd); w = F["mw"] * .80 * (1 + .14 * sp - .54 * ro); h = 14.5 * op ** .9 * (1 + .45 * ro); y2 = y + 2; c = CF.hx(F["lips"]) + (255,); k = 4.2 * sm * (.25 + .75 * sp) * (1 - ro); q.stroke([(-w, y2 + k), (0, y2 + 1.8), (w, y2 + k)], 3.6, c, .6); q.stroke([(-w, y2 + k), (-w * .6, y2 - h * .8 - .6), (0, y2 - h - 1.4), (w * .6, y2 - h * .8 - .6), (w, y2 + k)], 4.8, c, .5)
        FP.mouth(q, cid, op, wd, sm)
    if M and M.get("bags"): c = tuple(int(v * .62) for v in F["skin"]) + (int(150 * M["bags"]),); [q.stroke([(s * e - 6.6, ey - ry - 1.6), (s * e, ey - ry - 4.2), (s * e + 6.6, ey - ry - 1.6)], 1.7, c, .4) for s in (-1, 1)]
    return q.im


def show(f, ex="smile", viseme=None, lid=0., gaze=(0, 0), smile=0., browup=0.):
    """face for a still; may be called again and again (the picture before it is taken away)"""
    mo = CF.VISEMES.get(viseme, viseme) if viseme is not None else None; mo = (*mo[:2], smile) if mo else None; p = f"{TEX}/face_{f.cid}_{hashlib.md5(repr((ex, mo, lid, tuple(gaze), browup, VER)).encode()).hexdigest()[:8]}.png"; paint(f.cid, ex, lid, gaze, mo, browup).save(p)
    for o in f.faces.pop(("shown", False), []): bpy.data.objects.remove(o, do_unlink=True)
    src = next(iter(f.faces.values()))[0]; o = src.copy(); o.data = src.data.copy(); o.name = f"{f.name}_shown"; E._link(o, src.parent); o.matrix_parent_inverse = src.matrix_parent_inverse; mt = src.data.materials[0].copy(); o.data.materials.clear(); o.data.materials.append(mt); im = bpy.data.images.load(p, check_existing=False)
    for nd in mt.node_tree.nodes:
        if nd.type == "TEX_IMAGE": nd.image = im
    f.faces[("shown", False)] = [o]; f.show_face("shown"); return o


def _own(f): MINE.add(f.cid); f.show = lambda *a, **k: show(f, *a, **k); return f


def hook():
    """motion: move_kit asks facepaint / its own _paint for every frame; our people are answered here, everyone else goes on as before. Runs at import; call again if move_kit is imported later"""
    mk = sys.modules.get("move_kit"); pick = lambda mix, base: max(mix, key=lambda q: q[1])[0] if mix else base; name = lambda e: {"focus": "focused", "tired": "exhausted", "shout": "shouting"}.get(e, e)
    if not getattr(FP.paint, "_ep4", 0):
        old = FP.paint
        def paint_(cid, base="smile", lid=0., gaze=(0, 0), mo=None, browup=0., *a, **k): return ours(cid, base, lid, gaze, mo, browup, *a, **k) if cid in MINE else old(cid, base, lid, gaze, mo, browup, *a, **k)
        paint_._ep4 = 1; FP.paint = CF.paint = paint_
    def ours(cid, base, lid, gaze, mo, browup, mix=None, happy=0.):
        e = name(pick(mix, base)); rest = getattr(mk, "EX", {}).get(e, (0,))[0]
        if mo is not None and e in MOODS and mo[0] <= rest + .04: mo = None      # not speaking: the acting face has its own mouth
        return paint(cid, e, lid, gaze, mo, browup)
    if mk is None: return
    for m, d in MOODS.items():
        if m not in mk.EX: b = d["base"] if d["base"] in mk.EX else "flat"; mk.EX[m] = (0., *mk.EX[b][1:5], 0., *mk.EX[b][6:])
        if hasattr(mk, "BROW"): mk.BROW.setdefault(m, m)
    if hasattr(mk, "_paint") and not getattr(mk._paint, "_ep4", 0):
        o2 = mk._paint
        def p2(cid, base, lid, gaze, mo, up, mix, happy): return ours(cid, base, lid, gaze, mo, up, mix, happy) if cid in MINE else o2(cid, base, lid, gaze, mo, up, mix, happy)
        p2._ep4 = 1; mk._paint = p2
VER = hashlib.md5(open(__file__, "rb").read()).hexdigest()[:6]; hook()

TRAY = .65      # tray height over the seat: the toes stay under it
MINT, STAR = "#8CCDB8", "#F2B93B"
CK.BODY["baby4"] = dict(hips=.60, torso=[(0, 100), (28, 106), (66, 92)], tz=66, Dt=.80, aw=.34, ad=.38, L=(.27, .24), bv=.08, hs=(1.05, 1.02, 1.0), rd=(.33, .30), hk=1.0, drop=.05, tp=1.0, soft=1)
CK.OPTIONS["body"] = tuple(CK.OPTIONS["body"]) + (("baby4",) if "baby4" not in CK.OPTIONS["body"] else ())
BABY = dict(age="child", body="baby4", hair="bald", hair_color="chestnut", skin="porcelain", brows="arc", brow_color="#8A5A38", blush=True, outfit="tshirt", sleeves="long", color=MINT, accent=MINT, bottom="pants", bottom_color=MINT, shoes="#6DB39F",
            face=dict(ex=25, ey=51, rx=7.6, ry=11.2, by=73, my=27, mw=14, brow_w=.9))


def _star(r, k=.50, n=5): return [((r if i % 2 == 0 else r * k) * math.sin(math.pi * i / n), (r if i % 2 == 0 else r * k) * math.cos(math.pi * i / n)) for i in range(2 * n)]


def baby(name="BABY", scale=.70):
    """toy baby, about 1.75 high against 4.9 for a grown-up; same head, hands and paint as the cast, footed suit, bib with a star, one curl"""
    f = _own(CK.custom(BABY, name)); f.root.scale = (scale,) * 3; n = name; T = f.torso; y = -f.S["Dt"] / 2; th = f.th; W_ = pbr("k4_bib", "#F4EFE4", .75, 0, bump=.05); G = pbr("k4_star", STAR, .5, .1)
    P = [(.285 * math.copysign(abs(math.cos(t)) ** .75, math.cos(t)), .20 * math.copysign(abs(math.sin(t)) ** .75, math.sin(t))) for t in [2 * math.pi * i / 48 for i in range(48)]]; zc = th - .235
    FS.plate(f"{n}_bibe", [(x * 1.10, z * 1.13) for x, z in P], y - .010, .030, pbr("k4_bibedge", "#E4695A", .7, 0), T, .010, loc=(0, 0, zc)); FS.plate(f"{n}_bib", P, y - .024, .030, W_, T, .010, loc=(0, 0, zc)); FS.plate(f"{n}_star", _star(.125), y - .044, .022, G, T, .006, loc=(0, 0, zc - .015))
    m = CK.hairmat(CK.HAIRC["chestnut"]); top = f.hh; L = FS.Locks((0, 0, top)); L.add([(0, .10, top - .06), (.02, .02, top + .10), (.10, -.10, top + .20), (.16, -.26, top + .17), (.10, -.36, top + .05), (-.02, -.33, top + .02), (-.02, -.24, top + .08)], .105, .095, tip=.35, root=.9)
    L.add([(-.03, .12, top - .06), (-.10, .06, top + .07), (-.20, -.06, top + .10), (-.27, -.18, top + .03)], .085, .07, tip=.25, root=.9); L.build(f"{n}_curl", m, f.hp, fuse=.011, smooth=2)
    f.baby = True; f.mid = Vector((0, 0, f.hips_z + th * .75)); limbs(f); f.show("baby_calm"); return f


def limbs(f, arms=8, arms_fwd=0, legs=0, spread=0):
    """whole stiff limbs. arms: degrees out from hanging (150 = up), arms_fwd: degrees to the front, legs: degrees forward, spread: degrees apart"""
    f.head.rotation_euler = f.torso.rotation_euler = (0, 0, 0)
    for s, q in (("R", 1), ("L", -1)):
        f.arms[s].rotation_euler = Euler((rad(-arms_fwd), rad(-q * arms), 0), "XYZ"); f.elbows[s].rotation_euler = (0, 0, 0); f.props["hand" + s].rotation_euler = (0, 0, 0); f.legs[s].rotation_euler = (rad(-legs), rad(-q * spread), 0)
    A.upd()


def scream(f, up=138, legs=None):
    if legs is None: legs = getattr(f, "_legdeg", 0)
    limbs(f, up, 12, legs, 5 if legs else 7); f.head.rotation_euler = (rad(-9), 0, 0); f.show("baby_scream"); A.upd()


def buzz(f, phase, amount=1.0):
    """head position of the jackhammer shake; phase in half turns: one frame = one step, odd frames go the other way"""
    a = math.cos(math.pi * phase) * amount; f.head.rotation_euler = (rad(-9 + 2.2 * a * math.sin(phase * 1.7)), rad(4.2 * a), rad(6.0 * a)); f.head.location.x = f.head_x + .022 * a


# ---------------------------------------------------------------- high chair
def _ring(name, P, z, r, mat, parent, n=14):
    """round bead along a closed flat outline"""
    N = len(P); V, F = [], []
    for i in range(N):
        a, b = Vector(P[i - 1]), Vector(P[(i + 1) % N]); d = (b - a).normalized(); o = Vector((d.y, -d.x))
        for j in range(n): u = 2 * math.pi * j / n; V.append((P[i][0] + o.x * r * math.cos(u), P[i][1] + o.y * r * math.cos(u), z + r * math.sin(u)))
    for i in range(N):
        for j in range(n): F.append((i * n + j, ((i + 1) % N) * n + j, ((i + 1) % N) * n + (j + 1) % n, i * n + (j + 1) % n))
    return FB.mesh(name, V, F, mat, parent)


def highchair(pos=(0, 0, 0), rot=0, name="HCH", seat=1.92, wood=None):
    """returns the root; faces -Y at rot 0. root["seat"] = seat height, children: <name>_tray (empty; slide its y by -.55 to take the baby out)"""
    n = name; r = empty(f"{n}_root", pos); r.rotation_euler = (0, 0, rad(rot)); r["seat"] = seat; W_ = wood or R.wood("k4_hc_wood", "#A9683C", "#BC7A4A", .38, .2, "Z", 1.2); RED = pbr("k4_hc_red", "#C23A2C", .42, .2, bump=.04, bscale=14); CR = pbr("k4_hc_tray", "#F1EADB", .30, .35)
    top = Vector((.50, .36, seat - .14)); bot = Vector((.66, .56, .0)); B = lambda k, s, l, m=W_, p=r, b=.03: FS.block(f"{n}_{k}", s, l, m, p, b)
    def leg(k, a, b, w):
        a, b = Vector(a), Vector(b); d = b - a; o = FS.block(f"{n}_{k}", (w, w, d.length), (a + b) / 2, W_, r, .03); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); return o
    at = lambda sx, sy, z: Vector((sx * (bot.x + (top.x - bot.x) * z / top.z), sy * (bot.y + (top.y - bot.y) * z / top.z), z))
    for sx in (-1, 1):
        for sy in (-1, 1): leg(f"leg{sx}{sy}", at(sx, sy, .02), at(sx, sy, top.z + .02), .135); lathe(f"{n}_cap{sx}{sy}", [(0, 0), (.095, 0), (.105, .02), (.105, .07), (0, .07)], pbr("k4_rub", "#2A2624", .7, 0), r, tuple(at(sx, sy, 0).xy) + (0,), n=28)
        leg(f"side{sx}", at(sx, -1, .62), at(sx, 1, .62), .085)
    leg("back1", at(-1, 1, .42), at(1, 1, .42), .085); B("foot", (1.12, .26, .07), (0, -.50, .84)); leg("frontbar", at(-1, -1, .79), at(1, -1, .79), .09)
    B("seat", (1.18, .96, .13), (0, 0, seat - .115)); B("cush", (1.00, .80, .09), (0, -.02, seat - .040), RED, r, .04)
    for sx in (-1, 1): p = leg(f"post{sx}", (sx * .52, .40, seat - .10), (sx * .52, .52, seat + 1.02), .12); leg(f"armp{sx}", (sx * .60, -.32, seat - .08), (sx * .60, -.34, seat + TRAY - .11), .09); leg(f"arm{sx}", (sx * .60, -.44, seat + TRAY - .08), (sx * .60, .47, seat + TRAY - .08), .105)
    q = B("pad", (.90, .09, .74), (0, .405, seat + .46), RED, r, .04); q.rotation_euler = (rad(-6), 0, 0); q = B("backb", (.94, .06, .80), (0, .475, seat + .47)); q.rotation_euler = (rad(-6), 0, 0); B("rail", (1.18, .14, .17), (0, .53, seat + 1.05), W_, r, .05)
    t = empty(f"{n}_tray", (0, -.67, seat + TRAY), r); P = [(sx * (a - c) + c * math.cos(rad(o + 90 * i / 8)), sy * (b - c) + c * math.sin(rad(o + 90 * i / 8))) for a, b, c in ((.70, .30, .16),) for sx, sy, o in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(9)]
    loft(f"{n}_traym", [(0, 1.40, .60), (.055, 1.44, .64)], CR, t, .17, .02, .02); _ring(f"{n}_rim", P, .068, .036, CR, t)
    lathe(f"{n}_bowl", [(0, .0), (.13, .0), (.20, .09), (.215, .13), (.19, .13), (.175, .09), (0, .035)], pbr("k4_bowl", "#4FA7C4", .35, .3), t, (-.36, -.03, .056), n=40); return r


def tray_of(ch): return next(c for c in ch.children if c.name.startswith(ch.name.replace("_root", "")) and "_tray" in c.name and c.type == "EMPTY")


def sit_baby(b, ch):
    """parents the baby to the chair, so shaking or walking the chair carries it along"""
    k = b.root.scale.x; b._legdeg = 80; limbs(b, 8, 0, 80, 5); b.root.parent = ch; b.root.matrix_parent_inverse = Matrix(); b.root.rotation_euler = (0, 0, 0); b.root.location = (0, .04, 0); A.upd(); inv = ch.matrix_world.inverted()
    lo = min((inv @ (o.matrix_world @ v.co)).z for o in A.meshes([b.hips]) if any(q in o.name for q in ("_legm", "_pelvis")) for v in o.data.vertices); b.root.location.z = ch["seat"] - lo + .002; A.upd(); return b


def carry_free(b):
    mw = b.root.matrix_world.copy(); b.root.parent = None; b.root.matrix_parent_inverse = Matrix(); b.root.matrix_world = mw; b._legdeg = 0; A.upd(); return b


def hold_out(f, b, facing="out", height=.86, tip=.86, face="baby_scream"):
    """f holds the toy with both hands, arms straight out, fingertips on its hips, below its raised arms. facing out = the baby looks the way f looks, in = back at f.
    tip = how far along the hand the baby's middle sits. Returns measured numbers: air = chest to the baby's back, elbow = bend in degrees, sunk = hands inside the baby (all of it)"""
    carry_free(b); A.zero(f); m = A.M(f); k = f.root.scale.x; kb = b.root.scale.x; scream(b, 150, 0); face and b.show(face); hw = b.K["torso"][1][1] * CK.K * kb / 2 / k; yaw = f.torso.matrix_world.to_euler().z + (math.pi if facing == "in" else 0); z = m.sz * height
    fwd = lambda x: math.sqrt((.997 * m.L) ** 2 - (m.px - x) ** 2 - (m.sz - z) ** 2)      # the farthest the wrist gets at this width: a straight arm
    x = hw + .20 * m.w
    for low in (.24, .12, 0., -.12, -.24, -.36):
        b.root.rotation_euler = (0, 0, yaw); b.root.location = A.W(f, (0, -(fwd(x) + tip * m.w), z)) - Vector((0, 0, (b.hips_z + b.th * low) * kb)); A.upd(); body, every = A.Solid(body_objs(b)), A.Solid(A.meshes(b)); lo, hi = 0., .5
        def go(d, s): A.arm(f, s, (hw + d, -fwd(hw + d), z), (0, -1, 0), (1, 0, 0), (.6, .3, -1), "slab", free=False); return body.depth(A.hand_pts(f, s))[0]
        for _ in range(9): mid = (lo + hi) / 2; lo, hi = (mid, hi) if go(mid, "R") > .003 else (lo, mid)
        [go(hi, s) for s in "RL"]; sunk = max(every.depth(A.hand_pts(f, s))[0] for s in "RL")
        if sunk < .005: break
    inv = f.torso.matrix_world.inverted(); back = max((inv @ Vector(p)).y for p in every_pts(b)); A.look_at(f, b, body_=0)
    return dict(air=round((-m.fr - back) * k, 3), elbow=round(max(math.degrees(-f.elbows[s].rotation_euler.x) for s in "RL"), 1), sunk=round(sunk, 4), gap=round(max(body.gap(A.hand_pts(f, s)) for s in "RL"), 3), low=low)


def every_pts(b): return [p for o in A.meshes(b) for p in A._co(o)[0].tolist()]


def body_objs(b): return [o for o in A.meshes(b) if "_torso_m" in o.name or "_pelvis" in o.name or "_legm" in o.name or "_shoe" in o.name]


def fly(b, pos, spin=(0, 0, 0), far=False):
    """in the air: screaming, arms and legs stuck out stiff like a star. pos = world point of its middle, spin = degrees around that middle"""
    carry_free(b) if b.root.parent else None; limbs(b, 118, 0, 0, 38); b.show("baby_scream_far" if far else "baby_scream"); k = b.root.scale.x; e = Euler([rad(v) for v in spin]); b.root.rotation_euler = e; b.root.location = Vector(pos) - e.to_matrix() @ (b.mid * k); A.upd(); return b


# ---------------------------------------------------------------- phones: drawn here, no brand, no logo
def _font(s, b=True): return ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "arial.ttf"), s)
def _feed(tag, sky, hill, sun):
    p = f"{TEX}/feed_{tag}.png"; w, h = 420, 860; im = Image.new("RGB", (w, h), sky); d = ImageDraw.Draw(im); [d.line([(0, y), (w, y)], tuple(int(a + (b - a) * y / h) for a, b in zip(sky, (250, 214, 170)))) for y in range(h)]
    d.ellipse((130, 210, 290, 370), sun); d.ellipse((-160, 470, 330, 1100), hill); d.ellipse((120, 540, 640, 1200), tuple(int(c * .8) for c in hill))
    for y in (400, 510, 620): d.ellipse((346, y, 398, y + 52), (255, 255, 255)); d.rounded_rectangle((352, y + 62, 392, y + 72), 5, (255, 255, 255))
    d.rounded_rectangle((26, 740, 236, 762), 10, (255, 255, 255)); d.rounded_rectangle((26, 780, 316, 798), 9, (240, 236, 230)); d.rounded_rectangle((0, 846, 250, 860), 0, (255, 255, 255)); im.save(p); return p
def _low(p):
    """keep only the lowest side grips, so the hand does not cover the picture"""
    G = [g for g in K.grips(p) if not g.get("use")]; z = min(g.location.z for g in G); [bpy.data.objects.remove(g, do_unlink=True) for g in G if g.location.z > z + .01]; A.upd(); return p
def feed_phone(who="dad4", name=None):
    a = dict(dad4=("a", (70, 120, 190), (46, 110, 92), (255, 236, 150), "#E0694F"), mum4=("b", (150, 80, 150), (70, 60, 120), (255, 190, 150), "#5FB3A6"))[who]; return K.get("phone", id=name or f"PH_{who}", picture=_feed(*a[:4]), case=a[4])
def review_phone(name="PH_review"):
    p = f"{TEX}/review.png"; w, h = 420, 860; im = Image.new("RGB", (w, h), (250, 247, 240)); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 40), (54, 78, 104))      # plain words of the script, no logo, no brand colours
    for i in range(5): d.polygon([(54 + 78 * i + x * 38, 92 - y * 38) for x, y in _star(1.0, .45)], (222, 160, 40) if i == 0 else (208, 202, 192))
    for i, t in enumerate(("One-star", "Yelp", "review!")): d.text((w / 2, 190 + 92 * i), t, (36, 28, 26), _font(92), "mm")
    [d.rounded_rectangle((44, 460 + 40 * i, 44 + q, 478 + 40 * i), 9, (206, 200, 190)) for i, q in enumerate((330, 300, 190))]; d.rounded_rectangle((90, 740, 330, 800), 28, (54, 78, 104)); d.text((210, 770), "POST", (255, 255, 255), _font(36), "mm"); im.save(p); return _low(K.get("phone", id=name, s=1.45, picture=p, case="#2B3140"))


def slow_clap(f, open=0.0):
    """hands in front of the chest, chin free. open 0 = palms together .. 1 = wide; key the poses in between"""
    A.zero(f); m = A.M(f); return [A.arm(f, s, (.49 * m.w + .42 * open, -(m.fr + .60 * m.L), m.sz * .56), (-.10 * open, -.85, .50), (1, 0, 0), (.9, .3, -.7), "flat") for s in "RL"]
