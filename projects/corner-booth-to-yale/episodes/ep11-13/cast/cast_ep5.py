"""cast_ep5.py - the figures of Episode 5 "County Booth Four", on top of the Episode 4 cast (cast_ep4 = C4, unchanged). Nothing of the kit is edited; importing this only ADDS people, moods, props and poses.
  import cast_ep5 as C5
  big, cop = C5.make("cellmate"), C5.make("cop");  leo = C5.make("leo")       every name of cast_ep4 / cast_kit works too
  f.show("menacing" | "confused" | "terrified" | "exhausted" | "flat_stare" | "giving_up" | "unhinged" | "braced" | "stunned" | any mood, viseme="AH")
  C5.knuckles(big, t)  C5.tower(big, leo)  C5.scoot(big, a, b, t, leo)  C5.bars(big, left, right)
  C5.slide_flat(cop, photo, desk, a, b, t)  C5.cop_phone(cop)  C5.unlock(cop, leo, cuffs, t)
  c = C5.cuffs(leo); C5.cuffed(leo, c)  C5.hold_board(leo, board, c)  C5.shove_cards(leo, big)  C5.brace(leo)  C5.dazed(leo)  C5.dap(leo, mom, "raise"|"clasp")
  C5.proud_behind(mom, "grandpa", t=..)          who = any name or finished figure
Front of every figure is -Y at rot 0. The kit's side "R" is the one at +X = right in the PICTURE when somebody faces the camera, so it is that person's own LEFT hand; side "L" is their own right hand.
 All poses are key poses: key them with act_kit.key / snap / blend. Whoever moves a cuffed figure calls chain_fit(c) in every frame."""
import hashlib, math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
import bpy, numpy as np
from mathutils import Vector, Matrix
if "cast_ep4" not in sys.modules and H not in sys.path: sys.path.append(H)
import cast_ep4 as C4
from cast_ep4 import CK, CF, FB, FS, K, A, FP, BK, loft, lathe, tube, pbr, empty, rad
from PIL import Image, ImageDraw, ImageFont
TEX = os.path.join(H, "tex"); os.makedirs(TEX, exist_ok=True); U = FB.K
VER = hashlib.md5(open(__file__, "rb").read()).hexdigest()[:6]
other = C4.other

# ================================================================ people
CK.BODY["brute5"] = dict(hips=1.60, torso=[(0, 176), (70, 188), (178, 214)], tz=178, Dt=1.0, aw=.86, ad=.98, L=(.82, .78), bv=.10, hs=(1.20, 1.14, 1.16), rd=(.25, .22), hk=.88, drop=.07, tp=1., soft=0)
CK.OPTIONS["body"] = tuple(CK.OPTIONS["body"]) + (("brute5",) if "brute5" not in CK.OPTIONS["body"] else ())
ORANGE, NAVY = "#C9672A", "#26375F"
PEOPLE = {
    "cellmate": dict(body="brute5", build=1.18, height=1.22, hair="bald", hair_color="auburn", skin="#CC9878", brows="thick", brow_color="#4A281A", beard="goatee", beard_color="#5A2E1E", stubble=True, outfit="scrubs", sleeves="none", color=ORANGE, under="#E9E2D4", accent="#A94F1D", bottom_color=ORANGE, shoes="#3A3532", face=dict(my=33, mw=15.5, brow_w=1.12, tat5=1)),
    "cop": dict(build=1.06, height=1.03, hair="buzz", hair_color="grey", skin="#BE8A68", brows="bar", brow_color="#5E5A58", stubble=True, beard_color="#6A625E", hat="driver", hat_color=NAVY, outfit="shirt", color=NAVY, accent=NAVY, tie="#161B2A", bottom_color="#1B2642", shoes="#17151A", face=dict(cap5=1))}
CK.PRESETS.update(PEOPLE)


def _matt(f):
    """printed face without gloss: eyes and mouth stay dark in grazing light"""
    for o in {o for v in f.faces.values() for o in v}:
        for m in o.data.materials:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b: b.inputs["Roughness"].default_value = .95; b.inputs["Coat Weight"].default_value = 0; b.inputs["Specular IOR Level"].default_value = .06
def _chin(f):
    """head a little higher and the goatee ends above the collar, so nothing sinks into the shirt when the head turns"""
    f.head.location.z += .08; A.upd(); top = max(float(A._co(o)[0][:, 2].max()) for o in f.torso.children if o.name.endswith("_torso_m"))
    for o in [o for o in f.hp.children_recursive if "_beard" in o.name]:
        P = A._co(o)[0]; hi = float(P[:, 2].max()) + .07; lo = float(P[:, 2].min()); k = (hi - top - .03) / (hi - .07 - lo); mw = o.matrix_world.copy(); o.matrix_world = Matrix.Translation((0, -.02, hi)) @ Matrix.Diagonal((1.08, 1, k, 1)) @ Matrix.Translation((0, 0, -(hi - .07))) @ mw
    A.upd()


def make(id, name=None, lite=False, exprs=None):
    """any person: the new ones, the Episode 4 ones, or leo / mom / grandpa ... from the kit (their approved models, untouched)"""
    k = str(id).lower()
    if k == "cellmate": f = C4.make(id, name, lite, exprs or ["smile", "angry"]); f.root.scale = (1.10,) * 3; _tattoos(f); _chin(f); _matt(f)
    elif k == "cop": f = C4.make(id, name, lite, exprs or ["smile", "flat"]); _uniform(f); _matt(f)
    elif k in C4.PEOPLE: f = C4.make(id, name, lite, exprs)
    else: f = CK.make(id, None, name, lite, exprs); f.show = lambda *a, **q: C4.show(f, *a, **q)
    A.upd(); return f


