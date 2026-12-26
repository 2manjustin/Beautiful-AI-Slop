"""places_ep6.py - PLACES and PROPS of Episode 6 "Silent Night, Violent Wok". Imports the kit, places_ep4 and places_ep5 (read only). Numbers, marks and cameras: NOTES.md; test scenes: stage.py

    import places_ep6 as P6
    S = P6.window()    P6.sign_at(S, 0..1)                        front window with the two-sided sign, Leo in the take-out boxes
    S = P6.kitchen()   P6.laptop_set(S["laptop"], "14"|"165"|"250"|"saved"); P6.rangoons_at(S["rangoons"], n); P6.flame_at(S, t, power); P6.phone_at(S, t, ring)
    P6.shoot(S, cam, tgt, "camera", heads=[...])                  once per scene

World as in set_kit: floor z 0, rot 0 faces -Y. The window is in the south wall: people there look into the room with rot 180."""
import math, os, random
import bpy
from types import SimpleNamespace
from mathutils import Vector
import brick_engine as E, figure_sculpt as FS, room as R, props_a as PA, props_kit as K, props_desk, set_kit as SK, places_ep4 as PL, places_ep5 as P5
from brick_engine import empty, hexc
from figure_sculpt import pmat, block, stroke
rad = math.radians; HERE = os.path.dirname(os.path.abspath(__file__)); TX = os.path.join(HERE, "tex"); os.makedirs(TX, exist_ok=True); P5.TX = PL.TX = TX
V, mk, lamp, glow, quad = P5.V, P5.mk, P5.lamp, P5.glow, P5.quad
FONT = "C:/Windows/Fonts/"
SK.MOOD.update(kitchen=dict(SK.MOOD["evening"], rig=(270, 310, 240, (1, .97, .92)), world=(.62, .52, .42), amb=.36))
def steel(): return pmat("sink_steel", "#A3A5A6", .30, .1, metallic=.75)      # the steel of Episode 2's back kitchen
def dark(): return pmat("k2_dk", "#2E2A28", .5, .1)
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- the two-sided sign
SIGN = dict(w=2.90, h=1.76, x=1.9, y=-12.02, z=5.28)      # board size and world place of its middle (it turns round a level axis through the middle)
def _word(name, text, w, h, loc, mat, parent, font="ariblk.ttf", deep=.045):
    """chunky toy letters facing -Y, scaled to fit w x h (h = capital height), centred on loc"""
    cu = bpy.data.curves.new(name, "FONT"); cu.body = text; cu.font = bpy.data.fonts.load(FONT + font, check_existing=True); cu.size = 1; cu.extrude = .05; cu.bevel_depth = .022; cu.bevel_resolution = 3; cu.space_character = 1.06; tmp = bpy.data.objects.new(name + "_c", cu); bpy.context.scene.collection.objects.link(tmp); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(tmp); xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; k = min(w / (max(xs) - min(xs)), h / (max(ys) - min(ys))); cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    for v in me.vertices: x, y, z = v.co; v.co = ((x - cx) * k, -z * deep / .072, (y - cy) * k)
    me.materials.clear(); me.materials.append(mat); o = bpy.data.objects.new(name, me); SK._link(o, parent); o.location = loc
    for p in me.polygons: p.use_smooth = False
    return o


def _neon(k): c, b, e = dict(red=("#FF1808", "#7A0802", .92), green=("#12C23A", "#065A18", .85))[k]; return glow("p6_neon_" + k, c, e, base=b)


def sign(parent=None, loc=(0, 0, 0), name="xsign"):
    """board on two chains, front -Y: OPEN ON CHRISTMAS, back: OPEN NEW YEAR'S EVE / DOUBLE SHIFT. G["turn"] is the part that turns over (level axis through the middle, so the chains stay still)"""
    w, h = SIGN["w"], SIGN["h"]; g = empty(name, loc, parent); t = empty(name + "_turn", (0, 0, 0), g); bd = pmat("p6_board", "#1B2A24", .38, .3); st = P5.chrome(); rim = pmat("p6_boardrim", "#5A2A18", .45, .25)
    block(name + "_board", (w, .14, h), (0, 0, 0), bd, t, .05); G = dict(obj=g, turn=t, front=[], back=[], t=0.0)
    for x, z, a, b in ((0, h / 2 - .04, w + .06, .12), (0, -h / 2 + .04, w + .06, .12), (-w / 2 + .03, 0, .12, h + .04), (w / 2 - .03, 0, .12, h + .04)): block(name + "_rim", (a, .22, b), (x, 0, z), rim, t, .04)
    for side, key in ((0, "front"), (180, "back")):
        q = empty(f"{name}_{key}", (0, 0, 0), t); q.rotation_euler.x = rad(side); y = -.115
        P = K.rrect(w - .34, h - .34, .16); G[key].append(stroke(f"{name}_{key}_tube", [(x, y, z) for x, z in P], .026, _neon("green"), q, True))
        if key == "front": L = (("OPEN", 1.32, .43, -.40, .335, "red"), ("ON", .66, .43, .78, .335, "green"), ("CHRISTMAS", 2.34, .43, 0, -.31, "red"))
        else: L = (("OPEN", 1.30, .34, 0, .44, "red"), ("NEW YEAR'S EVE", 2.36, .34, 0, -.02, "green"), ("DOUBLE SHIFT", 2.30, .32, 0, -.45, "red"))
        G[key] += [_word(f"{name}_{key}_{s.split()[0]}", s, ww, hh, (x, y, z), _neon(c), q) for s, ww, hh, x, z, c in L]
    for x in (-w / 2 - .17, w / 2 + .17):      # pins and chains
        E.cyl(name + "_pin", .035, .26, (x * .97, 0, 0), st, g, rot=(0, rad(90), 0), seg=16); n = 8; top = .98
        for i in range(n): z = .02 + (top - .02) * (i + .5) / n; a, b = .036, .082; o = stroke(f"{name}_link", [(a * math.cos(c), 0, b * math.sin(c)) for c in [2 * math.pi * k / 16 for k in range(16)]], .015, st, g, True, (x, 0, z)); o.rotation_euler.z = rad(90 * (i % 2))
    sign_at(G, 0); return G


def sign_at(S, t):
    """t 0 = OPEN ON CHRISTMAS .. 1 = OPEN NEW YEAR'S EVE / DOUBLE SHIFT; the lower edge swings up into the room and over in one move, a small swing at the end settles it. The far side is not rendered at all"""
    G = S.get("sign", S); u = max(0, min(1, t)); a = 180 * ease(u / .82) if u < .82 else 180 + 7 * math.sin((u - .82) / .18 * 2 * math.pi) * (1 - (u - .82) / .18); G["turn"].rotation_euler.x = -rad(a); G["t"] = t
    for o in G["front"]: o.hide_render = a > 100
    for o in G["back"]: o.hide_render = a < 80
    return a


