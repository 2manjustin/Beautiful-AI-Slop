"""cuff_vis.py BLEND OUT.json VARIANTS : what the CAMERA sees: hand points that stand outside the cuff behind its front edge and are not covered by the figure itself. Every frame, right hand and left hand"""
import bpy, sys, json, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as WV
def taper(v, z1, k, sh):
    w = v.copy(); u = np.clip((v[:, 2] - z1) / (.106 - z1), 0, 1); u = u * u * (3 - 2 * u); w[:, :2] *= (1 - (1 - k) * u)[:, None]; w[:, 2] -= sh * u; return w
if __name__ == "__main__":      # cuff3.py BLEND OUT.json : as b7/cuff_vis.py, but with the hand shape that is VISIBLE in each frame (hands that change shape)
    bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc = bpy.context.scene; HX, HY, Z0, R = .340, .410, -.697, .07; res = {"R": {}, "L": {}}; geo = {}; ALL = {q: [o for o in bpy.data.objects["TEEN_hand" + q].children_recursive if o.type == "MESH" and o.name.startswith("TEEN_")] for q in "LR"}; hs = {o.name for v in ALL.values() for o in v}
    def G(o):
        if o.name not in geo: me = o.data; me.calc_loop_triangles(); v = np.array([x.co for x in me.vertices]); e = np.array([x.vertices for x in me.edges]); t = np.array([x.vertices for x in me.loop_triangles]); a, b = v[e[:, 0]], v[e[:, 1]]; geo[o.name] = (np.vstack([v] + [a + (b - a) * s for s in (.2, .4, .6, .8)] + [v[t].mean(1)]), v, t.tolist())
        return geo[o.name]
    OC = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("TEEN_") and o.name not in hs]
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera.matrix_world.translation; tr = []; vs = []
        for o in OC:
            if o.hide_render: continue
            ev = o.evaluated_get(dg); m = ev.to_mesh(); m.calc_loop_triangles(); n = len(vs); mw = np.array(o.matrix_world); c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", c); c = c.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]; vs += c.tolist(); tr += [[i + n for i in t.vertices] for t in m.loop_triangles]; ev.to_mesh_clear()
        B = BVHTree.FromPolygons(vs, tr)
        for q in "RL":
            o = next(o for o in ALL[q] if not o.hide_render); P, w, t = G(o); mw = np.array(o.matrix_world); El = bpy.data.objects["TEEN_elbow" + q].matrix_world; Ei = np.array(El.inverted()); W = P @ mw[:3, :3].T + mw[:3, 3]; p = W @ Ei[:3, :3].T + Ei[:3, 3]; d = np.abs(p[:, :2]) - [HX - R, HY - R]; out = np.hypot(np.maximum(d[:, 0], 0), np.maximum(d[:, 1], 0)) + np.minimum(d.max(1), 0) - R; dep = np.minimum(out, p[:, 2] - Z0); best = 0.; n = 0; at = None; hb = None; m3 = (Ei[:3, :3] @ mw[:3, :3]); ang = float(np.degrees(np.arccos(np.clip(m3[2, 2] / np.linalg.norm(m3[:, 2]), -1, 1))))
            for i in np.where(dep > .003)[0]:
                hb = hb or BVHTree.FromPolygons((w @ mw[:3, :3].T + mw[:3, 3]).tolist(), t); x = V(W[i]); r = x - cam; L = r.length; r.normalize()
                if any(h[0] is not None and h[3] < L - .004 for h in (B.ray_cast(cam, r), hb.ray_cast(cam, r))): continue
                c = WV(sc, sc.camera, x)
                if not (0 < c.x < 1 and 0 < c.y < 1): continue
                n += 1
                if dep[i] > best: best = float(dep[i]); at = [round(c.x * 1080), round((1 - c.y) * 1920)]
            res[q][f] = (round(best, 3), n, at, round(ang), o.name.replace("TEEN_", ""))
    json.dump(res, open(sys.argv[2], "w"))
    for q in "RL": r = res[q]; bad = [f for f in r if r[f][0] > .006]; w = max(r, key=lambda f: r[f][0]); print("VIS", q, "frames", len(bad), "worst", w, r[w]); print("VIS", q, " ".join(f"f{f}:{r[f][0]:.2f}/{r[f][3]}{r[f][4][:5]}" for f in bad))