# ---------------------------------------------------------------- tattoos: harmless doodles, drawn here
INK = (40, 58, 74, 235)
def _doodle(kind):
    p = f"{TEX}/tat_{kind}_{VER}.png"
    if os.path.exists(p): return p
    S = 1200; im = Image.new("RGBA", (S, S), (40, 58, 74, 0)); d = ImageDraw.Draw(im); q = S / 100; X = lambda P: [(x * q, (100 - y) * q) for x, y in P]; w = int(4.2 * q)
    def line(P, c=INK, t=w): d.line(X(P), c, t, joint="curve"); [d.ellipse((x - t / 2, y - t / 2, x + t / 2, y + t / 2), c) for x, y in X(P)]
    def shape(P, fill=None): fill and d.polygon(X(P), fill); line(list(P) + [P[0]])
    ov = lambda cx, cy, a, b, n=60, t0=0, t1=360: [(cx + a * math.cos(rad(t0 + (t1 - t0) * i / n)), cy + b * math.sin(rad(t0 + (t1 - t0) * i / n))) for i in range(n + 1)]
    red, yel, blu, grn = (176, 62, 58, 215), (208, 160, 62, 205), (74, 116, 150, 190), (76, 124, 92, 200)
    if kind == "duck":      # rubber duck
        shape([(14, 40), (20, 24), (36, 14), (62, 14), (80, 26), (86, 46), (90, 60), (74, 52), (58, 52), (54, 58), (56, 72), (48, 84), (34, 86), (23, 78), (21, 66), (26, 54), (18, 48)], yel); shape([(22, 74), (6, 68), (8, 61), (22, 62)], red); d.ellipse((34 * q, 21 * q, 41 * q, 28 * q), INK); line(ov(60, 38, 14, 9, 30, 180, 350))
    elif kind == "heart":
        P = [(50 + 2.45 * 16 * math.sin(t) ** 3, 54 + 2.45 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in [2 * math.pi * i / 90 for i in range(90)]]; shape(P, red); shape([(4, 40), (96, 40), (96, 63), (4, 63)], (226, 206, 178, 255)); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", int(22 * q)); d.text((50 * q, 48.5 * q), "MOM", INK, f, "mm")
    elif kind == "cat":
        shape([(16, 40), (15, 84), (34, 72), (50, 75), (66, 72), (85, 84), (84, 40), (70, 20), (50, 14), (30, 20)], (150, 120, 96, 90)); [d.ellipse(((x - 5) * q, 45 * q, (x + 5) * q, 59 * q), INK) for x in (35, 65)]; shape([(45, 38), (55, 38), (50, 32)], red); line([(50, 32), (44, 26), (38, 29)]); line([(50, 32), (56, 26), (62, 29)]); [line([(50 + s * 22, 36 + 5 * j), (50 + s * 46, 34 + 9 * j)], INK, int(2.4 * q)) for s in (-1, 1) for j in (0, 1)]
    elif kind == "cupcake":
        shape([(24, 46), (32, 10), (68, 10), (76, 46)], blu); [line([(50 + s * 8, 12), (50 + s * 11, 44)], INK, int(2.6 * q)) for s in (-1, 1)]; shape(ov(50, 46, 34, 17, 40, 0, 180) + ov(50, 46, 34, 6, 20, 180, 360), (206, 132, 130, 205)); shape(ov(50, 62, 22, 14, 40, 0, 180) + ov(50, 62, 22, 5, 20, 180, 360), (206, 132, 130, 205)); d.ellipse((42 * q, 8 * q, 58 * q, 24 * q), red, INK, w)
    elif kind == "flower":
        line([(50, 50), (48, 28), (52, 6)]); shape([(51, 18), (70, 30), (78, 22), (66, 12)], grn); [shape(ov(50 + 19 * math.cos(rad(72 * i + 90)), 62 + 19 * math.sin(rad(72 * i + 90)), 14, 14, 40), red) for i in range(5)]; shape(ov(50, 62, 10, 10, 40), yel)
    elif kind == "boat":      # paper boat on three waves
        shape([(12, 46), (88, 46), (70, 24), (30, 24)], (214, 206, 188, 200)); shape([(50, 86), (28, 46), (72, 46)], (214, 206, 188, 200)); line([(50, 86), (50, 46)], INK, int(2.6 * q)); line([(6 + 88 * i / 60, 14 + 4 * math.sin(i * math.pi / 7.5)) for i in range(61)], blu[:3] + (235,))
    im.resize((600, 600), Image.LANCZOS).save(p); return p


def _tattoos(f):
    """ink on the flat outer and front faces of both bare arms and one on each side of the head"""
    o = A.arm_mesh(f, "R"); V = o.data.vertices; a, b = max(v.co.x for v in V[:8]), max(v.co.y for v in V[:8]); tp = max(v.co.x for v in list(V)[8:]) / a; m = lambda k: FS.imgmat(f"c5_tat_{k}", _doodle(k), .55, True, 0)
    def put(tag, kind, par, side, z, s, fore=False, y=0.0):
        w = lambda q, h: h * (1 + (tp - 1) * max(0, min(1, -q / f.L2)) if fore else 1) + .004; s_ = s / 2; q = C4.A.sx(side); C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        P = [(q * w(z + v * s_, a), y + q * u * s_, z + v * s_) for u, v in C] if tag == "out" else [(y + u * s_, -w(z + v * s_, b), z + v * s_) for u, v in C]
        t = FB.mesh(f"{f.name}_tat{tag}{side}{int(fore)}", P, [(0, 1, 2, 3)], m(kind), par, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False); t.visible_shadow = False
    put("out", "heart", f.arms["R"], "R", -.06, .64); put("out", "duck", f.arms["L"], "L", -.06, .64); put("out", "cat", f.elbows["R"], "R", -.50, .54, True); put("out", "cupcake", f.elbows["L"], "L", -.50, .54, True); put("front", "boat", f.arms["R"], "R", .02, .50); put("front", "flower", f.arms["L"], "L", .02, .50)


def _shield(r): return [(-r, r * .80), (-r * .62, r * .92), (0, r * 1.12), (r * .62, r * .92), (r, r * .80), (r * .92, -r * .10), (r * .55, -r * .72), (0, -r * 1.12), (-r * .55, -r * .72), (-r * .92, -r * .10)]
def _uniform(f):
    """plain shield badge with a star, blank name bar, belt with buckle, plain shoulder patches. No city, no department, no number"""
    n = f.name; T = f.torso; D_ = f.S["Dt"]; w = f.S["torso"][-1][1] * U * f.spec["build"]; th = f.th; G = pbr("c5_gold", "#C99A3C", .34, .3, metal=.35); GD = pbr("c5_gold2", "#8C6420", .5, .1); B_ = pbr("c5_belt", "#14120F", .45, .2); S_ = pbr("c5_silver", "#B4B7BD", .30, .2, metal=.5); y = -D_ / 2
    x, z = .245 * w, th * .795; FS.plate(f"{n}_badge", _shield(.150), y - .030, .034, G, T, .010, loc=(x, 0, z)); FS.plate(f"{n}_badge2", _shield(.112), y - .036, .010, GD, T, .003, loc=(x, 0, z)); FS.plate(f"{n}_badge3", C4._star(.080), y - .052, .020, G, T, .004, loc=(x, 0, z)); FS.plate(f"{n}_bar", [(-.15, -.035), (.15, -.035), (.15, .035), (-.15, .035)], y - .022, .026, S_, T, .008, loc=(-.245 * w, 0, z))
    w0 = f.S["torso"][0][1] * U * f.spec["build"]; loft(f"{n}_belt", [(.005, w0 + .035, D_ + .035), (.165, w0 + .035, D_ + .035)], B_, T, .10, .012, .012); FS.plate(f"{n}_buckle", [(-.13, -.075), (.13, -.075), (.13, .075), (-.13, .075)], y - .045, .034, S_, T, .012, loc=(0, 0, .085)); FS.plate(f"{n}_buckle2", [(-.085, -.040), (.085, -.040), (.085, .040), (-.085, .040)], y - .050, .010, B_, T, .003, loc=(0, 0, .085))
    for s, q in (("L", -1), ("R", 1)):
        g = empty(f"{n}_patch{s}", (q * (f.aw / 2 + .004), 0, -.10), f.arms[s]); g.rotation_euler = (0, 0, rad(90 * q)); FS.plate(f"{n}_pt{s}", _shield(.150), -.004, .014, pbr("c5_patch", "#C99A3C", .8, 0), g, .003); FS.plate(f"{n}_pu{s}", _shield(.122), -.008, .012, pbr("c5_patch2", "#31477A", .8, 0), g, .003)
    hat = next(o for o in f.hp.children_recursive if o.type == "MESH" and o.name.endswith("_H_PEAK")); A.upd(); inv = np.array(f.head.matrix_world.inverted()); P = A._co(hat)[0] @ inv[:3, :3].T + inv[:3, 3]; P = P[np.abs(P[:, 0]) < .12]; zc = 1.19; Y = lambda z: float(P[np.abs(P[:, 2] - z) < .035][:, 1].min()); y1, y0 = Y(zc + .09), Y(zc - .09)
    g = empty(f"{n}_capg", (0, (y0 + y1) / 2 + .004, zc), f.head); g.rotation_euler = (math.atan2(y0 - y1, .18), 0, 0); FS.plate(f"{n}_capb", _shield(.105), -.030, .05, G, g, .008); FS.plate(f"{n}_capc", C4._star(.058), -.046, .02, GD, g, .003)


# ================================================================ faces
NEW = dict(menacing=dict(base="angry", eye="cut", lid=.30, browup=-1.5, mouth="droop"), confused=dict(base="smirk", eye="big", gaze=(1.2, .6), browup=.6, mouth=(.16, -.55, -.5)), terrified=dict(base="worried", eye="wide", browup=4.0, mouth=(.42, .10, -2.8), sweat=1), terrified_shout=dict(base="worried", eye="wide", browup=4.5, mouth="roar", sweat=1),
           flat_stare=dict(base="flat", eye="cut", lid=.36, browup=-1.6, mouth="flat", bags=1), giving_up=dict(base="sad", eye="cut", lid=.66, gaze=(0, -2.0), browup=-1.0, mouth=(.14, -.35, -.6), bags=1),
           unhinged=dict(base="shock", eye="wide", browup=-1.0, mouth="clench"), braced=dict(base="worried", browup=-1.5, mouth="clench"), dazed=dict(base="shock", eye="wide", browup=2.5, mouth=(.34, -.6, 0)))
NEW.update(furious=dict(base="angry", eye="cut", lid=.26, browup=-2.0, mouth="droop"), huge_joy=dict(base="grin", browup=3.0, mouth="bigsmile"))
for k, v in NEW.items(): C4.MOODS[k] = v; CF.MOODS.setdefault(k, v if v["mouth"] != "roar" else dict(v, mouth=(1., .3, -.3)))
C4.LEO.update({k: (k, 0) for k in ("unhinged", "braced", "dazed", "furious", "huge_joy")})
NOBLINK = {"unhinged", "terrified_shout"}


def _drops(q, F):
    for x, y, r in ((F["ex"] + 17.5, F["ey"] + 9, 2.7), (-F["ex"] - 18.5, F["ey"] + 1, 2.1)): q.poly([(x + r * math.sin(t) * (math.sin(t / 2) ** 1.2), y + r * 1.75 * math.cos(t)) for t in [2 * math.pi * i / 30 for i in range(30)]], (150, 205, 232, 235)); q.ell(x - r * .25, y - r * .7, r * .22, r * .4, (255, 255, 255, 235))
GRIM = ("menacing", "exhausted", "flat_stare", "giving_up")
_paint4, _fam4 = C4.paint, C4.family_paint
def _arcs(q, cid, lid=0, gaze=(0, 0), *_, **__):
    F = CF.TB.FACE[cid]; e, ey = F["ex"], F["ey"]; [q.stroke([(s * e - 9, ey - 3.2), (s * e - 5.4, ey + 2.2), (s * e, ey + 4.0), (s * e + 5.4, ey + 2.2), (s * e + 9, ey - 3.2)], 3.7, BK, .1) for s in (-1, 1)]
def _happy(go, mouth=True):
    """runs a painter with the eyes squeezed to happy arcs"""
    keep = FP.eyes; FP.eyes = _arcs
    try: return go()
    finally: FP.eyes = keep
def paint(cid, ex="smile", lid=0., gaze=(0, 0), mo=None, browup=0.):
    """Episode 4 painter + sweat drops + the cellmate's little flower on the temple; "unhinged" and the shout never blink"""
    if mo and ex in GRIM + ("terrified",) and mo[0] > 0: mo = (mo[0] * .8, max(-.45, min(mo[1], -.05)), -2.6)      # tired and threatening people: talking mouth with hanging corners
    browup -= 3.5 if CF.REG.get(cid,{}).get("cap5") and ex in GRIM + ("blink",) else 0      # brows below the peak of the cap
    im = _happy(lambda: _paint4(cid, ex, 1., gaze, mo, browup)) if ex == "huge_joy" else _paint4(cid, ex, 0. if ex in NOBLINK else lid, gaze, mo, browup); F = CF.REG[cid]; q = CF.Pen0(); q.im = im
    if (C4.MOODS.get(ex) or {}).get("sweat") and ex not in ("baby_scream",): _drops(q, F)
    if F.get("tat5"):
        x, y = -F["ex"] - 21, F["ey"] - 14; c = (150, 66, 60, 215); [q.ell(x + 3.0 * math.cos(rad(72 * i + 90)), y + 3.0 * math.sin(rad(72 * i + 90)), 2.1, 2.1, c) for i in range(5)]; q.ell(x, y, 1.5, 1.5, (196, 150, 66, 235))
    return q.im
def _crushed(q, cid, lid=0, gaze=(0, 0), *_, **__):
    F = CF.TB.FACE[cid]; e, ey = F["ex"], F["ey"]; [q.stroke([(s * (e + 7.5), ey + 5.0), (s * (e - 6.0), ey - .5), (s * (e + 7.5), ey - 6.0)], 3.2, BK, .1) for s in (-1, 1)]
def family_paint(cid, ex, lid=0., gaze=(0, 0), mo=None, browup=0., old=None):
    """Leo and family: "unhinged" keeps his eyes open whatever lid is asked for, "braced" = eyes squeezed shut, teeth together"""
    if ex == "braced":
        keep = FP.eyes; FP.eyes = _crushed
        try: return _fam4(cid, ex, 1., gaze, mo, browup, old)      # lid 1: the mood painter leaves the eyes to FP.eyes
        finally: FP.eyes = keep
    if ex == "huge_joy":
        if cid != "GRANDPA": return _happy(lambda: _fam4(cid, ex, 1., gaze, None, browup, old))
        keep = FP.mouth; FP.mouth = lambda *a, **k: None
        try: im = _happy(lambda: _fam4(cid, ex, 1., gaze, (0, 0, 0), browup, old))
        finally: FP.mouth = keep
        q = CF.Pen0(); T = [-1 + i / 20 for i in range(41)]; a, y = 40., 27.; top = [(a * t, y + 11 * t * t) for t in T]; bot = [(px, py - 25 * max(0, 1 - (px / a) ** 2) ** .60) for px, py in top]; lo = min(b[1] for b in bot); q.poly(top + bot[::-1], (52, 18, 18, 255)); q.poly([b for b in bot if b[1] < lo + 9] + [(0, lo + 10.5)], (206, 88, 82, 255))
        q.poly(top[1:-1] + [(b[0], max(b[1], t[1] - 8.5)) for t, b in zip(top[1:-1], bot[1:-1])][::-1], (252, 249, 242, 255)); q.stroke(top[::2], 2.2, BK); q.stroke(bot[::2], 2.2, BK); [q.stroke([(d * (a - 1), y + 9.5), (d * (a + 4), y + 13.5)], 2.4, BK) for d in (-1, 1)]
        return Image.alpha_composite(im.convert("RGBA"), q.im.convert("RGBA").resize(im.size))
    return _fam4(cid, ex, 0. if ex in NOBLINK else lid, gaze, mo, browup, old)
C4.paint, C4.family_paint = paint, family_paint      # C4.show and the motion hook look these names up when they run
C4.VER = VER; hook = C4.hook; hook()      # call C5.hook() again if move_kit is imported later


# ================================================================ measuring
def solid(x): return A.Solid(A.meshes(x))
def pts(x, n=2500):
    P = np.concatenate([_surf(o) for o in A.meshes(x)]); return P[:: max(1, len(P) // n)]
def _surf(o):
    """vertices and face centres, so big flat blocks are tested too"""
    a, F = A._co(o); c = np.array([a[list(p)].mean(0) for p in F]) if len(F) else a[:0]; return np.concatenate([a, c])
def between(a, b):
    """two figures / props -> dict(depth = deepest overlap, gap = smallest distance)"""
    A.upd(); Sa, Sb, Pa, Pb = solid(a), solid(b), pts(a, 6000), pts(b, 6000); return dict(depth=round(max(Sa.depth(Pb)[0], Sb.depth(Pa)[0]), 3), gap=round(min(Sa.gap(Pb), Sb.gap(Pa)), 3))
def fwd(f): return (f.root.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
def _face_to(f, p): d = Vector(p) - f.root.location; f.root.rotation_euler.z = math.atan2(d.x, -d.y); A.upd()
def yaw(f): return f.root.matrix_world.to_euler().z


# ================================================================ camera, seats, faces to the camera
SEAT = dict(leo=.63, cop=.63, cellmate=.77)      # bench height at which the shoes stand on the floor with the kit's knee angle; for a bench shared by Leo and the cellmate take .77 and C5.sit
def sit(f, x, y, rot, seat=.77, table=None):
    """seats a figure and turns the legs until the shoes touch the floor -> height of the soles (0 = standing on the floor)"""
    A.place(f, dict(pos=(x, y), rot=rot, seated=True, seat=seat), table=table); sole = lambda: min(float(A._co(o)[0][:, 2].min()) for o in A.meshes(f.hips) if "shoe" in o.name or "leg" in o.name.lower() or "shin" in o.name); lo, hi = 15., 100.
    if not hasattr(f, "sit") or abs(sole()) < .02: return round(sole(), 3)
    keep = f.root.location.z
    def go(a): f.sit(a, 4, True) if hasattr(f, "use_knees") else f.sit(a); f.root.location.z = keep; A.upd(); return sole()
    if go(hi) > .01:
        for _ in range(12): c = (lo + hi) / 2; lo, hi = (c, hi) if go(c) < .004 else (lo, c)
        go(hi)
    return round(sole(), 3)


# every view: (camera), (target), height of the picture in units. (along, right, up): along = from the first figure towards the second (or the way it faces), right = the first figure's OWN right, up from the floor
VIEWS = {}
def camera(name, a, b=None):
    """camera for a pose, relative to the figures where they stand now -> dict(loc, at, lens). lens for the 36 mm sensor on the long side of an upright 9:16 picture. b None = one figure alone, along = the way it faces"""
    c, t, h = VIEWS[name]; O = Vector((*a.root.location.xy, 0)); d = (b.root.location - a.root.location) if b is not None else fwd(a); d = Vector((d.x, d.y, 0)).normalized(); r = Vector((d.y, -d.x, 0)); P = lambda v: O + d * v[0] + r * v[1] + Vector((0, 0, v[2])); c, t = P(c), P(t); return dict(loc=tuple(c), at=tuple(t), lens=36 * (c - t).length / h)
def cheat(f, cam, k=.5):
    """turns the head from where it looks now towards the camera (k = 0..1) and gives back the gaze that keeps the eyes on the old target: f.show(mood, gaze=C5.cheat(f, cam))"""
    A.upd(); cam = cam["loc"] if isinstance(cam, dict) else cam; eye = f.head.matrix_world @ Vector((0, 0, f.CH + f.hh * .5)); d = f.torso.matrix_world.to_3x3().inverted() @ (Vector(cam) - eye); y = math.atan2(d.x, -d.y); y0 = f.head.rotation_euler.z; y1 = max(-1.15, min(1.15, y0 + (y - y0) * k)); f.head.rotation_euler.z = y1; A.upd(); g = max(-2.6, min(2.6, (y0 - y1) * 5)); return (g, 0)


# ================================================================ cellmate
PALM = [(-.42, .02), (-.42, -.92), (-.34, -1.14), (-.12, -1.26), (.12, -1.26), (.14, -1.12), (-.02, -1.04), (-.08, -.88), (-.08, -.50), (.02, -.36), (.30, -.34), (.42, -.20), (.42, .02)]      # open hollow hand seen from the side: fingers down, palm to +y
STOP = [(-.26, .02), (-.26, -1.02), (-.18, -1.30), (.00, -1.32), (.07, -1.16), (.10, -.52), (.30, -.36), (.30, .02)]      # the same, fingers straight: "stay back"
def palm_hand(f, side, kind="palm"):
    """an open cupped palm without the grip slot, in this figure's own skin; called up with f.set_hand(side, "palm")"""
    if kind not in f.hands[side]:
        src = A.hand_obj(f, side); B = [v.co for v in f.hands[side]["slab"].data.vertices]; w = A.M(f).w; dx = max(v.x for v in B) - min(v.x for v in B); o = C4.FE.mitt(f"{f.name}_h{kind}{side}", w, dx, f.hands[side]["slab"].data.materials[0], src.parent, P=dict(palm=PALM, stop=STOP)[kind]); o.matrix_parent_inverse = src.matrix_parent_inverse; o.location, o.rotation_euler, o.scale = src.location, src.rotation_euler, src.scale; f.hands[side][kind] = o
    f.set_hand(side, kind); A.upd()


def knuckles(f, t=1.0, z=.70, seat=.05):
    """left fist seated in the hollow of the own right hand in front of the chest; the open hand has no grip slot. t 0 = just touching .. 1 = pressed in and rolled (the crack). -> overlap of the two hands (wanted: up to seat)"""
    A.zero(f); f.torso.rotation_euler = (rad(5), 0, 0); f.head.rotation_euler = (rad(4), 0, 0); A.upd(); palm_hand(f, "L"); m = A.M(f); w = m.w; n = Vector((.95, .28, .06)).normalized(); fw = Vector((.16, -.34, .93)); fw = (fw - n * fw.dot(n)).normalized(); C = Vector((-.28 * w - .08 * t * w, -(m.fr + .60 * m.L), m.sz * z))
    q = C + n * .08 * w - fw * .70 * w; A.arm(f, "L", tuple(_mx(q)), tuple(_mx(fw)), tuple(_mx(-n)), (1, .1, -.7), "palm", bend=80); P = A.Solid([A.hand_obj(f, "L")]); lo, hi = -.4, 1.4; roll = rad(22 * t)
    def go(d): q = C + n * (1.0 * w + d); u = Vector((0, 0, 1)); sd = n.cross(u); A.arm(f, "R", tuple(q), tuple(-n), tuple(u * math.cos(roll) + sd * math.sin(roll)), (1, .3, -.7), "slab", free=False, bend=80); return P.depth(A.hand_pts(f, "R"))[0]
    for _ in range(11): c = (lo + hi) / 2; lo, hi = (c, hi) if go(c) > .004 + seat * t else (lo, c)
    go(hi); return dict(sunk=round(P.depth(A.hand_pts(f, "R"))[0], 3), gap=round(P.gap(A.hand_pts(f, "R")), 3), body=round(max(A.body(f).depth(np.concatenate([A.hand_pts(f, s), A.fore_pts(f, s)]))[0] for s in "RL"), 3))


def tower(f, over, gap=.10, lean=5, move=True, down=26):
    """stands over somebody, almost upright, chin down, fists low and wide: his head stays clear above the other one's. He comes from the side where he stands now and stops as near as he can without touching. over = figure (seated or standing)"""
    A.zero(f); d = f.root.location - over.root.location; d.z = 0; d = d.normalized() if d.length > .1 else fwd(over); _face_to(f, over.root.location); f.torso.rotation_euler = (rad(lean), 0, 0); f.head.rotation_euler = (0, 0, 0); A.upd(); m = A.M(f)
    [A.arm(f, s, (m.px + .20 * m.L, -(.05 * m.L), m.sz - .90 * m.L), None, (1, -.1, .2), (1, .6, 0), "slab") for s in "RL"]
    if move:
        z = f.root.location.z; r = 1.0
        for _ in range(26):
            f.root.location = (*(over.root.location + d * r).xy, z); A.look_at(f, over, body_=0, down=down); q = between(f, over)
            if q["depth"] <= 0 and q["gap"] >= gap: break
            r += .10
    A.look_at(f, over, body_=0, down=down); top = lambda g: float(A.size(g.root)[1][2]); return dict(between(f, over), distance=round((f.root.location - over.root.location).xy.length, 2), head_above=round(top(f) - top(over), 2), chin_above_eyes=round(float(min(A._co(o)[0][:, 2].min() for o in A.meshes(f.head) if o.name.endswith("_headm"))) - A.aim_point(over).z, 2))


def _prop_up(f, s, z):
    """straight arm beside him, knuckles pressed on the bench at height z"""
    m = A.M(f); lo, hi = m.sz - 1.02 * m.L, m.sz - .60 * m.L
    def go(h): A.arm(f, s, (m.px + .16 * m.L, -.10 * m.L, h), (.05, -.10, -1), (1, 0, 0), (1, .3, -.2), "slab", free=False, bend=60); return float(A.hand_pts(f, s)[:, 2].min()) - z
    for _ in range(10): c = (lo + hi) / 2; lo, hi = (lo, c) if go(c) > .004 else (c, hi)
    go(hi)


def scoot(f, a, b, t, away_from, seat=.77, table=None, tip=15, ward=(.10, .50, .02)):
    """backs away along the bench: a -> b (world x, y of his seat), t 0..1. Upper body tips away from the other one, the near hand is up ("stay back"), the far hand pushes on the bench. seat = height of the bench top"""
    u = t * t * (3 - 2 * t); p = Vector((*a[:2], 0)).lerp(Vector((*b[:2], 0)), u); A.zero(f); r = math.degrees(f.root.rotation_euler.z); A.place(f, dict(pos=(p.x, p.y), rot=r, seated=True, seat=seat)); q = A.aim_point(away_from); near = "R" if (f.root.matrix_world.inverted() @ q).x > 0 else "L"; far = other(near); g = A.sx(near)
    f._sole = sit(f, p.x, p.y, r, seat); f.torso.rotation_euler = (rad(-6), rad(g * tip), 0); A.upd(); m = A.M(f); _prop_up(f, far, seat)
    d = f.torso.matrix_world.to_3x3().inverted() @ (q - f.arms[near].matrix_world.translation); d.x *= g; d = Vector((max(.25, d.x), min(-.35, d.y), 0)).normalized()
    palm_hand(f, near, "stop"); f._ward = A.arm(f, near, (m.px + ward[0] * m.L, -(m.fr + ward[1] * m.L), m.sz + ward[2] * m.L), (.05, -.1, 1), (-d.x, -d.y, .1), (.25, -.3, -1), "stop", bend=75); f.head.rotation_euler = (0, 0, 0); A.look_at(f, away_from, body_=0); f.head.rotation_euler.y = rad(-g * tip * .5); A.upd()
    return dict(near=near, sole=f._sole, hand_on_bench=round(float(A.hand_pts(f, far)[:, 2].min()) - seat, 3), **A.check(f)[far])


def bars(f, left, right, r=.07, z=None, step=True, lean=6, shout=True):
    """both hands closed round two upright bars and the face between them. left / right = world (x, y) of the bars at the kit's L and R hand (seen from outside, from the front: left and right in the picture), about 1.9 - 2.6 apart, r = their radius, z = height of the grip. step = he walks up to the right distance"""
    L_, R_ = Vector((*left[:2], 0)), Vector((*right[:2], 0)); mid = (L_ + R_) / 2; x = (R_ - L_).normalized(); n = Vector((x.y, -x.x, 0)); A.zero(f); m = A.M(f); k = m.k      # n = the way he looks, through the bars
    f.root.rotation_euler.z = math.atan2(n.x, -n.y)
    if step: f.root.location = (*(mid - n * (max(m.fr, m.face) + .30 * m.L + .12) * k).xy, f.root.location.z)
    f.torso.rotation_euler = (rad(lean), 0, 0); f.head.rotation_euler = (rad(-lean - 4), 0, 0); A.upd(); m = A.M(f); z = z or A.W(f, (0, 0, m.sz * .80)).z; w = m.w * k; hole = FE_HOLE(f); out = {}
    for s, p in (("R", R_), ("L", L_)):
        c = Vector((p.x, p.y, z)); cyl = _bar(c, r, 2.4 * w); f.set_hand(s, "cup"); side = 1 if s == "R" else -1; out_ = x * side; best = None
        for tw in (0, 14, 28, 42):      # fingers turn a little inwards when the forearm comes from outside
            fw = (n * math.cos(rad(tw)) - out_ * math.sin(rad(tw))).normalized(); bk = Vector((0, 0, 1)).cross(fw) * side * 1.0; bk = bk if bk.dot(out_) > 0 else -bk; ez = -fw
            wr = c - fw * (hole[0] * w - (hole[1] * w - r) * .92); e = f.reach(s, wr, out_ * .8 + Vector((0, 0, -1))); f.orient_hand(s, fw, bk); fa = (f.props["hand" + s].matrix_world.translation - f.elbows[s].matrix_world.translation).normalized(); b = math.degrees(fa.angle(fw)); sc = e * 10 + b / 60
            if best is None or sc < best[0]: best = (sc, fw, bk, wr, e, b)
        _, fw, bk, wr, e, b = best; f.reach(s, wr, out_ * .8 + Vector((0, 0, -1))); f.orient_hand(s, fw, bk); S = A.Solid([cyl]); P = A.hand_pts(f, s); out[s] = dict(miss=round(e, 3), bend=round(b), sunk=round(max(S.depth(P)[0], A.Solid([A.hand_obj(f, s)]).depth(_surf_w(cyl))[0]), 3), gap=round(S.gap(P), 3)); bpy.data.objects.remove(cyl, do_unlink=True)
    shout and f.show("terrified_shout"); A.upd(); return out
def FE_HOLE(f): h = C4.FE.HOLE["cup"]; return -h[4], h[0]
def _bar(c, r, h): o = lathe("c5_tmpbar", [(0, -h / 2), (r, -h / 2), *[(r, -h / 2 + h * i / 24) for i in range(1, 24)], (r, h / 2), (0, h / 2)], None or pbr("c5_tmp", "#888888"), None, tuple(c), n=24); A.upd(); return o
def _surf_w(o): return _surf(o)


# ================================================================ handcuffs
class Cuffs:
    """c.rings = {"L": empty, "R": empty} (children of the hands), c.jaws, c.links, c.lug(s) = world point of the chain's end, c.key(s) = world point and direction of the keyhole"""
    def lug(s, side): return s.rings[side].matrix_world @ Vector(s.lugp[side])
    def key(s, side): M_ = s.rings[side].matrix_world; return M_ @ Vector(s.keyp[side]), (M_.to_3x3() @ Vector((0, -1, 0))).normalized()


def _band(name, a, b, r, t, h, half, mat, par):
    """half of a rounded rectangular band: half = +1 / -1 (side of x), inner half sizes a, b, thickness t, height h, bevelled"""
    def path(o):
        A_, B_, R_ = a + o, b + o, r + o; P = [(0, B_)] + [(A_ - R_ + R_ * math.sin(rad(90 * i / 10)), B_ - R_ + R_ * math.cos(rad(90 * i / 10))) for i in range(11)]; return [(half * x, y) for x, y in P + [(x, -y) for x, y in P[::-1]]]
    I, O = path(0), path(t); n = len(I); V = [(*p, z) for z in (-h / 2, h / 2) for p in I + O]; q = 2 * n; F = []
    for i in range(n - 1): F += [(i, i + 1, i + 1 + q, i + q), (n + i, n + i + q, n + i + 1 + q, n + i + 1), (i, n + i, n + i + 1, i + 1), (i + q, i + 1 + q, n + i + 1 + q, n + i + q)]
    F += [(0, q, n + q, n), (n - 1, 2 * n - 1, 2 * n - 1 + q, n - 1 + q)]; o = FB.mesh(name, V, F, mat, par); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); d = o.modifiers.new("b", "BEVEL"); d.width = min(t, h) * .32; d.segments = 3; d.limit_method = "ANGLE"; d.angle_limit = rad(40); o.modifiers.new("wn", "WEIGHTED_NORMAL"); return o


def _link_mesh():
    me = bpy.data.meshes.get("c5_link")
    if me: return me
    R_, S_, r, V, F, N, M_ = .042, .040, .0155, [], [], 40, 10      # half circle radius, half straight part, wire
    for i in range(N):
        t = 2 * math.pi * i / N; c, s = math.cos(t), math.sin(t); ctr = Vector((R_ * s, 0, R_ * c + (S_ if c > 1e-9 else -S_ if c < -1e-9 else 0))); out = Vector((s, 0, c))
        for j in range(M_): a = 2 * math.pi * j / M_; V.append(ctr + out * r * math.cos(a) + Vector((0, r * math.sin(a), 0)))
    F = [(i * M_ + j, i * M_ + (j + 1) % M_, ((i + 1) % N) * M_ + (j + 1) % M_, ((i + 1) % N) * M_ + j) for i in range(N) for j in range(M_)]; me = bpy.data.meshes.new("c5_link"); me.from_pydata(V, [], [f[::-1] for f in F]); me.update(); me.materials.append(STEEL()); [setattr(p, "use_smooth", True) for p in me.polygons]; return me
PITCH = 2 * (.042 + .040 - .0155)
def STEEL(): return pbr("c5_steel", "#B9BDC4", .26, .25, metal=.65, spec=.5)
CZ = -.150      # where the ring sits on the hand, hand-space height (in hand widths of Leo)


def cuffs(f, links=10, clear=.014):
    """toy handcuffs for this figure: one rounded steel band round each wrist, just in front of the sleeve, and a real chain of links. links = length of the chain (one link = .133)"""
    c = Cuffs(); c.f = f; c.rings, c.jaws, c.lugp, c.keyp, c.links = {}, {}, {}, {}, []; C4.hands_out(f); n = f.name; St = STEEL(); Dk = pbr("c5_dark", "#2A2C31", .5, .1); k = A.M(f).w / .711; z0 = CZ * k; h = .115 * k
    for s, q in (("L", -1), ("R", 1)):
        P = []
        for o in f.hands[s].values(): v = np.array([x.co[:] for x in o.data.vertices]); P.append(v[np.abs(v[:, 2] - z0) < h / 2 + .03])
        P = np.concatenate(P); a, b = float(np.abs(P[:, 0]).max()) + clear, float(np.abs(P[:, 1]).max()) + clear; g = empty(f"{n}_cuffring{s}", (0, 0, z0), f.props["hand" + s]); c.rings[s] = g; r = min(a, b) * .42; i_ = -q      # i_ = the side towards the other hand
        _band(f"{n}_cuffA{s}", a, b, r, .046, h, i_, St, g); j = c.jaws[s] = empty(f"{n}_cuffjaw{s}", (0, b + .02, 0), g); o = _band(f"{n}_cuffB{s}", a, b, r, .036, h * .74, q, St, j); o.location = (0, -b - .02, 0)
        E_ = lathe(f"{n}_cuffhinge{s}", [(0, -h * .62), (.034, -h * .62), (.034, h * .62), (0, h * .62)], St, g, (0, b + .026, 0), n=24)
        FS.block(f"{n}_cufflock{s}", (.17, .075, h * 1.18), (i_ * .085, -b - .045, 0), St, g, .018); y = -b - .045 - .0375; lathe(f"{n}_cuffkey{s}", [(0, 0), (.024, 0), (.024, .004), (0, .004)], Dk, g, (i_ * .085, y - .001, 0), (rad(90), 0, 0), n=20); FS.block(f"{n}_cuffkeyb{s}", (.014, .004, .034), (i_ * .085, y - .002, -.026), Dk, g, .001); c.keyp[s] = (i_ * .085, y, 0)
        L = lathe(f"{n}_cufflug{s}", [(.0, -.030), (.040, -.030), (.040, .030), (0, .030)], St, g, (i_ * (a + .046 + .008), 0, 0), (0, rad(90), 0), n=24); c.lugp[s] = (i_ * (a + .046 + .050), 0, 0); lk = bpy.data.objects.new(f"{n}_cuffeye{s}", _link_mesh()); C4.E._link(lk, g); lk.location = (i_ * (a + .046 + .040), 0, 0); lk.rotation_euler = (0, rad(90), 0); lk.scale = (.8, .8, .62)
    for i in range(links): o = bpy.data.objects.new(f"{n}_cufflink{i}", _link_mesh()); C4.E._link(o, f.torso); o.rotation_mode = "QUATERNION"; c.links.append(o)
    f._cuffs = c; A.upd(); chain_fit(c); return c


def _hang(a, b, length, d):
    """points of a rope of this length from a to b sagging along d (parabola), or None when it is too short"""
    ch = (b - a).length
    if ch >= length * .999: return None
    n = 60; T = [i / n for i in range(n + 1)]; cur = lambda s: [a.lerp(b, t) + d * (4 * s * t * (1 - t)) for t in T]; ln = lambda P: sum((q - p).length for p, q in zip(P, P[1:])); lo, hi = 0., length
    for _ in range(26): m = (lo + hi) / 2; lo, hi = (m, hi) if ln(cur(m)) < length else (lo, m)
    return cur(hi)


def chain_fit(c, down=(0, 0, -1), lift=(0, 8, 16, 26, 38, 52, 68, 85)):
    """hangs the chain between the two rings for the pose as it is now; swings it forward only as far as needed to stay out of hands, sleeves and body. Call it in every frame of a move.
    -> gap = links to the nearest hand / sleeve / jacket (0 or less = touching), depth, slack = chain length minus distance (below 0: hands too far apart, the chain is drawn straight and too short)"""
    A.upd(); f = c.f; a, b = c.lug("L"), c.lug("R"); k = f.root.scale.x; n = len(c.links); length = n * PITCH * k; S = A.Solid([o for o in A.meshes(f) if "_cuff" not in o.name and "_shown" not in o.name and "_f_" not in o.name]); fw = (f.torso.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized(); best = None
    for q in lift:
        d = (Vector(down).normalized() * math.cos(rad(q)) + fw * math.sin(rad(q))).normalized(); P = _hang(a, b, length, d) or [a.lerp(b, i / 60) for i in range(61)]; acc = [0]
        for p, r in zip(P, P[1:]): acc.append(acc[-1] + (r - p).length)
        at = lambda s: P[max(0, min(59, int(np.searchsorted(acc, s) - 1)))].lerp(P[max(0, min(59, int(np.searchsorted(acc, s) - 1))) + 1], max(0, min(1, (s - acc[max(0, min(59, int(np.searchsorted(acc, s) - 1)))]) / max(1e-9, P[max(0, min(59, int(np.searchsorted(acc, s) - 1))) + 1].__sub__(P[max(0, min(59, int(np.searchsorted(acc, s) - 1)))]).length))))
        for i, o in enumerate(c.links):
            s = acc[-1] * (i + .5) / n; e = acc[-1] / n / 2; p, t = at(s), (at(s + e) - at(s - e)).normalized(); side = t.cross(d); side = side.normalized() if side.length > 1e-4 else t.orthogonal().normalized(); x = side if i % 2 else t.cross(side).normalized(); Mw = Matrix((x, t.cross(x), t)).transposed(); I = f.torso.matrix_world.inverted(); o.location = I @ p; o.rotation_quaternion = (I.to_3x3().normalized() @ Mw).to_quaternion()
        A.upd(); X = np.concatenate([A._co(o)[0] for o in c.links]); dep, gp = S.depth(X)[0], S.gap(X); 
        if best is None or (dep, -gp) < best[0]: best = ((dep, -gp), q)
        if dep <= 0 and gp > .02: break
    else:
        if lift != (best[1],): return chain_fit(c, down, (best[1],))
    return dict(depth=round(dep, 3), gap=round(gp, 3), slack=round(length - (b - a).length, 3), swing=q)


def cuff_check(c):
    """how deep the rings go into sleeves, jacket or hands (0 = clean)"""
    A.upd(); f = c.f; out = {}
    for s in "LR":
        X = np.concatenate([_surf(o) for o in A.meshes(c.rings[s])]); ar = A.Solid([A.arm_mesh(f, s)] + [o for o in f.elbows[s].children if o.type == "MESH" and not o.hide_render]); out[s] = dict(sleeve=round(ar.depth(X)[0], 3), hand=round(A.Solid([A.hand_obj(f, s)]).depth(X)[0], 3), body=round(A.body(f).depth(X)[0], 3))
    return out


def open_cuff(c, side, t):
    """t 0 shut .. 1 the outer jaw has swung open round its hinge under the wrist"""
    c.jaws[side].rotation_euler.z = rad((1 if side == "R" else -1) * 115 * t); A.upd()
def cuffs_off(c, side=None):
    """hide the cuffs (one side, or all with the chain)"""
    for o in [m for s in ("LR" if side is None else side) for m in c.rings[s].children_recursive] + (c.links if side is None else []): o.hide_render = o.hide_viewport = True
    if side is None: C4.hands_out(c.f, False); c.f._cuffs = None
def cuffs_drop(c, keep="L", links=5):
    """after unlocking: the free ring dangles from the chain below the hand that is still held. links = how many links of the chain are shown (the full length reaches the shoes)"""
    for o in c.links[links:]: o.hide_render = o.hide_viewport = True
    c.links = c.links[:links]
    g = c.rings[other(keep)]; a = c.lug(keep); f = c.f; mw = g.matrix_world.copy(); g.parent = f.torso; g.matrix_parent_inverse = Matrix(); g.matrix_world = Matrix.Translation(a + Vector((0, 0, -(len(c.links) * PITCH + .02) * f.root.scale.x))) @ Matrix.Rotation(rad(90 if keep == "L" else -90), 4, "Y") @ Matrix.Diagonal((*(f.root.scale),)).to_4x4(); A.upd(); d = Vector((0, 0, -(len(c.links) * PITCH + .02) * f.root.scale.x)) + a - c.lug(other(keep)); g.matrix_world = Matrix.Translation(d) @ g.matrix_world; return chain_fit(c)


# ================================================================ Leo
def cuffed(f, c=None, up=0.0, wide=.74, out=.60, slump=4):
    """hands in front, cuffed, palms down. up 0 = at belt height .. 1 = chest height. -> measured numbers"""
    c = c or getattr(f, "_cuffs", None) or cuffs(f); A.zero(f); C4.hands_out(f); f.torso.rotation_euler = (rad(slump), 0, 0); f.head.rotation_euler = (rad(4), 0, 0); A.upd(); m = A.M(f)
    [A.arm(f, s, (wide, -(m.fr + out * m.L), m.sz * (.36 + .34 * up)), (-.06, -1, .02), (0, .05, 1), (-.25, .25, -1), "slab", bend=11) for s in "RL"]
    return dict(chain=chain_fit(c), rings=cuff_check(c), arms=A.check(f)["hands_cross"])


def mug_board(name="MUGB", text="YALE '31?", w=1.26, h=.74):
    """black board of a booking photo with white letters; only the script's words"""
    p = f"{TEX}/board_{VER}.png"; W, H_ = 1260, 740; im = Image.new("RGB", (W, H_), (21, 21, 24)); d = ImageDraw.Draw(im); d.rounded_rectangle((34, 34, W - 34, H_ - 34), 26, None, (216, 212, 200), 9); s = 400
    while d.textlength(text, font=(fo := ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s))) > W * .84: s -= 4
    d.text((W / 2, H_ * .47), text, (240, 236, 224), fo, "mm"); im.save(p); g = empty(name); g["prop"] = "mug_board"; g["w"], g["h"] = w, h; K.slab(f"{name}_b", w, h, .06, FS.pmat("c5_board", "#151518", .6, .05), g, .05, .012, (0, -.03, 0)); K.sheet(f"{name}_s", w - .05, h - .05, K.pic(p, 0, .75), g, .002, y=-.034, n=2, z0=.025)
    [K.grip(g, (x * .5, 0, .05), (1, 0, 0), (0, 0, 1)) for x in (-1, 1)]; return g


def hold_board(f, board, c=None, z=.44, dist=.60, tilt=6, low=.24):
    """booking photo: board in front of the chest, one palm at each side edge, face and text free, the chain hangs from wrist to wrist behind it and shows under its lower edge.
    z = height of the lower edge (part of the shoulder height), dist = distance from the chest (arm lengths), low = how far the palms sit above the lower edge"""
    c = c if c is not None else getattr(f, "_cuffs", None); A.zero(f); C4.hands_out(f); A.let_go(f, board) if board.parent else None; m = A.M(f); k = m.k; board.scale = (k,) * 3; R0 = Matrix.Rotation(yaw(f), 3, "Z") @ Matrix.Rotation(rad(-tilt), 3, "X"); board.rotation_euler = R0.to_euler(); board.location = A.W(f, (0, -(m.fr + dist * m.L), m.sz * z)); A.upd(); w = m.w; res = {}; S = solid(board); I = f.torso.matrix_world.inverted()
    for s, q in (("R", 1), ("L", -1)):
        lo, hi = .10, .9; e = I @ (board.matrix_world @ Vector((q * board["w"] / 2, 0, low)))
        def go(d): A.arm(f, s, (e.x * q + d, e.y + .60 * w, e.z - .02), (-.03, -1, .06), (1, 0, .1), (.6, .3, -1), "slab", free=False, bend=24); return S.depth(A.hand_pts(f, s))[0]
        for _ in range(11): mid = (lo + hi) / 2; lo, hi = (mid, hi) if go(mid) > .004 else (lo, mid)
        go(hi); fa = (f.props["hand" + s].matrix_world.translation - f.elbows[s].matrix_world.translation).normalized(); res[s] = dict(sunk=round(S.depth(A.hand_pts(f, s))[0], 3), gap=round(S.gap(A.hand_pts(f, s)), 3), bend=round(math.degrees(fa.angle(-f.props["hand" + s].matrix_world.to_3x3().col[2]))))
    A._attach(board, f.torso); res["board_body"] = round(A.body(f).depth(pts(board))[0], 3)
    if c: res["chain"] = chain_fit(c, lift=(0, -6, -12, 8)); res["rings"] = cuff_check(c); res["chain_board"] = round(S.depth(np.concatenate([A._co(o)[0] for o in c.links]))[0], 3)
    return res


def flashcards(name="SATC", n=3, spread=13, w=.62, h=.84):
    """fan of n SAT cards: the front one says SAT with a derivative on it"""
    T = [("SAT", "f(x) = x³", "f ′(x) = ?"), ("SAT", "y = sin x", "y ′ = ?"), ("SAT", "y = e²ˣ", "y ′ = ?"), ("SAT", "y = ln x", "y ′ = ?")]; g = empty(name); g["prop"] = "flashcards"; F_ = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "cambria.ttc"), s)
    for i in range(n):
        t = T[i % 4]; p = f"{TEX}/card{i % 4}_{VER}.png"; W, H_ = 620, 840; pb = f"{TEX}/cardback_{VER}.png"; im = Image.new("RGB", (W, H_), (32, 74, 140)); d = ImageDraw.Draw(im); d.rounded_rectangle((36, 36, W - 37, H_ - 37), 30, None, (240, 232, 214), 12); d.text((W / 2, H_ / 2), "SAT", (240, 232, 214), F_(230), "mm"); im.transpose(Image.FLIP_LEFT_RIGHT).save(pb); im = Image.new("RGB", (W, H_), (250, 247, 238)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 250), (32, 74, 140)); d.text((W / 2, 128), t[0], (255, 255, 255), F_(190), "mm"); d.text((W / 2, 430), t[1], (34, 32, 36), F_(124, False), "mm"); d.text((W / 2, 640), t[2], (190, 52, 40), F_(130, False), "mm"); d.rectangle((0, 0, W - 1, H_ - 1), None, (196, 190, 176), 5); im.save(p)
        a = (i - (n - 1) / 2) * -spread if n > 1 else 0; e = empty(f"{name}_c{i}", (0, .016 * i, 0), g); e.rotation_euler = (0, rad(-a), 0); q = K.sheet(f"{name}_s{i}", w, h, K.pic(p, 0, .7), e, .010, n=2, back=K.pic(pb, 0, .7)); q.location.z = .02
    return g