# ---------------------------------------------------------------- take-out boxes
def takeout(name="tbox", parent=None, loc=(0, 0, 0), rot=0, s=1.0, tilt=(0, 0)):
    """white folded pail with a wire handle and two plain red bands. .84 wide, .80 high at s=1, origin = middle of the bottom"""
    src = bpy.data.objects.get("p6_box_master")
    if not src:
        src = empty("p6_box_master", (0, 0, -60)); wh = pmat("p6_boxwhite", "#E9E4D8", .55, .12, sss=.05); rd = pmat("p6_boxred", "#B8261C", .5, .1); h = .62
        block("pbx_body", (.66, .56, h), (0, 0, h / 2), wh, src, .035, 3, taper=(1.24, 1.24)); block("pbx_lid", (.80, .67, .05), (0, 0, h + .015), wh, src, .02, 2)
        for q in (-1, 1): block("pbx_flap", (.78, .40, .035), (0, q * .155, h + .085), wh, src, .012, 2, rot=(rad(-q * 22), 0, 0))
        block("pbx_tab", (.26, .05, .13), (0, 0, h + .17), wh, src, .015, 2)
        stroke("pbx_wire", [(.415 * math.cos(a), 0, h - .10 + .40 * math.sin(a)) for a in [math.pi * i / 20 for i in range(21)]], .014, P5.chrome(), src)
        for z_, h_ in ((.115, .085), (.215, .025)): k_ = lambda z: 1 + .24 * z / h; block("pbx_band", (.66 * k_(z_ - h_ / 2) + .008, .56 * k_(z_ - h_ / 2) + .008, h_), (0, 0, z_), rd, src, 0, 1, taper=(k_(z_ + h_ / 2) / k_(z_ - h_ / 2),) * 2)
        for o in src.children: o.hide_render = True
    o = SK.clone(src, loc, rot, name)
    for c in o.children: c.hide_render = False
    o.parent = parent; o.scale = (s,) * 3; o.rotation_euler = (rad(tilt[0]), rad(tilt[1]), rad(rot)); return o


def box_pile(x, y, face=1, seed=6, name="pile"):
    """buries a seated figure at (x, y) up to the chest; face = +1: he looks to +Y. Returns the boxes; B["fall"] = the ones still in the air"""
    r = random.Random(seed); B = dict(obj=empty(name), still=[], fall=[]); f = face
    def put(px, py, pz, a=14, tilt=4, key="still"): B[key].append(takeout(f"{name}_{len(B['still'])}{key[0]}", B["obj"], (x + px, y + f * py, pz), r.uniform(-a, a) + (0 if r.random() < .8 else 90), 1.0, (r.uniform(-tilt, tilt), r.uniform(-tilt, tilt))))
    for py, n, W in ((1.55, 3, 2), (2.45, 2, 2)):
        for i in range(-W, W + 1):
            for j in range(n - (abs(i) == W and py > 2)): put(i * .90 + r.uniform(-.04, .04), py + r.uniform(-.05, .05), j * .80, tilt=0 if j < n - 1 else 9)
    for i in (-1, 0, 1):      # on his lap, up to the chin
        for j in (0, 1): put(i * .88, .98 + .05 * abs(i), .87 + j * .80, tilt=0 if j == 0 else 7)
    for q in (-1, 1):
        for py, n in ((.62, 4), (-.28, 5)):
            for j in range(n): put(q * (2.02 + r.uniform(-.03, .05)), py, j * .80, tilt=0 if j < n - 1 else 7)
    for p, t in (((-1.16, .30, 2.53), (6, 24)), ((1.18, .34, 2.51), (-8, -20))): o = takeout(f"{name}_top", B["obj"], (x + p[0], y + f * p[1], p[2]), r.uniform(-30, 30), .92, t); B["still"].append(o)
    for p, t in (((-1.06, .75, 3.95), (40, 35)), ((1.12, .55, 4.05), (-35, 50)), ((-1.95, .90, 4.9), (120, 20))): o = takeout(f"{name}_air", B["obj"], (x + p[0], y + f * p[1], p[2]), r.uniform(-60, 60), .92, t); B["fall"].append(o)
    return B


def boxes_rain(S, X, Y):
    """the boxes that fall in shot s1. One lies there in frame 1, one is in the air; the next ones come in from the sides, under the letters; the rest from above when the whip-pan is on Leo. falling_at(S, sec) moves them"""
    P = []; r = random.Random(11)
    for i, (dx, dy, z, t0, side) in enumerate(((.92, 1.60, 2.40, -.90, 2), (-.92, 1.60, 2.40, -.23, -1.7), (1.82, 1.55, 2.40, .12, 2), (2.02, .62, 3.20, .45, 2), (-1.82, 1.55, 2.40, .72, 0), (-2.02, .62, 3.20, .95, 0), (1.95, -.28, 4.00, 1.20, 0), (-1.95, -.28, 4.00, 1.40, 0))):
        o = takeout(f"pile_r{i}", S["pile"]["obj"], (0, 0, 0), 0, .97); P.append((o, V(X + dx, Y + dy, z), t0, side, r.uniform(-12, 12), r.choice((-1, 1)) * r.uniform(150, 230)))
    S["rain"] = P; falling_at(S, 0)


def falling_at(S, t):
    """t = seconds from the first frame. A box flies .42 s, lands, hops once and lies still"""
    for o in S["pile"]["fall"]: o.hide_render = True; [setattr(c, "hide_render", True) for c in o.children]
    for o, e, t0, side, rot, spin in S["rain"]:
        T = .42; u = (t - t0) / T; vis = u > 0
        for c in o.children: c.hide_render = not vis
        q = max(0, min(1, u)); k = 1 - q; h = u - 1; hop = .10 * math.sin(math.pi * h / .5) if 0 < h < .5 else 0; o.location = e + V(side * .62 * k, 0, (1.5 * k if side else 3.4 * (1 - q * q)) + hop + (.5 * math.sin(math.pi * q) if side else 0)); w = k if u < 1 else 0; o.rotation_euler = (rad(spin * .5 * w), rad(spin * w + (5 * math.sin(math.pi * h / .5) if 0 < h < .5 else 0)), rad(rot + 40 * w))


# ---------------------------------------------------------------- the front window
def _tall_window(fn):
    """builds set_kit's restaurant with a front window that reaches up to z 6.36 (instead of 5.10), so that the sign hangs in the window above people"""
    old = SK.Wall
    class W6(old):
        def __init__(s, name, a, b, M, W, holes=(), *r, **k): old.__init__(s, name, a, b, M, W, [(p, q, c, 6.36) if name == "s" and p == 9.6 else (p, q, c, d) for p, q, c, d in holes], *r, **k)
        def window(s, a, b, c, d, mood): old.window(s, a, b, c, 6.36 if s.name == "s" else d, mood)
    SK.Wall = W6
    try: return fn()
    finally: SK.Wall = old


CAM_FRONT = dict(p1_sign=dict(eye=(.6, -4.6, 4.6), at=(2.60, SIGN["y"], 3.80), lens=33, fst=5.6), p1_talk=dict(eye=(2.4, -3.6, 4.7), at=(2.75, SIGN["y"], 3.36), lens=31, fst=5.6))
def snow(S, n=150, seed=2):
    """soft toy flakes between the window and the painted street. snow_at(S, t) moves them (t in seconds)"""
    m = glow("p6_flake", "#DCE8FF", .75); r = random.Random(seed); g = S["snow"] = empty("p6_snow", (0, 0, 0), S["walls"]["s"].g); S["flakes"] = []; me = None
    for i in range(n):
        o = E.sphere("p6_flake", 1, (0, 0, 0), m, g, seg=12) if me is None else bpy.data.objects.new("p6_flake", me)
        if me is None: me = o.data
        else: SK._link(o, g)
        o.scale = (r.uniform(.018, .042),) * 3; o.visible_shadow = False; S["flakes"].append((o, r.uniform(8.9, 15.3), r.uniform(.30, 1.15), r.uniform(0, 4.2), r.uniform(.35, .62), r.uniform(0, 6.28)))
    sl = pmat("p6_snowsill", "#C9D6EA", .9, 0, sss=.1); block("p6_sillsnow", (5.0, .30, .13), (12.1, .22, 2.96), sl, S["walls"]["s"].g, .06, 5); snow_at(S, 0)


def snow_at(S, t):
    for o, x, y, z, v, p in S["flakes"]: o.location = (x + .12 * math.sin(t * .9 + p), y, 2.3 + (z - v * t) % 4.2)


