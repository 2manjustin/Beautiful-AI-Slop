"""places_ep8.py - PLACES and PROPS of Episode 8 (spicy wing challenge). Imports places_ep7 / places_ep6 (read only). Numbers, marks, cameras: NOTES.md

    import places_ep8 as P8
    S = P8.street(street7)      Episode 7's street without the SUV + CORNER MART, bench and Grandpa's tea window. street7 = poses7.py's repaired street (or nothing)
    S = P8.kitchen()            Episode 6's kitchen without its Christmas things, warm string lights, swing doors in the left wall
    P8.shoot_k(..)              kitchen camera + light (P5.shoot); in the street use frame7 of poses7b.py
Every *_at function only SETS a state; write keys with keyed(i, ...) of base8.py."""
import math, os, random
import bpy
import numpy as np
from mathutils import Vector, Matrix
import brick_engine as E, figure_sculpt as FS, props_a as PA, props_kit as K, set_kit as SK, places_ep4 as PL, places_ep5 as P5, places_ep6 as P6, places_ep7 as P7
from brick_engine import empty, hexc
from figure_sculpt import pmat, block, stroke
rad = math.radians; HERE = os.path.dirname(os.path.abspath(__file__)); TX = os.path.join(HERE, "tex"); os.makedirs(TX, exist_ok=True); P7.TX = P6.TX = P5.TX = PL.TX = TX      # nothing is written outside E8
V, mk, lamp, glow, quad = P5.V, P5.mk, P5.lamp, P5.glow, P5.quad; WALK, FY, KERB = P7.WALK, P7.FY, P7.KERB
BX, BY, SEAT = -20.25, -15.40, 1.30      # bench: middle, sitting line, seat height above the pavement
TEA = (-12.9, -9.9)                      # Grandpa's window, x from .. to


def _new(o, name, mat, parent=None): o.name = name; o.data.materials.append(mat); o.parent = parent; return o
def _mesh(name, vs, fs, mat, parent=None, smooth=False, uv=None):
    o = SK._mesh(name, vs, fs, mat, parent, None, uv)
    if smooth: [setattr(p, "use_smooth", True) for p in o.data.polygons]
    return o
def _img(name, w, h, fn, *key, e=.12, rough=.6, px=1400): return P5._pic(P5.art(name, w, h, fn, *key, px=px), e, rough)
def neon(name, col, base, e): return glow(name, col, e, base=base)


# ---------------------------------------------------------------- CORNER MART
def mart(S):
    """shop front on the house left of the Golden Lantern, neon sign CORNER MART (two lines, letters 1.0 high) over a lit window; the bench stands in front of it"""
    g = S["mart"] = empty("mart"); y = FY - .24; wall = pmat("m8_wall", "#1D4650", .5, .15, mottle=.05); trim = pmat("m8_trim", "#D8CBAA", .55, .1); dk = pmat("m8_dark", "#16242C", .45, .2); st = pmat("m8_stone", "#8C8274", .75, .04)
    x0, x1 = -25.2, -14.62; w = x1 - x0; m = (x0 + x1) / 2; block("mart_wall", (w, .5, 8.75), (m, FY - .02, 4.37), wall, g, .03); block("mart_foot", (w + .1, .72, .5), (m, FY - .06, .24), st, g, .04); block("mart_cor", (w + .3, .95, .36), (m, FY - .12, 8.86), trim, g, .06); block("mart_belt", (w + .06, .60, .16), (m, FY - .06, 5.12), trim, g, .03)
    for x in (x0 + .22, x1 - .22): block("mart_pil", (.44, .66, 8.3), (x, FY - .06, 4.4), trim, g, .05)
    a, b, c, d = BX - 2.55, BX + 2.55, 1.35, 4.82; W, H = b - a, d - c; block("mart_win", (W, .05, H), (BX, y - .03, (c + d) / 2), glow("m8_shop", "#CFE6E2", .42, base="#5D7674"), g, 0)      # calm light: faces stand in front of it
    r = random.Random(8); cols = ("#7A4A3A", "#4E6B58", "#8A7440", "#46607C", "#7C4256", "#A08C6C")
    for z in (1.42, 2.50, 3.58):
        block("mart_shelf", (W - .1, .20, .07), (BX, y - .14, z), dk, g, .01); x = a + .2
        while x < b - .35:
            q = r.uniform(.22, .40); h = r.uniform(.38, .78); k = r.choice(cols); mt = pmat("m8_box" + k, k, .6, .05)
            if r.random() < .4: E.cyl("mart_can", q / 2, h * .8, (x + q / 2, y - .15, z + .04 + h * .4), mt, g, seg=20, bevel=.02)
            else: block("mart_box", (q, .15, h), (x + q / 2, y - .15, z + .04 + h / 2), mt, g, .02)
            x += q + r.uniform(.03, .12)
    for q in (-1, 1): block("mart_fr", (.16, .42, H + .3), (BX + q * W / 2, y - .12, (c + d) / 2), dk, g, .03)
    for z in (c - .08, d + .08): block("mart_fr", (W + .3, .46, .16), (BX, y - .14, z), dk, g, .03)
    block("mart_mul", (.08, .30, H), (BX, y - .16, (c + d) / 2), dk, g, .02)
    # glass door on the right with a push bar
    dx = -16.05; block("mart_dfr", (2.10, .42, 4.72), (dx, y - .06, 2.36), dk, g, .04); block("mart_dgl", (1.66, .05, 3.95), (dx, y - .29, 2.55), glow("m8_doorglow", "#BFD8D2", .30, base="#4C6462"), g, 0); block("mart_dbar", (1.5, .12, .14), (dx, y - .36, 2.15), P5.chrome(), g, .04); block("mart_step", (2.3, .9, .10), (dx, FY - .62, .03), st, g, .03)
    def f(d, W, H, im): im.paste((200, 34, 30), (0, 0, W, H)); P5._mid(d, W / 2, H / 2, "OPEN", P5._fit(d, "OPEN", "ariblk.ttf", W * .8, H * .6), (255, 248, 230))
    quad("mart_open", 1.05, .44, (dx, y - .325, 3.55), _img("mopen", 1.05, .44, f, e=.35), g)
    # the sign
    n = S["mart_sign"] = empty("mart_sign", (BX, FY - .52, 6.93), g); sw, sh = 5.30, 3.0; block("mart_board", (sw, .30, sh), (0, 0, 0), pmat("m8_board", "#0B1020", .35, .3), n, .08); red, cy = neon("m8_red", "#FF2430", "#5A060C", 1.25), neon("m8_cyan", "#35D8FF", "#06384A", 1.05)
    stroke("mart_tube", [(x, -.21, z) for x, z in K.rrect(sw - .30, sh - .30, .22)], .042, cy, n, True); P6._word("mart_w1", "CORNER", 4.55, 1.02, (0, -.21, .66), cy, n); P6._word("mart_w2", "MART", 4.30, 1.18, (0, -.21, -.68), red, n)
    for q in (-1, 1): block("mart_arm", (.12, .5, .12), (q * 2.2, .30, 1.2), dk, n, .02)
    lamp("mart_l1", "AREA", (BX, FY - 1.5, 5.3), 95, (.55, .86, 1.0), 3.0, (BX, FY - 3.4, 0), parent=g); lamp("mart_l2", "AREA", (BX - .6, FY - 1.3, 5.6), 70, (1, .30, .30), 2.2, (BX, FY - 4.2, 0), parent=g); lamp("mart_l3", "AREA", (BX, FY - 1.1, 3.4), 70, (.96, .95, .88), 3.0, (BX, FY - 6, 0), parent=g)
    return g


