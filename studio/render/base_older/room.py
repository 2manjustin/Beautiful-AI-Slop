"""room.py - DESIGN A set, modelled from the originals. build_room(E) -> S; every piece is also a reusable function.
World: floor z=0, ceiling z=6. The hero booth is a U (open to -Y) around x=0.9; its divider + pennant column stand at y=3.4,
the back wall at y=10, the open kitchen on the diagonal back-left. Room shell casts no shadows, so lights can sit above it."""
import math, os, random
import bpy
from mathutils import Vector, Matrix
import brick_engine as E
from brick_engine import empty, hexc, _link
import figure_sculpt as FS
from figure_sculpt import pmat, imgmat, plate, stroke, block, TEX, _finish, ring

CEIL = 5.6; COLX, COLY, COLW = .9, 3.4, 3.1


def _nt(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def wood(name, dark, light, rough=.5, coat=.12, axis="Z", scale=1.0, seams=0.0):
    if name in FS._M: return FS._M[name]
    m, N, L, b = _nt(name); tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); s = [5 * scale] * 3; s["XYZ".index(axis)] = .28 * scale; mp.inputs["Scale"].default_value = s
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 7; nz.inputs["Distortion"].default_value = .8; nz.inputs["Roughness"].default_value = .62
    L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .30; e[0].color = hexc(dark) + (1,); e[1].position = .72; e[1].color = hexc(light) + (1,)
    L.new(nz.outputs["Fac"], r.inputs[0]); col = r.outputs[0]
    if seams:
        sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); f = E._nodes_math(m.node_tree, "FRACT", E._nodes_math(m.node_tree, "ADD", E._nodes_math(m.node_tree, "DIVIDE", sp.outputs[0], seams), .37))
        q = E._nodes_math(m.node_tree, "MULTIPLY_ADD", E._nodes_math(m.node_tree, "LESS_THAN", f, .012), -.55, 1.0); vm = N.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; L.new(col, vm.inputs[0]); L.new(q, vm.inputs["Scale"]); col = vm.outputs[0]
    L.new(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .35; b.inputs["Specular IOR Level"].default_value = .35
    FS._M[name] = m; return m


def grid_mat(name, a, b_, size, line=.02, linecol=None, checker=False, rough=.4, coat=.2, axes=(0, 1), emit=0):
    """square tiles with grout; checker = alternate colours"""
    if name in FS._M: return FS._M[name]
    m, N, L, b = _nt(name); M = lambda *x: E._nodes_math(m.node_tree, *x)
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    sx, sy = size if isinstance(size, tuple) else (size, size); u, v = M("DIVIDE", sp.outputs[axes[0]], sx), M("DIVIDE", sp.outputs[axes[1]], sy)
    if checker == "brick": u = M("ADD", u, M("MULTIPLY", M("FLOORED_MODULO", M("FLOOR", v), 2.0), .5))
    ch = M("FLOORED_MODULO", M("ADD", M("FLOOR", u), M("FLOOR", v)), 2.0)
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = hexc(a) + (1,); mx.inputs[7].default_value = hexc(b_) + (1,)
    if checker is True: L.new(ch, mx.inputs["Factor"])
    else: mx.inputs["Factor"].default_value = 0
    fu, fv = M("FRACT", u), M("FRACT", v); g = M("MAXIMUM", M("LESS_THAN", fu, line / sx), M("LESS_THAN", fv, line / sy))
    m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; L.new(g, m2.inputs["Factor"]); L.new(mx.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = hexc(linecol or b_) + (1,)
    L.new(m2.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
    if emit: L.new(m2.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    FS._M[name] = m; return m


def plaster():
    if "plaster" in FS._M: return FS._M["plaster"]
    m, N, L, b = _nt("plaster"); tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.3; nz.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .3; e[0].color = hexc("#BC8154") + (1,); e[1].position = .7; e[1].color = hexc("#CF9869") + (1,)
    L.new(nz.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .9; FS._M["plaster"] = m; return m


def leather():
    return pmat("booth_leather", "#A11A12", .40, .10, bump=.10, bscale=5, mottle=.10, spec=.45)


# ------------------------------------------------------------------ pieces
def booth(name, path, parent=None, top=2.5, seat=1.3, seams=1.35):
    """curved padded booth: `path` = [(x, y)] polyline of the BACK line, seat on its left-hand side (inside of the U)."""
    P = [Vector((x, y, 0)) for x, y in path]; S = [0]
    for i in range(1, len(P)): S.append(S[-1] + (P[i] - P[i - 1]).length)
    n = int(S[-1] / .06); LTH = S[-1]
    def at(s):
        for i in range(1, len(P)):
            if s <= S[i] or i == len(P) - 1:
                u = (s - S[i - 1]) / max(1e-6, S[i] - S[i - 1]); return P[i - 1].lerp(P[i], u)
    back = [(.0, .2), (.0, top - .1), (.04, top - .02), (.14, top + .03), (.27, top + .0), (.35, top - .1), (.40, top - .35), (.44, top - .75), (.46, seat + .02), (.40, seat - .1)]
    st = [(.3, .18), (.3, seat - .08), (.5, seat - .0), (.95, seat + .025), (1.30, seat - .0), (1.42, seat - .09), (1.44, seat - .26), (1.38, seat - .36), (1.36, .18)]
    for nm, sec in (("back", back), ("seat", st)):
        V, F, m = [], [], len(sec)
        for i in range(n + 1):
            s = LTH * i / n; p = at(s); t = (at(min(LTH, s + .1)) - at(max(0, s - .1))).normalized(); nr = Vector((-t.y, t.x, 0))
            fr = (s / seams) % 1.0; dip = math.exp(-(min(fr, 1 - fr) * seams / .045) ** 2) * .045 - .025 * math.sin(math.pi * fr) ** .7
            for d, z in sec: V.append(p + nr * (d - (dip if .1 < d and z > .5 else 0)) + Vector((0, 0, z - (dip * .6 if z > top - .2 or (nm == "seat" and z > seat - .1) else 0))))
        for i in range(n):
            for j in range(m - 1): F.append((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1))
        F.append(tuple(range(m))); F.append(tuple(n * m + j for j in range(m))[::-1])
        me = bpy.data.meshes.new(f"{name}_{nm}"); me.from_pydata([tuple(v) for v in V], [], F); me.update()
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        o = _finish(f"{name}_{nm}", me, leather(), parent); sd = o.modifiers.new("ss", "SUBSURF"); sd.levels = 0; sd.render_levels = 1


def upath(x0, x1, yb, yf, r=1.3, n=12):
    """U path, back at yb, arms forward to yf. Walks so the inside is on the left."""
    p = [(x1, yf), (x1, yb - r)] + [(x1 - r + r * math.cos(a), yb - r + r * math.sin(a)) for a in [math.pi / 2 * i / n for i in range(1, n + 1)]]
    p += [(x0 + r, yb)] + [(x0 + r - r * math.sin(a), yb - r + r * math.cos(a)) for a in [math.pi / 2 * i / n for i in range(1, n + 1)]] + [(x0, yf)]
    return p


def table(name, loc, size, rot=0, col="tan", z=2.0, th=.24, corner=.28, parent=None, box_base=False):
    g = empty(f"{name}", (loc[0], loc[1], 0), parent); g.rotation_euler = (0, 0, math.radians(rot)); w, d = size[0] / 2, size[1] / 2; pts = []
    for cx, cy, a0 in ((w - corner, d - corner, 0), (-w + corner, d - corner, 90), (-w + corner, -d + corner, 180), (w - corner, -d + corner, 270)):
        pts += [(cx + corner * math.cos(math.radians(a0 + 90 * i / 8)), cy + corner * math.sin(math.radians(a0 + 90 * i / 8))) for i in range(9)]
    m = wood("table_tan", "#D3AC8B", "#DBB694", .42, .15, "X", .5) if col == "tan" else wood("table_brown", "#A56F4A", "#C48E66", .38, .2, "X", .7)
    n = len(pts); V = [(x, y, z) for x, y in pts] + [(x, y, z - th) for x, y in pts]; F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); _finish(f"{name}_top", me, m, g, bevel=.035, seg=3, angle=50)
    dk = wood("wood_dark", "#2A150C", "#4A2716", .5, .1, "X", .6)
    if box_base: block(f"{name}_base", (size[0] - .12, size[1] - .12, z - th - .02), (0, 0, (z - th) / 2), dk, g, .03)
    else: E.cyl(f"{name}_leg", .16, z - .2, (0, 0, (z - .2) / 2), pmat("steel_dark", "#4A4744", .35, .2, metallic=.7), g); E.cyl(f"{name}_foot", .7, .08, (0, 0, .05), pmat("steel_dark", "#4A4744"), g)
    return g


def lantern_mat():
    if "lantern" in FS._M: return FS._M["lantern"]
    m, N, L, b = _nt("lantern"); M = lambda *x: E._nodes_math(m.node_tree, *x)
    uv = N.new("ShaderNodeUVMap"); t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, "lantern_orn.png"), check_existing=True); t.image.colorspace_settings.name = "Non-Color"
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6, 1, 1); L.new(uv.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0])
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0]); v = sp.outputs[1]
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .35; fc = M("SUBTRACT", 1.0, lw.outputs["Facing"])
    dv = M("SUBTRACT", v, .36); g = M("EXPONENT", M("MULTIPLY", M("MULTIPLY", dv, dv), -9.0)); k = M("MULTIPLY", M("POWER", fc, 1.5), g)
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = 0; e[0].color = hexc("#B8180C") + (1,); e[1].position = 1; e[1].color = hexc("#FFB45A") + (1,)
    q = e.new(.38); q.color = hexc("#EE3A1E") + (1,); q = e.new(.72); q.color = hexc("#FF6A34") + (1,); L.new(k, r.inputs[0])
    u12 = M("FRACT", M("MULTIPLY", sp.outputs[0], 12.0)); rib = M("LESS_THAN", M("MINIMUM", u12, M("SUBTRACT", 1.0, u12)), .022)
    ink = M("MULTIPLY", M("MULTIPLY_ADD", t.outputs["Color"], .85, .15), M("MULTIPLY_ADD", rib, -.45, 1.0))
    st = M("MULTIPLY", M("MULTIPLY_ADD", k, .85, .58), ink); at = N.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "glow"; L.new(M("MULTIPLY", st, at.outputs["Fac"]), b.inputs["Emission Strength"])
    L.new(r.outputs[0], b.inputs["Emission Color"]); b.inputs["Base Color"].default_value = hexc("#8E130A") + (1,); b.inputs["Roughness"].default_value = .6
    FS._M["lantern"] = m; return m


