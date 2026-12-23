"""gap.py BLEND step : smallest distance between pencil and head (skin, face, hair), units, per frame"""
import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc = bpy.context.scene; st = int(sys.argv[2]); r = {}
pen = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and (o.name.startswith("pen") or (o.parent and o.parent.name.startswith("pen")))]; hd = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o.name.startswith("TEEN") and any(k in o.name for k in ("headm", "faceseq", "hair"))]
print("PARTS", [o.name for o in pen], [o.name for o in hd])
for f in range(1, sc.frame_end + 1, st):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in pen: e = o.evaluated_get(dg); m = e.to_mesh(); q = [e.matrix_world @ v.co for v in m.vertices]; pts += q[::max(1, len(q) // 400)]; e.to_mesh_clear()
    d = 9
    for o in hd:
        e = o.evaluated_get(dg); m = e.to_mesh(); t = BVHTree.FromPolygons([e.matrix_world @ v.co for v in m.vertices], [p.vertices for p in m.polygons]); e.to_mesh_clear()
        for p in pts: h = t.find_nearest(p, d); d = min(d, h[3]) if h[3] is not None else d
    r[f] = d
k = sorted(r, key=r.get); print("GAP min %.3f at f%d; median %.3f; below .12: %s" % (r[k[0]], k[0], np.median(list(r.values())), sorted(f for f in r if r[f] < .12)))