def _pinch(f, s, thing, depth=.34, tilt=0):
    """puts a flat card fan into the slot of the C-hand, standing out of the finger tips, front away from him; the lowest part sits in the hole"""
    A.let_go(f, thing) if thing.parent else None; h = f.props["hand" + s]; m = A.M(f); thing.parent = h; thing.matrix_parent_inverse = Matrix(); thing.rotation_mode = "XYZ"; thing.scale = (1,) * 3; thing.location = (0, 0, -(1.0 - depth) * m.w); thing.rotation_euler = (rad(180), 0, rad(180)); A.upd()


def shove_cards(f, at, cards=None, spare=None, clear=.14, reach=.93, side="R", lean=13, slide=True):
    """pushes the fan of cards right in front of somebody's EYES with a straight arm, eyes locked on them. Only arm and cards come near, the bodies keep apart.
    at = figure or world point; clear = air between the cards and the face; spare = second fan held at his chest; slide = he moves on the floor / along the bench until the arm is as long as reach; False = he stays. -> distances"""
    cards = cards or flashcards(); A.zero(f); C4.lifted_shoulders(f); C4.hands_out(f, False); f.torso.rotation_euler = (rad(lean), 0, 0); A.upd(); o = other(side); fig = hasattr(at, "root"); E_ = A.aim_point(at); S = solid(at) if fig else None; HD = A.Solid(A.meshes(at.head)) if fig else None; m = A.M(f); w = m.w * m.k; H1 = E_ - Vector((0, 0, 1.02 * w)); extra = 0.
    def go():
        sh = f.arms[side].matrix_world.translation; u = E_ - sh; u.z = 0; u.normalize(); W_ = H1 - u * (clear + extra + .85); B = f.torso.matrix_world; I = B.inverted(); q = I @ W_; fw = I.to_3x3() @ (u * .60 + Vector((0, 0, 1))); bk = I.to_3x3() @ (-u); g = A.sx(side); X = lambda v: (v.x * g, v.y, v.z); miss = A.arm(f, side, X(q), X(fw), X(bk), (.5, .2, -1), "cup", free=False, bend=78); _pinch(f, side, cards); A.upd(); return W_, sh, u, miss
    for _ in range(14):
        W_, sh, u, miss = go(); L_ = m.L * m.k * reach; v = W_ - sh; need = math.sqrt(max(.04, L_ ** 2 - v.z ** 2)); now = Vector((v.x, v.y, 0)).length; P = np.concatenate([_surf(c) for c in A.meshes(cards)]); g = -HD.depth(P)[0] if HD and HD.depth(P)[0] > 0 else HD.gap(P) if HD else clear
        if (not slide or abs(now - need) < .02) and abs(g - clear) < .03: break
        extra += (clear - g) * .8
        if slide: f.root.location += u * (now - need); A.upd()
    if spare: A.arm(f, o, (m.half * .95, -(m.fr + .52 * m.L), m.sz * .52), (-.25, -.35, 1), (0, 1, .2), (.8, .2, -1), "cup", bend=70); _pinch(f, o, spare)
    else: A.arm(f, o, (m.px + .10, -(.30 * m.L), m.sz - .82 * m.L), (0, -.5, -1), (1, 0, 0), (.6, 1, 0), "slab")
    f.head.rotation_euler = (0, 0, 0); A.look_at(f, at, body_=0); f.head.location.y = -.05; f.show("unhinged"); A.upd(); P = np.concatenate([_surf(c) for c in A.meshes(cards)]); res = dict(card_gap=round(g, 3), miss=round(miss, 3), cards_z=round(float(P[:, 2].mean()), 2), eyes_z=round(E_.z, 2), cards_hand=round(A.Solid([A.hand_obj(f, side)]).depth(P)[0], 3), cards_in_him=round(S.depth(P)[0], 3) if S else 0)
    if S: res["bodies"] = between(f, at)
    return res


