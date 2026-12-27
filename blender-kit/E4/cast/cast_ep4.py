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
import numpy as np
rad = math.radians; TEX = os.path.join(H, "tex"); os.makedirs(TEX, exist_ok=True); loft, lathe, tube, pbr, empty = FB.loft, FB.lathe, FB.tube, FB.pbr, FB.empty

# ---------------------------------------------------------------- people
PEOPLE = {
    # Booth Two: tired, neat, both glued to the phone
    "dad4": dict(build=.92, height=1.04, hair="messy", hair_color="chestnut", skin="light", brows="bar", stubble=True, glasses="round", glasses_color="#2B2A2E", outfit="hoodie", color="#6F7F8E", accent="#EDE9E1", bottom_color="#33435F", shoes="#E9E6E0"),
    "mum4": dict(body="slim", hair="ponytail_fringe", hair_color="blond", skin="fair", lashes=True, lips="#C4625A", outfit="sweater", color="#D98C9A", bottom_color="#3E5F96", shoes="#E9E6E0", tie_color="#3C8C86"),
    # 1 whiny: small, round, buttoned up.  2 furious: health inspector.  3 loud: holds up the review
    "angry1": dict(build=1.16, height=.90, hair="sides", hair_color="ginger", skin="#D1A389", brows="thick", brow_color="#A5501C", moustache="pencil", blush=True, outfit="shirt", color="#A9C7DC", accent="#5E86A8", pattern="check", bow_tie="#D9A53A", bottom_color="#6B5138", shoes="#4A2C1E"),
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
             stunned=dict(base="shock", eye="wide", browup=3., mouth=(.85, -.75, 0)), scroll=dict(base="flat", eye="cut", lid=.46, gaze=(0, -2.4), browup=-1., mouth="flat"))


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


def safe_save(im, p):
    """several Blenders share this folder: the picture appears under its name only when it is complete"""
    q = f"{p}.{os.getpid()}.png"; im.save(q); os.replace(q, p)
def show(f, ex="smile", viseme=None, lid=0., gaze=(0, 0), smile=0., browup=0.):
    """face for a still; may be called again and again (the picture before it is taken away)"""
    who = paint if f.cid in MINE else family_paint; mo = CF.VISEMES.get(viseme, viseme) if viseme is not None else None; mo = (*mo[:2], smile) if mo else None; p = f"{TEX}/face_{f.cid}_{hashlib.md5(repr((ex, mo, lid, tuple(gaze), browup, VER)).encode()).hexdigest()[:8]}.png"
    if not os.path.exists(p): safe_save(who(f.cid, ex, lid, gaze, mo, browup), p)
    for o in f.faces.pop(("shown", False), []): bpy.data.objects.remove(o, do_unlink=True)
    src = next(iter(f.faces.values()))[0]; o = src.copy(); o.data = src.data.copy(); o.name = f"{f.name}_shown"; E._link(o, src.parent); o.matrix_parent_inverse = src.matrix_parent_inverse; mt = src.data.materials[0].copy(); o.data.materials.clear(); o.data.materials.append(mt); im = bpy.data.images.load(p, check_existing=False)
    for nd in mt.node_tree.nodes:
        if nd.type == "TEX_IMAGE": nd.image = im
    f.faces[("shown", False)] = [o]; f.show_face("shown"); return o