def front(S):
    """what window() and booth_night() share: bench away, sign on its bar, snow, glow of the sign"""
    s = S["walls"]["s"]; u = 14 - SIGN["x"]
    for o in bpy.data.objects:      # the bench and two tables under the window make room
        if o.name.startswith("bench_") or o.name.startswith(("table_w", "laid_w")): [setattr(q, "hide_render", True) for q in [o, *o.children_recursive]]
    d = -13 - SIGN["y"]; G = S["sign"] = sign(s.g, (u, d, SIGN["z"])); wd = s.W["dark"]; z = SIGN["z"] + 1.03; block("p6_hangbar", (3.7, .13, .13), (u, d, z), wd, s.g, .03)
    mk(S, "win_mom", SIGN["x"] + 1.45, SIGN["y"] + 1.30, 0); mk(S, "win_mom_talk", SIGN["x"] + 1.72, SIGN["y"] + 1.65, 172)
    for q in (-1, 1): block("p6_bracket", (.12, abs(d), .12), (u + q * 1.45, d / 2, z + .10), wd, s.g, .03)
    snow(S); [lamp(f"p6_signglow{i}", "AREA", (SIGN["x"], SIGN["y"] + 1.1, SIGN["z"] + zz), 9, c, 1.6, (SIGN["x"], SIGN["y"] - .6, SIGN["z"] + zz)) for i, (zz, c) in enumerate(((.4, (1, .34, .20)), (-.5, (.55, 1, .45))))]


def window(sign_t=0, boxes=True, **k):
    """the restaurant with night and snow outside the front window and the sign hanging in it. Marks: win_leo (sits low, looks into the room), win_mom (stands under the sign and faces it, reaches its lower edge).
    Cams: open (FIRST FRAME: sign large on top, Leo in the boxes below it), sign (sign alone), leo (whip-pan target), cover (Leo in the boxes under the sign), flip (Mom at the sign)"""
    PL.night_windows(); S = _tall_window(lambda: SK.restaurant(mood="evening", focus=(SIGN["x"], -9.5), **k)); s = S["walls"]["s"]
    front(S); wd = s.W["dark"]
    X, Y = SIGN["x"], -10.30; mk(S, "win_leo", X, Y, 180, .30, seat=.30);  block("p6_crate", (1.7, 1.2, .27), (X, Y - .1, .135), wd, None, .04)
    if boxes: S["pile"] = box_pile(X, Y, 1); boxes_rain(S, X, Y)
    S["cams"] = dict(**CAM_FRONT, open=dict(eye=(X, -1.0, 6.55), at=(X, SIGN["y"], 3.70), lens=45, fst=11), sign=dict(eye=(X, -5.6, 5.0), at=(X, SIGN["y"], SIGN["z"]), lens=39, fst=5.6), leo=dict(eye=(X + .1, -4.0, 3.6), at=(X, Y, 2.75), lens=47, fst=2.8), cover=dict(eye=(X, -1.6, 3.55), at=(X, Y - .4, 3.75), lens=56, fst=8), flip=dict(eye=(X + 2.6, -4.2, 4.3), at=(X + .2, SIGN["y"] + .4, 4.0), lens=42, fst=5.6))
    c = S["cams"]; c["s1a"], c["s1b"] = c["open"], c["leo"]; sign_at(S, sign_t); return S


def shoot(S, cam, tgt, name, heads=None, **over):
    """camera, focus and light on people. Restaurant scenes use the kit's clear_view and light, the kitchen places_ep5.shoot"""
    if "shell_p5" in S: return P5.shoot(S, cam, tgt, name, heads, **over)
    c = {**S["cams"][name], **over}; eye, at = V(*c["eye"]), V(*c["at"]); cam.location = eye; tgt.location = at; cam.data.lens = c["lens"]; cam.data.shift_y = 0; h = [Vector(p) for p in heads or [at]]; f = bpy.data.objects.new("p6_focus", None); bpy.context.scene.collection.objects.link(f); f.location = c.get("focus", h[0]); d = cam.data.dof; d.use_dof = True; d.focus_object = f; d.aperture_fstop = c.get("fst", 4)
    hid = SK.clear_view(S, [eye], h + [at], near=1.6); q, w, r, *_ = SK.MOOD[S["mood"]]["rig"]; L = SK.light(S, eye, sum(h, V(0, 0, 0)) / len(h), key=c.get("key", q * .8), fill=c.get("fill", w * .8), rim=c.get("rim", r * .8), side=c.get("side", -1)) if heads else []; return dict(hidden=hid, light=L)


# ---------------------------------------------------------------- the kitchen
TABLE = dict(x0=-4.0, x1=4.0, y0=-1.0, y1=.55, z=2.16)
def _shelf(g, x0, x1, y, z):
    """the bowl shelf of Episode 2 (room2.shelf_row)"""
    block("p6_shelf", (x1 - x0, .46, .06), ((x0 + x1) / 2, y, z), steel(), g, .015); bw = pmat("k2_bowl", "#D6D0C4", .4, .3); n = int((x1 - x0) / .52)
    for i in range(n):
        for k in range(2 + (i * 7) % 3): E.cyl("p6_b", .19, .09, (x0 + .3 + i * (x1 - x0 - .5) / max(1, n - 1), y, z + .09 + k * .10), bw if i % 4 != 3 else pmat("k2_red", "#A8302A", .4, .3), g, seg=28, bevel=.03)


def _ticket(g, x, z, w, h, title, col, tilt):
    def f(d, W, H, im, title=title, col=col):
        im.paste(col, (0, 0, W, H)); F = P5._fit(d, title, "arialbd.ttf", W * .74, H * .10); P5._mid(d, W / 2, H * .13, title, F, (50, 44, 40))
        for i in range(5): y = H * (.30 + .13 * i); d.rounded_rectangle([W * .12, y, W * (.70 - .1 * (i % 3)), y + H * .03], 5, fill=(70, 62, 58)); d.rounded_rectangle([W * .80, y, W * .88, y + H * .03], 4, fill=(196, 40, 32))
    o = quad("p6_ticket", w, h, (x, -.05, z), P5._pic(P5.art("ticket", w, h, f, title, col, px=600), .05, .85), g); o.rotation_euler.y = rad(tilt); return o


def bucket(name, parent, loc, rot=0):
    """white soy sauce bucket with its own plain label on two sides. radius .40, 1.16 high with the lid"""
    g = empty(name, loc, parent); g.rotation_euler.z = rad(rot); wh = pmat("p6_bucket", "#D9D2C0", .42, .25, sss=.05); rd = pmat("p6_bucketlid", "#9E231A", .4, .25); r0, r1, h = .345, .395, 1.04
    PA.lathe(name + "_b", [(0, 0), (r0 - .03, 0), (r0, .03), (r1, h - .03), (r1, h), (0, h)], wh, g); PA.lathe(name + "_l", [(0, h + .10), (r1 - .02, h + .10), (r1 + .035, h + .07), (r1 + .035, h - .05), (r1 + .005, h - .06)], rd, g); E.cyl(name + "_r", r1 + .012, .035, (0, 0, h - .16), wh, g, seg=48, bevel=.01)
    def f(d, W, H, im):
        im.paste((246, 234, 204), (0, 0, W, H)); d.rectangle([0, 0, W, H * .07], fill=(158, 35, 26)); d.rectangle([0, H * .93, W, H], fill=(158, 35, 26))
        for t, y in (("SOY", .33), ("SAUCE", .69)): P5._mid(d, W / 2, H * y, t, P5._fit(d, t, "ariblk.ttf", W * .84, H * .30), (58, 24, 14))
    arc = rad(104); n = 20; z0, z1 = .16, .78; ra = lambda z: r0 + (r1 - r0) * z / h + .006; m = P5._pic(P5.art("soy", ra(.5) * arc, z1 - z0, f, px=900), .03, .5, .2)
    for q in (0, 180): A_ = [-arc / 2 + arc * i / n for i in range(n + 1)]; o = SK._mesh(name + "_lab", [(ra(z) * math.sin(a), -ra(z) * math.cos(a), z) for z in (z0, z1) for a in A_], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], m, g, None, [(i / n, v) for v in (0, 1) for i in range(n + 1)]); o.rotation_euler.z = rad(q)
    stroke(name + "_h", [(.44 * math.cos(a), -.05 - .30 * math.sin(a), h - .12 - .26 * math.sin(a)) for a in [math.pi * i / 20 for i in range(21)]], .016, P5.chrome(), g); return g