def lantern(name, loc, R=.6, glow=1.0, light=14, detail=True, parent=None):
    g = empty(name, loc, parent); g.scale = (R,) * 3; nu, nv = 96, 28; V, F, uv = [], [], []
    for j in range(nv + 1):
        a = math.radians(-66 + 132 * j / nv); rr = math.cos(a) ** .82; z = math.sin(a) * .86
        for i in range(nu + 1):
            t = i / nu; ph = (t * 12) % 1.0; sc = 1 - .035 * (1 - math.sin(math.pi * ph) ** .7) * (1 if j not in (0, nv) else .5)
            V.append((rr * sc * math.cos(2 * math.pi * t), rr * sc * math.sin(2 * math.pi * t), z)); uv.append((t, j / nv))
    F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); u = me.uv_layers.new(name="UVMap").data
    for l in me.loops: u[l.index].uv = uv[l.vertex_index]
    o = _finish(f"{name}_paper", me, lantern_mat(), g); o["glow"] = float(glow); o.visible_shadow = o.visible_glossy = False
    gold = pmat("lantern_gold", "#C98A22", .35, .2, metallic=.55); fr = pmat("lantern_fringe", "#D9921C", .6, .05, spec=.3); fb = fr.node_tree.nodes["Principled BSDF"]
    fb.inputs["Emission Color"].default_value = hexc("#E08A10") + (1,); fb.inputs["Emission Strength"].default_value = .22
    for s in (-1, 1):
        E.cyl(f"{name}_cap{s}", .40, .13, (0, 0, s * .82), gold, g, seg=36, bevel=.03); ring(f"{name}_capr{s}", .40, .028, gold, g, (0, 0, s * .765), "Z")
    rng = random.Random(int(abs(loc[0] * 97 + loc[1] * 31))); V, F = [], []; N_ = 70 if detail else 36
    for i in range(N_):   # one mesh of thin fringe strands, two rows
        a = 2 * math.pi * i / N_ + rng.uniform(-.02, .02); r0 = .385 - .05 * (i % 2); w = .017 if detail else .03; ln = rng.uniform(.54, .62); b = len(V)
        for k, (zz, rr) in enumerate(((-.86, r0), (-.86 - ln * .5, r0 + .008 + rng.uniform(-.006, .006)), (-.86 - ln, r0 + rng.uniform(-.015, .02)))):
            for q in range(4): V.append((math.cos(a) * rr + w * math.cos(q * math.pi / 2 + a), math.sin(a) * rr + w * math.sin(q * math.pi / 2 + a), zz))
        for k in range(2):
            for q in range(4): F.append((b + k * 4 + q, b + k * 4 + (q + 1) % 4, b + k * 4 + 4 + (q + 1) % 4, b + k * 4 + 4 + q))
        F.append((b + 8, b + 9, b + 10, b + 11))
    me = bpy.data.meshes.new(f"{name}_fr"); me.from_pydata(V, [], F); me.update(); _finish(f"{name}_fringe", me, fr, g)
    E.cyl(f"{name}_wire", .02, 4, (0, 0, 2.85), pmat("wire", "#2A1A12", .6), g, seg=8)
    if light:
        l = bpy.data.lights.new(name, "POINT"); l.energy = light; l.color = (1, .36, .14); l.shadow_soft_size = R * .7; lo = bpy.data.objects.new(f"{name}_light", l); lo.location = loc; _link(lo, parent); lo["base"] = light
    return g