LEO = {"twitch": ("frantic", .62), "twitch_hard": ("frantic", .92), "serene": ("serene", 0.), "for_yale": ("for_yale", 0), "snap": ("for_yale", 0), "disbelief": ("disbelief", 0), "satisfied": ("satisfied", 0), "uhoh": ("uhoh", 0)}      # extra faces for the approved five; everything else they show is painted by the kit as before
CF.MOODS.setdefault("serene", dict(base="flat", browup=2., mouth=(0, 0, .35))); CF.MOODS.setdefault("disbelief", dict(base="worried", eye="wide", browup=2.5, mouth=(.70, -.35, -.7))); CF.MOODS.setdefault("satisfied", dict(base="flat", browup=1.5, mouth=(0, 0, .95))); CF.MOODS.setdefault("uhoh", dict(base="worried", eye="wide", browup=2., mouth=(0, -.35, -.45))); CF.MOODS.setdefault("for_yale", dict(base="angry", eye="big", mouth=(1.25, .35, -.15)))
def family_paint(cid, ex, lid=0., gaze=(0, 0), mo=None, browup=0., old=None):
    """twitch = the frantic face with only the eye on HIS left (right in the picture) pinched shut by the given amount, serene = blank and peaceful, for_yale = the battle cry"""
    kit = old or KIT; base, pinch = LEO.get(ex, (ex, 0)); lid = max(lid, .22) if ex == "serene" else max(lid, .30) if ex == "satisfied" else lid; gaze = (2.6, 0) if ex == "uhoh" and tuple(gaze) == (0, 0) else gaze; im = kit(cid, base, lid, gaze, mo, browup)
    if ex in ("for_yale", "snap", "disbelief") and mo is None:      # wide roar instead of the narrow talking mouth
        keep = FP.mouth; FP.mouth = lambda *a, **k: None
        try: im = kit(cid, base, lid, gaze, (0, 0, 0), browup)
        finally: FP.mouth = keep
        F = CF.TB.FACE[cid]; q = CF.Pen0(); _shape(q, F["my"], 15.5, F["my"] + 6, F["my"] - 13.5, 2.2, "row", 3.) if ex != "disbelief" else _shape(q, F["my"], 9.5, F["my"] + 4.5, F["my"] - 7.5, 1.6, "row", 2.2); im = Image.alpha_composite(im.convert("RGBA"), q.im.convert("RGBA").resize(im.size))
    if pinch:
        two = kit(cid, base, max(lid, pinch), gaze, mo, browup); w, h = im.size; F = CF.TB.FACE[cid]; y0 = int(h * .28); im = im.copy(); im.paste(two.crop((w // 2, 0, w, int(h * .56))), (w // 2, 0))
    return im


def _own(f): MINE.add(f.cid); f.show = lambda *a, **k: show(f, *a, **k); return f


def _kit(p):
    """the kit's own painter with the brows of the expression, whichever of its versions is loaded"""
    n = p.__code__.co_varnames[:p.__code__.co_argcount]; return (lambda cid, ex, lid=0., gaze=(0, 0), mo=None, up=0.: p(cid, "smile", lid, gaze, mo, up, ((ex, 1.),))) if "mix" in n else (lambda cid, ex, lid=0., gaze=(0, 0), mo=None, up=0.: p(cid, ex, lid, gaze, mo, up))


def hook():
    """motion: move_kit asks facepaint / its own _paint for every frame; our people are answered here, everyone else goes on as before. Runs at import; call again if move_kit is imported later"""
    mk = sys.modules.get("move_kit"); pick = lambda mix, base: max(mix, key=lambda q: q[1])[0] if mix else base; name = lambda e: {"focus": "focused", "tired": "exhausted", "shout": "shouting"}.get(e, e)
    if not getattr(FP.paint, "_ep4", 0):
        global KIT; KIT = _kit(FP.paint)
        old = FP.paint
        def paint_(cid, base="smile", lid=0., gaze=(0, 0), mo=None, browup=0., *a, **k): return ours(cid, base, lid, gaze, mo, browup, *a, **k) if cid in MINE else fam(cid, base, lid, gaze, mo, browup, *a, **k) if name(pick(a[0] if a else k.get('mix'), base)) in LEO else old(cid, base, lid, gaze, mo, browup, *a, **k)
        paint_._ep4 = 1; FP.paint = CF.paint = paint_
    def fam(cid, base, lid, gaze, mo, browup, mix=None, happy=0.):
        e = name(pick(mix, base)); mo = None if mo is not None and mo[0] <= .04 else mo; return family_paint(cid, e, lid, gaze, mo, browup)
    def ours(cid, base, lid, gaze, mo, browup, mix=None, happy=0.):
        e = name(pick(mix, base)); rest = getattr(mk, "EX", {}).get(e, (0,))[0]
        if mo is not None and e in MOODS and mo[0] <= rest + .04: mo = None      # not speaking: the acting face has its own mouth
        return paint(cid, e, lid, gaze, mo, browup)
    if mk is None: return
    for m, d in {**MOODS, **{e: CF.MOODS[b] for e, (b, _) in LEO.items()}}.items():
        if m not in mk.EX: b = d["base"] if d["base"] in mk.EX else "flat"; mk.EX[m] = (0., *mk.EX[b][1:5], 0., *mk.EX[b][6:])
        if hasattr(mk, "BROW"): mk.BROW.setdefault(m, m)
    if hasattr(mk, "_paint") and not getattr(mk._paint, "_ep4", 0):
        o2 = mk._paint
        def p2(cid, base, lid, gaze, mo, up, mix, happy): return ours(cid, base, lid, gaze, mo, up, mix, happy) if cid in MINE else fam(cid, base, lid, gaze, mo, up, mix, happy) if name(pick(mix, base)) in LEO else o2(cid, base, lid, gaze, mo, up, mix, happy)
        p2._ep4 = 1; mk._paint = p2
VER = hashlib.md5(open(__file__, "rb").read()).hexdigest()[:6]; hook()

TRAY = .65      # tray height over the seat: the toes stay under it
MINT, STAR = "#8CCDB8", "#F2B93B"
CK.BODY["baby4"] = dict(hips=.60, torso=[(0, 100), (28, 106), (66, 92)], tz=66, Dt=.80, aw=.34, ad=.38, L=(.27, .24), bv=.08, hs=(1.05, 1.02, 1.0), rd=(.33, .30), hk=1.0, drop=.05, tp=1.0, soft=1)
CK.OPTIONS["body"] = tuple(CK.OPTIONS["body"]) + (("baby4",) if "baby4" not in CK.OPTIONS["body"] else ())
BABY = dict(age="child", body="baby4", hair="bald", hair_color="chestnut", skin="#EEBDA4", brows="arc", brow_color="#8A5A38", blush=True, outfit="tshirt", sleeves="long", color=MINT, accent=MINT, bottom="pants", bottom_color=MINT, shoes="#6DB39F",
            face=dict(ex=25, ey=51, rx=7.6, ry=11.2, by=73, my=27, mw=14, brow_w=.9))


def _star(r, k=.50, n=5): return [((r if i % 2 == 0 else r * k) * math.sin(math.pi * i / n), (r if i % 2 == 0 else r * k) * math.cos(math.pi * i / n)) for i in range(2 * n)]


def baby(name="BABY", scale=.70):
    """toy baby, about 1.75 high against 4.9 for a grown-up; same head, hands and paint as the cast, footed suit, bib with a star, one curl"""
    f = _own(CK.custom(BABY, name)); f.root.scale = (scale,) * 3; n = name; T = f.torso; y = -f.S["Dt"] / 2; th = f.th; W_ = pbr("k4_bib", "#F4EFE4", .75, 0, bump=.05); G = pbr("k4_star", STAR, .5, .1)
    P = [(.285 * math.copysign(abs(math.cos(t)) ** .75, math.cos(t)), .20 * math.copysign(abs(math.sin(t)) ** .75, math.sin(t))) for t in [2 * math.pi * i / 48 for i in range(48)]]; zc = th - .235
    FS.plate(f"{n}_bibe", [(x * 1.10, z * 1.13) for x, z in P], y - .010, .030, pbr("k4_bibedge", "#E4695A", .7, 0), T, .010, loc=(0, 0, zc)); FS.plate(f"{n}_bib", P, y - .024, .030, W_, T, .010, loc=(0, 0, zc)); FS.plate(f"{n}_star", _star(.125), y - .044, .022, G, T, .006, loc=(0, 0, zc - .015))
    m = CK.hairmat(CK.HAIRC["chestnut"]); top = f.hh; L = FS.Locks((0, 0, top)); L.add([(0, .10, top - .06), (.02, .02, top + .10), (.10, -.10, top + .20), (.16, -.26, top + .17), (.10, -.36, top + .05), (-.02, -.33, top + .02), (-.02, -.24, top + .08)], .105, .095, tip=.35, root=.9)
    L.add([(-.03, .12, top - .06), (-.10, .06, top + .07), (-.20, -.06, top + .10), (-.27, -.18, top + .03)], .085, .07, tip=.25, root=.9); L.build(f"{n}_curl", m, f.hp, fuse=.011, smooth=2)
    f.baby = True; f.mid = Vector((0, 0, f.hips_z + th * .75)); limbs(f); f.show("baby_scream"); return f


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
def _tray(name, a, b, c, mat, parent):
    """one closed moulded piece: flat plate and round raised rim turned from a single outline. a, b = half width and depth, c = corner radius"""
    def out(d, z, k=10): return [(sx * (a - c) + (c - d) * math.cos(rad(o + 90 * i / k)), sy * (b - c) + (c - d) * math.sin(rad(o + 90 * i / k)), z) for sx, sy, o in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(k + 1)]
    P = [(.10, 0), (.045, 0), (.018, .008), (.004, .026), (0, .050), (0, .080), (.005, .096), (.018, .109), (.036, .114), (.054, .109), (.067, .096), (.074, .078), (.082, .064), (.098, .056), (.120, .054)]; V = [v for d, z in P for v in out(d, z)]; n = len(V) // len(P)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple(range((len(P) - 1) * n, len(P) * n))]; return FB.mesh(name, V, F, mat, parent)


def highchair(pos=(0, 0, 0), rot=0, name="HCH", seat=1.92, wood=None):
    """returns the root; faces -Y at rot 0. root["seat"] = seat height, children: <name>_tray (empty; slide its y by -.55 to take the baby out)"""
    n = name; r = empty(f"{n}_root", pos); r.rotation_euler = (0, 0, rad(rot)); r["seat"] = seat; W_ = wood or R.wood("k4_hc_wood", "#A9683C", "#BC7A4A", .38, .2, "Z", 1.2); RED = pbr("k4_hc_red", "#C23A2C", .42, .2, bump=.04, bscale=14); CR = pbr("k4_hc_tray", "#F1EADB", .30, .35)
    top = Vector((.62, .36, seat - .14)); bot = Vector((.80, .56, .0)); B = lambda k, s, l, m=W_, p=r, b=.03: FS.block(f"{n}_{k}", s, l, m, p, b)
    def leg(k, a, b, w, p=None):
        a, b = Vector(a), Vector(b); d = b - a; o = FS.block(f"{n}_{k}", (w, w, d.length), (a + b) / 2 - (p.location if p else Vector()), W_, p or r, .03); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); return o
    at = lambda sx, sy, z: Vector((sx * (bot.x + (top.x - bot.x) * z / top.z), sy * (bot.y + (top.y - bot.y) * z / top.z), z))
    for sx in (-1, 1):
        for sy in (-1, 1): leg(f"leg{sx}{sy}", at(sx, sy, .02), at(sx, sy, top.z + .02), .135); lathe(f"{n}_cap{sx}{sy}", [(0, 0), (.095, 0), (.105, .02), (.105, .07), (0, .07)], pbr("k4_rub", "#2A2624", .7, 0), r, tuple(at(sx, sy, 0).xy) + (0,), n=28)
        leg(f"side{sx}", at(sx, -1, .62), at(sx, 1, .62), .085)
    leg("back1", at(-1, 1, .42), at(1, 1, .42), .085); B("foot", (1.38, .26, .07), (0, -.50, .84)); leg("frontbar", at(-1, -1, .79), at(1, -1, .79), .09)
    B("seat", (1.48, .96, .13), (0, 0, seat - .115)); B("cush", (1.24, .80, .09), (0, -.02, seat - .040), RED, r, .04)
    for sx in (-1, 1): p = leg(f"post{sx}", (sx * .62, .40, seat - .10), (sx * .62, .52, seat + 1.02), .12); h = empty(f"{n}_fold{sx}", (sx * .80, 0, seat - .06), r); leg(f"armp{sx}", (sx * .80, -.32, seat - .08), (sx * .80, -.34, seat + TRAY - .11), .09, h); leg(f"arm{sx}", (sx * .80, -.44, seat + TRAY - .08), (sx * .80, .47, seat + TRAY - .08), .105, h)
    q = B("pad", (1.10, .09, .74), (0, .405, seat + .46), RED, r, .04); q.rotation_euler = (rad(-6), 0, 0); q = B("backb", (1.16, .06, .80), (0, .475, seat + .47)); q.rotation_euler = (rad(-6), 0, 0); B("rail", (1.40, .14, .17), (0, .53, seat + 1.05), W_, r, .05)
    t = empty(f"{n}_tray", (0, -.67, seat + TRAY), r); _tray(f"{n}_traym", .82, .335, .16, CR, t)
    lathe(f"{n}_bowl", [(0, .0), (.13, .0), (.20, .09), (.215, .13), (.19, .13), (.175, .09), (0, .035)], pbr("k4_bowl", "#4FA7C4", .35, .3), t, (-.42, -.02, .0545), n=40); return r


def tray_of(ch): return next(c for c in ch.children if c.name.startswith(ch.name.replace("_root", "")) and "_tray" in c.name and c.type == "EMPTY")


def open_chair(ch, on=True):
    """ready for the scoop: tray unhooked and hanging low between the front legs (its bowl is cleared away), both armrests folded down beside the seat. Do it before the shot starts"""
    t = tray_of(ch); z = ch["seat"]; t.location = (0, -.80, z - .55) if on else (0, -.67, z + TRAY); t.rotation_euler = (rad(90 if on else 0), 0, 0)
    for o in ch.children_recursive:
        if o.name.endswith("_bowl"): o.hide_render = on
        elif "_fold" in o.name: o.rotation_euler = (0, rad(166 * (1 if o.location.x > 0 else -1)) if on else 0, 0)
    A.upd()


def sit_baby(b, ch):
    """parents the baby to the chair, so shaking or walking the chair carries it along"""
    k = b.root.scale.x; b._legdeg = 80; limbs(b, 8, 0, 80, 5); b.root.parent = ch; b.root.matrix_parent_inverse = Matrix(); b.root.rotation_euler = (0, 0, 0); b.root.location = (0, .04, 0); A.upd(); inv = ch.matrix_world.inverted()
    lo = min((inv @ (o.matrix_world @ v.co)).z for o in A.meshes([b.hips]) if any(q in o.name for q in ("_legm", "_pelvis")) for v in o.data.vertices); b.root.location.z = ch["seat"] - lo + .002; A.upd(); return b


def carry_free(b):
    mw = b.root.matrix_world.copy(); b.root.parent = None; b.root.matrix_parent_inverse = Matrix(); b.root.matrix_world = mw; b._legdeg = 0; A.upd(); return b


def lifted_shoulders(f, free=(30, 58)):
    """For arms held straight out. The kit's sleeve top is a slanted cap that stays on the torso; lifted forward it sticks out behind the shoulder as a spike. Here the lifted sleeve turns into a plain square block
    (shape key "lifted") that ends inside the body's depth, level with the shoulder. Only this figure in this scene and only above free[0] degrees of lift: every other pose looks as before"""
    a0, a1 = rad(free[0]), rad(free[1])
    for s, sx in (("L", -1), ("R", 1)):
        for o in f.arms[s].children:
            if o.type != "MESH" or "cap" not in o.modifiers or (o.data.shape_keys and "lifted" in o.data.shape_keys.key_blocks): continue
            if not o.data.shape_keys: o.shape_key_add(name="Basis", from_mix=False)
            q = o.shape_key_add(name="lifted", from_mix=False); q.slider_max = 1; V = o.data.vertices; hx = max(abs(V[i].co.x) for i in range(4, 8)); hy = max(abs(V[i].co.y) for i in range(4, 8)); pz = f.arms[s].location.z
            for i in range(4): x, y = V[i].co.x * sx, V[i].co.y; q.data[i].co = (sx * (hx if x > 0 else -hx - .05), hy if y > 0 else -min(hy, f.th - pz + .03), min(hy * .84, f.S["Dt"] / 2 - .13))
            for own, path, ex in ((o.modifiers["cap"], "strength", f"max(0, min(1, ({a1:.4f} - a)/{a1 - a0:.4f}))"), (q, "value", f"max(0, min(1, (a - {a0:.4f})/{a1 - a0:.4f}))")):
                own.driver_remove(path); d = own.driver_add(path).driver; v = d.variables.new(); v.name = "a"; v.type = "ROTATION_DIFF"; v.targets[0].id = f.torso; v.targets[1].id = f.arms[s]; d.expression = ex
    A.upd()


OUT = .07      # how far the hand is pushed forward out of the cuff, torso units
def hands_out(f, on=True):
    """hands a little further out of the sleeves, so no corner comes through a cuff; hands_out(f, False) afterwards"""
    for s in "LR": f.props["hand" + s].location.z = -f.L2 - (OUT if on else 0)
    A.upd()


POLE = (0, .0, -1)
def _clasp(f, b, x, y, z, bend=9):
    """both palms close on the toy from the sides; x = half its width, y, z in the body's coordinates -> (touching width, body solid)"""
    body = A.Solid(body_objs(b)); lo, hi = 0., .55
    def go(d, s): A.arm(f, s, (x + d, y(x + d) if callable(y) else y, z), (0, -1, 0), (1, 0, 0), POLE, "slab", free=False, bend=bend); return body.depth(A.hand_pts(f, s))[0]
    for _ in range(9): mid = (lo + hi) / 2; lo, hi = (mid, hi) if go(mid, "R") > .003 else (lo, mid)
    [go(hi, s) for s in "RL"]; return hi, body


def hold_out(f, b, facing="out", height=.86, tip=.95, lean=0, face="baby_scream"):
    """f holds the toy with both hands, arms straight out, fingertips on its hips, below its raised arms. facing out = the baby looks the way f looks, in = back at f (as after the scoop).
    tip = how far along the hand the baby's middle sits, lean = body bent forward (+) or back. Returns measured numbers: air = chest to the baby's back, elbow = bend in degrees, sunk = hands inside the baby (all of it)"""
    carry_free(b); A.zero(f); f.torso.rotation_euler.x = rad(lean); lifted_shoulders(f); hands_out(f); m = A.M(f); k = f.root.scale.x; kb = b.root.scale.x; scream(b, 150, 0); face and b.show(face); hw = b.K["torso"][1][1] * CK.K * kb / 2 / k; yaw = f.torso.matrix_world.to_euler().z + (math.pi if facing == "in" else 0); z = m.sz * height
    fwd = lambda x: math.sqrt((.997 * m.L) ** 2 - (m.px - x) ** 2 - (m.sz - z) ** 2)      # the farthest the wrist gets at this width: a straight arm
    x = hw + .20 * m.w
    for low in (.24, .12, 0., -.12, -.24, -.36):
        b.root.rotation_euler = (0, 0, yaw); b.root.location = A.W(f, (0, -(fwd(x) + OUT + tip * m.w), z)) - Vector((0, 0, (b.hips_z + b.th * low) * kb)); A.upd(); every = A.Solid(A.meshes(b)); _, body = _clasp(f, b, hw, lambda q: -fwd(q), z); sunk = max(every.depth(A.hand_pts(f, s))[0] for s in "RL")
        if sunk < .005: break
    inv = f.torso.matrix_world.inverted(); back = max((inv @ Vector(p)).y for p in every_pts(b)); A.look_at(f, b, body_=0)
    return dict(air=round((-m.fr - back) * k, 3), elbow=round(max(math.degrees(-f.elbows[s].rotation_euler.x) for s in "RL"), 1), sunk=round(sunk, 4), gap=round(max(body.gap(A.hand_pts(f, s)) for s in "RL"), 3), low=low)


# ---------------------------------------------------------------- Leo, Mom, Grandpa: poses for the approved figures (their models are not touched)
def leg(f, s, hip=0., knee=0.):
    """one leg: hip = degrees forward (- = back), knee = degrees the shin folds back"""
    f.use_knees(True); f.legs[s].rotation_euler = (rad(-hip), 0, 0); f.legs[s].location.z = -.12 - .16 * min(1, max(0, hip) / 62); f.knees[s].rotation_euler = (rad(knee), 0, 0); A.upd()
def legs_home(f): [leg(f, s) for s in "LR"]; f.root.rotation_euler.x = 0; hands_out(f, False)
def shoe_pts(f, s): return [p for o in f.knees[s].children_recursive if o.type == "MESH" and "_shoe" in o.name and not o.hide_render for p in A._co(o)[0].tolist()]


REACH, GRIP, LIFTED = 0., 1., 2.
def scoop(f, b, ch, t=GRIP, up=.92, lean=22, check=True):
    """takes the toy out of the open chair; t = REACH 0 (open hands wide and above) .. GRIP 1 (palms on its sides, under its arms) .. LIFTED 2 (straight up, Leo nearly upright). Any t in between is a valid frame, the feet never move.
    Goes on into hold_out(f, b, "in"). Returns depths (0 = free): hands and arms in the chair, toy in the chair, hands in the toy"""
    open_chair(ch); g = ch.matrix_world.to_euler().z; k = f.root.scale.x; kb = b.root.scale.x; n = Vector((math.sin(g), -math.cos(g), 0)); sm = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x)))
    A.zero(f); lifted_shoulders(f); hands_out(f); f.root.rotation_euler = (0, 0, g + math.pi); m = A.M(f); hw = b.K["torso"][1][1] * CK.K * kb / 2 / k
    def toy(u): sit_baby(b, ch); scream(b, 168, 80 * (1 - sm(u * 1.6))); b.root.location.z += up * u; A.upd()
    def wrist(): return b.root.matrix_world @ Vector((0, 0, b.hips_z + b.th * GRAB)) + n * GOUT * m.w * k
    toy(0); w = wrist(); f.torso.rotation_euler.x = rad(lean); lo, hi = .8, 4.
    def far(d): f.root.location = (*(w + n * d).xy, ch.matrix_world.translation.z); A.upd(); q = f.torso.matrix_world.inverted() @ w; return (Vector((hw + .2 * m.w, q.y, q.z)) - Vector((m.px, 0, m.sz))).length
    for _ in range(14): c = (lo + hi) / 2; lo, hi = (lo, c) if far(c) > .97 * m.L else (c, hi)
    far(lo); close, u = sm((t - .45) / .55), sm(t - 1); f.torso.rotation_euler.x = rad(lean + (4 - lean) * u + (6 - lean) * (1 - sm(t / .8))); toy(u); w = wrist(); q = f.torso.matrix_world.inverted() @ (w + Vector((0, 0, RISE)) * (1 - sm(t / .8))); z0 = f.torso.matrix_world.to_3x3().inverted()
    fw = z0 @ (-n); upv = z0 @ Vector((0, 0, 1)); body = A.Solid(body_objs(b)); lo, hi = 0., .55
    def go(d, s): A.arm(f, s, (hw + d, q.y, q.z), tuple(fw), (1, 0, 0), POLE, "slab", free=False, bend=70); return body.depth(A.hand_pts(f, s))[0]
    for _ in range(9): mid = (lo + hi) / 2; lo, hi = (mid, hi) if go(mid, "R") > .003 else (lo, mid)
    [go(hi + .62 * (1 - close), s) for s in "RL"]; A.look_at(f, b, body_=0, down=24)
    if not check: return {}
    mine = set(A.meshes(b)); ob = [o for o in A.meshes(ch) if o not in mine and not o.hide_render]; chair = A.Solid(ob); toy_ = A.Solid(A.meshes(b)); P = np.concatenate([np.concatenate([A.hand_pts(f, s), A.fore_pts(f, s, .0), A._co(A.arm_mesh(f, s))[0]]) for s in "RL"]); H_ = np.concatenate([A.hand_pts(f, s) for s in "RL"]); Lg = np.array([p for o in A.meshes(f) if "_kleg" in o.name or "_shoe" in o.name or "_legm" in o.name or "_torso_m" in o.name for p in A._co(o)[0].tolist()])
    return dict(arms_chair=round(chair.depth(P)[0], 4), clear=round(chair.gap(P), 3), body_chair=round(chair.depth(Lg)[0], 4), in_toy=round(toy_.depth(P)[0], 4), toy_gap=round(body.gap(H_), 3), toy_chair=round(chair.depth(np.array(every_pts(b)))[0], 3), elbow=round(max(math.degrees(-f.elbows[s].rotation_euler.x) for s in "RL"), 1))