def bench(S):
    """seat for two, 6.2 wide, sitting line y BY, seat top SEAT above the pavement, back rest behind"""
    g = S["bench"] = empty("bench8", (BX, BY, WALK)); wd = pmat("b8_wood", "#7A4A28", .5, .15, mottle=.08); ir = pmat("iron", "#22282C", .45, .2, metallic=.4); w = 6.2
    for i in range(4): block("b8_seat", (w, .33, .11), (0, -.56 + .36 * i, SEAT - .055), wd, g, .035)
    for i in range(3): block("b8_back", (w, .10, .34), (0, .86 + .05 * i, 1.72 + .42 * i), wd, g, .035, rot=(rad(-8), 0, 0))
    for x in (-w / 2 + .35, w / 2 - .35):
        block("b8_leg", (.14, .16, SEAT - .1), (x, -.52, (SEAT - .1) / 2), ir, g, .03); block("b8_leg", (.14, .16, 2.85), (x, .98, 1.42), ir, g, .03, rot=(rad(-5), 0, 0)); block("b8_rail", (.14, 1.5, .12), (x, .2, SEAT - .16), ir, g, .03)
    return g


def stand(name="stand8", loc=(BX, BY - 1.72, WALK), parent=None):
    """upturned wooden crate between the two, top 1.10: the tray stands on it"""
    g = empty(name, loc, parent); wd = pmat("s8_wood", "#96683C", .65, .05, mottle=.10); [block("s8_slat", (1.90, .10, .30), (0, y, .17 + .36 * i), wd, g, .03) for i in range(3) for y in (-.52, .52)]; [block("s8_side", (.10, 1.0, .30), (x, 0, .17 + .36 * i), wd, g, .03) for i in range(3) for x in (-.88, .88)]; [block("s8_post", (.14, .14, 1.02), (x, y, .52), wd, g, .02) for x in (-.80, .80) for y in (-.42, .42)]; block("s8_top", (1.98, 1.18, .08), (0, 0, 1.06), wd, g, .02); return g


def _patch_wall(fn):
    """third hole in the south wall of the restaurant: Grandpa's tea window"""
    old = SK.Wall
    def W(k, a, b, M, W_, holes, *r, **q): return old(k, a, b, M, W_, list(holes) + [(14 - TEA[1], 14 - TEA[0], 2.9, 5.1)] if k == "s" else holes, *r, **q)
    SK.Wall = W
    try: return fn()
    finally: SK.Wall = old


def tea_window(S):
    """instead of the menu board: a real window with the restaurant's warm room behind it"""
    for o in list(bpy.data.objects):
        n = o.name.split(".")[0]
        if n in ("front_menu", "front_mf", "front_wall"): bpy.data.objects.remove(o, do_unlink=True)
    for o in [o for o in bpy.data.objects if o.name.startswith("wall_s_") and o.type == "MESH"]:      # the painting that hung inside, right behind the glass
        w = o.matrix_world.translation
        if TEA[0] - 1 < w.x < TEA[1] + 1 and w.y < FY + 1: bpy.data.objects.remove(o, do_unlink=True)
    g = bpy.data.objects["outside"]; dk = pmat("front_dark", "#2E1712", .5, .15); a, b = TEA; H = [(-8.16, -5.24, -.5, 5.16), (-.76, 4.56, 2.76, 5.26), (a - .16, b + .16, 2.76, 5.26)]; PL.holed("front_wall", -14.4, 14.4, -.4, 13.6, H, FY, PL.brick(), g); c = (a + b) / 2
    for u in (a - .16, b + .16): block("front_rev", (.18, .62, 2.5), (u, FY + .12, 4.01), dk, g, .03)
    block("front_rev", (b - a + .3, .62, .18), (c, FY + .12, 5.26), dk, g, .03); block("front_sill", (b - a + .7, .52, .15), (c, FY - .10, 2.72), dk, g, .03)
    S["tea_lamp"] = lamp("tea_lamp", "AREA", (c, FY + 2.2, 5.5), 150, (1, .72, .42), 1.6, (c, FY + 1.4, 3), parent=g); lamp("tea_spill", "AREA", (c, FY - .3, 4.7), 60, (1, .68, .38), 2.0, (c, FY - 4, 0), parent=g)


