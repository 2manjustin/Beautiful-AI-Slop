"""props_b.py - DESIGN B props (all real geometry): teapot + tea stream, cup, pleated bao, plates, test paper, steam, lantern, art."""
import math, random
import bpy
from mathutils import Vector
from brick_engine import empty, hexc, _link
from figure_b import pbr, tex, mesh, loft, lathe, tube, blob, _cr, rad, _img
def china(): return pbr("b_china", "#D8D3CA", .28, .45, sss=.05, spec=.5)
def teapot(name, parent=None, loc=(0, 0, 0), handle=True):
    """Big white cafe teapot. Origin = top of the lid knob; spout towards -X. Tilt the returned empty about Y to pour."""
    g = empty(name, loc, parent); m = china(); b = empty(name + "_b", (0, 0, -1.42), g)
    lathe(name + "_body", [(0, 0), (.54, 0), (.57, .02), (.57, .10), (.60, .12), (.70, .14), (.73, .19), (.72, .30), (.60, 1.02), (.565, 1.08), (.52, 1.10), (.50, 1.085), (0, 1.085)], m, b, n=64)
    lathe(name + "_lid", [(.50, 1.08), (.50, 1.13), (.46, 1.17), (.30, 1.235), (.12, 1.27), (.085, 1.28), (.085, 1.31), (.12, 1.34), (.13, 1.385), (.10, 1.43), (0, 1.445)], m, b, n=64)
    tube(name + "_spout", [(-.52, 0, .26), (-.80, 0, .32), (-.96, 0, .52), (-1.00, 0, .80), (-1.13, 0, 1.12), (-1.31, 0, 1.16)], .165, m, b, 40, 24, taper=lambda t: 1.5 - 1.0 * min(1, t * 1.25) + (.12 if t > .93 else 0))
    if handle: tube(name + "_handle", [(.56, 0, .92), (.86, 0, 1.0), (1.0, 0, .72), (.90, 0, .40), (.66, 0, .30)], .075, m, b, 30, 16)
    tip = empty(name + "_tip", (-1.31, 0, 1.13), b); g["tip"] = tip.name; return g
def stream(name, p0, p1, parent=None):
    """tea from world p0 (spout tip) falling to p1 (surface in the cup)."""
    m = bpy.data.materials.get("b_tea_s")
    if not m:
        m = pbr("b_tea_s", "#9A4E1E", .08, .6, spec=.6); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = .35; b.inputs["Emission Color"].default_value = (*hexc("#A8551F"), 1); b.inputs["Emission Strength"].default_value = .18
    a, b = Vector(p0), Vector(p1); dx = b.x - a.x; Q = [a + Vector((.05, 0, .0)), a + Vector((dx * .55, 0, -.07)), a + Vector((dx * .9, 0, (b.z - a.z) * .42)), Vector((b.x, b.y, a.z + (b.z - a.z) * .75)), b]
    return tube(name, Q, .062, m, parent, 40, 14, taper=lambda t: 1.1 - .35 * t + .05 * math.sin(t * 17))
def cup(name, parent=None, loc=(0, 0, 0), tea=True, s=1.0):
    g = empty(name, loc, parent); g.scale = (s, s, s); m = china()
    lathe(name + "_c", [(0, 0), (.205, 0), (.215, .015), (.215, .10), (.255, .125), (.275, .16), (.278, .50), (.27, .515), (.255, .515), (.247, .50), (.242, .18), (.20, .14), (0, .14)], m, g, n=56)
    if tea: lathe(name + "_t", [(0, .40), (.244, .40)], pbr("b_tea", "#5E2A10", .08, .5), g, n=40)
    return g
def plate(name, parent=None, loc=(0, 0, 0), r=.80):
    g = empty(name, loc, parent); lathe(name + "_p", [(0, .03), (r * .55, .03), (r * .60, .0), (r * .64, .0), (r * .66, .035), (r * .97, .125), (r, .15), (r * .99, .175), (r * .96, .178), (r * .70, .095), (r * .62, .08), (0, .08)], china(), g, n=72); return g
