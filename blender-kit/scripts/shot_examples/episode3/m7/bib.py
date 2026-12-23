"""bib.py FIG DIR:f,f,... ... : share of picture points where the chest is seen IN FRONT of a sleeve (chest cuts through the arm). Reads only"""
import bpy, sys, json, numpy as np
from mathutils import Vector as V; from mathutils.bvhtree import BVHTree
R = "D:/AI slop for claude/render_work/swarm/look4/E3_v3/"; F = sys.argv[1]
def bv(os_):
    vs, tr = [], []
    for o in os_:
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); m = np.array(e.matrix_world); n = len(vs); vs += (np.array([v.co for v in me.vertices]) @ m[:3, :3].T + m[:3, 3]).tolist(); tr += [[i + n for i in t.vertices] for t in me.loop_triangles]; e.to_mesh_clear()
    return BVHTree.FromPolygons(vs, tr)
for a in sys.argv[2:]:
    d, fs = a.split(":"); bpy.ops.wm.open_mainfile(filepath=f"{R}{d}/pack/{json.load(open(R + d + '/built.json'))['code']}.blend"); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    G = lambda *k: [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and any(o.name.startswith(F + "_" + q) for q in k)]
    for f in map(int, fs.split(",")):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); T = bv(G("torso_m", "bd" + F + "_torso")); A = bv(G("armm", "elbm", "bd" + F + "_elbow")); cam = sc.camera; M = cam.matrix_world; o = M.translation; q = [M @ v for v in cam.data.view_frame(scene=sc)]; hit = []; deep = 0
        for y in range(0, 1920, 12):
            for x in range(0, 1080, 12):
                u, w = (x + .5) / 1080, (y + .5) / 1920; p = (q[3] * (1 - u) + q[0] * u) * (1 - w) + (q[2] * (1 - u) + q[1] * u) * w; r = (p - o).normalized(); t = T.ray_cast(o, r)[3]; k = A.ray_cast(o, r)[3]
                if t and k and t < k: hit.append((x, y)); deep = max(deep, k - t)
        h = np.array(hit); print("BIB", d, "f", f, "points", len(hit), "of 14400, box", [*h.min(0), *h.max(0)] if len(h) else None, "deepest", round(deep, 3), "lean", round(float(np.degrees(bpy.data.objects[F + "_torso"].matrix_world.to_euler().x)), 2), flush=True)