def cards_clear(f, at, cards=None, most=48, step=8, **k):
    """shove_cards, and the other one is turned on the spot towards f until no arm passes through his shoulder. Search once, then use the returned at_rot (degrees) for his mark and call shove_cards. -> distances + at_rot, turned"""
    r0 = yaw(at); q = f.root.location - at.root.location; want = math.atan2(q.x, -q.y); sg = 1 if (want - r0 + math.pi) % (2 * math.pi) - math.pi > 0 else -1; cards = cards or flashcards()
    for a in range(0, most + 1, step):
        at.root.rotation_euler.z = r0 + rad(sg * a); A.upd(); A.look_at(at, f, body_=0); res = shove_cards(f, at, cards, **k)
        if res["bodies"]["depth"] <= .01: break
    return dict(res, at_rot=round(math.degrees(at.root.rotation_euler.z), 1), turned=sg * a)


def brace(f, side="R", t=1.0):
    """waits for the slap: shoulders back, head turned away from the coming hand (side = the side of HIS head it comes to), both open hands half up in front. t 0..1"""
    q = A.sx(side); A.zero(f); C4.lifted_shoulders(f); f.torso.rotation_euler = (rad(-9 * t), rad(-q * 5 * t), rad(-q * 6 * t)); f.head.rotation_euler = (rad(9 * t), rad(-q * 10 * t), rad(-q * 16 * t)); f.head.location.z = f.th - .05 - .05 * t if f.cid == "TEEN" else f.head.location.z; A.upd(); m = A.M(f)
    for s in "RL": h = -.20 if s == side else -.50; A.arm(f, s, (m.px + .10, -(m.fr + .42 * m.L), m.sz + (h - .6 * (1 - t)) * m.L), (.10, -.35, .94), (0, 1, .3), (.8, .3, -1), "flat", bend=58)
    f.show("braced"); return A.check(f)