GRAB, GOUT, RISE = .40, .90, 1.35      # where the palms sit: height on the toy's body, how far the wrist stays in front of its middle (hand widths)


def door_kick(f, b, t=1.0, side="R", facing="out"):
    """walks up holding the toy and opens the door with one foot, face calm. t 0 = knee drawn up, 1 = sole flat on the door -> dict with "sole", the world point that touches the door"""
    r = hold_out(f, b, facing, lean=-10 * t); leg(f, other(side)); leg(f, side, 88 - 2 * t, 78 * (1 - t)); P = np.array(shoe_pts(f, side)); fw = np.array(f.root.matrix_world.to_3x3() @ Vector((0, -1, 0))); d = P @ fw; r["sole"] = tuple(round(float(v), 3) for v in P[d > d.max() - .03].mean(0)); return r
def other(s): return "L" if s == "R" else "R"


def punt(f, b, phase="contact", side="R"):
    """the punt, four key poses in one place: "ready" (held out) "drop" (hands open, toy in the air, leg back) "contact" (foot under its padded seat) "follow" (leg high, toy gone). It stays stiff and keeps screaming"""
    r = hold_out(f, b, "out"); m = A.M(f); k = f.root.scale.x; o = other(side); c0 = b.root.location.copy(); fw = (f.root.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    if phase == "ready": legs_home(f); hands_out(f); return r
    hip, kn, ln = dict(drop=(-34, 46, 8), contact=(62, 4, -10), follow=(112, 0, -20))[phase]; f.torso.rotation_euler = (rad(ln), 0, 0); f.head.rotation_euler = (0, 0, 0); leg(f, o, 0, 0); leg(f, side, hip, kn); W3 = lambda s, p, d, up=(0, .1, 1): A.arm(f, s, p, d, up, (.5, .2, -1), "flat")
    if phase == "drop": [W3(s, (m.px + .42 * m.L, -(m.fr + .74 * m.L), m.sz + .30 * m.L), (.35, -1, .45), (1, 0, .2)) for s in "RL"]
    else: W3(side, (m.px + .42 * m.L, .62 * m.L, m.sz - .52 * m.L), (.45, .7, -.6)); W3(o, (m.px + .40 * m.L, -(.70 * m.L), m.sz - (.34 if phase == "contact" else .30) * m.L), (.5, -.8, -.1))
    limbs(b, 118, 0, 0, 38); b.show("baby_scream"); b.root.rotation_euler = (0, 0, f.root.rotation_euler.z)
    if phase == "drop": b.root.location = c0 - Vector((0, 0, 1.18)); A.upd(); A.look_at(f, b, body_=0); r["hands_free"] = round(min(A.Solid(A.meshes(b)).gap(np.concatenate([A.hand_pts(f, s), A.fore_pts(f, s)])) for s in "RL"), 3)
    elif phase == "contact":
        P = np.array(shoe_pts(f, side)); shoe = A.Solid([q for q in f.knees[side].children_recursive if q.type == "MESH" and "_shoe" in q.name and not q.hide_render]); d = (fw * .72 + Vector((0, 0, .70))).normalized(); base = Vector(P.mean(0)) - Vector((0, 0, (b.hips_z - .2) * b.root.scale.x)); lo, hi = 0., 2.4
        for _ in range(11):
            c = (lo + hi) / 2; b.root.location = base + d * c; A.upd(); lo, hi = (c, hi) if shoe.depth(np.array(every_pts(b)))[0] > .004 else (lo, c)
        b.root.location = base + d * hi; A.upd(); r["foot_gap"] = round(shoe.gap(np.array(every_pts(b))), 3); A.look_at(f, b, body_=0)
    else: fly(b, tuple(f.root.location + fw * 3.4 + Vector((0, 0, 6.2)) * k), (-24, 18, math.degrees(f.root.rotation_euler.z))); A.look_at(f, b, body_=0, up=26)
    return r


def lean_out(f, edge, side="R", target=None, tilt=38, hide=-.14, stretch=.95):
    """somebody leaning out from behind a door post and pointing. The whole body tips as one piece, so shirt and trousers stay closed; hips and legs stay behind the post, only head, shoulder and arm show.
    edge = world point on the post's visible edge at the floor, side = "R": out to the right in the picture when they face the camera, tilt = degrees, hide = how far the hip stays behind the edge, target = whom the finger means (to the side of the body: then the finger is seen in profile)"""
    q = 1 if side == "R" else -1; A.zero(f); yaw = f.root.rotation_euler.z; t = rad(tilt); hipw = f.S["torso"][0][1] * FB.K / 2 * f.root.scale.x; f.root.rotation_euler = (0, q * t, yaw); hz = (f.hips_z + .30) * f.root.scale.x
    x = -(hipw * math.cos(t) + hz * math.sin(t) + hide); f.root.location = Vector(edge) + Matrix.Rotation(yaw, 3, "Z") @ Vector((q * x, .95, hipw * math.sin(t) * .5)); A.upd(); f.head.rotation_euler = (0, rad(-q * tilt * .55), 0); A.upd()
    s = A.POSES["point"](f, A.M(f), side=side, target=target, stretch=stretch, cross=True); A.upd(); return s


def hands_up(f, table=None):
    """"how is that MY problem?!": both C hands thrown up beside the head, palms to the front, body leaning back"""
    f.torso.rotation_euler = (rad(-5), 0, 0); f.head.rotation_euler = (rad(3), rad(4), 0); A.upd(); m = A.M(f); [A.arm(f, s, (m.px + .34 * m.L, -(m.fr + .22 * m.L), m.sz + .30 * m.L), (.32, -.10, 1), (0, 1, .1), (.8, .2, -1), "mitt") for s in "RL"]; A.upd()


def read_up(f, book, table, dist=.80, tip=16, open_=.13, hunch=5):
    """reads with the book standing on the table: AP PHYSICS on the cover faces the viewer, right way up. One palm at each outer edge"""
    f.torso.rotation_euler = (rad(hunch), 0, 0); f.head.rotation_euler = (0, 0, 0); A.upd(); m = A.M(f); z = A.table_z(table); yaw = f.root.matrix_world.to_euler().z; book_shut(book, open_); k = book.scale.x
    R0 = Matrix.Rotation(yaw + math.pi, 3, "Z") @ Matrix.Rotation(rad(90 - tip), 3, "X") @ Matrix.Rotation(rad(-90 * open_), 3, "Y"); book.rotation_mode = "XYZ"; book.rotation_euler = R0.to_euler("XYZ"); p = A.W(f, (0, -(m.fr + dist * m.L), 0)); book.location = (p.x, p.y, 0); A.upd()
    C = np.concatenate([A._co(o)[0] for o in A.meshes(book)]); book.location.z = z + .003 - C[:, 2].min(); A.upd(); C = np.concatenate([A._co(o)[0] for o in A.meshes(book)]); I = np.array(f.torso.matrix_world.inverted()); C = C @ I[:3, :3].T + I[:3, 3]; solid = A.Solid(A.meshes(book)); out = {}
    for s, q in (("R", 1), ("L", -1)):
        lo, hi = 0., 1.2; e = C[C[:, 0] * q > (C[:, 0] * q).max() - .08].mean(0)
        def go(d): A.arm(f, s, (e[0] * q - .3 + d, e[1] + .52 * m.w, e[2] - .02), (-.10, -1, .05), (1, 0, .1), (.7, .2, -.8), "slab", free=False, bend=70); return solid.depth(A.hand_pts(f, s))[0]
        for _ in range(10): c = (lo + hi) / 2; lo, hi = (c, hi) if go(c) > .003 else (lo, c)
        go(hi); out[s] = (round(solid.gap(A.hand_pts(f, s)), 3), round(float(A.hand_pts(f, s)[:, 2].min()) - z, 3))
    A.look_at(f, book, body_=0, down=9); return out


def tea_slide(f, cup, table, to=None, t=1.0, start=None, side="R", lean=12, rest=True):
    """Grandpa's cup over the table: start -> to (world points on the table), t 0..1; his palm stays behind the cup, the other hand rests on the table. gap = palm to cup (0 = touching); more than .03: "to" is too far away for his arm"""
    if start is not None: cup.location = Vector(start).lerp(Vector(to), t * t * (3 - 2 * t))
    A.upd(); z = A.table_z(table); f.torso.rotation_euler = (rad(6 + lean * t), 0, 0); f.head.rotation_euler = (0, 0, 0); A.upd(); m = A.M(f); S = A._solids(f)[1:]; o = other(side)
    if not rest: A.hang(f, m, o)
    else: A.rest_on(f, o, (m.half * 1.25, -(m.fr + .60 * m.L), 0), z, (-.20, -1, 0))
    C = np.concatenate([A._co(q)[0] for q in A.meshes(cup)]); solid = A.Solid(A.meshes(cup)); c = Vector(((C.min(0) + C.max(0)) / 2).tolist()); fw = (f.root.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized(); lo, hi = 0., 1.4; inv = f.torso.matrix_world.inverted(); q = 1 if side == "R" else -1
    lift = [.36]; near = max(0, min(1, (2.15 + (inv @ c).y / 1.) / .55 + 0.))      # cup close to his chest: the hand comes in from the side
    def go(d):
        w = c - fw * d; w.z = z + lift[0]; p = inv @ w; A.arm(f, side, (p.x * q + .42 + .34 * near, p.y, p.z), (-.75 - .25 * near, -.66 + .52 * near, -.22), (0, -.2, 1), (1, .1, .1), "slab", free=False, bend=80); return solid.depth(A.hand_pts(f, side))[0]
    for _ in range(3):
        lo, hi = 0., 1.6
        for _ in range(10): mid = (lo + hi) / 2; lo, hi = (mid, hi) if go(mid) > .003 else (lo, mid)
        go(hi); lift[0] += z + .004 - min(A.hand_pts(f, side)[:, 2].min(), A.fore_pts(f, side, .55)[:, 2].min())
    go(hi); A.look_at(f, cup, body_=0); return dict(gap=round(solid.gap(A.hand_pts(f, side)), 3), sunk=round(solid.depth(A.hand_pts(f, side))[0], 4), over_table=round(float(A.hand_pts(f, side)[:, 2].min()) - z, 3))


def study(f, book, table, dist=.70, hunch=7):
    """reads the open book: it lies in front of the figure, one hand flat at each outer edge"""
    f.torso.rotation_euler = (rad(hunch), 0, 0); f.head.rotation_euler = (0, 0, 0); A.upd(); m = A.M(f); z = A.table_z(table); yaw = f.root.matrix_world.to_euler().z; p = A.W(f, (0, -(m.fr + dist * m.L), 0)); book.location = (p.x, p.y, z + .002); book.rotation_euler = (0, 0, yaw + math.pi); A.upd()
    half = (book["w"] + .08) * book.scale.x / f.root.scale.x; [A.rest_on(f, s, (half + .40 * m.w, -(m.fr + (dist - .22) * m.L), 0), z, (-.12, -1, 0)) for s in "RL"]; A.look_at(f, book, body_=0, down=16); return dict(sunk=round(max(A.Solid(A.meshes(book)).depth(A.hand_pts(f, s))[0] for s in "RL"), 3))


def close_book(f, book, table, t, dist=.70, hunch=7):
    """slowly closes it: his hand on the turning side rides on the moving cover, t 0 open .. 1 shut"""
    study(f, book, table, dist, hunch); book_shut(book, t); inv = f.torso.matrix_world.inverted(); p = inv @ book_edge(book, .5, .86 - .50 * max(0, t - .4) / .6); s = "R" if (inv @ book.matrix_world.translation).x < (inv @ (book.matrix_world @ Vector((-1, 0, 0)))).x else "L"; q = 1 if s == "R" else -1; m = A.M(f); solid = A.Solid(A.meshes(book)); an = math.pi * t
    n = Vector((-math.sin(an) * q * -1, 0, math.cos(an) * -1 if t > .5 else math.cos(an))); out = Vector((math.sin(an) * .9 + (.25 if t < .3 else 0), 0, max(0, -math.cos(an)) + .15)); lo, hi = 0., .9
    def go(d): A.arm(f, s, (p.x * q + out.x * d, p.y + .42 * m.w, p.z + out.z * d), (-.15, -1, 0), (.9 * math.sin(an) + .05, 0, max(0, -math.cos(an)) + .1), (.6 + .5 * t, .3 - .2 * t, -.7 + 1.0 * t), "flat", free=False); return solid.depth(A.hand_pts(f, s))[0]
    for _ in range(9): c = (lo + hi) / 2; lo, hi = (c, hi) if go(c) > .004 else (lo, c)
    go(hi); A.look_at(f, book, body_=0, down=16); return dict(side=s, gap=round(solid.gap(A.hand_pts(f, s)), 3), sunk=round(solid.depth(A.hand_pts(f, s))[0], 3))


def nod(f, t):
    """slow proud nod: t 0..1 = one nod down and up; chin low at .45"""
    f.head.rotation_euler.x = rad(17 * math.sin(math.pi * min(1, max(0, t)) ** .87) - 3); A.upd()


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


# ---------------------------------------------------------------- Leo's AP Physics textbook: own pages, no publisher, no copied cover
def _phys(kind, W=1000, H=1300):
    p = f"{TEX}/phys_{kind}_{VER}.png"
    if os.path.exists(p): return p
    S = 2; w, h = W * S, H * S; F_ = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("cambriab.ttf" if b else "cambria.ttc"), int(s * S)); blue, ink, red, grey = (32, 74, 140), (38, 36, 40), (196, 58, 40), (176, 172, 164); im = Image.new("RGB", (w, h), (247, 243, 230)); d = ImageDraw.Draw(im); T = lambda x, y, t, s, c=ink, b=False, a="ls": d.text((x * S, y * S), t, c, F_(s, b), a)
    L = lambda P, c, t: d.line([(x * S, y * S) for x, y in P], c, int(t * S), joint="curve")
    def arrow(a, b, c, t=5): L([a, b], c, t); q = math.atan2(b[1] - a[1], b[0] - a[0]); d.polygon([((b[0] + r_ * math.cos(q + o)) * S, (b[1] + r_ * math.sin(q + o)) * S) for r_, o in ((14, 0), (15, 2.5), (15, -2.5))], c)
    def dots(f, n, c, r=5): [d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), c) for x, y in (f(i / n) for i in range(n + 1))]
    arc = lambda x0, y0, R, hh: (lambda t: (x0 + R * t, y0 - 4 * hh * t * (1 - t)))
    def box(y, t, q): T(90, y, t, 44, blue, True); d.rounded_rectangle([90 * S, (y + 18) * S, (W - 90) * S, (y + 112) * S], 14 * S, (228, 236, 246), (150, 176, 214), 3 * S); T(W / 2, y + 66, q, 50, ink, False, "mm")
    if kind == "left":
        d.rectangle([0, 0, w, 150 * S], blue); T(90, 104, "Projectile Motion", 74, (255, 255, 255), True); g = 560; L([(90, g), (W - 70, g)], ink, 5); f = arc(130, g, 700, 290); dots(f, 22, red, 6); arrow((130, g), (300, g - 282), blue, 7); arrow((130, g), (300, g), (60, 130, 80), 6); arrow((300, g), (300, g - 200), (60, 130, 80), 6); d.arc([(130 - 80) * S, (g - 80) * S, (130 + 80) * S, (g + 80) * S], 301, 360, ink, 4 * S); T(222, g - 26, "θ", 46); T(150, g - 172, "v₀", 48, blue, True)
        x, y = f(.5); arrow((x, y), (x + 150, y), blue, 6); L([(x, y + 14), (x, g)], grey, 4); T(x + 14, (y + g) / 2 + 10, "h", 48, ink, True); T(480, g + 58, "R", 48, ink, True); arrow((470, g + 42), (132, g + 42), grey, 4); arrow((520, g + 42), (828, g + 42), grey, 4)
        box(700, "Horizontal", "x = v₀ cos θ · t"); box(880, "Vertical", "y = v₀ sin θ · t – ½ g t²"); box(1060, "Range", "R = v₀² sin 2θ / g")
    elif kind == "right":
        T(90, 110, "Which angle flies farthest?", 60, blue, True); g = 560; L([(100, g), (W - 80, g)], ink, 5); L([(100, g), (100, 180)], ink, 5); V2 = 760
        for a_, c in ((30, (60, 130, 80)), (45, red), (60, blue)): R = V2 * math.sin(rad(2 * a_)); hh = V2 * math.sin(rad(a_)) ** 2 / 2; f = arc(100, g, R, hh); L([f(i / 60) for i in range(61)], c, 7); x, y = f(.5); T(x, y - 14, f"{a_}°", 42, c, True, "ms")
        T(90, 690, "Try it", 54, blue, True)
        for i, q in enumerate(("1.  A ball leaves the ground at 20 m/s", "     and 45°. How far does it fly?", "2.  How long is it in the air?", "3.  Which two angles land at the", "     same place? Show why.")): T(90, 762 + 64 * i, q, 42)
        for i, k in enumerate((1, .95, .98, .55)): d.rectangle([90 * S, (1100 + 32 * i) * S, (90 + 820 * k) * S, (1110 + 32 * i) * S], grey)
    else:
        im.paste((28, 58, 92), (0, 0, w, h)); d = ImageDraw.Draw(im); f = arc(110, 1080, 720, 560); dots(f, 18, (242, 185, 59), 11); L([(80, 1080), (W - 80, 1080)], (240, 234, 220), 8); arrow((110, 1080), (250, 860), (240, 234, 220), 10); T(W / 2, 220, "AP", 150, (246, 240, 224), True, "mm"); T(W / 2, 365, "PHYSICS", 150, (246, 240, 224), True, "mm")
    im = im.resize((W, H), Image.LANCZOS); im.save(p); return p


