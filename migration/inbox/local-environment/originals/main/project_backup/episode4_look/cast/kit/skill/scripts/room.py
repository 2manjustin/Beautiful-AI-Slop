"""room.py - DESIGN A set, modelled from the originals. build_room(E) -> S; every piece is also a reusable function.
World: floor z=0, ceiling z=6. The hero booth is a U (open to -Y) around x=0.9; its divider + pennant column stand at y=3.4,
the back wall at y=10, the open kitchen on the diagonal back-left. Room shell casts no shadows, so lights can sit above it."""
import json, math, os, random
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
    return pmat("booth_leather", "#AC271B", .40, .22, bump=.22, bscale=2.6, mottle=.26, spec=.45)


def baked(name, img, tiles, rough=.5, coat=.1, rot=0, spec=.35, emit=0, tint=1.0):
    """painted texture on the mesh's world-unit UVs (cheap: one image lookup, no procedural noise). tiles = repeats per unit"""
    if name in FS._M: return FS._M[name]
    m, N, L, b = _nt(name); uv = N.new("ShaderNodeUVMap"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (tiles, tiles, 1); mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot)); mp.inputs["Location"].default_value = (.37, .21, 0)
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, img + ".png"), check_existing=True); L.new(uv.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0]); col = t.outputs[0]
    if tint != 1.0:
        vm = N.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"; vm.inputs[1].default_value = tint if isinstance(tint, tuple) else (tint,) * 3; L.new(col, vm.inputs[0]); col = vm.outputs[0]
    L.new(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .35; b.inputs["Specular IOR Level"].default_value = spec
    if emit: L.new(col, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    FS._M[name] = m; return m


def painted(name, img=None, emit=.82, diff=.15, k=1.0):
    """backdrop paint: vertex colours hold the wall's / ceiling's soft light, so it needs no lamps and carries no noise"""
    if name in FS._M: return FS._M[name]
    m, N, L, b = _nt(name); a = N.new("ShaderNodeAttribute"); a.attribute_name = "Col"; col = a.outputs["Color"]
    if img:
        uv = N.new("ShaderNodeUVMap"); t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, img + ".png"), check_existing=True); t.image.colorspace_settings.name = "Non-Color"; L.new(uv.outputs[0], t.inputs[0])
        vm = N.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"; L.new(col, vm.inputs[0]); q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.inputs["Factor"].default_value = k; q.inputs[6].default_value = (.84, .84, .84, 1); L.new(t.outputs[0], q.inputs[7]); L.new(q.outputs[2], vm.inputs[1]); col = vm.outputs[0]
    v2 = N.new("ShaderNodeVectorMath"); v2.operation = "SCALE"; v2.inputs["Scale"].default_value = diff; L.new(col, v2.inputs[0]); L.new(v2.outputs[0], b.inputs["Base Color"])
    L.new(col, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit; b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0; FS._M[name] = m; return m


# ------------------------------------------------------------------ pieces
def booth(name, path, parent=None, top=2.5, seat=1.3, seams=2.86, mat=None, phase=0.0, crease=.075):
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
            fr = (s / seams + phase) % 1.0; dip = math.exp(-(min(fr, 1 - fr) * seams / .06) ** 2) * crease - .025 * math.sin(math.pi * fr) ** .7
            for d, z in sec: V.append(p + nr * (d - (dip if .1 < d and z > .5 else 0)) + Vector((0, 0, z - (dip * .6 if z > top - .2 or (nm == "seat" and z > seat - .1) else 0))))
        for i in range(n):
            for j in range(m - 1): F.append((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1))
        F.append(tuple(range(m))); F.append(tuple(n * m + j for j in range(m))[::-1])
        me = bpy.data.meshes.new(f"{name}_{nm}"); me.from_pydata([tuple(v) for v in V], [], F); me.update()
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        o = _finish(f"{name}_{nm}", me, mat or leather(), parent); sd = o.modifiers.new("ss", "SUBSURF"); sd.levels = 0; sd.render_levels = 1


def upath(x0, x1, yb, yf, r=1.3, n=12):
    """U path, back at yb, arms forward to yf. Walks so the inside is on the left."""
    p = [(x1, yf), (x1, yb - r)] + [(x1 - r + r * math.cos(a), yb - r + r * math.sin(a)) for a in [math.pi / 2 * i / n for i in range(1, n + 1)]]
    p += [(x0 + r, yb)] + [(x0 + r - r * math.sin(a), yb - r + r * math.cos(a)) for a in [math.pi / 2 * i / n for i in range(1, n + 1)]] + [(x0, yf)]
    return p


def table(name, loc, size, rot=0, col="tan", z=2.0, th=.24, corner=.28, parent=None, box_base=False):
    g = empty(f"{name}", (loc[0], loc[1], 0), parent); g.rotation_euler = (0, 0, math.radians(rot)); w, d = size[0] / 2, size[1] / 2; pts = []
    for cx, cy, a0 in ((w - corner, d - corner, 0), (-w + corner, d - corner, 90), (-w + corner, -d + corner, 180), (w - corner, -d + corner, 270)):
        pts += [(cx + corner * math.cos(math.radians(a0 + 90 * i / 8)), cy + corner * math.sin(math.radians(a0 + 90 * i / 8))) for i in range(9)]
    m = wood("table_tan", "#D4AE8D", "#D9B492", .42, .15, "X", .5) if col == "tan" else baked("table_far", "wood_col", 1 / 3.2, .5, .1, 90, tint=(.62, .66, .66)) if col == "dark" else wood("table_brown", "#AE7852", "#BA845D", .38, .2, "X", .7)
    n = len(pts); V = [(x, y, z) for x, y in pts] + [(x, y, z - th) for x, y in pts]; F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); _finish(f"{name}_top", me, m, g, bevel=.035, seg=3, angle=50)
    dk = wood("wood_dark", "#2A150C", "#4A2716", .5, .1, "X", .6)
    if box_base: block(f"{name}_base", (size[0] - .12, size[1] - .12, z - th - .02), (0, 0, (z - th) / 2), dk, g, .03)
    else: E.cyl(f"{name}_leg", .16, z - .2, (0, 0, (z - .2) / 2), pmat("steel_dark", "#4A4744", .35, .2, metallic=.7), g); E.cyl(f"{name}_foot", .7, .08, (0, 0, .05), pmat("steel_dark", "#4A4744"), g)
    return g