def bulbs(name, P, r=.085, step=.62):
    """warm string lights along the points P (Episode 7 version 3 look)"""
    m = glow("d9_bulb8", "#FFC47A", 2.2, base="#FFB45E"); wire = pmat("d9_wire8", "#0E1810", .6, 0); g = empty(name); stroke(name + "_w", [tuple(p) for p in P], .014, wire, g); ac = 0.
    for a, b in zip(P, P[1:]):
        ac += (b - a).length
        if ac >= step: ac = 0.; o = E.sphere(name + "_b", r, tuple(b - V(0, 0, r * 1.5)), m, g, seg=14); o.scale.z = 1.35; o.visible_shadow = o.visible_diffuse = False
    return g
def sag(a, b, s, n=36): a, b = V(*a), V(*b); return [a.lerp(b, i / n) - V(0, 0, s * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]


def street(base=None):
    S = _patch_wall(lambda: (base or P7.street)(sedan=1.0)); P7.place(S["suv"], 0, 400, 0); tea_window(S); mart(S); bench(S); y = FY - .95
    P = []; X = [-25.0, -22.4, -19.8, -17.2, -14.6]; [P.extend(sag((a, y, 5.30), (b, y, 5.30), .13, 12)) for a, b in zip(X, X[1:])]; bulbs("d9_mart8", P, .070, .42); bulbs("d9_over8", sag((-14.6, FY - 1.0, 8.7), (-9.0, FY - 1.9, 6.4), .45), .085, .7)
    m = lambda n, x, y, rot, z=WALK, **k: S["marks"].__setitem__(n, dict(pos=(x, y, z), rot=rot, seated=False, **k))
    for n, q, r in (("bench_devon", -1, 8), ("bench_leo", 1, -8)): S["marks"][n] = dict(pos=(BX + q * 1.62, BY, WALK), rot=r, seated=True, seat=WALK + SEAT)
    m("run_leo", -15.6, -17.6, 68); m("stumble_leo", -12.6, -17.2, -76); m("tea_gp", -11.4, FY + 1.75, 0, 0.); m("mom_bill8", -13.6, -17.0, -60); m("leo_end", -15.4, -17.4, -20)
    far = ("far", "post3", "post4", "post1"); C = S["cams"]
    def c(n, eye, at_, h, **k): e, a = V(*eye), V(*at_); C[n] = dict(eye=tuple(e), at=tuple(a), lens=36 * (e - a).length / h, **{"fst": 6, "hide": far, **k})
    c("b1", (BX + .3, -33.0, 4.9), (BX, -15.6, 4.15), 10.0); c("b2", (BX + .3, -22.6, 4.3), (BX, BY - 1.7, 2.05), 3.3); c("b3", (BX, -30.0, 4.4), (BX, -15.8, 3.3), 7.4); c("b5", (BX - .2, -25.0, 4.1), (BX - 1.0, -15.8, 3.15), 4.6); c("b6c", (-10.2, -27.6, 3.9), (-15.0, -17.4, 3.05), 6.4)
    c("p1", (-26.5, -23.4, 4.4), (-15.5, -16.0, 2.7), 9.0); c("p3", (-11.4, -20.2, 4.1), (-11.4, FY + 1.6, 4.0), 3.6); c("e1", (-17.5, -25.0, 4.4), (-14.4, -17.2, 3.1), 6.2); c("e3", (-15.8, -23.6, 4.2), (-15.4, -17.4, 3.8), 3.0)
    for n in ("b4a", "b4b", "b6a", "b6b", "p2", "p4", "e2"): C[n] = dict(C["b5"])
    return S


# ---------------------------------------------------------------- kitchen
def swing_doors(S, y=-2.7, w=2.9, h=5.5):
    """two swing doors in the left wall (x -6.4), hinges outside, they open into the room (+x). doors_at(S, t)"""
    x = S["size"][0]; g = S["doors8"] = empty("doors8", (x, y, 0)); fr = P6.dark(); st = P6.steel(); block("dr8_hall", (.03, w, h), (.02, 0, h / 2), glow("dr8_warm", "#F0A860", .55, base="#6A3E1E"), g, 0); red = pmat("dr8_red", "#8E1F18", .42, .2, mottle=.04)
    for q in (-1, 1): block("dr8_fr", (.34, .22, h + .2), (.12, q * (w / 2 + .10), h / 2 + .1), fr, g, .04)
    block("dr8_fr", (.34, w + .42, .24), (.12, 0, h + .12), fr, g, .04); L = S["leaves"] = []
    for q in (-1, 1):
        p = empty(f"dr8_leaf{q}", (.16, q * w / 2, 0), g); W = w / 2 - .02; c = -q * W / 2; block("dr8_l", (.12, W, h - .14), (0, c, h / 2), red, p, .04)
        for s in (-1, 1): E.cyl("dr8_por", .36, .03, (s * .062, c, 3.95), glow("dr8_glass", "#E8C490", .30, base="#7A6448"), p, rot=(0, rad(90), 0), seg=40); PA.tube("dr8_ring", [(s * .07, c + .38 * math.cos(a), 3.95 + .38 * math.sin(a)) for a in [2 * math.pi * i / 40 for i in range(41)]], [.05] * 41, st, p, 40, 10); block("dr8_kick", (.02, W - .12, .95), (s * .068, c, .62), st, p, .008); block("dr8_push", (.02, .30, .95), (s * .068, -q * (W - .26), 2.75), st, p, .008)
        L.append((p, q))
    doors_at(S, 0); return g
def doors_at(S, t):
    """seconds since the push: thrown open to 82 degrees in .12 s, swings back and forth, nearly shut after 1.6 s. t <= 0 shut"""
    a = 0. if t <= 0 else 82 * math.sin(math.pi / 2 * min(1, t / .12)) if t < .30 else 82 * math.exp(-(t - .30) / .45) * math.cos((t - .30) * 5.2)
    for p, q in S["leaves"]: p.rotation_euler.z = rad(q * a)


def kitchen():
    """Marks: chug (Leo behind the prep table), mom_wok (between table and stove), door_leo. Cams: h1, h2, k1, k2, k3"""
    S = P6.kitchen("14", 16, "late")
    for o in [S["laptop"], S["tray"], S["cheese"], S["loose"], S["rangoons"]["obj"], *S["buckets"]]: [setattr(q, "hide_render", True) for q in [o, *o.children_recursive]]; o.location = (0, 300, 0)
    x0, x1, y0, y1, h = S["size"]; swing_doors(S); P = []; X = np.linspace(x0 + .1, x1 - .1, 6); [P.extend(sag((a, y1 - .30, 6.35), (b, y1 - .30, 6.35), .20, 14)) for a, b in zip(X, X[1:])]; bulbs("k8_str", P, .075, .45); bulbs("k8_str2", sag((x0 + .2, y0 + .6, 6.5), (x0 + .2, y1 - .3, 6.4), .35, 40), .075, .5)
    z = P6.TABLE["z"]; st = P6.steel(); g = S["dress8"] = empty("k8_dress"); wd = pmat("k8_board", "#A87444", .6, .05, mottle=.08); block("k8_cut", (1.35, .85, .09), (-2.75, -.25, z + .045), wd, g, .03); [E.cyl("k8_on", .05, .62, (-3.0 + .12 * i, -.22 + .04 * (i % 2), z + .13), pmat("k8_green" + str(i % 2), ("#4E8A3A", "#79A84A")[i % 2], .5, .15), g, rot=(rad(90), 0, rad(8 * i)), seg=14, bevel=.02) for i in range(5)]
    for i, (x, r, hh) in enumerate(((2.55, .34, .30), (3.25, .28, .44))): PA.lathe(f"k8_bowl{i}", [(0, 0), (r * .6, 0), (r, hh), (r - .04, hh), (r * .55, .05), (0, .05)], st if i else pmat("k2_red", "#A8302A", .4, .3), g, (x, -.25, z))
    mk(S, "chug", 0, 1.30, 0); mk(S, "mom_wok", 2.35, 2.05, -14); mk(S, "door_leo", x0 + 2.0, -2.7, 74); S["spots"]["bottle"] = (.95, -.10, z)
    C = S["cams"]; C["h2"] = dict(eye=(.55, -5.6, 4.15), at=(.10, 1.0, 3.62), lens=62, fst=4); C["k1"] = dict(eye=(.3, -7.8, 4.7), at=(.1, .9, 3.35), lens=44, fst=4); C["k2"] = dict(eye=(1.55, -4.9, 4.2), at=(2.40, 2.0, 3.35), lens=52, fst=4); C["k3"] = dict(C["h2"]); C["h1"] = dict(eye=(1.6, -3.5, 3.9), at=(-4.4, -2.7, 3.75), lens=66, fst=4); return S


# ---------------------------------------------------------------- wings, tray, wrapper
def hot(): m = P7.own_glow("w8_hot", "#FF2A04", .22, "#A3170A"); b = m.node_tree.nodes["Principled BSDF"].inputs; b["Roughness"].default_value = .24; b["Coat Weight"].default_value = .6; b["Coat Roughness"].default_value = .12; return m
def hotter(): m = P7.own_glow("w8_hotter", "#FF1400", .42, "#C01004"); b = m.node_tree.nodes["Principled BSDF"].inputs; b["Roughness"].default_value = .10; b["Coat Weight"].default_value = 1.; b["Coat Roughness"].default_value = .04; return m
def drumstick(name, parent=None, loc=(0, 0, 0), extra=False, turn=0, up=40):
    """like Episode 7's: zero = middle of the meat, bone along +x (grip at x .49). extra = the last one: thick glossy coat with chili flakes"""
    e = empty(name, loc, parent); e.rotation_euler = (0, rad(-up), rad(turn)); L = [(-.04, 0, 0, .25, .215, .205), (.10, 0, 0, .20, .165, .155), (.22, 0, 0, .14, .11, .10), (.32, 0, 0, .09, .07, .065)]; FS.blob(name + "_m", L, hotter() if extra else hot(), e, voxel=.02, smooth=10); bone = P7.own_glow("w8_bone", "#FFE9C4", .35, "#F6EAD0")
    E.cyl(name + "_b", .046, .34, (.49, 0, 0), bone, e, rot=(0, rad(90), 0), seg=18, bevel=.01); FS.blob(name + "_k", [(.67, .055, 0, .074, .070, .062), (.67, -.055, 0, .074, .070, .062)], bone, e, voxel=.014, smooth=3)
    if extra:      # a second, thicker skin over the upper half, flakes and a few seeds
        FS.blob(name + "_c", [(-.05, 0, .045, .245, .20, .185), (.09, 0, .04, .19, .15, .135), (.20, 0, .03, .12, .09, .08)], hotter(), e, voxel=.02, smooth=8); r = random.Random(4); fl = [pmat("w8_flake", "#5A0602", .5, .2), pmat("w8_seed", "#F2C25A", .5, .2)]
        for i in range(26): t = r.uniform(-.24, .20); a = r.uniform(.15, math.pi - .15); q = .215 * max(.35, 1 - abs(t + .04) * 1.5); block(name + "_f", (.045, .035, .014), (t, q * math.cos(a), .03 + (q + .012) * math.sin(a)), fl[i % 3 == 0], e, .004, 1, rot=(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 3)))
    return e
