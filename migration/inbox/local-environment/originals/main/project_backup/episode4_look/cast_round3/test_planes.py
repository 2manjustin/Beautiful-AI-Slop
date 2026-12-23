"""flat faces of two different objects lying in one plane and overlapping, plus drivers / handlers / unpacked pictures, in blend/<name>.blend"""
import bpy, sys, os, numpy as np; from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__))
for n in sys.argv[1:]:
    bpy.ops.wm.open_mainfile(filepath=f"{H}/blend/{n}.blend"); dg = bpy.context.evaluated_depsgraph_get(); P = {}; hit = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or "_shown" in o.name: continue
        e = o.evaluated_get(dg); m = e.to_mesh(); W = o.matrix_world; R = W.to_3x3().inverted().transposed()
        for p in m.polygons:
            if p.area * W.to_scale().x ** 2 < .004: continue
            v = np.array([W @ m.vertices[i].co for i in p.vertices]); q = (R @ p.normal).normalized(); d = q.dot(Vector(v[0])); P.setdefault(tuple(round(x, 2) for x in q), []).append((d, v.min(0), v.max(0), o.name))
        e.to_mesh_clear()
    for k, L in P.items():
        L.sort(key=lambda a: a[0])
        for i, a in enumerate(L):
            for b in L[i + 1:]:
                if b[0] - a[0] > .0012: break
                if a[3] != b[3]:
                    s = np.sort(np.minimum(a[2], b[2]) - np.maximum(a[1], b[1])); 
                    if s[1] > .02 and s[0] > -.002: hit[tuple(sorted((a[3], b[3])))] = 1
    print("PLANES", n, len(hit), sorted(hit)[:14]); print("DRIVERS", n, sum(len(x.animation_data.drivers) for x in bpy.data.objects if x.animation_data), "unpacked", [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file and i.users][:3])