def lantern_mat():
    """self-lit paper: hot yellow core fading to orange-red at the rim, ink scrollwork from one baked texture. Emission only, so it never burns out"""
    if "lantern" in FS._M: return FS._M["lantern"]
    m, N, L, b = _nt("lantern"); M = lambda *x: E._nodes_math(m.node_tree, *x)
    uv = N.new("ShaderNodeUVMap"); t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, "lantern_orn.png"), check_existing=True); t.image.colorspace_settings.name = "Non-Color"
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6, 1, 1); L.new(uv.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0])
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0]); lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5; fc = M("SUBTRACT", 1.0, lw.outputs["Facing"])
    dv = M("SUBTRACT", sp.outputs[1], .47); k = M("MULTIPLY", M("POWER", fc, 3.0), M("EXPONENT", M("MULTIPLY", M("MULTIPLY", dv, dv), -9.0)))
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = 0; e[0].color = hexc("#E23A1E") + (1,); e[1].position = 1; e[1].color = hexc("#FFCD80") + (1,)
    for p, c in ((.16, "#F4492A"), (.42, "#F8683A"), (.68, "#F79E58")): q = e.new(p); q.color = hexc(c) + (1,)
    L.new(k, r.inputs[0]); ink = N.new("ShaderNodeMix"); ink.data_type = "RGBA"; ink.blend_type = "MULTIPLY"; ink.inputs["Factor"].default_value = 1; L.new(r.outputs[0], ink.inputs[6])
    q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.inputs[6].default_value = (.24, .10, .06, 1); q.inputs[7].default_value = (1, 1, 1, 1); L.new(t.outputs["Color"], q.inputs["Factor"]); L.new(q.outputs[2], ink.inputs[7])
    at = N.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "glow"; L.new(M("MULTIPLY", at.outputs["Fac"], 1.16), b.inputs["Emission Strength"]); L.new(ink.outputs[2], b.inputs["Emission Color"])
    b.inputs["Base Color"].default_value = (.03, .006, .003, 1); b.inputs["Roughness"].default_value = .8; b.inputs["Specular IOR Level"].default_value = .1; FS._M["lantern"] = m; return m


def fringe_mat():
    if "lantern_fringe" in FS._M: return FS._M["lantern_fringe"]
    m, N, L, b = _nt("lantern_fringe"); a = N.new("ShaderNodeAttribute"); a.attribute_name = "Col"; L.new(a.outputs["Color"], b.inputs["Base Color"]); L.new(a.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .55; b.inputs["Roughness"].default_value = .7; b.inputs["Specular IOR Level"].default_value = .2
    FS._M["lantern_fringe"] = m; return m


def lantern(name, loc, R=.6, glow=1.0, light=14, detail=True, parent=None):
    g = empty(name, loc, parent); g.scale = (R,) * 3; g.rotation_euler = (0, 0, random.Random(name).uniform(0, 6.28)); nu, nv = 72, 24; V, F, uv = [], [], []
    for j in range(nv + 1):
        a = math.radians(-68 + 136 * j / nv); rr = math.cos(a) ** .80; z = math.sin(a) * .84
        for i in range(nu + 1):
            t = i / nu; ph = (t * 12) % 1.0; sc = 1 - .022 * (1 - math.sin(math.pi * ph) ** .7) * (1 if j not in (0, nv) else .5)
            V.append((rr * sc * math.cos(2 * math.pi * t), rr * sc * math.sin(2 * math.pi * t), z)); uv.append((t, j / nv))
    F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); u = me.uv_layers.new(name="UVMap").data
    for l in me.loops: u[l.index].uv = uv[l.vertex_index]
    o = _finish(f"{name}_paper", me, lantern_mat(), g); o["glow"] = float(glow); o.visible_shadow = o.visible_glossy = False
    gold = pmat("lantern_gold", "#B9781E", .4, .1, metallic=.5)
    for s in (-1, 1):
        E.cyl(f"{name}_cap{s}", .375, .10, (0, 0, s * .80), gold, g, seg=36, bevel=.03); ring(f"{name}_capr{s}", .375, .026, gold, g, (0, 0, s * .76), "Z")
    hot = pmat("lantern_hot", "#FFC45E", .8, 0); hb = hot.node_tree.nodes["Principled BSDF"]; hb.inputs["Emission Color"].default_value = hexc("#FFC45E") + (1,); hb.inputs["Emission Strength"].default_value = .95; c = E.cyl(f"{name}_hot", .29, .13, (0, 0, -.90), hot, g, seg=28); c.visible_shadow = False     # light spilling out under the ring
    rng = random.Random(name); V, F, K = [], [], []; N_ = 84 if detail else 44
    for i in range(N_):   # one mesh of fine uneven threads
        a = 2 * math.pi * i / N_ + rng.uniform(-.035, .035); r0 = .345 - .035 * (i % 2); w = (.0125 if detail else .022) * rng.uniform(.7, 1.25); ln = rng.choice((.50, .52, .54, .56, .45, .36)) if i % 2 else rng.uniform(.49, .57); b = len(V); br = rng.choice((1.0, .92, .8, .62, .42)); c0 = [v * br for v in hexc("#E2A02C")]
        for k, (zz, rr) in enumerate(((-.84, r0), (-.84 - ln * .5, r0 + .010 + rng.uniform(-.008, .008)), (-.84 - ln, r0 + rng.uniform(-.018, .022)))):
            aa = a + (rng.uniform(-.03, .03) if k else 0)
            for q in range(4): V.append((math.cos(aa) * rr + w * math.cos(q * math.pi / 2 + a), math.sin(aa) * rr + w * math.sin(q * math.pi / 2 + a), zz)); K.append([v * (1.05, .92, .80)[k] for v in c0] + [1])
        for k in range(2):
            for q in range(4): F.append((b + k * 4 + q, b + k * 4 + (q + 1) % 4, b + k * 4 + 4 + (q + 1) % 4, b + k * 4 + 4 + q))
        F.append((b + 8, b + 9, b + 10, b + 11))
    me = bpy.data.meshes.new(f"{name}_fr"); me.from_pydata(V, [], F); me.update(); me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", [v for c in K for v in c]); _finish(f"{name}_fringe", me, fringe_mat(), g)
    E.cyl(f"{name}_wire", .014, 4, (0, 0, 2.85), pmat("wire", "#2A1A12", .6), g, seg=8)
    if light:
        l = bpy.data.lights.new(name, "POINT"); l.energy = light; l.color = (1, .36, .14); l.shadow_soft_size = R * .7; lo = bpy.data.objects.new(f"{name}_light", l); lo.location = loc; _link(lo, parent); lo["base"] = light
    return g


