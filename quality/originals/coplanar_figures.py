"""coplanar.py : lists pairs of figure parts whose faces lie closer than 0.004 and parallel (they flicker / differ between GPUs). CPU only"""
import sys, os, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "skill", "scripts")); os.environ.pop("BRICK_GPU", None)
import bpy, brick_engine as E, figure_sculpt as FS, figure_e as FE
from mathutils.bvhtree import BVHTree
from mathutils import Vector
E.reset_scene((64, 64), engine="CYCLES", samples=1); FS.reset(); bad = 0
for ps in ((0, 0), (-80, -84)):
  for c in ("TEEN", "GRANDPA", "GRANDMA", "MOM", "GIRL"):
    f = FE.Figure(f"{c}{abs(ps[0])}", cid=c)
    for s in "LR": f.elbows[s].rotation_euler.x = ps[0] * .01745; f.legs[s].rotation_euler.x = ps[1] * .01745
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); M = []
    for o in f.root.children_recursive:
        if o.type != "MESH" or "_f_" in o.name or o.hide_render: continue
        e = o.evaluated_get(dg); m = e.to_mesh(); W = o.matrix_world; V = [W @ v.co for v in m.vertices]; P = [tuple(p.vertices) for p in m.polygons]; T = BVHTree.FromPolygons(V, P); S = []
        for p in m.polygons:
            q = [V[i] for i in p.vertices]; ce = sum(q, Vector()) / len(q); n = (W.to_3x3() @ p.normal).normalized(); S.append((ce, n, p.area)); S += [(ce.lerp(a, .7), n, 0) for a in q[:8]]
        M.append((o.name, T, S)); e.to_mesh_clear()
    C = collections.defaultdict(list)
    for a, _, S in M:
        for b, T, _ in M:
            if a == b: continue
            for ce, n, ar in S:
                l, nn, i, d = T.find_nearest(ce, .004)
                if l is not None and abs(nn.dot(n)) > .995: C[tuple(sorted((a, b)))].append((d, ce - f.root.location))
    for k, v in sorted(C.items()):
        if len(v) > 2: bad += 1; d, p = min(v, key=lambda t: t[0]); print(ps, *k, "samples", len(v), "min %.4f" % d, "at", tuple(round(x, 2) for x in p))
print("pairs:", bad)