def pennant(name, loc, w=2.72, h=1.36, parent=None, rotz=0):
    g = empty(name, loc, parent); g.rotation_euler = (0, 0, math.radians(rotz)); V, F, uv = [], [], []; n = 40; m = 10; tip = .10
    for i in range(n + 1):
        u = i / n; top, bot = (h - (h * .42) * u), (0 + (h * .58 - tip) * u)
        for j in range(m + 1):
            z = bot + (top - bot) * j / m; V.append((u * w, -.035 - .03 * math.sin(u * 5.0 + 1) * u - .012 * math.sin(u * 13 + j * .4), z)); uv.append((u, z / h))
    F = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); q = me.uv_layers.new(name="UVMap").data
    for l in me.loops: q[l.index].uv = uv[l.vertex_index]
    o = _finish(f"{name}_felt", me, imgmat("pennant", os.path.join(TEX, "pennant.png"), .9, False, 0), g); sd = o.modifiers.new("s", "SOLIDIFY"); sd.thickness = .03
    fab = pmat("pennant_strip", "#E6DDD0", .85, 0, bump=.1); block(f"{name}_strip", (.12, .05, h + .06), (-.03, -.05, h / 2), fab, g, .012)
    for z in (h * .86, h * .12):
        for s in (-1, 1): plate(f"{name}_tie{z}{s}", [(-.06, z - .035), (-.06, z + .035), (-.36, z + s * .10 + .04), (-.36, z + s * .10 - .035)], -.065 - .01 * s, .015, fab, g, .004)
    tp = pmat("tape", "#C9A79A", .4, 0); tp.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .55
    plate(f"{name}_tape", [(-.05, h - .13), (.07, h - .09), (.20, h + .20), (.08, h + .22)], -.09, .006, tp, g, 0)
    return g


