"""fx.py - animated tea stream, steam and camera drift.  Everything is keyframed, so it survives a saved .blend and any frame range."""
import math
import bpy
from mathutils import Vector
from brick_engine import hexc
from figure_b import mesh, _cr, rad
import props_b as P
def curves(act):
    if hasattr(act, "fcurves"): return list(act.fcurves)
    return [c for l in act.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
def _lin(o):         # every key linear
    ad = o.animation_data
    if not ad or not ad.action: return
    for c in curves(ad.action):
        for k in c.keyframe_points: k.interpolation = "LINEAR"
def stream_mat():
    m = bpy.data.materials.get("b_tea_flow")
    if m: return m
    m = bpy.data.materials.new("b_tea_flow"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = .10; b.inputs["Coat Weight"].default_value = .4; b.inputs["Specular IOR Level"].default_value = .55; b.inputs["Alpha"].default_value = .90; b.inputs["Emission Strength"].default_value = .10; b.inputs["Emission Color"].default_value = (*hexc("#A8551F"), 1)
    c = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.name = "flow"; mp.inputs["Scale"].default_value = (5, 2.2, 1); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 1
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .34; e[0].color = (*hexc("#7A3A18"), 1); e[1].position = .68; e[1].color = (*hexc("#C07A48"), 1)
    L.new(c.outputs["UV"], mp.inputs[0]); L.new(mp.outputs[0], n.inputs[0]); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"]); return m
def stream(name, tips, end, f0, fps, r=.036, flow=1.9):
    """tips = spout position for every frame; the stream arcs out, then falls to `end` inside the cup.  Ripples travel down it."""
    a0 = Vector(tips[0]); e = Vector(end); dx = e.x - a0.x; dz = e.z - a0.z; SEG, R = 56, 14; k1, k2 = 2 * math.pi * 3.1, 2 * math.pi * 1.35
    Q = [a0 + Vector((-dx * .22, 0, .015)), a0 + Vector((dx * .30, 0, -.012)), a0 + Vector((dx * .70, 0, dz * .22)), a0 + Vector((dx * .93, 0, dz * .56)), e]
    def ring(s, dr=0, sx=0, sy=0):
        c = _cr(Q, s); t = (_cr(Q, min(1, s + .02)) - _cr(Q, max(0, s - .02))).normalized(); u = t.cross(Vector((0, 1, 0))).normalized(); v = u.cross(t); q = r * (1.18 - .42 * s ** .6) * (1 + dr); return [c + u * (q * math.cos(a)) + v * (q * math.sin(a)) + Vector((sx, sy, 0)) for a in [2 * math.pi * j / R for j in range(R)]]
    V, U, F = [], [], []
    for i in range(SEG + 1): V += ring(i / SEG); U += [(abs(2 * j / R - 1), i / SEG) for j in range(R)]
    for i in range(SEG):
        for j in range(R): a, b = i * R + j, i * R + (j + 1) % R; F.append((a, b, b + R, a + R))
    o = mesh(name, V, F, stream_mat(), None, uvs=U); o.shape_key_add(name="Basis"); env = lambda s: min(1, s * 5)
    def key(n, fn):
        k = o.shape_key_add(name=n); k.slider_min = -5; k.slider_max = 5
        for i in range(SEG + 1):
            for j, p in enumerate(fn(i / SEG)): k.data[i * R + j].co = p
        return k
    A = [key("r_s", lambda s: ring(s, .13 * env(s) * math.sin(k1 * s))), key("r_c", lambda s: ring(s, .13 * env(s) * math.cos(k1 * s))), key("w_s", lambda s: ring(s, 0, .010 * s * math.sin(k2 * s), .008 * s * math.cos(k2 * s))), key("w_c", lambda s: ring(s, 0, .010 * s * math.cos(k2 * s), -.008 * s * math.sin(k2 * s)))]
    M = [key("t" + ax, lambda s, i=i: [p + Vector([.1 * (1 - s) ** 2 if q == i else 0 for q in range(3)]) for p in ring(s)]) for i, ax in enumerate("xyz")]
    for i, tp in enumerate(tips):
        t = i / fps; w1 = 2 * math.pi * 4.3 * t; w2 = 2 * math.pi * 2.1 * t; d = (Vector(tp) - a0) / .1
        for k, v in zip(A + M, (math.cos(w1), -math.sin(w1), math.cos(w2), -math.sin(w2), d.x, d.y, d.z)): k.value = v; k.keyframe_insert("value", frame=f0 + i)
    s = stream_mat().node_tree.nodes["flow"].inputs["Location"]
    for fr, y in ((f0, 0), (f0 + len(tips), -flow * 2.2 * len(tips) / fps)): s.default_value = (0, y, 0); s.keyframe_insert("default_value", frame=fr)
    _lin(stream_mat().node_tree); return o
def steam(name, loc, cam, f0, n, fps, w=.9, h=1.1, k=.10, rise=.34):
    """soft wisps that climb and change shape (noise scrolls up and evolves)."""
    o = P.steam(name, loc, cam, w, h); m = o.data.materials[0].copy(); m.name = "b_" + name; o.data.materials[0] = m; N = m.node_tree.nodes
    nz = next(q for q in N if q.type == "TEX_NOISE"); nz.noise_dimensions = "4D"; mp = next(q for q in N if q.type == "MAPPING" and not q.inputs["Location"].default_value[0])
    for q in N:
        if q.type == "MATH" and not q.inputs[1].is_linked: q.inputs[1].default_value = k * 4
    for fr, t in ((f0, 0), (f0 + n, n / fps)): mp.inputs["Location"].default_value[1] = -rise * t * .7; mp.inputs["Location"].keyframe_insert("default_value", frame=fr); nz.inputs["W"].default_value = .32 * t; nz.inputs["W"].keyframe_insert("default_value", frame=fr)
    _lin(m.node_tree); return o
def camera_drift(cam, f0, n, push=.012, side=.02):
    """slow eased push-in along the view plus a hair of sideways move; push is a fraction of the focus distance."""
    p = cam.location.copy(); R3 = cam.matrix_basis.to_3x3(); fw = R3 @ Vector((0, 0, -1)); rt = R3 @ Vector((1, 0, 0)); D = cam.data.dof.focus_distance
    for i in range(n):
        u = i / max(1, n - 1); u = u * u * (3 - 2 * u) * .5 + u * .5; cam.location = p + fw * (D * push * u) + rt * (side * (u - .5)); cam.keyframe_insert("location", frame=f0 + i); cam.data.dof.focus_distance = D * (1 - push * u); cam.data.dof.keyframe_insert("focus_distance", frame=f0 + i)