def _label(kind):
    def f(d, W, H, im, kind=kind):
        im.paste((196, 20, 14), (0, 0, W, H)); d.rectangle([W * .02, H * .035, W * .98, H * .965], outline=(255, 226, 120), width=int(H * .02))
        L = (("1,000,000", .27, .36, (255, 232, 96)), ("SCOVILLE", .585, .19, (255, 255, 255)), ("REAPER WINGS", .82, .19, (255, 255, 255)))
        for t, y, h, c in L: P5._mid(d, W / 2, H * y, t, P5._fit(d, t, "ariblk.ttf", W * .90, H * h), c)
    return f
def soft_steam(name, parent, L, H=.62, a=.09):
    """thin wisps like on Episode 7's tray. steam_at8(list, sec)"""
    m = pmat("w8_steam", "#F2D8D0", .95, 0)
    if "w8soft" not in m: P7._soft(m); m["w8soft"] = 1; q = m.node_tree.nodes["Principled BSDF"].inputs; q["Emission Color"].default_value = (1, .55, .45, 1); q["Emission Strength"].default_value = .5; [setattr(n.inputs[3], "default_value", a) for n in m.node_tree.nodes if n.type == "MAP_RANGE"]
    O = []; U = [i / 15 for i in range(16)]
    for j, (x, y, z, p) in enumerate(L): o = PA.tube(f"{name}_st{j}", [(x + .10 * math.sin(p + u * 5.5) * (.3 + u), y, z + H * u) for u in U], [.008 + .045 * math.sin(math.pi * min(1, u * .96 + .02)) ** .8 for u in U], m, parent, 24, 12); o.visible_shadow = False; O.append(o)
    return O
