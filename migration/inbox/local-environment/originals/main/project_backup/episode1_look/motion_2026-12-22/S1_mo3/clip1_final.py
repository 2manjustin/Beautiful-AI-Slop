"""clip1_final.py OUT.blend : Episode 1, clip 1 in motion.  Room V2, light only through set_kit.light, camera and staging = S1/ep.py clip 1 (word for word), acting = ep1_moves.clip1"""
import sys, math
import clip_f1 as F
import bpy
from mathutils import Vector
import set_kit as SK, props_kit as K, act_kit as A, move_kit as M, shots as S_, ep1_moves as EP, teafx as X
out = sys.argv[1]; N = 142; V = lambda *a: Vector(a); cam, tgt = F.stage((1080, 1920)); sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 8
S = SK.restaurant(mood="day", focus="booth4_leo"); MK, TB = S["marks"], S["tables"]; z = TB["hero"]["z"]; TAB = TB["hero"]["obj"]; ld = TB["hero"].get("laid"); [setattr(q, "hide_render", True) for q in ([ld, *ld.children_recursive] if ld else [])]
leo = S_.FE.Figure("TEEN", cid="TEEN"); m = dict(MK["booth4_leo"]); m["rot"] -= 16; m["pos"] = (m["pos"][0] + .12, m["pos"][1] - .10, m["pos"][2]); A.place(leo, m, table=TAB); A.upd()
nb = K.get("notebook", ink=.34); nb.scale = (.86,) * 3; pc = K.get("pen", kind="pencil"); M.study(leo, lambda: A.pose(leo, "write", prop=pc, page=nb, table=TAB, hunch=10), [pc]); import os; DX, DY = map(float, os.environ.get("NB", "0,-.10").split(",")); nb.location.x += DX; nb.location.y += DY      # the notebook a little further from him: the end of the pencil stays clear of the sleeve
tb = K.get("textbook", loc=(.74, -.52, z + .003), rot=160); tb.scale = (.8,) * 3; K.get("cup", loc=(-.98, -.10, z + .003), s=.8); A.upd()
for q in leo.legs.values(): [setattr(o, "visible_camera", False) for o in [q, *q.children_recursive]]
# head place of the still (hunched pose) aims light and focus
def dim(root, k, skip="none", only=""):
    """a prop's colours times k, for pages and cloth that sit nearer to the light than the faces"""
    for o in [root, *root.children_recursive]:
        for i, sl in enumerate(getattr(o, "material_slots", [])):
            if skip in sl.material.name or only not in sl.material.name: continue
            m = sl.material.copy(); sl.material = m; b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not b: continue
            q = b.inputs["Base Color"]; b.inputs["Emission Strength"].default_value *= k
            if q.links: v = m.node_tree.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs[3].default_value = k; m.node_tree.links.new(q.links[0].from_socket, v.inputs[0]); m.node_tree.links.new(v.outputs[0], q)
            else: q.default_value = tuple(c * k for c in q.default_value[:3]) + (1,)
dim(tb, .74); dim(nb, .84); [dim(leo.arms[q], .93, only="skin") for q in "RL"]
def still(): A.pose(leo, "write", prop=pc, page=nb, table=TAB, keep=True, target=K.ink_pos(nb, .45), hunch=10); A.upd(); still.h = leo.head.matrix_world @ V(0, -leo.hd / 2, leo.CH + leo.hh * .5)
M.study(leo, still, [pc]); h = still.h; c, at = V(-.95, -7.7, 4.05), V(.30, 2.2, 3.84); cam.location = c; tgt.location = at; cam.data.lens = 44; cam.data.shift_y = 0; d = cam.data.dof; d.use_dof = True; d.focus_object = None; A.upd(); d.focus_distance = (h - c).dot((at - c).normalized()); d.aperture_fstop = .75
SK.light(S, c, h, key=530); print("head", h, "hidden", SK.clear_view(S, [c], [h]))
print("SOUNDS", EP.clip1(leo, pc, nb, tb, TAB)); F.finish(out, N); X.steam("steam_cup", (-.98, -.08, z + .34), 1, N, F.FPS, w=.5, h=.8, a=.16); assert M.save(out) == 0; M.check(N, F.FPS, res=(1080, 1920))