def physics_book(name="PHYS", loc=(0, 0, 0), rot=0, shut=0.0, s=.95):
    """thick school book that really closes. Lies on loc, reader on the -Y side (turn it 180 in front of somebody who faces -Y). book_shut(b, t) 0 open .. 1 closed, cover up"""
    n = name; r = empty(f"{n}_root", loc); r.rotation_euler = (0, 0, rad(rot)); r.scale = (s,) * 3; w, h, th, cv, gp = 1.0, 1.30, .085, .024, .012; r["w"], r["h"], r["th"] = w, h, th + cv; C = pbr("k4_book", "#1C3A5C", .55, .08, bump=.06); E_ = K.pmat("kit_pages", "#E9E0C8", .9, 0, bump=.1); N = 26
    hz = cv + th + .004; hg = empty(f"{n}_hinge", (0, 0, hz), r); zt = lambda u: th * (1 - .62 * math.exp(-u * 13) - .05 * u)      # page surface: dips into the gutter
    def half(tag, par, flip):
        """flip: written in the closed position, lying upside down on the other half, seen from the hinge"""
        z = (lambda v: hz - v) if flip else (lambda v: v); FS.block(f"{n}_cov{tag}", (w + .05, h + .08, cv), (gp + (w + .05) / 2, 0, z(cv / 2)), C, par, .009); V, U = [], []; m = N + 1
        for y in (0, 1):
            for i in range(m): u = i / N; V.append((gp + u * w, (y - .5) * h, z(cv + zt(u)))); U.append((1 - u if flip else u, y))
        V += [(a, b, z(cv - .002)) for a, b, _ in V]; b = 2 * m; F = [(i, i + 1, i + 1 + m, i + m) for i in range(N)] + [(i + b, i + 1 + b, i + 1, i) for i in range(N)] + [(i + m, i + 1 + m, i + 1 + m + b, i + m + b) for i in range(N)] + [(0, m, m + b, b), (N + m, N, N + b, N + m + b)]; F = [q[::-1] for q in F] if flip else F
        o = FB.mesh(f"{n}_pages{tag}", V, F, [K.pic(_phys("left" if flip else "right"), 0, .7), E_], par, uvs=[U[i % b] for i in range(2 * b)], fm=lambda p: 0 if p.index < N else 1); return o
    half("R", r, False); half("L", hg, True); cvz = hz + .003; q = [(gp + .03, -h / 2 - .01, cvz), (gp + w + .02, -h / 2 - .01, cvz), (gp + w + .02, h / 2 + .01, cvz), (gp + .03, h / 2 + .01, cvz)]; FB.mesh(f"{n}_cover", q, [(0, 1, 2, 3)], K.pic(_phys("cover"), 0, .55), hg, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False)
    FS.block(f"{n}_spine", (2 * hz, h + .076, .018), (0, 0, 0), C, r, .007); book_shut(r, shut); return r


def book_shut(b, t):
    """0 = open .. 1 = shut; the spine is the bridge between the two covers and grows while the book closes"""
    n = b.name.replace("_root", ""); hz = bpy.data.objects[f"{n}_hinge"].location.z; bpy.data.objects[f"{n}_hinge"].rotation_euler = (0, rad(-180 * (1 - t)), 0); q = bpy.data.objects[f"{n}_spine"]; a = math.pi * t
    q.location = (-hz * math.sin(a) / 2, 0, hz * (1 - math.cos(a)) / 2 + .0095 * (1 - t)); q.rotation_euler = (0, a / 2, 0); q.scale.x = max(.05, math.sin(a / 2)); b["shut"] = t; A.upd()
def book_edge(b, k=.5, u=.86):
    """world point at the free edge of the moving half (for the hand that closes it)"""
    n = b.name.replace("_root", ""); return bpy.data.objects[f"{n}_hinge"].matrix_world @ Vector((b["w"] * u, b["h"] * (k - .5), bpy.data.objects[f"{n}_hinge"].location.z + .01))