def head_home(f): f.head.location.z = f.th - f_drop(f); f.head.location.y = 0; A.upd()
def f_drop(f): return {"GIRL": .16, "GRANDPA": .03}.get(f.cid, .05)


def dazed(f):
    """"...wait, what?!": bolt upright, arms forgotten halfway, palms up a little"""
    A.zero(f); head_home(f) if f.cid in CF.TB.FAMILY else None; f.torso.rotation_euler = (rad(-3), 0, 0); f.head.rotation_euler = (rad(-2), rad(5), 0); A.upd(); m = A.M(f); [A.arm(f, s, (m.px + .12, -(m.fr + .40 * m.L), m.sz - .50 * m.L), (.12, -1, .05), (.55, 0, -.8), (.2, .8, -1), "flat", bend=40) for s in "RL"]; f.show("dazed"); return A.check(f)


def dap(f, mom, phase="clasp", dist=None, z=None, turn=20):
    """Leo (f) and Mom, own right hand to own right hand (kit side "L"). Mom is moved in front of f. -> overlaps and gap
    "raise" = she stands before him furious, open hand high beside her head, he braces (view "raise": her face over his shoulder, "raise_leo": his face over hers)
    "clasp" = palms together in clear space in front of the chins, both bodies turned `turn` degrees towards the camera on Leo's own right (view "clasp")
    "hug"   = she has pulled him in: side by side, her arm over his shoulder, hand flat on his back (views "hug_leo", "hug_back")"""
    A.zero(f); A.zero(mom); d = fwd(f); r = Vector((d.y, -d.x, 0)); up = Vector((0, 0, 1)); y0 = f.root.rotation_euler.z; dist = dist or dict(clasp=2.75, hug=.62).get(phase, 2.60); place = lambda a, b: (setattr(mom.root, "location", (*(f.root.location + d * a + r * b).xy, mom.root.location.z)), setattr(mom.root.rotation_euler, "z", y0 + math.pi), A.upd()); place(dist, 0)
    out = lambda: dict(all=between(f, mom), leo=A.check(f), mom=A.check(mom))
    if phase == "raise":
        brace(f, "R"); mom.torso.rotation_euler = (rad(5), 0, rad(-12)); A.upd(); n = A.M(mom); A.arm(mom, "L", (n.px + .46 * n.L, -(.10 * n.L), n.sz + .62 * n.L), (.10, -.12, 1), (0, 1, .1), (1, .2, -.4), "flat"); A.arm(mom, "R", (n.px + .10, .18 * n.L, n.sz - .82 * n.L), (0, -.2, -1), (1, 0, 0), (.3, 1, 0), "slab"); mom.show("furious"); mom.head.rotation_euler = (0, 0, 0); A.look_at(mom, f, body_=0); return out()
    head_home(f); C4.lifted_shoulders(f); C4.legs_home(f); solids = lambda p: [solid(p)]
    if phase == "hug":
        lat = -1.70; f.torso.rotation_euler = (rad(2), 0, 0); mom.torso.rotation_euler = (rad(9), 0, 0); A.upd(); m = A.M(f); A.arm(f, "R", (m.px - .10, -(m.fr + .62 * m.L), m.sz - .62 * m.L), (0, -1, -.3), (1, 0, 0), (.2, 1, -.4), "slab"); A.arm(f, "L", (m.px + .16, -(.25 * m.L), m.sz - .80 * m.L), (.1, -.7, -1), (1, 0, 0), (.3, 1, 0), "flat")
        for _ in range(14):      # beside him, as near as the bodies allow
            place(dist, lat); q = max(A.body(f).depth(pts(mom.root))[0] if 0 else 0, A.body(mom).depth(np.concatenate([_surf(A.arm_mesh(f, "R")), A.fore_pts(f, "R")]))[0], A.Solid(A.meshes(f.head)).depth(pts(mom.head))[0])
            if q <= .004: break
            lat -= .08
        F_ = f.torso.matrix_world; m = A.M(f); B = mom.torso.matrix_world.inverted(); S = solid(f); best = None; R3 = B.to_3x3() @ F_.to_3x3()      # her own left arm (kit "R") is the one next to his own left shoulder (kit "R")
        palm_hand(mom, "R", "stop")
        def lay(hz, hy, x): return A.arm(mom, "R", tuple(B @ (F_ @ Vector((m.half * x, hy * m.w, m.sz + hz * m.w)))), tuple(R3 @ Vector((-.25, .22, -.95))), tuple(R3 @ Vector((0, .97, .22))), (.5, .2, .9), "stop", free=False, bend=88)
        for hz in (0, .2, .4, .6, .8):
            for hy in (.4, .6, .8, 1.0, 1.2):
                for x in (.55, .75, .95):
                    miss = lay(hz, hy, x); H_ = A.hand_pts(mom, "R"); v = max(S.depth(np.concatenate([H_, A.fore_pts(mom, "R")]))[0], 0); c = 5 * max(0, v - .015) + 1.5 * S.gap(H_) + miss
                    if best is None or c < best[0]: best = (c, (hz, hy, x), miss, v)
        lay(*best[1]); n = A.M(mom); A.arm(mom, "L", (n.px + .08, .06 * n.L, n.sz - .86 * n.L), None, (1, 0, 0), (.2, 1, 0), "slab"); f.head.rotation_euler = (rad(-3), 0, 0); mom.head.rotation_euler = (rad(-2), 0, 0); f.show("dazed"); mom.show("huge_joy"); return dict(out(), at=best[1], beside=round(lat, 2), hand_on_back=round(S.gap(A.hand_pts(mom, "R")), 3), arm_in_leo=round(best[3], 3), miss=round(best[2], 3))
    f.root.rotation_euler.z = y0 - rad(turn); mom.root.rotation_euler.z = y0 + math.pi + rad(turn); f.torso.rotation_euler = (rad(5), 0, rad(8)); mom.torso.rotation_euler = (rad(8), 0, rad(8)); A.upd(); m, n = A.M(f), A.M(mom); sh = lambda p, q: (p.torso.matrix_world @ Vector((0, 0, q.sz))).z; C = (f.root.location + mom.root.location) / 2; C.z = z or min(sh(f, m), sh(mom, n)) + .10; lo, hi = .20, .75; R = {}
    def go(q):
        for p, a, s_ in ((f, m, 1), (mom, n, -1)): w = a.w * a.k; B = p.torso.matrix_world.to_3x3().inverted(); rt = r * s_; fw = (d * s_ * .50 + up * .86).normalized(); R[p.name] = A.arm(p, "L", tuple(_mx(p.torso.matrix_world.inverted() @ (C + rt * q * w - fw * .60 * w))), tuple(_mx(B @ fw)), tuple(_mx(B @ rt)), (.6, .3, -1), "flat", free=False, bend=76)
        a, b = A.Solid([A.hand_obj(f, "L")]), A.Solid([A.hand_obj(mom, "L")]); return max(a.depth(A.hand_pts(mom, "L"))[0], b.depth(A.hand_pts(f, "L"))[0])
    for _ in range(10): c = (lo + hi) / 2; lo, hi = (c, hi) if go(c) > .006 else (lo, c)
    go(hi); [A.arm(p, "R", (a.px + .08, .06 * a.L, a.sz - .86 * a.L), None, (1, 0, 0), (.2, 1, 0), "slab") for p, a in ((f, m), (mom, n))]; f.head.rotation_euler = mom.head.rotation_euler = (0, 0, 0); A.look_at(f, mom, body_=0); A.look_at(mom, f, body_=0); cam = camera("clasp", f, mom); f.show("dazed", gaze=cheat(f, cam, .5)); mom.show("huge_grin", gaze=cheat(mom, cam, .5))
    a, b = A.Solid([A.hand_obj(f, "L")]), A.Solid([A.hand_obj(mom, "L")]); return dict(palms_gap=round(a.gap(A.hand_pts(mom, "L")), 3), palms_sunk=round(max(a.depth(A.hand_pts(mom, "L"))[0], b.depth(A.hand_pts(f, "L"))[0]), 3), miss={k: round(v, 3) for k, v in R.items()}, **out())
