"""teafx.py - pouring tea and steam, baked as shape key values and node value keys (no drivers, no handlers)."""
import math
import bpy
from mathutils import Vector
import figure_sculpt as FS, props_a as P
def curves(act): return list(act.fcurves) if hasattr(act, "fcurves") else [c for l in act.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
def linear(idb):
    if idb.animation_data and idb.animation_data.action:
        for c in curves(idb.animation_data.action):
            for k in c.keyframe_points: k.interpolation = "LINEAR"
def spout_track(pot, spout, n, f0=1):
    """opening of the spout for every frame, read from the baked pot"""
    sc = bpy.context.scene; o = bpy.data.objects[spout]; co = [v.co for v in o.data.vertices]; e = min(co, key=lambda v: v.x - v.z); ring = [v for v in co if (v - e).length < .24][-20:]; m = sum((Vector(v) for v in ring), Vector()) / len(ring); out = []
    for i in range(n): sc.frame_set(f0 + i); out.append(o.matrix_world @ m)
    return out
def stream(name, tips, end, f0, fps, r=.040, flow=1.7):
    """tips = spout opening for every frame.  The tea arcs out of the spout, falls to `end` (just under the tea surface); ripples run down it."""
    a0 = Vector(tips[0]); e = Vector(end); d = e - a0; SEG, R = 56, 16; k1, k2 = 2 * math.pi * 3.1, 2 * math.pi * 1.35; h = Vector((d.x, d.y, 0)); z = lambda v: Vector((0, 0, v)); Q = [a0 - h * .25 - z(.02), a0 + h * .34 + z(.004), a0 + h * .70 + z(d.z * .20), a0 + h * .93 + z(d.z * .56), e]
    def ring(s, dr=0, sx=0, sy=0):
        c = FS._cr(Q, s); t = (FS._cr(Q, min(1, s + .02)) - FS._cr(Q, max(0, s - .02))).normalized(); u = t.cross(Vector((0, 1, 0))).normalized(); v = u.cross(t); q = r * (1.22 - .44 * s ** .6) * (1 + dr); return [c + u * (q * math.cos(a)) + v * (q * math.sin(a)) + Vector((sx, sy, 0)) for a in [2 * math.pi * j / R for j in range(R)]]
    V = [p for i in range(SEG + 1) for p in ring(i / SEG)]; F = [(i * R + j, i * R + (j + 1) % R, (i + 1) * R + (j + 1) % R, (i + 1) * R + j) for i in range(SEG) for j in range(R)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); uv = me.uv_layers.new(name="UVMap").data
    for l in me.loops: i, j = divmod(l.vertex_index, R); uv[l.index].uv = (abs(2 * j / R - 1), i / SEG)
    me.shade_smooth(); base = FS.pmat("tea", "#7A3514", .12, .5); m = base.copy(); m.name = "tea_flow"; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Alpha"].default_value = .88
    c = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4, 2.2, 1); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 1; g = N.new("ShaderNodeValToRGB"); el = g.color_ramp.elements; el[0].position = .34; el[0].color = (.125, .026, .006, 1); el[1].position = .70; el[1].color = (.33, .105, .032, 1)
    L.new(c.outputs["UV"], mp.inputs[0]); L.new(mp.outputs[0], n.inputs[0]); L.new(n.outputs[0], g.inputs[0]); L.new(g.outputs[0], b.inputs["Base Color"]); me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.shape_key_add(name="Basis"); env = lambda s: min(1, s * 5)
    def key(nm, fn):
        k = o.shape_key_add(name=nm); k.slider_min, k.slider_max = -5, 5
        for i in range(SEG + 1):
            for j, p in enumerate(fn(i / SEG)): k.data[i * R + j].co = p
        return k
    A = [key("r_s", lambda s: ring(s, .11 * env(s) * math.sin(k1 * s))), key("r_c", lambda s: ring(s, .11 * env(s) * math.cos(k1 * s))), key("w_s", lambda s: ring(s, 0, .009 * s * math.sin(k2 * s), .007 * s * math.cos(k2 * s))), key("w_c", lambda s: ring(s, 0, .009 * s * math.cos(k2 * s), -.007 * s * math.sin(k2 * s)))]
    M = [key("t" + ax, lambda s, i=i: [p + Vector([.1 * (1 - s) ** 2 if q == i else 0 for q in range(3)]) for p in ring(s)]) for i, ax in enumerate("xyz")]
    for i, tp in enumerate(tips):
        t = i / fps; w1 = 2 * math.pi * 3.1 * t; w2 = 2 * math.pi * 1.7 * t; q = (Vector(tp) - a0) / .1
        for k, v in zip(A + M, (math.cos(w1), -math.sin(w1), math.cos(w2), -math.sin(w2), q.x, q.y, q.z)): k.value = v; k.keyframe_insert("value", frame=f0 + i)
    s = mp.inputs["Location"]
    for fr, y in ((f0, 0), (f0 + len(tips), -flow * 2.2 * len(tips) / fps)): s.default_value = (0, y, 0); s.keyframe_insert("default_value", frame=fr)
    linear(m.node_tree); return o
def steam(name, loc, f0, n, fps, w=.95, h=1.25, rotz=0, a=.20, rise=.36, evolve=.30):
    """soft wisps that climb and change shape"""
    FS._M.pop("steam", None); o = P.steam(name, loc, w, h, rotz, a); m = o.data.materials[0]; m.name = "steam_" + name; FS._M.pop("steam", None); N = m.node_tree.nodes; nz = next(q for q in N if q.type == "TEX_NOISE"); mp = next(q for q in N if q.type == "MAPPING"); nz.noise_dimensions = "4D"
    for fr, t in ((f0, 0), (f0 + n, n / fps)): mp.inputs["Location"].default_value[2] = -rise * t; mp.inputs["Location"].keyframe_insert("default_value", frame=fr); nz.inputs["W"].default_value = evolve * t; nz.inputs["W"].keyframe_insert("default_value", frame=fr)
    linear(m.node_tree); return o