DOUGH = "#E8D3A4"
def wrapper_stack(name, parent, loc, n=10, s=.42, seed=0, rot=0):
    """n raw wrappers on top of each other (each .016), square s"""
    r = random.Random(seed); g = empty(name, loc, parent); g.rotation_euler.z = rad(rot); K.boxes(name + "_m", [(r.uniform(-.012, .012), r.uniform(-.012, .012), .008 + .018 * i, s, s, .013) for i in range(n)], pmat("p6_dough", DOUGH, .75, .02, sss=.15), g, .004); g["h"] = .018 * n; return g


def wrapper_tray(name="wtray", parent=None, loc=(0, 0, 0), rot=0, w=2.40, d=1.36):
    """the giant metal tray: 15 stacks of 20 = 300 wrappers. Origin = middle of the underside; grips at both short sides"""
    g = empty(name, loc, parent); g.rotation_euler.z = rad(rot); g["w"], g["d"] = w, d; st = steel(); K.slab(name + "_f", w, d, .035, st, g, .10, .012, (0, 0, 0), flat=True)
    for x, y, a, b in ((0, d / 2 - .03, w - .1, .06), (0, -d / 2 + .03, w - .1, .06), (-w / 2 + .03, 0, .06, d - .1), (w / 2 - .03, 0, .06, d - .1)): block(name + "_e", (a, b, .15), (x, y, .085), st, g, .025)
    for q in (-1, 1): stroke(name + "_h", [(q * (w / 2 - .01), -.26, .12), (q * (w / 2 + .12), -.24, .15), (q * (w / 2 + .12), .24, .15), (q * (w / 2 - .01), .26, .12)], .03, st, g); K.grip(g, (q * (w / 2 + .12), 0, .15), (0, 1, 0), (-q, 0, 0))
    for i in range(5):
        for j in range(3): wrapper_stack(f"{name}_s{i}{j}", g, ((i - 2) * .445, (j - 1) * .425, .036), 20, .405, i * 3 + j)
    return g


def wrappers_at(S, n):
    """how many of the 15 raw stacks still lie on the tray: 15 = 0/300, 6 = 180/300, 0 = 300/300"""
    for i in range(15):
        for o in S["tray"].children:
            if o.name.startswith(f"wtray_s{i // 3}{i % 3}"): [setattr(c, "hide_render", i >= n) for c in o.children_recursive]


def rangoon(name="rangoon", parent=None, loc=(0, 0, 0), rot=0, s=1.0):
    """folded crab rangoon: four corners pinched up into a point. About .46 wide, .30 high"""
    me = bpy.data.meshes.get("p6_rangoon")
    if not me:
        P, F = [], []; na, nr = 48, 12
        for j in range(nr + 1):
            u = j / nr
            for i in range(na):
                a = 2 * math.pi * i / na; c = abs(math.cos(2 * a)) ** 3.0; R_ = .135 + .125 * c      # corners at 0, 90 ...
                if u < .22: q = u / .22; rr, z = R_ * (.80 + .20 * q), .05 * q
                else: q = (u - .22) / .78; rr = R_ * ((1 - q) ** (1.0 + .5 * c)) + .018 * (1 - q); z = .05 + (.20 + .05 * c) * (q ** (1.25 - .5 * (1 - c)))
                P.append((rr * math.cos(a), rr * math.sin(a), z))
        F = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nr) for i in range(na)] + [tuple(range(na))[::-1], tuple(nr * na + i for i in range(na))]
        o = SK._mesh("p6_rangoon", P, F, pmat("p6_dough2", "#E6BE78", .5, .12, sss=.15, mottle=.10), None); me = o.data; me.name = "p6_rangoon"; bpy.data.objects.remove(o)
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); SK._link(o, parent); o.location = loc; o.rotation_euler.z = rad(rot); o.scale = (s,) * 3; return o


def rangoon_tray(name="rtray", parent=None, loc=(0, 0, 0), w=1.36, d=1.30):
    g = empty(name, loc, parent); K.slab(name + "_f", w, d, .03, steel(), g, .08, .01, flat=True); r = random.Random(3); D = dict(obj=g, items=[])
    for x, y, a, b in ((0, d / 2 - .02, w - .1, .04), (0, -d / 2 + .02, w - .1, .04), (-w / 2 + .02, 0, .04, d - .1), (w / 2 - .02, 0, .04, d - .1)): block(name + "_e", (a, b, .09), (x, y, .05), steel(), g, .015)
    for lay, m in enumerate((4, 3, 2, 1)):
        for j in range(m):
            for i in range(m): D["items"].append(rangoon(f"{name}_{len(D['items'])}", g, ((i - (m - 1) / 2) * .30, (j - (m - 1) / 2) * .29, .032 + lay * .20), r.uniform(-12, 12) + 45))
    rangoons_at(D, 16); return D


def rangoons_at(D, n):
    """how many of the 30 lie on the tray: 0 .. 30 (0 = 0/300, 18 = 180/300, 30 = 300/300)"""
    for i, o in enumerate(D["items"]): o.hide_render = i >= n


SCREENS = {"14": ("14", .06, 0), "165": ("165", .66, 0), "250": ("250", 1.0, 0), "saved": ("250", 1.0, 1)}
def screen(key):
    n, part, sv = SCREENS[key]; w, h = 1.55, .91
    def f(d, W, H, im, n=n, part=part, sv=sv):
        im.paste((246, 242, 232), (0, 0, W, H)); d.rectangle([0, 0, W, H * .64], fill=(20, 34, 84)); F = P5._fit(d, "WHY YALE?:", "ariblk.ttf", W * .86, H * .19); P5._mid(d, W / 2, H * .17, "WHY YALE?:", F, (250, 248, 240))
        a, b = f"{n} / 250", " WORDS"; G = P5._fit(d, a + b, "ariblk.ttf", W * .90, H * .20); wa, wb = d.textlength(a, font=G), d.textlength(b, font=G); x = (W - wa - wb) / 2; y = H * .33; d.text((x, y), a, font=G, fill=(255, 204, 40)); d.text((x + wa, y), b, font=G, fill=(250, 248, 240))
        if sv: d.rounded_rectangle([W * .20, H * .70, W * .80, H * .95], int(H * .05), fill=(34, 140, 66)); P5._mid(d, W * .56, H * .825, "SAVED", P5._fit(d, "SAVED", "ariblk.ttf", W * .36, H * .15), (255, 255, 255)); d.line([(W * .26, H * .83), (W * .295, H * .885), (W * .355, H * .765)], fill=(255, 255, 255), width=int(H * .03), joint="curve")
        else:
            L = [.92, .86, .90, .60]; tot = sum(L) * part
            for i, q in enumerate(L):
                k = min(q, max(0, tot)); tot -= q
                if k > .01: d.rounded_rectangle([W * .05, H * (.70 + .07 * i), W * (.05 + k * .96), H * (.725 + .07 * i)], 6, fill=(120, 118, 122))
    return P5.art("whyyale", w, h, f, key, px=1550)


def laptop(name="lap", parent=None, loc=(0, 0, 0), rot=180, key="14"): g = K.get("laptop", id=name, parent=parent, loc=loc, rot=rot, picture=screen("14"), open=106, glow=.62); g["key"] = "14"; laptop_set(g, key); return g


def laptop_set(g, key):
    """14 | 165 | 250 | saved. Swaps the picture (one state per scene file, or one laptop per state shown in turn with hide_render)"""
    o = next(c for c in g.children_recursive if c.name.startswith(g.name + "_screen"))
    for n in o.data.materials[0].node_tree.nodes:
        if n.type == "TEX_IMAGE": n.image = bpy.data.images.load(screen(key), check_existing=True)