def _mx(v): return Vector((-v.x, v.y, v.z))


# ================================================================ officer
def mugshot(picture=None, name="MUGS", w=.92, h=1.16, text="YALE '31?"):
    """loose print of Leo's booking photo. picture = any image (out/mugshot.png is made by test.py); white border"""
    src = picture or f"{TEX}/mugshot.png"; p = f"{TEX}/print_{hashlib.md5((src + VER).encode()).hexdigest()[:8]}.png"; W, H_ = 920, 1160; im = Image.new("RGB", (W, H_), (244, 240, 230)); a, b = W - 90, H_ - 90
    q = Image.open(src).convert("RGB") if os.path.exists(src) else Image.new("RGB", (a, b), (150, 156, 162)); k = max(a / q.width, b / q.height); q = q.resize((math.ceil(q.width * k), math.ceil(q.height * k)), Image.LANCZOS); x, y = (q.width - a) // 2, (q.height - b) // 2; im.paste(q.crop((x, y, x + a, y + b)), (45, 45)); im.save(p); return K.get("photo", id=name, picture=p, w=w, h=h, frame=False)


def letter(name="LETR", w=1.02, h=1.32):
    """Leo's white sheet: YALE LETTER OF REC, a few written lines, a line to sign on. No seal, no logo"""
    p = f"{TEX}/letter_{VER}.png"; W, H_ = 1020, 1320; im = Image.new("RGB", (W, H_), (250, 248, 242)); d = ImageDraw.Draw(im); [d.text((W / 2, y), t, (26, 30, 44), C4._font(s), "mm") for t, y, s in (("YALE", 320, 250), ("LETTER", 555, 200), ("OF REC", 760, 200))]; d.rectangle((90, 880, W - 90, 892), (26, 30, 44)); [d.rounded_rectangle((110, 935 + 78 * i, W - 110 - 120 * (i == 2), 957 + 78 * i), 10, (176, 178, 184)) for i in range(3)]
    d.line((110, 1240, 560, 1240), (26, 30, 44), 8); d.text((70, 1212), "x", (26, 30, 44), C4._font(70), "mm"); d.rectangle((0, 0, W - 1, H_ - 1), None, (200, 198, 190), 5); im.save(p); return K.sheet(name, w, h, K.pic(p, 0, .8), None, .010, n=2)