def pennant(name, loc, w=2.86, h=1.53, parent=None, rotz=0, shape=(0, 1, .635, .735), uvshape=(0, 1, .635, .735), uk=1.0):
    """felt pennant. shape = (bottom, top) at the hoist and (bottom, top) at the tip, as fractions of h; uvshape = the same for the artwork"""
    g = empty(name, loc, parent); g.rotation_euler = (0, 0, math.radians(rotz)); V, F, uv = [], [], []; n = 40; m = 10; lp = lambda a, u: (a[0] + (a[2] - a[0]) * u, a[1] + (a[3] - a[1]) * u)
    for i in range(n + 1):
        u = i / n; (b0, t0), (b1, t1) = lp(shape, u), lp(uvshape, u * uk)
        for j in range(m + 1):
            t = j / m; e = .010 * max(0, u - .975) / .025 * (abs(t - .5) * 2) ** 2; V.append((u * w - e, -.035 - .03 * math.sin(u * 5.0 + 1) * u - .012 * math.sin(u * 13 + j * .4), (b0 + (t0 - b0) * t) * h)); uv.append((u * uk, b1 + (t1 - b1) * t))
    F = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); q = me.uv_layers.new(name="UVMap").data
    for l in me.loops: q[l.index].uv = uv[l.vertex_index]
    o = _finish(f"{name}_felt", me, imgmat("pennant", os.path.join(TEX, "pennant.png"), .95, False, 0), g); sd = o.modifiers.new("s", "SOLIDIFY"); sd.thickness = .03
    fab = pmat("pennant_strip", "#DDCDBE", .9, 0, bump=.1); block(f"{name}_strip", (.105, .05, h + .06), (-.03, -.05, h / 2), fab, g, .012)
    for z in (h * .84, h * .14):
        for s in (-1, 1): plate(f"{name}_tie{z}{s}", [(-.06, z - .035), (-.06, z + .035), (-.34, z + s * .085 + .042), (-.33, z + s * .085 - .040)], -.065 - .01 * s, .015, fab, g, .004)
    tp = pmat("tape", "#D9A68C", .5, 0); tp.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .45; hx, hz = -.02, h - .06     # torn masking tape
    plate(f"{name}_tape", [(hx - .10, hz - .10), (hx + .06, hz - .02), (hx + .235, hz + .20), (hx + .195, hz + .205), (hx + .18, hz + .245), (hx + .145, hz + .235), (hx + .13, hz + .285), (hx + .10, hz + .26)], -.09, .006, tp, g, 0)
    return g


def paper_mat(img, gain):
    """wall paper that glows as softly as the painted wall behind it (so lanterns and spots cannot burn it out)"""
    k = f"paper_{img}{gain}"
    if k in FS._M: return FS._M[k]
    m = imgmat(k, os.path.join(TEX, img + ".png"), .9, False, 0, gain); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; nt.links.remove(b.inputs["Base Color"].links[0]); b.inputs["Base Color"].default_value = (.04, .028, .02, 1); b.inputs["Specular IOR Level"].default_value = 0; return m


def framed(name, img, loc, w, h, parent=None, rotz=0, frame=True, emit=0, ft=.13, mat=None):
    g = empty(name, loc, parent); g.rotation_euler = (0, 0, math.radians(rotz)); me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    q = me.uv_layers.new(name="UVMap").data
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): q[i].uv = c
    _finish(f"{name}_img", me, mat or imgmat(f"im_{img}{emit}", os.path.join(TEX, img + ".png"), .8, False, 0, emit), g, (0, -.05, 0))
    if frame:
        fm = wood("frame", "#24120A", "#3D2012", .5, .1); t = ft
        for x, z, a, b in ((0, h / 2 + t / 2, w + 2 * t, t), (0, -h / 2 - t / 2, w + 2 * t, t), (-w / 2 - t / 2, 0, t, h), (w / 2 + t / 2, 0, t, h)): block(f"{name}_f", (a, .12, b), (x, -.05, z), fm, g, .02)
    return g