def framed(name, img, loc, w, h, parent=None, rotz=0, frame=True, emit=0):
    g = empty(name, loc, parent); g.rotation_euler = (0, 0, math.radians(rotz)); me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    q = me.uv_layers.new(name="UVMap").data
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): q[i].uv = c
    _finish(f"{name}_img", me, imgmat(f"im_{img}{emit}", os.path.join(TEX, img + ".png"), .8, False, 0, emit), g, (0, -.05, 0))
    if frame:
        fm = wood("frame", "#24120A", "#3D2012", .5, .1); t = .13
        for x, z, a, b in ((0, h / 2 + t / 2, w + 2 * t, t), (0, -h / 2 - t / 2, w + 2 * t, t), (-w / 2 - t / 2, 0, t, h), (w / 2 + t / 2, 0, t, h)): block(f"{name}_f", (a, .12, b), (x, -.05, z), fm, g, .02)
    return g


def kitchen(loc, rotz, parent=None):
    """open kitchen facing local -Y: counter, tiled back wall, hood, red awning, lit menu boards, shelf, bottles"""
    g = empty("kitchen", loc, parent); g.rotation_euler = (0, 0, math.radians(rotz)); W = 8.6
    tile = grid_mat("kit_tile", "#D8D5CE", "#A7A299", (.62, .31), .02, "#A19D95", "brick", .3, .3, (0, 2)); red = pmat("awning", "#7E1410", .55, .05); steel = pmat("steel", "#9A9B9C", .3, .1, metallic=.8); dk = wood("wood_mid", "#4A2614", "#7A4526", .5, .1, "X", .6)
    block("kit_wall", (W, .2, 6), (0, 2.6, 3), tile, g, 0); block("kit_side", (.2, 2.6, 6), (-W / 2, 1.3, 3), plaster(), g, 0)
    block("kit_counter", (W, .7, .22), (0, 0, 2.05), wood("counter_top", "#8A532D", "#B0753F", .4, .2, "X", .6), g, .04); block("kit_front", (W, .5, 1.95), (0, .02, .97), dk, g, .02)
    block("kit_head", (W, .35, 1.0), (0, .25, 5.5), red, g, .02)
    for i in range(17):   # tiled awning ribs
        x = -W / 2 + .25 + i * (W - .5) / 16; E.cyl(f"kit_rib{i}", .15, 1.25, (x, -.22, 5.32), red, g, rot=(math.radians(-38), 0, 0), seg=14)
    block("kit_awn", (W, .08, 1.15), (0, -.14, 5.28), pmat("awning2", "#5A0D0B", .6), g, .01, rot=(math.radians(-38), 0, 0)); block("kit_lip", (W, .16, .14), (0, -.58, 4.84), pmat("awning2", "#5A0D0B"), g, .03)
    framed("menu", "menu", (-.15, -.10, 4.32), 7.2, .98, g, 0, False, emit=.52); block("menu_fr", (7.36, .16, 1.12), (-.15, .0, 4.32), pmat("menu_red", "#A81612", .4, .2), g, .03)
    block("hood", (2.6, 1.2, .6), (-2.7, 1.9, 3.85), steel, g, .06)
    for z in (3.05, 3.62): block("shelf", (4.4, .42, .06), (1.6, 2.28, z), steel, g, .015)
    sq = lambda i, x, z, c, h=.40, y=2.2: (E.cyl(f"bot{i}", .105, h, (x, y, z + h / 2 + .03), pmat(f"bot{c}", c, .4, .2), g, seg=18, bevel=.03), E.cone(f"botc{i}", .07, .02, .15, (x, y, z + h + .10), pmat(f"bot{c}", c), g, seg=14))
    for i, (x, c) in enumerate(((.05, "#C8321E"), (.32, "#D9A62A"), (.60, "#C8321E"), (.95, "#8A9098"), (1.5, "#D9A62A"), (1.8, "#C8321E"), (2.3, "#A8ADB4"), (2.7, "#5E646C"), (3.1, "#C23A24"))): sq(i, x, 3.05, c)
    for i, x in enumerate((.3, .7, 1.1, 1.9, 2.4, 2.9)): E.cyl(f"bowl{i}", .16, .14, (x, 2.25, 3.73), pmat("bowl", "#C9C6BF", .35, .3), g, seg=20, bevel=.03)
    block("range", (3.0, .9, 1.1), (-2.6, 1.9, 2.35), steel, g, .04); block("range_d", (2.6, .05, .5), (-2.6, 1.43, 2.45), pmat("rng_d", "#3A3B3D", .3, .3), g, .03); block("prep", (4.0, .8, .10), (1.9, 1.9, 2.42), steel, g, .02)
    for i in range(13): block(f"slot{i}", (.13, .5, .62), (-3.75 + i * .165, .12, 2.47), pmat("slot" + str(i % 3), ("#8C8A88", "#6E6C6B", "#A39F9A")[i % 3], .35, .3), g, .02)
    block("screen", (.75, .12, .55), (1.1, .15, 2.45), pmat("screen", "#17181B", .3, .3), g, .03); block("screen2", (.6, .5, .5), (-1.2, .3, 2.42), pmat("mach", "#2E2D2D", .35, .3), g, .05)
    l = bpy.data.lights.new("kitchen_light", "AREA"); l.energy = 210; l.shape = "RECTANGLE"; l.size = 4; l.size_y = 1.2; l.color = (.92, .96, 1.0); o = bpy.data.objects.new("kitchen_light", l); o.location = (0, 1.2, 4.7); _link(o, g)
    return g