def cheese_bowl(name="cheese", parent=None, loc=(0, 0, 0)):
    g = K.get("bowl", id=name, parent=parent, loc=loc, food=None, r=.40, s=.80); m = pmat("p6_cheese", "#F3EDDF", .45, .15, sss=.2); PL.balls(name + "_c", [((0, 0, 0), .24), ((.14, .05, .02), .17), ((-.13, .08, .02), .18), ((.02, -.13, .03), .17), ((.02, .02, .14), .14)], m, g, (0, 0, .28)); return g


def wok(g, x, y, z):
    """round pan with one long handle, on its burner. S["flame"] hangs in it"""
    dk = pmat("p6_wok", "#26282C", .36, .3, metallic=.35); w = empty("p6_wok", (x, y, z), g); PA.lathe("p6_wok_b", [(0, .02), (.30, .04), (.58, .17), (.80, .40), (.83, .43), (.80, .44), (.56, .21), (.28, .08), (0, .06)], dk, w); E.cyl("p6_wok_h", .07, .95, (0, -1.18, .55), R.wood("p5_ctrwood", "#6B4026", "#855433", .45, .2, "Z", .7), w, rot=(rad(76), 0, 0), seg=20, bevel=.03); E.cyl("p6_wok_ring", .52, .10, (0, 0, -.02), P5.black(), w, seg=40, bevel=.02)
    r = random.Random(5); [PL.balls(f"p6_veg{i}", [((0, 0, 0), .09), ((.08, .02, .01), .07)], pmat("p6_veg" + c, c, .4, .2), w, (r.uniform(-.35, .35), r.uniform(-.35, .35), .17 + r.uniform(0, .05))) for i, c in enumerate(("#5E9A3E", "#D8742A", "#E3C46A", "#5E9A3E", "#C8402A", "#E3C46A", "#D8742A", "#5E9A3E"))]; return w


def _tongue(name, parent, r, h, mat, seed):
    """one rounded toy flame, leaning a little"""
    n, m = 24, 14; P = []; q = seed * 1.7
    for j in range(m + 1): u = j / m; rr = r * (math.sin(math.pi * min(1, (u * .92 + .08)) ** .62)) * (1 - .12 * u); ox = .16 * h * u * u * math.sin(q + 2.2 * u); oy = .10 * h * u * u * math.cos(q); P += [(ox + rr * math.cos(2 * math.pi * i / n), oy + rr * math.sin(2 * math.pi * i / n), h * u) for i in range(n)]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; o = SK._mesh(name, P, F, mat, parent); o.visible_shadow = False
    for p in o.data.polygons: p.use_smooth = True
    return o


def flames(S, w):
    g = S["flame"] = empty("p6_flame", (0, 0, .16), w); S["tongues"] = []; C = [glow("p6_fl_o", "#FF3C00", .85, base="#5A1400"), glow("p6_fl_y", "#FF8A00", .95, base="#6A3000"), glow("p6_fl_w", "#FFD23C", 1.0, base="#8A6010")]
    for i, (x, y, r, h, c) in enumerate(((0, .10, .42, 2.5, 0), (-.40, .06, .28, 1.75, 0), (.42, .04, .30, 1.95, 0), (-.12, -.16, .27, 1.75, 1), (.24, -.18, .23, 1.35, 1), (-.42, -.16, .16, .95, 1), (.03, -.36, .16, 1.0, 2))): o = _tongue(f"p6_fl{i}", g, r, h, C[c], i); o.location = (x, y, 0); S["tongues"].append((o, i))
    S["flame_light"] = lamp("p6_flamelight", "POINT", (0, -.9, 1.5), 0, (1, .50, .16), .5, parent=w); flame_at(S, 0, .35)


def flame_at(S, t, power=1.0):
    """t = seconds (flicker, about 3 soft waves a second), power 0 = out .. .35 = small fire .. 1 = shooting up to 2.5 above the wok"""
    p = max(0, min(1.15, power))
    for o, i in S["tongues"]: k = p * (1 + .10 * math.sin(6.28 * 2.7 * t + i * 2.1) + .05 * math.sin(6.28 * 4.1 * t + i)); o.scale = (.55 + .45 * p, .55 + .45 * p, max(.001, k)); o.rotation_euler.z = .5 * math.sin(t * 5 + i); o.hide_render = p < .03
    S["flame_light"].data.energy = 95 * p * (1 + .08 * math.sin(6.28 * 2.7 * t))


def steam(S):
    """soft clouds of the kit's steam over wok, pot and counter. steam_at(S, sec, power): they rise, grow and fade without a jump"""
    S["steam"] = []; y = S["size"][3] - 1.7 if len(S["size"]) > 4 else 2.7
    for i, (x, y_, z, w) in enumerate(((3.8, 3.0, 2.6, 1.7), (5.4, 3.1, 2.8, 1.3), (1.1, 3.2, 2.3, 1.9), (-1.6, 3.2, 2.3, 1.8), (-4.0, 3.2, 2.3, 1.6), (2.4, 2.9, 2.4, 1.5))):
        for k in range(2): o = K.get("steam", id=f"p6_steam{i}{k}", loc=(x, y_, z), w=w * 1.5, h=2.7, a=.80); S["steam"].append((o, V(x, y_, z), i * .37 + k * .5))
    steam_at(S, 0, 0)


def steam_at(S, t, power=1.0):
    """t = seconds, one breath of steam lives 3 s. power 0 = none (default of kitchen()), 1 = full (w1 to w3)"""
    for o, p, ph in S["steam"]:
        u = (t / 3 + ph) % 1; b = math.sin(math.pi * u) * power; o.location = p + V(.25 * math.sin(6.28 * (u + ph)), 0, 1.9 * u); o.scale = (.45 + .75 * u,) * 2 + ((.3 + .8 * math.sin(math.pi * u) ** .5) * max(.001, power),)
        for c in [o, *o.children_recursive]: c.hide_render = b < .12


def printer_at(S, t, which="printer2", rate=3.2):
    """order printer shoots paper in three pushes a second. t = seconds; .7 of paper hangs out at t 0. which = printer (back counter) or printer2 (beside the laptop, setup early)"""
    n = math.floor(t * 3); f = min(1, (t * 3 - n) / .72); props_desk.receipt_set(S[which], (.75 if which == "printer2" else 2.2) + rate / 3 * (n + ease(f)))


def tray_at(S, t):
    """the slam of s5: t 0 = the tray is up in Mom's hands (1.1 above the table), 1 = on the table; 1 .. 1.6 one small hop with the stacks"""
    o = S["tray"]; r = o["r"] = o.get("r", list(o.location)); u = max(0, min(1, t)); h = (t - 1) / .6; o.location = Vector(r) + V(0, .10 * (1 - u), 1.1 * (1 - u ** 2.6) + (.05 * math.sin(math.pi * h) if 0 < h < 1 else 0)); o.rotation_euler = (rad(9 * (1 - u)), 0, 0)
    for c in o.children:
        if "_s" in c.name and c.type == "EMPTY": c["z"] = c.get("z", c.location.z); c.location.z = c["z"] + (.07 * math.sin(math.pi * h) if 0 < h < 1 else 0)