def bao(name, parent=None, loc=(0, 0, 0), r=.34, seed=0):
    """pleated dumpling: squat body, 13 twisted pleats gathered into a small open crown."""
    m = bpy.data.materials.get("b_dough") or pbr("b_dough", "#E6DAC2", .45, .12, sss=.25, spec=.4)
    q = random.Random(seed); prof = [(0, 0), (.70, 0), (.86, .03), (.97, .14), (1.0, .28), (.97, .46), (.88, .63), (.71, .78), (.50, .89), (.34, .96), (.25, 1.00), (.22, 1.04), (.24, 1.09), (.235, 1.115), (.17, 1.11), (.09, 1.05), (0, 1.02)]
    Q = [Vector((a, 0, b)) for a, b in prof]; NT, NA, n = 56, 120, 10; V, F = [], []; ph = q.uniform(0, 6)
    for i in range(NT + 1):
        t = i / NT; c = _cr(Q, t); amp = max(0, min(1, (c.z - .30) / .55)) if t < .9 else .7
        for j in range(NA):
            a = 2 * math.pi * j / NA; tw = a + .75 * max(0, c.z - .35) + ph; s = (tw * n / (2 * math.pi)) % 1; pl = s ** .7 if s < .82 else (1 - s) / .18 * .87     # asymmetric fold
            rr = max(0, c.x) * (1 + amp * .26 * (pl - .55)) * (1 + .018 * math.sin(2 * a + ph)); V.append((rr * r * math.cos(a), rr * r * math.sin(a), max(0, c.z * r * .98 + amp * r * .07 * (pl - .5))))
    for i in range(NT):
        for j in range(NA): a, b = i * NA + j, i * NA + (j + 1) % NA; F.append((a, b, b + NA, a + NA))
    return mesh(name, V, F, m, parent, loc, (0, 0, q.uniform(0, 6)))
def bao_plate(name, parent=None, loc=(0, 0, 0), layout="four", r=.8, s=.34):
    g = plate(name, parent, loc, r); L = {"four": [(-.42, -.05), (.10, -.22), (.42, .10), (-.12, .28)], "three": [(-.34, -.08), (.02, -.14), (.36, -.02)], "two": [(-.22, 0), (.24, -.04)], "mom": [(-.34, -.06), (-.10, -.16), (.30, -.08), (.02, .24)]}[layout]
    for i, (x, y) in enumerate(L): bao(f"{name}_b{i}", g, (x * r / .8, y * r / .8, .08), s, i + len(name))
    return g
def paper(name, parent=None, loc=(0, 0, 0), h=.92):
    w = h * 2 / 3; g = empty(name, loc, parent); m = tex("b_testpaper", "test.png", uv=True, rough=.85, bump=0); V, F, U = [], [], []; N = 10
    for i in range(N + 1):
        for j in range(N + 1): u, v = j / N, i / N; V.append((w * (u - .5), -.02 * math.sin(v * 3) + .015 * math.sin(u * 4), h * v)); U.append((u, v))
    for i in range(N):
        for j in range(N): a = i * (N + 1) + j; F.append((a, a + 1, a + N + 2, a + N + 1))
    o = mesh(name + "_m", V, F, m, g, uvs=U); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .012; return g