def kitchen(loc, rotz, parent=None):
    """open kitchen facing local -Y: counter, tiled back wall, hood, red awning, lit menu boards, shelf, bottles"""
    g = empty("kitchen", loc, parent); g.rotation_euler = (0, 0, math.radians(rotz)); W = 8.6
    tile = grid_mat("kit_tile", "#948E83", "#7C766C", (.62, .31), .016, "#8A8479", "brick", .4, .15, (0, 2)); red = pmat("awning", "#7E1410", .55, .05); steel = pmat("steel", "#9A9B9C", .3, .1, metallic=.8); dk = wood("wood_mid", "#4A2614", "#7A4526", .5, .1, "X", .6)
    kg = pmat("kit_grey", "#8A847A", .7); kb = kg.node_tree.nodes["Principled BSDF"]; kb.inputs["Emission Color"].default_value = hexc("#6E665C") + (1,); kb.inputs["Emission Strength"].default_value = .28
    block("kit_wall", (W, .2, 6), (0, 2.6, 3), tile, g, 0); block("kit_side", (.2, 2.6, 6), (-W / 2, 1.3, 3), kg, g, 0)
    block("kit_counter", (W, .7, .22), (0, 0, 2.05), wood("counter_top", "#B07848", "#C98F5C", .4, .2, "X", .6), g, .04); block("kit_front", (W, .5, 1.95), (0, .02, .97), dk, g, .02)
    block("kit_head", (W, .35, 1.0), (0, .25, 5.5), red, g, .02)
    for i in range(17):   # tiled awning ribs
        x = -W / 2 + .25 + i * (W - .5) / 16; E.cyl(f"kit_rib{i}", .15, 1.25, (x, -.22, 5.32), red, g, rot=(math.radians(-38), 0, 0), seg=14)
    block("kit_awn", (W, .08, 1.15), (0, -.14, 5.28), pmat("awning2", "#5A0D0B", .6), g, .01, rot=(math.radians(-38), 0, 0)); block("kit_lip", (W, .16, .14), (0, -.58, 4.84), pmat("awning2", "#5A0D0B"), g, .03)
    framed("menu", "menu", (.01, -.10, 4.40), 7.2, .864, g, 0, False, emit=.46); block("menu_fr", (7.3, .16, .94), (.01, .0, 4.40), pmat("menu_red", "#8E1410", .5, .1), g, .02)
    block("hood", (2.6, 1.2, .6), (-2.7, 1.9, 3.85), steel, g, .06)
    for z in (3.05, 3.62): block("shelf", (4.4, .42, .06), (1.6, 2.28, z), steel, g, .015)
    sq = lambda i, x, z, c, h=.40, y=2.2: (E.cyl(f"bot{i}", .105, h, (x, y, z + h / 2 + .03), pmat(f"bot{c}", c, .4, .2), g, seg=18, bevel=.03), E.cone(f"botc{i}", .07, .02, .15, (x, y, z + h + .10), pmat(f"bot{c}", c), g, seg=14))
    for i, (x, c) in enumerate(((.05, "#C8321E"), (.32, "#D9A62A"), (.60, "#C8321E"), (.95, "#8A9098"), (1.5, "#D9A62A"), (1.8, "#C8321E"), (2.3, "#A8ADB4"), (2.7, "#5E646C"), (3.1, "#C23A24"))): sq(i, x, 3.05, c)
    for i, x in enumerate((.3, .7, 1.1, 1.9, 2.4, 2.9)): E.cyl(f"bowl{i}", .16, .14, (x, 2.25, 3.73), pmat("bowl", "#C9C6BF", .35, .3), g, seg=20, bevel=.03)
    block("range", (3.0, .9, 1.1), (-2.6, 1.9, 2.35), steel, g, .04); block("range_d", (2.6, .05, .5), (-2.6, 1.43, 2.45), pmat("rng_d", "#3A3B3D", .3, .3), g, .03); block("prep", (4.0, .8, .10), (1.9, 1.9, 2.42), steel, g, .02)
    for i in range(13): block(f"slot{i}", (.13, .5, .62), (-3.75 + i * .165, .12, 2.47), pmat("slot" + str(i % 3), ("#8C8A88", "#6E6C6B", "#A39F9A")[i % 3], .35, .3), g, .02)
    block("screen", (.75, .12, .55), (1.1, .15, 2.45), pmat("screen", "#17181B", .3, .3), g, .03); block("screen2", (.6, .5, .5), (-1.2, .3, 2.42), pmat("mach", "#2E2D2D", .35, .3), g, .05)
    l = bpy.data.lights.new("kitchen_light", "AREA"); l.energy = 95; l.shape = "RECTANGLE"; l.size = 4; l.size_y = 1.2; l.color = (.92, .96, 1.0); o = bpy.data.objects.new("kitchen_light", l); o.location = (0, 1.2, 4.7); _link(o, g)
    return g


# ------------------------------------------------------------------ sets laid out from the original frames (1920x1080 target pixels)
PENNANT = {   # position + size, shape (see pennant)
    "F1": (((-.07, COLY, 3.487), 2.38, 1.26), dict(shape=(0, 1, .635, .83), uvshape=(0, 1, .635, .735))),
    "F2": None, "F3": (((.11, COLY, 3.535), 2.87, 1.535), {})}