def steam_at8(O, sec):
    for j, o in enumerate(O): p = sec * 3.8 + j * 2; o.location.z = .03 * math.sin(p * 1.3); o.location.x = .04 * math.sin(p); o.rotation_euler.y = rad(5 * math.sin(p * .9)); o.scale.z = 1 + .14 * math.sin(p + 1)
def tray(name="tray8", loc=(0, 0, 0), parent=None, rot=0, wings=2):
    """foil tray 1.90 x 1.25 x .38 with an open lid behind it: 1,000,000 / SCOVILLE / REAPER WINGS (1.96 x 1.12, readable). wings left: 2 (left plain, right extra glazed), 1 (extra), 0. tray_wings(T, n)"""
    g = empty(name, loc, parent); g.rotation_euler.z = rad(rot); T0 = P7.wing_tray(name + "f", g); [setattr(o, "hide_render", True) for o in T0["obj"].children_recursive if o.type == "MESH" and "_foil" not in o.name and ("_m" in o.name or "_bn" in o.name)]; T = dict(obj=g, lamp=T0["lamp"], mat=T0["mat"])
    l = T["lid"] = empty(name + "_lid", (0, .68, .62), g); l.rotation_euler.x = rad(-12); block(name + "_lidb", (2.02, .05, 1.46), (0, 0, .45), pmat("w8_card", "#E9E2D2", .8, 0), l, .02); quad(name + "_lidq", 1.96, 1.12, (0, -.031, .59), _img("lid", 1.96, 1.12, _label("lid"), e=.30, rough=.5), l)
    T["w"] = [drumstick(name + "_w0", g, (-.42, -.08, .30), False, 24, 42), drumstick(name + "_w1", g, (.36, -.10, .32), True, 152, 44)]; T["steam"] = soft_steam(name, g, ((-.55, .98, 1.45, 0), (.05, .98, 1.50, 2.), (.55, .98, 1.42, 4.))); L = T["lamp"]; L.location = (0, -.15, .75); L.data.color = (1, .035, .012); L.data.shadow_soft_size = .55; T["e"] = 22; tray_glow(T, .2); tray_wings(T, wings); return T
def tray_glow(T, sec, k=1.): T["lamp"].data.energy = T["e"] * k * (1 + .13 * math.sin(sec * 20) + .08 * math.sin(sec * 50 + 1))
def tray_wings(T, n):
    for e, on in zip(T["w"], (n >= 2, n >= 1)): [setattr(o, "hide_render", not on) for o in e.children_recursive]
def wrapper(name="wrap8", loc=(0, 0, 0), parent=None, rot=0, wing=True):
    """crumpled foil paper 1.50 x 1.05, printed red inside, front flap .46 high hangs down with the same label. wing=True: the last extra glazed wing lies on it (W["wing"]). Grips: both short sides (x +-.72, z .05)"""
    g = empty(name, loc, parent); g.rotation_euler.z = rad(rot); nx, ny = 30, 22; w, d = 1.50, 1.05; r = random.Random(12); no = [[r.uniform(-1, 1) for _ in range(nx + 1)] for _ in range(ny + 1)]; vs, fs = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx * 2 - 1, j / ny * 2 - 1; e = max(abs(u) ** 6, abs(v) ** 6); vs.append((u * w / 2 * (1 - .03 * e * abs(no[j][i])), v * d / 2 * (1 - .03 * e), .02 + .20 * e * (1 if v > -.6 or abs(u) > .97 else .25) + .018 * no[j][i] * (.4 + e)))
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; o = _mesh(name + "_foil", vs, fs, pmat("w8_foil", "#D9DBDE", .30, .1, metallic=.6), g); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = .02; W = dict(obj=g)
    f = W["flap"] = empty(name + "_flap", (0, -d / 2 - .01, .06), g); f.rotation_euler.x = rad(-10); block(name + "_flb", (1.40, .02, .80), (0, 0, -.40), pmat("w8_card", "#E9E2D2", .8, 0), f, .005); quad(name + "_flq", 1.36, .777, (0, -.013, -.40), _img("lid", 1.96, 1.12, _label("lid"), e=.30, rough=.5), f)
    W["wing"] = drumstick(name + "_w", g, (-.12, 0, .25), True, 20, 24); W["steam"] = soft_steam(name, g, ((-.25, .0, .45, 0), (.15, .05, .42, 2.))); W["lamp"] = L = lamp(name + "_l", "POINT", (0, -.05, .85), 55, (1, .05, .015), .4, parent=g); L.visible_glossy = False; wrapper_wing(W, wing); return W