def grease(S):
    """the drop of m4 with its splash on the trackpad of S["laptop"]"""
    m = pmat("p6_grease", "#B9720F", .08, .5, sss=.1); g = S["grease"] = empty("p6_grease", (0, -1.14 * .30, .075), S["laptop"]); d = E.sphere("p6_drop", 1, (0, 0, 0), m, g, seg=28); tip = PA.lathe("p6_droptip", [(0, .19), (.018, .13), (.05, .07), (.075, .01), (.05, -.05), (0, -.075)], m, g, n=28)
    sp = PL.balls("p6_splash", [((0, 0, 0), .105), ((.10, .03, 0), .07), ((-.09, .05, 0), .075), ((.02, -.10, 0), .065), ((-.05, -.08, 0), .05), ((.16, -.06, 0), .03), ((-.17, -.02, 0), .028), ((.06, .15, 0), .026)], m, g, (0, 0, 0)); L = []; r = random.Random(3)
    for i in range(9): a = 6.283 * i / 9 + r.uniform(-.2, .2); L.append((E.sphere("p6_spray", r.uniform(.014, .026), (0, 0, 0), m, g, seg=14), a, r.uniform(.20, .42), r.uniform(.14, .34)))
    S["grease_p"] = (d, tip, sp, L); grease_at(S, -1); return g


def grease_at(S, t):
    """t = seconds from the hit. -.35 .. 0 the drop falls, 0 .. .3 splash and spray, then the puddle stays"""
    d, tip, sp, L = S["grease_p"]; f = -.35 < t < 0; d.hide_render = True; tip.hide_render = not f; tip.location = (0, 0, 1.5 * (1 - (1 + t / .35) ** 2) + .08 if f else 0); sp.hide_render = t < 0; u = max(0, min(1, t / .16)); k = ease(u) * (1 + .18 * math.sin(math.pi * max(0, min(1, (t - .10) / .2)))); sp.scale = (max(.01, k),) * 2 + (.16 + .5 * (1 - u),)
    for o, a, R_, h in L: q = t / .30; o.hide_render = not 0 <= q < 1; o.location = (R_ * q * math.cos(a), R_ * q * math.sin(a), max(.012, 4 * h * q * (1 - q)))


def phone_at(S, t, ring=True):
    """t = seconds: the handset jumps and shakes for .7 s, rests .3 s"""
    h = S["phone"]["handset"]; h["r"] = h.get("r", list(h.location)); a = ring and (t % 1.0) < .7; k = math.sin(math.pi * min(1, (t % 1.0) / .7)) if a else 0; h.location = Vector(h["r"]) + V(.018 * math.sin(t * 95), -.045 * k, .05 * k * abs(math.sin(t * 60))); h.rotation_euler.y = rad(7 * k * math.sin(t * 75))