def ungrade(c, px, py):
    """8-bit colour wanted in the graded frame -> linear emission (inverse of grade_a + the Neutral view transform)"""
    q = math.sqrt(((px - 960) / 960) ** 2 + ((py - 540) / 540) ** 2) / 1.414; v = 1 - .22 * min(1, max(0, (q - .4) / .6)) ** 1.6; a = [min(1, x / 255 / v) for x in c]
    l = .3 * a[0] + .59 * a[1] + .11 * a[2]; a = [min(1, max(0, l + (x - l) / .9)) for x in a]; a = [x - .08 * (x - x * x) * (2 * x - 1) for x in a]
    a = [((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in a]; m = min(a); return [x + (math.sqrt(m / 6.25) - m if m < .04 else .04) for x in a]


def soft(pts, sig=95):
    """smooth colour field through sampled points [(px, py, r, g, b)]"""
    P = [(x, y, ungrade((r, g, b), x, y)) for x, y, r, g, b in pts]
    def f(px, py):
        W = 1e-12; c = [0, 0, 0]
        for x, y, k in P:
            d = (x - px) ** 2 + (y - py) ** 2; w = math.exp(-d / (2 * sig * sig)) + 1e-4 / (1 + d / 4e4) ** 2; W += w; c = [a + w * b for a, b in zip(c, k)]
        return [a / W for a in c] + [1]
    return f


def lay_backdrop(C, shot, S):
    col = json.load(open(os.path.join(TEX, "backdrop.json")))[shot]; pz = lambda px, py, d: tuple(C.at(px, py, d)); ry = C.yaw; out = []
    wdk = baked("wood_post", "wood_col", 1 / 3.2, .6, .05, 0, tint=(.62, .50, .42)); crn = baked("wood_crown", "wood_col", 1 / 3.2, .65, .03, 90, tint=(.24, .17, .13))
    lerp = lambda P, x: next(((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]), a[2] + (b[2] - a[2]) * (x - a[0]) / (b[0] - a[0])) for a, b in zip(P, P[1:]) if x <= b[0]), P[-1][1:])
    def mesh(nm, V, F, mat, cols=None, uv=None):
        me = bpy.data.meshes.new(nm); me.from_pydata(V, [], F); me.update()
        if uv:
            q = me.uv_layers.new(name="UVMap").data
            for l in me.loops: q[l.index].uv = uv[l.vertex_index]
        else: FS._uvbox(me)
        if cols: me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", [v for c in cols for v in c])
        o = _finish(nm, me, mat, None); o.visible_shadow = False; out.append(o); return o
    def grid(nu, nv): return [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    def wall(nm, top, pts, bot=760, nu=36, nv=18):
        """top = [(px, py, depth)]; painted wall from there down to pixel row `bot`"""
        f = soft(pts, 60); rs = random.Random(nm + shot); V, K = [], []; x0, x1 = top[0][0], top[-1][0]
        for j in range(nv + 1):
            for i in range(nu + 1): x = x0 + (x1 - x0) * i / nu; y, d = lerp(top, x); y = y + (bot - y) * j / nv; V.append(pz(x, y, d)); w = rs.uniform(.965, 1.035); K.append([c * w for c in f(x, y)[:3]] + [1])
        return mesh(nm, V, grid(nu, nv), painted("paint_wall"), K)
    def crown(nm, up, lo, off=.12):
        """moulding: a dark band between two pixel lines, just in front of the wall"""
        xs = sorted({p[0] for p in up + lo}); V = []
        for x in xs: (a, d), (b, _) = lerp(up, x), lerp(lo, x); V += [pz(x, a, d - off), pz(x, a + (b - a) * .72, d - off), pz(x, b, d - off * .3)]
        n = len(xs); return mesh(nm, V, [(i * 3 + k, i * 3 + 3 + k, i * 3 + 4 + k, i * 3 + 1 + k) for i in range(n - 1) for k in (0, 1)], crn)
    def ceiling(nm, x0, x1, y1, z, fams, pts, y0=-420, k=1.0):
        """flat ceiling at height z; fams = two joint directions, each (vanishing px, joint point, other joint point, joints between)"""
        f = soft(pts, 130); on = lambda px, py: C.plane(px, py, z); ax = []
        for vx, a, b, n in fams:
            d = C.fw + C.r * ((vx - 960) / C.f); nr = Vector((d.y, -d.x, 0)).normalized(); u0, u1 = on(*a).dot(nr), on(*b).dot(nr); ax.append((nr, u0, n / (u1 - u0) / 2))
        V, K, U = [], [], []; nu, nv = 40, 22
        for j in range(nv + 1):
            for i in range(nu + 1):
                x, y = x0 + (x1 - x0) * i / nu, y0 + (y1 - y0) * j / nv; p = on(x, y); V.append(tuple(p)); K.append(f(x, max(y, 0))); U.append(tuple((p.dot(nr) - u0) * k + .007 for nr, u0, k in ax))
        return mesh(nm, V, grid(nu, nv), painted(f"paint_ceil{k}", "ceil_tile", .92, k=k), K, U)
    def slab(nm, P, d, mat, th=.3, bev=.02):
        """flat piece through pixel corners P at depth d"""
        c = C.at(P[0][0], P[0][1], d); L_ = [((x - P[0][0]) / C.f * d, (P[0][1] - y) / C.f * d) for x, y in P]; o = plate(nm, L_, 0, th, mat, None, bev, 2, (0, 0, ry), tuple(c)); o.visible_shadow = False; out.append(o); return o
    def note(nm, img, x0, y0, x1, y1, d, emit=.42, fr=0, tilt=0):
        k = d / C.f; g = framed(nm, img, pz((x0 + x1) / 2, (y0 + y1) / 2, d), (x1 - x0) * k, (y1 - y0) * k, None, math.degrees(ry), bool(fr), 0, fr * k, paper_mat(img, emit)); g.rotation_euler = (0, math.radians(tilt), ry); out.append(g); return g
    R4 = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    dkr = baked("wood_dark", "wood_col", 1 / 3.2, .5, .1, 90, tint=(.36, .30, .26))
    if shot == "F1":
        z = 5.72; ceiling("ceilL", -260, 1010, 345, z, ((-550, (75, 165), (360, 115), -.5), (1200, (470, 30), (380, 140), 2)), col["ceil"]); ceiling("ceilR", 1010, 2180, 300, z, ((140, (1365, 85), (1560, 125), 1), (1925, (1440, 0), (1810, 0), 1)), col["ceil"])
        A = [(-260, 172, 15), (50, 232, 16), (340, 288, 18), (680, 330, 20)]; wall("wallL", A, col["wallL"]); crown("crownL", [(-260, 162, 15), (50, 222, 16), (340, 278, 18), (680, 330, 20)], [(-260, 200, 15), (50, 258, 16), (340, 306, 18), (680, 350, 20)])
        B = [(1000, 215, 17), (1365, 190, 15.5), (1660, 162, 14.4), (1920, 130, 13.6), (2180, 95, 12.8)]; wall("wallR", B, col["wallR"]); crown("crownR", [(1000, 208, 17), (1365, 183, 15.5), (1660, 155, 14.4), (1920, 124, 13.6), (2180, 90, 12.8)], [(1000, 236, 17), (1365, 215, 15.5), (1660, 192, 14.4), (1920, 170, 13.6), (2180, 146, 12.8)])
        slab("postL", [(-90, 110), (56, 110), (26, 680), (-90, 680)], 13, wdk); slab("postLcap", R4(-90, 86, 67, 136), 12.9, crn, .5)
        note("red", "scroll_red", 69, 350, 133, 516, 15.6, .62, tilt=2.5); note("nt", "note_text", 44, 496, 97, 584, 15.5, tilt=2); note("fl", "note_flower", 30, 402, 60, 482, 15.55); note("pic", "landscape", 170, 402, 372, 594, 15.9, .46, 11, tilt=.8)
        slab("farTop", R4(1862, 776, 2100, 802), 12.6, baked("far_table", "wood_col", 1 / 3.2, .5, .1, 90, tint=(1.35, 1.35, 1.3)), 1.0); slab("farFront", R4(1874, 802, 2100, 1100), 12.9, crn)
    elif shot == "F2":
        ceiling("ceil2", -260, 2180, 262, 5.62, ((785, (530, 0), (275, 0), 1), (60000, (500, 70), (500, 112), 1)), col["ceil"], k=.8)
        wall("wallL", [(-300, 205, 19.6), (104, 205, 19.6)], col["wallL"], 720, 10); slab("beamL", R4(-300, 138, 62, 214), 19.4, crn); wall("wallR", [(1112, 196, 19.6), (2180, 196, 19.6)], col["wallR"], 720)
        slab("beamR", R4(1240, 176, 2180, 207), 19.4, crn); slab("postA", R4(1157, 90, 1216, 700), 18.6, baked("wood_post_l", "wood_col", 1 / 3.2, .6, .05, 0, tint=(1.0, .82, .66)), .2); slab("postB", R4(1214, 90, 1251, 700), 18.62, wdk, .2); slab("postCap", R4(1149, 84, 1257, 104), 18.5, crn, .3)
        note("side", "scroll_cream", 33, 272, 92, 396, 19.3); note("sidepic", "landscape", -70, 345, 14, 470, 19.3, .25, 12)
        for nm, im, a, b, c, d, t in (("n1", "note_dark", 1250, 305, 1273, 400, 0), ("n2", "note_flower", 1290, 334, 1333, 400, 4), ("n3", "note_green", 1281, 384, 1320, 470, 1), ("n4", "scroll_red", 1339, 283, 1398, 428, 0), ("n5", "note_text", 1250, 402, 1276, 470, 0), ("n6", "note_text", 1322, 411, 1364, 488, -3)): note(nm, im, a, b, c, d, 19.35 - .02 * int(nm[1]), tilt=t)
        S["column"].hide_render = S["div"].hide_render = S["div_rail"].hide_render = True; wc = baked("wood_col", "wood_col", 1 / 3.2, .55, .06); slab("col2", R4(1405, -90, 1812, 580), 12.9, wc, .3); slab("col2side", R4(1810, -90, 1914, 580), 12.88, wdk, .3); slab("rail2", R4(672, 556, 1990, 575), 14.0, dkr, .5); slab("rail2f", R4(672, 573, 1990, 626), 14.1, dkr, .4)
        k = 12.8 / C.f; p = pennant("pennant2", pz(1487, 376, 12.8), 356 * k, 250 * k, None, math.degrees(ry), (0, 1, .90, .985), (0, 1, .635, .735), 1.15); out.append(p)
        jar = pmat("jar", "#C9A08C", .4, .1); q = C.at(1146, 520, 17.5); E.cyl("jar", .098, .36, tuple(q), jar, None, seg=20, bevel=.03); E.cyl("jarlid", .105, .07, (q.x, q.y, q.z + .21), pmat("jarlid", "#2A1812", .6), None, seg=20)
        q = C.at(1112, 512, 17.7); E.cyl("pot", .13, .26, (q.x, q.y, q.z - .04), pmat("plantpot", "#5A3A28", .7), None, seg=18); rng = random.Random(3)
        for i in range(9): a = rng.uniform(0, 6.28); E.sphere(f"leaf{i}", .075, (q.x + .09 * math.cos(a), q.y + .09 * math.sin(a), q.z + .14 + rng.uniform(0, .17)), pmat("leaf", "#39502A", .6), None, scale=(1, 1, 1.3), seg=10)
    else:
        ceiling("ceil3", -260, 1000, 215, 5.62, ((-900, (430, 100), (200, 20), .5), (1350, (300, 60), (480, 20), .5)), col["ceil"], k=.45)
        A = [(-260, -30, 16.5), (0, 25, 17), (570, 146, 19.5), (690, 150, 18.8)]; wall("wallL", A, col["wallL"], 640); crown("crownL", [(-260, -40, 16.5), (0, 15, 17), (570, 139, 19.5), (690, 146, 18.8)], [(-260, 0, 16.5), (0, 57, 17), (570, 158, 19.5), (690, 154, 18.8)])
        B = [(980, 60, 17.5), (1290, 5, 16.5), (1450, -25, 16), (2180, -160, 14)]; wall("wallR", B, col["wallR"], 640, 44, 24); crown("crownR", [(980, 45, 17.5), (1290, -8, 16.5), (1450, -34, 16), (2180, -170, 14)], [(980, 80, 17.5), (1290, 27, 16.5), (1450, -1, 16), (2180, -130, 14)])
        note("red", "scroll_red", -40, 166, 23, 360, 16.8); note("picA", "landscape", 68, 220, 230, 430, 17, .55, 13); note("picB", "landscape", 330, 272, 476, 458, 17.8, .22, 11); note("fl", "note_flower", 594, 300, 638, 390, 18.6, .40); note("nt", "note_text", 641, 235, 672, 283, 18.4, .40)
        note("n1", "note_text", 1272, 226, 1327, 329, 16.1, .54, tilt=2); note("n2", "note_circ", 1356, 280, 1436, 402, 15.9, .68)
        fm = baked("door_frame", "wood_col", 1 / 3.2, .6, .05, 0, tint=(.62, .52, .46)); slab("doorT", R4(1470, 246, 1900, 273), 15.2, fm, .25); slab("doorL", R4(1470, 246, 1499, 520), 15.2, fm, .25)
        gl = pmat("door_glass", "#1E2220", .3, .1); gb = gl.node_tree.nodes["Principled BSDF"]; gb.inputs["Emission Color"].default_value = hexc("#6C716A") + (1,); gb.inputs["Emission Strength"].default_value = .75; slab("doorG", R4(1497, 270, 1900, 520), 15.35, gl, .05, 0)
        gw = pmat("door_win", "#6A706A", .5, 0); gb = gw.node_tree.nodes["Principled BSDF"]; gb.inputs["Emission Color"].default_value = hexc("#8C9690") + (1,); gb.inputs["Emission Strength"].default_value = .8; slab("doorW", R4(1528, 292, 1620, 330), 15.3, gw, .04, 0); slab("doorD", R4(1497, 270, 1512, 520), 15.32, pmat("door_dk", "#221C18", .6), .04, 0)
        slab("sill", R4(1338, 487, 1900, 500), 14.6, pmat("sill_red", "#5E1812", .5, .1), .5, .01)
    return out


def build_room(E_=None, lanterns=None, hero_table=None, art=True, booth_right=-1.3, wall_rot=0.0, booth_left=-1.3, drop=0.0, tilt=0.0, backdrop=None):
    """whole restaurant. lanterns = [(x, y, z, R)], hero_table = dict(loc, size, rot, col, box_base). Returns handles.
    backdrop = (cam, "F1"|"F2"|"F3"): replaces the generic back wall, crown, posts, beams and wall art by a set laid out from that original frame."""
    if backdrop: art = False; wall_rot = drop = tilt = 0
    S = {"lanterns": []}; shell = []; wd = baked("wood_col", "wood_col", 1 / 3.2, .55, .06); dk = baked("wood_dark", "wood_col", 1 / 3.2, .5, .1, 90, tint=(.36, .30, .26)); dkz = baked("wood_darkz", "wood_col", 1 / 3.2, .5, .1, 0, tint=(.36, .30, .26)); pl = plaster()
    fl = block("floor", (44, 40, .2), (0, 0, -.1), baked("floor", "floor", 1 / 15.2, .36, .2), None, 0); fl.rotation_euler = (0, 0, math.radians(45))
    ce = block("ceiling", (44, 40, .2), (0, 0, CEIL + .1), baked("ceil", "ceil_tile", 1 / 4.4, .95, 0, 0, 0, .13, (.56, .40, .25)), None, 0); shell += [ce]; ce.rotation_euler = (-math.radians(tilt), 0, math.radians(wall_rot or 18))
    if drop: ce.location = Vector((.9, 10, CEIL - drop + .1)) + ce.rotation_euler.to_matrix() @ Vector((0, -12, 0))      # back ceiling slopes down to the far wall
    x0, x1 = -6.0, 8.5   # hero divider + column
    S["div"] = block("div", (x1 - x0, .3, 2.5), ((x0 + x1) / 2, COLY - .2, 1.25), dkz, None, .02); S["div_rail"] = block("div_rail", (x1 - x0 + .1, .56, .34), ((x0 + x1) / 2, COLY - .28, 2.62), dk, None, .04)
    col = S["column"] = block("column", (COLW, 1.5, CEIL + 1.4), (COLX, COLY + .75, CEIL / 2 + .7), wd, None, .04); col.visible_shadow = False
    pw = PENNANT.get(backdrop[1] if backdrop else "F3"); S["pennant"] = pennant("pennant", *pw[0], **pw[1]) if pw else None
    shell.append(block("wall_back", (26, .3, CEIL), (4.7, 10.15, CEIL / 2), pl, None, 0)); block("wains", (22, .2, 1.9), (4.7, 9.95, .95), dkz, None, .02); block("wains_r", (22, .3, .2), (4.7, 9.9, 1.95), dk, None, .03); block("crown", (22, .4, .30), (4.7, 9.85, CEIL - drop - .15), dk, None, .03)
    for x in (-6.2, 3.6, 10.4): S[f"post{x}"] = block("post", (.7, .7, CEIL), (x, 9.6, CEIL / 2), dkz, None, .03)
    W_ = [shell[-1]] + [o for o in bpy.data.objects if o.name.split(".")[0] in ("wains", "wains_r", "crown", "post")]
    for y in ((5.6,) if wall_rot else (7.6, 4.6)): b = block("beam", (34, .42, .30), (2, y, CEIL - .06 - drop + (10 - y) * math.sin(math.radians(tilt))), dk, None, .03); b.visible_shadow = False; W_.append(b)
    shell.append(block("wall_right", (.3, 24, CEIL), (13.2, 0, CEIL / 2), pl, None, 0)); shell.append(block("wall_left", (.3, 26, CEIL), (-15, -2, CEIL / 2), pl, None, 0)); shell.append(block("wall_front", (30, .3, CEIL), (0, -16, CEIL / 2), pl, None, 0))
    if art:
        for i, (nm, x, z, w, h, fr) in enumerate((("landscape", -3.0 - (1.15 if wall_rot else 0), 3.35 - (.25 if wall_rot else 0), 1.75, 1.75, 1), ("scroll_red", -4.75 - (.35 if wall_rot else 0), 3.95 - (.2 if wall_rot else 0), .52, 1.55, 0), ("scroll_art", -5.05 - (.25 if wall_rot else 0), 2.75, .5, .85, 0), ("scroll_cream", -1.55, 3.6, .5, 1.5, 0), ("scroll_art", 5.05, 3.65, .62, 1.15, 0), ("scroll_cream", 4.35, 4.1, .4, 1.1, 0), ("scroll_red", -6.35, 4.0, .5, 1.5, 0), ("scroll_cream", -7.0, 3.0, .45, 1.0, 0), ("landscape", 8.0, 3.5, 1.9, 1.7, 1))):
            W_.append(framed(f"art{i}", nm, (x, 9.93, z), w * (.78 if wall_rot else 1), h * (.78 if wall_rot else 1), None, 0, bool(fr)))
    if backdrop:
        shell = [o for o in shell if o not in W_]
        for o in W_: bpy.data.objects.remove(o, do_unlink=True)
        W_ = []; ce.location.z += .25; S["backdrop"] = lay_backdrop(backdrop[0], backdrop[1], S)
    if wall_rot:      # the originals' back wall runs away to the right, which gives the sloping crown and beams
        pv = empty("wall_pivot", (.9, 10, 0)); pv.rotation_euler = (0, 0, math.radians(wall_rot))
        for o in W_: o.parent = pv; o.matrix_parent_inverse = Matrix.Translation((-.9, -10, 0))
    sx = {"F1": .58, "F3": 2.24}.get(backdrop[1] if backdrop else "", 2.24); booth("hero", [(4.75, booth_right)] + upath(-3.0, 4.75, 3.12, booth_left)[1:], phase=-(1.82 - booth_right + 2.04 + 3.45 - sx) / 2.86)      # sx = where a leather seam falls on the back rest
    booth("farL", [(-11.2, -4.4), (-8.4, -1.6)]); table("farLt", (-8.4, -4.6), (2.0, 1.6), 45, "brown", corner=.15)
    booth("farR", [(9.0, 5.4), (5.4, 5.4)], top=2.4); table("farRt", (7.2, 3.9), (2.2, 1.5), 0, "tan", corner=.15)
    S["kitchen"] = kitchen((-8.9, 4.9, 0), 45)
    if not backdrop: block("kit_post", (.75, .75, CEIL), (-5.75, 8.1, CEIL / 2), dkz, None, .03).rotation_euler = (0, 0, math.radians(45))
    if hero_table: S["table"] = table("hero_table", **hero_table)
    for i, (x, y, z, R) in enumerate(lanterns or [(-2.2, 2, 4.7, .6), (3.2, 5, 4.6, .5), (-4, 7, 4.3, .5)]): S["lanterns"].append(lantern(f"lan{i}", (x, y, z), R))
    for o in shell: o.visible_shadow = False
    for k, m in FS._M.items():      # soft self-lit paint, paper and threads: seen and bounced, but not sampled as thousands of tiny lamps (faster)
        if k.startswith(("paint_", "paper_", "lantern", "kit_grey", "door_", "ceil", "im_menu")): m.cycles.emission_sampling = "NONE"
    for i, (x, y, e) in enumerate(((-4.6, 7.9, 95), (-1.6, 8.3, 70), (6.0, 8.0, 75), (9.5, 7, 45), (-1.8, 5.8, 40), (-7.5, 1.5, 70), (-10, -3, 60))):   # recessed warm downlights
        l = bpy.data.lights.new(f"down{i}", "SPOT"); l.energy = e * 18; l.spot_size = math.radians(105); l.spot_blend = .8; l.color = (1, .64, .41); l.shadow_soft_size = .3; o = bpy.data.objects.new(f"down{i}", l); v = Matrix.Rotation(math.radians(wall_rot if y > 5 else 0), 3, 'Z') @ Vector((x - .9, y - 10, 0)); o.location = (.9 + v.x, 10 + v.y, CEIL - .25 - drop + (.5 if backdrop else 0)); _link(o); S.setdefault("down", []).append(o)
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
