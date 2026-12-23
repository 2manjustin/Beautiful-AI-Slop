"""room.py - DESIGN B restaurant, rebuilt from scratch. build_room(E) -> S (same keys the director uses).
Family zone: wood column + pennant at x~0. Kitchen zone: origin (KX, 0), open kitchen with awning and lit menu boards, second column."""
import math, os
import bpy
from mathutils import Vector
import brick_engine as E
from brick_engine import empty, hexc, _link, mark
from figure_b import pbr, tex, mesh, loft, lathe, tube, blob, rad
import props_b as P
KX = 24.0; CEIL = 7.0; SEAT = 1.55; TABLE = 2.2
def wood(d="v"): return tex("b_wood_" + d, f"wood_{d}.png", size=(3.2, 3.2), rough=.45, coat=.12, bump=.06, spec=.35)
def wdark(): return tex("b_wood_dark", "wood_h.png", size=(3.0, 3.0), rough=.45, coat=.15, bump=.06, gain=.55, spec=.35)
def plaster(): return pbr("b_plaster", "#D2A07A", .92, 0, bump=.12, bscale=2.2, spec=.15)
def leather(): return pbr("b_leather", "#A81B17", .43, .16, bump=.16, bscale=7, spec=.45)
def tabletop(kind):
    return pbr("b_table_light", "#F6D8B6", .48, .22, spec=.4) if kind == "light" else tex("b_table_wood", "table_wood.png", size=(4, 4), gain=(.84, .76, .68), rough=.55, coat=.05, bump=.02, spec=.4)
def bx(name, a, b, m, r=.03, parent=None):   # box from min corner to max corner
    a, b = Vector(a), Vector(b); s = b - a; return loft(name, [(0, s.x, s.y), (s.z, s.x, s.y)], m, parent, r, min(r, s.z / 3), min(r, s.z / 3), ((a.x + b.x) / 2, (a.y + b.y) / 2, a.z), k=2, nz=1)
def path_round(pts, r, step=.09):
    """resampled polyline with rounded corners -> [(pos, tangent, arclength)]"""
    P_ = [Vector((*p, 0)) for p in pts]; Q = [P_[0]]
    for a, b, c in zip(P_, P_[1:], P_[2:]):
        u, v = (a - b).normalized(), (c - b).normalized(); s, e = b + u * r, b + v * r
        for i in range(17): t = i / 16; Q.append(s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t)
    Q.append(P_[-1]); L = [0]
    for a, b in zip(Q, Q[1:]): L.append(L[-1] + (b - a).length)
    n = max(4, int(L[-1] / step)); R = []; k = 0
    for i in range(n + 1):
        s = L[-1] * i / n
        while k < len(Q) - 2 and L[k + 1] < s: k += 1
        t = (s - L[k]) / max(1e-6, L[k + 1] - L[k]); R.append((Q[k].lerp(Q[k + 1], t), (Q[k + 1] - Q[k]).normalized(), s))
    return R