def kitchen(screen_key="14", count=16, setup="late"):
    """prep line of the restaurant kitchen: tiles, red band, tickets, bowls and steel of Episode 2's back kitchen, with a long prep table, wok station, wall phone and printer.
    Marks, cams and spots: NOTES.md"""
    x0, x1, y0, y1, h = -6.4, 6.4, -6.5, 4.4, 7.2; t1 = R.grid_mat("k2_tile", "#A39A8A", "#8E8474", (.62, .31), .016, "#837C70", "brick", .4, .15, (0, 2)); red = pmat("k2_redband", "#7E1410", .5, .1)
    S = P5.shell("kitchen", x0, x1, y0, y1, h, t1, t1, 5.55, R.grid_mat("k2_ftile", "#6B3A28", "#59301F", (.9, .9), .02, "#3A221A", True, .5, .1, (0, 1)), "#5B3A26", red); S["shell_p5"] = 1; W = SK.woods(SK.MOOD["kitchen"]); st = steel(); dk = dark(); n = S["walls"]["n"]["g"]
    block("p6_band", (x1 - x0, .13, .36), (-x0, -.075, 5.55), red, n, .02); block("p6_crown", (x1 - x0, .4, .5), (-x0, -.2, 6.9), W["dark"], n, .03); [block("p6_beam", (.4, 11, .4), (x, -1, 6.98), W["dark"], None, .03).__setattr__("visible_shadow", False) for x in (-3.6, 0, 3.6)]
    # prep table
    T = TABLE; g = S["desk"] = empty("p6_prep"); a, b, c, d, z = T["x0"], T["x1"], T["y0"], T["y1"], T["z"]; cx, cy = (a + b) / 2, (c + d) / 2; block("p6_top", (b - a, d - c, .09), (cx, cy, z - .045), st, g, .025); block("p6_apron", (b - a - .06, .05, .30), (cx, c + .05, z - .22), st, g, .02); block("p6_apron2", (b - a - .06, .05, .30), (cx, d - .05, z - .22), st, g, .02); block("p6_under", (b - a - .5, d - c - .3, .06), (cx, cy, .55), st, g, .02)
    [E.cyl("p6_leg", .075, z - .1, (x, y, (z - .1) / 2), st, g, seg=20) for x in (a + .2, cx, b - .2) for y in (c + .18, d - .18)]; [E.cyl("p6_pot", .42, .62, (x, cy, .90), st if i % 2 else dk, g, seg=36, bevel=.04) for i, x in enumerate((-3.1, -2.0, -.9, 1.1, 2.3, 3.2))]
    # back line
    k = S["groups"]["back"] = empty("p6_back", (0, y1, 0)); block("p6_ctr", (8.2, 1.0, .10), (-2.25, -.52, 2.12), st, k, .02); block("p6_ctrb", (8.0, .88, 2.0), (-2.25, -.48, 1.02), dk, k, .02); [block("p6_cdoor", (1.24, .05, 1.5), (-5.6 + i * 1.33, -.95, 1.05), st, k, .03) for i in range(6)]
    _shelf(k, -.9, 1.8, -.26, 3.35); _shelf(k, -.9, 1.8, -.26, 4.25)
    r = random.Random(4); block("p6_rail", (3.6, .09, .10), (-3.75 - x0, -.05, 5.02), st, n, .02)
    for i, (t, q) in enumerate((("TABLE 4", 1), ("ORDER 31", 0), ("ORDER 32", 0), ("TABLE 9", 1), ("ORDER 33", 0))): _ticket(n, -3.75 - x0 - 1.42 + i * .71, 4.60 - .02 * (i % 2), .60, .78, t, (242, 206, 96) if q else (244, 238, 222), r.uniform(-3, 3))
    wx = S["wx"] = 4.35; block("p6_range", (3.7, 1.35, 2.0), (wx, -.72, 1.0), st, k, .05); block("p6_rangef", (3.4, .05, 1.0), (wx, -1.41, 1.0), dk, k, .03); [E.cyl("p6_knob", .11, .12, (wx - 1.2 + i * .8, -1.45, 1.78), pmat("k2_red", "#A8302A", .4, .3), k, rot=(rad(90), 0, 0), seg=24, bevel=.03) for i in range(4)]
    block("p6_hood", (3.9, 1.7, .62), (wx, -.85, 6.0), st, k, .08, taper=(.80, .80)); block("p6_hoodl", (3.95, 1.75, .12), (wx, -.86, 5.66), st, k, .03); S["wok"] = wok(k, wx - .55, -.80, 2.10); flames(S, S["wok"]); E.cyl("p6_pot2", .48, .66, (wx + 1.10, -.70, 2.36), st, k, seg=40, bevel=.05); E.cyl("p6_pot2l", .50, .06, (wx + 1.10, -.70, 2.72), st, k, seg=40, bevel=.02); E.sphere("p6_pot2k", .08, (wx + 1.10, -.70, 2.80), dk, k)
    block("p6_panrail", (2.4, .08, .08), (-.4, -.42, 5.42), dk, k, .02)
    for i, q in enumerate((.34, .40, .30, .36)):      # hanging pans
        p = empty("p6_pan", (-1.3 + i * .62, -.42, 5.36), k); block("p6_panh", (.07, .04, .46), (0, 0, -.23), dk, p, .015); PA.lathe("p6_panb", [(0, 0), (q * .55, 0), (q * .60, .05), (q * .57, .05), (0, .02)], dk if i % 2 else st, p, (0, .02, -.44 - q * .55)).rotation_euler.x = rad(90)
    S["phone"] = SK.wall_phone(SimpleNamespace(g=n), -5.25 - x0 + .0, 3.75); S["phone"]["obj"].scale = (1.15,) * 3; pr = S["printer"] = K.get("receipt_printer", id="p6_printer", parent=k, loc=(-3.55, -.48, 2.17), drop=2.15, edge=.60, s=1.0); props_desk.receipt_set(pr, 2.2); [setattr(o, "visible_shadow", False) for o in bpy.data.objects if o.name.startswith(("p6_band", "p6_crown"))]
    # on the prep table. early (s2 to s6): printer beside the laptop, tray right next to it, no buckets, no finished rangoons. late (m1 to w3): laptop between the two buckets
    if setup == "early":
        S["laptop"] = laptop("lap", None, (1.0, -.10, z), 180, screen_key); S["tray"] = wrapper_tray("wtray", None, (-1.68, -.20, z)); S["stack"] = [wrapper_stack("p6_raw0", None, (-.08, .10, z), 14, .40, 40), wrapper_stack("p6_raw1", None, (-.08, -.40, z), 9, .40, 41, 6)]
        S["printer2"] = K.get("receipt_printer", id="p6_printer2", loc=(2.34, -.22, z), rot=180, drop=2.16, edge=.80, s=1.0, seed=8, first=31); printer_at(S, 0)
    else:
        S["buckets"] = [bucket("p6_soyA", None, (-.52, -.12, z), 0), bucket("p6_soyB", None, (1.92, -.12, z), 0)]; S["laptop"] = laptop("lap", None, (.70, -.10, z), 180, screen_key); S["tray"] = wrapper_tray("wtray", None, (-2.72, -.20, z)); S["cheese"] = cheese_bowl("cheese", None, (-1.18, -.62, z)); S["loose"] = wrapper_stack("p6_single", None, (-1.17, .15, z), 1); S["rangoons"] = rangoon_tray("rtray", None, (3.05, -.20, z)); rangoons_at(S["rangoons"], count); wrappers_at(S, round(15 * (1 - count / 30)))
    P5._lamp = None; q = lamp("p6_k_top", "AREA", (0, .6, 6.7), 300, (1, .86, .68), 4.2, (0, .6, 0)); lamp("p6_k_back", "AREA", (-1.5, 1.6, 6.3), 90, (1, .78, .52), 2.6, (-1.5, 4.4, 3.4)); lamp("p6_k_hood", "AREA", (wx, 3.4, 5.5), 50, (1, .74, .44), 1.4, (wx, 3.5, 2.2))
    mk(S, "leo", 0, 1.24, 0); mk(S, "leo_early", 1.0, 1.24, 0); mk(S, "mom_tray", -1.68, 1.32, 14); mk(S, "leo_dual", -.10, 1.24, 0); mk(S, "leo_buckets", .15, 1.24, 0); mk(S, "mom_shoulder", -1.62, 2.30, 12); mk(S, "mom_slam", -2.72, 1.30, 12); mk(S, "mom_counter", 2.15, 2.20, -10); mk(S, "grandpa", -2.45, 1.62, 6); [mk(S, f"mei_{i}", x, -3.6, 90) for i, x in enumerate((-6.0, -1.55, 1.0, 6.0))]; mk(S, "phone_reach", -5.1, 2.35, 180)
    S["spots"].update(table=(0, -.2, z), laptop=(.70, -.10, z), fold=(-1.17, .15, z), tray=(-2.72, -.20, z), rangoons=(3.05, -.20, z), wok=(wx - .55, y1 - .8, 2.5), phone=(-5.25, y1 - .3, 3.75), printer=(-3.55, y1 - .48, 2.57))
    S["cams"].update(line=dict(eye=(.1, -8.9, 5.9), at=(.1, .5, 3.15), lens=47, fst=4), wide=dict(eye=(.6, -15.0, 5.3), at=(.6, .6, 3.05), lens=43, fst=8), laptop=dict(eye=(.45, 2.85, 4.35), at=(.70, -.30, 2.72), lens=44, fst=8, focus=(.70, -.6, 2.8)), wok=dict(eye=(2.6, -2.6, 4.3), at=(wx - .5, y1 - .8, 3.9), lens=38, fst=5.6, focus=(wx - .55, y1 - .8, 3)),
        phone=dict(eye=(-4.6, -1.0, 4.0), at=(-5.0, y1 - .3, 3.85), lens=48, fst=4, focus=(-5.25, y1 - .4, 3.75)), printer=dict(eye=(-2.9, .1, 3.9), at=(-3.55, y1 - .7, 2.45), lens=42, fst=4, focus=(-3.55, y1 - .7, 2.6)), props=dict(eye=(-1.9, -5.6, 5.6), at=(-1.75, -.25, 2.25), lens=44, fst=11), rangoons=dict(eye=(2.9, -4.6, 4.9), at=(2.9, -.2, 2.3), lens=58, fst=8), table=dict(eye=(-.1, -7.4, 7.0), at=(-.1, -.2, 2.2), lens=34, fst=11))
    e = setup == "early"; lx = 1.0 if e else .70; c = S["cams"]; c["m1"], c["m2"] = c["wok"], c["phone"]
    c.update(s2=dict(eye=(1.30, 5.3, 5.0), at=(1.34, -.25, 2.36), lens=43, fst=8, focus=(1.0, -.6, 2.8), hide=("back",)), s3=dict(eye=(1.25, -6.7, 4.9), at=(1.30, .9, 3.30), lens=46, fst=4), s5=dict(eye=(-.35, -9.6, 5.5), at=(-.35, .7, 3.15), lens=43, fst=5.6), s6=dict(eye=(.75, -7.6, 5.0), at=(.80, .9, 3.35), lens=44, fst=4), s6_end=dict(eye=(.85, -5.9, 4.8), at=(.95, .9, 3.50), lens=46, fst=4),
        s4=dict(eye=(1.55, 2.30, 3.55), at=(1.55, .02, 2.66), lens=74, fst=11, focus=(1.55, .02, 2.66)), m3=dict(eye=(-.45, -8.0, 5.5), at=(-.55, .8, 3.20), lens=44, fst=4), m4=dict(eye=(lx + .10, 2.05, 3.75), at=(lx, .20, 2.42), lens=58, fst=5.6, focus=(lx, .24, 2.25)), m5=dict(eye=(-.05, -6.4, 4.7), at=(-.05, 1.0, 3.50), lens=43, fst=4), r1=dict(eye=(.10, -5.4, 4.3), at=(0, 1.0, 3.86), lens=92, fst=5.6),
        r2=dict(eye=(.35, -7.9, 5.9), at=(.35, .3, 3.02), lens=46, fst=5.6), w1=dict(eye=(-.15, -12.6, 5.5), at=(-.15, .6, 3.00), lens=42, fst=11), w2=dict(eye=(-.35, -6.9, 4.6), at=(.05, 1.0, 3.55), lens=46, fst=4), w3=dict(eye=(-2.2, -5.6, 4.7), at=(-2.42, 1.5, 3.55), lens=46, fst=3.5))
    steam(S); return P5.finish(S)


# ---------------------------------------------------------------- small props
def aspen_phone(name="p6_aspen", parent=None, loc=(1.55, .02, TABLE["z"]), rot=180, s=1.0):
    """the phone of s4: classmates in matching pajamas by the fire, tree, skier, caption "Merry Xmas from Aspen". Picture tex/aspen.png is made by aspen.py. No app, no logo. A kit phone, act_kit can hold it"""
    o = K.get("phone", id=name, s=s, picture=os.path.join(TX, "aspen.png"), case="#2B3140", glow=.80); o.parent = parent; o.location = loc; o.rotation_euler = (rad(-14 if rot == 180 else 0), 0, rad(rot)); return o


