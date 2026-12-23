"""props_a.py - design A props: lathe teapot with real tea stream, footed cup, pleated bao, plates, test paper, steam."""
import math, os
import bpy
from mathutils import Vector
import brick_engine as E
from brick_engine import empty, _link
import figure_sculpt as FS
from figure_sculpt import pmat, imgmat, stroke, block, _finish, _cr, TEX


def china(): return pmat("china", "#CECAC3", .30, .25, spec=.45)


def lathe(name, prof, mat, parent, loc=(0, 0, 0), n=64):
    V = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]; m = len(prof)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return _finish(name, me, mat, parent, loc, bevel=.012, seg=2, angle=28)


def tube(name, pts, rad, mat, parent, n=20, seg=32, sq=1.0):
    P = [Vector(p) for p in pts]; V, F = [], []; up = Vector((0, 1, 0))
    for i in range(seg + 1):
        t = i / seg; c = _cr(P, t); tan = (_cr(P, min(1, t + .02)) - _cr(P, max(0, t - .02))).normalized(); a = tan.cross(up).normalized(); f = t * (len(rad) - 1); k = min(int(f), len(rad) - 2); r = rad[k] + (rad[k + 1] - rad[k]) * (f - k)
        for j in range(n): q = 2 * math.pi * j / n; V.append(tuple(c + a * r * math.cos(q) + up * r * sq * math.sin(q)))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(seg) for j in range(n)] + [tuple(range(n))[::-1], tuple(seg * n + j for j in range(n))]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); return _finish(name, me, mat, parent)


def teapot(name="teapot", parent=None, s=1.0):
    """spout towards local -X, handle +X, origin at the body centre"""
    g = empty(name, (0, 0, 0), parent); g.scale = (s,) * 3; c = china()
    lathe(f"{name}_b", [(0, -.60), (.46, -.60), (.50, -.58), (.52, -.47), (.60, -.45), (.64, -.41), (.64, -.36), (.60, .10), (.545, .42), (.52, .46), (.46, .47), (0, .47)], c, g)
    lathe(f"{name}_l", [(.505, .47), (.51, .50), (.47, .545), (.34, .61), (.16, .66), (0, .67)], c, g)
    lathe(f"{name}_k", [(0, .64), (.07, .65), (.075, .70), (.12, .73), (.125, .79), (.09, .84), (0, .855)], c, g, n=32)
    tube(f"{name}_sp", [(-.44, 0, -.24), (-.74, 0, -.20), (-.89, 0, .08), (-.93, 0, .32), (-1.10, 0, .48)], [.22, .19, .135, .11, .10], c, g)
    tube(f"{name}_h", [(.50, 0, .34), (.80, 0, .42), (1.0, 0, .20), (.96, 0, -.12), (.56, 0, -.26)], [.07, .075, .08, .075, .07], c, g, sq=1.5).rotation_euler = (0, 0, math.radians(75))
    return g


def stream(name, top, bottom, parent=None, r=.045):
    m = pmat("tea", "#7A3514", .12, .5); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .86
    t, q = Vector(top), Vector(bottom); d = q - t
    return tube(name, [t, t + Vector((d.x * .45, d.y * .45, d.z * .10 + .02)), t + Vector((d.x * .85, d.y * .85, d.z * .45)), q], [r * 1.25, r * 1.05, r * .85, r * .9], m, parent)


def cup(name="cup", parent=None, s=1.0, tea=True):
    g = empty(name, (0, 0, 0), parent); g.scale = (s,) * 3; c = china()
    lathe(f"{name}_b", [(0, 0), (.235, 0), (.24, .02), (.24, .11), (.30, .13), (.315, .17), (.32, .60), (.31, .625), (.285, .62), (.28, .58), (.27, .22), (0, .2)], c, g)
    if tea: lathe(f"{name}_t", [(0, .50), (.279, .50)], pmat("tea_top", "#6B2E10", .1, .5), g)
    return g