def sweep(name, path, prof, mat, tuft=0.0, pitch=1.15, cap=.12):
    """prof = [(outward, z)] closed loop; tuft pinches the pad at every channel seam."""
    V, F = [], []; n = len(prof); co = sum(p[0] for p in prof) / n; cz = sum(p[1] for p in prof) / n; Lt = path[-1][2]
    for p, t, s in path:
        o = Vector((-t.y, t.x, 0)); k = 1.0
        if tuft: x = (s / pitch) % 1; x = min(x, 1 - x); k = 1 - tuft * math.exp(-(x / .045) ** 2) - tuft * .35 * (1 - math.sin(math.pi * min(1, x * 2.0) / 2) ** .5)
        e = min(s, Lt - s); kc = math.sqrt(max(.02, 1 - max(0, 1 - e / cap) ** 2)) if cap else 1
        for a, z in prof: V.append(p + o * (co + (a - co) * k * kc) + Vector((0, 0, cz + (z - cz) * (1 - (1 - k) * .35) * (kc if cap else 1))))
    for i in range(len(path) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; F.append((a, a + n, b + n, b))
    F.append(tuple(range(n))); F.append(tuple((len(path) - 1) * n + j for j in range(n))[::-1]); return mesh(name, V, F, mat)
def rrect(x0, x1, z0, z1, r, n=6):
    Q = []
    for cx, cz, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for i in range(n + 1): a = rad(a0 + 90 * i / n); Q.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return Q
def booth(name, pts, r=1.5, back_h=2.72, rail=True):
    """curved padded booth following pts (front face of the backrest); path runs clockwise, 'outward' = left of travel = behind the sitter."""
    p = path_round(pts, r); lt = leather()
    sweep(name + "_back", p, [(a + (.18 * (z - 1.0) / 1.7), z) for a, z in rrect(0, .62, .85, back_h, .24, 8)], lt, .20)
    sweep(name + "_seat", p, rrect(-1.45, .15, .66, 1.08, .17, 7), lt, .05, 2.3); sweep(name + "_base", p, rrect(-1.25, .5, 0, .68, .03, 2), wdark(), 0, cap=0)
    if rail: sweep(name + "_panel", p, rrect(.70, .95, 0, 2.75, .03, 2), wood("v"), 0, cap=0); sweep(name + "_rail", p, rrect(.52, 1.12, 2.70, 3.12, .05, 3), wdark(), 0, cap=0)
def table(name, loc, w=4.3, d=3.6, rot=0., kind="light", base="post"):
    g = empty(name, (*loc, 0)); g.rotation_euler = (0, 0, rot); m = tabletop(kind); loft(name + "_top", [(TABLE - .30, w, d), (TABLE, w, d)], m, g, .26 if base == "post" else .07, .03, .03, k=4)
    if base == "post": lathe(name + "_post", [(0, 0), (.75, 0), (.75, .06), (.16, .16), (.16, TABLE - .3)], pbr("b_steel", "#6E6A66", .35, .1, metal=.8), g)
    else: loft(name + "_box", [(0, w * .97, d * .95), (TABLE - .30, w * .97, d * .95)], wdark(), g, .05, .02, .02)
    return g
def column(name, x, y, w=3.8, d=1.6):
    g = empty(name, (x, y, 0)); loft(name + "_w", [(0, w, d), (CEIL, w, d)], wood("v"), g, .035, .01, .01, (0, d / 2, 0), k=2); loft(name + "_base", [(0, w + .16, d + .16), (.5, w + .16, d + .16)], wdark(), g, .03, .03, .01, (0, d / 2, 0), k=2); return g
def pennant(name, loc, w=2.9, tilt=5.5, parent=None):
    g = empty(name, loc, parent); sh = tilt * w / 57.3 * 1.15; h = w * .55; m = tex("b_pennant", "pennant.png", uv=True, rough=.9, bump=.05); wm = pbr("b_felt_w", "#E9E1D4", .9, 0); N = 24; V, F, U = [], [], []
    for i in range(N + 1):
        u = i / N; hh = h * (1 - u) * .5 + .05 * u
        for j in range(9): v = j / 8; V.append((u * w, -.035 - .02 * math.sin(u * 5) * u - .03 * u, hh * (2 * v - 1) + sh * u)); U.append((u, .5 + (v - .5) * 2 * hh / h))
    for i in range(N):
        for j in range(8): a = i * 9 + j; F.append((a, a + 9, a + 10, a + 1))
    o = mesh(name + "_felt", V, F, m, g, uvs=U); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .03; loft(name + "_strip", [(-h / 2 - .04, .13, .05), (h / 2 + .04, .13, .05)], wm, g, .012, .012, .012, (-.05, -.045, 0), k=2)
    for z in (h * .36, -h * .36):
        for a in (16, -16): loft(name + "_tie", [(0, .075, .02), (.42, .075, .02)], wm, g, .005, .004, .004, (-.06, -.06, z), (0, rad(-90 + a), 0), k=1)
    tp = pbr("b_tape", "#C79A7C", .4, .3); tp.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .35; mesh(name + "_tape", [(-.13, -.09, h / 2 - .12), (.05, -.09, h / 2 - .2), (.34, -.075, h / 2 + .22), (.15, -.075, h / 2 + .30)], [(0, 1, 2, 3)], tp, g); return g
def pattern(name, kind, cols, sets, rough, rot=(0, 0, 0)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; c = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = rot; k = nt.nodes.new(kind)
    if kind.endswith("Brick"): k.offset = sets.pop("offset", .5); k.squash = 1
    for n, v in sets.items(): k.inputs[n].default_value = v
    for n, h in cols.items(): k.inputs[n].default_value = (*hexc(h), 1)
    nt.links.new(c.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; return m
def wall(name, a, b, side=1):
    """plaster wall from a to b (xy), wainscot + rail + crown on its room side."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); t = (b - a); L = t.length; g = empty(name, a); g.rotation_euler = (0, 0, math.atan2(t.y, t.x)); s = side
    def pc(nm, y0, y1, z0, z1, m): y0, y1 = sorted((y0 * s, y1 * s)); return bx(f"{name}_{nm}", (0, y0, z0), (L, y1, z1), m, .02, g)
    pc("p", -.3, 0, 0, CEIL, plaster()); pc("w", 0, .06, 0, 2.7, wood("v")); pc("r", 0, .16, 2.65, 2.95, wdark()); pc("c", 0, .20, CEIL - .5, CEIL, wdark()); return g
def ghost(o, shadow=False, diffuse=True):   # keeps the closed room from blocking the soft studio light
    for c in [o] + list(o.children_recursive): c.visible_shadow = shadow; c.visible_diffuse = diffuse
def cook(name, loc, rotz=0.):
    g = empty(name, loc); g.rotation_euler = (0, 0, rotz); sk = pbr("b_skin", "#E9B590", .48, .1); wh = pbr("b_white", "#ECE7DE", .7, 0); ap = pbr("b_apron", "#B8323C", .7, 0); hr = pbr("b_ckhair", "#141416", .5, .1)
    loft(name + "_t", [(0, 1.45, .8), (1.4, 1.4, .8)], wh, g, .08); loft(name + "_a", [(0, 1.0, .06), (1.05, .9, .06)], ap, g, .02, .02, .02, (0, -.42, 0))
    for s in (-1, 1): loft(name + "_s", [(0, .10, .06), (.42, .10, .06)], ap, g, .02, .01, .01, (s * .38, -.42, 1.0)); loft(name + "_ar", [(-1.0, .56, .66), (.3, .56, .66)], wh, g, .1, .1, .1, (s * .98, -.05, 1.05), (rad(-35), 0, 0))
    loft(name + "_h", [(0, 1.12, 1.05), (1.05, 1.12, 1.05)], sk, g, .16, .12, .2, (0, 0, 1.44)); blob(name + "_hr", g, hr, [("b", (0, .05, 2.45), (.66, .62, .26), .5), ("b", (0, .4, 2.1), (.64, .28, .5), .5), ("e", (.72, .3, 1.9), (.26, .26, .3)), ("e", (.80, .3, 1.62), (.2, .2, .2))], .04, 3)
    ink = pbr("b_ink", "#181414", .4, .2)
    for s in (-1, 1): blob(name + "_e", g, ink, [("e", (s * .18, -.53, 2.02), (.05, .02, .08))], .015, 0)
    return g
def kitchen(S):
    X = KX; y = 11.7; x0, x1 = X - 8.0, X + 2.0; z0, z1 = 2.85, 4.95
    tile = pattern("b_tile", "ShaderNodeTexBrick", {"Color1": "#C9C7BE", "Color2": "#C2C0B8", "Mortar": "#8F8B82"}, {"Scale": 1, "Brick Width": .8, "Row Height": .4, "Mortar Size": .014}, .3, (rad(90), 0, 0))
    st = pbr("b_steelk", "#A9ABAC", .32, .1, metal=.7); pl = plaster(); dk = wdark(); red = pbr("b_red", "#430705", .95, 0, spec=.05); blk = pbr("b_blk", "#17171A", .4, .2)
    bx("kw_l", (KX - 11.3, y, 0), (x0, y + .3, CEIL), pl); bx("kw_r", (x1, y, 0), (KX + 13, y + .3, CEIL), pl); bx("kw_b", (x0, y, 0), (x1, y + .5, z0), wood("v")); bx("kw_t", (x0, y, 6.05), (x1, y + .3, CEIL), pl); bx("kw_cap", (x0 - .1, y - .35, z0 - .12), (x1 + .1, y + .7, z0 + .10), wood("h"), .04)
    for a, b in ((KX - 11.3, x0), (x1, KX + 13)): bx("kw_rail", (a, y - .16, 2.65), (b, y, 2.95), dk); bx("kw_wn", (a, y - .06, 0), (b, y, 2.7), wood("v")); bx("kw_cr", (a, y - .2, CEIL - .5), (b, y, CEIL), dk)
    bx("kw_jl", (x0 - .22, y - .12, 0), (x0, y + .4, 6.2), wood("v")); bx("kw_jr", (x1, y - .12, 0), (x1 + .22, y + .4, 6.2), wood("v"))
    bx("k_back", (x0 - 2, 16.0, 0), (x1 + 2, 16.3, CEIL), tile); bx("k_l", (x0 - 2.3, y + .3, 0), (x0 - 2, 16.3, CEIL), tile); bx("k_r", (x1 + 2, y + .3, 0), (x1 + 2.3, 16.3, CEIL), tile)
    bx("k_cnt", (x0 - 2, 14.6, 0), (x1 + 2, 16, 2.75), st); bx("k_hood", (x0 + .5, 13.8, 5.1), (x0 + 5, 16, 6.4), st, .06); bx("k_oven", (x0 + .3, 14.4, 2.75), (x0 + 1.6, 15.8, 4.1), blk, .05)
    for i in range(6): lathe(f"k_pot{i}", [(0, 0), (.24, 0), (.25, .55), (.22, .58), (0, .58)], st, None, (x0 + 1.0 + .55 * i, 12.35, z0 + .1))
    bx("k_shelf", (x1 - 5.5, 15.2, 4.05), (x1 - 1.6, 16, 4.15), pbr("b_shelf", "#8FA3B0", .4, .1))
    for i, (h, col) in enumerate(((.62, "#C2341F"), (.60, "#E0A92A"), (.50, "#D9D2C4"), (.62, "#8A9BA3"), (.55, "#B5442E"), (.60, "#66839A"))): lathe(f"k_btl{i}", [(0, 0), (.14, 0), (.15, h * .65), (.06, h * .85), (.05, h), (0, h)], pbr("b_b" + col, col, .35, .3), None, (x1 - 4.70 + .5 * i, 15.55, 4.15))
    lathe("k_btltop", [(0, 0), (.055, 0), (.02, .16), (0, .16)], pbr("b_yel", "#E3B52E", .4, .2), None, (x1 - 4.70, 15.55, 4.75)); bx("k_mon", (x1 - 3.1, 14.7, 2.75), (x1 - 2.0, 15.0, 3.55), blk, .04); bx("k_jar", (x1 - 1.6, 14.9, 2.75), (x1 - 1.1, 15.4, 3.4), blk, .08)
    for i in range(30):     # awning: sloped red pan-tile roof with ribs
        u = x0 - .5 + (x1 - x0 + 1.0) * (i + .5) / 30; tube(f"k_aw{i}", [(u, y + .05, 6.62), (u, y - .55, 6.28), (u, y - 1.05, 5.92)], .155, red, None, 6, 10)
    mesh("k_awb", [(x0 - .5, y + .05, 6.62), (x1 + .5, y + .05, 6.62), (x1 + .5, y - 1.05, 5.92), (x0 - .5, y - 1.05, 5.92)], [(0, 1, 2, 3)], red); bx("k_awf", (x0 - .5, y - 1.1, 5.80), (x1 + .5, y - .9, 5.94), pbr("b_red_d", "#5E1410", .6, 0))
    n = 7; bw = (x1 - x0) / n
    for i in range(n): P.picture(f"menu{i}", f"menu{(0, 1, 3, 1, 2, 4, 0)[i]}.png", bw * .955, 1.02, (x0 + bw * (i + .5), y - .10, 5.42), 0, frame=False, emit=1.8)
    bx("k_mbar", (x0, y - .14, 4.84), (x1, y + .2, 4.92), red); bx("k_mbt", (x0, y - .14, 5.92), (x1, y + .2, 6.05), red); cook("cook", (KX - 3.05, 13.6, 2.25), rad(-20)); bpy.data.objects["cook"].scale = (.72,) * 3; S["kitchen_x"] = KX
def build_room(E_=None, school="YALE"):
    P._LAN.clear(); S = {}; y0 = -17.0
    fl = pattern("b_floor", "ShaderNodeTexChecker", {"Color1": "#D9B98C", "Color2": "#33231D"}, {"Scale": 1 / 1.5}, .32); ce = pattern("b_ceil", "ShaderNodeTexBrick", {"Color1": "#EED9CC", "Color2": "#EAD4C6", "Mortar": "#8A5E3C"}, {"offset": 0, "Scale": 1, "Brick Width": 2.5, "Row Height": 2.5, "Mortar Size": .045, "Mortar Smooth": .2}, .95)
    bx("floor", (-20, y0, -.2), (KX + 14, 17, 0), fl, .01); c = bx("ceiling", (-20, y0, CEIL), (KX + 14, 17, CEIL + .2), ce, .01); ghost(c)
    CN = (-4.7, 12.0); W1 = (-10.5, 1.0); wall("wall_left", W1, CN, -1); wall("wall_back", CN, (13.0, 12.0), -1); g3 = wall("wall_l2", (-10.5, y0), W1, -1); bx("wall_sep", (12.4, 11.0, 0), (12.9, 12.4, CEIL), wood("v")); wf = wall("wall_front", (KX + 13, y0), (-10.5, y0), -1); wr = wall("wall_right", (KX + 13, 12), (KX + 13, y0), -1)
    for w_ in (wf, wr, g3): ghost(w_)
    # family zone
    S["column"] = column("colA", .25, 2.95); S["pennant"] = (.0, 2.9); S["pennant_obj"] = pennant("penA", (-.72, 2.92, 4.80), 2.85)
    booth("bA", [(-4.5, -4.6), (-4.5, 2.35), (4.7, 2.35), (4.7, -3.2)], 2.0); S["table"] = table("tableA", (.1, -.95), rot=rad(-32), kind="light")
    ang = math.atan2(CN[1] - W1[1], CN[0] - W1[0])
    def onleft(d, z, f, w, h, **k): v = Vector((CN[0] - W1[0], CN[1] - W1[1])).normalized(); q = Vector(CN) - v * d; P.picture("al" + f + str(d), f, w, h, (q.x + v.y * .04, q.y - v.x * .04, z), ang, **k)
    onleft(.7, 4.6, "poster_dots.png", .75, 1.15, frame=False); onleft(2.6, 4.6, "landscape.png", 2.3, 1.75); onleft(4.6, 4.95, "scroll_red.png", .72, 2.2, frame=False); onleft(5.35, 4.15, "scroll_cream.png", .6, 1.3, frame=False); onleft(7.6, 4.8, "print_dark.png", 1.3, 1.5)
    for x, z, f, w, h, fr in ((-3.6, 4.7, "print_dark.png", .9, 1.5, True), (3.3, 4.9, "scroll_cream.png", .55, 1.35, False), (4.5, 4.45, "poster_dots.png", .95, 1.42, False), (9.6, 4.8, "landscape.png", 2.3, 1.7, True), (11.7, 4.9, "scroll_red2.png", .7, 2.1, False)): P.picture(f"ab{x}", f, w, h, (x, 11.96, z), 0, frame=fr)
    bx("door_f", (5.9, 11.75, 0), (8.0, 12.05, 5.5), wdark()); bx("door_g", (6.15, 11.7, 3.1), (7.75, 11.76, 5.25), pbr("b_glass", "#51616A", .15, .5))
    # kitchen zone
    kitchen(S); X = KX; column("colB", X + 5.0, 8.2, 3.3, 1.8); pennant("penB", (X + 4.0, 8.17, 5.72), 2.85, tilt=2); booth("bB", [(X - 1.75, 3.05), (X + 6.2, 3.05), (X + 6.2, -3.0)], 1.6); S["tableB"] = table("tableB", (X + .02, -.45), 3.25, 1.75, 0, "wood", "box")
    booth("bC", [(X - 13.0, 5.2), (X - 8.6, 5.2)], .3); booth("bD", [(X - 12.8, 9.6), (X - 8.4, 9.6)], .3, rail=False); table("tableC", (X - 10.6, 7.4), 3.4, 1.7, 0, "wood", "box")
    for x, z, f, w, h, fr in ((X - 9.6, 4.9, "scroll_cream.png", .75, 1.7, False), (X - 10.8, 4.6, "print_dark.png", .8, 1.4, True), (X + 2.75, 4.95, "print_dark.png", .5, 1.0, False), (X + 3.35, 4.6, "poster_flower.png", .8, 1.55, False), (X + 4.1, 4.9, "scroll_red.png", .55, 1.6, False), (X + 3.7, 3.9, "scroll_cream.png", .42, .9, False), (X + 2.8, 3.95, "scroll_cream.png", .4, .8, False)): P.picture(f"ak{x}{z}", f, w, h, (x, 11.66, z), 0, frame=fr)
    bx("post_k", (X + 1.75, 9.6, 0), (X + 2.55, 10.4, CEIL), wood("v"))
    # lanterns (x, y, z, r)
    L = [(-2.5, .1, 5.72, .70), (-6.6, 9.4, 5.45, .66), (-2.55, 7.4, 5.75, .72), (-8.0, 5.5, 5.75, .66), (3.55, 7.2, 5.95, .68), (8.4, 6.6, 5.1, .7), (7.6, .6, 5.9, .7), (-7.2, -3.2, 5.8, .7), (2.8, -5.2, 6.0, .66), (11.0, 2.5, 5.6, .7),
         (X + .70, .9, 5.85, .60), (X + .62, 6.3, 5.35, .60), (X + .25, 9.0, 5.0, .6), (X - 6.6, 8.7, 5.2, .62), (X - 5.0, 1.6, 5.2, .62), (X + 7.6, 6.0, 5.2, .62), (X + 7.7, 9.0, 4.3, .6), (X - 9.5, 0.5, 5.8, .65), (X - 3.4, -5.5, 6.0, .66), (X + 4.6, -5.0, 6.0, .66)]
    S["lanterns"], S["lantern_objs"] = [], []
    for i, (x, y, z, r) in enumerate(L):
        g = P.lantern(f"lan{i}", (x, y, z), r, CEIL); S["lantern_objs"].append(next(o for o in g.children if o.type == "MESH")); ld = bpy.data.lights.new(f"lanL{i}", "POINT"); ld.color = (1, .56, .34); ld.shadow_soft_size = .5; lo = bpy.data.objects.new(f"lanL{i}", ld); lo.location = (x, y, z - .2); _link(lo); S["lanterns"].append(lo)
    S["lantern_mat"] = S["lantern_on"] = P.lantern_mat()
    # soft studio light: broad distant suns (never burn out whoever stands closest) + warm ambient world
    def sun(n, rot, ang, col): d = bpy.data.lights.new(n, "SUN"); d.angle = rad(ang); d.color = col; o = bpy.data.objects.new(n, d); o.rotation_euler = [rad(a) for a in rot]; _link(o); return o
    def area(n, loc, rot, size, col): d = bpy.data.lights.new(n, "AREA"); d.size = size; d.color = col; o = bpy.data.objects.new(n, d); o.location = loc; o.rotation_euler = [rad(a) for a in rot]; _link(o); return o
    S["key"] = sun("key", (64, 0, -28), 40, (1, .95, .88)); S["fill"] = sun("fill", (62, 0, 48), 70, (1, .90, .80)); S["rim"] = sun("rim", (-48, 0, 20), 40, (1, .62, .40)); S["kitchen_light"] = area("kitchen_light", (KX - 3, 13.6, 6.6), (0, 0, 0), 6, (1, .95, .86))
    S["spot"] = area("spot", (6.2, 10.2, 6.8), (25, 0, 0), 1.2, (1, .72, .42)); S["moon"] = area("moon", (0, -8, 6.8), (40, 0, 0), 8, (.35, .55, 1)); S["door_light"] = area("door_light", (7, 9, 6.6), (0, 0, 0), 2, (1, .9, .75)); set_lighting(S, "day"); marks(); return S
def set_lighting(S, mode, focus_lantern=None):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]; b = S["lantern_mat"].node_tree.nodes["Principled BSDF"]; d = mode == "day"
    S["key"].data.energy = 3.6 if d else 0; S["fill"].data.energy = 1.55 if d else .10; S["rim"].data.energy = .8 if d else .15; S["kitchen_light"].data.energy = 330 if d else 0; S["spot"].data.energy = 40 if d else 0; S["moon"].data.energy = 0; S["door_light"].data.energy = 300 if mode == "doorway" else 0
    for i, l in enumerate(S["lanterns"]): l.data.energy = 26 if d else (140 if i == (focus_lantern or 0) else 8)
    bg.inputs[0].default_value = (1, .90, .80, 1); bg.inputs[1].default_value = .26 if d else .05; b.inputs["Emission Strength"].default_value = 1.0 if d else .8
def marks():
    """same mark names as the old set, so episode JSONs keep working."""
    M = mark
    for n, x, y in (("family", 0, 0), ("b2", KX, 0), ("b3", 0, 0), ("b4", KX, 0)):
        M(f"{n}_back_l", x - 1.5, y + 1.35, 0, "sit"); M(f"{n}_back_c", x, y + 1.35, 0, "sit"); M(f"{n}_back_r", x + 1.5, y + 1.35, 0, "sit"); M(f"{n}_front_l", x - 1.4, y - 3.0, 180, "sit"); M(f"{n}_front_r", x + 1.4, y - 3.0, 180, "sit"); M(f"{n}_table", x, y - .9, 0, "prop", TABLE + .01); M(f"{n}_aisle", x + 3.4, y - 2.8, -60)
    M("window", KX - 3, 13.2, 0, "stand", 1.0); M("door_in", 7, 10.4, 0); M("door_out", 7, 13.5, 0); M("door_inside", 7, 9, 0); M("aisle_mid", 9, 0, 0); M("aisle_front", 9, -3, 0); M("aisle_kitchen", KX - 5, 8, 0); M("lone_seat", KX + .1, 1.35, 0, "sit"); M("lone_table", KX, -.45, 0, "prop", TABLE + .01); M("lone_opposite", KX, -2.8, 180, "sit"); M("lone_side", KX - 2.4, 0, 90); M("center_front", 9, -6, 0); M("family_side", 3.3, .5, -90)
