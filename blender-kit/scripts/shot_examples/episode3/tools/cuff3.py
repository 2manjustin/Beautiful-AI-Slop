"""cuff3.py DIR FIGURE [FIGURE...] : own copy of E2_v3/b7/cuff_any.py; like cuff_vis, for shots where the hand shape changes. Both hands, every frame"""
import bpy, sys, json, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as WV
bpy.ops.wm.open_mainfile(filepath=f"{sys.argv[1]}/pack/{json.load(open(sys.argv[1] + '/built.json'))['code']}.blend"); sc = bpy.context.scene
for FIG in sys.argv[2:]:
    import os; HX, HY, Z0, R = json.load(open(sys.argv[1] + '/cuff_dims.json'))[FIG] if os.path.exists(sys.argv[1] + '/cuff_dims.json') else (.340, .410, -.697, .07); G = {}; res = {"R": {}, "L": {}}
    def geo(o):
        if o.data.shape_keys or o.name not in G: me = o.evaluated_get(dg).data; me.calc_loop_triangles(); w = np.array([x.co for x in me.vertices]); e = np.array([x.vertices for x in me.edges]); t = np.array([x.vertices for x in me.loop_triangles]); a, b = w[e[:, 0]], w[e[:, 1]]; G[o.name] = (np.vstack([w] + [a + (b - a) * s for s in (.2, .4, .6, .8)] + [w[t].mean(1)]), w, t.tolist())
        return G[o.name]
    kids = {q: [o for o in bpy.data.objects[FIG + "_hand" + q].children_recursive if o.type == "MESH" and o.name.startswith(FIG + "_")] for q in "LR"}; al = {o for k in kids.values() for o in k}
    OC = [o for o in bpy.data.objects if o.type == "MESH" and o not in al and o.name.startswith((FIG + "_", "sponge", "plate0", "timer0", "table_hero_top"))]
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera.matrix_world.translation; tr = []; vs = []
        for o in OC:
            if o.hide_render: continue
            ev = o.evaluated_get(dg); m = ev.to_mesh(); m.calc_loop_triangles(); n = len(vs); mw = np.array(ev.matrix_world); c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", c); vs += (c.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]).tolist(); tr += [[i + n for i in t.vertices] for t in m.loop_triangles]; ev.to_mesh_clear()
        B = BVHTree.FromPolygons(vs, tr)
        for q in "LR":
            o = [o for o in kids[q] if not o.hide_render][0]; P, w, t = geo(o); mw = np.array(o.matrix_world); Ei = np.array(bpy.data.objects[FIG + "_elbow" + q].matrix_world.inverted()); W = P @ mw[:3, :3].T + mw[:3, 3]; p = W @ Ei[:3, :3].T + Ei[:3, 3]; d = np.abs(p[:, :2]) - [HX - R, HY - R]; out = np.hypot(np.maximum(d[:, 0], 0), np.maximum(d[:, 1], 0)) + np.minimum(d.max(1), 0) - R; dep = np.minimum(out, p[:, 2] - Z0); best = 0.; n = 0; at = None; ix = np.where((dep > .003) & (P[:, 2] > -.33))[0]
            if len(ix):
                hb = BVHTree.FromPolygons((w @ mw[:3, :3].T + mw[:3, 3]).tolist(), t)
                for i in ix:
                    x = V(W[i]); r = x - cam; L = r.length; r.normalize()
                    if any(h[0] is not None and h[3] < L - .004 for h in (B.ray_cast(cam, r), hb.ray_cast(cam, r))): continue
                    c = WV(sc, sc.camera, x)
                    if not (0 < c.x < 1 and 0 < c.y < 1): continue
                    n += 1
                    if dep[i] > best: best = float(dep[i]); at = [round(c.x * 1080), round((1 - c.y) * 1920)]
            res[q][f] = (round(best, 4), n, at, o.name)
    json.dump(res, open(sys.argv[1] + f"/cuff_{FIG}.json", "w"))
    for q in "RL": bad = {f: r[0] for f, r in res[q].items() if r[0] > .006}; w = max(res[q], key=lambda f: res[q][f][0]); print("VIS", FIG, q, "frames", len(bad), "worst", w, res[q][w], bad if len(bad) < 70 else "...")