def _tips_down(f, side, z, most=26):
    """tips the resting hand at the wrist until its front touches height z"""
    h = f.props["hand" + side]; R0 = h.matrix_world.to_3x3().normalized(); fw = -R0.col[2]; up = -R0.col[1]; lo, hi = 0., float(most)
    def go(a): f.orient_hand(side, (fw * math.cos(rad(a)) - up * math.sin(rad(a))), up); return float(A.hand_pts(f, side)[:, 2].min()) - z
    if go(0) <= .006: return
    if go(hi) > 0: return
    for _ in range(9): c = (lo + hi) / 2; lo, hi = (lo, c) if go(c) < -.003 else (c, hi)
    go(lo)


def slide_flat(f, thing, desk, a, b, t=1.0, side="L", lean=9, rest=True, grip=.42, look=None, close=True):
    """a flat thing (photo, letter) lies on the desk and is pushed from a to b (world x, y of its middle), readable for the person opposite. The hand lies on its near edge and rides along; the other hand rests on the desk. look = whom he looks at (figure or point); None = straight ahead: with the head down the cap hides his face.
    works for the officer (photo) and for Leo (letter)"""
    z = A.table_z(desk); u = t * t * (3 - 2 * t); p = Vector((*a[:2], 0)).lerp(Vector((*b[:2], 0)), u); y = yaw(f); thing.parent = None; thing.rotation_euler = (rad(-90), 0, y); thing.location = (0, 0, 0); A.upd(); lo, hi = A.size(thing); c = Vector(((lo + hi) / 2).tolist()); thing.location = Vector((p.x - c.x, p.y - c.y, z + .003 - float(lo[2]))); A.upd(); lo, hi = A.size(thing); top = float(hi[2]); fw = fwd(f)
    o = other(side); X = pts(thing); near = float((X @ np.array(fw)).min()); e = Vector((p.x, p.y, 0)); e += fw * (near - e.dot(fw)); S = solid(thing); D_ = solid(desk) if not isinstance(desk, (int, float)) else None
    for more in (0, 5, 10, 15, 20):      # leans further over the desk until the hand really lies on it
        f.torso.rotation_euler = (rad(4 + lean * u + more), 0, 0); f.head.rotation_euler = (0, 0, 0); A.upd(); m = A.M(f); I = f.torso.matrix_world.inverted(); A.hang(f, m, o)
        if rest: A.rest_on(f, o, (m.half * 1.15, -(m.fr + .52 * m.L), 0), z, (-.25, -1, 0))
        q = I @ (e + fw * grip * m.k - fw * 1.05 * m.w * m.k + Vector((0, 0, top))); A.rest_on(f, side, (q.x * A.sx(side), q.y, q.z), top - .002, (-.05, -1, 0)); _tips_down(f, side, top); A.upd(); over = float((A.hand_pts(f, side) @ np.array(fw)).max()) - near
        if S.gap(A.hand_pts(f, side)) < .012 and over > .7 * grip: break
    if rest and f.cid == "TEEN" and close:      # the sleeve of the resting hand is turned until its opening is covered
        import rest_hand as RH; RH.rest(A, f, o, z, out=A.sx(o))
    f.head.rotation_euler = (rad(-3 - lean * u - more), 0, 0); look is not None and A.look_at(f, look, body_=0, down=8); A.upd(); H1 = np.concatenate([A.hand_pts(f, side), A.fore_pts(f, side)])
    return dict(on_photo=round(S.gap(A.hand_pts(f, side)), 3), sunk=round(S.depth(A.hand_pts(f, side))[0], 3), over_edge=round(over, 2), lean=round(4 + lean * u + more, 1), desk=round(D_.depth(H1)[0], 3) if D_ else None, body_desk=round(D_.depth(pts(f.torso))[0], 3) if D_ else None, other=round(float(A.hand_pts(f, o)[:, 2].min()) - z, 3) if rest else None)