def wrapper_wing(W, on): [setattr(o, "hide_render", not on) for o in [*W["wing"].children_recursive, *W["steam"], W["lamp"]]]


# ---------------------------------------------------------------- milk, soy sauce, ladle
def carton(name="milk8", loc=(0, 0, 0), parent=None, rot=0, empty_=False):
    """milk carton .62 x .62, 1.12 to the shoulder, 1.55 with the ridge, blue and white, MILK on front and back. empty_ = spout torn open, dented"""
    g = empty(name, loc, parent); g.rotation_euler.z = rad(rot); a, h = .31, 1.12; wh = pmat("mk8_white", "#EDEFEE", .5, .1); bl = pmat("mk8_blue", "#1F62B8", .5, .1); block(name + "_b", (.62, .62, h), (0, 0, h / 2), wh, g, .03); block(name + "_s", (.628, .628, .20), (0, 0, .13), bl, g, .03)
    k = .30 if not empty_ else .24; vs = [(-a, -a, h - .02), (a, -a, h - .02), (a, a, h - .02), (-a, a, h - .02), (-a, 0, h + k), (a, 0, h + k)]; _mesh(name + "_g", vs, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], bl, g)
    if not empty_: block(name + "_r", (.62, .05, .17), (0, 0, h + k + .06), wh, g, .015)
    else:      # open spout: two flaps apart, dark inside
        block(name + "_r", (.30, .05, .16), (-.16, 0, h + k + .05), wh, g, .015, rot=(0, rad(-8), 0)); [block(name + "_f", (.30, .03, .24), (.17, s * .13, h + k - .01), wh, g, .01, rot=(rad(s * -34), 0, 0)) for s in (-1, 1)]; block(name + "_h", (.24, .17, .02), (.17, 0, h + k - .05), pmat("mk8_hole", "#20262C", .8, 0), g, .005)
    def f(d, W, H, im):
        im.paste((238, 240, 239), (0, 0, W, H)); P5._mid(d, W / 2, H * .44, "MILK", P5._fit(d, "MILK", "ariblk.ttf", W * .92, H * .46), (24, 82, 170)); d.rounded_rectangle([W * .12, H * .76, W * .88, H * .84], 12, fill=(24, 82, 170))
    for q in (0, 180): o = quad(name + "_q", .58, .66, (0, 0, 0), _img("milk", .58, .66, f, e=.10, px=700), g, q); o.location = V((math.sin(rad(q)) * .314), -math.cos(rad(q)) * .3145, .66)
    return g


BR, BH, BT = .42, 1.45, 2.28      # soy bottle: body radius, body height, whole height
def soy(name="soy8", loc=(0, 0, 0), parent=None, rot=0, level=1.):
    """dark bottle, zero at the bottom, neck radius .15 (z 1.80 .. 2.28). Front label upright in three lines DARK / SOY / SAUCE; the label on the back runs along the bottle (reads from neck to bottom): that one faces the camera when he drinks. level_at(B, 0..1) after every move"""
    g = empty(name, loc, parent); g.rotation_euler.z = rad(rot); P = [(0, .02), (BR - .05, .02), (BR, .07), (BR, BH - .05), (BR - .05, BH + .10), (.24, BH + .28), (.155, BH + .40), (.15, BT - .08), (.175, BT - .07), (.175, BT)]
    gl = pmat("sy8_glass", "#3A1C0C", .06, .8, spec=.7); gl.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .38; o = PA.lathe(name + "_g", P, gl, g, n=48); o.visible_shadow = False
    m = bpy.data.materials.new(name + "_liquid"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (.010, .003, .001, 1); b.inputs["Roughness"].default_value = .12; geo = N.new("ShaderNodeNewGeometry"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sx.inputs[0]); lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 99.; L.new(sx.outputs[2], lt.inputs[0]); L.new(lt.outputs[0], b.inputs["Alpha"])
    PA.lathe(name + "_liq", [(max(0, r - .035), max(.05, z)) for r, z in P[:-2]] + [(0, BT - .10)], m, g, n=40); lab = []
    for side, L_, z0, z1 in ((0, (("DARK", .20), ("SOY", .50), ("SAUCE", .80)), .16, 1.36), (180, None, .10, 1.42)):
        arc = rad(142); W, H = BR * arc, z1 - z0; n = 28; ra = BR + .008
        def f(d, w, h, im, L_=L_, side=side):
            from PIL import Image, ImageDraw
            col, red = (250, 236, 196), (150, 20, 12)
            if L_:
                im.paste(col, (0, 0, w, h)); d.rectangle([0, 0, w, h * .035], fill=red); d.rectangle([0, h * .965, w, h], fill=red); [P5._mid(d, w / 2, h * y, t, P5._fit(d, t, "ariblk.ttf", w * .84, h * .25), (28, 10, 6)) for t, y in L_]
            else:
                q = Image.new("RGB", (h, w), col); e = ImageDraw.Draw(q); e.rectangle([0, 0, h, w * .04], fill=red); e.rectangle([0, w * .96, h, w], fill=red); [P5._mid(e, h / 2, w * y, t, P5._fit(e, t, "ariblk.ttf", h * .92, w * .40), (28, 10, 6)) for t, y in (("DARK SOY", .29), ("SAUCE", .72))]; im.paste(q.rotate(-90, expand=True).resize((w, h)), (0, 0))
        A_ = [-arc / 2 + arc * i / n for i in range(n + 1)]; s = _mesh(f"{name}_lab{side}", [(ra * math.sin(a), -ra * math.cos(a), z) for z in (z0, z1) for a in A_], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], _img("soy", W, H, f, side, e=.16, rough=.5, px=1200), g, True, [(i / n, v) for v in (0, 1) for i in range(n + 1)]); s.rotation_euler.z = rad(side); lab.append(s)
    r = np.random.default_rng(3); q = r.uniform(-1, 1, (6000, 3)); z = (q[:, 2] + 1) / 2 * (BT - .15) + .05; R_ = np.interp(z, [p[1] for p in P], [p[0] for p in P]) - .035; k = np.hypot(q[:, 0], q[:, 1]) * BR < R_; Q = np.stack([q[:, 0] * BR, q[:, 1] * BR, z], 1)[k]; B = dict(obj=g, q=Q, limit=lt.inputs[1], mat=m, level=level); bpy.context.view_layer.update(); level_at(B, level); return B