def steam(name, loc, cam, w=1.2, h=1.3, k=.17):
    """soft wisp card facing the camera (transparent, no shadow)."""
    m = bpy.data.materials.get("b_steam")
    if not m:
        m = bpy.data.materials.new("b_steam"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.remove(N["Principled BSDF"]); out = N["Material Output"]
        tr, em, mx = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeEmission"), N.new("ShaderNodeMixShader"); em.inputs["Color"].default_value = (.95, .82, .70, 1); em.inputs["Strength"].default_value = .7
        c = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.5, .7, 1); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Distortion"].default_value = 1.6
        g = N.new("ShaderNodeTexGradient"); g.gradient_type = "SPHERICAL"; m2 = N.new("ShaderNodeMapping"); m2.inputs["Location"].default_value = (-1, -1, 0); m2.inputs["Scale"].default_value = (2, 2, 1)
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .42; r.inputs["From Max"].default_value = .75; x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY"; y = N.new("ShaderNodeMath"); y.operation = "MULTIPLY"; y.inputs[1].default_value = k * 4
        L.new(c.outputs["UV"], mp.inputs[0]); L.new(mp.outputs[0], n.inputs[0]); L.new(n.outputs[0], r.inputs[0]); L.new(c.outputs["UV"], m2.inputs[0]); L.new(m2.outputs[0], g.inputs[0]); L.new(r.outputs[0], x.inputs[0]); L.new(g.outputs[1], x.inputs[1]); L.new(x.outputs[0], y.inputs[0])
        L.new(y.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    o = mesh(name, [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], m, None, loc, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    d = Vector(cam) - Vector(loc); o.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2); return o
_LAN = {}
def lantern_mat(strength=1.0):
    m = bpy.data.materials.get("b_lantern")
    if m: return m
    m = bpy.data.materials.new("b_lantern"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5; c = N.new("ShaderNodeTexCoord"); i = N.new("ShaderNodeTexImage"); i.image = _img("lantern_ink.png"); i.image.colorspace_settings.name = "Non-Color"; L.new(c.outputs["UV"], i.inputs[0])
    sx = N.new("ShaderNodeSeparateXYZ"); L.new(c.outputs["UV"], sx.inputs[0]); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements                       # edge red -> hot orange centre, hotter low
    e[0].position = 0; e[0].color = (*hexc("#FFA83E"), 1); e[1].position = 1; e[1].color = (*hexc("#C81C0A"), 1); k = r.color_ramp.elements.new(.30); k.color = (*hexc("#FF6220"), 1); k = r.color_ramp.elements.new(.55); k.color = (*hexc("#E6300F"), 1)
    a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = .22; L.new(sx.outputs[1], a.inputs[0]); f = N.new("ShaderNodeMath"); f.operation = "MULTIPLY"; f.inputs[1].default_value = .9; L.new(lw.outputs["Facing"], f.inputs[0]); L.new(f.outputs[0], a.inputs[2]); L.new(a.outputs[0], r.inputs[0])
    mx = N.new("ShaderNodeMixRGB"); mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L.new(r.outputs[0], mx.inputs[1]); L.new(i.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength; b.inputs["Base Color"].default_value = (*hexc("#5A0E06"), 1); b.inputs["Roughness"].default_value = .7; return m
def lantern(name, loc, r=.68, top=7.0):
    g = empty(name, loc); m = lantern_mat(); gold = pbr("b_gold", "#D79A34", .35, .2, metal=.75); fr = bpy.data.materials.get("b_fringe")
    if not fr: fr = pbr("b_fringe", "#E2A62C", .6, 0); b = fr.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*hexc("#F0A020"), 1); b.inputs["Emission Strength"].default_value = .32
    if "lan" not in _LAN:
        pr = []; n = 96
        for i in range(n + 1): t = i / n; a = -math.pi / 2 + rad(18) + (math.pi - 2 * rad(18)) * t; rr = 1 + .010 * math.cos(t * 26 * 2 * math.pi); pr.append((math.cos(a) ** .86 * rr, math.sin(a) * .86 * rr))
        o = lathe(name + "_m", pr, m, g, n=96); cp = lathe(name + "_caps", [(0, .87), (.30, .87), (.36, .83), (.36, .77), (.30, .74)], gold, g, n=40)
        c2 = lathe(name + "_capb", [(.30, -.74), (.37, -.78), (.37, -.86), (.33, -.89), (.31, -.86)], gold, g, n=40); V, F = [], []; q = random.Random(2); ns = 72
        for k in range(ns):
            a = 2 * math.pi * k / ns + q.uniform(-.02, .02); L = q.uniform(.44, .52); c, s = math.cos(a), math.sin(a); w = .0135; b = len(V)
            for z, rr in ((-.85, .335), (-.85 - L * .5, .345 + q.uniform(-.01, .012)), (-.85 - L, .35 + q.uniform(-.015, .02))):
                for u, v in ((-w, -w), (w, -w), (w, w), (-w, w)): V.append(((rr + v) * c - u * s, (rr + v) * s + u * c, z))
            for h in range(2):
                for j in range(4): F.append((b + h * 4 + j, b + h * 4 + (j + 1) % 4, b + h * 4 + 4 + (j + 1) % 4, b + h * 4 + 4 + j))
            F.append((b + 11, b + 10, b + 9, b + 8))
        f = mesh(name + "_fr", V, F, fr, g, smooth=False); obs = [o, cp, c2, f]; _LAN["lan"] = [q.data for q in obs]
    else:
        obs = []
        for d in _LAN["lan"]: o = bpy.data.objects.new(name + d.name[-4:], d); _link(o, g); obs.append(o)
    for o in obs: o.scale = (r, r, r)
    obs[0].visible_shadow = False; g.rotation_euler = (0, 0, (loc[0] * 7.3) % 1.0); lathe(name + "_cord", [(.014, r * .86), (.014, top - loc[2])], pbr("b_cord", "#2A1710", .8, 0), g, n=8); return g
def picture(name, f, w, h, loc, rotz=0., frame=True, emit=0.0, tilt=0.):
    """flat print (optionally framed) hung on a wall; faces -Y at rotz=0."""
    g = empty(name, loc); g.rotation_euler = (0, tilt, rotz); m = tex("b_art_" + f, f, uv=True, rough=.8, bump=0, emit=emit)
    mesh(name + "_p", [(-w / 2, -.05, -h / 2), (w / 2, -.05, -h / 2), (w / 2, -.05, h / 2), (-w / 2, -.05, h / 2)], [(0, 1, 2, 3)], m, g, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False)
    if frame:
        wd = pbr("b_frame", "#4A2618", .5, .1); t = .11
        for sx, sz, x, z in ((w + 2 * t, t, 0, h / 2 + t / 2), (w + 2 * t, t, 0, -h / 2 - t / 2), (t, h, -w / 2 - t / 2, 0), (t, h, w / 2 + t / 2, 0)): loft(name + "_f", [(-sz / 2, sx, .12), (sz / 2, sx, .12)], wd, g, .02, .02, .02, (x, -.06, z), k=2)
    return g
