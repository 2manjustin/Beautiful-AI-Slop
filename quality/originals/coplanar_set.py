"""faces of two set pieces lying in one plane (<.0015) and overlapping: would flicker between graphics cards. CPU only"""
import sys, collections
import set_kit as K, bpy
from set_kit import E, FS
from mathutils.bvhtree import BVHTree
E.reset_scene((64, 64), engine="CYCLES", samples=1); FS.reset(); S = K.restaurant(sys.argv[1] if len(sys.argv) > 1 else "closed"); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, P, own = [], [], []; smp = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("lan") or len(o.data.polygons) > 3000 and "paint" not in o.name: continue
    e = o.evaluated_get(dg); m = e.to_mesh(); W = o.matrix_world; b = len(V); V += [W @ v.co for v in m.vertices]
    for p in m.polygons:
        P.append([b + i for i in p.vertices]); own.append(o.name)
        if p.area > .003: q = [V[b + i] for i in p.vertices]; c = sum(q[1:], q[0]) / len(q); n = (W.to_3x3() @ p.normal).normalized(); smp += [(o.name, c, n)] + [(o.name, c.lerp(a, .8), n) for a in q[:4]]
    e.to_mesh_clear()
T = BVHTree.FromPolygons(V, P); C = collections.Counter(); at = {}
for nm, c, n in smp:
    for l, nn, i, d in T.find_nearest_range(c, .0015):
        if own[i] != nm and nn.dot(n) > .999: k = tuple(sorted((nm, own[i]))); C[k] += 1; at[k] = tuple(round(x, 2) for x in c)
for k, v in C.most_common(): print(v, *k, at[k])
print("pairs", len(C))