def flat_stack(name="p6_flat", parent=None, loc=(0, 0, 0), rot=0, n=34):
    """tall stack of flat, still unfolded take-out boxes with two strings. 1.08 x .82, n x .058 high (34 = 1.97). Origin = middle of the underside, grips under both short sides. dropped_at(o, t) lets it fall"""
    g = empty(name, loc, parent); g.rotation_euler.z = rad(rot); r = random.Random(9); wh = pmat("p6_boxwhite", "#E9E4D8", .55, .12, sss=.05); rd = pmat("p6_boxred", "#B8261C", .5, .1); h = .058
    for i in range(n): w = (r.uniform(-.022, .022), r.uniform(-.018, .018)); block(name + "_c", (1.08, .82, .050), (*w, h * (i + .5)), wh, g, .010, 2, rot=(0, 0, rad(r.uniform(-1.6, 1.6)))); i % 2 == 0 and block(name + "_e", (1.084, .824, .012), (*w, h * (i + .5)), rd, g, 0, 1)
    H = h * n; tw = pmat("p6_twine", "#8A6A3E", .8, 0); [stroke(name + "_t", [(x, y, z) for y, z in ((-.445, .0), (-.445, H + .012), (.445, H + .012), (.445, .0))], .012, tw, g, True) for x in (-.26, .26)]; g["h"] = H
    for q in (-1, 1): K.grip(g, (q * .50, -.10, .0), (0, 1, 0), (0, 0, 1), "palm")
    return g


def dropped_at(o, t, high=.85):
    """t 0 = held `high` above its place, 1 = lands, 1 .. 1.7 squash, small hop and still"""
    r = o["r"] = o.get("r", list(o.location)); u = max(0, min(1, t)); h = (t - 1) / .7; w = math.sin(math.pi * h) * (1 - h) if 0 < h < 1 else 0; o.location = Vector(r) + V(0, 0, high * (1 - u * u) + .05 * max(0, w)); o.scale.z = 1 - .05 * w * (h < .4); o.rotation_euler.y = rad(1.6 * w)


def menus(name="p6_menus", parent=None, loc=(0, 0, 0), n=5):
    """a pile of the restaurant's red menus for Mei, upright, front -Y, .98 x 1.32 x s. Carried in front of the belly or under the arm; S["grips"] from the front one"""
    g = empty(name, loc, parent); r = random.Random(2)
    for i in range(n): m = K.get("menu", id=f"{name}{i}", title="MENU", s=.62); m.parent = g; m.location = (r.uniform(-.03, .03), i * .045, r.uniform(-.02, .03)); m.rotation_euler = (0, rad(r.uniform(-4, 4)), 0)
    return g


def cracked_cup(name="p6_ccup", loc=(0, 0, 0), face=-90, parent=None, crack=1.0):
    """Leo's / Grandpa's porcelain cup from Episode 4 with its crack, whole and full of tea"""
    C = PL.crack_cup(name=name, loc=loc, face=face, parent=parent); PL.crack_at(C, crack, 0); return C


# ---------------------------------------------------------------- Booth Four at night
BULBS = (("a", "#FFB23E", "#6A3A08"), ("b", "#FF3A20", "#6A0C04"), ("c", "#3FD060", "#0A4A1C"))
def _string(S, name, a, b, n, sag=.22, swags=3):
    """fairy lights from a to b, n bulbs, in `swags` soft bows"""
    a, b = V(*a), V(*b); m = [glow("p6_bulb_" + k, c, .9, base=d) for k, c, d in BULBS]; dk = pmat("p6_cord", "#16301F", .6, .05); g = empty(name); P = [a.lerp(b, i / 60) - V(0, 0, sag * abs(math.sin(math.pi * swags * i / 60))) for i in range(61)]; stroke(name + "_w", [tuple(p) for p in P], .014, dk, g)
    for i in range(n): t = (i + .5) / n; p = a.lerp(b, t) - V(0, 0, sag * abs(math.sin(math.pi * swags * t))); E.cyl(name + "_s", .030, .07, tuple(p - V(0, 0, .035)), dk, g, seg=14); o = E.sphere(name + "_b", .062, tuple(p - V(0, 0, .125)), m[i % 3], g, seg=20); o.scale.z = 1.35; o.visible_shadow = False
    S.setdefault("strings", []).append(g); return g


def strings_at(S, t):
    """soft twinkle: each colour swells and sinks once in 4 s, so no bulb changes more than once in 2 s; no strobe"""
    for i, (k, *_ ) in enumerate(BULBS): FS._M["p6_bulb_" + k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .85 + .40 * math.sin(2 * math.pi * (t / 4 + i / 3))


def booth_night(sign_t=0, key="saved", stack=False, mug=True):
    """Booth Four of Episode 5 (same room, same pennant, his mugshot still on the column), 11:45 on the wall, fairy lights, the window with the SAME sign on the other side of the room.
    Marks: booth4_leo, booth4_* of the kit, gp_drop (Grandpa at the open side of the table), win_mom (faces the sign), win_mom_talk (turned to Leo). Cams: b1, b2, b2_saved, p1 (over Leo to Mom and sign), p1_sign, p1_talk, p2, p3, p3_end"""
    PL.night_windows(); S = _tall_window(lambda: SK.restaurant(mood="evening", focus="booth4_leo")); front(S); tb = S["table"] = S["tables"]["hero"]["obj"]; z = SK.TABLE_Z
    for o in bpy.data.objects:      # the small landscape makes room for the clock
        if o.name.startswith("column_landscape2"): [setattr(q, "hide_render", True) for q in [o, *o.children_recursive]]
    c = S["clock"] = K.get("clock", id="p6_clock", h=11, m=45, col="#5A2A18", r=.46, loc=(2.50, 3.36, 4.84)); S["column"].append(c); clock_to(S, 0)
    if mug: S["mugshot"] = P5.mugshot_print(); P5.booth4_mugshot(S, S["mugshot"]); S["column"].append(S["mugshot"])
    _string(S, "p6_strA", (-1.24, 3.33, 6.34), (2.96, 3.33, 6.34), 21); _string(S, "p6_strB", (-3.6, 2.80, 2.86), (5.2, 2.80, 2.86), 32, .16, 7); _string(S, "p6_strC", (-.75, -12.72, 6.62), (4.55, -12.72, 6.62), 22, .16, 4); S["column"].append(S["strings"][0]); strings_at(S, 0)
    S["laptop"] = laptop("lap", None, (-.42, .38, z), 196, key); m = S["marks"]; mk(S, "gp_drop", 2.45, .10, -78)
    if stack: S["stack"] = flat_stack("p6_flat", None, (1.24, -.25, z), 4, 30)
    S["cams"] = dict(**CAM_FRONT, b1=dict(eye=(.55, -7.6, 4.7), at=(.88, 2.4, 3.72), lens=45, fst=4), b2=dict(eye=(.95, -5.6, 4.0), at=(.10, 1.9, 3.18), lens=56, fst=3.5), b2_saved=dict(eye=(-1.62, 2.75, 4.3), at=(-.46, .1, 2.40), lens=38, fst=5.6, focus=(-.40, .0, 2.7)), p1=dict(eye=(.15, 10.6, 6.3), at=(2.75, -12.0, 3.66), lens=96, fst=16, focus=(3.7, -10.5, 4.2)),
        p2=dict(eye=(-.35, -8.0, 4.9), at=(1.25, 1.4, 3.25), lens=43, fst=5.6), p3=dict(eye=(-1.15, -5.4, 3.9), at=(.02, 1.9, 3.22), lens=52, fst=4), p3_end=dict(eye=(-.75, -3.9, 3.8), at=(.08, 1.9, 3.34), lens=58, fst=4))
    k = PL.rig(S, "booth_four"); [v.update({q: w for q, w in k.items() if q not in v}) for n, v in S["cams"].items() if n[0] in "bp" and not n.startswith("p1")]; sign_at(S, sign_t); return S


def clock_to(S, sec):
    """11:45 plus sec seconds"""
    import props_day; props_day.clock_set(S["clock"], 23, 45, sec)