def level_at(B, u=None):
    """fills the bottle to the share u of its volume as it stands or lies NOW (surface stays level). key: level_key(B, i)"""
    B["level"] = u = B["level"] if u is None else u; M_ = np.array(B["obj"].matrix_world); z = (B["q"] @ M_[:3, :3].T + M_[:3, 3])[:, 2]; B["limit"].default_value = float(np.quantile(z, min(1, max(0, u)))) if u > 0 else -99.
def level_key(B, i): B["limit"].keyframe_insert("default_value", frame=i)


def ladle(name="ladle8", loc=(0, 0, 0), parent=None):
    """wok ladle 2.2 long: zero in the middle of the wooden grip, handle along -z, bowl (radius .30) at z -1.62 open towards -y"""
    g = empty(name, loc, parent); st = P6.steel(); E.cyl(name + "_h", .062, .74, (0, 0, .04), pmat("ld8_wood", "#7A4522", .5, .15, mottle=.08), g, seg=20, bevel=.02); E.cyl(name + "_s", .036, 1.10, (0, 0, -.86), st, g, seg=16); b = empty(name + "_bw", (0, -.16, -1.55), g); b.rotation_euler.x = rad(62); q = [math.pi / 2 * i / 10 for i in range(11)]; PA.lathe(name + "_b", [(.30 * math.sin(a), -.20 * math.cos(a)) for a in q] + [(.27 * math.sin(a), -.17 * math.cos(a)) for a in q[::-1]], st, b, n=40); return g


# ---------------------------------------------------------------- cartoon effects
def fuse(name="fuse8", parent=None, loc=(0, 0, 0)):
    """over his head: a short curly rope with a burning spark and a chunky digit. fuse_at(F, t): t = seconds of the two silent ones, rope burns down, digits 3 (0 to .65) 2 (to 1.30) 1 (to 1.95), then pop"""
    g = empty(name, loc, parent); cu = bpy.data.curves.new(name + "_r", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .055; cu.bevel_resolution = 4; cu.use_fill_caps = True; P = [(.10 * math.sin(u * 9), .10 * math.cos(u * 9) - .1, 1.15 * u) for u in np.linspace(0, 1, 60)]; s = cu.splines.new("POLY"); s.points.add(59); [setattr(s.points[i], "co", (*p, 1)) for i, p in enumerate(P)]
    cu.materials.append(pmat("fu8_rope", "#C9A56A", .85, 0, bump=.6, bscale=30)); o = bpy.data.objects.new(name + "_rope", cu); SK._link(o, g); sp = empty(name + "_spark", P[-1], g); y1, y2 = glow("fu8_y", "#FFE27A", 3.0, base="#FFD23C"), glow("fu8_o", "#FF8A1E", 2.0, base="#C24A00")
    for k, (R_, n, m) in enumerate(((.30, 9, y2), (.19, 7, y1))): vs = [(0, -.05 - .04 * k, 0)] + [((R_ if i % 2 == 0 else R_ * .42) * math.sin(math.pi * i / n), -.02 * k, (R_ if i % 2 == 0 else R_ * .42) * math.cos(math.pi * i / n)) for i in range(2 * n)]; q = _mesh(f"{name}_star{k}", vs, [(0, 1 + (i + 1) % (2 * n), 1 + i) for i in range(2 * n)], m, sp); q.visible_shadow = False
    l = lamp(name + "_l", "POINT", (0, -.25, 0), 26, (1, .66, .26), .12, parent=sp); D = []; wh, dk = glow("fu8_dig", "#FFF4D8", .9, base="#FFF4D8"), pmat("fu8_edge", "#B3120C", .4, .2)
    for t in "321": e = empty(f"{name}_d{t}", (.78, 0, .62), g); a = P6._word(f"{name}_n{t}", t, .9, .82, (0, -.06, 0), wh, e, deep=.05); b = P6._word(f"{name}_e{t}", t, 1.05, .95, (0, .03, 0), dk, e, deep=.07); D.append(e)
    F = dict(obj=g, curve=cu, rope=o, spark=sp, digits=D, P=P, lamp=l); fuse_at(F, .3); return F
def fuse_at(F, t):
    u = max(0, min(1, t / 1.95)); F["curve"].bevel_factor_end = max(.02, 1 - .96 * u); k = int(round((1 - .96 * u) * 59)); F["spark"].location = F["P"][k]; s = .9 + .22 * math.sin(t * 41) + .10 * math.sin(t * 67); F["spark"].scale = (s,) * 3; F["spark"].rotation_euler.y = t * 7; F["lamp"].data.energy = 26 * s; on = -.05 <= t < 1.95
    for o in F["obj"].children_recursive: o.hide_render = not on
    for j, e in enumerate(F["digits"]):
        q = t - .65 * j; v = on and 0 <= q < .65; p = min(1, q / .10) * (1 + .35 * math.exp(-max(0, q - .08) / .07)) if v else .01; e.scale = (p,) * 3
        for o in e.children: o.hide_render = not v
def fuse_key(F, i): F["curve"].keyframe_insert("bevel_factor_end", frame=i)


def ear_jets(f, name="jet8", n=9):
    """two jets of white steam out of the ears of figure f (children of the head). jets_at(J, t, power)"""
    m = pmat("jt8_smoke", "#F1EFEC", .95, 0); P7._soft(m); m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.95, .92, .90, 1); r = random.Random(6); base = [PL.balls(f"{name}_b{k}", [((r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(-.5, .5)), r.uniform(.42, .62)) for _ in range(8)], m, None, (0, -600, 0), voxel=.07, smooth=9) for k in range(3)]; J = []
    for b in base: b.hide_render = True
    for q in (-1, 1):
        for j in range(n): o = bpy.data.objects.new(f"{name}_smoke{q}_{j}", base[j % 3].data); SK._link(o, f.head); o.visible_shadow = False; J.append((o, q, j / n, r.uniform(-.10, .10), r.uniform(0, 6)))
    D = dict(p=J, x=f.hd * .5 if not hasattr(f, "hw") else f.hw * .5, z=f.CH + f.hh * .46); jets_at(D, .5); return D