def review5(name="PH5", case="#E9E4D8"):
    """phone with the script's five-star review; no logo"""
    p = f"{TEX}/review5_{VER}.png"; w, h = 420, 860; im = Image.new("RGB", (w, h), (250, 247, 240)); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 40), (54, 78, 104)); [d.polygon([(54 + 78 * i + x * 38, 100 - y * 38) for x, y in C4._star(1.0, .45)], (222, 160, 40)) for i in range(5)]
    for i, (t, s) in enumerate((("Finally", 80), ("quiet!", 80), ("Best", 68), ("General", 68), ("Tso's", 68), ("in town", 68))): d.text((w / 2, 180 + 74 * i), t, (36, 28, 26), C4._font(s), "mm")
    [d.rounded_rectangle((60, 640 + 40 * i, 360 - 70 * i, 656 + 40 * i), 8, (206, 200, 190)) for i in range(3)]; im.save(p); return C4._low(K.get("phone", id=name, s=1.30, picture=p, case=case))
def cop_phone(f, phone=None, to=None, side="L"):
    """holds the phone in front of him: to = None reads it himself, else (figure, object, world point) the screen is turned there. -> (phone, measured numbers)"""
    p = phone or review5()
    if to is not None: A.zero(f); A.pose(f, "show", prop=p, side=side, to=to); A.hang(f, A.M(f), other(side)); A.upd(); return p, A.check(f, [p])
    A.zero(f); A.hang(f, A.M(f), other(side)); m = A.M(f); A._hold(f, p, side, "chest", face="in", tilt=38, dz=-.26); f.head.rotation_euler = (0, 0, 0); A.look_at(f, p, body_=0, down=9); f.head.rotation_euler.z *= .6; A.upd(); return p, A.check(f, [p])


def cuff_key(name="CKEY"):
    """chunky toy key: black head that fills the finger slot, steel shaft with a small bit. Points along its own -Z, tip at (0, 0, -.46)"""
    g = empty(name); St = STEEL(); FS.block(f"{name}_h", (.15, .15, .28), (0, 0, .02), pbr("c5_keyhead", "#1B1C20", .45, .2), g, .05); lathe(f"{name}_s", [(0, -.46), (.022, -.46), (.026, -.45), (.026, -.08), (0, -.08)], St, g, n=20); FS.block(f"{name}_b", (.075, .022, .05), (.04, 0, -.41), St, g, .004); return g


def unlock(f, leo, c, t=0.0, side="R", key=None, lean=6):
    """officer opposite Leo, key in the lock of one cuff. side = Leo's wrist. t 0 = key just above the lock, .4 = in and turned, 1 = jaw open. Leo must already be posed with cuffed().
    The first call searches distance, sideways step and slant of the key until hand and forearm stay clear of Leo; the answer is kept on f, so later frames stand still (del f._unlock to search again). -> distances"""
    key = key or bpy.data.objects.get("CKEY") or cuff_key(); A.zero(f); d = fwd(leo); hs = other(side); P, nrm = c.key(side); f.root.rotation_euler.z = leo.root.rotation_euler.z + math.pi; rt = Vector((-d.y, d.x, 0)); z0 = f.root.location.z; f.torso.rotation_euler = (rad(lean), 0, 0); fx = A.sx(hs); mir = lambda v: Vector((v.x * fx, v.y, v.z)); L_ = solid(leo); open_cuff(c, side, 0); L0 = L_
    def stand(dist, off, tilt, pull, turn):
        f.root.location = (*(leo.root.location + d * dist + rt * off).xy, z0); A.upd(); m = A.M(f); w = m.w * m.k; ax = (-nrm.normalized() * math.cos(rad(tilt)) - d * math.sin(rad(tilt))).normalized(); tip = P - ax * (pull - .012); wr = tip - ax * (.46 * m.k + .80 * w); I = f.torso.matrix_world.inverted(); B = I.to_3x3()
        key.parent = f.props["hand" + hs]; key.matrix_parent_inverse = Matrix(); key.location = (0, 0, -.80 * m.w); key.rotation_euler = (0, 0, rad(turn)); return A.arm(f, hs, tuple(mir(I @ wr)), tuple(mir(B @ ax)), tuple(mir(B @ (d * .9 + Vector((0, 0, .6))))), (.9, .3, -.2), "cup", free=False, bend=85)
    def cost():
        A.upd(); H1 = np.concatenate([A.hand_pts(f, hs), A.fore_pts(f, hs)]); own = A.body(f).depth(H1)[0]; return (key.matrix_world @ Vector((0, 0, -.46)) - P).length, max(L0.depth(H1)[0], 0), max(own, 0), L0.gap(H1)
    if getattr(f, "_unlock", None) is None:
        best = None
        for dist in (3.0, 3.3, 3.6, 3.9):
            for off in (-.5, 0, .5):
                for tilt in (10, 30, 50):
                    miss = stand(dist, off, tilt, 0, 90); e, h, o_, g_ = cost(); v = 4 * e + 8 * h + 4 * o_ + (.3 if g_ < .02 else 0) + .02 * abs(off) + .01 * dist
                    if best is None or v < best[0]: best = (v, (dist, off, tilt))
        f._unlock = best[1]
    miss = stand(*f._unlock, .10 * max(0, 1 - t / .25), 90 * max(0, min(1, (t - .2) / .2))); m = A.M(f); o = other(hs)
    A.arm(f, o, (m.px + .02, -(m.fr + .34 * m.L), m.sz - .66 * m.L), (0, -1, 0), (.8, 0, .3), (.4, 1, -.6), "slab", bend=40); A.look_at(f, c.rings[side], body_=0, down=26); e, h, o_, g_ = cost(); open_cuff(c, side, max(0, (t - .4) / .6)); A.upd()
    return dict(at=f._unlock, miss=round(miss, 3), tip_to_lock=round(e, 3), hand_in_leo=round(h, 3), hand_gap=round(g_, 3), hand_in_self=round(o_, 3), key_hand=round(A.Solid([A.hand_obj(f, hs)]).depth(pts(key))[0], 3), bodies=between(f, leo))


# ================================================================ Grandpa (or whoever) behind Mom
def _lift_tash(g, on=True):
    """the huge smile pushes Grandpa's moustache up and together and lifts the brows; nothing happens for anybody else. on=False = as approved"""
    if g.cid != "GRANDPA": return
    for o in g.hp.children:
        if o.name.startswith(g.name + "_tash"): o.scale = (.80, 1, .86) if on else (1, 1, 1); o.location.z = .105 if on else 0
    for s, o, z in g.brow3d: o.location.z = z + (.055 if on else 0)


def proud_behind(mom, who="grandpa", side=1, t=None, back=1.75, out=1.70, look=None, face="huge_joy"):
    """a silent, hugely smiling person half behind Mom. who = "grandpa", "dad4", any other name, or a finished figure -> the figure (use it again as who= for the next frame).
    side = +1 / -1: over her left or right shoulder (her own), t = 0..1 one slow nod, look = whom to look at (default: straight past Mom)"""
    g = make(who) if isinstance(who, str) else who; d = fwd(mom); rt = Vector((-d.y, d.x, 0)) * side; A.zero(g); g.root.rotation_euler.z = mom.root.rotation_euler.z; r = back
    for _ in range(12):
        g.root.location = (*(mom.root.location - d * r + rt * out).xy, mom.root.location.z); A.upd(); m = A.M(g); [A.hang(g, m, s) for s in "RL"]; q = between(g, mom)
        if q["depth"] <= 0 and q["gap"] > .04: break
        r += .12
    if look is not None: A.look_at(g, look, body_=0)
    y = g.head.rotation_euler.z; C4.nod(g, t if t is not None else 0); g.head.rotation_euler.z = y; g.show(face); _lift_tash(g, face == "huge_joy"); g.behind = q; A.upd(); return g


# ================================================================ cameras that work (see NOTES.md); 9:16, one or two readable faces
VIEWS.update(knuckles=((15, -1.0, 4.4), (0, 0, 4.0), 6.8), tower=((-3.6, 7.4, 2.4), (1.2, -.1, 4.0), 6.2), scoot=((5.0, -11.0, 4.2), (1.0, -.4, 3.5), 7.4), bars=((15, 0, 4.4), (0, 0, 4.0), 5.8), cards=((2.15, 13, 4.4), (2.15, 0, 3.7), 9.1),
             letter=((13, 0, 6.0), (.4, -.2, 3.1), 6.2), slide=((13, 0, 6.0), (.4, 0, 3.2), 5.8), phone=((14, 2.5, 4.0), (0, .25, 3.6), 5.2), phone_show=((14, 0, 4.0), (0, .3, 3.6), 5.2), unlock=((1.2, 8.0, 5.6), (1.35, -.3, 2.9), 3.8), unlock_top=((1.0, -5.5, 7.0), (1.5, -.4, 2.6), 3.2),
             **{"raise": ((-4.6, -5.6, 5.8), (2.0, -.62, 3.75), 5.8)}, raise_leo=((8.0, 3.2, 4.4), (0, -.1, 3.7), 5.0), clasp=((1.375, 13, 3.9), (1.375, 0, 3.6), 7.0), hug_leo=((8.5, 2.0, 4.3), (.2, -.85, 3.6), 6.0), hug_back=((-8.0, -5.0, 5.0), (.2, -1.1, 3.7), 5.8), behind=((14, 0, 4.0), (-.4, -.72, 3.7), 6.4))
