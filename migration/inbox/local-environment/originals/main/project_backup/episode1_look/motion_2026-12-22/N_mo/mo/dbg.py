import sys,os; sys.path[:0]=[os.getcwd()]
"""clip1_final.py OUT.blend : Episode 1, clip 1 in motion.  Room V2, light only through set_kit.light, camera and staging = S1/ep.py clip 1 (word for word), acting = ep1_moves.clip1"""
import sys, math
import clip_f1 as F
import bpy
from mathutils import Vector
import set_kit as SK, props_kit as K, act_kit as A, move_kit as M, shots as S_, ep1_moves as EP, teafx as X
out = sys.argv[1]; N = 132; V = lambda *a: Vector(a); cam, tgt = F.stage((1080, 1920)); sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 8
S = SK.restaurant(mood="day", focus="booth4_leo"); MK, TB = S["marks"], S["tables"]; z = TB["hero"]["z"]; TAB = TB["hero"]["obj"]; ld = TB["hero"].get("laid"); [setattr(q, "hide_render", True) for q in ([ld, *ld.children_recursive] if ld else [])]
leo = S_.FE.Figure("TEEN", cid="TEEN"); m = dict(MK["booth4_leo"]); m["rot"] -= 16; m["pos"] = (m["pos"][0] + .12, m["pos"][1] - .10, m["pos"][2]); A.place(leo, m, table=TAB); A.upd()
nb = K.get("notebook", ink=.34); nb.scale = (.86,) * 3; pc = K.get("pen", kind="pencil"); pc.scale *= 1.35; M.study(leo, lambda: A.pose(leo, "write", prop=pc, page=nb, table=TAB, hunch=10), [pc]); tb = K.get("textbook", loc=(1.22, .05, z + .003), rot=168); tb.scale = (.8,) * 3; K.get("cup", loc=(-.98, -.10, z + .003), s=.8); A.upd()
for q in leo.legs.values(): [setattr(o, "visible_camera", False) for o in [q, *q.children_recursive]]
# head place of the still (hunched pose) aims light and focus
def still(): A.pose(leo, "write", prop=pc, page=nb, table=TAB, keep=True, target=K.ink_pos(nb, .45), hunch=10); A.upd(); still.h = leo.head.matrix_world @ V(0, -leo.hd / 2, leo.CH + leo.hh * .5)
M.study(leo, still, [pc]); h = still.h; c, at = V(-.95, -7.7, 4.05), V(.36, 2.2, 3.62); cam.location = c; tgt.location = at; cam.data.lens = 46; cam.data.shift_y = 0; d = cam.data.dof; d.use_dof = True; d.focus_object = None; A.upd(); d.focus_distance = (h - c).dot((at - c).normalized()); d.aperture_fstop = .75

def f(): A.pose(leo, "write", prop=pc, page=nb, table=TAB, keep=True, target=K.ink_pos(nb, .45), hunch=10); A.upd(); f.h = M._hand_of(M.actor(leo), "R").copy(); f.p = pc.matrix_world.copy(); f.par = pc.parent; f.t = [round(math.degrees(x), 1) for x in leo.torso.rotation_euler]; f.loc = tuple(leo.torso.location); f.root = (tuple(leo.root.location), round(math.degrees(leo.root.rotation_euler.z), 1)); f.kind = [k for k, o in leo.hands["R"].items() if not o.hide_render]
Q = M.study(leo, f, [pc]); r = lambda m: [round(x, 3) for x in m]
print("POSE rel", r((f.h.inverted() @ f.p).translation), "hand", r(f.h.translation), "pen", r(f.p.translation), "torso", f.t, f.loc, f.root, f.kind, "parent", f.par)
print("STUDY rel", Q["rel"], Q["R"])
print("hand scale", f.h.to_scale(), f.p.to_scale())