def bao(name="bao", parent=None, s=1.0, rot=0.0):
    """plump body from design C's bao, with a small twisted pleat peak"""
    r = .5; pr = []
    for k in range(31): t = k / 30; a = -1.2 + t * 2.55; pr.append((max(.05, math.cos(a)) * r * (1 - .42 * t ** 2.2), (math.sin(a) * .72 + .62) * r))
    pr = [p for p in pr if p[0] > .125 or p[1] < .3 * r] + [(.100, .645), (.080, .675), (.098, .715), (.088, .745), (.050, .735), (.012, .715)]; n = 168; V = []; top = .73
    for q, z in pr:
        e = max(0, z / top - .26) / .74
        for i in range(n): a = 2 * math.pi * i / n; g = abs(math.sin(6 * (a + 1.0 * e ** 2) + rot)) ** .55; rr = q * (1 - .50 * e ** .8 * (1 - g)); V.append((rr * math.cos(a), rr * math.sin(a), z))
    m = len(pr); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + i for i in range(n))]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); sm = _finish(name, me, pmat("dough", "#D8CDB6", .36, .10, ao=("#96805A", .10), spec=.42, sss=.06), parent)
    q = sm.modifiers.new("s", "SMOOTH"); q.factor = .5; q.iterations = 1; sm.scale = (s * 1.06, s * 1.06, s * .86); sm.rotation_euler = (0, 0, rot); return sm


def plate_bao(name, parent=None, r=1.0, n=4, s=1.0):
    """plate of n pleated bao; origin on the table"""
    g = empty(name, (0, 0, 0), parent); lathe(f"{name}_p", [(0, .03), (r * .62, .03), (r * .66, 0), (r * .70, .02), (r * .95, .075), (r, .092), (r * .99, .112), (r * .93, .10), (r * .70, .055), (0, .05)], pmat("plate", "#F6F3EC", .30, .25, spec=.45), g, n=80)
    lay = {4: [(-.52, .02), (.16, -.34), (.50, .16), (-.08, .42)], 3: [(-.42, -.02), (.0, -.10), (.43, .0)], 2: [(-.22, .0), (.26, -.04)], 5: [(-.5, -.1), (-.18, -.24), (.40, -.16), (-.1, .2), (.3, .2)]}[n]
    for i, (x, y) in enumerate(lay): o = bao(f"{name}_b{i}", g, s, i * 1.3); o.location = (x * r, y * r, .055)
    return g


def paper(name="test", parent=None, w=.62, h=.88, img="test"):
    g = empty(name, (0, 0, 0), parent); n = 12; V, uv = [], []
    for j in range(n + 1):
        for i in range(n + 1): u, v = i / n, j / n; V.append(((u - .5) * w, .03 * math.sin(v * 2.6) - .02 * (u - .5) ** 2, (v - .5) * h)); uv.append((u, v))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); q = me.uv_layers.new(name="UVMap").data
    for l in me.loops: q[l.index].uv = uv[l.vertex_index]
    o = _finish(f"{name}_sheet", me, imgmat(f"paper_{img}", os.path.join(TEX, img + ".png"), .85, False, 0), g); sd = o.modifiers.new("s", "SOLIDIFY"); sd.thickness = .008; return g


def steam(name, loc, w=1.6, h=1.3, rotz=0, a=.16):
    if "steam" not in FS._M:
        m = bpy.data.materials.new("steam"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (.95, .85, .78, 1); em.inputs[1].default_value = .75
        tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.4, 1, 1.1); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 3; nz.inputs["Distortion"].default_value = 1.2; L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs["Vector"])
        sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0]); M = lambda *x: E._nodes_math(nt, *x)
        ed = M("MULTIPLY", M("SINE", M("MULTIPLY", sp.outputs[0], math.pi)), M("SINE", M("MULTIPLY", M("POWER", sp.outputs[2], .6), math.pi))); f = M("MULTIPLY", M("MULTIPLY", ed, M("MAXIMUM", M("MULTIPLY_ADD", nz.outputs["Fac"], 2.6, -.85), 0.0)), a)
        L.new(f, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); FS._M["steam"] = m
    me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)]); me.update(); o = _finish(name, me, FS._M["steam"], None, loc, (0, 0, math.radians(rotz)), smooth=False); o.visible_shadow = False; return o