def jets_at(D, t, power=1.):
    """a hard jet: narrow at the ear, wide and thin 1.5 away; t = seconds, power 0..1 = length"""
    for o, q, p, e, ro in D["p"]:
        u = (p + t * 2.6) % 1; s = (.10 + .38 * u ** .8) * max(.001, power); o.location = (q * (D["x"] + .10 + 1.45 * u * power), e * u, D["z"] + .30 * u * u + e * u); o.scale = (s * 1.25, s, s); o.rotation_euler = (ro, 0, ro + u); o.hide_render = power < .03 or u > .97


# ---------------------------------------------------------------- paper and phone
def bill(name="bill8", parent=None, loc=(0, 0, 0)):
    """paint bill of Episode 7 (1.35 x 1.75, front -Y, zero in the middle). bill_at(B, 0) $600 | 1 "+ $20" by hand | 2 also $600 struck out and $620"""
    g = empty(name, loc, parent); block(name + "_b", (1.35, .02, 1.75), (0, .012, 0), pmat("p7_paper", "#EDEAE0", .8, 0), g, .004, 2); B = dict(obj=g, q=[])
    for n in range(3):
        def f(d, W, H, im, n=n):
            im.paste((250, 249, 243), (0, 0, W, H)); d.rectangle([0, 0, W, H * .25], fill=(186, 24, 26)); P5._mid(d, W / 2, H * .125, "PAINT", P5._fit(d, "PAINT", "ariblk.ttf", W * .84, H * .17), (255, 250, 240)); P5._mid(d, W / 2, H * .385, "$600", P5._fit(d, "$600", "ariblk.ttf", W * .80, H * .20), (24, 24, 28)); ink = (20, 48, 170)
            if n: P5._mid(d, W * .54, H * .60, "+ $20", P5._fit(d, "+ $20", "segoeprb.ttf", W * .78, H * .17), ink)
            if n > 1: d.line([(W * .08, H * .42), (W * .92, H * .35)], fill=ink, width=int(H * .018)); d.line([(W * .12, H * .715), (W * .88, H * .70)], fill=ink, width=int(H * .012)); P5._mid(d, W / 2, H * .845, "$620", P5._fit(d, "$620", "segoeprb.ttf", W * .88, H * .22), (190, 16, 16))
        o = quad(f"{name}_q{n}", 1.34, 1.74, (0, -.004, 0), _img("bill", 1.35, 1.75, f, n, e=.10, rough=.8, px=1200), g); B["q"].append(o)
    bill_at(B, 0); return B
def bill_at(B, n): [setattr(o, "hide_render", j != n) for j, o in enumerate(B["q"])]


def phone(name="phone8", loc=(0, 0, 0), parent=None, s=1.35):
    """kit phone with a plain made-up notice YALE INTERVIEW / TOMORROW 9:00 AM. No app, no logo"""
    def f(d, W, H, im):
        [d.line([(0, y), (W, y)], fill=(18 + int(20 * y / H), 28 + int(24 * y / H), 66 + int(50 * y / H))) for y in range(H)]; P5._mid(d, W / 2, H * .13, "9:47", P5._fit(d, "9:47", "arialbd.ttf", W * .62, H * .10), (236, 240, 250)); d.rounded_rectangle([W * .045, H * .26, W * .955, H * .80], 46, fill=(250, 250, 252)); ink = (14, 30, 84)
        for t, y, h, c in (("YALE", .345, .10, ink), ("INTERVIEW", .455, .10, ink), ("TOMORROW", .605, .09, (190, 24, 24)), ("9:00 AM", .715, .11, (190, 24, 24))): P5._mid(d, W / 2, H * y, t, P5._fit(d, t, "ariblk.ttf", W * .82, H * h), c)
    o = K.get("phone", id=name, s=s, picture=P5.art("notice", .82, 1.70, f, px=1700), case="#2B3140", glow=.80); o.parent = parent; o.location = loc; return o