def build_room(E_=None, lanterns=None, hero_table=None, art=True, booth_right=-1.3, wall_rot=0.0, booth_left=-1.3, drop=0.0, tilt=0.0):
    """whole restaurant. lanterns = [(x, y, z, R)], hero_table = dict(loc, size, rot, col, box_base). Returns handles."""
    S = {"lanterns": []}; shell = []; wd = wood("wood_col", "#4B2313", "#83492A", .48, .12, "Z", .9, seams=.98); dk = wood("wood_dark", "#2A150C", "#4A2716", .5, .1, "X", .6); dkz = wood("wood_darkz", "#2A150C", "#4A2716", .5, .1, "Z", .6); pl = plaster()
    fl = block("floor", (44, 40, .2), (0, 0, -.1), grid_mat("floor", "#2B2320", "#C9B08A", 1.15, .02, "#1A1512", True, .32, .25), None, 0); fl.rotation_euler = (0, 0, math.radians(45))
    ce = block("ceiling", (44, 40, .2), (0, 0, CEIL + .1), grid_mat("ceil", "#C8AA88", "#C8AA88", (2.4, 1.5), .055, "#6E5036", False, .9, 0, (0, 1), .16), None, 0); shell += [ce]; ce.rotation_euler = (-math.radians(tilt), 0, math.radians(wall_rot or 18))
    if drop: ce.location = Vector((.9, 10, CEIL - drop + .1)) + ce.rotation_euler.to_matrix() @ Vector((0, -12, 0))      # back ceiling slopes down to the far wall
    x0, x1 = -6.0, 8.5   # hero divider + column
    block("div", (x1 - x0, .3, 2.5), ((x0 + x1) / 2, COLY - .2, 1.25), dkz, None, .02); block("div_rail", (x1 - x0 + .1, .56, .34), ((x0 + x1) / 2, COLY - .28, 2.62), dk, None, .04)
    col = block("column", (COLW, 1.5, CEIL), (COLX, COLY + .75, CEIL / 2), wd, None, .04); col.visible_shadow = False
    S["pennant"] = pennant("pennant", (COLX - 1.03, COLY, 3.52))
    shell.append(block("wall_back", (26, .3, CEIL), (4.7, 10.15, CEIL / 2), pl, None, 0)); block("wains", (22, .2, 1.9), (4.7, 9.95, .95), dkz, None, .02); block("wains_r", (22, .3, .2), (4.7, 9.9, 1.95), dk, None, .03); block("crown", (22, .4, .30), (4.7, 9.85, CEIL - drop - .15), dk, None, .03)
    for x in (-6.2, 3.6, 10.4): S[f"post{x}"] = block("post", (.7, .7, CEIL), (x, 9.6, CEIL / 2), dkz, None, .03)
    n0 = len(shell); W_ = [shell[-1]] + [o for o in bpy.data.objects if o.name.split(".")[0] in ("wains", "wains_r", "crown", "post")]
    for y in ((5.6,) if wall_rot else (7.6, 4.6)): b = block("beam", (34, .42, .30), (2, y, CEIL - .06 - drop + (10 - y) * math.sin(math.radians(tilt))), dk, None, .03); b.visible_shadow = False; W_.append(b)
    shell.append(block("wall_right", (.3, 24, CEIL), (13.2, 0, CEIL / 2), pl, None, 0)); shell.append(block("wall_left", (.3, 26, CEIL), (-15, -2, CEIL / 2), pl, None, 0)); shell.append(block("wall_front", (30, .3, CEIL), (0, -16, CEIL / 2), pl, None, 0))
    if art:
        for i, (nm, x, z, w, h, fr) in enumerate((("landscape", -3.0 - (1.15 if wall_rot else 0), 3.35 - (.25 if wall_rot else 0), 1.75, 1.75, 1), ("scroll_red", -4.75 - (.35 if wall_rot else 0), 3.95 - (.2 if wall_rot else 0), .52, 1.55, 0), ("scroll_art", -5.05 - (.25 if wall_rot else 0), 2.75, .5, .85, 0), ("scroll_cream", -1.55, 3.6, .5, 1.5, 0), ("scroll_art", 5.05, 3.65, .62, 1.15, 0), ("scroll_cream", 4.35, 4.1, .4, 1.1, 0), ("scroll_red", -6.35, 4.0, .5, 1.5, 0), ("scroll_cream", -7.0, 3.0, .45, 1.0, 0), ("landscape", 8.0, 3.5, 1.9, 1.7, 1))):
            W_.append(framed(f"art{i}", nm, (x, 9.93, z), w * (.78 if wall_rot else 1), h * (.78 if wall_rot else 1), None, 0, bool(fr)))
    if wall_rot:      # the originals' back wall runs away to the right, which gives the sloping crown and beams
        pv = empty("wall_pivot", (.9, 10, 0)); pv.rotation_euler = (0, 0, math.radians(wall_rot))
        for o in W_: o.parent = pv; o.matrix_parent_inverse = Matrix.Translation((-.9, -10, 0))
    booth("hero", [(4.75, booth_right)] + upath(-3.0, 4.75, 3.12, booth_left)[1:])
    booth("farL", [(-11.2, -4.4), (-8.4, -1.6)]); table("farLt", (-8.4, -4.6), (2.0, 1.6), 45, "brown", corner=.15)
    booth("farR", [(9.0, 5.4), (5.4, 5.4)], top=2.4); table("farRt", (7.2, 3.9), (2.2, 1.5), 0, "tan", corner=.15)
    S["kitchen"] = kitchen((-8.9, 4.9, 0), 45); block("kit_post", (.75, .75, CEIL), (-5.75, 8.1, CEIL / 2), dkz, None, .03).rotation_euler = (0, 0, math.radians(45))
    if hero_table: S["table"] = table("hero_table", **hero_table)
    for i, (x, y, z, R) in enumerate(lanterns or [(-2.2, 2, 4.7, .6), (3.2, 5, 4.6, .5), (-4, 7, 4.3, .5)]): S["lanterns"].append(lantern(f"lan{i}", (x, y, z), R))
    for o in shell: o.visible_shadow = False
    for i, (x, y, e) in enumerate(((-4.6, 7.9, 95), (-1.6, 8.3, 70), (6.0, 8.0, 75), (9.5, 7, 45), (-1.8, 5.8, 40), (-7.5, 1.5, 70), (-10, -3, 60))):   # recessed warm downlights
        l = bpy.data.lights.new(f"down{i}", "SPOT"); l.energy = e * 18; l.spot_size = math.radians(105); l.spot_blend = .8; l.color = (1, .64, .41); l.shadow_soft_size = .3; o = bpy.data.objects.new(f"down{i}", l); v = Matrix.Rotation(math.radians(wall_rot if y > 5 else 0), 3, 'Z') @ Vector((x - .9, y - 10, 0)); o.location = (.9 + v.x, 10 + v.y, CEIL - .25 - drop); _link(o); S.setdefault("down", []).append(o)
    w = bpy.context.scene.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (.62, .36, .20, 1); w.inputs[1].default_value = .22
    return S


def light_rig(cam_loc, subj, key=640, fill=520, rim=280, side=-1, key_off=6.5):
    """soft near-neutral key from beside/above the camera (big + far, so near figures never burn out), warm fill, warm rim"""
    c, s = Vector(cam_loc), Vector(subj); f = (s - c); f.z = 0; f.normalize(); r = Vector((f.y, -f.x, 0)); out = []
    def area(nm, loc, e, size, col):
        l = bpy.data.lights.new(nm, "AREA"); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new(nm, l); o.location = loc; _link(o)
        o.rotation_euler = (s - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); out.append(o); return o
    area("key", s - f * 10 + r * side * key_off + Vector((0, 0, 7.5)), key * 2.2, 5.0, (1, .94, .86))
    area("fill", s - f * 9 - r * side * 7 + Vector((0, 0, 2.2)), fill, 7, (1, .92, .86))
    area("rim", s + f * 5.5 - r * side * 4 + Vector((0, 0, 5.2)), rim, 3, (1, .84, .70))
    return out
