"""cuff_check.py SCENE.blend [FIGURE ...] [--cuff HX HY Z0 R] [--limit 0.006] : does a hand stick out through its sleeve cuff where the camera can see it? Both hands, every frame, with the hand shape shown in that frame. CPU only, nothing is saved.
Without a name it checks the figures whose name starts with TEEN (Leo). The cuff size .340 .410 -.697 .07 is Leo's: half width, half depth, height of the front edge, corner radius, in elbow space. For another figure measure it and give it with --cuff, else the answer means nothing.
Method: blender-kit/scripts/shot_examples/episode3/tools/cuff3.py. New: any scene file, no fixed names of props, exit code 0 = OK, 1 = fault, 2 = nothing checked. A prop in front of the hand is not counted as cover, so look at the frames it names."""
import bpy, sys, argparse, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as WV
P_ = argparse.ArgumentParser(); P_.add_argument("blend"); P_.add_argument("figures", nargs="*"); P_.add_argument("--cuff", nargs=4, type=float, default=(.340, .410, -.697, .07)); P_.add_argument("--limit", type=float, default=.006); A = P_.parse_args()
bpy.ops.wm.open_mainfile(filepath=A.blend); sc = bpy.context.scene; bad = 0; seen = 0
if not A.figures: A.figures = sorted(o.name[:-6] for o in bpy.data.objects if o.name.endswith("_handR") and bpy.data.objects.get(o.name[:-6] + "_elbowR") and o.name.startswith("TEEN"))
for FIG in A.figures:
    if FIG + "_handR" not in bpy.data.objects or FIG + "_handL" not in bpy.data.objects: print(f"  {FIG}: no such figure, NOT CHECKED"); continue
    HX, HY, Z0, R = A.cuff; G = {}; res = {"R": {}, "L": {}}
    def geo(o):
        if o.data.shape_keys or o.name not in G: me = o.evaluated_get(dg).data; me.calc_loop_triangles(); w = np.array([x.co for x in me.vertices]); e = np.array([x.vertices for x in me.edges]); t = np.array([x.vertices for x in me.loop_triangles]); a, b = w[e[:, 0]], w[e[:, 1]]; G[o.name] = (np.vstack([w] + [a + (b - a) * s for s in (.2, .4, .6, .8)] + [w[t].mean(1)]), w, t.tolist())
        return G[o.name]
    kids = {q: [o for o in bpy.data.objects[FIG + "_hand" + q].children_recursive if o.type == "MESH" and o.name.startswith(FIG + "_")] for q in "LR"}; al = {o for k in kids.values() for o in k}
    OC = [o for o in bpy.data.objects if o.type == "MESH" and o not in al and o.name.startswith((FIG + "_"))]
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
    for q in "RL":
        r = res[q]; b = [f for f in r if r[f][0] > A.limit]; seen += 1
        if b: w = max(b, key=lambda f: r[f][0]); bad += 1; print(f"  FAULT  {FIG} {q}: hand through the cuff in {len(b)} frames {b[:30]}{'...' if len(b) > 30 else ''}, worst frame {w}: {r[w][0]:.3f} units at pixel {r[w][2]} of 1080x1920")
        else: print(f"  {FIG} {q}: clean in {len(r)} frames")
print(f"CUFFS {'FAIL' if bad else 'OK' if seen else 'NOT CHECKED'}: {seen} hands"); sys.exit(1 if bad else 0 if seen else 2)
